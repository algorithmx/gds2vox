---
AIGC:
    ContentProducer: Minimax Agent AI
    ContentPropagator: Minimax Agent AI
    Label: AIGC
    ProduceID: "00000000000000000000000000000000"
    PropagateID: "00000000000000000000000000000000"
    ReservedCode1: 3044022011ba0f2b5f4aab4f24c58c9ac454ed232c4f1609202bb600a661fe4057fc9985022070e56cc8a3a634c648ad70fed97fc1570b261bfe285de5038e9257d3cbc528f5
    ReservedCode2: 304402201726c946e1f3673168286aa60639ec2d98f36d70e4f7aef9524ef10fff6272580220189d2b99e412d18c9ffc6a28397d717df05f87dd80dba7d59c73347a97fd916c
---

# Non-Uniform Voxelization of GDS Device Structures with gdsfactory

## Executive Summary

This report provides a comprehensive analysis and implementation methodology for converting GDS (Graphic Data System II) layout files with layer technology files into a non-uniform voxel representation. Unlike traditional uniform voxelization approaches that divide space into equally-sized cubes, non-uniform voxelization adapts voxel dimensions based on the geometric features of the device structure, resulting in more efficient representation and improved accuracy for photonic integrated circuits (PICs) and semiconductor devices.

The methodology leverages the geometric processing capabilities of gdsfactory, including polygon extraction, boolean operations, and layer stack management, to create a discretized representation that captures device geometry with variable resolution based on local feature complexity.

---

## 1. Introduction

### 1.1 Problem Statement

GDS files represent 2D planar geometry using polygons, which are inherently continuous. When converting these layouts into 3D representations suitable for simulation, additive manufacturing, or analysis, a discretization step is required. Traditional approaches use uniform voxel grids, which suffer from:

1. **Inefficient memory usage**: Fine features require small voxels, while large uniform areas waste memory
2. **Boundary approximation errors**: Staircase artifacts at diagonal and curved boundaries
3. **Limited scalability**: Large devices become computationally intractable with uniform grids

### 1.2 Proposed Solution: Non-Uniform Voxelization

The proposed approach creates a voxel grid with:
- **Variable XY resolution**: Based on polygon edge locations (line segment endpoints)
- **Variable Z resolution**: Based on layer stack thickness definitions
- **Adaptive refinement**: Near geometric features, finer voxels; in homogeneous regions, coarser voxels

### 1.3 Special Consideration: 45-Degree Manhattan Paths

Many GDS layouts contain 45-degree diagonal elements (common in photonic routing and certain semiconductor processes). This report addresses the generalization of voxelization for such geometries through:
- Bresenham-style line rasterization concepts
- Conservative rasterization principles
- Edge-following techniques for diagonal features

---

## 2. Theoretical Framework

### 2.1 Grid Coordinate Extraction

The fundamental insight driving non-uniform voxelization is that geometric features in a GDS layer are defined by line segment endpoints. By collecting all x-coordinates and y-coordinates where segments begin or end, we create a coordinate system aligned with the geometry.

#### 2.1.1 Coordinate Collection Algorithm

```
Algorithm: Extract Grid Coordinates from Polygons

Input: Set of polygons P on a layer
Output: Sorted unique x-coordinates X, y-coordinates Y

X ← ∅, Y ← ∅
for each polygon p in P:
    for each edge (p[i], p[i+1]) in p:
        X ← X ∪ {p[i].x, p[i+1].x}
        Y ← Y ∪ {p[i].y, p[i+1].y}
return sort(unique(X)), sort(unique(Y))
```

#### 2.1.2 Grid Properties

The resulting grid has the following properties:
- **No voxel straddles an edge**: All polygon boundaries align with grid lines
- **Uniform within spans**: Between consecutive grid lines, voxel width/height is constant
- **Edge-aligned**: Grid naturally captures geometric complexity

### 2.2 Non-Uniform Voxel Definition

A non-uniform voxel grid is defined by:
- **x_coords**: Sorted array of Nx + 1 x-boundaries
- **y_coords**: Sorted array of Ny + 1 y-boundaries
- **z_coords**: Sorted array of Nz + 1 z-boundaries
- **voxel_map**: 3D array of size (Nx, Ny, Nz) containing material IDs

### 2.3 Layer Stack Integration

