"""PRMS per-variable csv output -> netCDF.

Adapted from pywatershed ``utils/csv_utils.py`` (``CsvFile``) with the
metadata lookups routed through ``metadata.VariableTable``. The netCDF
layout is kept identical: ``time`` (float32, days since the first date)
x ``nhm_id``/``nhm_seg`` (int32 from the csv header), zlib level 4,
chunks (min(30, days), all), the netCDF4 default fill value.
"""

import datetime as dt
import pathlib as pl

import netCDF4 as nc4
import numpy as np

from .metadata import VariableTable

#: time chunk; capped at the run length, as time is fixed-size here
_TIME_CHUNK = 30


def _str2date(ss):
    return dt.datetime.strptime(ss, "%Y-%m-%d")


def read_prms_csv(path: pl.Path) -> tuple[np.ndarray, list[str], np.ndarray]:
    """Return (dates, ids as header strings, values[time, id]) of one
    PRMS csv (``Date, 5307, 5308, ...``)."""
    try:
        arr = np.genfromtxt(
            path,
            dtype=None,
            names=True,
            delimiter=",",
            converters={0: _str2date},
        )
    except Exception as err:
        raise OSError(f"numpy could not parse '{path}'") from err
    ids = list(arr.dtype.names[1:])
    dates = arr[arr.dtype.names[0]]
    values = np.column_stack([arr[name] for name in ids])
    return dates, ids, values


def csv_to_netcdf(
    csv_path: pl.Path,
    nc_path: pl.Path,
    variables: VariableTable,
    global_attrs: dict[str, str] | None = None,
    var_name: str | None = None,
    zlib: bool = True,
    complevel: int = 4,
) -> None:
    """Write ``csv_path`` as ``nc_path``. The csv stem is the PRMS name
    used for the metadata lookup; ``var_name`` renames the variable in
    the file (default: the PRMS name)."""
    prms_name = csv_path.stem
    if var_name is None:
        var_name = prms_name
    dates, ids, values = read_prms_csv(csv_path)
    coord_name = variables.coord_name(prms_name)
    np_type = variables.numpy_type(prms_name, values)
    nc_type = variables.netcdf_type(np_type)

    ds = nc4.Dataset(nc_path, "w", clobber=True)
    ds.setncattr("Description", "PRMS output data")
    for key, val in (global_attrs or {}).items():
        ds.setncattr(key, val)
    ds.createDimension("time", len(dates))
    ds.createDimension(coord_name, len(ids))

    time = ds.createVariable("time", "f4", ("time",))
    time_units = f"days since {dates[0].strftime('%Y-%m-%d %H:%M:%S')}"
    time.units = time_units
    time[:] = nc4.date2num(
        dates.astype(dt.datetime), units=time_units, calendar="standard"
    )
    coord = ds.createVariable(coord_name, "i4", (coord_name,))
    coord[:] = np.array(ids, dtype=int)

    dims = ("time", coord_name)
    var = ds.createVariable(
        var_name,
        nc_type,
        dims,
        fill_value=nc4.default_fillvals[nc_type],
        zlib=zlib,
        complevel=complevel,
        chunksizes=(min(_TIME_CHUNK, len(dates)), 0),
    )
    for key, val in variables.attrs_or_warn(prms_name, nc_path.name).items():
        var.setncattr(key, val)
    var[:, :] = values.astype(np_type)
    ds.close()
