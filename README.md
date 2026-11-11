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
- The PRMS source distributed here is customized for pywatershed testing in three ways: 1) compile-time promotion of floats to 64-bit precision, 2) output in full "G0" precision, and 3) a short list of changes that alter computed values (near-zero thresholds and snowpack clearing in 5.2.1; humidity handling and stream temperature in 5.2.1.1), each of which pywatershed implements too. All three are in the answers against which pywatershed tests, so the answers differ from a USGS-published executable. The subdirectory `prms_src/released_comparison/` measures this difference.
- No PRMS binaries are shipped; PRMS is always compiled from `prms_src/` into `bin/` (the PRMS executables there are gitignored).
- One known defect of PRMS's own is carried unchanged, so the answers reproduce the released model there: in `snowcomp.f90`, rain on a cold pack overwrites the pack's free water, a mass-balance slip of up to 1.1e-7 inch on isolated days (measured on drb_2yr only) that cancels when the pack melts. `MAINTENANCE.md` quantifies it and holds the one-line fix, which lands here and in pywatershed together, rekeying every asset.

For additional details on PRMS model provenance see [prms_src/README.md](prms_src/README.md).

GSFLOW:

- No GSFLOW source is distributed here.
- Binaries for an unreleased version of GSFLOW are provided. The binaries here promote floating-point variables to 64-bit precision and output full "G0" precision, which an official release of the same underlying code is unlikely to do.
- The GSFLOW answers (`fgr_ag_2yr`) have no independent reference: `prms_src/released_comparison/` compares PRMS answers with PRMS as the USGS releases it, but the GSFLOW binaries are built from source not yet released, so until GSFLOW releases, the binaries themselves are the only reference for those answers.
- On Windows, the `fgr_ag_2yr` `spinup` answers are not reproducible bit for bit in two variables: `ag_irrigation_add` and `ag_soilwater_deficit`, at three HRUs (zero-based indices 95, 96, 97) on every day, hold either `0.0` or a value smaller than 1e-307 inch that changes from run to run. Read those values as zero. Every other file of that answer set, and every `fgr_ag_2yr` answer on Linux and macOS, reproduces byte for byte (`prms_oracle.reproduce`).

### Compilers and platforms

Answers can be generated on the three platforms tested by pywatershed: linux-x86_64, macos-arm64 and windows-x86_64. On all three, we've chosen to compile PRMS using gfortran from conda-forge, pinned by `envs/conda-<platform>.lock`
(currently gfortran 15.3.0; `environment.yaml` asks for
`gfortran>=15.2.0,<16`). The GSFLOW binaries in `bin/` were built the
same way (conda-forge gfortran 15) for all three platforms. The lock file mentioned above is part of the outputs key (described below), so a compiler bump produces new keys rather than silently changed answers.

### Domain inputs and control files

A description of the domains used for testing is found in [domains/README.md](domains/README.md).

A domain holds one or more control files, each specifying a model configuration to run on the domain's data.

### The oracle code

This repository contains a Python package, `prms_oracle/`, whose code can affect the answers (so it is part of the outputs key, described below). If answers are obtained remotely the user is not concerned with this code. If you want to obtain answers from a local oracle, please see [Local oracle usage](#local-oracle-usage-generating-the-answers-on-your-machine) below for instructions on installing and using the package.

### Keys

Every input and answer set is content-keyed on 1) model source code, 2) compiler, 3) platform and 4) domain inputs, whether it was generated locally or by the continuous integration workflow.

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
      control name,
      okey of the domain's make_cbh_only control, when it has one
    )

where `sha256(...)` is the SHA-256 digest of its arguments, in hexadecimal, truncated to the first 16 characters.

The inputs key, `ikey`, hashes a domain's directory -- the parameter
file, the CBH forcing, every control and data file, everything the
model reads -- minus generated files. It changes only when a domain
input changes, so one inputs asset serves all of a domain's controls.

