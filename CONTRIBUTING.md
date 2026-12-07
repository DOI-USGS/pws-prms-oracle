# Contributing to pws-prms-oracle

Thank you for considering a contribution to this open-source project of
the U.S. Government. Contributions are welcome from agency employees,
contractors and the public. If you are unsure about anything, ask in an
issue, or open the issue or pull request anyway; the worst that happens
is a request to change something. Please read the [README](README.md),
[LICENSE.md](LICENSE.md) and our [Code of Conduct](CODE_OF_CONDUCT.md)
first.

This repository produces the PRMS and GSFLOW reference answers that
pywatershed tests against. Most pywatershed changes never need it:
derived variables, metadata and process changes belong to pywatershed.
A change belongs here only when it needs something new from PRMS or
GSFLOW (an output variable added to a control, a `prms_src/` edit, a new
domain) or changes how the answers are generated or converted.

## Reporting a problem

First search the existing issues and pull requests, open and closed;
someone may already have raised it. If not, open an issue in this
repository's issue tracker with:

- a descriptive title;
- what you expected and what happened instead;
- the domain and control (e.g. `drb_2yr nhm`), and the platform;
- the commit, and the keys `python -m prms_oracle.oracle_key <domain> <control>` prints;
- the command you ran and its full output.

For a published answer set that seems wrong, first check whether it
reproduces: `python -m prms_oracle.reproduce <domain> <control>`
(README, "Reproducing a published answer set").

## Setting up

Follow README "Installation": create the environment from
`envs/conda-<platform>.lock`, install with `pip install -e . --no-deps`
from a clone, and opt in to the pre-commit hook:

    git config core.hooksPath .githooks

## Making a change

1. Open an issue describing the change, unless it is trivial.
2. Fork the repository and branch from `main`.
3. Write or update tests for the change (`tests/`).
4. Open a pull request to `main` that references the issue. Every pull
   request needs a review before merge; changes under
   `.github/workflows/` also need review by the code owners named in
   `.github/CODEOWNERS`.
5. When the change produces new answers, test the consumer against
   them before merging, as README "Adding or changing answers"
   describes: pin the branch's keys on a pywatershed branch, then merge
   here first.

The workflow runs on every branch pushed to this repository and
publishes its assets under their keys; only runs on `main` add keys to
the manifests, so publishing from a branch is safe. The workflow runs
on pushes, not on pull requests, so a pull request from a fork runs
nothing here: a maintainer pushes the fork's branch to this repository
to run the checks and to generate and publish its assets.

`main` is the release branch: releases are tagged on `main`.

## Required checks

The workflow's `lint` job runs these, and the domain jobs do not start
unless it passes. Run them locally before pushing:

    ruff check prms_oracle tests
    ruff format --check prms_oracle tests
    pytest -q

ruff comes from the lock file, so use the `prms_oracle` environment's
ruff; `.githooks/pre-commit` runs the first two.

## Changes that rekey the answers

Asset names are keys, hashes of everything that can change an answer
(README "Keys"). A change to any of these gives new keys, new assets and
a re-pin for consumers:

- anything under `domains/<domain>/` (rekeys that domain);
- `prms_src/<version>/` (rekeys every control run with that version);
- a GSFLOW binary in `bin/` (rekeys that platform's GSFLOW controls);
- `envs/conda-<platform>.lock` (rekeys that platform);
- `prms_oracle/variables_*.json` and every `prms_oracle/*.py` except
  those in `oracle_key.CONVERTER_EXCLUDE` (rekeys everything): a
  formatting change alone rekeys every asset.

State in the commit message whether the change rekeys assets (e.g.
"Documentation only: no asset is rekeyed"). After a rekeying change
reaches `main`, prune superseded assets with
`python -m prms_oracle.publish <domain> --prune-superseded --keep 1`.

## Where changes are recorded

- Edits to PRMS source: `prms_src/README.md`, which separates
  convention changes from defect fixes. Fixes still owed to the PRMS
  source: `MAINTENANCE.md`.
- GSFLOW binaries: `bin/README.md` (provenance and SHA-256; replace all
  platforms from a single CI run).
- Domain inputs and their sources: `domains/README.md`.
- Third-party GitHub Actions are pinned to commits; updating them is
  described in README "Developer Maintenance".

## License

As a work of the U.S. Government, this project is in the public domain
within the United States, and copyright and related rights worldwide
are waived through the CC0 1.0 Universal Public Domain Dedication (see
[LICENSE.md](LICENSE.md)). By submitting a pull request, you agree to
release your contribution under the same terms.

## Contact

James L. McCreight, jmccreight@usgs.gov.
