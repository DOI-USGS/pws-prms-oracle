# The oracle's answers against PRMS as USGS releases it

The oracle's PRMS is the released 5.2.1 source with the local changes
listed in `../README.md`, compiled in double precision (`make
DBL_PREC=true`, every `real` promoted with `-freal-4-real-8`). USGS ships
PRMS compiled in single precision from the unmodified source. This
directory records how much those two things -- the precision and the
code changes -- move the answers, and where in the model the differences
begin. It was done for the domain review of release 1.0.0 (questions Q2,
"how were the answers verified against unmodified PRMS", and Q8, "the
answers are from a double-precision build").

Files:

- `hru_1_nhm.md`, `drb_2yr_nhm.md` -- the generated reports, one per
  domain, unedited output of `prms_oracle.released` (below).
- this README -- what was done and what the reports show.

## What was done

`python -m prms_oracle.released <domain> <control> --portability` builds
four PRMS binaries and runs the control with each:

| variant | source | precision |
|---|---|---|
| `release_single` | USGS `prms_5.2.1_linux.zip`, `src/` (what USGS ships) | single |
| `release_double` | same | double (`DBL_PREC=true`) |
| `oracle_single` | `prms_src/prms5.2.1/` (the oracle's, with the local changes) | single |
| `oracle_double` | same -- **the oracle's answers** | double |

The release source gets only the oracle's build files overlaid
(`Makefile`, `makelist`, `makelist_double_precision`, `mmf/Makefile`,
`prms/Makefile`, and with `--portability` the `mmf/defs.h` /
`mmf/protos.h` `ftnlen int -> long` change, without which the release
source does not run with gfortran 15 on arm64: `declvar ... key ''
already exists`). No Fortran is touched. "Release" therefore means the
released code compiled here with the lock file's gfortran, not the
Linux binary in the zip; the shipped binary would add a compiler
difference this comparison does not measure.

Each run's csv output is converted with the oracle's converter and the
four runs are compared pairwise:

| comparison | isolates |
|---|---|
| `release_single` vs `oracle_double` | everything: the oracle's answers against PRMS as shipped (Q2) |
| `release_double` vs `oracle_double` | the code changes alone, same precision |
| `oracle_single` vs `oracle_double` | precision alone, same code, same `G0` output (Q8) |
| `release_single` vs `release_double` | precision alone in the released code, through its output formats |

For every variable the report gives the number of elements differing, the
largest absolute and relative difference, and how many elements differ by
more than 0.1 % and more than 1 %. The release writes its csv with the
control's `nhruOut_format` (`F0.4` for drb_2yr, `F0.5` for hru_1), so
absolute differences below one unit of that last digit are ignored in the
counts: a comparison with a release build on either side is otherwise
dominated by that rounding at small values. The oracle writes `G0`, full
precision.

Then, for each comparison, "where it starts": HRUs are independent of one
another in these domains (no cascades; segments only collect), so for
each HRU the first day on which any HRU variable differs by more than 1 %
is found and the variables that jump on that day are listed, attributed
to the PRMS module that computes them (from the `declvar` calls) and
counted over HRUs. The earliest-jumping variables locate the branch that
flipped.

Both domains ran the `nhm` control: `hru_1` is one HRU for 1979-2019
(14975 days); `drb_2yr` is the Delaware River Basin NHM extraction, 765
HRUs and 456 segments, 1979-1980 (731 days).

## What the reports show

**Precision changes the answers, materially on a basin.** Same source,
same `G0` output, single vs double precision on drb_2yr: `seg_outflow`
differs on every segment-day; on 7.5 % of them by more than 0.1 % and on
2.0 % (6546 segment-days) by more than 1 %, the largest being 153 cfs in
single precision against 645 in double on one segment-day. Behind it,
groundwater inflow `gwres_in` differs by more than 1 % on 2618 HRU-days
(largest 1839 of 7976 acre-inches, 23 %), `soil_moist_tot` on 1911 (1.23
of 7.66 inches), `snowmelt` on 277, `sroff` on 459; depression storage
`dprst_vol_open` on 1384 HRU-days, draining to near zero in one build
while holding 3588 acre-inches in the other. The released code's own
single vs double build (fourth comparison) gives the same counts
(`seg_outflow` 6557 segment-days above 1 %, same maximum), so this is
PRMS 5.2.1's sensitivity to the precision it is compiled at, not anything
the oracle changed. On hru_1 the same effect is small: `seg_outflow`
differs every day but at most 0.29 %, never above 1 %.

**Where precision bites: the day the snowpack clears.** Of drb_2yr's 765
HRUs, 73 ever diverge beyond 1 % from precision alone, none before day
34, median day 94. In 71 of them the first variables to jump are
`snowcomp`'s `albedo`, `pk_den` and `pst` together, usually alone (23
HRUs; example HRU 5493, 1979-03-17), sometimes with `tcal` (5 HRUs) or
with `contrib_fraction`, `sroff` and what they feed: the pack clears one
day earlier in one build than the other, and the three variables reset
to zero on that day (`snowcomp.f90`, the `Pst = 0.0D0` / `Pk_den = 0.0`
/ `Albedo = 0.0` branches; the `Pkwater_equiv < DNEARZERO` tests in
`srunoff.f90:987,1337` are the same edge seen from the runoff side). The
remaining two: `dprst_vol_open` alone (HRU 5350, 1979-08-08, the
depression store reaching empty on different days; `srunoff.f90`
`dprst_comp`) and `gwres_in` alone (HRU 5674, 1979-07-30). On hru_1 the
single HRU's first jump is the same `albedo`/`pk_den`/`pst` pattern with
`contrib_fraction`, 1979-03-24, day 82. So the knife edge is the snowpack
existence threshold; depression-storage emptiness is a second, rarer one.
A one-day shift of a pack-clearing day moves that day's melt and runoff
by 100 %, then recharge, groundwater and streamflow by less for weeks.

**The code changes alone are an order smaller in streamflow and act
through the same edge.** `release_double` vs `oracle_double` on drb_2yr:
`seg_outflow` above 0.1 % on 715 segment-days, above 1 % on 75 (largest
19 %, 61 of 15960 cfs); `gwres_in` above 1 % on 291 HRU-days, `snowmelt`
on 25, `sroff` on 31. "Where it starts": 31 HRUs, every one of them
`snowcomp` first (`albedo`/`pk_den`/`pst`, 13 alone; example HRU 5763,
1979-03-21); no other module leads. That matches the list in `../README.md`: the
value-changing local changes are the `snowcomp.f90` pack-clearing
conditions and the `CLOSEZERO` / `DNEARZERO` constants, i.e. a
deliberate move of this same threshold to where pywatershed puts it. On
hru_1 the code changes first show on day 3642 (1988-12-21, `freeh2o`),
and `seg_outflow` never differs by more than 1 %.

**Against PRMS as shipped** (`release_single` vs `oracle_double`): the
sum of the two, dominated by precision -- `seg_outflow` above 1 % on
6551 segment-days (2.0 %), largest 8.4x; "where it starts" 75 HRUs, 73
`snowcomp` first. A user comparing the oracle's (or pywatershed's)
answers with the USGS-shipped executable on an NHM domain must expect
differences of this size, not rounding.