The Z-direction discretization is governed by the layer stack:

```python
class LayerLevel:
    thickness: float          # Layer thickness in um
    zmin: float              # Bottom z-position
    material: str            # Material identifier
```

For each layer, z-boundaries are:
```
z_boundaries[i] = layer.zmin
z_boundaries[i+1] = layer.zmin + layer.thickness
```

---

## 3. Handling 45-Degree Diagonal Elements

### 3.1 The Manhattan Path Problem

"Manhattan" geometry refers to layouts with edges parallel to coordinate axes. However, 45-degree diagonal paths (common in photonic bends, routing, and certain process rules) present unique challenges:

1. **Staircase artifacts**: Standard pixelization creates stepped approximations
2. **Grid alignment**: Diagonal edges may not align with coordinate-based grid
3. **Area accuracy**: Approximation errors affect critical dimensions

### 3.2 Bresenham's Line Algorithm for Diagonal Rasterization

Bresenham's algorithm provides an optimal integer-based approach for line rasterization that can be adapted for diagonal handling.

#### 3.2.1 Algorithm Overview

For a line from (x₀, y₀) to (x₁, y₁), Bresenham's algorithm:

1. Determines which pixels to illuminate
2. Uses only integer arithmetic
3. Minimizes distance to true line
4. Produces optimal approximation

#### 3.2.2 Extension to Voxelization

For diagonal voxelization:
1. Identify diagonal edges (|dx| = |dy| for line segments)
2. Apply Bresenham-style tracking
3. Mark all voxels intersected by the line
4. Apply conservative filling for area features

### 3.3 Conservative Rasterization Approach

Conservative rasterization ensures that any pixel/voxel that intersects the primitive is marked, eliminating "holes" in the representation.

#### 3.3.1 Outward Offset Technique

For a diagonal line segment:
1. Compute the normal vector (n_x, n_y) perpendicular to the line
2. Offset the line by half a voxel in the normal direction (both outward)
3. Rasterize the offset polygon (typically a hexagon for 45-degree lines)
4. Mark all voxels intersected by the offset polygon

#### 3.3.2 Hexagonal Boundary Approximation

For a 45-degree diagonal edge from (x₁, y₁) to (x₂, y₂):

```
Offset edge 1: (x₁ - ε, y₁), (x₁, y₁ - ε)
Offset edge 2: (x₁ - ε, y₁), (x₁ - ε, y₂)
Offset edge 3: (x₂ + ε, y₂), (x₂ + ε, y₁)
Offset edge 4: (x₂ + ε, y₂), (x₂, y₂ + ε)
```

Where ε is half the voxel size in the relevant direction.

### 3.4 Grid Intersection for Diagonal Edges

When a diagonal edge crosses a non-uniform grid:

1. **Find all grid lines crossed**: For edge (x₁, y₁) to (x₂, y₂):
   - Find X such that min(x₁, x₂) < X < max(x₁, x₂) and X ∈ x_coords
   - Find Y such that min(y₁, y₂) < Y < max(y₁, y₂) and Y ∈ y_coords

2. **Compute intersection points**:
   - For each crossed X: y = y₁ + (y₂ - y₁) × (X - x₁) / (x₂ - x₁)
   - For each crossed Y: x = x₁ + (x₂ - x₁) × (Y - y₁) / (y₂ - y₁)

3. **Create sub-voxel regions**: Add intersection coordinates to grid
4. **Rasterize within sub-regions**: Apply point-in-polygon test

### 3.5 Implementation Strategy

```python
def handle_diagonal_edge(x1, y1, x2, y2, x_grid, y_grid):
    """Handle 45-degree diagonal edge in voxelization."""
    dx = x2 - x1
    dy = y2 - y1

    if abs(dx) == abs(dy):  # 45-degree edge
        # Find crossed grid lines
        crossed_x = [x for x in x_grid if min(x1, x2) < x < max(x1, x2)]
        crossed_y = [y for y in y_grid if min(y1, y2) < y < max(y1, y2)]

        # Add intersection points to grid
        new_points = []
        for cx in crossed_x:
            cy = y1 + dy * (cx - x1) / dx
            new_points.append((cx, cy))
        for cy in crossed_y:
            cx = x1 + dx * (cy - y1) / dy
            new_points.append((cx, cy))

        return new_points

    return []
```

