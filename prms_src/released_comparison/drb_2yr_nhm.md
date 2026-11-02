# Released PRMS 5.2.1 vs the oracle: drb_2yr nhm

Platform macos-arm64, gfortran 15.3.0 (the lock's). Release source: https://water.usgs.gov/water-resources/software/PRMS/prms_5.2.1_linux.zip ``src/`` with the oracle's Makefile, makelist, makelist_double_precision, mmf/Makefile, prms/Makefile, prms/nhru_summary.f90, prms/nsegment_summary.f90, mmf/defs.h, mmf/protos.h overlaid; the two csv writers differ from the release's in FORMAT lines only (overlay_5.2.1.patch), so both trees write G0, every digit, and every difference below is in the computed value. Each comparison: new against ref, over every element of every variable both runs produced; max rel is over elements where ref is nonzero; the two counts also require an absolute difference above 1e-06 times the variable's largest |ref| (about ten single-precision epsilons of its own scale), so values that are zero in both runs to within precision do not count. Rows sorted by the rel > 1 % count.

## Q2: release_g0 single precision (as shipped, G0 writers) vs oracle double

ref `output_probe_release_g0_single`, new `output_probe_oracle_double`: 18 of 112 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 332605 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 23702 | 6572 |
| seg_outflow | 332605 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 23700 | 6549 |
| seg_upstream_inflow | 249271 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 21078 | 5434 |
| hru_lateral_flow | 559043 / 559215 | 6.880e-01 | 0.0843662 | 8.925e+00 | 9483 | 4143 |
| gwres_flow | 549694 / 559215 | 9.892e-03 | 0.0272707 | 4.569e-01 | 10233 | 4079 |
| gwres_stor | 559188 / 559215 | 4.492e-01 | 3.23024 | 4.569e-01 | 10711 | 4079 |
| hru_outflow | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 7953 | 3944 |
| hru_streamflow_out | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 7953 | 3944 |
| seg_gwflow | 301901 / 333336 | 9.892e-03 | 0.0946795 | 1.416e-01 | 7949 | 2952 |
| seginc_gwflow | 301903 / 333336 | 7.539e+00 | 379.603 | 1.416e-01 | 7362 | 2856 |
| seg_lateral_inflow | 304096 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 6523 | 2822 |
| hru_storage | 559215 / 559215 | 1.536e+00 | 11.1224 | 1.676e-01 | 8967 | 2791 |
| slow_flow | 475265 / 559215 | 2.730e-01 | 0.583602 | 1.672e+03 | 4783 | 2721 |
| ssres_flow | 475265 / 559215 | 2.730e-01 | 0.583602 | 1.672e+03 | 4783 | 2721 |
| recharge | 512307 / 559215 | 1.358e-01 | 0.00151885 | 2.050e+02 | 5373 | 2613 |
| slow_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 5008 | 2504 |
| ssres_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 5008 | 2504 |
| gwres_in | 520945 / 559215 | 1.839e+03 | 7975.98 | 2.050e+02 | 4341 | 2439 |
| ssr_to_gw | 449272 / 559215 | 5.999e-02 | 0.0589997 | 3.062e+02 | 4483 | 2265 |
| seginc_ssflow | 266621 / 333336 | 1.143e+02 | 206.05 | 8.012e+01 | 3029 | 2013 |
| seg_ssflow | 266621 / 333336 | 2.730e-01 | 0.63656 | 3.983e+01 | 3851 | 1973 |
| soil_moist_tot | 555691 / 559215 | 1.232e+00 | 7.66099 | 2.033e+01 | 4461 | 1915 |
| dprst_vol_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2079 | 1360 |
| dprst_vol_open_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2079 | 1360 |
| dprst_stor_hru | 337722 / 559215 | 1.616e-01 | 0.037181 | 9.509e+10 | 1935 | 1357 |
| dprst_seep_hru | 327745 / 559215 | 8.581e-03 | 0.00119041 | 9.509e+10 | 2016 | 1350 |
| dprst_vol_open | 337722 / 559215 | 3.588e+03 | 509.447 | 9.509e+10 | 1653 | 1305 |
| salb | 2050 / 559215 | 4.400e+01 | 0 | 2.222e-01 | 780 | 780 |
| pst | 86934 / 559215 | 9.316e+00 | 9.3164 | 4.182e+03 | 708 | 706 |
| albedo | 79241 / 559215 | 6.000e-01 | 0 | 1.000e+00 | 697 | 697 |
| pk_den | 86962 / 559215 | 6.114e-01 | 0 | 1.000e+00 | 695 | 692 |
| sroff | 259260 / 559215 | 8.348e-01 | 0.87873 | 3.873e+04 | 736 | 619 |
| seg_sroff | 146181 / 333336 | 8.348e-01 | 1.45129 | 3.873e+04 | 754 | 612 |
| contrib_fraction | 236282 / 559215 | 3.451e-01 | 0 | 1.000e+00 | 787 | 602 |
| hru_sroffp | 237603 / 559215 | 8.348e-01 | 0.87873 | 1.000e+00 | 678 | 593 |
| tcal | 94677 / 559215 | 5.648e+02 | 0 | 3.662e+00 | 536 | 536 |
| seginc_sroff | 146185 / 333336 | 8.121e+02 | 0.0492761 | 3.873e+04 | 599 | 519 |
| cap_infil_tot | 267246 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 708 | 473 |
| infil | 267088 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 707 | 473 |
| soil_rechr | 524931 / 559215 | 1.880e-01 | 0.57277 | 1.000e+00 | 961 | 441 |
| cap_waterin | 267251 / 559215 | 1.635e-01 | 0.653908 | 1.593e+00 | 640 | 410 |
| iso | 378 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 378 | 378 |
| soil_moist | 531117 / 559215 | 3.880e-01 | 1.75427 | 2.390e-01 | 1181 | 374 |
| soil_lower | 500768 / 559215 | 3.253e-01 | 1.25688 | 1.175e+00 | 876 | 360 |
| soil_lower_ratio | 428430 / 559215 | 5.402e-01 | 0.459838 | 1.175e+00 | 1308 | 360 |
| snowmelt | 38319 / 559215 | 4.067e+00 | 4.06683 | 2.665e+00 | 308 | 308 |
| potet_rechr | 539665 / 559215 | 7.757e-02 | 0.0528686 | 1.467e+00 | 499 | 243 |
| dprst_insroff_hru | 151215 / 559215 | 1.594e-01 | 0.00206545 | 1.314e+02 | 185 | 175 |
| soil_to_ssr | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 176 | 143 |
| ssres_in | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 176 | 143 |
| potet_lower | 542671 / 559215 | 8.852e-02 | 0.0884234 | 1.155e+00 | 307 | 99 |
| perv_actet | 541898 / 559215 | 8.852e-02 | 0.0884234 | 1.155e+00 | 264 | 90 |
| hru_actet | 552301 / 559215 | 8.627e-02 | 0.0917134 | 1.155e+00 | 230 | 86 |
| unused_potet | 514734 / 559215 | 8.627e-02 | 0.0907672 | 1.479e+02 | 216 | 58 |
| soil_to_gw | 59929 / 559215 | 1.358e-01 | 0 | 1.242e+01 | 61 | 47 |
| dprst_evap_hru | 284548 / 559215 | 6.808e-03 | 0.00817781 | 8.134e+01 | 224 | 44 |
| hru_intcpstor | 304246 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 27 | 27 |
| intcp_stor | 292039 / 559215 | 1.877e-02 | 0.018773 | 1.000e+00 | 27 | 27 |
| imperv_evap | 242267 / 559215 | 2.309e-02 | 0.000703165 | 3.284e+01 | 25 | 23 |
| pk_ice | 86949 / 559215 | 2.898e-01 | 0.664387 | 1.606e+02 | 12 | 12 |
| hru_impervevap | 238503 / 559215 | 2.952e-04 | 0.00233291 | 3.284e+01 | 11 | 11 |
| hru_sroffi | 156271 / 559215 | 2.952e-04 | 0.162213 | 2.665e+00 | 14 | 11 |
| pkwater_ante | 86542 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 11 | 11 |
| pkwater_equiv | 86950 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 11 | 11 |
| freeh2o | 31945 / 559215 | 1.138e-02 | 0.0260872 | 1.606e+02 | 10 | 10 |
| pk_depth | 86962 / 559215 | 2.320e+00 | 7.37762 | 1.000e+00 | 9 | 9 |
| net_ppt | 277310 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 11 | 8 |
| net_rain | 262728 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 11 | 8 |
| hru_impervstor | 117748 / 559215 | 1.381e-05 | 2.94795e-05 | 1.000e+00 | 7 | 7 |
| hru_intcpevap | 111228 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 7 | 7 |
| imperv_stor | 118728 / 559215 | 2.315e-02 | 0.0268509 | 1.000e+00 | 8 | 7 |
| intcp_evap | 108207 / 559215 | 9.726e-03 | 0.009726 | 1.000e+00 | 7 | 7 |
| dprst_area_open | 326819 / 559215 | 2.144e+02 | 0 | 1.000e+00 | 175 | 6 |
| pptmix_nopack | 13 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 6 | 6 |
| dprst_sroff_hru | 5792 / 559215 | 4.823e-02 | 0.0159799 | 3.018e+00 | 4 | 4 |
| snowcov_area | 16703 / 559215 | 4.618e-01 | 0.985937 | 1.000e+00 | 9 | 4 |
| pk_def | 53589 / 559215 | 7.881e-02 | 3254.27 | 7.596e-01 | 1 | 1 |
| dprst_area_open_max | 337722 / 559215 | 8.414e-04 | 9889.52 | 1.156e-07 | 0 | 0 |
| hru_ppt | 273776 / 559215 | 3.200e-07 | 2.89315 | 1.581e-07 | 0 | 0 |
| hru_rain | 259687 / 559215 | 1.149e-06 | 0.195294 | 1.356e-03 | 0 | 0 |
| hru_snow | 33206 / 559215 | 1.125e-06 | 0.265128 | 1.990e-04 | 0 | 0 |
| net_snow | 33411 / 559215 | 1.140e-06 | 0.268256 | 3.978e-05 | 0 | 0 |
| orad_hru | 559215 / 559215 | 6.430e-04 | 259.997 | 2.949e-06 | 0 | 0 |
| pk_temp | 53571 / 559215 | 3.426e+02 | -168904 | 1.506e-01 | 2 | 0 |
| potet | 558422 / 559215 | 8.531e-07 | 0.600565 | 2.898e-06 | 0 | 0 |
| prmx | 18686 / 559215 | 2.477e-06 | 0.424163 | 1.356e-03 | 0 | 0 |
| snow_evap | 5614 / 559215 | 1.099e-06 | 0.00648239 | 5.768e-03 | 0 | 0 |
| swrad | 559215 / 559215 | 6.440e-04 | 265.545 | 2.924e-06 | 0 | 0 |
| tavgc | 558695 / 559215 | 7.022e-06 | 26.0823 | 2.632e-02 | 0 | 0 |
| tavgf | 549584 / 559215 | 1.070e-05 | 77.401 | 2.545e-04 | 0 | 0 |
| tmaxc | 558427 / 559215 | 6.656e-06 | 32.2986 | 4.516e-03 | 0 | 0 |
| tmaxf | 548826 / 559215 | 7.600e-06 | 82.1761 | 2.259e-06 | 0 | 0 |
| tminc | 558436 / 559215 | 5.611e-06 | 23.4364 | 2.632e-02 | 0 | 0 |
| tminf | 544418 / 559215 | 7.600e-06 | 71.3425 | 7.073e-05 | 0 | 0 |

### Where it starts: Q2: release_g0 single precision (as shipped, G0 writers) vs oracle double

76 of 765 HRUs diverge beyond 1 % (same absolute floor as the tables); first day index min 13, median 89, max 466.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| snowcomp | 71 |
| srunoff | 2 |
| soilzone | 3 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 10 | 5631, 1979-02-04 |
| albedo (snowcomp), imperv_evap (srunoff), pk_den (snowcomp), pst (snowcomp) | 8 | 5524, 1979-03-27 |
| tcal (snowcomp) | 5 | 5407, 1979-03-24 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 4 | 5773, 1979-05-07 |
| albedo (snowcomp), hru_impervevap (srunoff), imperv_evap (srunoff), pk_den (snowcomp), pst (snowcomp) | 2 | 5509, 1979-03-18 |
| recharge (soilzone), ssr_to_gw (soilzone) | 2 | 5674, 1979-07-30 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), potet_rechr (soilzone), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff) | 2 | 5725, 1979-03-31 |
| imperv_evap (srunoff) | 2 | 5940, 1979-03-26 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff), tcal (snowcomp) | 2 | 6191, 1979-04-09 |
| albedo (snowcomp), cap_infil_tot (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_in (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), slow_flow (soilzone), slow_stor (soilzone), soil_moist_tot (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssr_to_gw (soilzone), ssres_flow (soilzone), ssres_in (soilzone), ssres_stor (soilzone) | 2 | 6430, 1979-07-26 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5397, 1979-03-10 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), imperv_stor (srunoff), pk_den (snowcomp), pst (snowcomp), snowcov_area (snowcomp), sroff (srunoff) | 1 | 5399, 1979-03-14 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), slow_flow (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssres_flow (soilzone), ssres_in (soilzone), tcal (snowcomp) | 1 | 5418, 1979-03-11 |
| albedo (snowcomp), pk_den (snowcomp), potet_lower (soilzone), pst (snowcomp) | 1 | 5493, 1979-03-17 |
| freeh2o (snowcomp) | 1 | 5596, 1979-01-14 |

## Q1 code changes alone: release_g0 double vs oracle double

ref `output_probe_release_g0_double`, new `output_probe_oracle_double`: 35 of 112 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| pst | 3309 / 559215 | 8.652e+00 | 8.65193 | 1.000e+00 | 3276 | 3276 |
| pk_den | 3819 / 559215 | 6.000e-01 | 0.599999 | 1.000e+00 | 3260 | 3260 |
| albedo | 3252 / 559215 | 6.600e-01 | 0.66 | 1.000e+00 | 3250 | 3250 |
| dprst_seep_hru | 11844 / 559215 | 1.150e-04 | 0.000650575 | 3.099e+01 | 588 | 338 |
| dprst_stor_hru | 11844 / 559215 | 5.605e-03 | 0.0317163 | 3.099e+01 | 531 | 338 |
| dprst_vol_frac | 11850 / 559215 | 3.587e-02 | 0.0722898 | 3.099e+01 | 679 | 338 |
| dprst_vol_open_frac | 11850 / 559215 | 3.587e-02 | 0.0722898 | 3.099e+01 | 679 | 338 |
| gwres_flow | 41679 / 559215 | 1.482e-03 | 0.0556037 | 5.028e-02 | 999 | 332 |
| gwres_stor | 42768 / 559215 | 9.558e-02 | 3.65244 | 5.028e-02 | 968 | 332 |
| hru_lateral_flow | 42485 / 559215 | 9.531e-02 | 0.16303 | 2.007e+00 | 917 | 288 |
| hru_outflow | 42477 / 559215 | 7.688e+01 | 75.1607 | 2.007e+00 | 610 | 259 |
| hru_streamflow_out | 42464 / 559215 | 7.688e+01 | 75.1607 | 2.007e+00 | 610 | 259 |
| dprst_vol_open | 11853 / 559215 | 1.490e+02 | 843.334 | 3.099e+01 | 384 | 245 |
| recharge | 18070 / 559215 | 9.700e-02 | 0.117469 | 8.257e-01 | 383 | 218 |
| seginc_gwflow | 37867 / 333336 | 1.655e+00 | 281.715 | 2.587e-02 | 558 | 168 |
| gwres_in | 18078 / 559215 | 1.839e+03 | 7975.98 | 8.257e-01 | 243 | 163 |
| seg_lateral_inflow | 38224 / 333336 | 7.688e+01 | 744.045 | 5.764e-01 | 479 | 153 |
| hru_storage | 44219 / 559215 | 9.531e-02 | 6.77088 | 2.930e-02 | 629 | 131 |
| slow_flow | 13605 / 559215 | 1.940e-02 | 0.0931225 | 2.083e-01 | 214 | 91 |
| ssres_flow | 13605 / 559215 | 1.940e-02 | 0.0931225 | 2.083e-01 | 214 | 91 |
| ssr_to_gw | 11193 / 559215 | 3.554e-03 | 0.115951 | 8.350e-02 | 205 | 78 |
| slow_stor | 13567 / 559215 | 6.733e-02 | 0.758819 | 8.873e-02 | 217 | 77 |
| ssres_stor | 13567 / 559215 | 6.733e-02 | 0.758819 | 8.873e-02 | 217 | 77 |
| seg_inflow | 115073 / 333336 | 7.688e+01 | 3247.55 | 2.106e-01 | 681 | 76 |
| seg_outflow | 115083 / 333336 | 5.941e+01 | 5265.2 | 1.874e-01 | 686 | 74 |
| seg_gwflow | 38358 / 333336 | 1.482e-03 | 0.118789 | 1.248e-02 | 508 | 71 |
| seg_ssflow | 12260 / 333336 | 1.940e-02 | 0.131596 | 1.474e-01 | 137 | 59 |
| seg_upstream_inflow | 96886 / 333336 | 5.946e+01 | 15376 | 7.893e-02 | 582 | 59 |
| soil_rechr | 7521 / 559215 | 6.699e-02 | 0.74746 | 2.298e+00 | 175 | 54 |
| hru_sroffp | 2885 / 559215 | 9.673e-02 | 0 | 1.000e+00 | 110 | 50 |
| seginc_ssflow | 11938 / 333336 | 7.281e+00 | 39.4783 | 1.844e-01 | 126 | 50 |
| sroff | 2916 / 559215 | 9.673e-02 | 0.108329 | 3.560e+01 | 118 | 50 |
| soil_moist_tot | 15638 / 559215 | 6.733e-02 | 3.49821 | 3.870e-02 | 316 | 47 |
| contrib_fraction | 2878 / 559215 | 3.348e-01 | 0 | 1.000e+00 | 135 | 43 |
| seg_sroff | 2647 / 333336 | 9.673e-02 | 0.289824 | 1.035e+03 | 118 | 43 |
| soil_lower | 6981 / 559215 | 8.808e-02 | 1.43883 | 6.303e-02 | 180 | 41 |
| soil_lower_ratio | 6950 / 559215 | 3.791e-02 | 0.619286 | 6.303e-02 | 180 | 41 |
| soil_moist | 8165 / 559215 | 6.699e-02 | 2.32962 | 3.944e-02 | 242 | 34 |
| potet_lower | 6996 / 559215 | 6.828e-02 | 0.135514 | 3.142e+00 | 136 | 33 |
| potet_rechr | 6985 / 559215 | 7.234e-02 | 0.13347 | 3.142e+00 | 111 | 29 |
| snowmelt | 843 / 559215 | 1.118e-01 | 0.158371 | 2.750e+01 | 26 | 26 |
| seginc_sroff | 2653 / 333336 | 7.929e+01 | 402.12 | 6.145e+02 | 65 | 24 |
| cap_infil_tot | 2954 / 559215 | 9.700e-02 | 0.485025 | 2.750e+01 | 58 | 22 |
| infil | 2960 / 559215 | 1.207e-01 | 0.603562 | 2.750e+01 | 58 | 22 |
| cap_waterin | 3091 / 559215 | 9.700e-02 | 0.485025 | 2.750e+01 | 59 | 21 |
| hru_actet | 6525 / 559215 | 2.430e-02 | 0.0527939 | 1.606e+07 | 98 | 20 |
| perv_actet | 6829 / 559215 | 2.494e-02 | 0.0484879 | 3.142e+00 | 103 | 20 |
| unused_potet | 6193 / 559215 | 2.430e-02 | 0.00123353 | 1.970e+01 | 75 | 14 |
| imperv_evap | 685 / 559215 | 4.533e-04 | 0 | 8.570e+06 | 14 | 13 |
| pk_ice | 4105 / 559215 | 3.628e-02 | 0.0830798 | 4.312e+00 | 12 | 12 |
| pkwater_ante | 4073 / 559215 | 3.664e-02 | 0.0839106 | 1.737e+00 | 11 | 11 |
| pkwater_equiv | 4073 / 559215 | 3.664e-02 | 0.0839106 | 1.737e+00 | 11 | 11 |
| tcal | 12 / 559215 | 3.841e+02 | 384.134 | 3.870e+00 | 10 | 10 |
| hru_impervstor | 679 / 559215 | 3.689e-05 | 0.000284558 | 8.271e+06 | 10 | 9 |
| imperv_stor | 679 / 559215 | 2.315e-02 | 0.0268509 | 8.271e+06 | 10 | 9 |
| soil_to_ssr | 381 / 559215 | 8.738e-02 | 0.535831 | 1.000e+00 | 16 | 9 |
| ssres_in | 381 / 559215 | 8.738e-02 | 0.535831 | 1.000e+00 | 16 | 9 |
| dprst_insroff_hru | 2373 / 559215 | 5.720e-03 | 7.76239e-05 | 7.369e+01 | 12 | 8 |
| pk_def | 66 / 559215 | 7.418e-02 | 2.05034 | 2.996e-01 | 8 | 7 |
| hru_sroffi | 230 / 559215 | 1.516e-04 | 0.000100255 | 1.512e+00 | 6 | 6 |
| soil_to_gw | 356 / 559215 | 9.700e-02 | 0.117244 | 8.274e-01 | 8 | 6 |
| freeh2o | 4065 / 559215 | 5.999e-04 | 0.0153358 | 6.602e+00 | 5 | 5 |
| pk_depth | 4065 / 559215 | 1.010e-01 | 0.498877 | 1.737e+00 | 7 | 3 |
| dprst_evap_hru | 8745 / 559215 | 3.630e-04 | 5.36093e-05 | 6.771e+00 | 7 | 2 |
| snowcov_area | 709 / 559215 | 3.701e-02 | 1 | 1.335e+00 | 2 | 2 |
| hru_intcpevap | 1 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 1 | 1 |
| hru_intcpstor | 1 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 1 | 1 |
| intcp_evap | 1 / 559215 | 9.726e-03 | 0.009726 | 1.000e+00 | 1 | 1 |
| intcp_stor | 1 / 559215 | 9.726e-03 | 0.009726 | 1.000e+00 | 1 | 1 |
| net_ppt | 1 / 559215 | 3.689e-03 | 0.0524395 | 7.035e-02 | 1 | 1 |
| net_rain | 1 / 559215 | 3.689e-03 | 0.0524395 | 7.035e-02 | 1 | 1 |
| pk_temp | 23 / 559215 | 1.649e+03 | -170895 | 2.911e-02 | 2 | 1 |
| dprst_area_open | 9347 / 559215 | 2.968e+01 | 0 | 3.472e-03 | 3 | 0 |
| dprst_sroff_hru | 45 / 559215 | 3.427e-06 | 0.0101368 | 2.974e-03 | 0 | 0 |
| hru_impervevap | 685 / 559215 | 7.825e-06 | 0 | 8.570e+06 | 0 | 0 |
| pptmix_nopack | 19 / 559215 | 1.000e+00 | 0 | 0.000e+00 | 0 | 0 |
| snow_evap | 86 / 559215 | 1.118e-07 | 1.11811e-07 | 1.000e+00 | 0 | 0 |

### Where it starts: Q1 code changes alone: release_g0 double vs oracle double

38 of 765 HRUs diverge beyond 1 % (same absolute floor as the tables); first day index min 13, median 116, max 235.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| snowcomp | 29 |
| srunoff | 7 |
| soilzone | 2 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 12 | 5763, 1979-03-21 |
| imperv_evap (srunoff) | 6 | 5509, 1979-03-15 |
| potet_lower (soilzone) | 2 | 5493, 1979-03-12 |
| tcal (snowcomp) | 2 | 5725, 1979-04-25 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff) | 2 | 6240, 1979-04-25 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 6310, 1979-06-02 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 6399, 1979-06-30 |
| freeh2o (snowcomp) | 1 | 5596, 1979-01-14 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5750, 1979-04-27 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_to_gw (soilzone), sroff (srunoff) | 1 | 5757, 1979-04-27 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 1 | 5813, 1979-04-27 |
| imperv_evap (srunoff), potet_lower (soilzone) | 1 | 5851, 1979-03-26 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), slow_flow (soilzone), slow_stor (soilzone), soil_to_gw (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssr_to_gw (soilzone), ssres_flow (soilzone), ssres_in (soilzone), ssres_stor (soilzone) | 1 | 5920, 1979-04-27 |
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp), snowcov_area (snowcomp) | 1 | 6423, 1979-04-19 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), potet_rechr (soilzone), pst (snowcomp), sroff (srunoff) | 1 | 6425, 1979-07-24 |

