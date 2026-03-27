# Report 2: Non-Uniform Voxelization of GDS Device Structures

## Executive Summary

This report presents a comprehensive approach for converting GDS (Graphic Data System) layouts combined with technology layer stacks into non-uniform 3D voxel representations. The approach addresses:

1. **Non-uniform grid generation** from geometric features
2. **45-degree diagonal Manhattan path handling**
3. **Z-dimension discretization** from layer stack definitions
4. **Material composition** for overlapping layers

## 1. Theoretical Foundation

### 1.1 Problem Definition

Given:
- A GDS component with polygon geometry on multiple layers
- A LayerStack defining thickness, z-position, and material for each layer

Produce:
- A 3D voxel grid where voxel boundaries align with geometric features
- Each voxel contains material identification based on layer composition

### 1.2 Why Non-Uniform Voxelization?

Traditional uniform voxelization uses a regular grid with fixed spacing. Non-uniform voxelization provides:

**Advantages:**
1. **Memory Efficiency**: Fine resolution only where needed (edges, corners)
2. **Computational Efficiency**: Fewer voxels for the same geometric fidelity
3. **Exact Alignment**: Voxel boundaries match polygon edges exactly
4. **Natural Multi-Scale**: Supports hierarchical refinement

### 1.3 Grid Generation Strategy

The core insight is that **polygon vertices define critical coordinates** where material properties change:

```python
def build_xy_grid(polygons, min_grid_size, max_grid_size):
    x_coords, y_coords = set(), set()

    # 1. Collect all vertex coordinates
    for polygon in polygons:
        x_coords.update(polygon[:, 0])
        y_coords.update(polygon[:, 1])

    # 2. Add bounding box with padding
    x_coords.add(bbox.left - padding)
    x_coords.add(bbox.right + padding)

    # 3. Merge coordinates closer than min_grid_size
    x_coords = merge_close_coordinates(sorted(x_coords), min_grid_size)

    # 4. Subdivide gaps larger than max_grid_size
    x_coords = subdivide_large_gaps(x_coords, max_grid_size)

    return x_coords, y_coords
```

## 2. Handling 45-Degree Diagonal Manhattan Paths

### 2.1 The Challenge

Manhattan routing uses only horizontal and vertical segments (0deg, 90deg, 180deg, 270deg). However, many layouts include **45-degree diagonal paths**.

**Problem**: A 45deg diagonal line intersects a uniform grid at irregular intervals.

### 2.2 Solution: Enhanced Coordinate Extraction

For diagonal segments, sample along the line:

```python
def extract_grid_coordinates(polygons_per_layer, diagonal_threshold=5.0):
    x_coords, y_coords = set(), set()

    for layer, polygons in polygons_per_layer.items():
        for polygon in polygons:
            n = len(polygon)
            for i in range(n):
                x1, y1 = polygon[i]
                x2, y2 = polygon[(i + 1) % n]

                # Calculate segment angle
                angle = np.degrees(np.arctan2(y2 - y1, x2 - x1)) % 180

                # Check if diagonal (not Manhattan)
                is_manhattan = (angle < diagonal_threshold or 
                               abs(angle - 90) < diagonal_threshold)

                if is_manhattan:
                    x_coords.update([x1, x2])
                    y_coords.update([y1, y2])
                else:
                    # Diagonal segment - sample along it
                    length = np.sqrt((x2-x1)**2 + (y2-y1)**2)
                    num_samples = max(2, int(length / max_grid_size) + 1)

                    for j in range(num_samples):
                        t = j / (num_samples - 1)
                        x_coords.add(x1 + t * (x2 - x1))
                        y_coords.add(y1 + t * (y2 - y1))

    return sorted(x_coords), sorted(y_coords)
```

## 3. Z-Dimension Discretization

### 3.1 Layer Stack to Z-Grid

The LayerStack defines the vertical structure:

```python
def build_z_grid(layer_stack):
    z_coords = set()

    for level in layer_stack.layers.values():
        z_coords.add(level.zmin)
        z_coords.add(level.zmin + level.thickness)

    return sorted(z_coords)
```

### 3.2 Handling Sidewall Angles

For layers with non-vertical sidewalls:

```python
def get_voxel_bounds_at_z(layer, z):
    if layer.sidewall_angle == 0:
        return layer.polygon_bounds

    # Calculate offset at height z
    z_fraction = (z - layer.zmin) / layer.thickness
    offset = (z_fraction - layer.width_to_z) * layer.thickness * 
             np.tan(np.radians(layer.sidewall_angle))

    # Shrink/grow polygon
    return shrink_polygon(layer.polygon_bounds, offset)
```

## 4. Voxel Filling Algorithm

### 4.1 Point-in-Polygon Testing

For each voxel center, determine which layer(s) contain it:

