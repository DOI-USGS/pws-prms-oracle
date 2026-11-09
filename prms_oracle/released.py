"""Compare the oracle's answers with PRMS as USGS releases it (domain
review Q2) and the double-precision build with single precision (Q8).

    python -m prms_oracle.released hru_1 nhm --report probes/q2_q8.md

Builds four PRMS variants -- {release_g0 source, oracle source} x
{single, double precision} -- runs the control with each into
``output_probe_<variant>/``, converts, and tabulates per-variable
differences (``compare.diff_stats``) for the four comparisons in
COMPARISONS. The release_g0 source is the USGS zip's ``src/`` with the
oracle's build files overlaid (BUILD_FILES) and its two csv writers
(OUTPUT_FILES, FORMAT lines only: the release's ``F0.x`` / ``ES10.3``
round to 2-5 digits, the oracle's ``G0`` writes every digit), so both
trees write full precision and the comparison is of the computed
numbers, not of the output format. "Release" therefore means the
released code compiled here with the lock's gfortran, not the shipped
Linux binary. ``--report`` also writes ``overlay_<version>.patch``, the
diff those two files add, next to the report.

VARIANTS also names ``release_single`` / ``release_double``: the same
zip ``src/`` with only the build (and portability) files overlaid, csv
writers as released. They are not run by the probe; they are built for
consumers that need PRMS unmodified in what it computes and writes
(pws-prms-bench)::

    python -c "from prms_oracle import released; \
        released.build_variants('5.2.1', ['release_single'], portability=True)"

Not run in CI and not part of any key (oracle_key.CONVERTER_EXCLUDE).
The control's own ``output/`` is removed by each run, as a normal run
removes it.
"""

import argparse
import difflib
import hashlib
import pathlib as pl
import re
import shutil
import urllib.request
import zipfile
from collections import Counter

import netCDF4 as nc4
import numpy as np

from . import build, run
from .compare import ATOL_SCALE, diff_stats
from .convert import convert_csvs
from .declvar_scan import _join_continuations
from .generate import control_path
from .metadata import provenance_attrs
from .prms_file import ControlFile