---

## 4. Non-Uniform Voxelization Algorithm

### 4.1 Algorithm Overview

```
Algorithm: Non-Uniform Voxelization of GDS Device

Input:
  - GDS Component with polygons per layer
  - LayerStack with zmin and thickness per layer
  - Optional: refinement parameters

Output:
  - Non-uniform voxel grid with material assignments

Procedure:

1. BUILD XY GRID
   a. Extract all polygon vertices from component
   b. Collect unique x-coordinates and y-coordinates
   c. Add boundary padding
   d. Sort and deduplicate coordinates

2. BUILD Z GRID
   a. For each layer in LayerStack:
      - Add zmin to z_coords
      - Add zmin + thickness to z_coords
   b. Sort and deduplicate

3. REFINE GRID (Optional)
   a. Merge coordinates closer than min_grid_size
   b. Subdivide spans larger than max_grid_size

4. VOXELIZE
   a. Initialize voxel_map with background material (air)
   b. For each layer from bottom to top:
      - Get material ID for layer
      - Find z-range [k_start, k_end) for layer
      - For each voxel in z-range:
         - For each polygon on layer:
           - Test if voxel center is inside polygon
           - If inside, assign material ID
           - Apply mesh_order priority for overlaps

5. RETURN VoxelGrid
```

### 4.2 Grid Coordinate Extraction Details

#### 4.2.1 From Polygons

```python
def extract_grid_coordinates(polygons_per_layer):
    """Extract non-uniform grid coordinates from polygons."""
    x_coords = set()
    y_coords = set()

    for layer_tuple, polygons in polygons_per_layer.items():
        for polygon in polygons:
            # polygon is Nx2 numpy array
            x_coords.update(polygon[:, 0])
            y_coords.update(polygon[:, 1])

    return sorted(x_coords), sorted(y_coords)
```

#### 4.2.2 Grid Refinement

```python
def merge_close_coordinates(coords, min_size):
    """Merge coordinates closer than min_size."""
    if len(coords) < 2:
        return coords

    merged = [coords[0]]
    for coord in coords[1:]:
        if coord - merged[-1] >= min_size:
            merged.append(coord)
    return merged

def subdivide_large_gaps(coords, max_size):
    """Subdivide spans larger than max_size."""
    if len(coords) < 2:
        return coords

    result = [coords[0]]
    for i in range(len(coords) - 1):
        gap = coords[i + 1] - coords[i]
        if gap > max_size:
            n_points = int(np.ceil(gap / max_size))
            for j in range(1, n_points):
                result.append(coords[i] + j * gap / n_points)
        result.append(coords[i + 1])
    return result
```

### 4.3 Point-in-Polygon Testing

For efficient voxelization, we use the point-in-polygon test:

```python
def point_in_polygon(x, y, polygon):
    """Ray casting algorithm for point-in-polygon test."""
    n = len(polygon)
    inside = False
    j = n - 1

    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]

        if ((yi > y) != (yj > y)) and \
           (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i

    return inside
```

### 4.4 Optimized Voxelization

For large grids, optimize by:

1. **Spatial indexing**: Use R-tree or quadtree for polygons
2. **Batch processing**: Process multiple voxels together
3. **Scanline filling**: For axis-aligned polygons, use scanline algorithm
4. **GPU acceleration**: Parallel point-in-polygon tests

```python
def voxelize_layer_optimized(polygons, x_grid, y_grid, z_range, material_id):
    """Optimized voxelization for a layer."""
    # Build spatial index for polygons
    from rtree import RTree
    index = RTree()
    for i, poly in enumerate(polygons):
        bounds = poly.bounds  # (minx, miny, maxx, maxy)
        index.insert(i, bounds)

    # For each voxel, query polygons that might contain it
    for i in range(len(x_grid) - 1):
        for j in range(len(y_grid) - 1):
            x_center = (x_grid[i] + x_grid[i + 1]) / 2
            y_center = (y_grid[j] + y_grid[j + 1]) / 2

            # Query potentially intersecting polygons
            candidates = index.intersection((x_center, y_center, x_center, y_center))

            for idx in candidates:
                if point_in_polygon(x_center, y_center, polygons[idx]):
                    # Assign material for z_range
                    voxel_map[i, j, z_range[0]:z_range[1]] = material_id
                    break
```

