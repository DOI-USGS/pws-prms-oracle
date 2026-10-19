"""Build -> run -> convert for one domain x control.

    python -m prms_oracle.generate drb_2yr nhm [--workers N] [--log]
                                               [--remove-csvs]

Replaces pywatershed's ``autotest/generate_test_data.py`` (minus the
derived variables, which stay with the consumers). A control whose
name contains ``make_cbh_only`` generates the domain's CBH netCDF files
and converts nothing else; the other controls of such a domain require
those files to exist.
"""

import argparse
import pathlib as pl
import warnings

import numpy as np

from . import build, publish, run
from .cbh import cbh_to_netcdf
from .convert import convert_csvs, convert_soltab
from .metadata import VariableTable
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
    nhm_ids = params.coordinate("nhm_id")
    if nhm_ids is None:
        # no NHM ids (gridded sagehen): pywatershed's cbh_utils writes
        # 0-based indices under the name nhm_id; reproduce that
        nhm_ids = np.arange(params.dimensions["nhru"])
    variables = VariableTable.for_control(control)
    for day_file, nc_file in zip(CBH_DAY_FILES, CBH_NC_FILES):
        cbh_to_netcdf(
            domain_dir / day_file, domain_dir / nc_file, nhm_ids, variables
        )
        print(f"wrote {domain_dir / nc_file}", flush=True)
    for name in CBH_DAY_UNUSED:
        (domain_dir / name).unlink(missing_ok=True)


def generate(
    domain: str,
    control_name: str,
    workers: int | None = None,
    log: bool = False,
    remove_csvs: bool = False,
) -> ControlFile:
    control = ControlFile(control_path(domain, control_name))
    domain_dir = control.path.parent
    makes_cbh = "make_cbh_only" in control.path.stem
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
        return control

    written = convert_csvs(control, workers=workers)
    print(f"converted {len(written)} csv files -> {control.output_dir}")
    try:
        convert_soltab(control)
    except FileNotFoundError as err:
        warnings.warn(str(err), stacklevel=2)
    if remove_csvs:
        for csv in control.output_dir.glob("*.csv"):
            csv.unlink()
    return control


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("domain")
    parser.add_argument("control", help="control file stem, e.g. nhm")
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--log", action="store_true", help="keep model stdout")
    parser.add_argument("--remove-csvs", action="store_true")
    args = parser.parse_args(argv)
    generate(
        args.domain, args.control, args.workers, args.log, args.remove_csvs
    )


if __name__ == "__main__":
    main()
