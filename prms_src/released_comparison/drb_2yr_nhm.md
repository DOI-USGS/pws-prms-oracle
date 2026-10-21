# Released PRMS 5.2.1 vs the oracle: drb_2yr nhm

Platform macos-arm64, gfortran 15.3.0 (the lock's). Release source: https://water.usgs.gov/water-resources/software/PRMS/prms_5.2.1_linux.zip ``src/`` with the oracle's Makefile, makelist, makelist_double_precision, mmf/Makefile, prms/Makefile, mmf/defs.h, mmf/protos.h overlaid. Each comparison: new against ref, over every element of every variable both runs produced; max rel is over elements where ref is nonzero; the two counts also require an absolute difference above 0.0001, the control's csv resolution (nhruOut_format), so the release's output rounding does not count. Rows sorted by the rel > 1 % count.

## Q2: release single precision (as shipped) vs oracle double

ref `output_probe_release_single`, new `output_probe_oracle_double`: 18 of 112 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 332605 / 333336 | 6.977e+02 | 213.8 | 8.926e+00 | 25244 | 6572 |
| seg_outflow | 332605 / 333336 | 4.920e+02 | 153.5 | 8.409e+00 | 25230 | 6551 |
| seg_upstream_inflow | 249271 / 333336 | 4.920e+02 | 153.5 | 8.409e+00 | 22093 | 5432 |
| hru_outflow | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 9364 | 4144 |
| hru_streamflow_out | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 9364 | 4144 |
| gwres_stor | 559199 / 559215 | 4.492e-01 | 3.2302 | 4.999e-01 | 10681 | 4079 |
| hru_lateral_flow | 559042 / 559215 | 6.880e-01 | 0.0844 | 8.930e+00 | 6378 | 3996 |
| gwres_flow | 549700 / 559215 | 9.863e-03 | 0.0273 | 5.213e-01 | 5364 | 3656 |
| seg_lateral_inflow | 304096 / 333336 | 6.977e+02 | 213.8 | 8.926e+00 | 7163 | 2868 |
| seginc_gwflow | 301903 / 333336 | 7.542e+00 | 379.6 | 1.419e-01 | 7962 | 2859 |
| hru_storage | 559215 / 559215 | 1.536e+00 | 11.1224 | 1.677e-01 | 8958 | 2790 |
| gwres_in | 517806 / 559215 | 1.839e+03 | 7975.98 | 2.050e+02 | 5663 | 2620 |
| seg_gwflow | 301895 / 333336 | 9.891e-03 | 0.09468 | 1.417e-01 | 4681 | 2511 |
| slow_stor | 472694 / 559215 | 1.232e+00 | 4.6787 | 1.036e+02 | 4808 | 2500 |
| ssres_stor | 472694 / 559215 | 1.232e+00 | 4.6787 | 1.036e+02 | 4808 | 2500 |
| slow_flow | 475265 / 559215 | 2.730e-01 | 0.5836 | 4.947e+01 | 2898 | 2292 |
| ssres_flow | 475265 / 559215 | 2.730e-01 | 0.5836 | 4.947e+01 | 2898 | 2292 |
| recharge | 515593 / 559215 | 1.358e-01 | 0.0015 | 2.146e+02 | 3139 | 2188 |
| seginc_ssflow | 266621 / 333336 | 1.143e+02 | 206 | 8.013e+01 | 4045 | 2154 |
| ssr_to_gw | 466042 / 559215 | 5.999e-02 | 0.059 | 3.986e+02 | 2805 | 2017 |
| soil_moist_tot | 555691 / 559215 | 1.232e+00 | 7.661 | 1.886e+01 | 4454 | 1914 |
| seg_ssflow | 266621 / 333336 | 2.731e-01 | 0.6366 | 3.984e+01 | 2685 | 1750 |
| dprst_vol_open | 317796 / 559215 | 3.588e+03 | 509.447 | 3.698e+02 | 2069 | 1348 |
| dprst_vol_frac | 317742 / 559215 | 8.658e-01 | 0.1229 | 3.799e+02 | 1930 | 1330 |
| dprst_vol_open_frac | 317742 / 559215 | 8.658e-01 | 0.1229 | 3.799e+02 | 1930 | 1330 |
| dprst_stor_hru | 317742 / 559215 | 1.616e-01 | 0.0372 | 2.301e+02 | 1589 | 1244 |
| salb | 2050 / 559215 | 4.400e+01 | 0 | 2.222e-01 | 780 | 780 |
| pst | 86905 / 559215 | 9.316e+00 | 9.3164 | 4.121e+03 | 708 | 706 |
| albedo | 1501 / 559215 | 6.000e-01 | 0 | 1.000e+00 | 697 | 697 |
| pk_den | 86961 / 559215 | 6.114e-01 | 0 | 1.000e+00 | 695 | 691 |
| dprst_seep_hru | 317735 / 559215 | 8.572e-03 | 0.0012 | 2.401e+01 | 655 | 640 |
| seginc_sroff | 146185 / 333336 | 8.121e+02 | 0.04928 | 3.874e+04 | 751 | 601 |
| contrib_fraction | 208581 / 559215 | 3.451e-01 | 0 | 1.000e+00 | 625 | 581 |
| tcal | 94677 / 559215 | 5.648e+02 | 0 | 3.662e+00 | 536 | 536 |
| seg_sroff | 146185 / 333336 | 8.345e-01 | 1.451 | 3.873e+04 | 534 | 484 |
| cap_infil_tot | 267256 / 559215 | 8.348e-01 | 3.1881 | 2.662e+00 | 625 | 441 |
| infil | 267253 / 559215 | 8.348e-01 | 3.1881 | 2.664e+00 | 622 | 441 |
| soil_rechr | 524931 / 559215 | 1.880e-01 | 0.5728 | 1.000e+00 | 908 | 425 |
| sroff | 259220 / 559215 | 8.348e-01 | 0.8787 | 1.009e+02 | 436 | 416 |
| hru_sroffp | 237554 / 559215 | 8.348e-01 | 0.8787 | 1.000e+00 | 422 | 414 |
| cap_waterin | 267239 / 559215 | 1.635e-01 | 0.6539 | 1.595e+00 | 551 | 378 |
| iso | 378 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 378 | 378 |
| soil_moist | 531082 / 559215 | 3.881e-01 | 1.6238 | 4.978e-01 | 1176 | 371 |
| soil_lower_ratio | 386310 / 559215 | 5.402e-01 | 0.4598 | 1.175e+00 | 1304 | 359 |
| soil_lower | 500931 / 559215 | 3.253e-01 | 1.2569 | 1.177e+00 | 852 | 356 |
| snowmelt | 38308 / 559215 | 4.067e+00 | 4.0668 | 2.664e+00 | 308 | 308 |
| potet_rechr | 539746 / 559215 | 7.754e-02 | 0.0529 | 1.466e+00 | 355 | 220 |
| soil_to_ssr | 41780 / 559215 | 8.348e-01 | 3.1197 | 8.843e+00 | 174 | 141 |
| ssres_in | 41780 / 559215 | 8.348e-01 | 3.1197 | 8.843e+00 | 174 | 141 |
| potet_lower | 542668 / 559215 | 8.854e-02 | 0.0884 | 1.154e+00 | 255 | 95 |
| perv_actet | 531132 / 559215 | 8.854e-02 | 0.0884 | 1.154e+00 | 219 | 89 |
| hru_actet | 551963 / 559215 | 8.628e-02 | 0.0917 | 1.152e+00 | 190 | 81 |
| dprst_insroff_hru | 151180 / 559215 | 1.594e-01 | 0.0021 | 1.355e+02 | 75 | 73 |
| unused_potet | 514472 / 559215 | 8.630e-02 | 0.0908 | 1.382e+02 | 183 | 58 |
| soil_to_gw | 60705 / 559215 | 1.358e-01 | 0 | 1.272e+01 | 52 | 46 |
| hru_intcpstor | 305337 / 559215 | 3.700e-03 | 0.0037 | 1.000e+00 | 27 | 27 |
| intcp_stor | 301036 / 559215 | 1.880e-02 | 0.0188 | 1.000e+00 | 27 | 27 |
| dprst_evap_hru | 284546 / 559215 | 6.830e-03 | 0.0082 | 3.006e+00 | 21 | 21 |
| pk_ice | 86255 / 559215 | 2.898e-01 | 0.6644 | 8.956e-01 | 12 | 12 |
| pkwater_ante | 85848 / 559215 | 3.012e-01 | 0.6905 | 8.956e-01 | 11 | 11 |
| pkwater_equiv | 86256 / 559215 | 3.012e-01 | 0.6905 | 8.956e-01 | 11 | 11 |
| freeh2o | 31258 / 559215 | 1.139e-02 | 0.0261 | 8.955e-01 | 9 | 9 |
| imperv_evap | 139636 / 559215 | 2.309e-02 | 0.0007 | 3.299e+01 | 9 | 9 |
| pk_depth | 86276 / 559215 | 2.320e+00 | 7.3776 | 8.945e-01 | 9 | 9 |
| net_ppt | 274094 / 559215 | 3.719e-03 | 0.0337 | 4.338e-01 | 11 | 8 |
| net_rain | 259972 / 559215 | 3.719e-03 | 0.0337 | 4.998e-01 | 11 | 8 |
| hru_intcpevap | 111509 / 559215 | 3.700e-03 | 0.0037 | 1.000e+00 | 7 | 7 |
| imperv_stor | 89682 / 559215 | 2.310e-02 | 0.0269 | 1.000e+00 | 7 | 7 |
| intcp_evap | 110502 / 559215 | 9.700e-03 | 0.0097 | 1.000e+00 | 7 | 7 |
| dprst_area_open | 326819 / 559215 | 2.144e+02 | 0 | 1.000e+00 | 236 | 6 |
| pptmix_nopack | 13 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 6 | 6 |
| hru_impervevap | 242438 / 559215 | 3.281e-04 | 0.0023 | 5.000e-01 | 5 | 5 |
| dprst_sroff_hru | 5792 / 559215 | 4.821e-02 | 0.016 | 3.013e+00 | 4 | 4 |
| snowcov_area | 16184 / 559215 | 4.617e-01 | 0.9859 | 9.280e-01 | 4 | 4 |
| pk_def | 53589 / 559215 | 7.884e-02 | 3254.27 | 4.793e-01 | 3 | 3 |
| hru_sroffi | 156198 / 559215 | 2.818e-04 | 0.1622 | 1.000e+00 | 5 | 2 |
| pk_temp | 53539 / 559215 | 3.426e+02 | -168904 | 1.493e-01 | 5 | 1 |
| dprst_area_open_max | 337722 / 559215 | 8.714e-04 | 9889.52 | 7.289e-05 | 0 | 0 |
| hru_impervstor | 118639 / 559215 | 5.000e-05 | 0.0004 | 5.000e-01 | 0 | 0 |
| hru_ppt | 267029 / 559215 | 5.008e-05 | 1.1362 | 9.960e-03 | 0 | 0 |
| hru_rain | 254170 / 559215 | 5.008e-05 | 1.1362 | 4.945e-01 | 0 | 0 |
| hru_snow | 32574 / 559215 | 5.006e-05 | 0.5989 | 2.391e-01 | 0 | 0 |
| net_snow | 33149 / 559215 | 5.000e-05 | 0.0247 | 4.721e-01 | 0 | 0 |
| orad_hru | 559215 / 559215 | 6.640e-04 | 259.997 | 3.011e-06 | 0 | 0 |
| potet | 558422 / 559215 | 5.010e-05 | 0.0918 | 4.667e-01 | 0 | 0 |
| prmx | 18686 / 559215 | 5.017e-05 | 0.4161 | 4.265e-01 | 0 | 0 |
| snow_evap | 5614 / 559215 | 5.004e-05 | 0.0031 | 4.965e-01 | 0 | 0 |
| swrad | 559215 / 559215 | 6.610e-04 | 265.545 | 3.140e-06 | 0 | 0 |
| tavgc | 557399 / 559215 | 5.583e-05 | 28.8895 | 4.222e-01 | 0 | 0 |
| tavgf | 543008 / 559215 | 5.900e-05 | 76.1852 | 3.500e-02 | 0 | 0 |
| tmaxc | 553734 / 559215 | 5.556e-05 | 28.2785 | 2.306e-01 | 0 | 0 |
| tmaxf | 479912 / 559215 | 5.700e-05 | 87.2682 | 6.613e-03 | 0 | 0 |
| tminc | 555208 / 559215 | 5.389e-05 | 21.2557 | 2.222e-01 | 0 | 0 |
| tminf | 501793 / 559215 | 5.700e-05 | 67.2262 | 1.900e-01 | 0 | 0 |

### Where it starts: Q2: release single precision (as shipped) vs oracle double

75 of 765 HRUs diverge beyond 1 % (absolute differences under 0.0001 ignored); first day index min 13, median 94, max 507.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| snowcomp | 73 |
| srunoff | 1 |
| gwflow | 1 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 23 | 5493, 1979-03-17 |
| albedo (snowcomp), contrib_fraction (srunoff), pk_den (snowcomp), pst (snowcomp) | 6 | 5773, 1979-05-07 |
| tcal (snowcomp) | 5 | 5407, 1979-03-24 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_to_gw (soilzone), sroff (srunoff) | 2 | 5623, 1979-03-11 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), potet_rechr (soilzone), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff) | 2 | 5725, 1979-03-31 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 5844, 1979-03-31 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 5871, 1979-03-14 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_sroffp (srunoff), infil (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 6125, 1980-04-01 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 6269, 1979-04-26 |
| albedo (snowcomp), contrib_fraction (srunoff), pk_den (snowcomp), pst (snowcomp), tcal (snowcomp) | 2 | 6434, 1979-08-27 |
| dprst_vol_open (srunoff) | 1 | 5350, 1980-05-22 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5397, 1979-03-10 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 1 | 5399, 1979-03-14 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), soil_to_ssr (soilzone), sroff (srunoff), ssres_in (soilzone), tcal (snowcomp) | 1 | 5418, 1979-03-11 |
| freeh2o (snowcomp) | 1 | 5596, 1979-01-14 |

