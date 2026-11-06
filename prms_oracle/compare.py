"""Compare two directories of converted answer files variable by variable.

    python -m prms_oracle.compare domains/drb_2yr/output \
        <unpacked asset>/drb_2yr/output

Exact on values, dtype, coordinates, chunking, units/type/fill. The
reference may also be a file pywatershed converted itself (its port-era
test_data): those known differences -- float32 where its yaml lacked
the variable, nhm_id where the declaration says nsegment, ``dims``
normalized to nhru, tuple-valued ``dims`` on the soltab tables -- are
tolerated.
"""

import argparse
import pathlib as pl

import netCDF4 as nc4
import numpy as np

COMPARED_ATTRS = ("units", "dims", "type", "_FillValue")
HRU_DIMS = {"ngw": "nhru", "nssr": "nhru"}


def _check(condition: bool, *info) -> None:
    """``assert`` that is not stripped by ``python -O``."""
    if not condition:
        raise AssertionError(info if len(info) > 1 else info[0])


def compare_variable(name: str, ref: nc4.Dataset, new: nc4.Dataset) -> None:
    """Raise AssertionError on the first difference between the two
    files holding variable ``name`` (``ref`` = pywatershed's)."""
    rv, nv = ref.variables[name], new.variables[name]
    ref_coord, new_coord = rv.dimensions[1], nv.dimensions[1]
    if ref_coord != new_coord:
        # pywatershed's CsvFile fell back to nhm_id for variables its
        # yaml lacked (seg_daylight, seg_tave_sroff, ...); the PRMS
        # declaration says nsegment
        _check("dims" not in rv.ncattrs(), name, "coordinate")
        _check((ref_coord, new_coord) == ("nhm_id", "nhm_seg"), name)
    _check(rv.dimensions[0] == nv.dimensions[0], name)
    np.testing.assert_array_equal(
        ref.variables[ref_coord][:], new.variables[new_coord][:], name
    )
    if "time" in ref.variables:
        rt, nt = ref.variables["time"], new.variables["time"]
        # derived "final" files were rewritten by xarray with other units
        np.testing.assert_array_equal(
            nc4.num2date(rt[:], rt.units), nc4.num2date(nt[:], nt.units), name
        )
    if rv.dtype != nv.dtype:
        # float32 in pywatershed only where its yaml lacked the
        # variable; the declaration says double
        _check((rv.dtype, nv.dtype) == (np.float32, np.float64), name)
        _check("dims" not in rv.ncattrs(), name)
    np.testing.assert_array_equal(
        rv[:].filled(), nv[:].filled().astype(rv.dtype), name
    )
    _check(rv.chunking() == nv.chunking(), name, "chunking")
    for att in COMPARED_ATTRS:
        if att not in rv.ncattrs():
            continue
        _check(att in nv.ncattrs(), name, att, "missing")
        ref_att, new_att = rv.getncattr(att), nv.getncattr(att)
        if att == "dims":
            if not isinstance(ref_att, str):
                # soltab tables: pywatershed wrote its yaml tuple
                # ('ndoy', 'nhru'); the oracle writes "ndays,nhru"
                continue
            # both sides: the reference may be the oracle's own output
            ref_att = HRU_DIMS.get(ref_att, ref_att)
            new_att = HRU_DIMS.get(new_att, new_att)
        if att == "_FillValue" and rv.dtype != nv.dtype:
            continue
        _check(ref_att == new_att, name, att)


def compare_files(
    name: str, ref_path: pl.Path, new_path: pl.Path
) -> str | None:
    """One-line description of the difference, or None when identical."""
    ref, new = nc4.Dataset(ref_path), nc4.Dataset(new_path)
    try:
        compare_variable(name, ref, new)
    except AssertionError as err:
        lines = [ll.strip() for ll in str(err).splitlines() if ll.strip()]
        return f"{name}: " + " | ".join(lines)[:400]
    finally:
        ref.close()
        new.close()
    return None


#: per-variable absolute floor on a difference, as a fraction of the
#: variable's largest |ref| over the run: ~10 single-precision epsilons
#: of its own scale, so values that are zero in both runs to within
#: precision do not count as relative differences
ATOL_SCALE = 1e-6


def diff_stats(name: str, ref_path: pl.Path, new_path: pl.Path) -> dict:
    """Value statistics of ``new`` against ``ref`` for variable ``name``
    (released.py): elements compared and differing, max absolute
    difference with the ref value there, max relative difference over
    the elements where ref is nonzero and how many of those exceed 0.1 %
    and 1 % while also exceeding ``ATOL_SCALE * max|ref|`` absolute. No
    verdict."""
    with nc4.Dataset(ref_path) as ref, nc4.Dataset(new_path) as new:
        aa = np.asarray(ref.variables[name][:], dtype=np.float64)
        bb = np.asarray(new.variables[name][:], dtype=np.float64)
    if aa.shape != bb.shape:
        raise ValueError(f"{name}: shapes {aa.shape} vs {bb.shape}")
    diff = np.abs(bb - aa)
    at = np.unravel_index(np.argmax(diff), diff.shape) if diff.size else ()
    nonzero = aa != 0
    rel = diff[nonzero] / np.abs(aa[nonzero])
    beyond = diff[nonzero] > ATOL_SCALE * (np.abs(aa).max() if aa.size else 0)
    return {
        "name": name,
        "compared": int(diff.size),
        "differing": int((diff > 0).sum()),
        "max_abs": float(diff.max()) if diff.size else 0.0,
        "ref_at_max": float(aa[at]) if diff.size else 0.0,
        "max_rel": float(rel.max()) if rel.size else 0.0,
        # how widespread: elements (ref nonzero) beyond 0.1 % and 1 %
        "rel_gt_1e-3": int(((rel > 1e-3) & beyond).sum()),
        "rel_gt_1e-2": int(((rel > 1e-2) & beyond).sum()),
    }


def compare_dirs(ref_dir: pl.Path, new_dir: pl.Path) -> dict[str, list[str]]:
    """Compare every ``*.nc`` present in both directories."""
    ref_names = {pp.stem for pp in ref_dir.glob("*.nc")}
    new_names = {pp.stem for pp in new_dir.glob("*.nc")}
    report = {
        "only_in_ref": sorted(ref_names - new_names),
        "only_in_new": sorted(new_names - ref_names),
        "different": [],
        "identical": [],
    }
    for name in sorted(ref_names & new_names):
        problem = compare_files(
            name, ref_dir / f"{name}.nc", new_dir / f"{name}.nc"
        )
        report["different" if problem else "identical"].append(problem or name)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("new_dir", type=pl.Path, help="output dir to check")
    parser.add_argument("ref_dir", type=pl.Path, help="reference output dir")
    args = parser.parse_args(argv)
    report = compare_dirs(args.ref_dir, args.new_dir)
    print(f"identical: {len(report['identical'])}")
    print(f"only in reference: {report['only_in_ref']}")
    print(f"only in new: {report['only_in_new']}")
    print(f"different: {len(report['different'])}")
    for line in report["different"]:
        print("  ", line)
    raise SystemExit(1 if report["different"] else 0)


if __name__ == "__main__":
    main()
