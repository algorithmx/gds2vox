# Report 1: Core GDS Processing Capabilities in gdsfactory

## Executive Summary

This report provides a comprehensive analysis of the core geometric and topological processing capabilities in the **gdsfactory** library for GDS (Graphic Data System) format handling. The analysis focuses on the code responsible for geometry manipulation, excluding pure GDS parsing functionality.

## 1. Architecture Overview

### 1.1 Core Dependencies

The gdsfactory library builds upon several key geometric processing engines:

- **KLayout (kfactory/kdb)**: The foundational C++ geometry engine providing:
  - `kdb.Region`: High-performance boolean operations on polygon collections
  - `kdb.Polygon`/`kdb.DPolygon`: Polygon representation in integer and double precision
  - `kdb.DSimplePolygon`: Simplified polygon geometry
  - Spatial indexing and hierarchical shape traversal

- **Shapely**: Pythonic computational geometry for:
  - Polygon validation and repair
  - Advanced geometric predicates
  - STL/mesh export preparation

- **Trimesh**: 3D mesh generation and manipulation for:
  - Polygon extrusion
  - STL export
  - 3D scene composition

### 1.2 Module Structure

```
gdsfactory/
├── component.py          # Core geometric container (Component class)
├── functions.py          # Geometric utility functions
├── boolean.py            # Boolean operations interface
├── export/
│   ├── to_3d.py         # 3D scene generation
│   └── to_stl.py        # STL export functionality
├── technology/
│   ├── layer_stack.py   # Layer stack and 3D extrusion definitions
│   └── layer_views.py   # Layer visualization properties
└── routing/             # Path generation and manipulation
```

## 2. Core Geometric Processing Components

### 2.1 Component Class - The Geometric Canvas

The `Component` class (inheriting from `ProtoKCell`) serves as the primary container for geometric data:

**Key Geometric Operations:**

```python
# Polygon Management
add_polygon(points, layer)           # Add polygon to specific layer
get_polygons(merge=False)            # Extract polygons per layer
get_polygons_points()                # Get polygon vertices as numpy arrays
get_region(layer, merge=False)       # Get kdb.Region for boolean operations

# Hierarchical Operations  
begin_shapes_rec(layer)              # Recursive shape traversal
get_polygons_points(by="tuple")      # Extract with coordinate transformation

# Bounding Box Queries
bbox_np()                            # Bounding box as numpy array
dbbox()                              # KLayout DBox in database units
```

### 2.2 Boolean Operations Engine

Located in `component.py` (lines 100-135) and `boolean.py`, the boolean system provides:

```python
# Core Boolean Functions
def boolean_or(region1, region2)     # Union operation
def boolean_not(region1, region2)    # Subtraction (A - B)
def boolean_xor(region1, region2)    # Symmetric difference
def boolean_and(region1, region2)    # Intersection

# Operation Registry
boolean_operations = {
    "or": boolean_or,    "|": boolean_or,
    "not": boolean_not,  "-": boolean_not,
    "^": boolean_xor,    "xor": boolean_xor,
    "&": boolean_and,    "and": boolean_and,
    "A-B": boolean_not,
}
```

**Implementation Detail**: Operations use KLayout's `kdb.Region` which provides optimized plane-sweep algorithms for complex polygon sets.

### 2.3 Layer Stack and 3D Extrusion System

The `LayerStack` class (`technology/layer_stack.py`) defines the vertical dimension:

```python
class LayerLevel(BaseModel):
    name: str                    # Layer identifier
    layer: BroadLayer           # GDS layer reference
    thickness: float            # Z-extent in micrometers
    zmin: float                 # Bottom Z position
    sidewall_angle: float       # Etch angle from vertical
    z_to_bias: tuple            # Variable width vs height profile
    mesh_order: int             # Material priority for overlaps
```

**Derived Layers**: Support for boolean-computed layers:
```python
# Layer composition operations
layer_core - layer_deep_etch       # Etch subtraction
layer_shallow_etch & layer_core    # Intersection for partial etch
```

### 2.4 Polygon Extraction and Processing

The `get_polygons_points()` function (`functions.py`, lines 187-232) demonstrates the coordinate extraction pipeline:

```python
def get_polygons_points(component, merge=False, scale=None):
    # 1. Extract polygons via kdb.Region traversal
    # 2. Convert to simple polygons (convex decomposition if needed)
    # 3. Transform to micrometer coordinates (dbu conversion)
    # 4. Return as numpy arrays for further processing
```

### 2.5 Path and Routing Geometry

The routing system generates Manhattan and all-angle paths:

**Manhattan Routing** (`routing/route_bundle.py`):
- Axis-aligned segments (0deg, 90deg, 180deg, 270deg)
- Automatic corner insertion
- S-bend smoothing

**All-Angle Routing** (`routing/route_bundle_all_angle.py`):
- Arbitrary angle support
- Euler bend interpolation
- Diagonal segment handling

## 3. Geometric Data Flow for 3D Conversion

### 3.1 GDS to STL Pipeline

```
Component (2D GDS)
    | get_polygons_points()
Layer-separated polygons (XY coordinates)
    | layer_stack.get_component_with_derived_layers()
Derived layer computation (boolean operations)
    | shapely.Polygon conversion
Validated polygon geometry
    | trimesh.creation.extrude_polygon()
3D meshes per layer
    | apply_translation(zmin)
Z-positioned 3D geometry
    | Export
STL files per layer
```

### 3.2 Key Code: to_stl.py

```python
def to_stl(component, filepath, layer_stack):
    # 1. Compute derived layers (etch operations)
    component_with_booleans = layer_stack.get_component_with_derived_layers(component)

    # 2. Extract polygons per layer
    polygons_per_layer = component_with_booleans.get_polygons_points()

    # 3. Extrude each layer
    for level in layer_stack.layers.values():
        polygons = polygons_per_layer[layer_index]
        for polygon in polygons:
            p = shapely.geometry.Polygon(polygon)
            mesh = trimesh.creation.extrude_polygon(p, height=thickness)
            mesh.apply_translation((0, 0, zmin))
```

## 4. Topology Handling

### 4.1 Hierarchical Structure

Components maintain parent-child relationships through:
- `kdb.Cell.called_cells()`: References to child cells
- `DInstance`/`VInstance`: Transformation-aware references
- Recursive shape traversal via `begin_shapes_rec()`

### 4.2 Port Topology

```python
class Port:
    name: str
    center: (x, y)           # Position in micrometers
    width: float            # Port width
    orientation: float      # Angle in degrees
    layer: LayerSpec        # Associated GDS layer
    cross_section: CrossSection  # Width/offset profile
```

## 5. Conclusion

The gdsfactory library provides a robust foundation for GDS geometric processing through:

1. **KLayout Integration**: High-performance boolean operations and polygon manipulation
2. **Layer Stack Abstraction**: Clean separation of 2D layout and 3D process
3. **Flexible Extraction**: Multiple polygon query modes (by index, name, tuple)
4. **3D Pipeline**: Complete path from 2D GDS to 3D meshes via trimesh

The architecture is well-suited for extension to voxelization, with the key entry points being:
- `get_polygons_points()` for 2D geometry extraction
- `LayerStack` for Z-dimension discretization
- `boolean_operations` for layer composition

---
*Repository: https://github.com/gdsfactory/gdsfactory*
