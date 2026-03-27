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
| mitll_ALWAYS0T_ASYNC | 18×80×17 | 24,480 | 2,232 | 0.023s | nb: 135.531, mn: 2.460, jj: 6.979, sio2: 250.983 |
| mitll_ALWAYS0T_ASYNC_NOA | 18×81×17 | 24,786 | 2,267 | 0.021s | nb: 131.603, mn: 1.320, jj: 9.900, sio2: 248.094 |
| mitll_ALWAYS0T_SYNC | 17×80×17 | 23,120 | 2,031 | 0.022s | nb: 132.634, mn: 4.405, jj: 3.690, sio2: 246.495 |
| mitll_ALWAYS0T_SYNC_NOA | 18×80×17 | 24,480 | 2,232 | 0.022s | nb: 135.531, mn: 2.460, jj: 6.979, sio2: 250.983 |
| mitll_ALWAYS0_ASYNC | 35×89×17 | 52,955 | 9,398 | 0.036s | nb: 744.485, mn: 7.573, jj: 17.700, sio2: 528.436 |
| mitll_ALWAYS0_ASYNC_NOA | 17×76×17 | 21,964 | 3,202 | 0.022s | nb: 323.312, mn: 4.642, jj: 3.185, sio2: 246.920 |
| mitll_ALWAYS0_SYNC | 35×97×17 | 57,715 | 9,802 | 0.040s | nb: 689.042, mn: 12.013, jj: 8.409, sio2: 518.669 |
| mitll_ALWAYS0_SYNC_NOA | 35×89×17 | 52,955 | 9,398 | 0.037s | nb: 744.485, mn: 7.573, jj: 17.700, sio2: 528.436 |
| mitll_AND2 | 85×121×17 | 174,845 | 33,329 | 0.124s | nb: 1892.504, mn: 34.008, jj: 32.064, sio2: 1367.749 |
| mitll_AND2T | 88×115×17 | 172,040 | 16,942 | 0.076s | nb: 580.701, mn: 36.411, jj: 13.636, sio2: 1346.611 |
| mitll_BUFF | 53×93×17 | 83,793 | 14,178 | 0.049s | nb: 1093.601, mn: 8.173, jj: 20.545, sio2: 811.855 |
| mitll_BUFFT | 35×92×17 | 54,740 | 5,828 | 0.035s | nb: 246.759, mn: 9.729, jj: 13.225, sio2: 514.700 |
| mitll_DCSFQ | 35×86×17 | 51,170 | 9,048 | 0.036s | nb: 727.446, mn: 6.351, jj: 15.971, sio2: 537.194 |
| mitll_DCSFQ-PTLTX | 33×90×17 | 50,490 | 4,869 | 0.035s | nb: 226.164, mn: 7.386, jj: 9.666, sio2: 528.164 |
| mitll_DFF | 53×102×17 | 91,902 | 16,204 | 0.051s | nb: 1053.724, mn: 13.997, jj: 15.110, sio2: 808.311 |
| mitll_DFFT | 54×96×17 | 88,128 | 8,297 | 0.050s | nb: 333.122, mn: 17.362, jj: 6.163, sio2: 812.615 |
| mitll_JTL | 35×85×17 | 50,575 | 9,115 | 0.036s | nb: 763.613, mn: 2.627, jj: 19.803, sio2: 527.004 |
| mitll_JTLT | 33×90×17 | 50,490 | 5,059 | 0.035s | nb: 240.558, mn: 8.128, jj: 15.121, sio2: 519.843 |
| mitll_MERGE | 51×93×17 | 80,631 | 14,241 | 0.050s | nb: 1059.329, mn: 12.563, jj: 17.584, sio2: 804.313 |
| mitll_MERGET | 85×113×17 | 163,285 | 16,884 | 0.073s | nb: 614.110, mn: 27.598, jj: 30.845, sio2: 1331.118 |
| mitll_NDRO | 71×111×17 | 133,977 | 23,998 | 0.068s | nb: 1428.254, mn: 22.630, jj: 20.871, sio2: 1077.935 |
| mitll_NDROT | 91×108×17 | 167,076 | 16,623 | 0.080s | nb: 591.413, mn: 34.603, jj: 19.582, sio2: 1342.180 |
| mitll_NOT | 70×107×17 | 127,330 | 23,496 | 0.068s | nb: 1507.187, mn: 16.178, jj: 31.274, sio2: 1075.838 |
| mitll_NOTT | 70×108×17 | 128,520 | 12,888 | 0.064s | nb: 480.522, mn: 21.676, jj: 16.859, sio2: 1059.178 |
| mitll_OR2 | 67×109×17 | 124,151 | 21,981 | 0.068s | nb: 1417.124, mn: 22.128, jj: 13.493, sio2: 1097.673 |
| mitll_OR2T | 66×110×17 | 123,420 | 12,078 | 0.065s | nb: 425.762, mn: 37.247, jj: 6.062, sio2: 1078.282 |
| mitll_PTLRX | 34×91×17 | 52,598 | 5,146 | 0.038s | nb: 228.630, mn: 11.097, jj: 13.394, sio2: 525.889 |
| mitll_PTLTX | 35×88×17 | 52,360 | 5,489 | 0.038s | nb: 252.377, mn: 7.862, jj: 19.060, sio2: 526.430 |
| mitll_SFQDC | 71×112×17 | 135,184 | 25,419 | 0.071s | nb: 1535.938, mn: 18.634, jj: 31.923, sio2: 1100.762 |
| mitll_SPLIT | 34×96×17 | 55,488 | 9,211 | 0.041s | nb: 684.716, mn: 7.685, jj: 9.995, sio2: 524.013 |
| mitll_SPLITT | 52×97×17 | 85,748 | 8,720 | 0.050s | nb: 349.786, mn: 14.696, jj: 19.090, sio2: 795.328 |
| mitll_XNOR | 106×121×17 | 218,042 | 40,664 | 0.105s | nb: 2240.925, mn: 37.968, jj: 34.014, sio2: 1624.190 |
| mitll_XOR | 69×108×17 | 126,684 | 23,513 | 0.072s | nb: 1469.346, mn: 19.339, jj: 26.550, sio2: 1051.104 |
| mitll_XORT | 87×110×17 | 162,690 | 17,098 | 0.080s | nb: 645.109, mn: 23.816, jj: 26.865, sio2: 1315.788 |

## Technical Notes

1. **Non-uniform grid**: Voxel sizes vary based on polygon vertex coordinates
2. **Min grid size**: 0.5 μm (merging threshold)
3. **Max grid size**: 10 μm (subdivision threshold)
4. **Padding**: 2 μm around bounding box
5. **Implementation**: Uses gdsfactory's LayerStack and NonUniformVoxelizer

## Conclusions

- Successfully voxelized 34 RSFQ cell components
- Average voxel count per component: 90,818
- Average filled voxels per component: 12,967
- Average fill ratio: 14.28%
- Non-uniform grid provides efficient representation of RSFQ structures
- Material assignment correctly maps to Nb/Mn Josephson junction layers
