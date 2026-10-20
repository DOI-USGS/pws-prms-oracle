"""Acceptance test for the converter: rerun it on the PRMS csv files in a
pywatershed test_data output directory and compare with the netCDF files
pywatershed generated from the same csvs.

Point PYWS_TEST_DATA at pywatershed/test_data (default: the sibling
clone under mpix_meta); skipped when it is absent. A port-era test:
delete it once pywatershed and pws_phoenix consume the oracle's assets.
Known, intended differences from pywatershed:

* no ``var_category`` attribute (pywatershed-only metadata);
* variables pywatershed's yaml lacks (e.g. ``gwres_in``) were written
  float32 there; here the PRMS declaration gives float64;
* ``desc`` is not compared: pywatershed's wording comes from the PRMS 6
  xml, the oracle's from this source's declarations;
* ``dims`` states the declaration (``ngw``, ``nssr``) where pywatershed
  normalized to ``nhru``; compared after that normalization;
* ``seg_lateral_inflow.nc`` in pywatershed's output dirs is the DERIVED
  "final" variable (recomputed from components, overwriting the
  csv-converted file) and differs from PRMS's own csv in the last bit;
  it is excluded here.
"""

import os
import pathlib as pl

import pytest

from prms_oracle import oracle_key
from prms_oracle.compare import compare_files
from prms_oracle.convert import csv_jobs, csv_to_netcdf
from prms_oracle.metadata import VariableTable
from prms_oracle.prms_file import ControlFile

_DEFAULT = pl.Path(__file__).parents[2] / "pywatershed" / "test_data"
TEST_DATA = pl.Path(os.environ.get("PYWS_TEST_DATA", _DEFAULT))
CASES = [("drb_2yr", "nhm"), ("drb_2yr", "nhm_stream_temp")]

DERIVED_OVERWRITES = {"seg_lateral_inflow"}


def _cases():
    for domain, control in CASES:
        control_path = TEST_DATA / domain / f"{control}.control"
        marks = []
        if not control_path.exists():
            marks = [pytest.mark.skip(reason=f"no {control_path}")]
        yield pytest.param(control_path, id=f"{domain}:{control}", marks=marks)


@pytest.fixture(scope="module", params=list(_cases()))
def converted(request, tmp_path_factory):
    control = ControlFile(request.param)
    jobs = csv_jobs(control)
    if not jobs:
        pytest.fail(f"no csv files in {control.output_dir}")
    out = tmp_path_factory.mktemp(control.path.stem)
    # pywatershed's copy of the control still says "PRMS 4"; the oracle's
    # names the version that ran, which selects the variable table
    oracle_control = ControlFile(
        oracle_key.DOMAINS_DIR / control.path.parent.name / control.path.name
    )
    variables = VariableTable.for_control(oracle_control)
    pairs = []
    for csv_path, ref_nc, name in jobs:
        if name in DERIVED_OVERWRITES:
            continue
        new_nc = out / ref_nc.name
        csv_to_netcdf(csv_path, new_nc, variables, var_name=name)
        pairs.append((name, ref_nc, new_nc))
    return pairs


def test_converted_matches_pywatershed(converted):
    problems = []
    for name, ref_path, new_path in converted:
        problem = compare_files(name, ref_path, new_path)
        if problem:
            problems.append(problem)
    assert not problems, "\n".join(problems)