## Q1 code changes alone: release double vs oracle double

ref `output_probe_release_double`, new `output_probe_oracle_double`: 20 of 112 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| pst | 89469 / 559215 | 8.652e+00 | 8.6519 | 1.000e+00 | 3276 | 3276 |
| pk_den | 89525 / 559215 | 6.000e-01 | 0.6 | 1.000e+00 | 3260 | 3260 |
| albedo | 3252 / 559215 | 6.600e-01 | 0.66 | 1.000e+00 | 3250 | 3250 |
| dprst_vol_frac | 317726 / 559215 | 3.586e-02 | 0.0723 | 3.325e+01 | 599 | 338 |
| dprst_vol_open | 317726 / 559215 | 1.490e+02 | 843.334 | 3.099e+01 | 679 | 338 |
| dprst_vol_open_frac | 317726 / 559215 | 3.586e-02 | 0.0723 | 3.325e+01 | 599 | 338 |
| gwres_stor | 559199 / 559215 | 9.554e-02 | 3.6524 | 4.999e-01 | 963 | 338 |
| gwres_flow | 549700 / 559215 | 1.478e-03 | 0.0556 | 4.999e-01 | 354 | 298 |
| gwres_in | 517798 / 559215 | 1.839e+03 | 7975.98 | 8.257e-01 | 582 | 291 |
| hru_outflow | 559043 / 559215 | 7.688e+01 | 75.1607 | 2.007e+00 | 929 | 291 |
| hru_streamflow_out | 559043 / 559215 | 7.688e+01 | 75.1607 | 2.007e+00 | 929 | 291 |
| hru_lateral_flow | 559042 / 559215 | 9.534e-02 | 0.163 | 2.010e+00 | 478 | 270 |
| dprst_stor_hru | 317726 / 559215 | 5.621e-03 | 0.0317 | 1.615e+01 | 341 | 238 |
| seginc_gwflow | 301903 / 333336 | 1.654e+00 | 278.1 | 2.626e-02 | 566 | 168 |
| seg_lateral_inflow | 304096 / 333336 | 7.692e+01 | 744 | 5.765e-01 | 544 | 153 |
| hru_storage | 559215 / 559215 | 9.533e-02 | 6.7709 | 2.929e-02 | 628 | 131 |
| seg_inflow | 332605 / 333336 | 7.642e+01 | 3248 | 2.105e-01 | 716 | 78 |
| slow_stor | 472694 / 559215 | 6.731e-02 | 0.7588 | 5.000e-01 | 192 | 77 |
| ssres_stor | 472694 / 559215 | 6.731e-02 | 0.7588 | 5.000e-01 | 192 | 77 |
| seg_outflow | 332605 / 333336 | 6.127e+01 | 15960 | 1.870e-01 | 715 | 75 |
| slow_flow | 475265 / 559215 | 1.938e-02 | 0.0931 | 5.000e-01 | 110 | 71 |
| ssres_flow | 475265 / 559215 | 1.938e-02 | 0.0931 | 5.000e-01 | 110 | 71 |
| seg_gwflow | 301895 / 333336 | 1.492e-03 | 0.1188 | 1.258e-02 | 350 | 70 |
| seg_upstream_inflow | 249271 / 333336 | 6.127e+01 | 15960 | 7.876e-02 | 598 | 59 |
| soil_rechr | 524930 / 559215 | 6.703e-02 | 0.7475 | 5.000e-01 | 170 | 54 |
| seg_ssflow | 266621 / 333336 | 1.940e-02 | 0.1316 | 1.474e-01 | 104 | 50 |
| seginc_ssflow | 266621 / 333336 | 7.283e+00 | 39.48 | 1.845e-01 | 158 | 50 |
| soil_moist_tot | 555691 / 559215 | 6.732e-02 | 3.4982 | 4.997e-01 | 314 | 47 |
| soil_lower | 500931 / 559215 | 8.805e-02 | 1.4388 | 4.984e-01 | 180 | 41 |
| soil_lower_ratio | 385870 / 559215 | 3.792e-02 | 0.6193 | 4.813e-01 | 180 | 41 |
| ssr_to_gw | 466041 / 559215 | 3.603e-03 | 0.116 | 5.000e-01 | 46 | 39 |
| contrib_fraction | 208161 / 559215 | 3.348e-01 | 0 | 1.000e+00 | 87 | 38 |
| seginc_sroff | 146090 / 333336 | 7.931e+01 | 402.1 | 6.145e+02 | 100 | 37 |
| soil_moist | 531082 / 559215 | 6.702e-02 | 1.6986 | 4.978e-01 | 243 | 34 |
| sroff | 259003 / 559215 | 9.676e-02 | 0.1083 | 2.535e+01 | 47 | 31 |
| recharge | 515589 / 559215 | 9.703e-02 | 0.1175 | 8.258e-01 | 47 | 30 |
| seg_sroff | 146090 / 333336 | 9.676e-02 | 0.2898 | 1.035e+03 | 50 | 30 |
| potet_rechr | 539746 / 559215 | 7.237e-02 | 0.1335 | 5.421e-01 | 63 | 29 |
| hru_sroffp | 237200 / 559215 | 9.673e-02 | 0 | 1.000e+00 | 38 | 26 |
| snowmelt | 38028 / 559215 | 1.118e-01 | 0.1584 | 1.000e+00 | 25 | 25 |
| potet_lower | 542668 / 559215 | 6.826e-02 | 0.1355 | 5.144e-01 | 84 | 23 |
| cap_infil_tot | 267254 / 559215 | 9.698e-02 | 0.485 | 4.991e-01 | 45 | 21 |
| infil | 267251 / 559215 | 1.208e-01 | 0.6036 | 4.991e-01 | 48 | 21 |
| cap_waterin | 267237 / 559215 | 9.698e-02 | 0.485 | 4.991e-01 | 44 | 20 |
| hru_actet | 551963 / 559215 | 2.431e-02 | 0.0528 | 5.000e-01 | 65 | 20 |
| perv_actet | 531132 / 559215 | 2.495e-02 | 0.0485 | 5.144e-01 | 68 | 20 |
| unused_potet | 514472 / 559215 | 2.434e-02 | 0.0012 | 2.028e+01 | 60 | 15 |
| pk_ice | 86255 / 559215 | 3.630e-02 | 0.0831 | 5.725e-01 | 12 | 12 |
| dprst_seep_hru | 317726 / 559215 | 1.518e-04 | 0.0005 | 1.322e+00 | 11 | 11 |
| pkwater_ante | 85848 / 559215 | 3.663e-02 | 0.0839 | 4.993e-01 | 11 | 11 |
| pkwater_equiv | 86256 / 559215 | 3.663e-02 | 0.0839 | 4.993e-01 | 11 | 11 |
| tcal | 94169 / 559215 | 3.841e+02 | 384.134 | 3.870e+00 | 10 | 10 |
| imperv_stor | 89687 / 559215 | 2.310e-02 | 0.0269 | 8.587e-01 | 10 | 9 |
| soil_to_ssr | 41774 / 559215 | 8.735e-02 | 0.5358 | 1.000e+00 | 14 | 8 |
| ssres_in | 41774 / 559215 | 8.735e-02 | 0.5358 | 1.000e+00 | 14 | 8 |
| pk_def | 53589 / 559215 | 7.413e-02 | 2.0503 | 4.793e-01 | 8 | 7 |
| freeh2o | 31258 / 559215 | 5.671e-04 | 0.0061 | 5.427e-01 | 5 | 5 |
| soil_to_gw | 60703 / 559215 | 9.696e-02 | 0.1172 | 8.273e-01 | 7 | 5 |
| dprst_insroff_hru | 151141 / 559215 | 5.698e-03 | 0.0001 | 5.698e+01 | 4 | 3 |
| hru_sroffi | 156197 / 559215 | 1.828e-04 | 0.0043 | 1.519e+00 | 3 | 3 |
| pk_depth | 86276 / 559215 | 1.011e-01 | 0.4989 | 4.990e-01 | 7 | 3 |
| dprst_evap_hru | 284542 / 559215 | 3.790e-04 | 0.0002 | 3.166e+00 | 2 | 2 |
| hru_intcpevap | 111503 / 559215 | 3.700e-03 | 0.0037 | 1.000e+00 | 1 | 1 |
| hru_intcpstor | 305311 / 559215 | 3.700e-03 | 0.0037 | 1.000e+00 | 1 | 1 |
| intcp_evap | 110496 / 559215 | 9.700e-03 | 0.0097 | 1.000e+00 | 1 | 1 |
| intcp_stor | 301010 / 559215 | 9.700e-03 | 0.0097 | 1.000e+00 | 1 | 1 |
| net_ppt | 274094 / 559215 | 3.729e-03 | 0.0524 | 4.338e-01 | 1 | 1 |
| net_rain | 259972 / 559215 | 3.729e-03 | 0.0524 | 4.998e-01 | 1 | 1 |
| pk_temp | 53539 / 559215 | 1.649e+03 | -170895 | 9.583e-02 | 2 | 1 |
| snowcov_area | 16184 / 559215 | 3.701e-02 | 1 | 4.972e-01 | 1 | 1 |
| dprst_area_open | 326813 / 559215 | 2.968e+01 | 0 | 3.470e-03 | 7 | 0 |
| dprst_area_open_max | 337722 / 559215 | 4.989e-05 | 5.5606 | 7.289e-05 | 0 | 0 |
| dprst_sroff_hru | 5792 / 559215 | 4.999e-05 | 0.0001 | 4.999e-01 | 0 | 0 |
| hru_impervevap | 242438 / 559215 | 5.000e-05 | 0.0004 | 5.000e-01 | 0 | 0 |
| hru_impervstor | 118639 / 559215 | 5.000e-05 | 0.0004 | 5.000e-01 | 0 | 0 |
| hru_ppt | 267029 / 559215 | 5.000e-05 | 0.05 | 9.960e-03 | 0 | 0 |
| hru_rain | 254170 / 559215 | 5.000e-05 | 0.05 | 4.945e-01 | 0 | 0 |
| hru_snow | 32574 / 559215 | 5.000e-05 | 0.0352 | 2.391e-01 | 0 | 0 |
| imperv_evap | 139636 / 559215 | 4.533e-04 | 0 | 4.996e-01 | 0 | 0 |
| net_snow | 33149 / 559215 | 5.000e-05 | 0.0202 | 4.721e-01 | 0 | 0 |
| orad_hru | 559215 / 559215 | 5.000e-05 | 563.778 | 8.449e-07 | 0 | 0 |
| potet | 558422 / 559215 | 5.000e-05 | 0.255 | 4.667e-01 | 0 | 0 |
| pptmix_nopack | 19 / 559215 | 1.000e+00 | 0 | 0.000e+00 | 0 | 0 |
| prmx | 18686 / 559215 | 5.000e-05 | 0.2764 | 4.265e-01 | 0 | 0 |
| snow_evap | 5614 / 559215 | 4.999e-05 | 0.0022 | 4.965e-01 | 0 | 0 |
| swrad | 559215 / 559215 | 5.000e-05 | 128.702 | 3.140e-06 | 0 | 0 |
| tavgc | 557399 / 559215 | 5.000e-05 | 16.7675 | 4.222e-01 | 0 | 0 |
| tavgf | 543008 / 559215 | 5.000e-05 | 45.5382 | 3.500e-02 | 0 | 0 |
| tmaxc | 553734 / 559215 | 5.000e-05 | 16.0389 | 2.306e-01 | 0 | 0 |
| tmaxf | 479912 / 559215 | 5.000e-05 | 62.5183 | 6.613e-03 | 0 | 0 |
| tminc | 555208 / 559215 | 5.000e-05 | -17.83 | 2.222e-01 | 0 | 0 |
| tminf | 501793 / 559215 | 5.000e-05 | 46.0228 | 1.900e-01 | 0 | 0 |

