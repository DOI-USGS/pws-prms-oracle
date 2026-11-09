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

- `hru_1_nhm.md`, `drb_2yr_nhm.md` -- the generated reports for PRMS
  5.2.1, one per domain, output of `prms_oracle.released` (below).
  Generated when the two release variants were named `release_single` /
  `release_double`; the names were substituted in the headings and
  `ref`/`new` lines when they became `release_g0_*` (Nov 2026). The
  binaries and numbers are unchanged.
- `drb_2yr_nhm_stream_temp.md` -- the same for PRMS 5.2.1.1 (the
  `nhm_stream_temp` control), run 2026-11-09 for the 1.0.0 domain
  review (Q1: what ties the 5.2.1.1 answer sets to a reference).
- `overlay_5.2.1.patch`, `overlay_5.2.1.1.patch` -- the one source
  change each release build carries (the csv writers' FORMAT lines,
  below), written by the same runs; the release source itself is not
  kept.
- this README -- what was done and what the reports show.

## What was done

`python -m prms_oracle.released <domain> <control> --portability` builds
four PRMS binaries and runs the control with each:

| variant | source | precision |
|---|---|---|
| `release_g0_single` | USGS `prms_5.2.1_linux.zip`, `src/` (what USGS ships), csv writers `G0` (below) | single |
| `release_g0_double` | same | double (`DBL_PREC=true`) |
| `oracle_single` | `prms_src/prms5.2.1/` (the oracle's, with the local changes) | single |
| `oracle_double` | same -- **the oracle's answers** | double |

`released.VARIANTS` also names `release_single` and `release_double`:
the zip's `src/` with only the build and portability files overlaid,
csv writers as released (`F0.2`-`F0.5` / `ES10.3`). The probe neither
runs nor compares them -- their output rounding would count as a
difference -- they are built on request for consumers that need PRMS
unmodified in what it computes and writes (pws-prms-bench; see
Reproducing).

The `release_g0` source gets the oracle's build files overlaid (`Makefile`,
`makelist`, `makelist_double_precision`, `mmf/Makefile`,
`prms/Makefile`, and with `--portability` the `mmf/defs.h` /
`mmf/protos.h` `ftnlen int -> long` change, without which the release
source does not run with gfortran 15 on arm64: `declvar ... key ''
already exists`), and its two csv writers, `prms/nhru_summary.f90` and
`prms/nsegment_summary.f90`. Those differ from the release's in their
FORMAT lines only (`overlay_5.2.1.patch`; `prms_oracle.released`
refuses to build if any other line differs): the release writes `F0.2`
to `F0.5` or `ES10.3` -- 2 to 5 decimals, or 4 significant digits --
which is a lossy compression of the computed value, and the oracle
writes `G0`, every digit. With both trees writing `G0` the comparison is
of the numbers the two codes compute, not of the output format. No
other Fortran is touched. "Release" therefore means the released code
compiled here with the lock file's gfortran, not the Linux binary in the
zip; the shipped binary would add a compiler difference this comparison
does not measure.

Each run's csv output is converted with the oracle's converter and the
four runs are compared pairwise:

| comparison | isolates |
|---|---|
| `release_g0_single` vs `oracle_double` | everything: the oracle's answers against PRMS as shipped (Q2) |
| `release_g0_double` vs `oracle_double` | the code changes alone, same precision |
| `oracle_single` vs `oracle_double` | precision alone, same code (Q8) |
| `release_g0_single` vs `release_g0_double` | precision alone in the released code |

For every variable the report gives the number of elements differing, the
largest absolute and relative difference, and how many elements differ by
more than 0.1 % and more than 1 %. Every difference is in the computed
value: both trees write full precision (above), so there is no output
rounding to discount. The two counts do carry an absolute floor,
`1e-6` times the variable's largest value over the run (about ten
single-precision epsilons of its own scale, `compare.ATOL_SCALE`):
three of the four comparisons are across precisions, and without the
floor they are led by storages that have drained to 1e-13 in one build
and 1e-11 in the other -- zero in both, a 100 % relative difference.

Then, for each comparison, "where it starts": HRUs are independent of one
another in these domains (no cascades; segments only collect), so for
each HRU the first day on which any HRU variable differs by more than 1 %
is found and the variables that jump on that day are listed, attributed
to the PRMS module that computes them (from the `declvar` calls) and
counted over HRUs. The earliest-jumping variables locate the branch that
flipped.

