# GDSFactory Voxelization Analysis - Complete Package

This package contains comprehensive analysis and implementation of non-uniform voxelization for GDS (Graphic Data System) device structures using the gdsfactory library.

## Contents

### Reports

1. **`report1_gdsfactory_core_analysis.md`** - Analysis of gdsfactory's core GDS processing capabilities
   - Architecture overview
   - Geometric processing components
   - Boolean operations engine
   - 3D extrusion system
   - Key files and their purposes

2. **`report2_non_uniform_voxelization.md`** - Comprehensive guide to non-uniform voxelization
   - Theoretical foundation
   - 45-degree diagonal path handling
   - Z-dimension discretization
   - Voxel filling algorithms
   - Integration with gdsfactory
   - Complete references

### Implementation

3. **`gdsfactory_voxelization_complete.py`** - Complete voxelization implementation
   - `VoxelGrid` class for voxel grid representation
   - `NonUniformVoxelizer` class for voxelization
   - Diagonal-aware grid generation
   - Material composition tracking
   - Export functions (VTK, NumPy)
   - Example usage and tests

### Demonstration

4. **`voxelization_visualization.png`** - Visualization of voxelization results
   - XY view with original polygons
   - XZ cross-section
   - Non-uniform grid spacing
   - Material volume distribution

## Quick Start

### Using the Voxelization Code

```python
from gdsfactory_voxelization_complete import component_to_voxel_grid
import gdsfactory as gf

# Create a component
c = gf.components.straight(length=10, cross_section="strip")

# Voxelize
voxel_grid = component_to_voxel_grid(
    component=c,
    min_grid_size=0.01,    # 10 nm minimum
    max_grid_size=1.0,     # 1 μm maximum
    padding=0.5
)

# Analyze results
print(f"Grid shape: {voxel_grid.shape}")
print(f"Materials: {voxel_grid.material_map}")

# Export
voxel_grid.export_numpy("output.npz")
voxel_grid.export_vtk("output")  # Requires pyevtk
```

### Running Synthetic Tests

```python
# The code includes synthetic tests that don't require gdsfactory
from gdsfactory_voxelization_complete import (
    SyntheticVoxelizer, 
    create_rectangle_polygon,
    create_diagonal_polygon
)

# Create test polygons
polygons = {
    'core': [create_rectangle_polygon(0, 0, 10, 0.5)],
    'cladding': [create_rectangle_polygon(-1, -1, 11, 1.5)]
}

layer_info = {
    'core': {'zmin': 0.0, 'thickness': 0.22, 'material': 'silicon'},
    'cladding': {'zmin': -0.5, 'thickness': 3.0, 'material': 'oxide'}
}

voxelizer = SyntheticVoxelizer(polygons, layer_info)
voxel_grid = voxelizer.voxelize()
```

## Key Features

### 1. Non-Uniform Grid Generation

The voxelizer creates grids where voxel boundaries align exactly with polygon vertices:

```
Traditional Uniform Grid:     Non-Uniform Grid:
+--+--+--+--+--+              +----+--+---+--+
|  |  |  |  |  |              |    |  |   |  |
+--+--+--+--+--+              +----+--+---+--+
|  |XX|XX|  |  |              |XXXX|XX|   |  |
+--+--+--+--+--+              +----+--+---+--+
```

**Benefits:**
- Exact geometric fidelity at edges
- Reduced voxel count (memory efficient)
- Natural multi-scale representation

### 2. 45-Degree Diagonal Handling

The implementation detects diagonal segments and samples along them:

```python
def _is_diagonal_segment(self, x1, y1, x2, y2):
    angle = np.degrees(np.arctan2(y2-y1, x2-x1)) % 180
    is_manhattan = (angle < threshold or 
                   abs(angle-90) < threshold or 
                   abs(angle-180) < threshold)
    return not is_manhattan
```

For diagonal segments, additional sample points are added along the line to ensure proper voxel coverage.

### 3. Layer Stack Integration

The Z-dimension is derived directly from the LayerStack:

```python
for level in layer_stack.layers.values():
    z_coords.add(level.zmin)
    z_coords.add(level.zmin + level.thickness)
```

### 4. Material Priority Resolution

When multiple layers overlap, mesh_order determines priority:

```python
# Sort by mesh_order (lower = higher priority)
layer_items.sort(key=lambda x: x[1].mesh_order)
```

## Architecture

### Data Flow

```
GDS Component
    ↓ get_polygons_points()
Layer-separated polygons (XY)
    ↓ build_xy_grid()
Non-uniform X/Y grid coordinates
    ↓ build_z_grid()
Z grid from LayerStack
    ↓ fill_voxels()
3D voxel grid with material IDs
```

### Core Classes

```
VoxelGrid
├── x_coords: np.ndarray     # X boundaries
├── y_coords: np.ndarray     # Y boundaries
├── z_coords: np.ndarray     # Z boundaries
├── voxel_map: np.ndarray    # Material IDs (nx, ny, nz)
└── material_map: dict       # ID → material name

NonUniformVoxelizer
├── component: Component     # GDS component
├── layer_stack: LayerStack  # Z/material definitions
├── build_xy_grid()          # Generate X/Y coordinates
├── build_z_grid()           # Generate Z coordinates
└── fill_voxels()            # Populate voxel_map
```

## References

### Key Papers

1. Kaufman, A., & Shimony, E. (1986). "3D Scan-Conversion Algorithms for Voxel-Based Graphics."
2. Leven, J., et al. (2002). "Interactive Visualization of Unstructured Grids Using Hierarchical 3D Textures."
3. Ju, T., et al. (2002). "Dual Contouring of Hermite Data."

### Software

- **gdsfactory**: https://github.com/gdsfactory/gdsfactory
- **KLayout**: https://www.klayout.de/
- **Trimesh**: https://trimesh.org/

## Limitations and Future Work

### Current Limitations

1. **Performance**: Point-in-polygon testing is O(n×m) where n=voxels, m=polygons
2. **Memory**: Full 3D array storage (could use sparse representation)
3. **Sidewall Angles**: Currently uses vertical extrusion only

### Potential Improvements

1. **Spatial Indexing**: Use R-trees or grids for faster polygon queries
2. **Sparse Voxels**: Use octrees or hash maps for sparse regions
3. **Tapered Extrusion**: Support sidewall_angle from LayerStack
4. **Parallel Processing**: Multi-threaded voxel filling
5. **GPU Acceleration**: CUDA-based point-in-polygon tests

## Testing

The code includes several test scenarios:

1. **Basic voxelization**: Simple straight waveguide
2. **Diagonal handling**: 45-degree segments
3. **Multi-layer**: Core + cladding structures
4. **Export**: NumPy and VTK formats

Run tests with:

```bash
python gdsfactory_voxelization_complete.py
```

## License

This analysis and implementation is provided for educational and research purposes. The gdsfactory library is MIT licensed.

## Contact

For questions or issues related to this analysis, please refer to the gdsfactory repository:
https://github.com/gdsfactory/gdsfactory

---

*Generated: 2026-03-27*
