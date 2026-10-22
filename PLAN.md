# pws-prms-oracle: plan

Status: design in progress (Oct 18, 2026). Decided items are marked
DECIDED; the rest are open and listed at the end.

## Purpose

Build the PRMS/GSFLOW Fortran binaries, run the test domains, convert
the output to netCDF, and publish the results as versioned artifacts
that pywatershed and pws_phoenix CI download instead of regenerating.

Today pywatershed CI compiles PRMS and reruns every domain on every
domain job (~half its wall time). pws_phoenix tests read those answers
through a sibling pywatershed clone and have no CI at all without them.

## Pipeline (DECIDED)

    build binary -> run domains -> convert to netCDF -> publish artifact

The oracle publishes PRMS-converted netCDF ONLY. The derived variables
(`*_old`, `*_change`, the multi-file "final" diagnostics) are NOT
produced here: that step (`pywatershed/test_data/generate/
prms_diagnostic_variables.py`) imports pywatershed process classes, and
the oracle must not depend on pywatershed so that pywatershed changes
never invalidate its outputs. Consumers derive those variables locally
after download (cheap xarray arithmetic; revisit only if it proves slow).

## Repo contents (DECIDED)

- `prms_src/` -- the PRMS sources (5.2.1, 5.2.1.1), moved from
  pywatershed. They are modified from the originals for oracle purposes,
  so the oracle is their proper home.
- `bin/` -- the checked-in GSFLOW 2.4.0 binaries (no GSFLOW source
  available); provenance in pywatershed's `bin/README.md` carries over.
- `domains/<domain>/` -- the domain INPUTS (parameters, CBH, `*.control`)
  moved from `pywatershed/test_data/<domain>/` (212 MB git-tracked today).
  Domains: hru_1, drb_2yr, ucb_2yr, sagehen_5yr, sagehen_gridded_5yr,
  fgr_ag_2yr; 16 domain x control combinations (`sagehen_5yr/sagehen.control`,
  full cascades with monthly output, was dropped Oct 19, 2026: pywatershed's
  CI never ran it and nothing consumes its answers).
- `prms_oracle/` -- the pywatershed-free build + run + convert + publish
  package (replaces pywatershed's `test_data/generate/` scripts; NOT
  prms_diagnostic_variables). `prms_oracle/oracle_key.py` computes the
  content key (below), runnable locally.
- `environment.yaml` -- the build/run env specs; `envs/conda-<platform>.lock`
  the resolved environments CI installs (conda-lock, one per platform).

`pywatershed/pywatershed/data/` (package data) is untouched. Audit
pywatershed for `test_data` uses that are neither inputs nor answers and
handle them as they arise.

## Artifacts and keys (DECIDED)