The outputs key, `okey`, hashes everything that determines one
control file's answers on one platform: the inputs key, the model source (for GSFLOW, the binary), the netCDF converter and its variable tables, the resolved environment (compiler included), the platform and the control name. One domain, `sagehen_gridded_5yr`, has a control file that reads CBH files generated by a separate control file (`make_cbh_only`). In that case, the outputs key also hashes the generating control file's outputs key.

Keys decide whether a model has already been run: for each `(domain, control)` keys are computed from the checked-out tree and compared to the existing key(s). If the computed key already exists, then nothing that could have changed the answers has changed and no model is run (options exist to force a re-run). If the computed key does not exist, the answers are generated under the computed key.

Locally, only one key of each kind can be present at a time (one ikey per domain and one okey per `(domain, control)`): whatever was last run is the only answer set available. And the keys are written beside the answers (`domains/<domain>/.oracle_ikey`; `.oracle_okey` in the control file's output directory, or in the domain directory beside the CBH netCDF files for a `make_cbh_only` control).

### GitHub release assets

A GitHub release is used here only as a container: one per domain,
created once, with assets added over time; it is not a version of
this software (for that see Citation). In contrast to the local oracle, old keys generally stay published in the GitHub release assets so that a consumer pinned to them keeps working (until pruned by maintainers). Pins, discussed below, are the set of ikeys and okeys a consumer expects.

When the repository is pushed to GitHub, a GitHub Actions workflow publishes inputs and outputs (answers) release assets with the corresponding keys in the name. Here are some example release asset names, for the `drb_2yr` domain and its `nhm` control:

    inputs_drb_2yr_19f6e77bb6f4b748.tar.gz
    outputs_drb_2yr_nhm_linux-x86_64_33049a7057077ffd.tar.gz
    outputs_drb_2yr_nhm_macos-arm64_db45d990c56696b2.tar.gz
    outputs_drb_2yr_nhm_windows-x86_64_4fc813b918856b7c.tar.gz

following the pattern

    inputs_<domain>_<ikey>.tar.gz
    outputs_<domain>_<control>_<platform>_<okey>.tar.gz

`<domain>` is the directory name under `domains/`; `<control>` is the
control file's stem (name without `.control`, e.g. `nhm_no_dprst.control` →
`nhm_no_dprst`); `<platform>` is one of the three tags listed above.

Note that the inputs assets contain all control files for the domain while each outputs asset holds the answers of one control file, named in the asset.

### Pins

