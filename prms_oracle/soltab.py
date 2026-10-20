"""PRMS solar-table debug output -> netCDF (soltab_potsw,
soltab_horad_potsw, soltab_sunhrs).

Verbatim from pywatershed ``utils/prms5util.py``. The repo's PRMS 5.2.1
writes ``soltab_debug`` (one file, all three tables) when ``print_debug``
is 5; PRMS 5.2.1.1 writes ``soltab_debug_5.2.1.1``; GSFLOW 2.4.0 writes
three csv files (``soltab_sunhrs.csv`` etc.).
"""

import pathlib as pl

import netCDF4 as nc4
import numpy as np
import pandas as pd

from .metadata import VariableTable

VARIABLES = ["soltab_potsw", "soltab_horad_potsw", "soltab_sunhrs"]

# The one exception to metadata-from-source: these tables are internal
# arrays, printed only by the debug patch. soltab.f90 carries their
# declvar calls COMMENTED OUT (potsw, horad_potsw -- text verbatim from
# there); sunhrs never had one (pywatershed's wording).
SOLTAB_ATTRS = {
    "soltab_potsw": {
        "desc": "Potential solar radiation for each Julian Day, for each HRU",
        "dims": "ndays,nhru",
        "type": "float64",
        "units": "Langleys",
    },
    "soltab_horad_potsw": {
        "desc": (
            "Potential solar radiation on a horizontal plane for each "
            "Julian Day, for each HRU"
        ),
        "dims": "ndays,nhru",
        "type": "float64",
        "units": "Langleys",
    },
    "soltab_sunhrs": {
        "desc": "The number of hours of potential direct sunlight",
        "dims": "ndays,nhru",
        "type": "float64",
        "units": "hours",
    },
}


def load_soltab_debug(file_path: pl.Path) -> dict[str, np.ndarray]:
    """Parse the single ``soltab_debug`` file -> {var: (366, nhru)}."""
    width = 17
    slices = [slice(ii * width, (ii + 1) * width) for ii in range(13)]
    not_data = ["", "\n"]
    keys = {
        " ***Soltab_sunhrs***": "soltab_sunhrs",
        " ***Soltab_potsw***": "soltab_potsw",
        " ***Soltab_horad_potsw***": "soltab_horad_potsw",
    }
    data_list: list[dict] = []
    with file_path.open("r") as file_open:
        for ll in file_open:
            if ll.startswith(" HRU:"):
                data_list.append({})
                key = None
            elif ll.rstrip("\n") in keys:
                key = keys[ll.rstrip("\n")]
                data_list[-1][key] = []
                accum_count = 0
            else:
                # two trailing lines at the end of the file are not data
                accum_count += 1
                if accum_count > 29:
                    continue
                str_vals = [ll[sl] for sl in slices]
                data_list[-1][key] += [
                    float(ss) for ss in str_vals if ss not in not_data
                ]
    n_hru = len(data_list)
    result = {vv: np.zeros((366, n_hru)) for vv in VARIABLES}
    for hh, per_hru in enumerate(data_list):
        for vv in VARIABLES:
            if len(per_hru[vv]) != 366:
                raise ValueError(
                    f"{file_path}: HRU {hh + 1} {vv} has {len(per_hru[vv])} "
                    "values, expected 366"
                )
            result[vv][:, hh] = np.array(per_hru[vv])
    return result


def load_soltab_csvs(domain_dir: pl.Path) -> dict[str, np.ndarray]:
    """Parse the three per-table csv files (GSFLOW)."""
    result = {}
    for vv in VARIABLES:
        df = pd.read_csv(domain_dir / f"{vv}.csv", header=0, index_col=None)
        # a trailing comma gives a final all-NaN column; drop it
        result[vv] = df.drop(df.columns[-1], axis=1).values
    return result


def soltab_to_netcdf(
    tables: dict[str, np.ndarray],
    output_dir: pl.Path,
    nhm_ids: np.ndarray,
    variables: VariableTable,
    global_attrs: dict[str, str] | None = None,
    zlib: bool = True,
    complevel: int = 4,
) -> None:
    ndoy, nhru = tables["soltab_potsw"].shape
    for vv in VARIABLES:
        out_file = output_dir / f"{vv}.nc"
        ds = nc4.Dataset(out_file, "w", clobber=True)
        ds.setncattr("Description", "PRMS soltab data")
        for key, val in (global_attrs or {}).items():
            ds.setncattr(key, val)
        ds.createDimension("doy", ndoy)
        doy = ds.createVariable("doy", "i4", ("doy",))
        doy.units = "Day of year"
        doy[:] = np.arange(ndoy) + 1
        ds.createDimension("nhm_id", nhru)
        coord = ds.createVariable("nhm_id", "i4", ("nhm_id",))
        coord[:] = nhm_ids
        var = ds.createVariable(
            vv,
            "f8",
            ("doy", "nhm_id"),
            fill_value=nc4.default_fillvals["f8"],
            zlib=zlib,
            complevel=complevel,
            chunksizes=(0, 0),
        )
        var[:] = tables[vv]
        for key, val in (variables.attrs(vv) or SOLTAB_ATTRS[vv]).items():
            var.setncattr(key, val)
        ds.close()
