# Released PRMS 5.2.1.1 vs the oracle: drb_2yr nhm_stream_temp

Platform macos-arm64, gfortran 15.3.0 (the lock's). Release source: https://water.usgs.gov/water-resources/software/PRMS/prms_5.2.1.1_linux.zip ``src/`` with the oracle's Makefile, makelist, makelist_double_precision, mmf/Makefile, prms/Makefile, mmf/defs.h, mmf/protos.h, prms/nhru_summary.f90, prms/nsegment_summary.f90 overlaid; the two csv writers differ from the release's in FORMAT lines only (overlay_5.2.1.1.patch), so both trees write G0, every digit, and every difference below is in the computed value. Each comparison: new against ref, over every element of every variable both runs produced; max rel is over elements where ref is nonzero; the two counts also require an absolute difference above 1e-06 times the variable's largest |ref| (about ten single-precision epsilons of its own scale), so values that are zero in both runs to within precision do not count. Rows sorted by the rel > 1 % count.

## Q2: release_g0 single precision (as shipped, G0 writers) vs oracle double

ref `output_probe_release_g0_single`, new `output_probe_oracle_double`: 19 of 134 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 332605 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 23674 | 6567 |
| seg_outflow | 332605 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 23668 | 6544 |
| seg_upstream_inflow | 249271 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 21029 | 5427 |
| seg_tave_water | 285402 / 333336 | 1.077e+01 | 18.4231 | 2.349e+02 | 23495 | 4988 |
| seg_flow_velocity | 332605 / 333336 | 1.040e+00 | 0.372142 | 2.795e+00 | 19587 | 4775 |
| seg_res_time | 332605 / 333336 | 1.124e+05 | 198819 | 1.193e+00 | 16163 | 4758 |
| hru_lateral_flow | 559043 / 559215 | 6.881e-01 | 0.0843662 | 8.925e+00 | 9733 | 4153 |
| gwres_flow | 549694 / 559215 | 9.892e-03 | 0.0272707 | 4.569e-01 | 10451 | 4120 |
| gwres_stor | 559188 / 559215 | 4.492e-01 | 3.23024 | 4.569e-01 | 10930 | 4120 |
| seg_tave_upstream | 297574 / 333336 | 1.077e+01 | 18.4231 | 2.349e+02 | 19361 | 4091 |
| hru_outflow | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 8085 | 3960 |
| hru_streamflow_out | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 8085 | 3960 |
| seg_flow_area | 332605 / 333336 | 5.359e+00 | 6.79055 | 1.479e+00 | 15685 | 3456 |
| seg_flow_depth | 332605 / 333336 | 3.596e-01 | 0.478882 | 1.397e+00 | 15316 | 3345 |
| seginc_gwflow | 301903 / 333336 | 7.539e+00 | 379.603 | 1.416e-01 | 7530 | 3031 |
| seg_gwflow | 301901 / 333336 | 9.892e-03 | 0.0946795 | 1.416e-01 | 8014 | 2997 |
| seg_lateral_inflow | 304096 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 6665 | 2936 |
| hru_storage | 559215 / 559215 | 1.536e+00 | 11.1224 | 1.966e-01 | 8948 | 2842 |
| slow_flow | 475265 / 559215 | 2.722e-01 | 0.583602 | 1.672e+03 | 4728 | 2696 |
| ssres_flow | 475265 / 559215 | 2.722e-01 | 0.583602 | 1.672e+03 | 4728 | 2696 |
| recharge | 512307 / 559215 | 1.358e-01 | 0.00151885 | 2.050e+02 | 5310 | 2548 |
| slow_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4984 | 2472 |
| ssres_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4984 | 2472 |
| gwres_in | 520945 / 559215 | 1.795e+03 | 7744.97 | 2.050e+02 | 4218 | 2318 |
| ssr_to_gw | 449272 / 559215 | 5.999e-02 | 0.0589997 | 3.062e+02 | 4462 | 2236 |
| seginc_ssflow | 266621 / 333336 | 1.143e+02 | 206.05 | 8.012e+01 | 2996 | 2007 |
| seg_ssflow | 266621 / 333336 | 2.723e-01 | 0.63656 | 3.983e+01 | 3814 | 1942 |
| soil_moist_tot | 555691 / 559215 | 1.232e+00 | 7.66099 | 2.033e+01 | 4400 | 1891 |
| dprst_vol_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2214 | 1357 |
| dprst_vol_open_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2214 | 1357 |
| dprst_stor_hru | 337722 / 559215 | 1.616e-01 | 0.037181 | 9.509e+10 | 1949 | 1354 |
| dprst_seep_hru | 327745 / 559215 | 8.581e-03 | 0.00119041 | 9.509e+10 | 2064 | 1347 |
| dprst_vol_open | 337722 / 559215 | 3.588e+03 | 509.447 | 9.509e+10 | 1529 | 1204 |
| seg_tave_lat | 253724 / 333336 | 1.716e+01 | 18.6603 | 9.451e+00 | 2034 | 1042 |
| salb | 2050 / 559215 | 4.400e+01 | 0 | 2.222e-01 | 780 | 780 |
| sroff | 259255 / 559215 | 8.348e-01 | 0.87873 | 3.873e+04 | 751 | 639 |
| seg_sroff | 146180 / 333336 | 8.348e-01 | 1.45129 | 3.873e+04 | 758 | 620 |
| contrib_fraction | 236276 / 559215 | 3.451e-01 | 0 | 1.000e+00 | 774 | 608 |
| hru_sroffp | 237597 / 559215 | 8.348e-01 | 0.87873 | 1.000e+00 | 691 | 603 |
| tcal | 94678 / 559215 | 5.648e+02 | 0 | 3.662e+00 | 535 | 535 |
| seginc_sroff | 146184 / 333336 | 8.121e+02 | 0.0492761 | 3.873e+04 | 600 | 531 |
| cap_infil_tot | 267244 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 714 | 480 |
| infil | 267086 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 713 | 480 |
| soil_rechr | 524931 / 559215 | 2.073e-01 | 0.540135 | 1.000e+00 | 949 | 476 |
| cap_waterin | 267249 / 559215 | 1.635e-01 | 0.653908 | 1.593e+00 | 648 | 417 |
| iso | 378 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 378 | 378 |
| seg_melt | 27105 / 333336 | 3.956e+00 | 3.95587 | 4.958e+03 | 378 | 373 |
| soil_moist | 531117 / 559215 | 4.550e-01 | 1.62385 | 2.802e-01 | 1199 | 357 |
| soil_lower | 500768 / 559215 | 3.253e-01 | 1.25688 | 1.175e+00 | 889 | 333 |
| soil_lower_ratio | 428447 / 559215 | 5.402e-01 | 0.459838 | 1.175e+00 | 1321 | 333 |
| snowmelt | 38320 / 559215 | 4.067e+00 | 4.06683 | 3.126e+00 | 315 | 315 |
| potet_rechr | 539665 / 559215 | 7.853e-02 | 0.0549413 | 1.467e+00 | 480 | 250 |
| dprst_insroff_hru | 151214 / 559215 | 1.594e-01 | 0.00206545 | 1.314e+02 | 195 | 189 |
| pst | 89632 / 559215 | 9.316e+00 | 9.3164 | 4.182e+03 | 180 | 178 |
| pk_den | 89660 / 559215 | 6.114e-01 | 0 | 1.000e+00 | 151 | 148 |
| albedo | 81939 / 559215 | 6.600e-01 | 0 | 1.000e+00 | 147 | 147 |
| soil_to_ssr | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 178 | 145 |
| ssres_in | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 178 | 145 |
| potet_lower | 542671 / 559215 | 8.852e-02 | 0.0884234 | 1.201e+00 | 284 | 92 |
| perv_actet | 541898 / 559215 | 8.852e-02 | 0.0884234 | 1.201e+00 | 233 | 77 |
| hru_actet | 552301 / 559215 | 8.627e-02 | 0.0917134 | 1.155e+00 | 203 | 74 |
| unused_potet | 514734 / 559215 | 8.627e-02 | 0.0907672 | 1.479e+02 | 195 | 51 |
| soil_to_gw | 59929 / 559215 | 1.358e-01 | 0 | 1.242e+01 | 62 | 48 |
| dprst_evap_hru | 284547 / 559215 | 6.812e-03 | 0.00817781 | 8.134e+01 | 222 | 45 |
| imperv_evap | 242270 / 559215 | 2.309e-02 | 0.000703165 | 3.284e+01 | 33 | 31 |
| seg_flow_width | 332605 / 333336 | 3.114e-01 | 9.10741 | 3.419e-02 | 1183 | 29 |
| hru_intcpstor | 304246 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 26 | 26 |
| intcp_stor | 292039 / 559215 | 1.877e-02 | 0.018773 | 1.000e+00 | 26 | 26 |
| pptmix_nopack | 22 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 20 | 20 |
| pk_ice | 89647 / 559215 | 2.898e-01 | 0.664387 | 1.606e+02 | 18 | 18 |
| pkwater_ante | 89240 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 18 | 18 |
| pkwater_equiv | 89648 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 18 | 18 |
| hru_sroffi | 156269 / 559215 | 2.952e-04 | 0.162213 | 2.665e+00 | 20 | 17 |
| hru_impervevap | 238507 / 559215 | 2.952e-04 | 0.00233291 | 3.284e+01 | 12 | 12 |
| hru_impervstor | 117761 / 559215 | 3.689e-05 | 0.00032145 | 1.000e+00 | 13 | 12 |
| imperv_stor | 118741 / 559215 | 2.309e-02 | 0.0492968 | 1.000e+00 | 14 | 12 |
| freeh2o | 34635 / 559215 | 1.138e-02 | 0.0260872 | 1.606e+02 | 11 | 11 |
| pk_depth | 89660 / 559215 | 2.320e+00 | 7.37762 | 1.000e+00 | 14 | 10 |
| net_ppt | 277310 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 12 | 9 |
| net_rain | 262728 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 12 | 9 |
| dprst_area_open | 326818 / 559215 | 2.144e+02 | 0 | 1.000e+00 | 172 | 6 |
| hru_intcpevap | 111228 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 6 | 6 |
| intcp_evap | 108207 / 559215 | 9.726e-03 | 0.009726 | 1.000e+00 | 6 | 6 |
| pk_def | 53589 / 559215 | 7.881e-02 | 3254.27 | 7.496e-01 | 7 | 6 |
| snowcov_area | 16717 / 559215 | 4.618e-01 | 0.985937 | 1.000e+00 | 10 | 5 |
| dprst_sroff_hru | 5792 / 559215 | 4.823e-02 | 0.0159799 | 3.018e+00 | 4 | 4 |
| pk_temp | 53571 / 559215 | 1.991e+03 | -168904 | 1.506e-01 | 2 | 2 |
| dprst_area_open_max | 337722 / 559215 | 8.414e-04 | 9889.52 | 1.156e-07 | 0 | 0 |
| hru_ppt | 273776 / 559215 | 3.200e-07 | 2.89315 | 1.581e-07 | 0 | 0 |
| hru_rain | 259687 / 559215 | 1.149e-06 | 0.195294 | 1.356e-03 | 0 | 0 |
| hru_snow | 33206 / 559215 | 1.125e-06 | 0.265128 | 1.990e-04 | 0 | 0 |
| humidity_hru | 559215 / 559215 | 9.225e+01 | 0 | 0.000e+00 | 0 | 0 |
| net_snow | 33411 / 559215 | 1.140e-06 | 0.268256 | 3.978e-05 | 0 | 0 |
| orad_hru | 559215 / 559215 | 6.430e-04 | 259.997 | 2.949e-06 | 0 | 0 |
| potet | 558422 / 559215 | 8.531e-07 | 0.600565 | 2.898e-06 | 0 | 0 |
| prmx | 18686 / 559215 | 2.477e-06 | 0.424163 | 1.356e-03 | 0 | 0 |
| seg_ccov | 317221 / 333336 | 7.471e-07 | 0.752057 | 9.934e-07 | 0 | 0 |
| seg_daylight | 286458 / 333336 | 1.141e-04 | 6.29134 | 3.020e-03 | 20 | 0 |
| seg_humid | 333336 / 333336 | 9.218e-01 | 0 | 0.000e+00 | 0 | 0 |
| seg_potet | 333336 / 333336 | 5.620e-07 | 0.428572 | 2.898e-06 | 0 | 0 |
| seg_rain | 160303 / 333336 | 6.640e-07 | 3.41478 | 6.351e-04 | 0 | 0 |
| seg_shade | 286458 / 333336 | 7.125e-05 | 0.263615 | 1.068e-03 | 4 | 0 |
| seg_tave_air | 333271 / 333336 | 8.061e-06 | 26.9283 | 3.360e-02 | 0 | 0 |
| seg_tave_gw | 333332 / 333336 | 1.066e-05 | 24.7826 | 4.597e-03 | 0 | 0 |
| seg_tave_ss | 333315 / 333336 | 9.868e-06 | 27.4221 | 2.044e-02 | 0 | 0 |
| seginc_potet | 333336 / 333336 | 5.620e-07 | 0.428572 | 2.898e-06 | 0 | 0 |
| seginc_swrad | 333336 / 333336 | 6.371e-04 | 236.413 | 2.887e-06 | 0 | 0 |
| snow_evap | 5693 / 559215 | 1.099e-06 | 0.00648239 | 2.097e-02 | 0 | 0 |
| swrad | 559215 / 559215 | 6.440e-04 | 265.545 | 2.924e-06 | 0 | 0 |
| tavgc | 558695 / 559215 | 7.022e-06 | 26.0823 | 2.632e-02 | 0 | 0 |
| tavgf | 549584 / 559215 | 1.070e-05 | 77.401 | 2.545e-04 | 0 | 0 |
| tmaxc | 558427 / 559215 | 6.656e-06 | 32.2986 | 4.516e-03 | 0 | 0 |
| tmaxf | 548826 / 559215 | 7.600e-06 | 82.1761 | 2.259e-06 | 0 | 0 |
| tminc | 558436 / 559215 | 5.611e-06 | 23.4364 | 2.632e-02 | 0 | 0 |
| tminf | 544418 / 559215 | 7.600e-06 | 71.3425 | 7.073e-05 | 0 | 0 |

### Where it starts: Q2: release_g0 single precision (as shipped, G0 writers) vs oracle double

765 of 765 HRUs diverge beyond 1 % (same absolute floor as the tables); first day index min 0, median 0, max 0.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| climate_hru | 765 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| humidity_hru (climate_hru) | 765 | 5307, 1979-01-01 |

## Q1 code changes alone: release_g0 double vs oracle double

ref `output_probe_release_g0_double`, new `output_probe_oracle_double`: 130 of 134 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_tave_water | 284669 / 333336 | 4.557e+00 | 3.12399 | 2.349e+02 | 10132 | 1264 |
| seg_tave_upstream | 214239 / 333336 | 4.557e+00 | 3.12399 | 2.349e+02 | 7127 | 950 |
| humidity_hru | 559215 / 559215 | 9.225e+01 | 0 | 0.000e+00 | 0 | 0 |
| seg_humid | 333336 / 333336 | 9.218e-01 | 0 | 0.000e+00 | 0 | 0 |

### Where it starts: Q1 code changes alone: release_g0 double vs oracle double

765 of 765 HRUs diverge beyond 1 % (same absolute floor as the tables); first day index min 0, median 0, max 0.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| climate_hru | 765 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| humidity_hru (climate_hru) | 765 | 5307, 1979-01-01 |

## Q8: precision alone, oracle single vs oracle double

ref `output_probe_oracle_single`, new `output_probe_oracle_double`: 19 of 134 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 332605 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 23674 | 6567 |
| seg_outflow | 332605 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 23668 | 6544 |
| seg_upstream_inflow | 249271 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 21029 | 5427 |
| seg_flow_velocity | 332605 / 333336 | 1.040e+00 | 0.372142 | 2.795e+00 | 19587 | 4775 |
| seg_res_time | 332605 / 333336 | 1.124e+05 | 198819 | 1.193e+00 | 16163 | 4758 |
| hru_lateral_flow | 559043 / 559215 | 6.881e-01 | 0.0843662 | 8.925e+00 | 9733 | 4153 |
| gwres_flow | 549694 / 559215 | 9.892e-03 | 0.0272707 | 4.569e-01 | 10451 | 4120 |
| gwres_stor | 559188 / 559215 | 4.492e-01 | 3.23024 | 4.569e-01 | 10930 | 4120 |
| hru_outflow | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 8085 | 3960 |
| hru_streamflow_out | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 8085 | 3960 |
| seg_tave_water | 285395 / 333336 | 1.077e+01 | 18.4248 | 1.400e+01 | 13392 | 3793 |
| seg_flow_area | 332605 / 333336 | 5.359e+00 | 6.79055 | 1.479e+00 | 15685 | 3456 |
| seg_flow_depth | 332605 / 333336 | 3.596e-01 | 0.478882 | 1.397e+00 | 15316 | 3345 |
| seg_tave_upstream | 297568 / 333336 | 1.077e+01 | 18.4248 | 1.395e+01 | 12198 | 3204 |
| seginc_gwflow | 301903 / 333336 | 7.539e+00 | 379.603 | 1.416e-01 | 7530 | 3031 |
| seg_gwflow | 301901 / 333336 | 9.892e-03 | 0.0946795 | 1.416e-01 | 8014 | 2997 |
| seg_lateral_inflow | 304096 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 6665 | 2936 |
| hru_storage | 559215 / 559215 | 1.536e+00 | 11.1224 | 1.966e-01 | 8948 | 2842 |
| slow_flow | 475265 / 559215 | 2.722e-01 | 0.583602 | 1.672e+03 | 4728 | 2696 |
| ssres_flow | 475265 / 559215 | 2.722e-01 | 0.583602 | 1.672e+03 | 4728 | 2696 |
| recharge | 512307 / 559215 | 1.358e-01 | 0.00151885 | 2.050e+02 | 5310 | 2548 |
| slow_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4984 | 2472 |
| ssres_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4984 | 2472 |
| gwres_in | 520945 / 559215 | 1.795e+03 | 7744.97 | 2.050e+02 | 4218 | 2318 |
| ssr_to_gw | 449272 / 559215 | 5.999e-02 | 0.0589997 | 3.062e+02 | 4462 | 2236 |
| seginc_ssflow | 266621 / 333336 | 1.143e+02 | 206.05 | 8.012e+01 | 2996 | 2007 |
| seg_ssflow | 266621 / 333336 | 2.723e-01 | 0.63656 | 3.983e+01 | 3814 | 1942 |
| soil_moist_tot | 555691 / 559215 | 1.232e+00 | 7.66099 | 2.033e+01 | 4400 | 1891 |
| dprst_vol_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2214 | 1357 |
| dprst_vol_open_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2214 | 1357 |
| dprst_stor_hru | 337722 / 559215 | 1.616e-01 | 0.037181 | 9.509e+10 | 1949 | 1354 |
| dprst_seep_hru | 327745 / 559215 | 8.581e-03 | 0.00119041 | 9.509e+10 | 2064 | 1347 |
| dprst_vol_open | 337722 / 559215 | 3.588e+03 | 509.447 | 9.509e+10 | 1529 | 1204 |
| seg_tave_lat | 253724 / 333336 | 1.716e+01 | 18.6603 | 9.451e+00 | 2034 | 1042 |
| salb | 2050 / 559215 | 4.400e+01 | 0 | 2.222e-01 | 780 | 780 |
| sroff | 259255 / 559215 | 8.348e-01 | 0.87873 | 3.873e+04 | 751 | 639 |
| seg_sroff | 146180 / 333336 | 8.348e-01 | 1.45129 | 3.873e+04 | 758 | 620 |
| contrib_fraction | 236276 / 559215 | 3.451e-01 | 0 | 1.000e+00 | 774 | 608 |
| hru_sroffp | 237597 / 559215 | 8.348e-01 | 0.87873 | 1.000e+00 | 691 | 603 |
| tcal | 94678 / 559215 | 5.648e+02 | 0 | 3.662e+00 | 535 | 535 |
| seginc_sroff | 146184 / 333336 | 8.121e+02 | 0.0492761 | 3.873e+04 | 600 | 531 |
| cap_infil_tot | 267244 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 714 | 480 |
| infil | 267086 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 713 | 480 |
| soil_rechr | 524931 / 559215 | 2.073e-01 | 0.540135 | 1.000e+00 | 949 | 476 |
| cap_waterin | 267249 / 559215 | 1.635e-01 | 0.653908 | 1.593e+00 | 648 | 417 |
| iso | 378 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 378 | 378 |
| seg_melt | 27105 / 333336 | 3.956e+00 | 3.95587 | 4.958e+03 | 378 | 373 |
| soil_moist | 531117 / 559215 | 4.550e-01 | 1.62385 | 2.802e-01 | 1199 | 357 |
| soil_lower | 500768 / 559215 | 3.253e-01 | 1.25688 | 1.175e+00 | 889 | 333 |
| soil_lower_ratio | 428447 / 559215 | 5.402e-01 | 0.459838 | 1.175e+00 | 1321 | 333 |
| snowmelt | 38320 / 559215 | 4.067e+00 | 4.06683 | 3.126e+00 | 315 | 315 |
| potet_rechr | 539665 / 559215 | 7.853e-02 | 0.0549413 | 1.467e+00 | 480 | 250 |
| dprst_insroff_hru | 151214 / 559215 | 1.594e-01 | 0.00206545 | 1.314e+02 | 195 | 189 |
| pst | 89632 / 559215 | 9.316e+00 | 9.3164 | 4.182e+03 | 180 | 178 |
| pk_den | 89660 / 559215 | 6.114e-01 | 0 | 1.000e+00 | 151 | 148 |
| albedo | 81939 / 559215 | 6.600e-01 | 0 | 1.000e+00 | 147 | 147 |
| soil_to_ssr | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 178 | 145 |
| ssres_in | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 178 | 145 |
| potet_lower | 542671 / 559215 | 8.852e-02 | 0.0884234 | 1.201e+00 | 284 | 92 |
| perv_actet | 541898 / 559215 | 8.852e-02 | 0.0884234 | 1.201e+00 | 233 | 77 |
| hru_actet | 552301 / 559215 | 8.627e-02 | 0.0917134 | 1.155e+00 | 203 | 74 |
| unused_potet | 514734 / 559215 | 8.627e-02 | 0.0907672 | 1.479e+02 | 195 | 51 |
| soil_to_gw | 59929 / 559215 | 1.358e-01 | 0 | 1.242e+01 | 62 | 48 |
| dprst_evap_hru | 284547 / 559215 | 6.812e-03 | 0.00817781 | 8.134e+01 | 222 | 45 |
| imperv_evap | 242270 / 559215 | 2.309e-02 | 0.000703165 | 3.284e+01 | 33 | 31 |
| seg_flow_width | 332605 / 333336 | 3.114e-01 | 9.10741 | 3.419e-02 | 1183 | 29 |
| hru_intcpstor | 304246 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 26 | 26 |
| intcp_stor | 292039 / 559215 | 1.877e-02 | 0.018773 | 1.000e+00 | 26 | 26 |
| pptmix_nopack | 22 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 20 | 20 |
| pk_ice | 89647 / 559215 | 2.898e-01 | 0.664387 | 1.606e+02 | 18 | 18 |
| pkwater_ante | 89240 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 18 | 18 |
| pkwater_equiv | 89648 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 18 | 18 |
| hru_sroffi | 156269 / 559215 | 2.952e-04 | 0.162213 | 2.665e+00 | 20 | 17 |
| hru_impervevap | 238507 / 559215 | 2.952e-04 | 0.00233291 | 3.284e+01 | 12 | 12 |
| hru_impervstor | 117761 / 559215 | 3.689e-05 | 0.00032145 | 1.000e+00 | 13 | 12 |
| imperv_stor | 118741 / 559215 | 2.309e-02 | 0.0492968 | 1.000e+00 | 14 | 12 |
| freeh2o | 34635 / 559215 | 1.138e-02 | 0.0260872 | 1.606e+02 | 11 | 11 |
| pk_depth | 89660 / 559215 | 2.320e+00 | 7.37762 | 1.000e+00 | 14 | 10 |
| net_ppt | 277310 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 12 | 9 |
| net_rain | 262728 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 12 | 9 |
| dprst_area_open | 326818 / 559215 | 2.144e+02 | 0 | 1.000e+00 | 172 | 6 |
| hru_intcpevap | 111228 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 6 | 6 |
| intcp_evap | 108207 / 559215 | 9.726e-03 | 0.009726 | 1.000e+00 | 6 | 6 |
| pk_def | 53589 / 559215 | 7.881e-02 | 3254.27 | 7.496e-01 | 7 | 6 |
| snowcov_area | 16717 / 559215 | 4.618e-01 | 0.985937 | 1.000e+00 | 10 | 5 |
| dprst_sroff_hru | 5792 / 559215 | 4.823e-02 | 0.0159799 | 3.018e+00 | 4 | 4 |
| pk_temp | 53571 / 559215 | 1.991e+03 | -168904 | 1.506e-01 | 2 | 2 |
| dprst_area_open_max | 337722 / 559215 | 8.414e-04 | 9889.52 | 1.156e-07 | 0 | 0 |
| hru_ppt | 273776 / 559215 | 3.200e-07 | 2.89315 | 1.581e-07 | 0 | 0 |
| hru_rain | 259687 / 559215 | 1.149e-06 | 0.195294 | 1.356e-03 | 0 | 0 |
| hru_snow | 33206 / 559215 | 1.125e-06 | 0.265128 | 1.990e-04 | 0 | 0 |
| humidity_hru | 530833 / 559215 | 3.700e-06 | 76.41 | 5.773e-08 | 0 | 0 |
| net_snow | 33411 / 559215 | 1.140e-06 | 0.268256 | 3.978e-05 | 0 | 0 |
| orad_hru | 559215 / 559215 | 6.430e-04 | 259.997 | 2.949e-06 | 0 | 0 |
| potet | 558422 / 559215 | 8.531e-07 | 0.600565 | 2.898e-06 | 0 | 0 |
| prmx | 18686 / 559215 | 2.477e-06 | 0.424163 | 1.356e-03 | 0 | 0 |
| seg_ccov | 317221 / 333336 | 7.471e-07 | 0.752057 | 9.934e-07 | 0 | 0 |
| seg_daylight | 286458 / 333336 | 1.141e-04 | 6.29134 | 3.020e-03 | 20 | 0 |
| seg_humid | 332530 / 333336 | 1.699e-07 | 0.722421 | 2.877e-07 | 0 | 0 |
| seg_potet | 333336 / 333336 | 5.620e-07 | 0.428572 | 2.898e-06 | 0 | 0 |
| seg_rain | 160303 / 333336 | 6.640e-07 | 3.41478 | 6.351e-04 | 0 | 0 |
| seg_shade | 286458 / 333336 | 7.125e-05 | 0.263615 | 1.068e-03 | 4 | 0 |
| seg_tave_air | 333271 / 333336 | 8.061e-06 | 26.9283 | 3.360e-02 | 0 | 0 |
| seg_tave_gw | 333332 / 333336 | 1.066e-05 | 24.7826 | 4.597e-03 | 0 | 0 |
| seg_tave_ss | 333315 / 333336 | 9.868e-06 | 27.4221 | 2.044e-02 | 0 | 0 |
| seginc_potet | 333336 / 333336 | 5.620e-07 | 0.428572 | 2.898e-06 | 0 | 0 |
| seginc_swrad | 333336 / 333336 | 6.371e-04 | 236.413 | 2.887e-06 | 0 | 0 |
| snow_evap | 5693 / 559215 | 1.099e-06 | 0.00648239 | 2.097e-02 | 0 | 0 |
| swrad | 559215 / 559215 | 6.440e-04 | 265.545 | 2.924e-06 | 0 | 0 |
| tavgc | 558695 / 559215 | 7.022e-06 | 26.0823 | 2.632e-02 | 0 | 0 |
| tavgf | 549584 / 559215 | 1.070e-05 | 77.401 | 2.545e-04 | 0 | 0 |
| tmaxc | 558427 / 559215 | 6.656e-06 | 32.2986 | 4.516e-03 | 0 | 0 |
| tmaxf | 548826 / 559215 | 7.600e-06 | 82.1761 | 2.259e-06 | 0 | 0 |
| tminc | 558436 / 559215 | 5.611e-06 | 23.4364 | 2.632e-02 | 0 | 0 |
| tminf | 544418 / 559215 | 7.600e-06 | 71.3425 | 7.073e-05 | 0 | 0 |

### Where it starts: Q8: precision alone, oracle single vs oracle double

76 of 765 HRUs diverge beyond 1 % (same absolute floor as the tables); first day index min 34, median 92, max 466.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| snowcomp | 66 |
| srunoff | 5 |
| soilzone | 5 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| tcal (snowcomp) | 8 | 5407, 1979-03-24 |
| albedo (snowcomp), imperv_evap (srunoff), pk_den (snowcomp), pst (snowcomp) | 7 | 5524, 1979-03-27 |
| imperv_evap (srunoff) | 4 | 5509, 1979-03-15 |
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 4 | 5631, 1979-02-04 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 3 | 5773, 1979-05-07 |
| potet_lower (soilzone) | 2 | 5493, 1979-03-12 |
| recharge (soilzone), ssr_to_gw (soilzone) | 2 | 5674, 1979-07-30 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), potet_rechr (soilzone), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff) | 2 | 5725, 1979-03-31 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff), tcal (snowcomp) | 2 | 6191, 1979-04-09 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5397, 1979-03-10 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), imperv_stor (srunoff), pk_den (snowcomp), pst (snowcomp), snowcov_area (snowcomp), sroff (srunoff) | 1 | 5399, 1979-03-14 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), slow_flow (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssres_flow (soilzone), ssres_in (soilzone), tcal (snowcomp) | 1 | 5418, 1979-03-11 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_to_gw (soilzone), sroff (srunoff) | 1 | 5623, 1979-03-11 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_in (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), imperv_stor (srunoff), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), snowcov_area (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5629, 1979-03-10 |
| pk_temp (snowcomp) | 1 | 5755, 1979-03-12 |

## precision alone in the released code, release_g0 single vs double

ref `output_probe_release_g0_single`, new `output_probe_release_g0_double`: 21 of 134 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 332605 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 23674 | 6567 |
| seg_outflow | 332605 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 23668 | 6544 |
| seg_upstream_inflow | 249271 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 21029 | 5427 |
| seg_flow_velocity | 332605 / 333336 | 1.040e+00 | 0.372142 | 2.795e+00 | 19587 | 4775 |
| seg_res_time | 332605 / 333336 | 1.124e+05 | 198819 | 1.193e+00 | 16163 | 4758 |
| hru_lateral_flow | 559043 / 559215 | 6.881e-01 | 0.0843662 | 8.925e+00 | 9733 | 4153 |
| gwres_flow | 549694 / 559215 | 9.892e-03 | 0.0272707 | 4.569e-01 | 10451 | 4120 |
| gwres_stor | 559188 / 559215 | 4.492e-01 | 3.23024 | 4.569e-01 | 10930 | 4120 |
| hru_outflow | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 8085 | 3960 |
| hru_streamflow_out | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 8085 | 3960 |
| seg_tave_water | 284717 / 333336 | 1.077e+01 | 18.4231 | 2.278e+00 | 13265 | 3742 |
| seg_flow_area | 332605 / 333336 | 5.359e+00 | 6.79055 | 1.479e+00 | 15685 | 3456 |
| seg_flow_depth | 332605 / 333336 | 3.596e-01 | 0.478882 | 1.397e+00 | 15316 | 3345 |
| seg_tave_upstream | 296940 / 333336 | 1.077e+01 | 18.4231 | 2.278e+00 | 12079 | 3155 |
| seginc_gwflow | 301903 / 333336 | 7.539e+00 | 379.603 | 1.416e-01 | 7530 | 3031 |
| seg_gwflow | 301901 / 333336 | 9.892e-03 | 0.0946795 | 1.416e-01 | 8014 | 2997 |
| seg_lateral_inflow | 304096 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 6665 | 2936 |
| hru_storage | 559215 / 559215 | 1.536e+00 | 11.1224 | 1.966e-01 | 8948 | 2842 |
| slow_flow | 475265 / 559215 | 2.722e-01 | 0.583602 | 1.672e+03 | 4728 | 2696 |
| ssres_flow | 475265 / 559215 | 2.722e-01 | 0.583602 | 1.672e+03 | 4728 | 2696 |
| recharge | 512307 / 559215 | 1.358e-01 | 0.00151885 | 2.050e+02 | 5310 | 2548 |
| slow_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4984 | 2472 |
| ssres_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4984 | 2472 |
| gwres_in | 520945 / 559215 | 1.795e+03 | 7744.97 | 2.050e+02 | 4218 | 2318 |
| ssr_to_gw | 449272 / 559215 | 5.999e-02 | 0.0589997 | 3.062e+02 | 4462 | 2236 |
| seginc_ssflow | 266621 / 333336 | 1.143e+02 | 206.05 | 8.012e+01 | 2996 | 2007 |
| seg_ssflow | 266621 / 333336 | 2.723e-01 | 0.63656 | 3.983e+01 | 3814 | 1942 |
| soil_moist_tot | 555691 / 559215 | 1.232e+00 | 7.66099 | 2.033e+01 | 4400 | 1891 |
| dprst_vol_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2214 | 1357 |
| dprst_vol_open_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2214 | 1357 |
| dprst_stor_hru | 337722 / 559215 | 1.616e-01 | 0.037181 | 9.509e+10 | 1949 | 1354 |
| dprst_seep_hru | 327745 / 559215 | 8.581e-03 | 0.00119041 | 9.509e+10 | 2064 | 1347 |
| dprst_vol_open | 337722 / 559215 | 3.588e+03 | 509.447 | 9.509e+10 | 1529 | 1204 |
| seg_tave_lat | 253724 / 333336 | 1.716e+01 | 18.6603 | 9.451e+00 | 2034 | 1042 |
| salb | 2050 / 559215 | 4.400e+01 | 0 | 2.222e-01 | 780 | 780 |
| sroff | 259255 / 559215 | 8.348e-01 | 0.87873 | 3.873e+04 | 751 | 639 |
| seg_sroff | 146180 / 333336 | 8.348e-01 | 1.45129 | 3.873e+04 | 758 | 620 |
| contrib_fraction | 236276 / 559215 | 3.451e-01 | 0 | 1.000e+00 | 774 | 608 |
| hru_sroffp | 237597 / 559215 | 8.348e-01 | 0.87873 | 1.000e+00 | 691 | 603 |
| tcal | 94678 / 559215 | 5.648e+02 | 0 | 3.662e+00 | 535 | 535 |
| seginc_sroff | 146184 / 333336 | 8.121e+02 | 0.0492761 | 3.873e+04 | 600 | 531 |
| cap_infil_tot | 267244 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 714 | 480 |
| infil | 267086 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 713 | 480 |
| soil_rechr | 524931 / 559215 | 2.073e-01 | 0.540135 | 1.000e+00 | 949 | 476 |
| cap_waterin | 267249 / 559215 | 1.635e-01 | 0.653908 | 1.593e+00 | 648 | 417 |
| iso | 378 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 378 | 378 |
| seg_melt | 27105 / 333336 | 3.956e+00 | 3.95587 | 4.958e+03 | 378 | 373 |
| soil_moist | 531117 / 559215 | 4.550e-01 | 1.62385 | 2.802e-01 | 1199 | 357 |
| soil_lower | 500768 / 559215 | 3.253e-01 | 1.25688 | 1.175e+00 | 889 | 333 |
| soil_lower_ratio | 428447 / 559215 | 5.402e-01 | 0.459838 | 1.175e+00 | 1321 | 333 |
| snowmelt | 38320 / 559215 | 4.067e+00 | 4.06683 | 3.126e+00 | 315 | 315 |
| potet_rechr | 539665 / 559215 | 7.853e-02 | 0.0549413 | 1.467e+00 | 480 | 250 |
| dprst_insroff_hru | 151214 / 559215 | 1.594e-01 | 0.00206545 | 1.314e+02 | 195 | 189 |
| pst | 89632 / 559215 | 9.316e+00 | 9.3164 | 4.182e+03 | 180 | 178 |
| pk_den | 89660 / 559215 | 6.114e-01 | 0 | 1.000e+00 | 151 | 148 |
| albedo | 81939 / 559215 | 6.600e-01 | 0 | 1.000e+00 | 147 | 147 |
| soil_to_ssr | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 178 | 145 |
| ssres_in | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 178 | 145 |
| potet_lower | 542671 / 559215 | 8.852e-02 | 0.0884234 | 1.201e+00 | 284 | 92 |
| perv_actet | 541898 / 559215 | 8.852e-02 | 0.0884234 | 1.201e+00 | 233 | 77 |
| hru_actet | 552301 / 559215 | 8.627e-02 | 0.0917134 | 1.155e+00 | 203 | 74 |
| unused_potet | 514734 / 559215 | 8.627e-02 | 0.0907672 | 1.479e+02 | 195 | 51 |
| soil_to_gw | 59929 / 559215 | 1.358e-01 | 0 | 1.242e+01 | 62 | 48 |
| dprst_evap_hru | 284547 / 559215 | 6.812e-03 | 0.00817781 | 8.134e+01 | 222 | 45 |
| imperv_evap | 242270 / 559215 | 2.309e-02 | 0.000703165 | 3.284e+01 | 33 | 31 |
| seg_flow_width | 332605 / 333336 | 3.114e-01 | 9.10741 | 3.419e-02 | 1183 | 29 |
| hru_intcpstor | 304246 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 26 | 26 |
| intcp_stor | 292039 / 559215 | 1.877e-02 | 0.018773 | 1.000e+00 | 26 | 26 |
| pptmix_nopack | 22 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 20 | 20 |
| pk_ice | 89647 / 559215 | 2.898e-01 | 0.664387 | 1.606e+02 | 18 | 18 |
| pkwater_ante | 89240 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 18 | 18 |
| pkwater_equiv | 89648 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 18 | 18 |
| hru_sroffi | 156269 / 559215 | 2.952e-04 | 0.162213 | 2.665e+00 | 20 | 17 |
| hru_impervevap | 238507 / 559215 | 2.952e-04 | 0.00233291 | 3.284e+01 | 12 | 12 |
| hru_impervstor | 117761 / 559215 | 3.689e-05 | 0.00032145 | 1.000e+00 | 13 | 12 |
| imperv_stor | 118741 / 559215 | 2.309e-02 | 0.0492968 | 1.000e+00 | 14 | 12 |
| freeh2o | 34635 / 559215 | 1.138e-02 | 0.0260872 | 1.606e+02 | 11 | 11 |
| pk_depth | 89660 / 559215 | 2.320e+00 | 7.37762 | 1.000e+00 | 14 | 10 |
| net_ppt | 277310 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 12 | 9 |
| net_rain | 262728 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 12 | 9 |
| dprst_area_open | 326818 / 559215 | 2.144e+02 | 0 | 1.000e+00 | 172 | 6 |
| hru_intcpevap | 111228 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 6 | 6 |
| intcp_evap | 108207 / 559215 | 9.726e-03 | 0.009726 | 1.000e+00 | 6 | 6 |
| pk_def | 53589 / 559215 | 7.881e-02 | 3254.27 | 7.496e-01 | 7 | 6 |
| snowcov_area | 16717 / 559215 | 4.618e-01 | 0.985937 | 1.000e+00 | 10 | 5 |
| dprst_sroff_hru | 5792 / 559215 | 4.823e-02 | 0.0159799 | 3.018e+00 | 4 | 4 |
| pk_temp | 53571 / 559215 | 1.991e+03 | -168904 | 1.506e-01 | 2 | 2 |
| dprst_area_open_max | 337722 / 559215 | 8.414e-04 | 9889.52 | 1.156e-07 | 0 | 0 |
| hru_ppt | 273776 / 559215 | 3.200e-07 | 2.89315 | 1.581e-07 | 0 | 0 |
| hru_rain | 259687 / 559215 | 1.149e-06 | 0.195294 | 1.356e-03 | 0 | 0 |
| hru_snow | 33206 / 559215 | 1.125e-06 | 0.265128 | 1.990e-04 | 0 | 0 |
| net_snow | 33411 / 559215 | 1.140e-06 | 0.268256 | 3.978e-05 | 0 | 0 |
| orad_hru | 559215 / 559215 | 6.430e-04 | 259.997 | 2.949e-06 | 0 | 0 |
| potet | 558422 / 559215 | 8.531e-07 | 0.600565 | 2.898e-06 | 0 | 0 |
| prmx | 18686 / 559215 | 2.477e-06 | 0.424163 | 1.356e-03 | 0 | 0 |
| seg_ccov | 317221 / 333336 | 7.471e-07 | 0.752057 | 9.934e-07 | 0 | 0 |
| seg_daylight | 286458 / 333336 | 1.141e-04 | 6.29134 | 3.020e-03 | 20 | 0 |
| seg_potet | 333336 / 333336 | 5.620e-07 | 0.428572 | 2.898e-06 | 0 | 0 |
| seg_rain | 160303 / 333336 | 6.640e-07 | 3.41478 | 6.351e-04 | 0 | 0 |
| seg_shade | 286458 / 333336 | 7.125e-05 | 0.263615 | 1.068e-03 | 4 | 0 |
| seg_tave_air | 333271 / 333336 | 8.061e-06 | 26.9283 | 3.360e-02 | 0 | 0 |
| seg_tave_gw | 333332 / 333336 | 1.066e-05 | 24.7826 | 4.597e-03 | 0 | 0 |
| seg_tave_ss | 333315 / 333336 | 9.868e-06 | 27.4221 | 2.044e-02 | 0 | 0 |
| seginc_potet | 333336 / 333336 | 5.620e-07 | 0.428572 | 2.898e-06 | 0 | 0 |
| seginc_swrad | 333336 / 333336 | 6.371e-04 | 236.413 | 2.887e-06 | 0 | 0 |
| snow_evap | 5693 / 559215 | 1.099e-06 | 0.00648239 | 2.097e-02 | 0 | 0 |
| swrad | 559215 / 559215 | 6.440e-04 | 265.545 | 2.924e-06 | 0 | 0 |
| tavgc | 558695 / 559215 | 7.022e-06 | 26.0823 | 2.632e-02 | 0 | 0 |
| tavgf | 549584 / 559215 | 1.070e-05 | 77.401 | 2.545e-04 | 0 | 0 |
| tmaxc | 558427 / 559215 | 6.656e-06 | 32.2986 | 4.516e-03 | 0 | 0 |
| tmaxf | 548826 / 559215 | 7.600e-06 | 82.1761 | 2.259e-06 | 0 | 0 |
| tminc | 558436 / 559215 | 5.611e-06 | 23.4364 | 2.632e-02 | 0 | 0 |
| tminf | 544418 / 559215 | 7.600e-06 | 71.3425 | 7.073e-05 | 0 | 0 |

### Where it starts: precision alone in the released code, release_g0 single vs double

76 of 765 HRUs diverge beyond 1 % (same absolute floor as the tables); first day index min 34, median 92, max 466.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| snowcomp | 66 |
| srunoff | 5 |
| soilzone | 5 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| tcal (snowcomp) | 8 | 5407, 1979-03-24 |
| albedo (snowcomp), imperv_evap (srunoff), pk_den (snowcomp), pst (snowcomp) | 7 | 5524, 1979-03-27 |
| imperv_evap (srunoff) | 4 | 5509, 1979-03-15 |
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 4 | 5631, 1979-02-04 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 3 | 5773, 1979-05-07 |
| potet_lower (soilzone) | 2 | 5493, 1979-03-12 |
| recharge (soilzone), ssr_to_gw (soilzone) | 2 | 5674, 1979-07-30 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), potet_rechr (soilzone), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff) | 2 | 5725, 1979-03-31 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff), tcal (snowcomp) | 2 | 6191, 1979-04-09 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5397, 1979-03-10 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), imperv_stor (srunoff), pk_den (snowcomp), pst (snowcomp), snowcov_area (snowcomp), sroff (srunoff) | 1 | 5399, 1979-03-14 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), slow_flow (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssres_flow (soilzone), ssres_in (soilzone), tcal (snowcomp) | 1 | 5418, 1979-03-11 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_to_gw (soilzone), sroff (srunoff) | 1 | 5623, 1979-03-11 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_in (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), imperv_stor (srunoff), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), snowcov_area (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5629, 1979-03-10 |
| pk_temp (snowcomp) | 1 | 5755, 1979-03-12 |