---

## 5. Implementation with gdsfactory

### 5.1 Core Implementation

```python
import numpy as np
from dataclasses import dataclass
from gdsfactory.component import Component
from gdsfactory.technology import LayerStack, LayerLevel

@dataclass
class VoxelGrid:
    """Represents a non-uniform 3D voxel grid."""
    x_coords: np.ndarray
    y_coords: np.ndarray
    z_coords: np.ndarray
    voxel_map: np.ndarray
    material_map: dict[int, str]

    @property
    def nx(self) -> int:
        return len(self.x_coords) - 1

    @property
    def ny(self) -> int:
        return len(self.y_coords) - 1

    @property
    def nz(self) -> int:
        return len(self.z_coords) - 1

    def get_voxel_size(self, i: int, j: int, k: int) -> tuple[float, float, float]:
        dx = self.x_coords[i + 1] - self.x_coords[i]
        dy = self.y_coords[j + 1] - self.y_coords[j]
        dz = self.z_coords[k + 1] - self.z_coords[k]
        return dx, dy, dz

    def get_voxel_volume(self, i: int, j: int, k: int) -> float:
        dx, dy, dz = self.get_voxel_size(i, j, k)
        return dx * dy * dz


class NonUniformVoxelizer:
    """Creates non-uniform voxel representation of GDS components."""

    def __init__(
        self,
        component: Component,
        layer_stack: LayerStack,
        min_grid_size: float = 0.01,
        max_grid_size: float = 10.0,
        padding: float = 0.1,
    ):
        self.component = component
        self.layer_stack = layer_stack
        self.min_grid_size = min_grid_size
        self.max_grid_size = max_grid_size
        self.padding = padding
        self.polygons_per_layer = component.get_polygons_points(by="tuple")
        self.x_grid = None
        self.y_grid = None
        self.z_grid = None

    def _extract_xy_coordinates(self):
        """Extract unique coordinates from polygon vertices."""
        x_coords, y_coords = set(), set()

        for layer_tuple, polygons in self.polygons_per_layer.items():
            for polygon in polygons:
                x_coords.update(polygon[:, 0].tolist())
                y_coords.update(polygon[:, 1].tolist())

        # Add bounding box with padding
        bbox = self.component.dbbox()
        x_coords.add(bbox.left - self.padding)
        x_coords.add(bbox.right + self.padding)
        y_coords.add(bbox.bottom - self.padding)
        y_coords.add(bbox.top + self.padding)

        return np.array(sorted(x_coords), dtype=np.float64), \
               np.array(sorted(y_coords), dtype=np.float64)

    def build_xy_grid(self):
        """Build non-uniform XY grid from geometry."""
        x_arr, y_arr = self._extract_xy_coordinates()

        # Merge close coordinates
        x_arr = self._merge_close_coordinates(x_arr)
        y_arr = self._merge_close_coordinates(y_arr)

        # Subdivide large gaps
        x_arr = self._subdivide_large_gaps(x_arr)
        y_arr = self._subdivide_large_gaps(y_arr)

        self.x_grid, self.y_grid = x_arr, y_arr
        return x_arr, y_arr

    def _merge_close_coordinates(self, coords):
        """Merge coordinates closer than min_grid_size."""
        if len(coords) < 2:
            return coords
        merged = [coords[0]]
        for coord in coords[1:]:
            if coord - merged[-1] >= self.min_grid_size:
                merged.append(float(coord))
        return np.array(merged, dtype=np.float64)

    def _subdivide_large_gaps(self, coords):
        """Subdivide spans larger than max_grid_size."""
        if len(coords) < 2:
            return coords
        result = [coords[0]]
        for i in range(len(coords) - 1):
            gap = coords[i + 1] - coords[i]
            if gap > self.max_grid_size:
                n_points = int(np.ceil(gap / self.max_grid_size))
                for j in range(1, n_points):
                    result.append(float(coords[i] + j * gap / n_points))
            result.append(float(coords[i + 1]))
        return np.array(result, dtype=np.float64)

    def build_z_grid(self):
        """Build Z grid from layer stack."""
        z_coords = set()

        for level_name, level in self.layer_stack.layers.items():
            if level.zmin is not None and level.thickness is not None:
                z_coords.add(float(level.zmin))
                z_coords.add(float(level.zmin + level.thickness))

        z_arr = np.array(sorted(z_coords), dtype=np.float64)
        self.z_grid = z_arr
        return z_arr

    def _point_in_polygon(self, x, y, polygon):
        """Ray casting point-in-polygon test."""
        n = len(polygon)
        inside = False
        j = n - 1
        for i in range(n):
            xi, yi = polygon[i]
            xj, yj = polygon[j]
            if ((yi > y) != (yj > y)) and \
               (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                inside = not inside
            j = i
        return inside

    def _get_layer_tuple(self, level):
        """Extract layer tuple from LayerLevel."""
        from gdsfactory.pdk import get_layer_tuple

        layer = level.layer
        layer_tuple = None

        if hasattr(layer, 'layer'):
            layer_val = layer.layer
            if isinstance(layer_val, tuple):
                layer_tuple = layer_val
            else:
                try:
                    layer_tuple = get_layer_tuple(layer_val)
                except:
                    pass

        if layer_tuple is None and hasattr(level, 'derived_layer'):
            derived = level.derived_layer
            if hasattr(derived, 'layer'):
                try:
                    layer_tuple = get_layer_tuple(derived.layer)
                except:
                    pass

        return layer_tuple

    def fill_voxels(self, default_material="air"):
        """Fill voxel grid with materials based on layers."""
        if self.x_grid is None:
            self.build_xy_grid()
        if self.z_grid is None:
            self.build_z_grid()

        nx, ny, nz = len(self.x_grid) - 1, len(self.y_grid) - 1, len(self.z_grid) - 1

        # Initialize material map
        material_map = {0: default_material}
        material_id_counter = 1
        layer_materials = {}

        for level_name, level in self.layer_stack.layers.items():
            layer_tuple = self._get_layer_tuple(level)
            if layer_tuple is not None:
                material_name = level.material or level_name
                if material_name not in material_map.values():
                    material_map[material_id_counter] = material_name
                    layer_materials[layer_tuple] = material_id_counter
                    material_id_counter += 1
                else:
                    for mid, mname in material_map.items():
                        if mname == material_name:
                            layer_materials[layer_tuple] = mid
                            break

        # Initialize voxel array
        voxel_array = np.zeros((nx, ny, nz), dtype=np.int32)

        # Process layers in mesh_order
        sorted_layers = sorted(
            self.layer_stack.layers.items(),
            key=lambda x: x[1].mesh_order
        )

        for level_name, level in sorted_layers:
            layer_tuple = self._get_layer_tuple(level)
            if layer_tuple is None or layer_tuple not in self.polygons_per_layer:
                continue

            polygons = self.polygons_per_layer[layer_tuple]
            material_id = layer_materials.get(layer_tuple, 0)

            if material_id == 0:
                continue

            # Find z-range for this layer
            k_start = np.searchsorted(self.z_grid, level.zmin, side='left')
            k_end = np.searchsorted(self.z_grid, level.zmin + level.thickness, side='right')

            # Voxelize each XY plane
            for k in range(k_start, min(k_end, nz)):
                for i in range(nx):
                    for j in range(ny):
                        x_center = (self.x_grid[i] + self.x_grid[i + 1]) / 2
                        y_center = (self.y_grid[j] + self.y_grid[j + 1]) / 2

                        for polygon in polygons:
                            if self._point_in_polygon(x_center, y_center, polygon):
                                voxel_array[i, j, k] = material_id
                                break

        return VoxelGrid(self.x_grid, self.y_grid, self.z_grid, voxel_array, material_map)


def component_to_voxel_grid(
    component,
    layer_stack=None,
    min_grid_size=0.01,
    max_grid_size=10.0,
    padding=0.1,
    default_material="air"
):
    """Convert gdsfactory Component to non-uniform voxel grid."""
    if layer_stack is None:
        from gdsfactory.pdk import get_layer_stack
        layer_stack = get_layer_stack()

    voxelizer = NonUniformVoxelizer(
        component, layer_stack, min_grid_size, max_grid_size, padding
    )
    voxelizer.build_xy_grid()
    voxelizer.build_z_grid()
    return voxelizer.fill_voxels(default_material)
```

