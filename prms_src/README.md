# PRMS source

Vendored copies of the USGS Precipitation-Runoff Modeling System, built by
`prms_oracle.build` with `make DBL_PREC=true FC=gfortran CC=gcc` (every
`real` promoted to double, `-freal-4-real-8`; see
`makelist_double_precision`). Both trees are the official release source
plus the local changes listed below.

| Tree | Origin | Received via |
|---|---|---|
| `prms5.2.1/` | `prms_5.2.1_linux.zip`, `src/`, from https://www.usgs.gov/software/precipitation-runoff-modeling-system-prms (`Version 5.2.1 02/08/2022`) | pywatershed commit `9b8abe35` (2022-02-11), identical to the release except `makelist` (`BINDIR = ./bin`, `-fallow-argument-mismatch`); `gsflow_module.f90` and `gsflow_prms.f90`, which the release does not build, were not copied |
| `prms5.2.1.1/` | `prms_5.2.1.1_linux.zip`, `src/`, same page (`Version 5.2.1.1 10/04/2023`) | pywatershed commit `c494450a` (2026-03-18), identical to the release (line endings aside; verified by `diff -r` of `src/` on 2026-11-09, digest in `released.RELEASE_SHA256`); `dynamic_soil_param_read.f90` and `segment_to_hru.f90`, which the release does not build, were not copied. The zip as served fails its CRC on `doc/glacier_2016_VanBeusekom.pdf` (`zipfile` raises `BadZipFile` while extracting it), so `released.fetch` extracts only entries under a `src/` folder and writes `.extracted`, holding the zip's digest, once extraction completes; a tree without a matching `.extracted`, such as one an earlier `fetch` left partial at that PDF, is removed and extracted again |

## Local changes

Build and portability, no effect on results:

- `Makefile`, `makelist`, `mmf/Makefile`, `prms/Makefile`, `makelist_double_precision`: the `DBL_PREC` switch, gfortran as the default compiler (both trees).
- `mmf/defs.h` `ftnlen int -> long` and `mmf/protos.h` to match (both).
- `mmf/read_params.c`: `open_parameter_file()` takes no argument (5.2.1.1).
- `prms/cascade.f90` indentation, `prms/glacr_melt.f90` comment typos (5.2.1).

Output formatting only, so the csv carries full double precision:

- `prms/nsegment_summary.f90`: every output format (`ES10.3`, `F0.2`-`F0.5`) replaced by `G0` (both).
- `prms/nhru_summary.f90`: in 5.2.1 the daily formats 2-5 (`F0.2`-`F0.5`) are `G0`; daily format 1 (`ES10.3`), the monthly/yearly formats and the gridded-csv formats (`nhruOutNcol > 0`) are unchanged. In 5.2.1.1 all non-gridded formats are `G0`; the gridded formats have only their last column changed, and format 1's (`9014`) reads `ESG0`, not a valid edit descriptor -- unreachable here, as no control sets `nhruOutNcol`. The oracle's controls use `nhruOut_format` 4 or 5.
- `prms/write_climate_hru.f90`: `E12.4` replaced by `G0` (5.2.1).
- `prms/soltab.f90`: `soltab_debug` written with `F17.10` and with the `Soltab_horad_potsw` table added; 5.2.1.1 writes it as `soltab_debug_5.2.1.1`.

Changes that alter computed values (pywatershed implements the same
behaviour, so the answers match it, not the release). Each is either a
convention or a defect fix.

Conventions, adopted so that PRMS and pywatershed take the same branch
where a calculation sits on a threshold; PRMS need not share them:

- `prms5.2.1/prms/prms_constants.f90`: `CLOSEZERO = 1.20e-7` and `DNEARZERO = 2.23e-16` in place of `EPSILON(0.0)` and `EPSILON(0.0D0)`. Literal values are the same in a single- and a double-precision build (`-freal-4-real-8` promotes `EPSILON(0.0)`) and the same in Fortran and Python, whose machine-epsilon definitions need not agree.
- `prms5.2.1/prms/snowcomp.f90`: the pack is cleared when `Pkwater_equiv <= DNEARZERO` (was `<= 0`); `Pk_ice` and `Freeh2o` cleared as doubles.

Defect fixes, none yet reported to the PRMS maintainers:

- `prms5.2.1/prms/snowcomp.f90`: sublimation that removes all pack ice also moves `pk_ice` into `freeh2o` before clearing (mass balance).
- `prms5.2.1/prms/snowcomp.f90`: `Pkwater_equiv = 0.0D0` after negative evaporation is applied unconditionally (the release applies it only when `print_debug > -1`, so its answers depend on a debug setting).
- `prms5.2.1.1/prms/climate_hru.f90`: the fallback that silently turns humidity CBH off when the file is missing is removed; a missing humidity file is an error. With the fallback, the release never reads a humidity file that is present (`released_comparison/README.md`).
- `prms5.2.1.1/prms/stream_temp.f90`: `Seg_humid` is reset to zero each time step before HRU accumulation in the CBH case.

The full diffs against the release source are reproducible with
`git diff` between the trees above and the release `src/` directories.

## Compared with the release

`released_comparison/` runs the released 5.2.1 source and this tree,
each in single and double precision, on `hru_1` and `drb_2yr`, and
separates what the double-precision build does to the answers (a lot:
the snowpack-clearing day is a knife edge) from what the changes above
do (an order less in streamflow, through the same edge). Read it before
comparing the oracle's answers with a USGS-shipped executable.

To compare a further USGS release, add its zip URL to `released.RELEASES`
and run `released.fetch("<version>")`: it downloads the zip and stops
with a `ValueError` naming its sha256. Record that digest in `released.RELEASE_SHA256` and
run again; `fetch` extracts only a zip whose digest is recorded, and
refuses a later download that differs.
