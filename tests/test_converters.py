"""Each converter round-trips a tiny fixture: write the model's text
output, convert, read the netCDF back, and check values, ids, dates,
dtype and the attributes the variable table supplies. ``check_outputs``
only sees that a file exists; these see what it holds. Runs no model."""

from types import SimpleNamespace

import netCDF4 as nc4
import numpy as np
import pytest

from prms_oracle import soltab
from prms_oracle.cbh import TIME_UNITS, cbh_to_netcdf
from prms_oracle.csv_to_nc import csv_to_netcdf, read_prms_csv
from prms_oracle.metadata import VariableTable

TABLE = VariableTable("5.2.1")
GLOBAL = {"model": "PRMS", "platform": "test"}


NDAYS = 31  # past csv_to_nc's 30-day time chunk


def _write_csv(path, ids, values, start="1979-01-01"):
    """``values[time, id]``; dates are daily from ``start``."""
    dates = np.datetime64(start, "D") + np.arange(len(values))
    lines = ["Date," + ",".join(str(ii) for ii in ids)]
    for date, row in zip(dates, values):
        lines.append(str(date) + "," + ",".join(str(vv) for vv in row))
    path.write_text("\n".join(lines) + "\n")
    return path


def _values(nids, ndays=NDAYS, dtype=float):
    """``t + 0.25 * i`` (or ``(t + i) % 2`` for integers): every cell
    distinct, so a transposed or shifted write is caught."""
    tt, ii = np.meshgrid(np.arange(ndays), np.arange(nids), indexing="ij")
    if dtype is int:
        return (tt + ii) % 2
    return tt + 0.25 * ii


# --- csv_to_nc ------------------------------------------------------------


def test_read_prms_csv(tmp_path):
    values = _values(2)
    csv = _write_csv(tmp_path / "hru_actet.csv", [5307, 5308], values)
    dates, ids, read = read_prms_csv(csv)
    assert ids == ["5307", "5308"]
    assert dates[0].strftime("%Y-%m-%d") == "1979-01-01"
    assert dates[-1].strftime("%Y-%m-%d") == "1979-01-31"
    np.testing.assert_array_equal(read, values)


def test_read_prms_csv_malformed(tmp_path):
    bad = tmp_path / "hru_actet.csv"
    bad.write_text("Date,1\nnot-a-date,1.0\n")
    with pytest.raises(OSError, match="could not parse"):
        read_prms_csv(bad)


def test_csv_to_netcdf_hru_real(tmp_path):
    values = _values(3)
    csv = _write_csv(tmp_path / "hru_actet.csv", [5307, 5308, 5309], values)
    nc = tmp_path / "hru_actet.nc"
    csv_to_netcdf(csv, nc, TABLE, global_attrs=GLOBAL)
    with nc4.Dataset(nc) as ds:
        assert ds.Description == "PRMS output data"
        assert ds.model == "PRMS" and ds.platform == "test"
        assert set(ds.dimensions) == {"time", "nhm_id"}
        assert ds["time"].units == "days since 1979-01-01 00:00:00"
        assert ds["time"].dtype == np.float32
        np.testing.assert_array_equal(ds["time"][:], np.arange(NDAYS))
        assert ds["nhm_id"].dtype == np.int32
        np.testing.assert_array_equal(ds["nhm_id"][:], [5307, 5308, 5309])
        var = ds["hru_actet"]
        assert var.dimensions == ("time", "nhm_id")
        assert var.dtype == np.float64  # PRMS real, double-precision build
        np.testing.assert_array_equal(var[:], values)
        entry = TABLE.table["hru_actet"]
        assert var.desc == entry["desc"]
        assert var.units == entry["units"]
        assert var.dims == "nhru"
        assert var.type == "float64"
        assert var._FillValue == nc4.default_fillvals["f8"]


def test_csv_to_netcdf_segment_double(tmp_path):
    values = _values(2) * 100
    csv = _write_csv(
        tmp_path / "seg_outflow.csv", [11, 12], values, start="1980-06-01"
    )
    nc = tmp_path / "seg_outflow.nc"
    csv_to_netcdf(csv, nc, TABLE)
    with nc4.Dataset(nc) as ds:
        assert set(ds.dimensions) == {"time", "nhm_seg"}
        assert ds["time"].units == "days since 1980-06-01 00:00:00"
        np.testing.assert_array_equal(ds["nhm_seg"][:], [11, 12])
        var = ds["seg_outflow"]
        assert var.dimensions == ("time", "nhm_seg")
        assert var.dtype == np.float64
        assert var.units == "cfs"
        np.testing.assert_array_equal(var[:], values)


def test_csv_to_netcdf_integer(tmp_path):
    values = _values(2, dtype=int)
    csv = _write_csv(tmp_path / "transp_on.csv", [1, 2], values)
    nc = tmp_path / "transp_on.nc"
    csv_to_netcdf(csv, nc, TABLE)
    with nc4.Dataset(nc) as ds:
        var = ds["transp_on"]
        assert var.dtype == np.int32
        assert var.type == "int32"
        assert var._FillValue == nc4.default_fillvals["i4"]
        np.testing.assert_array_equal(var[:], values)