### 5.2 Handling Diagonal Edges (Advanced)

```python
class DiagonalAwareVoxelizer(NonUniformVoxelizer):
    """Extended voxelizer with diagonal edge handling."""

    def _find_diagonal_edges(self, polygon):
        """Identify 45-degree diagonal edges in polygon."""
        diagonal_edges = []
        n = len(polygon)

        for i in range(n):
            j = (i + 1) % n
            x1, y1 = polygon[i]
            x2, y2 = polygon[j]

            dx = abs(x2 - x1)
            dy = abs(y2 - y1)

            # Check for 45-degree edges
            if dx > 0 and abs(dx - dy) < 1e-10:
                diagonal_edges.append((i, j, (x1, y1), (x2, y2)))

        return diagonal_edges

    def _refine_grid_for_diagonal(self, polygon, x_grid, y_grid):
        """Add grid refinement points for diagonal edges."""
        new_x = set()
        new_y = set()

        diagonal_edges = self._find_diagonal_edges(polygon)

        for _, _, (x1, y1), (x2, y2) in diagonal_edges:
            # Find grid crossings
            for x in x_grid:
                if min(x1, x2) < x < max(x1, x2):
                    t = (x - x1) / (x2 - x1)
                    y_intersect = y1 + t * (y2 - y1)
                    new_y.add(y_intersect)

            for y in y_grid:
                if min(y1, y2) < y < max(y1, y2):
                    t = (y - y1) / (y2 - y1)
                    x_intersect = x1 + t * (x2 - x1)
                    new_x.add(x_intersect)

        return list(new_x), list(new_y)

    def build_xy_grid(self):
        """Build XY grid with diagonal edge refinement."""
        # First pass: standard coordinate extraction
        x_arr, y_arr = self._extract_xy_coordinates()

        # Second pass: refine for diagonals
        for layer_tuple, polygons in self.polygons_per_layer.items():
            for polygon in polygons:
                dx, dy = self._refine_grid_for_diagonal(polygon, x_arr, y_arr)
                x_arr = np.concatenate([x_arr, dx])
                y_arr = np.concatenate([y_arr, dy])

        x_arr = np.unique(x_arr)
        y_arr = np.unique(y_arr)
        x_arr.sort()
        y_arr.sort()

        # Apply merge and subdivide
        x_arr = self._merge_close_coordinates(x_arr)
        y_arr = self._merge_close_coordinates(y_arr)
        x_arr = self._subdivide_large_gaps(x_arr)
        y_arr = self._subdivide_large_gaps(y_arr)

        self.x_grid, self.y_grid = x_arr, y_arr
        return x_arr, y_arr
```

