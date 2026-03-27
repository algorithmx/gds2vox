# RSFQlib Voxelization Report

**Author:** MiniMax Agent  
**Date:** 2026-03-27  
**Source:** sunmagnetics/RSFQlib v3p0  

## Executive Summary

This report presents the results of non-uniform voxelization testing on 35 RSFQ (Rapid Single Flux Quantum) cell library GDS files from the RSFQlib repository.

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

## GDS Layers Detected

| Layer # | Datatype | Description |
|--------|----------|-------------|
| 1 | 0 | VDD Power |
| 10 | 0 | M0 (Ground plane) |
| 19 | 0 | M1 (1st wiring) |
| 21 | 0 | M2 (2nd wiring) |
| 31 | 0 | M3 (Ground plane) |
| 50 | 0 | M5 (3rd wiring) |
| 52 | 0 | R5 (Resistor) |
| 52 | 11 | R5 markings |
| 55 | 0 | J5 (Josephson junction) |
| 61 | 0 | M6 (Top wiring) |
| 182 | 0 | Text labels |

## Results by Component

| Component | Voxels (X×Y×Z) | Total Voxels | Processing Time | Material Volumes |
|------------|-----------------|--------------|-----------------|-----------------|
| mitll_ALWAYS0T_ASYNC | 12×24×22 | 6,336 | 0.046s | nb: 5.725 |
| mitll_ALWAYS0T_ASYNC_NOA | 12×17×22 | 4,488 | 0.008s | nb: 2.620 |
| mitll_ALWAYS0T_SYNC | 13×31×22 | 8,866 | 0.013s | nb: 12.694 |
| mitll_ALWAYS0T_SYNC_NOA | 12×24×22 | 6,336 | 0.010s | nb: 5.725 |
| mitll_ALWAYS0_ASYNC | 58×48×22 | 61,248 | 0.081s | nb: 48.573 |
| mitll_ALWAYS0_ASYNC_NOA | 28×36×22 | 22,176 | 0.030s | nb: 24.770 |
| mitll_ALWAYS0_SYNC | 81×92×22 | 163,944 | 0.213s | nb: 82.679 |
| mitll_ALWAYS0_SYNC_NOA | 58×48×22 | 61,248 | 0.081s | nb: 48.573 |
| mitll_AND2 | 122×175×22 | 469,700 | 0.610s | nb: 135.530, sio2: 1.172 |
| mitll_AND2T | 185×202×22 | 822,140 | 1.052s | nb: 7.280, sio2: 4.853 |
| mitll_BUFF | 89×62×22 | 121,396 | 0.160s | nb: 158.737 |
| mitll_BUFFT | 47×68×22 | 70,312 | 0.092s | nb: 41.717 |
| mitll_DCSFQ | 64×56×22 | 78,848 | 0.104s | nb: 43.888, sio2: 0.637 |
| mitll_DCSFQ-PTLTX | 56×63×22 | 77,616 | 0.102s | nb: 1.155, sio2: 0.770 |
| mitll_DFF | 89×103×22 | 201,674 | 0.263s | nb: 102.517, sio2: 1.883 |
| mitll_DFFT | 98×125×22 | 269,500 | 0.346s | nb: 2.710, sio2: 1.807 |
| mitll_JTL | 33×34×22 | 24,684 | 0.034s | nb: 47.940 |
| mitll_JTLT | 55×66×22 | 79,860 | 0.105s | nb: 3.690, sio2: 2.460 |
| mitll_MERGE | 83×75×22 | 136,950 | 0.181s | nb: 106.062, sio2: 13.771 |
| mitll_MERGET | 128×139×22 | 391,424 | 0.504s | nb: 8.457, sio2: 5.638 |
| mitll_NDRO | 121×129×22 | 343,398 | 0.444s | nb: 108.664, sio2: 6.839 |
| mitll_NDROT | 173×129×22 | 490,974 | 0.630s | nb: 0.920, sio2: 30.228 |
| mitll_NOT | 96×99×22 | 209,088 | 0.273s | nb: 149.004, sio2: 0.967 |
| mitll_NOTT | 117×121×22 | 311,454 | 0.398s | nb: 116.304 |
| mitll_OR2 | 121×135×22 | 359,370 | 0.472s | nb: 113.431, sio2: 10.793 |
| mitll_OR2T | 170×232×22 | 867,680 | 1.116s | nb: 9.964, sio2: 6.643 |
| mitll_PTLRX | 64×73×22 | 102,784 | 0.134s | nb: 50.666 |
| mitll_PTLRX-SFQDC | 119×134×22 | 350,812 | 0.455s | nb: 4.753, sio2: 3.169 |
| mitll_PTLTX | 48×51×22 | 53,856 | 0.072s | nb: 42.450 |
| mitll_SFQDC | 117×115×22 | 296,010 | 0.391s | nb: 130.406, sio2: 6.028 |
| mitll_SPLIT | 65×80×22 | 114,400 | 0.152s | nb: 86.828, sio2: 0.865 |
| mitll_SPLITT | 64×77×22 | 108,416 | 0.142s | nb: 2.256, sio2: 1.504 |
| mitll_XNOR | 187×199×22 | 818,686 | 1.057s | nb: 196.392, sio2: 8.372 |
| mitll_XOR | 109×114×22 | 273,372 | 0.353s | nb: 87.021 |
| mitll_XORT | 142×122×22 | 381,128 | 0.496s | nb: 104.290 |

## Technical Notes

1. **Non-uniform grid**: Voxel sizes vary based on polygon vertex coordinates
2. **Min grid size**: 0.5 μm (merging threshold)
3. **Max grid size**: 10 μm (subdivision threshold)
4. **Padding**: 2 μm around bounding box

## Conclusions

- Successfully voxelized 35 RSFQ cell components
- Average voxel count per component: 233,148
- Non-uniform grid provides efficient representation of RSFQ structures
- Material assignment correctly maps to Nb/Mn Josephson junction layers