### Where it starts: Q1 code changes alone: release double vs oracle double

31 of 765 HRUs diverge beyond 1 % (absolute differences under 0.0001 ignored); first day index min 13, median 126, max 235.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| snowcomp | 31 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 13 | 5763, 1979-03-21 |
| tcal (snowcomp) | 2 | 5725, 1979-04-25 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff) | 2 | 6240, 1979-04-25 |
| albedo (snowcomp), contrib_fraction (srunoff), pk_den (snowcomp), pst (snowcomp) | 2 | 6310, 1979-06-02 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 6399, 1979-06-30 |
| pk_temp (snowcomp) | 1 | 5509, 1979-03-16 |
| freeh2o (snowcomp) | 1 | 5596, 1979-01-14 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5750, 1979-04-27 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_to_gw (soilzone), sroff (srunoff) | 1 | 5757, 1979-04-27 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 1 | 5813, 1979-04-27 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), slow_flow (soilzone), slow_stor (soilzone), soil_to_gw (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssres_flow (soilzone), ssres_in (soilzone), ssres_stor (soilzone) | 1 | 5920, 1979-04-27 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), potet_rechr (soilzone), pst (snowcomp), sroff (srunoff) | 1 | 6425, 1979-07-24 |
| albedo (snowcomp), cap_infil_tot (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_in (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), slow_flow (soilzone), slow_stor (soilzone), soil_moist_tot (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssr_to_gw (soilzone), ssres_flow (soilzone), ssres_in (soilzone), ssres_stor (soilzone) | 1 | 6430, 1979-07-26 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 1 | 6499, 1979-06-01 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 1 | 7033, 1979-05-04 |

## Q8: precision alone, oracle single vs oracle double (same G0 output)

ref `output_probe_oracle_single`, new `output_probe_oracle_double`: 18 of 112 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 332605 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 25180 | 6568 |
| seg_outflow | 332605 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 25157 | 6546 |
| seg_upstream_inflow | 249271 / 333336 | 4.920e+02 | 153.486 | 8.407e+00 | 21981 | 5431 |
| hru_outflow | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 9316 | 4140 |
| hru_streamflow_out | 559043 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 9316 | 4140 |
| gwres_stor | 559188 / 559215 | 4.492e-01 | 3.23024 | 4.569e-01 | 10705 | 4079 |
| hru_lateral_flow | 559043 / 559215 | 6.880e-01 | 0.0843662 | 8.925e+00 | 6215 | 3907 |
| gwres_flow | 549694 / 559215 | 9.892e-03 | 0.0272707 | 4.569e-01 | 5183 | 3494 |
| seg_lateral_inflow | 304096 / 333336 | 6.977e+02 | 213.776 | 8.925e+00 | 7139 | 2862 |
| seginc_gwflow | 301903 / 333336 | 7.539e+00 | 379.603 | 1.416e-01 | 7987 | 2856 |
| hru_storage | 559215 / 559215 | 1.536e+00 | 11.1224 | 1.676e-01 | 8965 | 2791 |
| gwres_in | 520945 / 559215 | 1.839e+03 | 7975.98 | 2.050e+02 | 5648 | 2618 |
| seg_gwflow | 301901 / 333336 | 9.892e-03 | 0.0946795 | 1.416e-01 | 4744 | 2505 |
| slow_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4768 | 2498 |
| ssres_stor | 472694 / 559215 | 1.232e+00 | 4.67869 | 1.003e+02 | 4768 | 2498 |
| slow_flow | 475265 / 559215 | 2.730e-01 | 0.583602 | 1.672e+03 | 2880 | 2269 |
| ssres_flow | 475265 / 559215 | 2.730e-01 | 0.583602 | 1.672e+03 | 2880 | 2269 |
| seginc_ssflow | 266621 / 333336 | 1.143e+02 | 206.05 | 8.012e+01 | 3964 | 2154 |
| recharge | 512307 / 559215 | 1.358e-01 | 0.00151885 | 2.050e+02 | 3100 | 2153 |
| ssr_to_gw | 449272 / 559215 | 5.999e-02 | 0.0589997 | 3.062e+02 | 2756 | 1980 |
| soil_moist_tot | 555691 / 559215 | 1.232e+00 | 7.66099 | 2.033e+01 | 4448 | 1911 |
| seg_ssflow | 266621 / 333336 | 2.730e-01 | 0.63656 | 3.983e+01 | 2662 | 1746 |
| dprst_vol_open | 337722 / 559215 | 3.588e+03 | 509.447 | 9.509e+10 | 2105 | 1384 |
| dprst_vol_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 1953 | 1353 |
| dprst_vol_open_frac | 337721 / 559215 | 8.657e-01 | 0.122923 | 9.509e+10 | 1953 | 1353 |
| dprst_stor_hru | 337722 / 559215 | 1.616e-01 | 0.037181 | 9.509e+10 | 1609 | 1273 |
| salb | 2050 / 559215 | 4.400e+01 | 0 | 2.222e-01 | 780 | 780 |
| dprst_seep_hru | 327743 / 559215 | 8.581e-03 | 0.00119041 | 9.509e+10 | 662 | 645 |
| seginc_sroff | 146185 / 333336 | 8.121e+02 | 0.0492761 | 3.873e+04 | 755 | 623 |
| contrib_fraction | 236282 / 559215 | 3.451e-01 | 0 | 1.000e+00 | 620 | 580 |
| seg_sroff | 146181 / 333336 | 8.348e-01 | 1.45129 | 3.873e+04 | 542 | 493 |
| tcal | 94630 / 559215 | 5.648e+02 | 0 | 3.662e+00 | 489 | 489 |
| pst | 86718 / 559215 | 9.316e+00 | 9.3164 | 4.182e+03 | 490 | 488 |
| albedo | 79025 / 559215 | 6.000e-01 | 0 | 1.000e+00 | 481 | 481 |
| pk_den | 86746 / 559215 | 6.114e-01 | 0 | 1.000e+00 | 477 | 474 |
| sroff | 259260 / 559215 | 8.348e-01 | 0.87873 | 3.873e+04 | 476 | 459 |
| cap_infil_tot | 267245 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 607 | 437 |
| infil | 267087 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 607 | 437 |
| soil_rechr | 524931 / 559215 | 1.880e-01 | 0.57277 | 1.000e+00 | 899 | 425 |
| hru_sroffp | 237603 / 559215 | 8.348e-01 | 0.87873 | 1.000e+00 | 423 | 416 |
| iso | 378 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 378 | 378 |
| cap_waterin | 267250 / 559215 | 1.635e-01 | 0.653908 | 1.593e+00 | 539 | 374 |
| soil_moist | 531117 / 559215 | 3.880e-01 | 1.75427 | 2.390e-01 | 1176 | 369 |
| soil_lower_ratio | 428429 / 559215 | 5.402e-01 | 0.459838 | 1.175e+00 | 1305 | 360 |
| soil_lower | 500768 / 559215 | 3.253e-01 | 1.25688 | 1.175e+00 | 853 | 356 |
| snowmelt | 38289 / 559215 | 4.067e+00 | 4.06683 | 2.665e+00 | 277 | 277 |
| potet_rechr | 539665 / 559215 | 7.757e-02 | 0.0528686 | 1.467e+00 | 349 | 217 |
| soil_to_ssr | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 167 | 142 |
| ssres_in | 41777 / 559215 | 8.348e-01 | 3.11966 | 8.845e+00 | 167 | 142 |
| potet_lower | 542671 / 559215 | 8.852e-02 | 0.0884234 | 1.155e+00 | 245 | 93 |
| perv_actet | 541898 / 559215 | 8.852e-02 | 0.0884234 | 1.155e+00 | 213 | 86 |
| dprst_insroff_hru | 151215 / 559215 | 1.594e-01 | 0.00206545 | 1.314e+02 | 83 | 82 |
| hru_actet | 552301 / 559215 | 8.627e-02 | 0.0917134 | 1.155e+00 | 184 | 82 |
| unused_potet | 514734 / 559215 | 8.627e-02 | 0.0907672 | 1.479e+02 | 181 | 58 |
| soil_to_gw | 59929 / 559215 | 1.358e-01 | 0 | 1.242e+01 | 49 | 47 |
| hru_intcpstor | 304246 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 27 | 27 |
| intcp_stor | 292039 / 559215 | 1.877e-02 | 0.018773 | 1.000e+00 | 27 | 27 |
| dprst_evap_hru | 284548 / 559215 | 6.808e-03 | 0.00817781 | 8.134e+01 | 22 | 22 |
| imperv_evap | 242266 / 559215 | 2.309e-02 | 0.000703165 | 3.284e+01 | 9 | 9 |
| pk_ice | 86733 / 559215 | 2.898e-01 | 0.664387 | 1.606e+02 | 9 | 9 |
| pkwater_ante | 86326 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 9 | 9 |
| pkwater_equiv | 86734 / 559215 | 3.012e-01 | 0.690474 | 1.000e+00 | 9 | 9 |
| net_ppt | 277310 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 11 | 8 |
| net_rain | 262728 / 559215 | 3.689e-03 | 0.102477 | 2.456e-01 | 11 | 8 |
| pk_depth | 86746 / 559215 | 2.320e+00 | 7.37762 | 1.000e+00 | 8 | 8 |
| freeh2o | 31729 / 559215 | 1.138e-02 | 0.0260872 | 1.606e+02 | 7 | 7 |
| hru_intcpevap | 111228 / 559215 | 3.689e-03 | 0.00368922 | 1.000e+00 | 7 | 7 |
| intcp_evap | 108207 / 559215 | 9.726e-03 | 0.009726 | 1.000e+00 | 7 | 7 |
| dprst_area_open | 326819 / 559215 | 2.144e+02 | 0 | 1.000e+00 | 236 | 6 |
| hru_impervevap | 238502 / 559215 | 2.952e-04 | 0.00233291 | 3.284e+01 | 6 | 6 |
| pptmix_nopack | 12 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 6 | 6 |
| imperv_stor | 118728 / 559215 | 2.309e-02 | 0.0492968 | 1.000e+00 | 5 | 5 |
| dprst_sroff_hru | 5792 / 559215 | 4.823e-02 | 0.0159799 | 3.018e+00 | 4 | 4 |
| snowcov_area | 16654 / 559215 | 4.618e-01 | 0.985937 | 1.000e+00 | 4 | 4 |
| hru_sroffi | 156271 / 559215 | 2.952e-04 | 0.162213 | 2.665e+00 | 5 | 2 |
| pk_def | 53589 / 559215 | 7.881e-02 | 3254.27 | 7.596e-01 | 2 | 2 |
| pk_temp | 53571 / 559215 | 3.426e+02 | -168904 | 1.506e-01 | 7 | 1 |
| dprst_area_open_max | 337722 / 559215 | 8.414e-04 | 9889.52 | 1.156e-07 | 0 | 0 |
| hru_impervstor | 117748 / 559215 | 1.381e-05 | 2.94795e-05 | 1.000e+00 | 0 | 0 |
| hru_ppt | 273776 / 559215 | 3.200e-07 | 2.89315 | 1.581e-07 | 0 | 0 |
| hru_rain | 259687 / 559215 | 1.149e-06 | 0.195294 | 1.356e-03 | 0 | 0 |
| hru_snow | 33206 / 559215 | 1.125e-06 | 0.265128 | 1.990e-04 | 0 | 0 |
| net_snow | 33411 / 559215 | 1.140e-06 | 0.268256 | 3.978e-05 | 0 | 0 |
| orad_hru | 559215 / 559215 | 6.430e-04 | 259.997 | 2.949e-06 | 0 | 0 |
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

### Where it starts: Q8: precision alone, oracle single vs oracle double (same G0 output)

73 of 765 HRUs diverge beyond 1 % (absolute differences under 0.0001 ignored); first day index min 34, median 94, max 466.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| snowcomp | 71 |
| srunoff | 1 |
| gwflow | 1 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 23 | 5493, 1979-03-17 |
| albedo (snowcomp), contrib_fraction (srunoff), pk_den (snowcomp), pst (snowcomp) | 6 | 5773, 1979-05-07 |
| tcal (snowcomp) | 5 | 5407, 1979-03-24 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 3 | 5399, 1979-03-14 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_to_gw (soilzone), sroff (srunoff) | 2 | 5623, 1979-03-11 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), potet_rechr (soilzone), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff) | 2 | 5725, 1979-03-31 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_sroffp (srunoff), infil (srunoff), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 6125, 1980-04-01 |
| albedo (snowcomp), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), pk_den (snowcomp), pst (snowcomp), sroff (srunoff) | 2 | 6269, 1979-04-26 |
| albedo (snowcomp), contrib_fraction (srunoff), pk_den (snowcomp), pst (snowcomp), tcal (snowcomp) | 2 | 6434, 1979-08-27 |
| dprst_vol_open (srunoff) | 1 | 5350, 1979-08-08 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5397, 1979-03-10 |
| albedo (snowcomp), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), hru_sroffp (srunoff), pk_den (snowcomp), pst (snowcomp), slow_flow (soilzone), soil_to_ssr (soilzone), sroff (srunoff), ssres_flow (soilzone), ssres_in (soilzone), tcal (snowcomp) | 1 | 5418, 1979-03-11 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), dprst_insroff_hru (srunoff), dprst_seep_hru (srunoff), dprst_stor_hru (srunoff), dprst_vol_frac (srunoff), dprst_vol_open (srunoff), dprst_vol_open_frac (srunoff), gwres_in (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_moist (soilzone), soil_moist_tot (soilzone), soil_rechr (soilzone), sroff (srunoff) | 1 | 5629, 1979-03-10 |
| gwres_in (gwflow) | 1 | 5674, 1979-07-30 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), soil_rechr (soilzone), sroff (srunoff), tcal (snowcomp) | 1 | 5769, 1979-03-25 |