## What it means

PRMS branches on thresholds -- a pack exists or it does not, a
depression store is empty or it is not, `contrib_fraction` saturates --
and a branch is a discontinuity: a perturbation of 1e-7 near the edge
becomes a 100 % change in that HRU's day and then a smaller, longer
change in every store downstream. Precision is one such perturbation;
compiler, platform, optimisation level and summation order are others.
Consequences:

- No build of PRMS reproduces another bit for bit; an answer is defined
  only with the build fixed. The oracle's key fixes the source, the
  resolved environment (compiler) and the platform for that reason, and
  every netCDF records them (`model_build`, `platform`).
- A test of one implementation against another (pywatershed against
  PRMS) must tolerate branch flips on a small fraction of days, or it
  tests the compiler.
- On an NHM basin, numerics alone move 2 % of segment-days by more than
  1 % and single days several-fold; that is a floor under any precision
  claimed for daily peaks.

## Reproducing

    conda activate prms_oracle
    python -m prms_oracle.released drb_2yr nhm --portability --report prms_src/released_comparison/drb_2yr_nhm.md

Downloads `prms_5.2.1_linux.zip` into `prms_src/released/` (gitignored),
builds the four binaries under `bin/` (`prms_5.2.1_<platform>_<variant>`,
gitignored), runs the control four times into
`domains/<domain>/output_probe_<variant>/` (gitignored; the domain's own
`output/` is removed, as any run removes it), converts, and writes the
report. `--no-run` reuses the four output directories and only reports;
`--force` rebuilds the binaries. The HRU-level search is
`prms_oracle.released.first_divergence`; the per-variable statistics are
`prms_oracle.compare.diff_stats`. Neither is part of any artifact key
(`oracle_key.CONVERTER_EXCLUDE`).

To look at one flip: the example `nhm_id` and date in a "where it
starts" row name an HRU and day; the four `output_probe_*/<variable>.nc`
files hold the values on either side.
