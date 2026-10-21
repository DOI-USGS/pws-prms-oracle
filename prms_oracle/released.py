"""Compare the oracle's answers with PRMS as USGS releases it (domain
review Q2) and the double-precision build with single precision (Q8).

    python -m prms_oracle.released hru_1 nhm --report probes/q2_q8.md

Builds four PRMS variants -- {release source, oracle source} x {single,
double precision} -- runs the control with each into
``output_probe_<variant>/``, converts, and tabulates per-variable
differences (``compare.diff_stats``) for the four comparisons in
COMPARISONS. The release source is the USGS zip's ``src/`` with only the
oracle's build files overlaid (BUILD_FILES; no Fortran or C), so
"release" means the released code compiled here with the lock's
gfortran, not the shipped Linux binary.

Not run in CI and not part of any key (oracle_key.CONVERTER_EXCLUDE).
The control's own ``output/`` is removed by each run, as a normal run
removes it.
"""

import argparse
import pathlib as pl
import re
import shutil
import urllib.request
import zipfile
from collections import Counter

import netCDF4 as nc4
import numpy as np

from . import build, run
from .compare import diff_stats
from .convert import convert_csvs
from .declvar_scan import _join_continuations
from .generate import control_path
from .prms_file import ControlFile

_USGS = "https://water.usgs.gov/water-resources/software/PRMS"
RELEASES = {
    "5.2.1": f"{_USGS}/prms_5.2.1_linux.zip",
    "5.2.1.1": f"{_USGS}/prms_5.2.1.1_linux.zip",
}
RELEASED_DIR = build.SRC_DIR / "released"  # gitignored
#: the oracle's build files, overlaid on the release source so it builds
#: here (prms_src/README.md "Build and portability, no effect on results")
BUILD_FILES = (
    "Makefile",
    "makelist",
    "makelist_double_precision",
    "mmf/Makefile",
    "prms/Makefile",
)
#: overlaid too with --portability (same README group; C headers)
PORTABILITY_FILES = ("mmf/defs.h", "mmf/protos.h")

#: variant -> (source tree, double precision)
VARIANTS = {
    "release_single": ("release", False),
    "release_double": ("release", True),
    "oracle_single": ("oracle", False),
    "oracle_double": ("oracle", True),
}
#: (title, ref variant, new variant)
COMPARISONS = (
    (
        "Q2: release single precision (as shipped) vs oracle double",
        "release_single",
        "oracle_double",
    ),
    (
        "Q1 code changes alone: release double vs oracle double",
        "release_double",
        "oracle_double",
    ),
    (
        "Q8: precision alone, oracle single vs oracle double (same G0 output)",
        "oracle_single",
        "oracle_double",
    ),
    (
        "release single vs release double (through the release's formats)",
        "release_single",
        "release_double",
    ),
)


def fetch(version: str) -> pl.Path:
    """Download and unzip the USGS release once; return its ``src/``."""
    url = RELEASES[version]
    RELEASED_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = RELEASED_DIR / url.rsplit("/", 1)[1]
    extract_dir = RELEASED_DIR / zip_path.stem
    if not zip_path.exists():
        print(f"downloading {url}", flush=True)
        urllib.request.urlretrieve(url, zip_path)
    if not extract_dir.exists():
        with zipfile.ZipFile(zip_path) as zz:
            zz.extractall(extract_dir)
    for src in sorted(extract_dir.rglob("src")):
        if (src / "prms").is_dir() and (src / "mmf").is_dir():
            return src
    raise FileNotFoundError(f"no src/ with prms/ and mmf/ in {extract_dir}")


def release_tree(version: str, portability: bool = False) -> pl.Path:
    """The release source with the oracle's build files overlaid."""
    tree = RELEASED_DIR / build.SOURCES[version]
    if not tree.exists():
        shutil.copytree(fetch(version), tree)
    oracle = build.SRC_DIR / build.SOURCES[version]
    files = BUILD_FILES + (PORTABILITY_FILES if portability else ())
    for name in files:
        shutil.copy(oracle / name, tree / name)
    return tree


