"""Convert one PRMS/GSFLOW run's output directory to netCDF.

Replaces pywatershed ``test_data/generate/convert_prms_output_to_nc.py``
+ ``prms_convert_to_netcdf.py`` minus the derived variables (those stay
with the consumers; README.md "Getting the answers").
"""

import pathlib as pl
import shutil
from concurrent.futures import ProcessPoolExecutor

from .csv_to_nc import csv_to_netcdf
from .metadata import VariableTable, provenance_attrs
from .prms_file import ControlFile, ParameterFile
from .soltab import VARIABLES as SOLTAB_VARIABLES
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
# PRMS csv kept beside the netCDF and packed: pywatershed tests its csv
# reader against PRMS's own csv output (generate deletes the rest
# unless --keep-csvs). Every control except make_cbh_only declares all four.
KEPT_CSVS = ("hru_ppt.csv", "intcp_stor.csv", "potet.csv", "gwres_stor.csv")
# PRMS writes its solar tables (print_debug 5) beside the control file as
# soltab_debug / soltab_debug_5.2.1.1; generate moves the file into the
# output directory under this one name and packs it.
SOLTAB_DEBUG = "soltab_debug"


def _convert_one(args):
    csv_path, nc_path, var_name, version, control_path, global_attrs = args
    control = ControlFile(control_path)
    variables = VariableTable(version, control)
    csv_to_netcdf(
        csv_path,
        nc_path,
        variables,
        global_attrs=global_attrs,
        var_name=var_name,
    )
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
    control: ControlFile,
    output_dir: pl.Path | None = None,
    workers=None,
    global_attrs: dict[str, str] | None = None,
):
    """``global_attrs`` (default provenance_attrs(control), computed once
    here rather than per csv) go on every file; released.py passes each
    probe variant's own, as the default describes the oracle's build."""
    version = VariableTable.for_control(control).version
    attrs = global_attrs or provenance_attrs(control)
    jobs = [
        (csv, nc, name, version, control.path, attrs)
        for csv, nc, name in csv_jobs(control, output_dir)
    ]
    if workers == 0:
        return [_convert_one(jj) for jj in jobs]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(_convert_one, jobs))


def move_soltab_debug(
    control: ControlFile, output_dir: pl.Path | None = None
) -> pl.Path | None:
    """Move PRMS's soltab_debug[_5.2.1.1] from the domain directory to
    ``<output_dir>/soltab_debug``; None when PRMS wrote none."""
    output_dir = output_dir or control.output_dir
    debug_name = (
        "soltab_debug_5.2.1.1"
        if "5.2.1.1" in control.executable_desc
        else "soltab_debug"
    )
    src = control.path.parent / debug_name
    if not src.exists():
        return None
    dest = output_dir / SOLTAB_DEBUG
    dest.unlink(missing_ok=True)
    shutil.move(src, dest)
    return dest


def convert_soltab(control: ControlFile, output_dir: pl.Path | None = None):
    output_dir = output_dir or control.output_dir
    domain_dir = control.path.parent
    if (output_dir / SOLTAB_DEBUG).exists():
        tables = load_soltab_debug(output_dir / SOLTAB_DEBUG)
    elif (domain_dir / "soltab_sunhrs.csv").exists():
        tables = load_soltab_csvs(domain_dir)
    else:
        raise FileNotFoundError(f"no soltab output found in {domain_dir}")
    nhm_ids = ParameterFile(control.parameter_file).hru_ids()
    soltab_to_netcdf(
        tables,
        output_dir,
        nhm_ids,
        VariableTable.for_control(control),
        global_attrs=provenance_attrs(control),
    )


def expected_netcdfs(control: ControlFile) -> set[str]:
    """The netCDF files a run of ``control`` must produce: one per
    declared nhru/nsegment output variable (renamed and copied as above)
    and, when print_debug is DEBUG_SOLTAB, the three solar tables. PRMS
    stops on an undeclared variable name, so declared means written."""
    if not control.daily_summaries:
        raise NotImplementedError(
            f"{control.path}: only daily summary output (nhruOut_freq and "
            "nsegmentOut_freq 1) is supported"
        )
    names = set()
    for var in control.nhru_out_vars + control.nsegment_out_vars:
        names.add(RENAME_VARS.get(var, var))
        if var in COPY_VARS:
            names.add(COPY_VARS[var])
    if control.writes_soltab:
        names.update(SOLTAB_VARIABLES)
    return {f"{name}.nc" for name in names}


def expected_files(control: ControlFile) -> set[str]:
    """Everything an answer set holds besides its key marker: the
    netCDFs, the kept csvs and, when PRMS wrote it, soltab_debug."""
    names = expected_netcdfs(control) | set(KEPT_CSVS)
    if control.writes_soltab:
        names.add(SOLTAB_DEBUG)
    return names


def check_outputs(control: ControlFile, output_dir: pl.Path | None = None):
    """Raise unless every expected file is in the output directory (a
    missing file would otherwise publish silently)."""
    output_dir = output_dir or control.output_dir
    missing = sorted(
        name
        for name in expected_files(control)
        if not (output_dir / name).exists()
    )
    if missing:
        raise FileNotFoundError(
            f"{output_dir}: {len(missing)} expected files missing: "
            + ", ".join(missing)
        )


def convert_run(control_path: pl.Path, workers=None):
    control = ControlFile(control_path)
    written = convert_csvs(control, workers=workers)
    if control.writes_soltab:
        move_soltab_debug(control)
        convert_soltab(control)
    check_outputs(control)
    return written