def test_csv_to_netcdf_summary_suffix_and_rename(tmp_path):
    """``hru_actet_monthly`` takes ``hru_actet``'s metadata; ``var_name``
    renames the netCDF variable, not the lookup."""
    csv = _write_csv(tmp_path / "hru_actet_monthly.csv", [7], _values(1))
    nc = tmp_path / "renamed.nc"
    csv_to_netcdf(csv, nc, TABLE, var_name="actet")
    with nc4.Dataset(nc) as ds:
        assert (
            "actet" in ds.variables and "hru_actet_monthly" not in ds.variables
        )
        assert ds["actet"].desc == TABLE.table["hru_actet"]["desc"]


def test_csv_to_netcdf_unknown_variable(tmp_path):
    """Not in the table and no control file to fall back to: refuse
    rather than guess the coordinate."""
    csv = _write_csv(tmp_path / "ag_actet.csv", [1], _values(1))
    with pytest.raises(KeyError, match="ag_actet"):
        csv_to_netcdf(csv, tmp_path / "ag_actet.nc", TABLE)


def test_csv_to_netcdf_short_run(tmp_path):
    """A run shorter than the 30-day time chunk is written, chunked by
    its own length."""
    values = _values(2, ndays=5)
    csv = _write_csv(tmp_path / "hru_actet.csv", [1, 2], values)
    nc = tmp_path / "hru_actet.nc"
    csv_to_netcdf(csv, nc, TABLE)
    with nc4.Dataset(nc) as ds:
        assert ds["hru_actet"].chunking() == [5, 2]
        np.testing.assert_array_equal(ds["hru_actet"][:], values)


def test_csv_to_netcdf_fallback_is_loud(tmp_path):
    """A variable the control file names but the table lacks (GSFLOW-only)
    is written without desc/units and warns."""
    control = SimpleNamespace(nhru_out_vars=["ag_actet"], nsegment_out_vars=[])
    table = VariableTable("5.2.1", control)
    values = _values(2)
    csv = _write_csv(tmp_path / "ag_actet.csv", [1, 2], values, "2000-01-01")
    nc = tmp_path / "ag_actet.nc"
    with pytest.warns(
        UserWarning, match="ag_actet is not in the 5.2.1 variable table"
    ):
        csv_to_netcdf(csv, nc, table)
    with nc4.Dataset(nc) as ds:
        var = ds["ag_actet"]
        assert var.dimensions == ("time", "nhm_id")
        assert var.dtype == np.float64
        assert set(var.ncattrs()) == {"_FillValue"}
        np.testing.assert_array_equal(var[:], values)


# --- cbh ------------------------------------------------------------------


def _write_day(path, label, rows):
    lines = [
        "Written by WRITE_CLIMATE",
        f"{label} {len(rows[0][1])}",
        "#" * 40,
    ]
    for (yy, mm, dd), values in rows:
        lines.append(
            f"{yy} {mm} {dd} 0 0 0 " + " ".join(str(vv) for vv in values)
        )
    path.write_text("\n".join(lines) + "\n")
    return path


def test_cbh_to_netcdf(tmp_path):
    day = _write_day(
        tmp_path / "precip.day",
        "precip",
        [((1980, 1, 1), [0.5, 1.5]), ((1980, 1, 2), [0.0, 0.25])],
    )
    nc = tmp_path / "prcp.nc"
    nhm_ids = np.array([101, 102], dtype=np.int32)
    out_name = cbh_to_netcdf(day, nc, nhm_ids, TABLE, global_attrs=GLOBAL)
    assert out_name == "prcp"  # WRITE_CLIMATE label -> consumer name
    with nc4.Dataset(nc) as ds:
        assert ds.Description == "Climate by HRU"
        assert ds.model == "PRMS"
        assert ds.dimensions["time"].isunlimited()
        assert ds["time"].units == TIME_UNITS
        assert ds["time"].dtype == np.float32
        # 1980-01-01 is 365 days after the fixed 1979-01-01 epoch
        np.testing.assert_array_equal(ds["time"][:], [365.0, 366.0])
        np.testing.assert_array_equal(ds["nhm_id"][:], nhm_ids)
        assert ds["nhm_id"].cf_role == "timeseries_id"
        var = ds["prcp"]
        assert var.dimensions == ("time", "nhm_id")
        assert var.dtype == np.float64
        np.testing.assert_array_equal(var[:], [[0.5, 1.5], [0.0, 0.25]])
        # metadata from the variable written (hru_ppt), not the label
        entry = TABLE.table["hru_ppt"]
        assert var.desc == entry["desc"]
        assert var.units == entry["units"]