def build_variants(
    version: str, force: bool = False, portability: bool = False
) -> dict[str, pl.Path]:
    trees = {
        "release": release_tree(version, portability),
        "oracle": build.SRC_DIR / build.SOURCES[version],
    }
    exes = {}
    for variant, (tree, dbl) in VARIANTS.items():
        binary = (
            build.BIN_DIR
            / f"prms_{version}_{build.platform_tag()}_{variant}"
        )
        if force or not binary.exists():
            build.compile_tree(trees[tree], binary, dbl=dbl)
        exes[variant] = binary
    return exes


def run_variant(
    control: ControlFile, exe: pl.Path, variant: str, workers=None
) -> pl.Path:
    """Run and convert into ``output_probe_<variant>/``."""
    run.run_model(exe, control)
    dest = control.path.parent / f"output_probe_{variant}"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.move(control.output_dir, dest)
    convert_csvs(control, output_dir=dest, workers=workers)
    return dest


#: declvar's first two arguments: the module name (a variable such as
#: MODNAME or Soilzone_module, or a literal) and the variable name
_RE_DECL = re.compile(
    r"declvar(?:_\w+)?\s*\(\s*(\w+|'[^']*')\s*,\s*'([A-Za-z_0-9]+)'",
    re.IGNORECASE,
)
#: PRMS's run order (call_modules.f90); unknown modules sort last.
#: "basin" declares the end-of-step sums (hru_storage), so it goes last
MODULE_ORDER = (
    "cascade", "climate_hru", "precip", "temp", "soltab",
    "solrad", "ddsolrad", "ccsolrad", "transp", "transp_tindex",
    "transp_frost", "potet", "potet_jh", "potet_pt", "potet_pm",
    "intcp", "snowcomp", "glacr", "srunoff", "soilzone", "gwflow",
    "strmflow", "routing", "muskingum", "stream_temp", "basin",
)
_MODULE_ALIAS = {"et": "potet"}


#: nhruOut_format -> the csv's absolute resolution (nhru_summary.f90:
#: 2 = F0.2 ... 5 = F0.5); 1 is ES10.3, relative, not handled
_OUT_RESOLUTION = {2: 1e-2, 3: 1e-3, 4: 1e-4, 5: 1e-5}


def output_resolution(control: ControlFile) -> float:
    """Absolute differences below this are the release's csv rounding
    (the oracle's ``G0`` carries full precision): twice the half-unit of
    the control's ``nhruOut_format``, i.e. one unit in the last digit."""
    fmt = int(control._scalar("nhruOut_format", 1))
    if fmt not in _OUT_RESOLUTION:
        raise ValueError(f"{control.path}: nhruOut_format {fmt} (ES10.3)")
    return _OUT_RESOLUTION[fmt]


def variable_modules(version: str) -> dict[str, str]:
    """Variable -> the module that computes it, from the declvar
    calls: ``MODNAME`` means the declaring file; ``climateflow.f90``
    declares shared state under the computing module's name
    (``Soilzone_module``, ``Et_module``, ...)."""
    src = build.SRC_DIR / build.SOURCES[version] / "prms"
    modules: dict[str, str] = {}
    for path in sorted(src.glob("*.f90")):
        text = _join_continuations(path.read_text(errors="replace"))
        for mm in _RE_DECL.finditer(text):
            mod, name = mm.groups()
            mod = mod.strip("'")
            if mod.upper() == "MODNAME":
                mod = path.stem
            mod = mod.lower().removesuffix("_module")
            modules.setdefault(name.lower(), _MODULE_ALIAS.get(mod, mod))
    return modules


def _module_rank(module: str) -> int:
    return (
        MODULE_ORDER.index(module)
        if module in MODULE_ORDER
        else len(MODULE_ORDER)
    )