A consumer's pins are the ikeys and okeys it tests against, recorded in
its own repository. The keys it may pin are listed in
`manifest_<domain>.json`, an asset on each domain's GitHub release
beside the inputs and outputs assets (not a file in this repository),
updated only by main-branch workflow runs; under `commits` it also
records the commit that published each key. pywatershed pins keys in
`autotest/prms_oracle.toml`, copied from the manifest
([Remote oracle usage](#remote-oracle-usage-getting-the-release-assets) shows how to download it).

### Adding or changing answers

Most pywatershed changes never touch the oracle: derived variables,
metadata and process changes belong to the consumer. When a change needs
something new from PRMS -- an output variable added to a control, a
`prms_src/` edit, a new domain -- the procedure is:

1. Branch this repository; edit the control, source or domain. The
   workflow runs on every pushed branch and uploads the new assets to
   the domain's GitHub release (though the keys reach the manifest only when the workflow runs on main). Asset names are keys, so publishing from a branch is safe: upon merge, main computes the same key, finds the asset present and adds the keys to the manifest. The new keys can be obtained locally by running
   `python -m prms_oracle.oracle_key <domain> <control>` at that commit
   (`--toml` prints all of them, every platform, as a pin file). The
   GitHub Actions log of the run prints `uploaded: <asset>` for each
   asset on each platform.
2. Branch on the consumer and pin the keys obtained above; its own workflow fetches them, so
   the feature is tested end to end before the oracle branch merges.
3. Merge the oracle branch first. A consumer's main should pin only keys
   listed in `manifest_<domain>.json`, which only main-branch runs
   update.

## Remote oracle usage: Getting the release assets

Release assets are organized by domain, one GitHub release per domain
(<https://github.com/DOI-USGS/pws-prms-oracle/releases>; e.g.
<https://github.com/DOI-USGS/pws-prms-oracle/releases/tag/drb_2yr>).
Under each domain, multiple `inputs_*` and `outputs_*` assets can be
found and the `manifest_<domain>.json`
lists the keys produced from the main branch (keys from other branches
are published but not listed). A consumer pins keys from that manifest
and downloads the assets it pins.

The oracle publishes converted model output only. Derived quantities
(previous-timestep states, `*_change`, ...) are the consumer's to
compute. This keeps the oracle independent of pywatershed, so that
pywatershed changes can never change the answers.

Assets download from the release's plain URL:

    https://github.com/DOI-USGS/pws-prms-oracle/releases/download/<domain>/<asset>

and the manifest, for choosing which keys to pin, is the asset
`manifest_<domain>.json` on the same release:

    gh release download <domain> -R DOI-USGS/pws-prms-oracle --pattern manifest_<domain>.json -O -

(While the repository is internal to DOI-USGS, the plain URL returns
404 and downloads need a GitHub token -- a classic personal access
token with the `repo` scope, SSO-authorized for the organization -- and
go through the API: `GET https://api.github.com/repos/DOI-USGS/pws-prms-oracle/releases/tags/<domain>`
with `Authorization: Bearer <token>` lists the assets with their API
`url`s; `GET <asset url>` with `Accept: application/octet-stream` and
the token answers 302 to a signed storage URL; follow the redirect
**without** the token, since the storage host rejects a request
carrying both. `curl -L` does this; Python's `urllib` does not, so
handle the redirect by hand. A consumer's workflow stores the token as
a secret and skips its oracle-dependent jobs when the secret is absent,
as it is for pull requests from forks. Once the repository is public,
all of this reduces to the plain URL.)

Reference implementation: pywatershed's `test_data/generate/oracle_fetch.py`
with its pin file `autotest/prms_oracle.toml`.

## Local oracle usage: Generating the answers on your machine

### Installation

From the root of a clone of this repository:

    conda create -n prms_oracle --file envs/conda-osx-arm64.lock   # or linux-64, win-64
    conda activate prms_oracle
    pip install -e . --no-deps
    git config core.hooksPath .githooks   # optional: ruff check + format before each commit

The install must be editable (`-e`) and from a clone: the package finds
`bin/`, `prms_src/`, `domains/` and `envs/` relative to its own source
files, and those directories are what the keys hash. A plain
`pip install .` or a wheel puts the package in `site-packages`, where
none of them exist.

We create the environment from the lock rather than from
`environment.yaml` or a system gfortran because
`envs/conda-<platform>.lock` is the exact environment the workflow
builds and runs in (solved from `environment.yaml` by `conda-lock`,
recipe in that file) and its bytes are part of the outputs key.
The optional hook (`.githooks/pre-commit`) runs the environment's own
ruff before each commit; it is the same check the workflow's `lint` job
enforces on push.

On macOS the checked-in GSFLOW binaries also need the environment's gfortran runtime on the default library path: `.github/scripts/symlink_gfortran_mac.sh` (uses sudo).

### Usage: generate the answers locally

All commands run from the repository root. To generate every answer
set:

    python -m prms_oracle.generate --all

This compiles PRMS from `prms_src/<version>/` into `bin/` on first use,
then runs each `(domain, control)` in turn and converts its output to
`domains/<domain>/output*/`. A `(domain, control)` whose answers are up
to date (its okey marker matches the tree, see Keys) is skipped, so
rerunning after an edit regenerates only what the edit touched;
`--force` regenerates everything. Of PRMS's csv files only the four
the outputs asset packs are kept (`--keep-csvs` keeps them all).

When `generate` finishes, the local output directory holds exactly what the
outputs asset packs -- the netCDF files, PRMS's `soltab_debug`, four of PRMS's
csv files (`hru_ppt`, `intcp_stor`, `potet`, `gwres_stor`; pywatershed
tests its csv reader against them) and `.oracle_okey`, the key under which it is published
(`domains/<domain>/.oracle_ikey` for the inputs). Every file in the output directory
is read-only, so several local consumers can share the oracle safely. Regenerating them (a rerun after an edit, or `--force`) makes them writable again. `output*/` are never committed. pywatershed finds the answer output through `PWS_ORACLE_DIR`:

    export PWS_ORACLE_DIR=/path/to/pws-prms-oracle/domains

Additional commands at a more granular level:

    python -m prms_oracle.generate drb_2yr nhm
    python -m prms_oracle.oracle_key drb_2yr nhm          # its asset names and keys
    python -m prms_oracle.oracle_key --all                # every (domain, control)
    python -m prms_oracle.oracle_key --toml               # a consumer's pin file, every platform

The okey hashes the platform tag and its lock file, both in the tree,
so a clone computes every platform's keys: `--toml` prints pywatershed's
`autotest/prms_oracle.toml` for the current tree.

A local user normally never runs `publish` but we comment on it here for completeness. Publishing is the workflow's job and only happens in GitHub Actions (`.github/workflows/oracle.yaml`): for every `(domain, control)` on Linux, macOS and Windows it runs

    python -m prms_oracle.publish drb_2yr nhm --exists    # exit 0 if already published
    python -m prms_oracle.generate drb_2yr nhm
    python -m prms_oracle.publish drb_2yr nhm             # pack and upload (needs gh)

skipping `generate` when the outputs asset already exists.

### Reproducing a published answer set

How to regenerate, in a local clone, an answer set a consumer pins.

1. Check out the commit that produced the pin: take the key from the asset
   name and look it up under `commits` in `manifest_<domain>.json`.
2. Confirm you have the right tree: `python -m prms_oracle.oracle_key
   <domain> <control>` prints the keys this checkout produces, and the
   `okey` must equal the one in the asset name
   `outputs_<domain>_<control>_<platform>_<okey>.tar.gz`. If it
   differs, something the key covers (inputs, source, converter,
   environment lock) is not as it was when the asset was published --
   usually the wrong commit, or an environment not created from the
   lock.
3. Generate the answers: `python -m prms_oracle.generate <domain>
   <control>` builds the model from this tree, runs it and converts
   the output; because the keys match, the result should be
   byte-for-byte the published asset, which step 4 checks.
4. Download the asset, unpack it somewhere outside `domains/`, and
   compare the two output directories variable by variable:
   `python -m prms_oracle.compare domains/<domain>/output <unpacked>/<domain>/output`
   (exact on values, dtypes, coordinates and attributes; it is also the
   tool for before/after comparisons of a source change).

Steps 2 to 4 are one command, which exits nonzero unless every file of
the asset is reproduced (netCDFs through `compare`, the other files byte
for byte). It reruns the control, overwriting the local answers:

    python -m prms_oracle.reproduce <domain> <control>
    python -m prms_oracle.reproduce <domain>              # every control, in run order

The on-demand workflow `.github/workflows/reproduce.yaml` (Actions,
"reproduce", Run workflow) runs it for a chosen domain on Linux, macOS
and Windows. Nothing runs it automatically: the publishing workflow
skips a control whose asset exists, so it never regenerates a published
answer set.

Answers depend on the platform; compare against the asset for yours.
Every netCDF in an answer set records what produced it in global
attributes: `model` (the control file's `executable_desc`),
`model_source`, `model_build` (PRMS is a double-precision build, `make
DBL_PREC=true`, `-freal-4-real-8`, with the gfortran the platform's lock
file pins), `platform` and `converter`. Two `time` encodings occur, both
CF (`units = "days since ..."`, float32, exact for daily steps): model
output files count from the run's first day, as pywatershed's csv
converter does; the CBH netCDFs a `make_cbh_only` control generates
count from `1979-01-01`, as pywatershed's CBH files do. Decode `time`
through its `units`; do not assume one epoch per domain.

Each variable's `units` attribute is copied from its declaration in the
PRMS source. Two of those strings are placeholders, not units:
`temp_units` and `elev_units` mean the unit chosen by the parameter of
that name in the domain's parameter file (0: degrees Fahrenheit, feet;
1: degrees Celsius, meters).

## Developer Maintenance

The workflows' two third-party GitHub Actions (`actions/checkout`,
`mamba-org/setup-micromamba`) are their
dependencies, pinned to commits rather than tags
(`uses: <action>@<commit>  # <tag>`), so a moved tag cannot change what
runs in the job that publishes the assets. The cost is that updates are
manual: at each versioned release of this repository (see Citation),
look up each tag's current commit and paste it
into every `uses:` line, eight in all: six in
`.github/workflows/oracle.yaml` (one per action in each of its three
jobs) and two in `.github/workflows/reproduce.yaml`:

    gh api repos/actions/checkout/git/ref/tags/v6 --jq .object.sha
    gh api repos/mamba-org/setup-micromamba/git/ref/tags/v3 --jq .object.sha

Because `prms_oracle/*.py` is in every outputs key, a formatting change
rekeys every asset. The workflow's `lint` job (ruff check, ruff format,
pytest) gates the domain jobs; `.githooks/pre-commit` runs the same
ruff locally for those who opt in. ruff is pinned in `environment.yaml`
and, through it, in `envs/conda-*.lock`. `gh` (needed only by
`publish`, i.e. by maintainers) is not in the environment; install it
beside it (conda's `base`, Homebrew). After editing
`environment.yaml`, re-solve the three lock files (recipe in its header).

Additional maintenance is listed in [MAINTENANCE.md](MAINTENANCE.md).

## Citation

McCreight, J.L., 2026, pywatershed PRMS oracle (version 1.0.0): U.S.
Geological Survey software release, <https://doi.org/10.5066/P14UD5SN>.

The DOI is reserved and becomes active when version 1.0.0 is released.

## Contact

James L. McCreight, jmccreight@usgs.gov. Report problems in this
repository's issue tracker.

## Disclaimer and license

[DISCLAIMER.md](DISCLAIMER.md) · [LICENSE.md](LICENSE.md)

## References

1. Markstrom, S.L., Regan, R.S., Hay, L.E., Viger, R.J., Webb, R.M.T., Payn, R.A., and LaFontaine, J.H., 2015, PRMS-IV, the precipitation-runoff modeling system, version 4: U.S. Geological Survey Techniques and Methods, book 6, chap. B7, 158 p., <https://doi.org/10.3133/tm6B7>
2. Regan, R.S., and LaFontaine, J.H., 2017, Documentation of the dynamic parameter, water-use, stream and lake flow routing, and two summary output modules and updates to surface-depression storage simulation and initial conditions specification options with the Precipitation-Runoff Modeling System (PRMS): U.S. Geological Survey Techniques and Methods, book 6, chap. B8, 60 p., <https://doi.org/10.3133/tm6B8>
3. Markstrom, S.L., Niswonger, R.G., Regan, R.S., Prudic, D.E., and Barlow, P.M., 2008, GSFLOW -- Coupled ground-water and surface-water flow model based on the integration of the Precipitation-Runoff Modeling System (PRMS) and the Modular Ground-Water Flow Model (MODFLOW-2005): U.S. Geological Survey Techniques and Methods 6-D1, 240 p., <https://doi.org/10.3133/tm6D1>
