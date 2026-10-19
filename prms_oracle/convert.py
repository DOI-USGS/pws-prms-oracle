"""Convert one PRMS/GSFLOW run's output directory to netCDF.

Replaces pywatershed ``test_data/generate/convert_prms_output_to_nc.py``
+ ``prms_convert_to_netcdf.py`` minus the derived variables (those stay
with the consumers; PLAN.md "Pipeline").
"""

import pathlib as pl
from concurrent.futures import ProcessPoolExecutor

from .csv_to_nc import csv_to_netcdf
from .metadata import VariableTable
from .prms_file import ControlFile, ParameterFile
from .soltab import load_soltab_csvs, load_soltab_debug, soltab_to_netcdf

# PRMS output names -> the names consumers use. seg_depth and seg_width
# are BOTH parameter and variable names in PRMS; the flow-dependent
# variables are renamed.
RENAME_VARS = {
    "seg_area": "seg_flow_area",
    "seg_depth": "seg_flow_depth",
    "seg_velocity": "seg_flow_velocity",
    "seg_width": "seg_flow_width",
    "strm_seg_in": "stream_seg_in",
}
# these keep the original-name file AND get a renamed copy
COPY_VARS = {"hru_hortn_cascflow": "hru_horton_cascflow"}
SKIP_CSVS = {"stats"}


def _convert_one(args):
    csv_path, nc_path, var_name, version, control_path = args
    control = ControlFile(control_path)
    variables = VariableTable(version, control)
    csv_to_netcdf(csv_path, nc_path, variables, var_name=var_name)
    return nc_path


def csv_jobs(control: ControlFile, output_dir: pl.Path | None = None):
    output_dir = output_dir or control.output_dir
    jobs = []
    for csv_path in sorted(output_dir.glob("*.csv")):
        name = csv_path.stem
        if name in SKIP_CSVS:
            continue
        out_name = RENAME_VARS.get(name, name)
        jobs.append((csv_path, output_dir / f"{out_name}.nc", out_name))
        if name in COPY_VARS:
            copy = COPY_VARS[name]
            jobs.append((csv_path, output_dir / f"{copy}.nc", copy))
    return jobs


def convert_csvs(
    control: ControlFile, output_dir: pl.Path | None = None, workers=None
):
    version = VariableTable.for_control(control).version
    jobs = [
        (csv, nc, name, version, control.path)
        for csv, nc, name in csv_jobs(control, output_dir)
    ]
    if workers == 0:
        return [_convert_one(jj) for jj in jobs]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(_convert_one, jobs))


def convert_soltab(control: ControlFile, output_dir: pl.Path | None = None):
    output_dir = output_dir or control.output_dir
    domain_dir = control.path.parent
    debug_name = (
        "soltab_debug_5.2.1.1"
        if "5.2.1.1" in control.executable_desc
        else "soltab_debug"
    )
    if (domain_dir / debug_name).exists():
        tables = load_soltab_debug(domain_dir / debug_name)
    elif (domain_dir / "soltab_sunhrs.csv").exists():
        tables = load_soltab_csvs(domain_dir)
    else:
        raise FileNotFoundError(f"no soltab output found in {domain_dir}")
    nhm_ids = ParameterFile(control.parameter_file).coordinate("nhm_id")
    soltab_to_netcdf(
        tables, output_dir, nhm_ids, VariableTable.for_control(control)
    )


def convert_run(control_path: pl.Path, workers=None, soltab: bool = True):
    control = ControlFile(control_path)
    written = convert_csvs(control, workers=workers)
    if soltab:
        convert_soltab(control)
    return written
