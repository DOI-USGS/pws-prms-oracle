# pws-prms-oracle

## Purpose

This "pywatershed PRMS oracle" establishes the reference answers for [PRMS](https://www.usgs.gov/software/precipitation-runoff-modeling-system-prms) ([1](#references), [2](#references)) and [GSFLOW (in PRMS-only mode)](https://www.usgs.gov/software/gsflow-coupled-groundwater-and-surface-water-flow-model) ([3](#references)) outputs used to test the fidelity of [pywatershed](https://github.com/DOI-USGS/pywatershed).

This repository:

- manages PRMS source code,
- builds and/or manages PRMS and GSFLOW binaries,
- distributes and runs test domains,
- converts model output to netCDF,
- publishes the output netCDF files as GitHub release assets content-keyed on 1) model source code, 2) compiler, 3) platform and 4) domain inputs.

The netCDF output files are the answers against which pywatershed tests.

The answers can be obtained in two ways: 1) remotely, by downloading published release assets from GitHub, or 2) locally, by running the reference models and converting their output to netCDF. Both are described below.

## Overview

This section surveys the choices underlying the generation of the answers against which pywatershed is tested and how those answers are managed and tracked.

### PRMS/GSFLOW source and customizations

PRMS:

- This repository can compile PRMS 5.2.1 and 5.2.1.1 as released by the USGS.
- The PRMS source distributed here is customized for pywatershed testing in three ways: 1) compile-time promotion of floats to 64-bit precision, 2) output in full "G0" precision, and 3) a short list of changes that alter computed values minimally (near-zero thresholds and snowpack clearing in 5.2.1; humidity handling and stream temperature in 5.2.1.1), each of which pywatershed implements too. All three are in the answers against which pywatershed tests, so the answers differ from a USGS-published executable. The subdirectory `prms_src/released_comparison/` measures this difference.
- No PRMS binaries are shipped; PRMS is always compiled from `prms_src/` into `bin/` where PRMS executables are gitignored.

For additional details on PRMS model provenance see [prms_src/README.md](prms_src/README.md).

GSFLOW:

- No GSFLOW source is distributed here.
- Binaries for an unreleased version of GSFLOW are provided. The binaries here promote floating-point variables to 64-bit precision and output full "G0" precision, which an official release of the same underlying code is unlikely to do.

### Compilers and platforms

Answers can be generated on the three platforms tested by pywatershed: linux-x86_64, macos-arm64 and windows-x86_64. On all three, we've chosen to compile PRMS using gfortran from conda-forge, pinned by `envs/conda-<platform>.lock`
(currently gfortran 15.3.0; `environment.yaml` asks for
`gfortran>=15.2.0,<16`). The GSFLOW binaries in `bin/` were built the
same way (conda-forge gfortran 15) for all three platforms. The lock file mentioned above is part of the answer key (described below), so a compiler bump produces new keys rather than silently changed answers.

### Domain inputs and control files

A description of the domains used for testing is found in [domains/README.md](domains/README.md).

Multiple control files may be present in any domain. These specify the model configuration to be run on the domain data.

### The oracle code

This repository contains a Python package, `prms_oracle/`, whose code can affect the answers (so it is part of the key). If answers are obtained remotely the user is not concerned with this code. If answers are obtained from a local oracle, please see [Generating the answers: a local clone](#generating-the-answers-a-local-clone) below for instructions on installing and using the package.

### Keys

Every answer set is content-keyed on 1) model source code, 2) compiler, 3) platform and 4) domain inputs, whether it was generated locally or by the continuous integration workflow.