---

## 6. Example Usage

### 6.1 Basic Voxelization

```python
import gdsfactory as gf
from gdsfactory.gpdk import PDK

# Activate PDK and create component
PDK.activate()
component = gf.components.straight(length=10, width=0.5)

# Get layer stack
layer_stack = PDK.layer_stack

# Create voxel grid
voxel_grid = component_to_voxel_grid(
    component,
    layer_stack=layer_stack,
    min_grid_size=0.05,
    max_grid_size=1.0,
    padding=1.0
)

print(f"Grid dimensions: {voxel_grid.nx} x {voxel_grid.ny} x {voxel_grid.nz}")
print(f"Total voxels: {voxel_grid.nx * voxel_grid.ny * voxel_grid.nz}")
print(f"Materials: {voxel_grid.material_map}")
```

### 6.2 Multi-Layer Device

```python
import gdsfactory as gf
from gdsfactory.gpdk import PDK
from gdsfactory.components.coupler import coupler

PDK.activate()
component = coupler()

# Voxelize with full layer stack
voxel_grid = component_to_voxel_grid(
    component,
    layer_stack=PDK.layer_stack,
    min_grid_size=0.02
)

# Analyze voxel volumes by material
for material_id, material_name in voxel_grid.material_map.items():
    volume = voxel_grid.get_material_volume(material_id)
    print(f"{material_name}: {volume:.4f} um³")
```

---

## 7. Performance Considerations

### 7.1 Complexity Analysis

| Operation | Time Complexity | Space Complexity |
|----------|-----------------|------------------|
| Grid extraction | O(P × V) | O(X + Y) |
| Z-grid construction | O(L) | O(Z) |
| Point-in-polygon | O(P) per voxel | - |
| Full voxelization | O(Nx × Ny × Nz × P × V) | O(Nx × Ny × Nz) |

