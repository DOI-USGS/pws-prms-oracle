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
import shutil
import urllib.request
import zipfile

from . import build, run
from .compare import diff_stats
from .convert import convert_csvs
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
            "produced; max rel and the two counts are over elements "
            "where ref is nonzero. Rows sorted by the rel > 1 % count."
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
    args = parser.parse_args(argv)

    control = ControlFile(control_path(args.domain, args.control))
    version = build.source_for(control.executable_desc)
    if version is None:
        raise SystemExit(f"{control.path}: GSFLOW has no released source here")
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