## Q8: precision alone, oracle single vs oracle double

ref `output_probe_oracle_single`, new `output_probe_oracle_double`: 18 of 112 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 332605 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 23685 | 6568 |
| seg_outflow | 332605 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 23681 | 6546 |
| seg_upstream_inflow | 249271 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 21066 | 5431 |
| hru_lateral_flow | 559043 / 559215 | 6.880e-01 | 0.0843662 | 8.925e+00 | 9443 | 4140 |
| gwres_flow | 549694 / 559215 | 9.892e-03 | 0.0272707 | 4.569e-01 | 10233 | 4079 |
| gwres_stor | 559188 / 559215 | 4.492e-01 | 3.23024 | 4.569e-01 | 10711 | 4079 |
| hru_outflow | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 7939 | 3942 |
| hru_streamflow_out | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 7939 | 3942 |
| seg_gwflow | 301901 / 333336 | 9.892e-03 | 0.0946795 | 1.416e-01 | 7949 | 2952 |
| seginc_gwflow | 301903 / 333336 | 7.539e+00 | 379.603 | 1.416e-01 | 7362 | 2856 |
| seg_lateral_inflow | 304096 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 6512 | 2820 |
| hru_storage | 559215 / 559215 | 1.536e+00 | 11.1224 | 1.676e-01 | 8967 | 2791 |
| slow_flow | 475265 / 559215 | 2.730e-01 | 0.583602 | 1.672e+03 | 4734 | 2718 |
| ssres_flow | 475265 / 559215 | 2.730e-01 | 0.583602 | 1.672e+03 | 4734 | 2718 |
| recharge | 512307 / 559215 | 1.358e-01 | 0.00151885 | 2.050e+02 | 5359 | 2613 |
| slow_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4982 | 2502 |
| ssres_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4982 | 2502 |
| gwres_in | 520945 / 559215 | 1.839e+03 | 7975.98 | 2.050e+02 | 4338 | 2439 |
| ssr_to_gw | 449272 / 559215 | 5.999e-02 | 0.0589997 | 3.062e+02 | 4465 | 2264 |
| seginc_ssflow | 266621 / 333336 | 1.143e+02 | 206.05 | 8.012e+01 | 3018 | 2013 |
| seg_ssflow | 266621 / 333336 | 2.730e-01 | 0.63656 | 3.983e+01 | 3810 | 1973 |
| soil_moist_tot | 555691 / 559215 | 1.232e+00 | 7.66099 | 2.033e+01 | 4453 | 1913 |
| dprst_vol_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2079 | 1360 |
| dprst_vol_open_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 2079 | 1360 |
| dprst_stor_hru | 337722 / 559215 | 1.616e-01 | 0.037181 | 9.509e+10 | 1935 | 1357 |
| dprst_seep_hru | 327743 / 559215 | 8.581e-03 | 0.00119041 | 9.509e+10 | 2016 | 1350 |
| dprst_vol_open | 337722 / 559215 | 3.588e+03 | 509.447 | 9.509e+10 | 1653 | 1305 |
| salb | 2050 / 559215 | 4.400e+01 | 0 | 2.222e-01 | 780 | 780 |
| seg_sroff | 146181 / 333336 | 8.348e-01 | 1.45129 | 3.873e+04 | 772 | 635 |
| sroff | 259260 / 559215 | 8.348e-01 | 0.87873 | 3.873e+04 | 720 | 619 |
| contrib_fraction | 236282 / 559215 | 3.451e-01 | 0 | 1.000e+00 | 749 | 602 |
| hru_sroffp | 237603 / 559215 | 8.348e-01 | 0.87873 | 1.000e+00 | 662 | 593 |
| seginc_sroff | 146185 / 333336 | 8.121e+02 | 0.0492761 | 3.873e+04 | 605 | 528 |
| tcal | 94630 / 559215 | 5.648e+02 | 0 | 3.662e+00 | 489 | 489 |
| pst | 86718 / 559215 | 9.316e+00 | 9.3164 | 4.182e+03 | 490 | 488 |
| albedo | 79025 / 559215 | 6.000e-01 | 0 | 1.000e+00 | 481 | 481 |
| pk_den | 86746 / 559215 | 6.114e-01 | 0 | 1.000e+00 | 477 | 474 |
| cap_infil_tot | 267245 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 702 | 469 |
| infil | 267087 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 701 | 469 |
| soil_rechr | 524931 / 559215 | 1.880e-01 | 0.57277 | 1.000e+00 | 951 | 439 |
| cap_waterin | 267250 / 559215 | 1.635e-01 | 0.653908 | 1.593e+00 | 634 | 406 |
| iso | 378 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 378 | 378 |
| soil_moist | 531117 / 559215 | 3.880e-01 | 1.75427 | 2.390e-01 | 1179 | 372 |
| soil_lower | 500768 / 559215 | 3.253e-01 | 1.25688 | 1.175e+00 | 876 | 360 |
| soil_lower_ratio | 428429 / 559215 | 5.402e-01 | 0.459838 | 1.175e+00 | 1308 | 360 |
| snowmelt | 38289 / 559215 | 4.067e+00 | 4.06683 | 2.665e+00 | 277 | 277 |
| potet_rechr | 539665 / 559215 | 7.757e-02 | 0.0528686 | 1.467e+00 | 496 | 243 |
| dprst_insroff_hru | 151215 / 559215 | 1.594e-01 | 0.00206545 | 1.314e+02 | 183 | 175 |
| soil_to_ssr | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 171 | 143 |
| ssres_in | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 171 | 143 |
| potet_lower | 542671 / 559215 | 8.852e-02 | 0.0884234 | 1.155e+00 | 307 | 99 |
| perv_actet | 541898 / 559215 | 8.852e-02 | 0.0884234 | 1.155e+00 | 264 | 90 |
| hru_actet | 552301 / 559215 | 8.627e-02 | 0.0917134 | 1.155e+00 | 230 | 86 |
| unused_potet | 514734 / 559215 | 8.627e-02 | 0.0907672 | 1.479e+02 | 216 | 58 |
| soil_to_gw | 59929 / 559215 | 1.358e-01 | 0 | 1.242e+01 | 58 | 47 |
| dprst_evap_hru | 284548 / 559215 | 6.808e-03 | 0.00817781 | 8.134e+01 | 224 | 44 |
| hru_intcpstor | 304246 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 27 | 27 |
| intcp_stor | 292039 / 559215 | 1.877e-02 | 0.018773 | 1.000e+00 | 27 | 27 |
| imperv_evap | 242266 / 559215 | 2.309e-02 | 0.000703165 | 3.284e+01 | 24 | 22 |
| hru_impervevap | 238502 / 559215 | 2.952e-04 | 0.00233291 | 3.284e+01 | 11 | 11 |
| hru_sroffi | 156271 / 559215 | 2.952e-04 | 0.162213 | 2.665e+00 | 13 | 10 |
| pk_ice | 86733 / 559215 | 2.898e-01 | 0.664387 | 1.606e+02 | 9 | 9 |
| pkwater_ante | 86326 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 9 | 9 |
| pkwater_equiv | 86734 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 9 | 9 |
| freeh2o | 31729 / 559215 | 1.138e-02 | 0.0260872 | 1.606e+02 | 8 | 8 |
| net_ppt | 277310 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 11 | 8 |
| net_rain | 262728 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 11 | 8 |
| pk_depth | 86746 / 559215 | 2.320e+00 | 7.37762 | 1.000e+00 | 8 | 8 |
| hru_intcpevap | 111228 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 7 | 7 |
| intcp_evap | 108207 / 559215 | 9.726e-03 | 0.009726 | 1.000e+00 | 7 | 7 |
| dprst_area_open | 326819 / 559215 | 2.144e+02 | 0 | 1.000e+00 | 175 | 6 |
| pptmix_nopack | 12 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 6 | 6 |
| hru_impervstor | 117748 / 559215 | 1.381e-05 | 2.94795e-05 | 1.000e+00 | 5 | 5 |
| imperv_stor | 118728 / 559215 | 2.309e-02 | 0.0492968 | 1.000e+00 | 6 | 5 |
| dprst_sroff_hru | 5792 / 559215 | 4.823e-02 | 0.0159799 | 3.018e+00 | 4 | 4 |
| snowcov_area | 16654 / 559215 | 4.618e-01 | 0.985937 | 1.000e+00 | 9 | 4 |
| dprst_area_open_max | 337722 / 559215 | 8.414e-04 | 9889.52 | 1.156e-07 | 0 | 0 |
| hru_ppt | 273776 / 559215 | 3.200e-07 | 2.89315 | 1.581e-07 | 0 | 0 |
| hru_rain | 259687 / 559215 | 1.149e-06 | 0.195294 | 1.356e-03 | 0 | 0 |
| hru_snow | 33206 / 559215 | 1.125e-06 | 0.265128 | 1.990e-04 | 0 | 0 |
| net_snow | 33411 / 559215 | 1.140e-06 | 0.268256 | 3.978e-05 | 0 | 0 |
| orad_hru | 559215 / 559215 | 6.430e-04 | 259.997 | 2.949e-06 | 0 | 0 |
| pk_def | 53589 / 559215 | 7.881e-02 | 3254.27 | 7.596e-01 | 0 | 0 |
| pk_temp | 53571 / 559215 | 3.426e+02 | -168904 | 1.506e-01 | 2 | 0 |
| potet | 558422 / 559215 | 8.531e-07 | 0.600565 | 2.898e-06 | 0 | 0 |
| prmx | 18686 / 559215 | 2.477e-06 | 0.424163 | 1.356e-03 | 0 | 0 |
| snow_evap | 5614 / 559215 | 1.099e-06 | 0.00648239 | 5.768e-03 | 0 | 0 |
| swrad | 559215 / 559215 | 6.440e-04 | 265.545 | 2.924e-06 | 0 | 0 |
| tavgc | 558695 / 559215 | 7.022e-06 | 26.0823 | 2.632e-02 | 0 | 0 |
| tavgf | 549584 / 559215 | 1.070e-05 | 77.401 | 2.545e-04 | 0 | 0 |
| tmaxc | 558427 / 559215 | 6.656e-06 | 32.2986 | 4.516e-03 | 0 | 0 |
| tmaxf | 548826 / 559215 | 7.600e-06 | 82.1761 | 2.259e-06 | 0 | 0 |
| tminc | 558436 / 559215 | 5.611e-06 | 23.4364 | 2.632e-02 | 0 | 0 |
| tminf | 544418 / 559215 | 7.600e-06 | 71.3425 | 7.073e-05 | 0 | 0 |

