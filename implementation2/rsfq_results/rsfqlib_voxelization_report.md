# RSFQlib Voxelization Report (implementation2)

**Author:** MiniMax Agent  
**Date:** 2026-03-27  
**Source:** sunmagnetics/RSFQlib v3p0  
**Implementation:** gdsfactory-based voxelization

## Executive Summary

This report presents the results of non-uniform voxelization testing on 0 RSFQ (Rapid Single Flux Quantum) cell library GDS files from the RSFQlib repository.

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

## Technical Notes

1. **Non-uniform grid**: Voxel sizes vary based on polygon vertex coordinates
2. **Min grid size**: 0.5 μm (merging threshold)
3. **Max grid size**: 10 μm (subdivision threshold)
4. **Padding**: 2 μm around bounding box
5. **Implementation**: Uses gdsfactory's LayerStack and NonUniformVoxelizer

## Conclusions