_USGS = "https://water.usgs.gov/water-resources/software/PRMS"
RELEASES = {
    "5.2.1": f"{_USGS}/prms_5.2.1_linux.zip",
    "5.2.1.1": f"{_USGS}/prms_5.2.1.1_linux.zip",
}
#: sha256 of each zip as fetched (macos-arm64; 5.2.1 on 2026-10-21,
#: 5.2.1.1 on 2026-11-09, both 70,731,044 bytes); fetch() refuses a
#: download that differs, so "release" stays the file these digests name.
#: To add a release: put its URL in RELEASES and run fetch(<version>),
#: which downloads and stops with a ValueError naming the digest; record
#: it here (with the date and byte count) and run again to extract.
#: The 5.2.1.1 zip as served fails its own CRC on
#: doc/glacier_2016_VanBeusekom.pdf, so fetch() extracts src/ only.
RELEASE_SHA256 = {
    "5.2.1": "529881883010094398b8c695fa09f38841e1184e1d62016fcb5d40d6e25680a6",
    "5.2.1.1": "d85f65fcb06dea2b9edda5e97818be81b75634ca90c1828cfe672261ba64b2de",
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
#: the oracle's csv writers, overlaid so the release writes G0 (full
#: precision) like the oracle instead of F0.x / ES10.3 (2-5 digits);
#: overlay_patch checks they differ from the release in FORMAT lines only
OUTPUT_FILES = ("prms/nhru_summary.f90", "prms/nsegment_summary.f90")

#: variant -> (source tree, double precision). Trees: "release" is the
#: zip's src/ with BUILD_FILES (and PORTABILITY_FILES) overlaid, csv
#: writers as released; "release_g0" adds OUTPUT_FILES; "oracle" is
#: prms_src/<version>/
VARIANTS = {
    "release_single": ("release", False),
    "release_double": ("release", True),
    "release_g0_single": ("release_g0", False),
    "release_g0_double": ("release_g0", True),
    "oracle_single": ("oracle", False),
    "oracle_double": ("oracle", True),
}
#: (title, ref variant, new variant); the g0 variants only, so both
#: sides write G0 and every difference is in the computed value
COMPARISONS = (
    (
        (
            "Q2: release_g0 single precision (as shipped, G0 writers) vs "
            "oracle double"
        ),
        "release_g0_single",
        "oracle_double",
    ),
    (
        "Q1 code changes alone: release_g0 double vs oracle double",
        "release_g0_double",
        "oracle_double",
    ),
    (
        "Q8: precision alone, oracle single vs oracle double",
        "oracle_single",
        "oracle_double",
    ),
    (
        "precision alone in the released code, release_g0 single vs double",
        "release_g0_single",
        "release_g0_double",
    ),
)
#: the variants the probe builds and runs
PROBE_VARIANTS = tuple(
    dict.fromkeys(vv for _, ref, new in COMPARISONS for vv in (ref, new))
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
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    expected = RELEASE_SHA256.get(version)
    if expected is None:
        # a new release: record its digest by hand (RELEASE_SHA256)
        raise ValueError(
            f"{zip_path}: sha256 {digest}; no RELEASE_SHA256 entry for "
            f"{version}. Add it and rerun to extract"
        )
    if digest != expected:
        raise ValueError(
            f"{zip_path}: sha256 {digest}, expected {expected} "
            "(RELEASE_SHA256); delete the file to re-download"
        )
    # .extracted holds the zip's digest and is written only after a
    # complete extraction. A tree without it (an interrupted extract, or
    # one left by the earlier extractall, which stopped at 5.2.1.1's
    # corrupt doc/ PDF) is removed and extracted again.
    done = extract_dir / ".extracted"
    if not (done.exists() and done.read_text() == digest):
        if extract_dir.exists():
            shutil.rmtree(extract_dir)
        with zipfile.ZipFile(zip_path) as zz:
            # src/ at any depth: doc/ is not needed and, in 5.2.1.1,
            # not intact
            zz.extractall(
                extract_dir,
                members=[
                    nn for nn in zz.namelist() if "src" in nn.split("/")[:-1]
                ],
            )
        done.write_text(digest)
    for src in sorted(extract_dir.rglob("src")):
        if (src / "prms").is_dir() and (src / "mmf").is_dir():
            return src
    raise FileNotFoundError(f"no src/ with prms/ and mmf/ in {extract_dir}")


def overlay_files(portability: bool, g0: bool) -> tuple[str, ...]:
    return (
        BUILD_FILES
        + (PORTABILITY_FILES if portability else ())
        + (OUTPUT_FILES if g0 else ())
    )


def overlay_patch(version: str) -> str:
    """Unified diff, release -> oracle, of OUTPUT_FILES: the provenance
    of the one source change the release build carries. Raises if a
    changed line is not a FORMAT statement, so the overlay cannot
    silently bring in a computational change. Trailing whitespace is
    ignored (the oracle's copies lost some)."""
    src = fetch(version)
    oracle = build.SRC_DIR / build.SOURCES[version]
    out = []
    for name in OUTPUT_FILES:
        aa, bb = (
            [
                ll.rstrip() + "\n"
                for ll in (dd / name).read_text(errors="replace").splitlines()
            ]
            for dd in (src, oracle)
        )
        diff = list(
            difflib.unified_diff(
                aa, bb, f"release/{name}", f"oracle/{name}", n=0
            )
        )
        changed = [
            ll
            for ll in diff[2:]
            if ll[0] in "+-" and not ll.startswith(("+++", "---"))
        ]
        bad = [ll for ll in changed if "FORMAT" not in ll]
        if bad:
            raise ValueError(f"{name}: non-FORMAT change in overlay: {bad}")
        out += diff
    return "".join(out)


def release_tree(
    version: str, portability: bool = False, g0: bool = False
) -> pl.Path:
    """A fresh copy of the release source with the oracle's files
    overlaid (overlay_files), rebuilt from the zip on every call so an
    earlier call's overlay cannot linger. ``g0`` adds OUTPUT_FILES
    (tree ``release_g0``); without it the csv writers are as released
    (tree ``release``)."""
    name = "release_g0" if g0 else "release"
    if g0:
        overlay_patch(version)  # the FORMAT-only guard
    tree = RELEASED_DIR / f"{build.SOURCES[version]}_{name}"
    if tree.exists():
        shutil.rmtree(tree)
    shutil.copytree(fetch(version), tree)
    oracle = build.SRC_DIR / build.SOURCES[version]
    for name in overlay_files(portability, g0):
        shutil.copy(oracle / name, tree / name)
    return tree


def build_variants(
    version: str,
    variants=PROBE_VARIANTS,
    force: bool = False,
    portability: bool = False,
) -> dict[str, pl.Path]:
    """bin/ binaries for ``variants`` (VARIANTS keys), compiling the
    missing ones (all of them with ``force``) from their trees."""
    unknown = [vv for vv in variants if vv not in VARIANTS]
    if unknown:
        raise ValueError(
            f"unknown variants {unknown}; VARIANTS: {list(VARIANTS)}"
        )
    trees = {}
    exes = {}
    for variant in variants:
        tree, dbl = VARIANTS[variant]
        binary = build.BIN_DIR / (
            f"prms_{version}_{build.platform_tag()}_{variant}"
            f"{build.exe_suffix()}"
        )
        if force or not binary.exists():
            if tree not in trees:
                trees[tree] = (
                    build.SRC_DIR / build.SOURCES[version]
                    if tree == "oracle"
                    else release_tree(
                        version, portability, g0=tree == "release_g0"
                    )
                )
            build.compile_tree(trees[tree], binary, dbl=dbl)
        exes[variant] = binary
    return exes


def variant_attrs(
    control: ControlFile, variant: str, portability: bool
) -> dict[str, str]:
    """provenance_attrs with model_source and model_build saying what
    this probe variant actually is; the default would claim the oracle's
    double-precision build of the modified source for every variant."""
    version = build.source_for(control.executable_desc)
    tree, dbl = VARIANTS[variant]
    attrs = provenance_attrs(control)
    if tree == "release_g0":
        attrs["model_source"] = (
            f"{RELEASES[version]} src/ with the oracle's "
            f"{', '.join(overlay_files(portability, g0=True))} overlaid "
            f"(prms_src/released_comparison/overlay_{version}.patch)"
        )
    elif tree == "release":
        attrs["model_source"] = (
            f"{RELEASES[version]} src/ unmodified in what it computes "
            f"and writes; the oracle's "
            f"{', '.join(overlay_files(portability, g0=False))} overlaid "
            "(build and portability only); csv writers as released, "
            "F0.2-F0.5 / ES10.3 (2-5 decimals or 4 significant digits)"
        )
    if not dbl:
        attrs["model_build"] = attrs["model_build"].replace(
            build.PRMS_BUILD, "make, single precision (as USGS ships)"
        )
    attrs["probe_variant"] = variant
    return attrs


def run_variant(
    control: ControlFile,
    exe: pl.Path,
    variant: str,
    portability: bool,
    workers=None,
) -> pl.Path:
    """Run and convert into ``output_probe_<variant>/``."""
    run.run_model(exe, control)
    dest = control.path.parent / f"output_probe_{variant}"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.move(control.output_dir, dest)
    convert_csvs(
        control,
        output_dir=dest,
        workers=workers,
        global_attrs=variant_attrs(control, variant, portability),
    )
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
    "cascade",
    "climate_hru",
    "precip",
    "temp",
    "soltab",
    "solrad",
    "ddsolrad",
    "ccsolrad",
    "transp",
    "transp_tindex",
    "transp_frost",
    "potet",
    "potet_jh",
    "potet_pt",
    "potet_pm",
    "intcp",
    "snowcomp",
    "glacr",
    "srunoff",
    "soilzone",
    "gwflow",
    "strmflow",
    "routing",
    "muskingum",
    "stream_temp",
    "basin",
)
_MODULE_ALIAS = {"et": "potet"}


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
    threshold: float = 1e-2,
) -> dict:
    """Where the two runs first part, HRU by HRU: the first day on
    which any HRU variable differs by more than ``threshold`` relative
    to max(|ref|, |new|) and by more than ``ATOL_SCALE * max|ref|``
    absolute (compare.diff_stats's floor), and which variables jump on
    that day.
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
            diff > ATOL_SCALE * np.abs(aa).max()
        )
        first[name] = np.where(big.any(axis=0), big.argmax(axis=0), -1)
    names = list(first)
    if not names:
        raise ValueError(
            f"{ref_dir} and {new_dir} share no variable on nhm_id; nothing "
            "to locate"
        )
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


def _divergence_lines(dv: dict) -> list[str]:
    if not dv["diverged"]:
        return ["No HRU differs beyond the threshold."]
    fd = dv["first_day"]
    lines = [
        (
            f"{dv['diverged']} of {dv['nhru']} HRUs diverge beyond 1 % "
            "(same absolute floor as the tables); first day index min "
            f"{fd.min()}, median {int(np.median(fd))}, max {fd.max()}."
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
    modules = variable_modules(version)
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
            f"{', '.join(overlay_files(portability, g0=True))} overlaid; "
            "the two "
            "csv writers differ from the release's in FORMAT lines only "
            f"(overlay_{version}.patch), so both trees write G0, every "
            "digit, and every difference below is in the computed value. "
            "Each comparison: new against ref, over every element of "
            "every variable both runs produced; max rel is over elements "
            "where ref is nonzero; the two counts also require an "
            f"absolute difference above {ATOL_SCALE:g} times the "
            "variable's largest |ref| (about ten single-precision epsilons "
            "of its own scale), so values that are zero in both runs to "
            "within precision do not count. Rows sorted by the rel > 1 % "
            "count."
        ),
    ]
    for title, ref, new in COMPARISONS:
        names = sorted(
            {pp.stem for pp in dirs[ref].glob("*.nc")}
            & {pp.stem for pp in dirs[new].glob("*.nc")}
        )
        stats = [
            diff_stats(nn, dirs[ref] / f"{nn}.nc", dirs[new] / f"{nn}.nc")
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
            first_divergence(dirs[ref], dirs[new], modules)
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
            vv: control.path.parent / f"output_probe_{vv}"
            for vv in PROBE_VARIANTS
        }
        missing = [str(dd) for dd in dirs.values() if not dd.is_dir()]
        if missing:
            raise SystemExit(f"--no-run but missing: {missing}")
    else:
        exes = build_variants(
            version, PROBE_VARIANTS, args.force, args.portability
        )
        dirs = {
            variant: run_variant(
                control, exe, variant, args.portability, args.workers
            )
            for variant, exe in exes.items()
        }
    text = report(control, dirs, args.portability)
    print(text)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text)
        patch = args.report.with_name(f"overlay_{version}.patch")
        patch.write_text(overlay_patch(version))
        print(f"wrote {args.report} and {patch}")


if __name__ == "__main__":
    main()
