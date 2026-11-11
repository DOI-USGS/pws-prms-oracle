<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**  *generated with [DocToc](https://github.com/thlorenz/doctoc)*

- [Checked-in GSFLOW binaries](#checked-in-gsflow-binaries)
  - [Provenance](#provenance)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# Checked-in GSFLOW binaries

GSFLOW source is not part of this repository, so these binaries are
checked in rather than compiled on demand (unlike PRMS, which is built
from `prms_src/`). All other binaries in this directory are gitignored.

## Provenance

The binaries are USGS GSFLOW 2.4.0 with unreleased modifications by its
USGS maintainer (E. Morway), carried on branch
`rebase_output_precision_pws`; the changes are expected to appear in the
next GSFLOW release. The source is not public yet: the repositories below
are a USGS-internal project and its mirror. Until GSFLOW releases, these
binaries are the reference. The source may be available on request: open
an issue in this repository. The repository and CI links below resolve
only for members of the internal project; they are kept as the record of
where the binaries came from.

All three binaries were built from the same source commit by the same CI
run — gfortran (conda-forge `>=15.2.0,<16`), double precision
(`-freal-4-real-8`), gfortran runtime statically linked on macOS and
Linux:

- Repository: <https://github.com/jmccreight/gsflow_v2.4.0>
  (mirror of `code.usgs.gov/emorway/gsflow_v2.4.0`),
  branch `rebase_output_precision_pws`
- Commit: `7f61c53c027821a0d233ca07add9dc43e942557c`
- CI run: <https://github.com/jmccreight/gsflow_v2.4.0/actions/runs/33438130237>
  (artifacts `gsflow-<os>-latest-double`)
- Variable table: `prms_oracle/variables_gsflow_2.4.0.json` is
  `python -m prms_oracle.declvar_scan src/prms` over the same commit
  (612 variables; the 5.2.1 table lacks the 19 AG-package ones), so the
  `fgr_ag_2yr` netCDFs carry the units and descriptions GSFLOW declares.

| File | Platform | SHA-256 |
| --- | --- | --- |
| `gsflow_2.4.0_gfortran_mac_arm_dbl_prec` | macOS arm64 (native, no Rosetta) | `d54cc1e751a643d3d871680b02a4f73f108db3df26aa761845c57b5018ea6214` |
| `gsflow_2.4.0_gfortran_linux_dbl_prec` | Linux x86_64 | `9c6353557a6b67b05f64767e3d2dc743dd0865ae2a34e81435aa5b42aa2251f7` |
| `gsflow_2.4.0_gfortran_windows_dbl_prec.exe` | Windows x86_64 | `982331284e02a49a1341b829c11fd2c116b1ead3f03525d6dea9a11e523300e5` |

When replacing these binaries, take all platforms from a single CI run
and update this file, digests included (`shasum -a 256 bin/gsflow_*`).
