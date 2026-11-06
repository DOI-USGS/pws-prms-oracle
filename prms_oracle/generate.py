"""Build -> run -> convert for one (domain, control), or every one.

    python -m prms_oracle.generate drb_2yr nhm [--workers N] [--log]
                                               [--keep-csvs] [--force]
    python -m prms_oracle.generate --all [...]   # every (domain, control)

Replaces pywatershed's ``autotest/generate_test_data.py`` (minus the
derived variables, which stay with the consumers). A control whose
name contains ``make_cbh_only`` generates the domain's CBH netCDF files
and converts nothing else; the other controls of such a domain require
those files to exist.

Once check_outputs passes, the keys are written beside the answers
(``<domain>/.oracle_ikey``, ``<output dir>/.oracle_okey``; for a
make_cbh_only control ``<domain>/.oracle_okey``, beside the CBH netCDFs)
and every file an asset packs is made read-only; a rerun makes them
writable again first.

A control whose okey marker already holds this tree's okey, with every
file the asset packs present, is up to date and is not rerun (``--force``
reruns it); the csv cleanup still applies.

Of PRMS's csv files only convert.KEPT_CSVS stay beside the netCDFs
(``--keep-csvs`` keeps them all).
"""

import argparse
import pathlib as pl

from . import build, publish, run
from .cbh import cbh_to_netcdf
from .convert import (
    KEPT_CSVS,
    check_outputs,
    convert_csvs,
    convert_soltab,
    expected_files,
    move_soltab_debug,
)
from .metadata import VariableTable, provenance_attrs
from .oracle_key import (
    GENERATED_CBH,
    IKEY_MARKER,
    OKEY_MARKER,
    all_simulations,
    asset_names,
)
from .prms_file import ControlFile, ParameterFile

REPO_ROOT = pl.Path(__file__).parents[1]
DOMAINS_DIR = REPO_ROOT / "domains"
CBH_DAY_FILES = ["precip.day", "tmax.day", "tmin.day"]
CBH_NC_FILES = ["prcp.nc", "tmax.nc", "tmin.nc"]
# WRITE_CLIMATE also writes these; only the three above are kept
CBH_DAY_UNUSED = ["potet.day", "swrad.day", "transp.day"]


def control_path(domain: str, control: str) -> pl.Path:
    path = DOMAINS_DIR / domain / f"{control}.control"
    if not path.exists():
        raise FileNotFoundError(path)
    return path


def convert_cbh(control: ControlFile) -> None:
    domain_dir = control.path.parent
    params = ParameterFile(control.parameter_file)
    nhm_ids = params.hru_ids()
    variables = VariableTable.for_control(control)
    for day_file, nc_file in zip(CBH_DAY_FILES, CBH_NC_FILES):
        run.make_writable(domain_dir / nc_file)
        cbh_to_netcdf(
            domain_dir / day_file,
            domain_dir / nc_file,
            nhm_ids,
            variables,
            global_attrs=provenance_attrs(control),
        )
        print(f"wrote {domain_dir / nc_file}", flush=True)
    for name in CBH_DAY_UNUSED:
        (domain_dir / name).unlink(missing_ok=True)
    run.protect(domain_dir / name for name in CBH_NC_FILES)


def _write_marker(path: pl.Path, key: str) -> pl.Path:
    run.make_writable(path)
    path.write_text(key + "\n")
    return path


def _okey_marker(control: ControlFile) -> pl.Path:
    """Beside the control's answers: its output directory, or the domain
    directory for a make_cbh_only control (its answers are the CBH)."""
    if "make_cbh_only" in control.path.stem:
        return control.path.parent / OKEY_MARKER
    return control.output_dir / OKEY_MARKER


def answer_files(control: ControlFile) -> list[pl.Path]:
    if "make_cbh_only" in control.path.stem:
        return [control.path.parent / name for name in GENERATED_CBH]
    return [control.output_dir / name for name in expected_files(control)]


def write_markers(domain: str, control: ControlFile) -> list[pl.Path]:
    """The ikey beside the inputs and the okey beside the answers
    (oracle_key module docstring). Every control of a domain rewrites
    the same ikey."""
    names = asset_names(domain, control.path.stem)
    return [
        _write_marker(control.path.parent / IKEY_MARKER, names["ikey"]),
        _write_marker(_okey_marker(control), names["okey"]),
    ]


def up_to_date(control: ControlFile, okey: str) -> bool:
    """The okey marker holds this tree's okey and every file the asset
    packs is present: generate wrote the marker last, after
    check_outputs, so the answers are complete for that key."""
    marker = _okey_marker(control)
    if not marker.exists() or marker.read_text().strip() != okey:
        return False
    return all(path.exists() for path in answer_files(control))


def remove_extra_csvs(control: ControlFile) -> None:
    for csv in control.output_dir.glob("*.csv"):
        if csv.name not in KEPT_CSVS:
            csv.unlink()


def generate(
    domain: str,
    control_name: str,
    workers: int | None = None,
    log: bool = False,
    keep_csvs: bool = False,
    force: bool = False,
) -> ControlFile:
    control = ControlFile(control_path(domain, control_name))
    domain_dir = control.path.parent
    makes_cbh = "make_cbh_only" in control.path.stem
    okey = asset_names(domain, control_name)["okey"]
    if not force and up_to_date(control, okey):
        print(f"{domain} {control_name}: okey {okey} present; not regenerated")
        if not keep_csvs and not makes_cbh:
            remove_extra_csvs(control)
        return control
    cbh_controls = sorted(domain_dir.glob("*make_cbh_only*.control"))
    if not makes_cbh and cbh_controls:
        missing = [ff for ff in CBH_NC_FILES if not (domain_dir / ff).exists()]
        if missing:
            # the make_cbh_only control was skipped as already published
            cbh_control = cbh_controls[0].stem
            print(
                f"{domain}: CBH files {missing} missing; fetching the "
                f"published {cbh_control} outputs",
                flush=True,
            )
            publish.fetch_outputs(domain, cbh_control)

    exe = build.ensure_exe(control.executable_desc)
    run.run_model(exe, control, log=log)

    if makes_cbh:
        convert_cbh(control)
        run.protect(write_markers(domain, control))
        return control

    written = convert_csvs(control, workers=workers)
    print(f"converted {len(written)} csv files -> {control.output_dir}")
    if control.writes_soltab:
        move_soltab_debug(control)
        convert_soltab(control)
    else:
        print(f"{control.path.name}: print_debug is not 5, no solar tables")
    check_outputs(control)
    if not keep_csvs:
        remove_extra_csvs(control)
    run.protect(answer_files(control) + write_markers(domain, control))
    return control


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("domain", nargs="?")
    parser.add_argument(
        "control", nargs="?", help="control file stem, e.g. nhm"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="every (domain, control), in run order; up-to-date ones skip",
    )
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--log", action="store_true", help="keep model stdout")
    parser.add_argument(
        "--keep-csvs",
        action="store_true",
        help="keep every PRMS csv, not only the four the asset packs",
    )
    parser.add_argument(
        "--force", action="store_true", help="rerun an up-to-date control"
    )
    args = parser.parse_args(argv)
    if args.all == (args.domain is not None and args.control is not None):
        parser.error("give either DOMAIN CONTROL or --all")
    sims = all_simulations() if args.all else [(args.domain, args.control)]
    for domain, control in sims:
        generate(
            domain,
            control,
            args.workers,
            args.log,
            args.keep_csvs,
            args.force,
        )


if __name__ == "__main__":
    main()