### Where it starts: Q8: precision alone, oracle single vs oracle double

73 of 765 HRUs diverge beyond 1 % (same absolute floor as the tables); first day index min 34, median 90, max 466.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| snowcomp | 69 |
| srunoff | 1 |
| soilzone | 3 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 10 | 5631, 1979-02-04 |
| albedo (snowcomp), imperv_evap (srunoff), pk_den (snowcomp), pst (snowcomp) | 8 | 5524, 1979-03-27 |
| tcal (snowcomp) | 5 | 5407, 1979-03-24 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 4 | 5773, 1979-05-07 |
| albedo (snowcomp), hru_impervevap (srunoff), imperv_evap (srunoff), pk_den (snowcomp), pst (snowcomp) | 2 | 5509, 1979-03-18 |
| recharge (soilzone), ssr_to_gw (soilzone) | 2 | 5674, 1979-07-30 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), potet_rechr (soilzone), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff) | 2 | 5725, 1979-03-31 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff), tcal (snowcomp) | 2 | 6191, 1979-04-09 |
| albedo (snowcomp), cap_infil_tot (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_in (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), slow_flow (soilzone), slow_stor (soilzone), soil_moist_tot (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssr_to_gw (soilzone), ssres_flow (soilzone), ssres_in (soilzone), ssres_stor (soilzone) | 2 | 6430, 1979-07-26 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5397, 1979-03-10 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), imperv_stor (srunoff), pk_den (snowcomp), pst (snowcomp), snowcov_area (snowcomp), sroff (srunoff) | 1 | 5399, 1979-03-14 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), slow_flow (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssres_flow (soilzone), ssres_in (soilzone), tcal (snowcomp) | 1 | 5418, 1979-03-11 |
| albedo (snowcomp), pk_den (snowcomp), potet_lower (soilzone), pst (snowcomp) | 1 | 5493, 1979-03-17 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_to_gw (soilzone), sroff (srunoff) | 1 | 5623, 1979-03-11 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_in (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), imperv_stor (srunoff), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), snowcov_area (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5629, 1979-03-10 |

## precision alone in the released code, release_g0 single vs double

ref `output_probe_release_g0_single`, new `output_probe_release_g0_double`: 18 of 112 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 332605 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 23674 | 6567 |
| seg_outflow | 332605 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 23668 | 6544 |
| seg_upstream_inflow | 249271 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 21029 | 5427 |
| hru_lateral_flow | 559043 / 559215 | 6.881e-01 | 0.0843662 | 8.925e+00 | 9733 | 4153 |
| gwres_flow | 549694 / 559215 | 9.892e-03 | 0.0272707 | 4.569e-01 | 10451 | 4120 |
| gwres_stor | 559188 / 559215 | 4.492e-01 | 3.23024 | 4.569e-01 | 10930 | 4120 |
| hru_outflow | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 8085 | 3960 |
| hru_streamflow_out | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 8085 | 3960 |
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