Two asset kinds per domain, so inputs are not duplicated across the
control x platform outputs:

    inputs_<domain>_<ikey>.tar.gz
        parameters, CBH netCDF, all *.control, *.data, .oracle_ikey
        ikey = sha256( domains/<domain>/** minus run products )

    outputs_<domain>_<control>_<platform>_<okey>.tar.gz
        output_<control>/: the declared variables' *.nc, soltab_debug
        (print_debug 5), hru_ppt/intcp_stor/potet/gwres_stor.csv
        (PRMS's own csv, for pywatershed's csv reader), .oracle_okey
        okey = sha256( ikey,
                       prms_src/<version for this control>/**,
                       convert/**,
                       envs/conda-<platform>.lock  (resolved environment),
                       platform tag,
                       control name )

Platforms: all three that pywatershed tests on -- linux-x86_64,
macos-arm64, windows-x86_64 -- so 16 x 3 = 48 output assets per key set.
Compiler = conda-forge gfortran, pinned; the pin is inside the key, so a
compiler bump produces new keys rather than silently moving answers.

The key covers everything that determines the output, so "asset exists"
means "nothing relevant changed" by construction. Old keys stay
published; consumers pinned to them keep working.

Generated CBH (sagehen_gridded_5yr): PRMS produces the CBH there in
WRITE_CLIMATE mode (`*_make_cbh_only.control`, ~600 MB of `.day` text),
and the cascades control then reads them. Inside the oracle this is a job
dependency; the `.day` files are intermediate and never published. What
ships is the netCDF CBH (prcp/tmax/tmin.nc; 5609 hru x 5 yr, zlib --
tens of MB each), as the make_cbh_only control's "outputs" asset. The
cascades control's okey includes that asset's key. Consumers never
reconstitute CBH.

## Hosting (DECIDED)

GitHub Releases on the oracle repo: permanent, 2 GB per-file cap. One
release per domain (tag = domain name); assets are appended over time.
Actions artifacts were rejected: 90-day expiry regardless of visibility.

Visibility (DECIDED): the repo lives under the DOI-USGS org as
INTERNAL (public may follow later and takes time). Consequences:

- Release downloads from an internal repo need authentication. A
  workflow's default `GITHUB_TOKEN` is scoped to its own repo, so each
  consumer (pywatershed, pws_phoenix) stores a fine-grained PAT with
  read-only Contents on the oracle repo as a secret, `PRMS_ORACLE_TOKEN`
  (same mechanism as the mpix/mpixarray CI mirrors).
- The fetch helper uses the token when `PRMS_ORACLE_TOKEN` is set and
  plain `.../releases/download/<tag>/<asset>` URLs otherwise, so a later
  promotion to public is "delete the secret", not a code change.
- GitHub withholds secrets from `pull_request` runs that come from
  forks, so fork PRs cannot fetch answers while the repo is internal:
  consumer domain jobs gate on the token (a step checks the env var and
  sets an output; `if:` cannot read secrets directly) and skip without
  it, leaving lint + domainless tests. This limitation disappears once
  the repo is public; a public oracle serves forks unchanged because the
  fetch URL points at the canonical oracle, not the fork.
Compression: the netCDF are already zlib-4, so compression gains little
(tar.gz via Python's tarfile -- portable across the three runners);
ucb_2yr/output at 1.6 GB per control is the only asset near the cap --
split it by variable group if it ever crosses.

## Workflow (DECIDED in shape)

On push to main: a matrix job per domain x control computes the key and
checks for the asset. Exists -> exit (a docs-only merge runs zero PRMS
jobs; an input edit reruns one domain). Missing -> build, run, convert,
upload. `workflow_dispatch` with `force: true` reruns regardless.

## Consumers (DECIDED in shape)

pywatershed and pws_phoenix each carry a manifest (`prms_oracle.toml`:
domain/control -> key) and a fetch helper that downloads and unpacks the
asset into their test-data location, then run the local derivation step.
Bumping an answer set is a reviewed commit -- the place where snow
knife-edge changes become visible instead of shifting silently under CI.

pws_phoenix: `tests/conftest.py` hardcodes
`parents[2] / "pywatershed" / "test_data"`; it needs an env-var override
pointing at the fetched data.

## Local layout (DECIDED)

Sibling clone under mpix_meta (`mpix_meta/pws-prms-oracle/`), driven by
`git_cmd_repos.sh` like the other siblings; not a submodule (consumers
pin by artifact key, not git ref).

## Variable metadata comes from the PRMS source (DECIDED)

Converting a PRMS csv to netCDF needs, per variable, its dimension
(`nhru` -> `nhm_id`, `nsegment` -> `nhm_seg`) and type (`real` ->
float32, `double` -> float64); description and units are cosmetic (no
consumer test reads answer-file attributes). pywatershed's
`static/metadata/*.yaml` was itself generated from PRMS's xml, i.e. from
the `declvar` calls in the Fortran:

    IF ( declvar(MODNAME, 'gw_upslope', 'ngw', Ngw, 'double', &

so the oracle derives its own table by scanning `prms_src/<version>/`
(`prms_oracle/declvar_scan.py` -> committed `variables_<version>.json`,
reviewable in diffs). The table has the same provenance as the binary,
is covered by the key, and pywatershed metadata changes can never reach
the oracle. Caveat: GSFLOW's source is not in the repo, so fgr_ag_2yr
uses the PRMS 5.2.1 table by name (GSFLOW embeds the PRMS modules), with
dim cross-checked against the control file's `nhruOutVar_names` /
`nsegmentOutVar_names` lists.

Findings from the first scan (Oct 18, 2026), PRMS 5.2.1 vs pywatershed's
yaml for the 112 drb csv variables: the first `declvar` argument is a
module-name variable (`MODNAME`, `Soilzone_module`, `'gwflow'`, ...),
so the scan matches any first argument; PRMS declares most variables
`real` while every existing answer file is float64 -- the
`-freal-4-real-8` build promotes them, so the rule is real/double ->
float64, integer -> int32; `var_category` exists only in pywatershed's
yaml (read only by its Budget code, never from answer files) and is
dropped; `gwres_in` is missing from the yaml and was therefore written
float32 -- the declaration makes it float64 (an intended difference).

**Step-1 result (Oct 18, 2026, macos-arm64, conda gfortran 15.3):**
the oracle's build -> run -> convert reproduces pywatershed's CURRENT
pipeline exactly: `prms_oracle.compare` on drb_2yr/nhm = 111 of 112
csv-derived files identical (the 112th, `seg_lateral_inflow`, is
pywatershed's derived overwrite). The July-2026 answers that had been
sitting in `pywatershed/test_data/drb_2yr/output/` (now
`output_jul6/`) differ from both at 1e-16 (16- vs 17-digit csv output
-- the G0 patch came after them) AND at ~1.5e-8 in potet/hru_actet
from day 1: they predate four prms_src commits (cascades port, G0
patch) and their binary is gone, so they cannot be reproduced. Lesson
for topic 3: answers are a function of (source, compiler, platform),
all three must be in the key, and consumer tolerances must be
validated against ORACLE answers, not against whatever a developer's
machine produced once. Consumer check: pws_phoenix's serial suite against the fresh drb answers = 211/212; the one failure was the chain test's cancellation variable `seg_stor_change` in snow_live mode (0.152% outliers vs 0.1% allowed) -- given a per-variable allowance (2.5e-3) in tests/test_prms_channel.py. The soltab tables are the one metadata
exception (declvar calls commented out in soltab.f90; hardcoded in
`soltab.py`).

## Updating the oracle: the PR procedure (DECIDED)

Most pywatershed / pws_phoenix changes never touch the oracle: new
derived variables, metadata edits, process changes are consumer-only.
When a feature DOES need something new from PRMS (a new output variable
requested in a control, a `prms_src` modification, a new domain):

1. Branch on pws-prms-oracle; edit control / source / domain. CI runs
   on the PR branch and PUBLISHES the new assets. This is safe because
   assets are content-addressed: names are keys, so publishing from a
   branch is idempotent (main later computes the same key and finds the
   asset present). The run's summary lists the new keys.
2. Branch on the consumer; bump its manifest to those keys; its CI
   fetches them and the feature is tested end to end BEFORE the oracle
   PR merges. Two parallel feature branches, coupled only by the key
   string, never by lockstep merging.
3. Ordering rule: the oracle PR merges first. A consumer's develop/main
   may only pin keys that oracle main has produced. Oracle main commits
   `manifest_<domain>.json` (a RELEASE ASSET, updated only by
   main-branch runs -- avoids CI pushing commits); a consumer CI check is
   "every pinned key is in the domain's manifest". Keys from
   abandoned oracle PRs are the only orphans, and the manifest is what
   makes them prunable.

## Migration order (DECIDED)

1. Oracle repo first, while pywatershed keeps generating locally.
2. A pywatershed branch: delete `prms_src/`, `bin/`, the test_data
   inputs, and the run/convert scripts; keep
   `prms_diagnostic_variables.py` as the local derivation step; add
   manifest + fetch helper; point CI at them.
3. pws_phoenix: manifest + fetch helper + conftest env-var override
   (its CI also needs mpix and mpixarray reachable -- private mirrors
   via the same PAT mechanism).

## Work items for step 1

- Make the run/convert scripts pywatershed-free. Today they import it
  (`pws.utils.cbh_file_to_netcdf`, `pws.Control.load_prms`,
  `pws.utils.compile_prms`, ...): extract the needed pieces into
  `convert/` rather than depending on the package.
- `oracle_key.py` and the matrix workflow with the exists-check and
  `force` dispatch input.
- Release layout + asset naming as above; `manifest_<domain>.json`
  release asset listing every key produced from main (what consumers
  may pin). DONE: `oracle_key.py`, `publish.py`, `.github/workflows/
  oracle.yaml` (matrix os x domain; one job runs the domain's controls
  in sorted-reverse order so make_cbh_only precedes its readers).
- `declvar_scan.py` + the generated variable tables.
- Acceptance test for the converter: `pywatershed/test_data/drb_2yr/
  output/` still holds the 113 PRMS csv files its `.nc` were made from;
  rerun the oracle converter on them and require identity with the
  existing non-derived `.nc` files (no PRMS run needed).
- Copy (not history-preserving move) of `prms_src/`, `bin/`, and the
  domain inputs from pywatershed.

## Open

- When/whether DOI-USGS/pws-prms-oracle can be promoted to public.
- Cleanup of superseded keys (never, or after N newer keys).
- Sizes for reference (zlib-4 netCDF, uncompressed tar): drb_2yr/output
  345 MB, ucb_2yr/output 1.6 GB per control, fgr output_analysis 245 MB.