Where:
- P = number of polygons
- V = vertices per polygon (average)
- Nx, Ny, Nz = grid dimensions
- L = number of layers

### 7.2 Optimization Strategies

1. **Spatial indexing**: R-tree for polygon queries
2. **Scanline filling**: For axis-aligned polygons
3. **GPU parallelization**: Massively parallel point-in-polygon
4. **Hierarchical refinement**: Octree-style approach

---

## 8. Applications

### 8.1 Device Simulation
- Finite element analysis with adaptive meshing
- Eigenmode solvers with non-uniform discretization
- Thermal analysis with material-specific resolution

### 8.2 Additive Manufacturing
- 3D printing with variable voxel resolution
- Voronoi-based multi-material printing
- Fabricated device accuracy prediction

### 8.3 Visualization
- Level-of-detail rendering
- Interactive exploration of large devices
- Cross-section analysis

### 8.4 Quality Assurance
- Critical dimension measurement
- Pattern fidelity analysis
- Manufacturing yield prediction

---

## 9. References

### 9.1 Algorithm References

1. **Bresenham's Line Algorithm**
   - Bresenham, J.E. (1965). "Algorithm for computer control of a digital plotter"
   - Wikipedia: https://en.wikipedia.org/wiki/Bresenham%27s_line_algorithm

2. **Conservative Rasterization**
   - NVIDIA GPU Gems 2, Chapter 42: "Conservative Rasterization"
   - https://developer.nvidia.com/gpugems/gpugems2/part-v-image-oriented-computing/chapter-42-conservative-rasterization

3. **Point-in-Polygon Algorithms**
   - Hormann, K., & Agathos, A. (2001). "The point in polygon problem for arbitrary polygons"

### 9.2 Voxelization Literature

4. **Fast Parallel Surface and Solid Voxelization on GPUs**
   - ACM SIGGRAPH Asia 2010
   - https://dl.acm.org/doi/10.1145/1866158.1866201

5. **Voxelization Algorithms and Data Structures: A Review**
   - PMC/NLM: https://pmc.ncbi.nlm.nih.gov/articles/PMC8707769/

6. **An Accurate Method for Voxelizing Polygon Meshes**
   - UTK EECS: https://web.eecs.utk.edu/~huangj/papers/polygon.pdf

### 9.3 3D Reconstruction

7. **Real-time 3D Reconstruction at Scale using Voxel Hashing**
   - Nießner et al., ACM SIGGRAPH Asia 2013

8. **Corner-Point-Grid-Based Voxelization Method**
   - Journal of Visualization: https://link.springer.com/article/10.1007/s12650-017-0433-7

### 9.4 Conservative Voxelization

9. **Conservative Voxelization PDF**
   - https://wo1fsea.github.io/files/About_NavMesh/P1_Conservative_voxelization.pdf

### 9.5 GDS and Photonics

10. **gdsfactory Documentation**
    - https://gdsfactory.github.io/gdsfactory/

11. **KLayout Database**
    - https://www.klayout.de/db.html

12. **Transvoxel Algorithm for Terrain**
    - https://transvoxel.org/Lengyel-VoxelTerrain.pdf

---

## 10. Conclusion

Non-uniform voxelization provides an efficient and accurate approach for converting GDS device layouts into discretized 3D representations. By aligning grid coordinates with geometric features, the method achieves:

1. **Memory efficiency**: Coarser voxels in homogeneous regions
2. **Boundary accuracy**: Grid-aligned edges eliminate approximation errors
3. **Material preservation**: Clear material boundaries based on layer definitions
4. **Scalability**: Adaptive resolution based on local feature complexity

The special handling of 45-degree diagonal elements through intersection-point refinement ensures accurate representation of Manhattan-style routing common in photonic integrated circuits.

The implementation leverages gdsfactory's existing geometric processing capabilities, including polygon extraction, layer stack management, and the underlying kfactory/klayout.db geometry kernel, providing a robust foundation for voxelization workflows in semiconductor and photonic device engineering.

---

*Report generated for non-uniform voxelization analysis project*
*Author: MiniMax Agent*
*Date: 2026-03-27*