## release single vs release double (through the release's formats)

ref `output_probe_release_single`, new `output_probe_release_double`: 19 of 112 variables identical.

| variable | differing / compared | max abs | ref there | max rel | rel > 0.1 % | rel > 1 % |
|---|---|---|---|---|---|---|
| seg_inflow | 53951 / 333336 | 6.977e+02 | 213.8 | 8.926e+00 | 25024 | 6574 |
| seg_outflow | 53940 / 333336 | 4.920e+02 | 153.5 | 8.407e+00 | 24967 | 6557 |
| seg_upstream_inflow | 48373 / 333336 | 4.920e+02 | 153.5 | 8.407e+00 | 21875 | 5434 |
| hru_outflow | 64821 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 9603 | 4159 |
| hru_streamflow_out | 64870 / 559215 | 6.977e+02 | 213.776 | 8.925e+00 | 9603 | 4159 |
| gwres_stor | 24154 / 559215 | 4.492e-01 | 3.2302 | 4.573e-01 | 10901 | 4125 |
| hru_lateral_flow | 9020 / 559215 | 6.880e-01 | 0.0844 | 8.930e+00 | 6846 | 4096 |
| gwres_flow | 7900 / 559215 | 9.900e-03 | 0.0273 | 1.000e+00 | 5836 | 3950 |
| seginc_gwflow | 12324 / 333336 | 7.500e+00 | 379.6 | 1.416e-01 | 8144 | 3054 |
| seg_lateral_inflow | 11669 / 333336 | 6.977e+02 | 213.8 | 8.926e+00 | 7331 | 2980 |
| hru_storage | 29308 / 559215 | 1.536e+00 | 11.1224 | 1.966e-01 | 8949 | 2842 |
| gwres_in | 164844 / 559215 | 1.795e+03 | 7744.97 | 2.050e+02 | 5807 | 2630 |
| seg_gwflow | 12479 / 333336 | 9.920e-03 | 0.09468 | 1.417e-01 | 4707 | 2556 |
| slow_stor | 9811 / 559215 | 1.232e+00 | 4.6787 | 1.036e+02 | 4855 | 2479 |
| ssres_stor | 9811 / 559215 | 1.232e+00 | 4.6787 | 1.036e+02 | 4855 | 2479 |
| slow_flow | 3806 / 559215 | 2.722e-01 | 0.5836 | 4.950e+01 | 3045 | 2399 |
| ssres_flow | 3806 / 559215 | 2.722e-01 | 0.5836 | 4.950e+01 | 3045 | 2399 |
| recharge | 4185 / 559215 | 1.358e-01 | 0.0015 | 2.150e+02 | 3308 | 2274 |
| seginc_ssflow | 9159 / 333336 | 1.143e+02 | 206 | 8.013e+01 | 4027 | 2145 |
| ssr_to_gw | 3587 / 559215 | 6.000e-02 | 0.059 | 3.990e+02 | 2951 | 2110 |
| soil_moist_tot | 11535 / 559215 | 1.231e+00 | 7.661 | 1.900e+01 | 4413 | 1889 |
| seg_ssflow | 9234 / 333336 | 2.723e-01 | 0.6366 | 3.984e+01 | 2647 | 1718 |
| dprst_vol_open | 176415 / 559215 | 3.588e+03 | 509.447 | 3.698e+02 | 2210 | 1347 |
| dprst_vol_frac | 3036 / 559215 | 8.658e-01 | 0.1229 | 3.800e+02 | 2101 | 1331 |
| dprst_vol_open_frac | 3036 / 559215 | 8.658e-01 | 0.1229 | 3.800e+02 | 2101 | 1331 |
| dprst_stor_hru | 2376 / 559215 | 1.616e-01 | 0.0372 | 2.300e+02 | 1556 | 1201 |
| salb | 2050 / 559215 | 4.400e+01 | 0 | 2.222e-01 | 780 | 780 |
| dprst_seep_hru | 948 / 559215 | 8.600e-03 | 0.0012 | 2.400e+01 | 645 | 614 |
| seginc_sroff | 1315 / 333336 | 8.122e+02 | 0.04928 | 3.874e+04 | 736 | 613 |
| contrib_fraction | 1013 / 559215 | 3.451e-01 | 0 | 1.000e+00 | 667 | 600 |
| tcal | 19538 / 559215 | 5.648e+02 | 0 | 3.662e+00 | 542 | 535 |
| seg_sroff | 1335 / 333336 | 8.345e-01 | 1.451 | 3.873e+04 | 535 | 486 |
| soil_rechr | 1828 / 559215 | 2.074e-01 | 0.5401 | 1.000e+00 | 934 | 468 |
| cap_infil_tot | 850 / 559215 | 8.348e-01 | 3.1881 | 2.662e+00 | 662 | 455 |
| infil | 852 / 559215 | 8.348e-01 | 3.1881 | 2.665e+00 | 650 | 455 |
| sroff | 757 / 559215 | 8.348e-01 | 0.8787 | 1.010e+02 | 466 | 438 |
| hru_sroffp | 736 / 559215 | 8.348e-01 | 0.8787 | 1.000e+00 | 449 | 435 |
| cap_waterin | 790 / 559215 | 1.635e-01 | 0.6539 | 1.596e+00 | 594 | 392 |
| iso | 378 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 378 | 378 |
| soil_moist | 3078 / 559215 | 4.551e-01 | 1.6238 | 3.333e-01 | 1201 | 356 |
| soil_lower_ratio | 2318 / 559215 | 5.402e-01 | 0.4598 | 1.175e+00 | 1307 | 333 |
| intcp_stor | 1435 / 559215 | 1.880e-02 | 0.0188 | 1.000e+00 | 977 | 332 |
| soil_lower | 2321 / 559215 | 3.253e-01 | 1.2569 | 1.176e+00 | 932 | 332 |
| snowmelt | 795 / 559215 | 4.067e+00 | 4.0668 | 3.131e+00 | 322 | 315 |
| potet_rechr | 502 / 559215 | 7.860e-02 | 0.0549 | 1.465e+00 | 375 | 237 |
| pst | 3893 / 559215 | 9.316e+00 | 9.3164 | 4.121e+03 | 181 | 178 |
| albedo | 3649 / 559215 | 6.600e-01 | 0 | 1.000e+00 | 147 | 147 |
| pk_den | 3887 / 559215 | 6.114e-01 | 0 | 1.000e+00 | 151 | 147 |
| soil_to_ssr | 281 / 559215 | 8.348e-01 | 3.1197 | 8.842e+00 | 188 | 146 |
| ssres_in | 281 / 559215 | 8.348e-01 | 3.1197 | 8.842e+00 | 188 | 146 |
| intcp_evap | 353 / 559215 | 9.700e-03 | 0.0097 | 1.000e+00 | 236 | 109 |
| potet_lower | 360 / 559215 | 8.850e-02 | 0.0884 | 1.205e+00 | 275 | 80 |
| perv_actet | 312 / 559215 | 8.850e-02 | 0.0884 | 1.205e+00 | 237 | 77 |
| dprst_insroff_hru | 201 / 559215 | 1.594e-01 | 0.0021 | 1.355e+02 | 75 | 72 |
| hru_actet | 268 / 559215 | 8.630e-02 | 0.0917 | 1.154e+00 | 189 | 72 |
| unused_potet | 266 / 559215 | 8.630e-02 | 0.0908 | 1.383e+02 | 203 | 58 |
| soil_to_gw | 383 / 559215 | 1.358e-01 | 0 | 1.275e+01 | 149 | 52 |
| hru_intcpstor | 26 / 559215 | 3.700e-03 | 0.0037 | 1.000e+00 | 26 | 26 |
| dprst_evap_hru | 53 / 559215 | 6.800e-03 | 0.0082 | 3.000e+00 | 25 | 24 |
| pk_ice | 273 / 559215 | 2.898e-01 | 0.6644 | 1.000e+00 | 30 | 21 |
| pptmix_nopack | 22 / 559215 | 1.000e+00 | 1 | 1.000e+00 | 20 | 20 |
| pkwater_ante | 223 / 559215 | 3.012e-01 | 0.6905 | 8.957e-01 | 23 | 18 |
| pkwater_equiv | 223 / 559215 | 3.012e-01 | 0.6905 | 8.957e-01 | 23 | 18 |
| imperv_stor | 19 / 559215 | 2.310e-02 | 0.0493 | 1.000e+00 | 17 | 15 |
| pk_depth | 768 / 559215 | 2.320e+00 | 7.3776 | 8.945e-01 | 25 | 11 |
| freeh2o | 15 / 559215 | 1.140e-02 | 0.0261 | 1.000e+00 | 12 | 10 |
| imperv_evap | 28 / 559215 | 2.310e-02 | 0.0007 | 3.300e+01 | 17 | 10 |
| net_ppt | 89 / 559215 | 3.700e-03 | 0.1025 | 2.467e-01 | 24 | 9 |
| net_rain | 88 / 559215 | 3.700e-03 | 0.1025 | 2.467e-01 | 25 | 9 |
| pk_def | 1338 / 559215 | 7.880e-02 | 3254.27 | 4.000e-01 | 17 | 8 |
| dprst_area_open | 36703 / 559215 | 2.144e+02 | 0 | 1.000e+00 | 239 | 6 |
| hru_impervevap | 6 / 559215 | 3.000e-04 | 0.0023 | 3.333e-01 | 6 | 6 |
| hru_intcpevap | 7 / 559215 | 3.700e-03 | 0.0037 | 1.000e+00 | 6 | 6 |
| snowcov_area | 53 / 559215 | 4.617e-01 | 0.9859 | 9.278e-01 | 7 | 5 |
| dprst_sroff_hru | 8 / 559215 | 4.820e-02 | 0.016 | 3.012e+00 | 4 | 4 |
| hru_sroffi | 20 / 559215 | 3.000e-04 | 0.1622 | 1.000e+00 | 7 | 4 |
| pk_temp | 706 / 559215 | 1.991e+03 | -168904 | 1.488e-01 | 11 | 3 |
| hru_ppt | 106 / 559215 | 1.000e-04 | 0.6014 | 1.818e-02 | 27 | 2 |
| hru_rain | 97 / 559215 | 1.000e-04 | 0.6014 | 1.818e-02 | 24 | 2 |
| tmaxc | 7078 / 559215 | 1.000e-04 | 17.2812 | 1.667e-01 | 9 | 2 |
| tavgc | 5760 / 559215 | 1.000e-04 | -18.3194 | 5.263e-02 | 11 | 1 |
| tminc | 5884 / 559215 | 1.000e-04 | -20.4778 | 4.348e-02 | 20 | 1 |
| dprst_area_open_max | 36550 / 559215 | 9.000e-04 | 9889.52 | 2.139e-05 | 0 | 0 |
| hru_snow | 5 / 559215 | 1.000e-04 | 0.0351 | 2.849e-03 | 1 | 0 |
| net_snow | 3 / 559215 | 1.000e-04 | 0.0201 | 4.975e-03 | 0 | 0 |
| orad_hru | 157434 / 559215 | 7.000e-04 | 259.997 | 3.265e-06 | 0 | 0 |
| potet | 63 / 559215 | 1.000e-04 | 0.1463 | 7.194e-03 | 14 | 0 |
| prmx | 10 / 559215 | 1.000e-04 | 0.3183 | 5.988e-03 | 1 | 0 |
| snow_evap | 1 / 559215 | 1.000e-04 | 0.0031 | 3.226e-02 | 0 | 0 |
| swrad | 163236 / 559215 | 7.000e-04 | 236.413 | 4.731e-06 | 0 | 0 |
| tavgf | 9576 / 559215 | 1.000e-04 | 51.4291 | 4.005e-04 | 0 | 0 |
| tmaxf | 15064 / 559215 | 1.000e-04 | 62.5182 | 1.527e-05 | 0 | 0 |
| tminf | 10497 / 559215 | 1.000e-04 | 46.0229 | 1.577e-03 | 3 | 0 |

