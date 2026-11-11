"""Regenerate a published answer set and compare it with its asset.

    python -m prms_oracle.reproduce hru_1 nhm
    python -m prms_oracle.reproduce drb_2yr     # every control, run order

README "Reproducing a published answer set", steps 2-4, in one command.
For each control: the outputs asset named by this tree's key must be
published; the control is rerun (``generate --force``, which overwrites
the local answers); the asset is downloaded and every file in it is
compared with the regenerated one -- a netCDF with
compare.compare_files (exact on values, dtype, coordinates, chunking
and variable attributes), every other file (the kept csvs,
soltab_debug, the key marker) byte for byte. A file that differs, or
is on one side only, fails the control and the exit status is 1.
Byte-identical netCDFs are counted and reported, not required.

``gh`` reads the release of ``GITHUB_REPOSITORY``, else of the clone's
default remote (publish._gh). The workflow
``.github/workflows/reproduce.yaml`` runs this on the three platforms.

Not part of any key (oracle_key.CONVERTER_EXCLUDE): it cannot change
an answer.
"""

import argparse
import filecmp
import pathlib as pl
import tarfile
import tempfile

import netCDF4 as nc4

from . import publish
from .compare import compare_files
from .generate import _okey_marker, answer_files, generate
from .oracle_key import asset_names, domain_controls


def _variable(path: pl.Path) -> str:
    """The data variable of an answer netCDF: its one two-dimensional
    variable (the others are its coordinates)."""
    with nc4.Dataset(path) as ds:
        (name,) = [nn for nn, vv in ds.variables.items() if vv.ndim == 2]
    return name


def compare_answers(
    ref_dir: pl.Path, new_files: list[pl.Path]
) -> tuple[list[str], int, int]:
    """Compare the files of an unpacked asset (``ref_dir``) with the
    regenerated ``new_files``, by file name. Returns the problems, one
    line each, the number of files compared and how many of those are
    byte-identical."""
    ref_names = {pp.name for pp in ref_dir.iterdir() if pp.is_file()}
    new_by_name = {pp.name: pp for pp in new_files}
    problems = [
        f"{name}: in the asset, not regenerated"
        for name in sorted(ref_names - set(new_by_name))
    ] + [
        f"{name}: regenerated, not in the asset"
        for name in sorted(set(new_by_name) - ref_names)
    ]
    both = sorted(ref_names & set(new_by_name))
    same_bytes = 0
    for name in both:
        ref, new = ref_dir / name, new_by_name[name]
        identical = filecmp.cmp(ref, new, shallow=False)
        same_bytes += identical
        if name.endswith(".nc"):
            problem = compare_files(_variable(ref), ref, new)
            if problem:
                problems.append(problem)
        elif not identical:
            problems.append(f"{name}: bytes differ")
    return problems, len(both), same_bytes


def reproduce(domain: str, control_name: str) -> list[str]:
    """Problems found, one line each; empty when the published answers
    were reproduced."""
    asset = asset_names(domain, control_name)["outputs_asset"]
    if asset not in publish.release_assets(domain):
        problems = [f"{asset}: not published for this tree's key"]
        print(f"{domain} {control_name}: {problems[0]}", flush=True)
        return problems
    control = generate(domain, control_name, force=True)
    marker = _okey_marker(control)
    with tempfile.TemporaryDirectory() as tmp:
        publish._gh(
            "release", "download", domain, "--pattern", asset, "--dir", tmp
        )
        unpacked = pl.Path(tmp) / "unpacked"
        with tarfile.open(pl.Path(tmp) / asset) as tar:
            tar.extractall(unpacked, filter="data")
        # asset layout (publish.pack_outputs): <domain>/<output dir>/,
        # or <domain>/ itself for a make_cbh_only control
        ref_dir = unpacked / domain
        if marker.parent != control.path.parent:
            ref_dir = ref_dir / marker.parent.name
        problems, compared, same_bytes = compare_answers(
            ref_dir, answer_files(control) + [marker]
        )
    print(
        f"{domain} {control_name}: {compared} files compared with {asset}; "
        f"{same_bytes} byte-identical; {len(problems)} problems",
        flush=True,
    )
    for line in problems:
        print("  ", line, flush=True)
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("domain")
    parser.add_argument(
        "control",
        nargs="?",
        help="control file stem, e.g. nhm; default: every control of "
        "the domain, in run order",
    )
    args = parser.parse_args(argv)
    controls = [args.control] if args.control else domain_controls(args.domain)
    failed = [cc for cc in controls if reproduce(args.domain, cc)]
    if failed:
        raise SystemExit(f"{args.domain} not reproduced: {', '.join(failed)}")
    print(f"{args.domain} reproduced: {', '.join(controls)}")


if __name__ == "__main__":
    main()