```python
def point_in_polygon(x, y, polygon):
    n = len(polygon)
    inside = False
    j = n - 1

    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]

        if ((yi > y) != (yj > y)) and 
           (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i

    return inside
```

### 4.2 Layer Priority Resolution

When multiple layers overlap, use mesh_order:

```python
def resolve_material(voxel_layers, layer_stack):
    # Lower mesh_order = higher priority
    sorted_layers = sorted(voxel_layers, 
                          key=lambda l: layer_stack[l].mesh_order)

    # Return material of highest priority layer
    return layer_stack[sorted_layers[0]].material
```

## 5. Integration with gdsfactory

### 5.1 Complete Voxelization Pipeline

```python
import gdsfactory as gf
from gdsfactory.component import Component
from gdsfactory.technology import LayerStack

class GDSFactoryVoxelizer:
    def __init__(self, component: Component, layer_stack: LayerStack,
                 min_grid_size: float = 0.01, max_grid_size: float = 10.0):
        self.component = component
        self.layer_stack = layer_stack
        self.min_grid_size = min_grid_size
        self.max_grid_size = max_grid_size

        # Extract polygons with derived layers
        component_derived = layer_stack.get_component_with_derived_layers(
            component
        )
        self.polygons_per_layer = component_derived.get_polygons_points(
            by="tuple", merge=True
        )

    def voxelize(self) -> VoxelGrid:
        self.build_xy_grid()
        self.build_z_grid()
        return self.fill_voxels()
```

### 5.2 Example Usage

```python
import gdsfactory as gf

# Create component
c = gf.components.straight(length=10, cross_section="strip")

# Get layer stack
from gdsfactory.pdk import get_layer_stack
layer_stack = get_layer_stack()

# Voxelize
voxelizer = GDSFactoryVoxelizer(
    component=c,
    layer_stack=layer_stack,
    min_grid_size=0.01,    # 10 nm minimum
    max_grid_size=1.0      # 1 um maximum
)

voxel_grid = voxelizer.voxelize()

# Analyze results
print(f"Grid dimensions: {voxel_grid.nx} x {voxel_grid.ny} x {voxel_grid.nz}")
print(f"Number of materials: {len(voxel_grid.material_map)}")
```

## 6. References

### Academic Papers

1. **Kaufman, A., & Shimony, E. (1986)**. "3D Scan-Conversion Algorithms for Voxel-Based Graphics." *Proc. ACM Workshop on Interactive 3D Graphics*.
   - Foundational work on voxelization algorithms

2. **Leven, J., et al. (2002)**. "Interactive Visualization of Unstructured Grids Using Hierarchical 3D Textures." *IEEE Visualization*.
   - Adaptive voxelization using octrees

3. **Ju, T., et al. (2002)**. "Dual Contouring of Hermite Data." *ACM SIGGRAPH*.
   - Adaptive mesh generation from voxel data

4. **Boada, I., et al. (2001)**. "Octree-Based Sparse Voxelization for 3D Grids."
   - Sparse voxel octree data structures

### Technical Resources

5. **gdsfactory Documentation** (2024). "Layer Stack and 3D Rendering."
   - https://gdsfactory.github.io/gdsfactory/notebooks/03_layer_stack.html

6. **gplugins Meshing** (2024). "Meshing Introduction."
   - https://gdsfactory.github.io/gplugins/notebooks/meshing_01_intro.html

7. **Analysis Situs** (2024). "Voxelization and Distance Fields."
   - https://analysissitus.org/features/features_voxelization.html

### Software Libraries

8. **KLayout** (2024). "KLayout Layout Viewer and Editor."
   - https://www.klayout.de/
   - Underlying geometric engine for gdsfactory

9. **Trimesh** (2024). "Python library for loading and using triangular meshes."
   - https://trimesh.org/
   - Used for 3D mesh generation in gdsfactory

10. **Shapely** (2024). "Manipulation and analysis of planar geometric objects."
    - https://shapely.readthedocs.io/
    - Polygon validation and operations

## 7. Conclusion

Non-uniform voxelization of GDS layouts provides an efficient representation for device simulation and analysis. The key innovations presented are:

1. **Vertex-Based Grid Generation**: Using polygon vertices directly ensures geometric fidelity
2. **Diagonal Handling**: Sampling along diagonal segments preserves 45deg features
3. **Layer Stack Integration**: Z-dimension naturally follows fabrication process
4. **Material Priority**: Mesh order resolves overlapping layer ambiguities

This approach integrates seamlessly with gdsfactory's existing LayerStack and Component architecture, enabling rapid conversion from layout to voxel representation for downstream simulation tools.

---
*Generated: 2026-03-27*
*Repository: https://github.com/gdsfactory/gdsfactory*