def first_divergence(
    ref_dir: pl.Path,
    new_dir: pl.Path,
    modules: dict[str, str],
    atol: float,
    threshold: float = 1e-2,
) -> dict:
    """Where the two runs first part, HRU by HRU: the first day on
    which any HRU variable differs by more than ``threshold`` relative
    to max(|ref|, |new|) and by more than ``atol`` absolute (the
    control's csv resolution, output_resolution), and which variables
    jump on that day.
    HRUs are independent of one another in a non-cascade domain, so the
    earliest-jumping variables locate the process where the branch
    flips. Segment variables (dim nhm_seg) are not HRU-level and are
    left out."""
    first: dict[str, np.ndarray] = {}
    dates = None
    for path in sorted(ref_dir.glob("*.nc")):
        name = path.stem
        if not (new_dir / path.name).exists():
            continue
        with (
            nc4.Dataset(path) as ref,
            nc4.Dataset(new_dir / path.name) as new,
        ):
            var = ref.variables[name]
            if var.dimensions[1] != "nhm_id":
                continue
            aa = np.asarray(var[:], dtype=np.float64)
            bb = np.asarray(new.variables[name][:], dtype=np.float64)
            if dates is None:
                tt = ref.variables["time"]
                dates = nc4.num2date(tt[:], tt.units, calendar="standard")
                nhm_id = np.asarray(ref.variables["nhm_id"][:])
        diff = np.abs(bb - aa)
        big = (diff > threshold * np.maximum(np.abs(aa), np.abs(bb))) & (
            diff > atol
        )
        first[name] = np.where(big.any(axis=0), big.argmax(axis=0), -1)
    names = list(first)
    days = np.stack([first[nn] for nn in names])  # (variable, hru)
    never = np.iinfo(days.dtype).max
    earliest = np.where(days >= 0, days, never).min(axis=0)
    diverged = np.where(earliest < never)[0]
    by_variables: Counter = Counter()
    by_module: Counter = Counter()
    example: dict[tuple, tuple] = {}
    for hh in diverged:
        hits = np.where(days[:, hh] == earliest[hh])[0]
        jumped = tuple(sorted(names[ii] for ii in hits))
        by_variables[jumped] += 1
        mods = (modules.get(vv, "?") for vv in jumped)
        by_module[min(mods, key=_module_rank)] += 1
        when = str(dates[earliest[hh]])[:10]
        example.setdefault(jumped, (int(nhm_id[hh]), when))
    return {
        "nhru": int(days.shape[1]),
        "diverged": int(diverged.size),
        "first_day": earliest[diverged],
        "by_variables": by_variables,
        "by_module": by_module,
        "example": example,
        "modules": modules,
    }


def _divergence_lines(dv: dict, atol: float) -> list[str]:
    if not dv["diverged"]:
        return ["No HRU differs beyond the threshold."]
    fd = dv["first_day"]
    lines = [
        (
            f"{dv['diverged']} of {dv['nhru']} HRUs diverge beyond 1 % "
            f"(absolute differences under {atol:g} ignored); first day "
            f"index min {fd.min()}, median {int(np.median(fd))}, "
            f"max {fd.max()}."
        ),
        "",
        "First module to jump (PRMS run order), HRUs:",
        "",
        "| module | HRUs |",
        "|---|---|",
    ]
    by_module = sorted(
        dv["by_module"].items(), key=lambda kv: _module_rank(kv[0])
    )
    for mod, cnt in by_module:
        lines.append(f"| {mod} | {cnt} |")
    lines += [
        "",
        (
            "Variables jumping together on an HRU's first day (top 15), "
            "with one example HRU and date:"
        ),
        "",
        "| variables (module) | HRUs | example nhm_id, date |",
        "|---|---|---|",
    ]
    for jumped, cnt in dv["by_variables"].most_common(15):
        named = ", ".join(
            f"{vv} ({dv['modules'].get(vv, '?')})" for vv in jumped
        )
        hru, date = dv["example"][jumped]
        lines.append(f"| {named} | {cnt} | {hru}, {date} |")
    return lines


