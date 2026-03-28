# RSFQlib Voxelization Report (implementation2)

**Author:** MiniMax Agent  
**Date:** 2026-03-27  
**Source:** sunmagnetics/RSFQlib v3p0  
**Implementation:** gdsfactory-based voxelization

## Executive Summary

This report presents the results of non-uniform voxelization testing on 34 RSFQ (Rapid Single Flux Quantum) cell library GDS files from the RSFQlib repository.

## Technology Details

### Process: MIT 13-Layer Nb Process

| Layer | Material | Z-min (μm) | Thickness (μm) |
|-------|----------|------------|----------------|
| M0 | Nb | 0.0 | 0.2 |
| M1 | Nb | 0.5 | 0.2 |
| M2 | Nb | 1.0 | 0.2 |
| M3 | Nb | 1.5 | 0.3 |
| R5 | Mn | 2.0 | 0.05 |
| M5 | Nb | 2.2 | 0.4 |
| J5 | JJ | 2.65 | 0.1 |
| M6 | Nb | 2.8 | 0.5 |
| M7 | SiO2 | 3.3 | 0.5 |

## Results by Component

| Component | Voxels (X×Y×Z) | Total Voxels | Filled Voxels | Time | Material Volumes |
|------------|-----------------|--------------|---------------|------|-------------------|
| mitll_ALWAYS0T_ASYNC | 53×145×18 | 138,330 | 14,021 | 0.032s | nb_m0_ground: 41.235, nb_m1: 0.423, nb_m2: 5.400, nb_m3_ground: 5.400, mn_r5_resistor: 2.580, nb_m5: 78.129, jj_j5_junction: 5.880, nb_m6: 2.450, sio2_m7_passivation: 279.475 |
| mitll_ALWAYS0T_ASYNC_NOA | 58×157×18 | 163,908 | 16,815 | 0.024s | nb_m0_ground: 31.555, nb_m1: 0.205, nb_m2: 3.960, nb_m3_ground: 3.960, mn_r5_resistor: 1.290, nb_m5: 86.665, jj_j5_junction: 8.232, nb_m6: 2.695, sio2_m7_passivation: 279.475 |
| mitll_ALWAYS0T_SYNC | 44×144×18 | 114,048 | 10,918 | 0.023s | nb_m0_ground: 50.915, nb_m1: 0.628, nb_m2: 6.840, nb_m3_ground: 6.840, mn_r5_resistor: 3.870, nb_m5: 69.412, jj_j5_junction: 3.528, nb_m6: 2.205, sio2_m7_passivation: 279.475 |
| mitll_ALWAYS0T_SYNC_NOA | 53×145×18 | 138,330 | 14,021 | 0.023s | nb_m0_ground: 41.235, nb_m1: 0.423, nb_m2: 5.400, nb_m3_ground: 5.400, mn_r5_resistor: 2.580, nb_m5: 78.129, jj_j5_junction: 5.880, nb_m6: 2.450, sio2_m7_passivation: 279.475 |
| mitll_ALWAYS0_ASYNC | 186×222×18 | 743,256 | 145,150 | 0.065s | nb_m0_ground: 554.550, nb_m1: 0.666, nb_m2: 6.480, nb_m3_ground: 6.480, mn_r5_resistor: 8.618, nb_m5: 183.258, jj_j5_junction: 17.346, nb_m6: 6.345, sio2_m7_passivation: 558.950 |
| mitll_ALWAYS0_ASYNC_NOA | 74×143×18 | 190,476 | 34,012 | 0.026s | nb_m0_ground: 275.075, nb_m1: 0.312, nb_m2: 3.960, nb_m3_ground: 3.960, mn_r5_resistor: 4.309, nb_m5: 57.850, jj_j5_junction: 3.798, nb_m6: 2.805, sio2_m7_passivation: 279.475 |
| mitll_ALWAYS0_SYNC | 204×265×18 | 973,080 | 192,231 | 0.064s | nb_m0_ground: 550.150, nb_m1: 0.993, nb_m2: 7.920, nb_m3_ground: 7.920, mn_r5_resistor: 12.926, nb_m5: 142.508, jj_j5_junction: 8.206, nb_m6: 7.435, sio2_m7_passivation: 558.950 |
| mitll_ALWAYS0_SYNC_NOA | 186×222×18 | 743,256 | 145,150 | 0.054s | nb_m0_ground: 554.550, nb_m1: 0.666, nb_m2: 6.480, nb_m3_ground: 6.480, mn_r5_resistor: 8.618, nb_m5: 183.258, jj_j5_junction: 17.346, nb_m6: 6.345, sio2_m7_passivation: 558.950 |
| mitll_AND2 | 465×623×18 | 5,214,510 | 1,151,046 | 0.288s | nb_m0_ground: 1384.175, nb_m1: 1.272, nb_m2: 16.920, nb_m3_ground: 16.920, mn_r5_resistor: 30.412, nb_m5: 462.379, jj_j5_junction: 31.870, nb_m6: 15.690, sio2_m7_passivation: 1407.450 |
| mitll_AND2T | 575×677×18 | 7,006,950 | 801,852 | 0.175s | nb_m0_ground: 148.095, nb_m1: 1.344, nb_m2: 18.360, nb_m3_ground: 18.360, mn_r5_resistor: 35.100, nb_m5: 378.509, jj_j5_junction: 14.972, nb_m6: 17.135, sio2_m7_passivation: 1412.488 |
| mitll_BUFF | 258×266×18 | 1,235,304 | 233,064 | 0.083s | nb_m0_ground: 829.625, nb_m1: 0.665, nb_m2: 10.440, nb_m3_ground: 10.440, mn_r5_resistor: 11.040, nb_m5: 238.351, jj_j5_junction: 20.578, nb_m6: 8.525, sio2_m7_passivation: 838.425 |
| mitll_BUFFT | 161×251×18 | 727,398 | 91,415 | 0.045s | nb_m0_ground: 63.110, nb_m1: 0.466, nb_m2: 7.920, nb_m3_ground: 7.920, mn_r5_resistor: 10.720, nb_m5: 172.451, jj_j5_junction: 13.789, nb_m6: 5.475, sio2_m7_passivation: 558.950 |
| mitll_DCSFQ | 170×233×18 | 712,980 | 136,698 | 0.053s | nb_m0_ground: 554.550, nb_m1: 0.375, nb_m2: 6.480, nb_m3_ground: 6.480, mn_r5_resistor: 6.101, nb_m5: 173.217, jj_j5_junction: 16.130, nb_m6: 4.630, sio2_m7_passivation: 563.987 |
| mitll_DCSFQ-PTLTX | 181×273×18 | 889,434 | 103,287 | 0.045s | nb_m0_ground: 53.430, nb_m1: 0.490, nb_m2: 6.480, nb_m3_ground: 6.480, mn_r5_resistor: 8.149, nb_m5: 156.303, jj_j5_junction: 10.525, nb_m6: 5.720, sio2_m7_passivation: 563.988 |
| mitll_DFF | 331×381×18 | 2,269,998 | 468,590 | 0.106s | nb_m0_ground: 829.625, nb_m1: 0.756, nb_m2: 10.440, nb_m3_ground: 10.440, mn_r5_resistor: 14.208, nb_m5: 217.067, jj_j5_junction: 14.729, nb_m6: 8.880, sio2_m7_passivation: 848.500 |
| mitll_DFFT | 361×392×18 | 2,547,216 | 295,670 | 0.082s | nb_m0_ground: 94.665, nb_m1: 0.901, nb_m2: 11.880, nb_m3_ground: 11.880, mn_r5_resistor: 18.569, nb_m5: 206.208, jj_j5_junction: 6.696, nb_m6: 10.815, sio2_m7_passivation: 843.463 |
| mitll_JTL | 153×203×18 | 559,062 | 114,562 | 0.049s | nb_m0_ground: 554.550, nb_m1: 0.225, nb_m2: 6.480, nb_m3_ground: 6.480, mn_r5_resistor: 2.749, nb_m5: 207.117, jj_j5_junction: 22.046, nb_m6: 4.875, sio2_m7_passivation: 558.950 |
| mitll_JTLT | 147×245×18 | 648,270 | 80,994 | 0.043s | nb_m0_ground: 63.110, nb_m1: 0.467, nb_m2: 7.920, nb_m3_ground: 7.920, mn_r5_resistor: 10.708, nb_m5: 170.465, jj_j5_junction: 14.701, nb_m6: 4.740, sio2_m7_passivation: 563.988 |
| mitll_MERGE | 302×281×18 | 1,527,516 | 318,963 | 0.088s | nb_m0_ground: 829.625, nb_m1: 0.771, nb_m2: 10.440, nb_m3_ground: 10.440, mn_r5_resistor: 15.054, nb_m5: 234.624, jj_j5_junction: 16.930, nb_m6: 7.900, sio2_m7_passivation: 853.538 |
| mitll_MERGET | 468×528×18 | 4,447,872 | 536,125 | 0.135s | nb_m0_ground: 138.415, nb_m1: 1.114, nb_m2: 16.920, nb_m3_ground: 16.920, mn_r5_resistor: 26.728, nb_m5: 441.027, jj_j5_junction: 33.119, nb_m6: 14.735, sio2_m7_passivation: 1407.450 |
| mitll_NDRO | 424×521×18 | 3,976,272 | 847,540 | 0.175s | nb_m0_ground: 1104.700, nb_m1: 1.040, nb_m2: 14.400, nb_m3_ground: 14.400, mn_r5_resistor: 23.493, nb_m5: 312.371, jj_j5_junction: 19.168, nb_m6: 12.040, sio2_m7_passivation: 1133.013 |
| mitll_NDROT | 607×574×18 | 6,271,524 | 753,614 | 0.163s | nb_m0_ground: 148.095, nb_m1: 1.505, nb_m2: 18.360, nb_m3_ground: 18.360, mn_r5_resistor: 35.193, nb_m5: 401.811, jj_j5_junction: 19.292, nb_m6: 19.695, sio2_m7_passivation: 1399.894 |
| mitll_NOT | 404×419×18 | 3,046,968 | 670,149 | 0.147s | nb_m0_ground: 1104.700, nb_m1: 0.741, nb_m2: 14.400, nb_m3_ground: 14.400, mn_r5_resistor: 17.710, nb_m5: 399.016, jj_j5_junction: 32.827, nb_m6: 10.485, sio2_m7_passivation: 1122.938 |
| mitll_NOTT | 440×518×18 | 4,102,560 | 519,812 | 0.124s | nb_m0_ground: 116.540, nb_m1: 0.861, nb_m2: 14.400, nb_m3_ground: 14.400, mn_r5_resistor: 21.914, nb_m5: 344.302, jj_j5_junction: 16.701, nb_m6: 12.665, sio2_m7_passivation: 1117.900 |
| mitll_OR2 | 471×515×18 | 4,366,170 | 890,611 | 0.179s | nb_m0_ground: 1104.700, nb_m1: 1.050, nb_m2: 14.400, nb_m3_ground: 14.400, mn_r5_resistor: 23.063, nb_m5: 285.518, jj_j5_junction: 13.133, nb_m6: 13.130, sio2_m7_passivation: 1140.569 |
| mitll_OR2T | 418×563×18 | 4,236,012 | 510,659 | 0.119s | nb_m0_ground: 126.220, nb_m1: 1.531, nb_m2: 15.840, nb_m3_ground: 15.840, mn_r5_resistor: 36.417, nb_m5: 262.797, jj_j5_junction: 6.670, nb_m6: 13.705, sio2_m7_passivation: 1140.569 |
| mitll_PTLRX | 177×263×18 | 837,918 | 91,663 | 0.048s | nb_m0_ground: 53.430, nb_m1: 0.556, nb_m2: 6.480, nb_m3_ground: 6.480, mn_r5_resistor: 10.195, nb_m5: 160.654, jj_j5_junction: 12.745, nb_m6: 5.965, sio2_m7_passivation: 558.950 |
| mitll_PTLTX | 150×235×18 | 634,500 | 74,170 | 0.045s | nb_m0_ground: 53.430, nb_m1: 0.464, nb_m2: 6.480, nb_m3_ground: 6.480, mn_r5_resistor: 8.356, nb_m5: 186.928, jj_j5_junction: 19.698, nb_m6: 4.385, sio2_m7_passivation: 558.950 |
| mitll_SFQDC | 428×479×18 | 3,690,216 | 735,198 | 0.180s | nb_m0_ground: 1109.100, nb_m1: 0.871, nb_m2: 12.960, nb_m3_ground: 12.960, mn_r5_resistor: 18.761, nb_m5: 396.427, jj_j5_junction: 31.165, nb_m6: 12.555, sio2_m7_passivation: 1138.050 |
| mitll_SPLIT | 166×251×18 | 749,988 | 142,764 | 0.058s | nb_m0_ground: 550.150, nb_m1: 0.576, nb_m2: 7.920, nb_m3_ground: 7.920, mn_r5_resistor: 9.056, nb_m5: 140.006, jj_j5_junction: 10.308, nb_m6: 5.720, sio2_m7_passivation: 563.988 |
| mitll_SPLITT | 243×325×18 | 1,421,550 | 166,358 | 0.068s | nb_m0_ground: 94.665, nb_m1: 0.718, nb_m2: 11.880, nb_m3_ground: 11.880, mn_r5_resistor: 14.724, nb_m5: 236.394, jj_j5_junction: 18.904, nb_m6: 7.790, sio2_m7_passivation: 843.463 |
| mitll_XNOR | 712×756×18 | 9,688,896 | 2,090,304 | 0.401s | nb_m0_ground: 1663.650, nb_m1: 1.330, nb_m2: 19.440, nb_m3_ground: 19.440, mn_r5_resistor: 36.944, nb_m5: 547.981, jj_j5_junction: 35.946, nb_m6: 20.075, sio2_m7_passivation: 1694.481 |
| mitll_XOR | 438×480×18 | 3,784,320 | 819,210 | 0.178s | nb_m0_ground: 1104.700, nb_m1: 0.912, nb_m2: 14.400, nb_m3_ground: 14.400, mn_r5_resistor: 19.452, nb_m5: 364.651, jj_j5_junction: 24.646, nb_m6: 12.530, sio2_m7_passivation: 1117.900 |
| mitll_XORT | 524×510×18 | 4,810,320 | 666,330 | 0.154s | nb_m0_ground: 148.095, nb_m1: 1.090, nb_m2: 18.360, nb_m3_ground: 18.360, mn_r5_resistor: 23.288, nb_m5: 453.951, jj_j5_junction: 27.585, nb_m6: 15.800, sio2_m7_passivation: 1397.375 |

## Technical Notes

1. **Non-uniform grid**: Voxel sizes vary based on polygon vertex coordinates
2. **Min grid size**: 0.5 μm (merging threshold)
3. **Max grid size**: 10 μm (subdivision threshold)
4. **Padding**: 2 μm around bounding box
5. **Implementation**: Uses gdsfactory's LayerStack and NonUniformVoxelizer

## Conclusions

- Successfully voxelized 34 RSFQ cell components
- Average voxel count per component: 2,429,659
- Average filled voxels per component: 408,323
- Average fill ratio: 16.81%
- Non-uniform grid provides efficient representation of RSFQ structures
- Material assignment correctly maps to Nb/Mn Josephson junction layers