def test_cbh_to_netcdf_not_in_table_warns(tmp_path):
    """A CBH variable the table lacks is written without desc/units and
    warns, as the csv converter does."""
    day = _write_day(
        tmp_path / "nosuchvar.day", "nosuchvar", [((1980, 1, 1), [1.0])]
    )
    nc = tmp_path / "nosuchvar.nc"
    with pytest.warns(
        UserWarning, match="nosuchvar is not in the 5.2.1 variable table"
    ):
        cbh_to_netcdf(day, nc, np.array([1]), TABLE)
    with nc4.Dataset(nc) as ds:
        assert set(ds["nosuchvar"].ncattrs()) == {"_FillValue"}


def test_cbh_to_netcdf_id_count_mismatch(tmp_path):
    day = _write_day(
        tmp_path / "tmax.day", "tmax", [((1980, 1, 1), [50.0, 60.0])]
    )
    with pytest.raises(ValueError, match="2 columns but 3 nhm_id"):
        cbh_to_netcdf(day, tmp_path / "tmax.nc", np.array([1, 2, 3]), TABLE)


# --- soltab ---------------------------------------------------------------


def _tables(nhru, ndoy=366):
    rng = np.random.default_rng(0)
    return {
        vv: np.round(rng.uniform(0, 700, size=(ndoy, nhru)), 6)
        for vv in soltab.VARIABLES
    }


def _write_soltab_debug(path, tables):
    """The PRMS 5.2.1 ``soltab_debug`` layout ``load_soltab_debug``
    parses: per HRU, a header then each table as 13 fixed-width (17
    character) values per line; two trailing non-data lines."""
    headers = {
        "soltab_sunhrs": " ***Soltab_sunhrs***",
        "soltab_potsw": " ***Soltab_potsw***",
        "soltab_horad_potsw": " ***Soltab_horad_potsw***",
    }
    nhru = tables["soltab_potsw"].shape[1]
    lines = []
    for hh in range(nhru):
        lines.append(f" HRU: {hh + 1}")
        for vv in soltab.VARIABLES:
            lines.append(headers[vv])
            col = tables[vv][:, hh]
            for start in range(0, len(col), 13):
                lines.append(
                    "".join(f"{val:17.6f}" for val in col[start : start + 13])
                )
    lines += [" end of soltab_debug", ""]
    path.write_text("\n".join(lines) + "\n")
    return path


def test_load_soltab_debug(tmp_path):
    tables = _tables(nhru=2)
    path = _write_soltab_debug(tmp_path / "soltab_debug", tables)
    loaded = soltab.load_soltab_debug(path)
    assert set(loaded) == set(soltab.VARIABLES)
    for vv in soltab.VARIABLES:
        assert loaded[vv].shape == (366, 2)
        np.testing.assert_allclose(loaded[vv], tables[vv], rtol=0, atol=1e-6)


def test_load_soltab_debug_short_table(tmp_path):
    tables = _tables(nhru=1, ndoy=365)
    path = _write_soltab_debug(tmp_path / "soltab_debug", tables)
    with pytest.raises(ValueError, match="expected 366"):
        soltab.load_soltab_debug(path)


def test_load_soltab_csvs(tmp_path):
    """GSFLOW's three csv files, each row with a trailing comma."""
    tables = _tables(nhru=3, ndoy=4)
    for vv in soltab.VARIABLES:
        rows = ["a,b,c,"] + [
            ",".join(str(val) for val in row) + "," for row in tables[vv]
        ]
        (tmp_path / f"{vv}.csv").write_text("\n".join(rows) + "\n")
    loaded = soltab.load_soltab_csvs(tmp_path)
    for vv in soltab.VARIABLES:
        assert loaded[vv].shape == (4, 3)
        np.testing.assert_array_equal(loaded[vv], tables[vv])


def test_soltab_to_netcdf(tmp_path):
    tables = _tables(nhru=2)
    nhm_ids = np.array([5307, 5308], dtype=np.int32)
    soltab.soltab_to_netcdf(
        tables, tmp_path, nhm_ids, TABLE, global_attrs=GLOBAL
    )
    for vv in soltab.VARIABLES:
        with nc4.Dataset(tmp_path / f"{vv}.nc") as ds:
            assert ds.Description == "PRMS soltab data"
            assert ds.platform == "test"
            assert set(ds.dimensions) == {"doy", "nhm_id"}
            np.testing.assert_array_equal(ds["doy"][:], np.arange(1, 367))
            np.testing.assert_array_equal(ds["nhm_id"][:], nhm_ids)
            var = ds[vv]
            assert var.dimensions == ("doy", "nhm_id")
            assert var.dtype == np.float64
            np.testing.assert_array_equal(var[:], tables[vv])
            # not in the declvar table (soltab.f90 comments them out):
            # the module's own attributes
            for key, val in soltab.SOLTAB_ATTRS[vv].items():
                assert getattr(var, key) == val