def _table(stats: list[dict]) -> list[str]:
    lines = [
        (
            "| variable | differing / compared | max abs | ref there "
            "| max rel | rel > 0.1 % | rel > 1 % |"
        ),
        "|---|---|---|---|---|---|---|",
    ]
    for ss in sorted(stats, key=lambda ss: -ss["rel_gt_1e-2"]):
        lines.append(
            f"| {ss['name']} | {ss['differing']} / {ss['compared']} "
            f"| {ss['max_abs']:.3e} | {ss['ref_at_max']:.6g} "
            f"| {ss['max_rel']:.3e} | {ss['rel_gt_1e-3']} "
            f"| {ss['rel_gt_1e-2']} |"
        )
    return lines


def report(
    control: ControlFile, dirs: dict[str, pl.Path], portability: bool
) -> str:
    version = build.source_for(control.executable_desc)
    overlaid = BUILD_FILES + (PORTABILITY_FILES if portability else ())
    modules = variable_modules(version)
    atol = output_resolution(control)
    lines = [
        (
            f"# Released PRMS {version} vs the oracle: "
            f"{control.path.parent.name} {control.path.stem}"
        ),
        "",
        (
            f"Platform {build.platform_tag()}, gfortran "
            f"{build.gfortran_version()} (the lock's). Release source: "
            f"{RELEASES[version]} ``src/`` with the oracle's "
            f"{', '.join(overlaid)} overlaid. Each comparison: new "
            "against ref, over every element of every variable both runs "
            "produced; max rel is over elements where ref is nonzero; "
            "the two counts also require an absolute difference above "
            f"{atol:g}, the control's csv resolution (nhruOut_format), so "
            "the release's output rounding does not count. Rows sorted "
            "by the rel > 1 % count."
        ),
    ]
    for title, ref, new in COMPARISONS:
        names = sorted(
            {pp.stem for pp in dirs[ref].glob("*.nc")}
            & {pp.stem for pp in dirs[new].glob("*.nc")}
        )
        stats = [
            diff_stats(
                nn, dirs[ref] / f"{nn}.nc", dirs[new] / f"{nn}.nc", atol
            )
            for nn in names
        ]
        differing = [ss for ss in stats if ss["differing"]]
        lines += [
            "",
            f"## {title}",
            "",
            (
                f"ref `output_probe_{ref}`, new `output_probe_{new}`: "
                f"{len(stats) - len(differing)} of {len(stats)} variables "
                "identical."
            ),
        ]
        if differing:
            lines += [""] + _table(differing)
        lines += ["", f"### Where it starts: {title}", ""]
        lines += _divergence_lines(
            first_divergence(dirs[ref], dirs[new], modules, atol), atol
        )
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("domain")
    parser.add_argument("control", help="control file stem, e.g. nhm")
    parser.add_argument("--report", type=pl.Path, help="write markdown here")
    parser.add_argument("--force", action="store_true", help="rebuild")
    parser.add_argument(
        "--portability",
        action="store_true",
        help="also overlay mmf/defs.h and mmf/protos.h on the release source",
    )
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument(
        "--no-run",
        action="store_true",
        help="reuse the existing output_probe_* directories; only report",
    )
    args = parser.parse_args(argv)

    control = ControlFile(control_path(args.domain, args.control))
    version = build.source_for(control.executable_desc)
    if version is None:
        raise SystemExit(f"{control.path}: GSFLOW has no released source here")
    if args.no_run:
        dirs = {
            vv: control.path.parent / f"output_probe_{vv}" for vv in VARIANTS
        }
        missing = [str(dd) for dd in dirs.values() if not dd.is_dir()]
        if missing:
            raise SystemExit(f"--no-run but missing: {missing}")
    else:
        exes = build_variants(version, args.force, args.portability)
        dirs = {
            variant: run_variant(control, exe, variant, args.workers)
            for variant, exe in exes.items()
        }
    text = report(control, dirs, args.portability)
    print(text)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text)
        print(f"wrote {args.report}")


if __name__ == "__main__":
    main()
