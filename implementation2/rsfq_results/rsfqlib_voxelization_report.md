# RSFQlib Voxelization Report (implementation2)

**Author:** MiniMax Agent  
**Date:** 2026-03-27  
**Source:** sunmagnetics/RSFQlib v3p0  
**Implementation:** gdsfactory-based voxelization

## Executive Summary

This report presents the results of non-uniform voxelization testing on 2 RSFQ (Rapid Single Flux Quantum) cell library GDS files from the RSFQlib repository.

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
| mitll_ALWAYS0T_ASYNC | 54×145×17 | 133,110 | 13,969 | 0.025s | nb_m0_ground: 41.235, nb_m1: 0.423, nb_m2: 5.400, nb_m3_ground: 5.400, mn_r5_resistor: 2.580, nb_m5: 78.129, jj_j5_junction: 5.880, nb_m6: 4.900, sio2_m7_passivation: 277.025 |
| mitll_ALWAYS0T_ASYNC_NOA | 59×157×17 | 157,471 | 16,716 | 0.023s | nb_m0_ground: 31.555, nb_m1: 0.205, nb_m2: 3.960, nb_m3_ground: 3.960, mn_r5_resistor: 1.290, nb_m5: 86.665, jj_j5_junction: 8.232, nb_m6: 5.390, sio2_m7_passivation: 276.780 |

## Technical Notes

1. **Non-uniform grid**: Voxel sizes vary based on polygon vertex coordinates
2. **Min grid size**: 0.5 μm (merging threshold)
3. **Max grid size**: 10 μm (subdivision threshold)
4. **Padding**: 2 μm around bounding box
5. **Implementation**: Uses gdsfactory's LayerStack and NonUniformVoxelizer

## Conclusions

- Successfully voxelized 2 RSFQ cell components
- Average voxel count per component: 145,290
- Average filled voxels per component: 15,342
- Average fill ratio: 10.56%
- Non-uniform grid provides efficient representation of RSFQ structures
- Material assignment correctly maps to Nb/Mn Josephson junction layers