Both domains ran the `nhm` control: `hru_1` is one HRU for 1979-2019
(14975 days); `drb_2yr` is the Delaware River Basin NHM extraction, 765
HRUs and 456 segments, 1979-1980 (731 days). For 5.2.1.1, `drb_2yr`
ran `nhm_stream_temp` (the same domain with the `stream_temp` module and
a humidity CBH file, `rhavg.cbh`).

Of the 19 answer sets, three are compared here directly. The other
ten PRMS 5.2.1 and 5.2.1.1 controls of `hru_1`, `drb_2yr` and
`ucb_2yr` use the same source trees and converter with other module
choices (depression storage off, observed inflow, frost transpiration,
segment humidity); the `sagehen_5yr` and `sagehen_gridded_5yr` controls
(5.2.1, the GSFLOW sample problem, cascades in the gridded one) were not
probed -- a decision, 2026-11-09: three reports from two versions tell
one story, the snowpack-clearing day, and pywatershed's tests against
these answers control for that edge and hold tighter tolerances under
double precision; the two `fgr_ag_2yr` GSFLOW answer sets cannot be
probed, as GSFLOW's source for those binaries is not released
(`../../bin/README.md`).

## What the reports show

**Precision changes the answers, materially on a basin.** Same source,
single vs double precision on drb_2yr: `seg_outflow` differs on every
segment-day; on 7.1 % of them by more than 0.1 % and on 2.0 % (6546
segment-days) by more than 1 %, the largest being 153 cfs in single
precision against 645 in double on one segment-day. Behind it,
groundwater inflow `gwres_in` differs by more than 1 % on 2439 HRU-days
(largest 1839 of 7976 acre-inches, 23 %), `soil_moist_tot` on 1913 (1.23
of 7.66 inches), `snowmelt` on 277, `sroff` on 619; depression storage
`dprst_vol_open` on 1305 HRU-days, the largest a 3588 acre-inch
difference on an HRU-day where single precision holds 509. The released
code's own single vs double build (fourth comparison) gives the same
counts (`seg_outflow` 6544 segment-days above 1 %, same maximum), so
this is PRMS 5.2.1's sensitivity to the precision it is compiled at, not
anything the oracle changed. On hru_1 the same effect is small:
`seg_outflow` differs every day but at most 0.29 %, never above 1 %.

**Where precision bites: the day the snowpack clears.** Of drb_2yr's 765
HRUs, 73 ever diverge beyond 1 % from precision alone, none before day
34, median day 90. In 69 of them `snowcomp` jumps first, nearly always
`albedo`, `pk_den` and `pst` together -- alone (10 HRUs; example HRU
5631, 1979-02-04), with `imperv_evap` (8), with `contrib_fraction`,
`sroff` and what they feed (4 and more in smaller groups) -- or `tcal`
alone (5 HRUs; HRU 5407, 1979-03-24): the pack clears one day earlier in
one build than the other, and the three variables reset to zero on that
day (`snowcomp.f90`, the `Pst = 0.0D0` / `Pk_den = 0.0` / `Albedo = 0.0`
branches; the `Pkwater_equiv < DNEARZERO` tests in `srunoff.f90:987,1337`
are the same edge seen from the runoff side). The remaining four lead in
`soilzone` (`recharge` with `ssr_to_gw`, 2 HRUs; HRU 5674, 1979-07-30)
or `srunoff`. On hru_1 the single HRU's first jump is the same
`albedo`/`pk_den`/`pst` pattern with `contrib_fraction` and `hru_sroffp`,
1979-03-24, day 82. So the knife edge is the snowpack existence
threshold; depression storage (`dprst_vol_open`, 1305 HRU-days above
1 %) follows it rather than leading. A one-day shift of a pack-clearing
day moves that day's melt and runoff by 100 %, then recharge,
groundwater and streamflow by less for weeks.

