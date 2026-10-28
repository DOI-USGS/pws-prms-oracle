# pws-prms-oracle

## Purpose

Builds PRMS, runs the pywatershed test domains, converts the model output
to netCDF, and publishes the result as content-keyed GitHub release assets.
Those assets are the reference answers that
[pywatershed](https://github.com/DOI-USGS/pywatershed) and pws_phoenix test
against, so neither has to compile and run PRMS in its own CI. The oracle
has no dependency on pywatershed; an answer set is a function of the model
source, the compiler, the platform and the domain inputs, and its key
records all four.

Design record: [PLAN.md](PLAN.md). Model provenance:
[prms_src/README.md](prms_src/README.md), [bin/README.md](bin/README.md).
Domain inputs: [domains/README.md](domains/README.md).

## Installation

    conda create -n prms_oracle --file envs/conda-osx-arm64.lock   # or linux-64, win-64
    conda activate prms_oracle
    pip install -e . --no-deps

`envs/conda-<platform>.lock` is the exact environment CI builds and runs
in, solved from `environment.yaml` by `conda-lock` (recipe in that file);
its bytes are part of the answer key, so create the environment from the
lock rather than from `environment.yaml` or a system gfortran. On macOS the checked-in GSFLOW
binaries also need the environment's gfortran runtime on the default
library path: `.github/scripts/symlink_gfortran_mac.sh` (uses sudo).

## Usage

One domain x control at a time; all commands run from the repository root.

    python -m prms_oracle.oracle_key drb_2yr nhm          # the asset names and keys
    python -m prms_oracle.publish drb_2yr nhm --exists    # exit 0 if already published
    python -m prms_oracle.generate drb_2yr nhm            # build, run, convert
    python -m prms_oracle.publish drb_2yr nhm             # pack and upload (needs gh)

`generate` compiles `prms_src/<version>/` into `bin/` on first use, runs the
model in `domains/drb_2yr/`, and writes `domains/drb_2yr/output/*.nc`. Once
the output directory is checked it holds exactly what the outputs asset
packs -- the netCDFs, PRMS's `soltab_debug`, four of PRMS's csvs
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

1. Check out the commit that produced it (the key depends on the tree).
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
ships it, and in double give answers that differ on an NHM basin by more
than 1 % on 2 % of segment-days (several-fold on single days), and the
difference starts on the day a snowpack clears. The comparison, with the
oracle's code changes separated from the precision, is in
`prms_src/released_comparison/`; `python -m prms_oracle.released`
reproduces it.

## Consuming the answers

Each domain has one release (tag = domain name) holding `inputs_*` and
`outputs_*` assets and `manifest_<domain>.json`, the list of keys
produced from the main branch. A consumer pins keys from that manifest.

### From a release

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
only at the commit CI published from.

Reference implementation: pywatershed's `test_data/generate/oracle_fetch.py`
with its pin file `autotest/prms_oracle.toml`.

### From a local clone

`output*/` is never committed. Generate each domain x control you need
(see Usage; a compiler environment is required), then point the consumer
at `domains/`. pywatershed reads it through `PWS_ORACLE_DIR`:

    export PWS_ORACLE_DIR=/path/to/pws-prms-oracle/domains

### What the consumer adds

The oracle publishes PRMS output only. Derived answer variables
(previous-timestep states, `*_change`, `through_rain`, `infil_hru`,
`seg_lateral_inflow`, ...) are the consumer's job; pywatershed computes
them in `test_data/generate/prms_diagnostic_variables.py` when it
populates its `test_data/` from the oracle (PLAN.md, "Pipeline").

## Maintenance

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
