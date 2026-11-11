# License

`SPDX-License-Identifier: CC0-1.0`

Unless otherwise noted, this project is in the public domain in the United
States because it contains materials that originally came from the United
States Geological Survey, an agency of the United States Department of
Interior. For more information, see the official USGS copyright policy at
https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits

Additionally, we waive copyright and related rights in the work
worldwide through the CC0 1.0 Universal public domain dedication.

## CC0 1.0 Universal Summary

This is a human-readable summary of the
[Legal Code (read the full text)](https://creativecommons.org/publicdomain/zero/1.0/legalcode).

### No Copyright

The person who associated a work with this deed has dedicated the work to
the public domain by waiving all of his or her rights to the work worldwide
under copyright law, including all related and neighboring rights, to the
extent allowed by law.

You can copy, modify, distribute and perform the work, even for commercial
purposes, all without asking permission.

### Other Information

In no way are the patent or trademark rights of any person affected by CC0,
nor are the rights that other persons may have in the work or in how the
work is used, such as publicity or privacy rights.

Unless expressly stated otherwise, the person who associated a work with
this deed makes no warranties about the work, and disclaims liability for
all uses of the work, to the fullest extent permitted by applicable law.
When using or citing the work, you should not imply endorsement by the
author or the affirmer.

## Third-party and vendored content

The terms above cover the `prms_oracle` package, the GitHub Actions workflow,
the test suite and the documentation in this repository. Everything below is
redistributed here and is not original to this repository.

| Content | Origin | Terms |
|---|---|---|
| `prms_src/prms5.2.1/`, `prms_src/prms5.2.1.1/` | USGS Precipitation-Runoff Modeling System (PRMS) source, the USGS release downloads `prms_5.2.1_linux.zip` and `prms_5.2.1.1_linux.zip` (source in `src/`), with the local changes listed in `prms_src/README.md` | USGS work, public domain |
| `bin/gsflow_2.4.0_*` | USGS GSFLOW 2.4.0 with unreleased USGS modifications, binaries only; source commit, build and availability recorded in `bin/README.md` | USGS work, public domain |
| `domains/*/myparam*.param`, `domains/*/parameters_*.nc` | USGS National Hydrologic Model parameter database (paramdb revision cited in each `.param` header) | USGS work, public domain |
| `domains/drb_2yr/drb_2yr_gage_poi_obs.nc` | USGS National Water Information System streamflow observations | USGS data, public domain |
| `domains/fgr_ag_2yr/actet_openet.cbh`, `potet_openet.cbh`, `aet_observed.nc` | SSEBop evapotranspiration obtained through OpenET and interpolated to HRUs (Melton and others, 2021, https://doi.org/10.1111/1752-1688.12956) | OpenET distributes its data under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); the HRU-interpolated values here are a derived product, attributed to OpenET (Melton and others, 2021) as that licence requires |
| other `domains/*` forcing, observation and Sagehen inputs | USGS National Hydrologic Model CBH archive, National Water Information System, and the GSFLOW/PRMS Sagehen sample problems; details in `domains/README.md` | USGS data, public domain |