### Where it starts: release single vs release double (through the release's formats)

131 of 765 HRUs diverge beyond 1 % (absolute differences under 0.0001 ignored); first day index min 0, median 126, max 729.

First module to jump (PRMS run order), HRUs:

| module | HRUs |
|---|---|
| precip | 1 |
| temp | 4 |
| intcp | 1 |
| snowcomp | 73 |
| srunoff | 5 |
| soilzone | 43 |
| gwflow | 4 |

Variables jumping together on an HRU's first day (top 15), with one example HRU and date:

| variables (module) | HRUs | example nhm_id, date |
|---|---|---|
| albedo (snowcomp), pk_den (snowcomp), pst (snowcomp) | 16 | 5493, 1979-03-17 |
| slow_flow (soilzone), ssres_flow (soilzone) | 14 | 5335, 1979-04-03 |
| tcal (snowcomp) | 8 | 5407, 1979-03-24 |
| ssr_to_gw (soilzone) | 7 | 5347, 1980-01-17 |
| unused_potet (soilzone) | 6 | 5410, 1979-01-03 |
| albedo (snowcomp), contrib_fraction (srunoff), pk_den (snowcomp), pst (snowcomp) | 6 | 5773, 1979-05-07 |
| recharge (soilzone) | 4 | 5697, 1980-02-02 |
| slow_stor (soilzone), ssres_stor (soilzone) | 3 | 5377, 1979-10-15 |
| recharge (soilzone), ssr_to_gw (soilzone) | 3 | 5605, 1979-02-21 |
| pk_ice (snowcomp) | 3 | 7117, 1979-01-31 |
| tmaxc (temp) | 2 | 5308, 1980-01-30 |
| pk_temp (snowcomp) | 2 | 5509, 1979-03-16 |
| gwres_in (gwflow) | 2 | 5523, 1979-03-19 |
| soil_to_ssr (soilzone), ssres_in (soilzone) | 2 | 5591, 1980-11-18 |
| albedo (snowcomp), cap_infil_tot (soilzone), cap_waterin (soilzone), contrib_fraction (srunoff), gwres_flow (gwflow), gwres_in (gwflow), gwres_stor (gwflow), hru_lateral_flow (gwflow), hru_outflow (routing), hru_sroffp (srunoff), hru_storage (basin), hru_streamflow_out (gwflow), infil (srunoff), pk_den (snowcomp), pst (snowcomp), recharge (soilzone), soil_to_gw (soilzone), sroff (srunoff) | 2 | 5623, 1979-03-11 |
