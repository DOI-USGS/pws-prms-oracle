# License

`SPDX-License-Identifier: CC0-1.0 OR MIT`

This software is multi-licensed on a territorial basis. Which terms apply
depends on where it is used: CC0 1.0 Universal within the United States, and the
MIT license outside the United States.

## Within the United States — CC0 1.0 Universal

This software is a work of the United States Government. Under 17 U.S.C. § 105,
copyright protection is not available for any work of the United States
Government within the United States, so within the United States this software
is in the public domain and no license is required in order to use, copy,
modify, or distribute it.

To the extent that any copyright or related right nevertheless subsists within
the United States, it is waived under the CC0 1.0 Universal Public Domain
Dedication, the full text of which is at
<https://creativecommons.org/publicdomain/zero/1.0/legalcode> and is
incorporated here by reference. No rights are reserved and no conditions attach.

The following is a non-binding summary of that dedication. The work is dedicated
to the public domain by waiving all copyright and related and neighboring rights
worldwide, to the extent allowed by law. You may copy, modify, distribute and
perform the work, including for commercial purposes, without asking permission.
CC0 does not affect the patent or trademark rights of any person, nor rights
that others may have in the work or in how the work is used, such as publicity
or privacy rights. The work is offered without warranties of any kind. When
using or citing the work you should not imply endorsement by the author or
affirmer.

## Outside the United States — MIT

The bar in 17 U.S.C. § 105 applies only to copyright protection under United
States law. Copyright may subsist in this software in other countries, and any
such copyright is held by the United States Government. For use outside the
United States, this software is licensed under the MIT license set out below.

Copyright (c) 2026 U.S. Geological Survey. Copyright is asserted outside the
United States only; within the United States this work is in the public domain
(17 U.S.C. § 105).

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
the Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Third-party and vendored content

The terms above cover the `prms_oracle` package, the GitHub Actions workflow,
the test suite and the documentation in this repository. Everything below is
redistributed here and is not original to this repository.

| Content | Origin | Terms |
|---|---|---|
| `prms_src/prms5.2.1/`, `prms_src/prms5.2.1.1/`, `prms_src/prms5.3.0/` | USGS Precipitation-Runoff Modeling System (PRMS) source, the USGS release downloads `prms_5.2.1_linux.zip` and `prms_5.2.1.1_linux.zip` (source in `src/`), with the local changes listed in `prms_src/README.md` | USGS work, public domain |
| `prms_src/prms5.3.0/PRMS_tables_5.2.1.pdf` | USGS PRMS documentation | USGS work, public domain |
| `bin/gsflow_2.4.0_*` | USGS GSFLOW 2.4.0 with unreleased USGS modifications, binaries only; source commit, build and availability recorded in `bin/README.md` | USGS work, public domain |
| `domains/*/myparam*.param`, `domains/*/parameters_*.nc` | USGS National Hydrologic Model parameter database (paramdb revision cited in each `.param` header) | USGS work, public domain |
| `domains/drb_2yr/drb_2yr_gage_poi_obs.nc` | USGS National Water Information System streamflow observations | USGS data, public domain |
| `domains/fgr_ag_2yr/actet_openet.cbh`, `potet_openet.cbh`, `aet_observed.nc` | SSEBop evapotranspiration obtained through OpenET and interpolated to HRUs (Melton and others, 2021, https://doi.org/10.1111/1752-1688.12956) | OpenET data are publicly available; the HRU-interpolated values here are a derived product |
| other `domains/*` forcing, observation and Sagehen inputs | USGS National Hydrologic Model CBH archive, National Water Information System, and the GSFLOW/PRMS Sagehen sample problems; details in `domains/README.md` | USGS data, public domain |
