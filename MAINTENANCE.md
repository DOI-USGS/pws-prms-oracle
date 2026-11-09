# Maintenance ledger

Changes owed to the oracle that are known, not yet applied, and would
rekey every asset when they land. Each entry says where the change
goes, why it waits, and what has been verified. Applied entries move
to `prms_src/README.md` "Local changes" and are deleted here.

## PRMSSnow mass leak: `freeh2o` overwritten on rain into a cold pack

Reported Oct 22, 2026 from pws_phoenix; not yet a pywatershed issue.
Not blocking: pywatershed's snow test against the oracle is skipped for
its knife edges, and the effect on answers is <= 1.1e-7 inch (drb_2yr) and
self-cancelling. The fix lands here (then pywatershed matches it), not
in pywatershed first.

**Where:** `prms_src/prms5.2.1/prms/snowcomp.f90:1668-1674`, in
`ppt_to_pack`, branch 1.1.3 (rain in excess of the amount that brings
the pack to isothermal):

```fortran
Pk_ice = Pk_ice + pndz
...
Freeh2o = Net_rain - pndz
```

The branch assumes a pack with a heat deficit (`Pk_def > 0`) holds no
free water; it can hold a trace. `Pkwater_equiv` was already
incremented by the full `Net_rain`, so afterwards
`Pk_ice + Freeh2o != Pkwater_equiv` by the prior `Freeh2o`; the mass
reappears as `Snowmelt` when the pack dies. The glacier branch at
line 1692 accumulates correctly (`Freeh2o = Freeh2o + Net_rain`).
Same line in `pywatershed/hydrology/prms_snow.py:1439`
(`_calc_ppt_to_pack`).

**Fix (one line, both codes):** `Freeh2o = Freeh2o + Net_rain - pndz`.

**Evidence (drb_2yr, pws_phoenix port, bit-identical to pywatershed's
numpy path before the fix):** per-step residual
`(net_rain + net_snow) - (snow_evap + snowmelt + through_rain) -
(freeh2o_change + pk_ice_change)` is <= 8e-15 except 18 hru-days in
equal-and-opposite pairs per HRU: +`freeh2o_prev` on the rain day (the
9 with `pk_def > 0` at the start of the step), the same amount negative
at pack death; max 1.1e-7 inch (hru 361, steps 75/79; hru 317, steps
49/63). After the fix: max 8.1e-15 over 559,215 hru-days. pywatershed's
Budget runs at rtol = atol = 1e-5 and never saw it.

**Reproducer:** PRMSSnow on drb_2yr with `budget_type="error"` and
tolerance 1e-9 raises at step 75 (0-based; 1979-03-17, drb_2yr starts
1979-01-01).

**Related, not fixed:** the `snow_evap < 0` / `avail_et < 0`
corrections at the end of `_calc_snowevap` (`snowevap` in
`snowcomp.f90`) also move mass into `pkwater_equiv` without touching
`pk_ice` / `freeh2o`; unreachable under valid parameters
(`potet_sublim * snowcov_area <= 1`, `hru_intcpevap <= potet`). A
debug-mode invariant `pk_ice + freeh2o == pkwater_equiv` would catch
both.

**Verified Oct 22, 2026:** the `snowcomp.f90` line text and location;
the step-75 date. Not verified: that pywatershed's numpy and numba
paths both carry the line.

**To do:** open a pywatershed issue; apply here; add the `Pk_ice +
Freeh2o` invariant to the oracle's checks or to pywatershed's Budget.

## Open questions (no rekey)

Carried over from the retired `PLAN.md`:

- When/whether DOI-USGS/pws-prms-oracle can be promoted to public; it
  removes the fork-PR limitation (consumer domain jobs skip without
  `PRMS_ORACLE_TOKEN`).
- Cleanup of superseded keys: never, or after N newer keys
  (`publish --prune-superseded --keep N`).
- Asset sizes for reference (zlib-4 netCDF, uncompressed tar):
  drb_2yr/output 345 MB, ucb_2yr/output 1.6 GB per control (the only
  one near GitHub's 2 GB per-file cap; split by variable group if it
  crosses), fgr output_analysis 245 MB.