The content tracked by the input (ikey) and output (okey) keys is summarized:

    ikey = sha256(
      domains/<domain>/** minus generated files
    )

    okey = sha256(
      ikey,
      prms_src/<version>/** or the GSFLOW binary,
      netCDF converter code (prms_oracle/*.py),
      PRMS variable tables (prms_oracle/variables_<version>.json),
      envs/conda-<platform>.lock,
      platform tag,
      control name
    )

where `sha256(...)` is the SHA-256 digest of its arguments, in hexadecimal, truncated to the first 16 characters.

The inputs key, `ikey`, hashes a domain's directory -- the parameter
file, the CBH forcing, every control and data file, everything the
model reads -- minus generated files. It changes only when a domain
input changes, so one inputs asset serves all of a domain's controls.

The outputs key, `okey`, hashes everything that determines one
control file's answers on one platform: the inputs key, the model source (for GSFLOW, the binary), the netCDF converter and its variable tables, the resolved environment (compiler included), the platform and the control name. One domain, `sagehen_gridded_5yr`, has a control file that reads CBH files generated by a separate control file (`make_cbh_only`). In that case, the outputs key also hashes the generating control file's outputs key.

The workflow uses keys on every run: for each `(domain, control)` it computes the keys from the checked-out tree and asks if that key already exists. If the key already exists, then nothing that could have changed the answers has changed and the run is skipped (
`workflow_dispatch` with `force` would rerun it anyway, if requested). If the computed key does not exist, then the workflow generates the answers for the computed key.

Locally, `generate` writes the keys beside the answers (`domains/<domain>/.oracle_ikey`; `.oracle_okey` in the control file's output directory, or in the domain directory beside the CBH netCDF files for a `make_cbh_only` control) and only one key of each kind is present at a time (one ikey per domain, one okey per control file): whatever was last run is the only answer set available locally. A rerun first compares the okey marker with the key computed from the tree and, when they match and every answer file is present, does nothing (`--force` reruns it); otherwise it regenerates.

### GitHub release assets

In contrast to the local oracle, old keys generally stay published in the GitHub release assets so that a consumer pinned to them keeps working (until pruned, `publish --prune-superseded`). Pins, discussed below, are just the set of ikeys and okeys a consumer expects.

When the repository is pushed to GitHub, a GitHub Actions workflow publishes input and answer sets as release assets with the corresponding keys in the name. Here are some example release asset names, for the `drb_2yr` domain and its `nhm` control:

    inputs_drb_2yr_19f6e77bb6f4b748.tar.gz
    outputs_drb_2yr_nhm_linux-x86_64_db45d990c56696b2.tar.gz
    outputs_drb_2yr_nhm_macos-arm64_db45d990c56696b2.tar.gz
    outputs_drb_2yr_nhm_windows-x86_64_db45d990c56696b2.tar.gz

following the pattern

    inputs_<domain>_<ikey>.tar.gz
    outputs_<domain>_<control>_<platform>_<okey>.tar.gz

`<domain>` is the directory name under `domains/`; `<control>` is the
control file's name without `.control` (`nhm_no_dprst.control` →
`nhm_no_dprst`); `<platform>` is one of the three tags above.

Note that the input assets contain all control files for the domain while each outputs asset holds the answers of one control file, named in the asset.

### Pins

pywatershed pins keys in `autotest/prms_oracle.toml`, copied from
`manifest_<domain>.json`, the list of keys main-branch runs have
produced ("Getting the answers" below).
`python -m prms_oracle.oracle_key <domain> <control>` prints a clone's
keys, which match the manifest only at the commit the workflow
published from.

### Adding or changing answers

Most pywatershed changes never touch the oracle: derived variables,
metadata and process changes are the consumer's. When a change needs
something new from PRMS -- an output variable added to a control, a
`prms_src/` edit, a new domain -- the procedure is:

1. Branch here; edit the control, source or domain. The workflow runs on
   the branch and publishes the new assets. Asset names are keys, so
   publishing from a branch is safe: main later computes the same key
   and finds the asset present. The run's summary lists the new keys.
2. Branch on the consumer and pin those keys; its own workflow fetches them, so
   the feature is tested end to end before the oracle branch merges.
3. Merge the oracle branch first. A consumer's main may pin only keys
   listed in `manifest_<domain>.json`, which only main-branch runs
   update.

## Getting the answers: release assets

Each domain has one release (tagged with the domain name) holding `inputs_*` and
`outputs_*` assets and `manifest_<domain>.json`, the list of keys
produced from the main branch. A consumer pins keys from that manifest.

The repository is internal to DOI-USGS. Reading its release assets needs
a GitHub token (a classic personal access token with the `repo` scope,
SSO-authorized for the organization) and goes through the API:

1. `GET https://api.github.com/repos/DOI-USGS/pws-prms-oracle/releases/tags/<domain>`
   with `Authorization: Bearer <token>` lists the assets with their API
   `url`s.
2. `GET <asset url>` with `Accept: application/octet-stream` and the
   token answers 302 to a signed storage URL.
3. Follow the redirect **without** the token (the storage host rejects a
   request carrying both). `curl -L` does this; Python's `urllib` does
   not, so handle the redirect by hand.

The anonymous URL `https://github.com/DOI-USGS/pws-prms-oracle/releases/download/<domain>/<asset>`
returns 404 while the repository is internal.

Pin the keys from `manifest_<domain>.json`:

    gh release download <domain> -R DOI-USGS/pws-prms-oracle --pattern manifest_<domain>.json -O -

A clone's `python -m prms_oracle.oracle_key --all` gives the same keys
only at the commit the workflow published from.

Reference implementation: pywatershed's `test_data/generate/oracle_fetch.py`
with its pin file `autotest/prms_oracle.toml`.

### What the consumer adds

The oracle publishes PRMS output only. Derived answer variables
(previous-timestep states, `*_change`, `through_rain`, `infil_hru`,
`seg_lateral_inflow`, ...) are the consumer's job: computing them
imports pywatershed's process classes, and the oracle does not depend
on pywatershed so that pywatershed changes can never change the
answers. pywatershed computes them in
`test_data/generate/prms_diagnostic_variables.py` when it populates its
`test_data/` from the oracle.

## Generating the answers: a local clone

### Installation

    conda create -n prms_oracle --file envs/conda-osx-arm64.lock   # or linux-64, win-64
    conda activate prms_oracle
    pip install -e . --no-deps

`envs/conda-<platform>.lock` is the exact environment the workflow builds
and runs in, solved from `environment.yaml` by `conda-lock` (recipe in that file);
its bytes are part of the answer key, so create the environment from the
lock rather than from `environment.yaml` or a system gfortran. On macOS the checked-in GSFLOW
binaries also need the environment's gfortran runtime on the default
library path: `.github/scripts/symlink_gfortran_mac.sh` (uses sudo).

### Usage

One domain x control at a time; all commands run from the repository root.

    python -m prms_oracle.oracle_key drb_2yr nhm          # the asset names and keys
    python -m prms_oracle.publish drb_2yr nhm --exists    # exit 0 if already published
    python -m prms_oracle.generate drb_2yr nhm            # build, run, convert
    python -m prms_oracle.publish drb_2yr nhm             # pack and upload (needs gh)

`generate` compiles `prms_src/<version>/` into `bin/` on first use, runs the
model in `domains/drb_2yr/`, and writes `domains/drb_2yr/output/*.nc`. Once
the output directory is checked it holds exactly what the outputs asset
packs -- the netCDF files, PRMS's `soltab_debug`, four of PRMS's csv files
(`--remove-csvs` deletes the rest) and `.oracle_okey`, the key under which
it is published (`domains/drb_2yr/.oracle_ikey` for the inputs) -- and every
file in it is read-only; a rerun makes them writable again.
`python -m prms_oracle.oracle_key --all` lists every domain x control.
`python -m prms_oracle.compare <new_dir> <ref_dir>` compares two output
directories variable by variable.

The GitHub Actions workflow (`.github/workflows/oracle.yaml`) runs the same
four steps for every domain x control on Linux, macOS and Windows; a
control whose outputs asset already exists is skipped.

### Reproducing a published answer set

1. Check out the commit that produced it (the key depends on the
   repository contents).
2. `python -m prms_oracle.oracle_key <domain> <control>` — the `okey` must
   match the asset name `outputs_<domain>_<control>_<platform>_<okey>.tar.gz`.
3. `python -m prms_oracle.generate <domain> <control>`.
4. Download the asset and compare:
   `python -m prms_oracle.compare domains/<domain>/output <unpacked>/<domain>/output`.

Answers depend on the platform; compare against the asset for yours.
Every netCDF in an answer set records what produced it in global
attributes: `model` (the control file's `executable_desc`),
`model_source`, `model_build` (PRMS is a double-precision build, `make
DBL_PREC=true`, `-freal-4-real-8`, with the gfortran the platform's lock
file pins), `platform` and `converter`.

The precision matters: PRMS 5.2.1 compiled in single precision, as USGS
ships it, and in double give answers that differ on an NHM ([4](#references)) basin by more
than 1 % on 2 % of segment-days (several-fold on single days), and the
difference starts on the day a snowpack clears. The comparison, with the
oracle's code changes separated from the precision, is in
`prms_src/released_comparison/`; `python -m prms_oracle.released`
reproduces it.

### Pointing a consumer at a clone

`output*/` is never committed. Generate each domain x control you need
(see Usage; a compiler environment is required), then point the consumer
at `domains/`. pywatershed reads it through `PWS_ORACLE_DIR`:

    export PWS_ORACLE_DIR=/path/to/pws-prms-oracle/domains

## Maintenance

Known changes to the PRMS source that are not yet applied, and would
rekey every asset when they land, are listed in
[MAINTENANCE.md](MAINTENANCE.md).

At each release, bump the commit pins of the three GitHub Actions in
`.github/workflows/oracle.yaml` (`uses: <action>@<commit>  # <tag>`):

    gh api repos/actions/checkout/git/ref/tags/v6 --jq .object.sha
    gh api repos/mamba-org/setup-micromamba/git/ref/tags/v3 --jq .object.sha
    gh api repos/actions/setup-python/git/ref/tags/v5 --jq .object.sha

Pinning to commits rather than tags means a moved tag cannot change what
runs in the workflow that publishes the assets. After editing
`environment.yaml`, re-solve the three lock files (recipe in its header).

## Citation

Not yet released; a recommended citation and DOI will be added at release.

## Contact

James L. McCreight, jmccreight@usgs.gov. Report problems in this
repository's issue tracker.

## Disclaimer and license

[DISCLAIMER.md](DISCLAIMER.md) · [LICENSE.md](LICENSE.md)

## References

1. Markstrom, S.L., Regan, R.S., Hay, L.E., Viger, R.J., Webb, R.M.T., Payn, R.A., and LaFontaine, J.H., 2015, PRMS-IV, the precipitation-runoff modeling system, version 4: U.S. Geological Survey Techniques and Methods, book 6, chap. B7, 158 p., <https://doi.org/10.3133/tm6B7>
2. Regan, R.S., and LaFontaine, J.H., 2017, Documentation of the dynamic parameter, water-use, stream and lake flow routing, and two summary output modules and updates to surface-depression storage simulation and initial conditions specification options with the Precipitation-Runoff Modeling System (PRMS): U.S. Geological Survey Techniques and Methods, book 6, chap. B8, 60 p., <https://doi.org/10.3133/tm6B8>
3. Markstrom, S.L., Niswonger, R.G., Regan, R.S., Prudic, D.E., and Barlow, P.M., 2008, GSFLOW -- Coupled ground-water and surface-water flow model based on the integration of the Precipitation-Runoff Modeling System (PRMS) and the Modular Ground-Water Flow Model (MODFLOW-2005): U.S. Geological Survey Techniques and Methods 6-D1, 240 p., <https://doi.org/10.3133/tm6D1>
4. Regan, R.S., Markstrom, S.L., Hay, L.E., Viger, R.J., Norton, P.A., Driscoll, J.M., and LaFontaine, J.H., 2018, Description of the National Hydrologic Model for use with the Precipitation-Runoff Modeling System (PRMS): U.S. Geological Survey Techniques and Methods, book 6, chap. B9, 38 p., <https://doi.org/10.3133/tm6B9>
