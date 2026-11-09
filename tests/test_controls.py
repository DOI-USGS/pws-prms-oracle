"""Every tracked control file resolves through the pipeline's static
decisions: which model, which variable table, which netCDF files it must
produce, and a key. Guards control and name-map edits; runs no model."""

import pytest

from prms_oracle import build, generate, metadata, oracle_key
from prms_oracle.convert import expected_netcdfs
from prms_oracle.prms_file import ControlFile
from prms_oracle.soltab import VARIABLES as SOLTAB_VARIABLES

SIMULATIONS = oracle_key.all_simulations()


def _control(domain, stem):
    return ControlFile(oracle_key.DOMAINS_DIR / domain / f"{stem}.control")


@pytest.mark.parametrize("domain,stem", SIMULATIONS)
def test_model_and_table_resolve(domain, stem):
    desc = _control(domain, stem).executable_desc
    version = build.source_for(desc)  # raises on an unknown value
    assert version in build.SOURCES or version is None
    assert metadata.VariableTable(metadata.table_version(desc)).table
    assert build.exe_path(desc).name  # platform tag + version compose


@pytest.mark.parametrize("domain,stem", SIMULATIONS)
def test_provenance_attrs(domain, stem):
    """Every netCDF names the model that ran it and its build."""
    control = _control(domain, stem)
    attrs = metadata.provenance_attrs(control)
    assert attrs["model"] == control.executable_desc.upper()
    assert "double precision" in attrs["model_build"]
    assert attrs["platform"] == build.platform_tag()


@pytest.mark.parametrize("domain,stem", SIMULATIONS)
def test_expected_outputs(domain, stem):
    control = _control(domain, stem)
    if "make_cbh_only" in stem:
        # its answers are the domain's CBH netCDFs, not an output directory
        files = generate.answer_files(control)
        assert {pp.name for pp in files} == set(oracle_key.GENERATED_CBH)
        assert {pp.parent for pp in files} == {control.path.parent}
        return
    expected = expected_netcdfs(control)
    assert len(expected) >= len(control.nhru_out_vars) > 0
    tables = {f"{vv}.nc" for vv in SOLTAB_VARIABLES}
    assert (tables <= expected) == control.writes_soltab


def test_source_hash_unaffected_by_build_products(tmp_path):
    src = tmp_path / "prms9"
    (src / "prms").mkdir(parents=True)
    (src / "prms" / "a.f90").write_text("end")
    clean = oracle_key.hash_tree(src, oracle_key.SOURCE_EXCLUDE)
    (src / "bin").mkdir()
    (src / "bin" / "prms").write_bytes(b"\x7fELF")
    (src / "prms" / "a.o").write_bytes(b"\x00")
    (src / "prms" / "a.mod").write_bytes(b"\x00")
    assert oracle_key.hash_tree(src, oracle_key.SOURCE_EXCLUDE) == clean


def test_make_cbh_only_runs_first():
    stems = oracle_key.domain_controls("sagehen_gridded_5yr")
    assert "make_cbh_only" in stems[0]
    assert stems[1:] == sorted(stems[1:])


def test_keys_compute_for_every_simulation():
    names = {oracle_key.asset_names(dd, cc)["okey"] for dd, cc in SIMULATIONS}
    assert len(names) == len(SIMULATIONS)  # no two controls share a key
    assert all(len(kk) == oracle_key.KEY_LEN for kk in names)
