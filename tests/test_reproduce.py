"""``reproduce.compare_answers`` on two tiny answer directories: a
converted netCDF, a kept csv and a key marker, as an unpacked asset and
a regenerated output directory hold them. Runs no model and downloads
nothing; the rerun and the download are exercised by the ``reproduce``
workflow only."""

import numpy as np

from prms_oracle.csv_to_nc import csv_to_netcdf
from prms_oracle.metadata import VariableTable
from prms_oracle.reproduce import compare_answers

TABLE = VariableTable("5.2.1")
GLOBAL = {"model": "PRMS", "platform": "test"}
IDS = [5307, 5308]
VALUES = np.arange(6, dtype=float).reshape(3, 2) / 4
KEPT_CSV = "Date,5307,5308\n1979-01-01,0.5,0.25\n"


def _answers(root, values=VALUES, kept_csv=KEPT_CSV):
    """An answer directory under ``root``; returns it and its files."""
    out = root / "output"
    scratch = root / "scratch"
    out.mkdir(parents=True)
    scratch.mkdir()
    dates = np.datetime64("1979-01-01", "D") + np.arange(len(values))
    lines = ["Date," + ",".join(str(ii) for ii in IDS)]
    for date, row in zip(dates, values):
        lines.append(str(date) + "," + ",".join(str(vv) for vv in row))
    csv = scratch / "hru_actet.csv"
    csv.write_text("\n".join(lines) + "\n")
    csv_to_netcdf(csv, out / "hru_actet.nc", TABLE, global_attrs=GLOBAL)
    (out / "potet.csv").write_text(kept_csv)
    (out / ".oracle_okey").write_text("0123456789abcdef\n")
    return out, sorted(out.iterdir())


def test_identical(tmp_path):
    ref_dir, _ = _answers(tmp_path / "ref")
    _, new_files = _answers(tmp_path / "new")
    problems, compared, same_bytes = compare_answers(ref_dir, new_files)
    assert problems == []
    assert compared == 3
    # the csv and the marker; the netCDF's bytes are not asserted here
    assert same_bytes >= 2


def test_netcdf_value_differs(tmp_path):
    changed = VALUES.copy()
    changed[1, 1] += 1e-12
    ref_dir, _ = _answers(tmp_path / "ref")
    _, new_files = _answers(tmp_path / "new", values=changed)
    problems, compared, _ = compare_answers(ref_dir, new_files)
    assert compared == 3
    assert len(problems) == 1
    assert problems[0].startswith("hru_actet:")


def test_other_file_bytes_differ(tmp_path):
    ref_dir, _ = _answers(tmp_path / "ref")
    _, new_files = _answers(
        tmp_path / "new", kept_csv=KEPT_CSV.replace("0.25", "0.26")
    )
    problems, _, same_bytes = compare_answers(ref_dir, new_files)
    assert problems == ["potet.csv: bytes differ"]
    assert same_bytes >= 1


def test_file_on_one_side_only(tmp_path):
    ref_dir, _ = _answers(tmp_path / "ref")
    new_dir, _ = _answers(tmp_path / "new")
    (ref_dir / "only_ref.csv").write_text("x\n")
    (new_dir / "only_new.csv").write_text("x\n")
    problems, compared, _ = compare_answers(ref_dir, sorted(new_dir.iterdir()))
    assert compared == 3
    assert problems == [
        "only_ref.csv: in the asset, not regenerated",
        "only_new.csv: regenerated, not in the asset",
    ]