**The code changes alone are an order smaller in streamflow and act
through the same edge.** `release_g0_double` vs `oracle_double` on drb_2yr:
`seg_outflow` above 0.1 % on 686 segment-days, above 1 % on 74 (largest
59 of 5265 cfs; largest relative 19 %); `gwres_in` above 1 % on 163
HRU-days, `snowmelt` on 26, `sroff` on 50. "Where it starts": 38 HRUs,
29 of them `snowcomp` first (`albedo`/`pk_den`/`pst`, 12 alone; example
HRU 5763, 1979-03-21), 7 `srunoff` (`imperv_evap` alone, 6; HRU 5509,
1979-03-15) and 2 `soilzone` (`potet_lower`) -- evaporation terms that
sit downstream of the pack. That matches the list in `../README.md`: the
value-changing local changes are the `snowcomp.f90` pack-clearing
conditions and the `CLOSEZERO` / `DNEARZERO` constants, i.e. a
deliberate move of this same threshold to where pywatershed puts it. On
hru_1 the code changes first show on day 3642 (1988-12-21, `freeh2o`),
and `seg_outflow` never differs by more than 1 %.

**Against PRMS as shipped** (`release_g0_single` vs `oracle_double`): the
sum of the two, dominated by precision -- `seg_outflow` above 1 % on
6549 segment-days (2.0 %), largest 8.4x; "where it starts" 76 HRUs, 71
`snowcomp` first. A user comparing the oracle's (or pywatershed's)
answers with the USGS-shipped executable on an NHM domain must expect
differences of this size, not rounding.

**PRMS 5.2.1.1 (`drb_2yr_nhm_stream_temp.md`): precision behaves as in
5.2.1; the code changes alone are the humidity fix.** Precision alone
gives the same picture as 5.2.1 on the same basin -- `seg_outflow` above
1 % on 6544 segment-days with the same 8.4x maximum, 76 HRUs diverging,
66 of them `snowcomp` first, none before day 34 -- as expected, since the
snow and runoff code is the same lineage. The code changes alone
(`release_g0_double` vs `oracle_double`) leave 130 of 134 variables
identical to the last digit. The four that differ are `humidity_hru`,
`seg_humid` and the two stream temperatures they feed, `seg_tave_water`
(above 1 % on 1264 segment-days, largest 4.6 degrees where the release
has 3.1) and `seg_tave_upstream`. The cause is in the release, not a
threshold: in released 5.2.1.1 `humidity_hru` and `seg_humid` are zero on
every HRU-day and segment-day of this run although the control names
`rhavg.cbh` and the file is present. `climate_hru.f90` passes `ierr = 2`
to `find_header_end` to mark the humidity file optional;
`utils_prms.f90` resets it to 0 only when the file is *missing*, so when
the file opens `ierr` comes back 2 and `climate_hru` takes the
"file absent" branch, `Humidity_cbh_flag = 0`. Released 5.2.1.1 therefore
never reads a humidity CBH file. The oracle's `climate_hru.f90` change
(`../README.md`, "Changes that alter computed values") removes that
signal and its branch, so the oracle's stream-temperature answers use the
file's humidity. The `stream_temp.f90` change (`Seg_humid` zeroed
before each step's accumulation in this same CBH case) cannot be
separated here, since the release's `seg_humid` is zero regardless; the
`seg_humid_*` controls take humidity from parameters
(`strmtemp_humidity_flag = 1`) and do not reach it.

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

Downloads `prms_5.2.1_linux.zip` into `prms_src/released/` (gitignored)
and checks its sha256 against `released.RELEASE_SHA256`, builds the four
binaries under `bin/` (`prms_5.2.1_<platform>_<variant>`,
gitignored), runs the control four times into
`domains/<domain>/output_probe_<variant>/` (gitignored; the domain's own
`output/` is removed, as any run removes it), converts, and writes the
report and `overlay_5.2.1.patch`. The release tree is rebuilt from the
zip on every run, so no overlay outlives the run that made it. `--no-run`
reuses the four output directories and only reports;
`--force` rebuilds the binaries. The unmodified build, for consumers
that need the csv writers as released:

    python -c "from prms_oracle import released; released.build_variants('5.2.1', ['release_single'], portability=True)"

writes `bin/prms_5.2.1_<platform>_release_single` (`'release_double'`
for the double-precision build of the same tree). The HRU-level search is
`prms_oracle.released.first_divergence`; the per-variable statistics are
`prms_oracle.compare.diff_stats`. Neither is part of any artifact key
(`oracle_key.CONVERTER_EXCLUDE`).

To look at one flip: the example `nhm_id` and date in a "where it
starts" row name an HRU and day; the four `output_probe_*/<variable>.nc`
files hold the values on either side.
