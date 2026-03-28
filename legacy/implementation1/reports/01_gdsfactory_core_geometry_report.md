---
AIGC:
    ContentProducer: Minimax Agent AI
    ContentPropagator: Minimax Agent AI
    Label: AIGC
    ProduceID: "00000000000000000000000000000000"
    PropagateID: "00000000000000000000000000000000"
    ReservedCode1: 3045022100a9fad08cc6781c2935925a5d664b077f4466085a72ef7c2b62bc39d6078510f002200d1e16583614fb98518b98328da1fe74e6cf1946678472ee32ea228183f4477d
    ReservedCode2: 304402207887a883c181e9d621993b54790aca5fa0e07992751c3ad73b302b13dc4864f30220076e88a56309565a3f39936fac4a25f66f24e27ac1c67676ec08b7657e73a6e1
---

# gdsfactory Core Geometric and Topology Processing Code Analysis

## Executive Summary

This report provides a comprehensive analysis of the core geometric and topology handling code within the gdsfactory library. The gdsfactory library is a Python-based open-source framework for designing and fabricating photonic integrated circuits (PICs). At its core, gdsfactory provides sophisticated capabilities for processing GDS II format files, which are the industry standard for representing planar geometric shapes in semiconductor and photonic device manufacturing.

The repository contains extensive code for polygon manipulation, path handling, boolean operations, layer management, and 3D extrusion - all essential capabilities for converting 2D GDS layouts into volumetric representations suitable for device simulation, 3D printing, and manufacturing verification.

---

## 1. Introduction

### 1.1 Background

GDS II (Graphic Data System II) is a binary file format for representing planar geometric shapes, polygons, and their associated properties. It has been the de facto standard for chip fabrication masks since its introduction by Calma in the 1970s. The gdsfactory library bridges the gap between the GDS format and modern Python-based photonic design workflows.

### 1.2 Scope of Analysis

This report focuses on identifying and documenting the **geometric processing code** within gdsfactory, specifically excluding GDS parsing functionality (which is handled by the underlying kfactory and klayout.db libraries). The analysis encompasses:

- Component and polygon representation
- Path geometry and transformations
- Boolean operations on polygons
- Layer stack and 3D extrusion
- Grid snapping and coordinate handling
- Export capabilities (STL, 3D scenes)

---

## 2. Repository Structure Overview

### 2.1 Top-Level Directory Structure

```
gdsfactory/
├── gdsfactory/                 # Main package
│   ├── component.py             # Core Component class (55KB)
│   ├── path.py                 # Path geometry handling (72KB)
│   ├── cross_section.py        # Cross-section definitions (106KB)
│   ├── component_layout.py      # Layout helper functions
│   ├── snap.py                 # Grid snapping utilities
│   ├── grid.py                 # Component grid layouts
│   ├── functions.py            # Geometry utility functions
│   ├── export/                 # Export functionality
│   │   ├── to_stl.py           # STL export
│   │   ├── to_3d.py            # 3D scene generation
│   │   └── to_np.py            # NumPy export
│   ├── technology/             # Technology layer definitions
│   │   ├── layer_stack.py      # Layer stack management
│   │   └── layer_views.py      # Layer visualization
│   ├── read/                   # Import functionality
│   └── generic_tech/           # Generic technology definitions
└── samples/                   # Example components
```

### 2.2 Key Dependencies

The gdsfactory library leverages several critical dependencies for geometric processing:

- **kfactory (kf)**: A comprehensive geometry kernel built on klayout.db, providing polygon operations, boolean operations, and spatial queries
- **klayout.db (kdb)**: The database backend from KLayout, handling GDS parsing and low-level geometry
- **shapely**: For advanced polygon operations and geometric computations
- **trimesh**: For 3D mesh generation and manipulation
- **numpy**: For array-based geometric computations

---

## 3. Core Component Architecture

### 3.1 Component Class (component.py)

The `Component` class is the fundamental building block in gdsfactory. It represents a canvas where geometric elements are placed. Key geometric processing methods include:

#### 3.1.1 Polygon Management

```python
def add_polygon(
    self,
    points: _PolygonPoints,
    layer: LayerSpec
) -> kdb.Shape | None
```

This method accepts multiple polygon representations:
- NumPy arrays of coordinates
- kdb.Polygon, kdb.DPolygon, kdb.DSimplePolygon
- kdb.Region objects

#### 3.1.2 Polygon Extraction Methods

```python
def get_polygons(
    self,
    merge: bool = False,
    by: Literal["index", "name", "tuple"] = "index",
    layers: LayerSpecs | None = None,
    smooth: float | None = None,
) -> dict[tuple[int, int] | str | int, list[kf.kdb.Polygon]]
```

This method returns a dictionary mapping layer identifiers to lists of polygons. The `merge` parameter enables merging overlapping polygons, while `smooth` applies simplification.

```python
def get_polygons_points(
    self,
    merge: bool = False,
    scale: float | None = None,
    by: Literal["index", "name", "tuple"] = "index",
    layers: LayerSpecs | None = None,
) -> dict[int | str | tuple[int, int], list[npt.NDArray[np.floating[Any]]]]
```

Returns polygon vertices as NumPy arrays, enabling direct manipulation.

#### 3.1.3 Region Operations

```python
def get_region(
    self,
    layer: LayerSpec,
    merge: bool = False,
    smooth: float | None = None
) -> kdb.Region
```

Returns a kdb.Region object, which supports efficient boolean operations.

### 3.2 Bounding Box Operations

```python
def bbox_np(self) -> npt.NDArray[np.float64]
    """Returns bounding box as numpy array [[xmin, ymin], [xmax, ymax]]"""

def area(self, layer: LayerSpec) -> float
    """Returns the area of the component in um²"""
```

---

## 4. Path Geometry (path.py)

### 4.1 Path Class Architecture

The `Path` class represents parametric curves that can be extruded with cross-sections to create 3D structures. Key features include:

#### 4.1.1 Point Management

```python
class Path:
    points: npt.NDArray[np.floating[Any]]  # Array of (x, y) coordinates
    start_angle: float                      # Initial tangent direction
    end_angle: float                        # Final tangent direction
    info: dict[str, Any]                    # Metadata
```

#### 4.1.2 Path Construction

```python
def append(
    self,
    path: npt.NDArray[np.floating[Any]] | Path | list[Path] | list[tuple[float, float]],
) -> Path
```

The append method enables path concatenation with automatic angle matching.

#### 4.1.3 Offset Operations

```python
def offset(
    self,
    offset: float | Callable[[float], float] = 0
) -> Path
```

Creates offset curves, supporting both constant and variable-width paths.

#### 4.1.4 Path Transformation

```python
def transform(
    self,
    trans: kdb.Trans | kdb.DTrans | kdb.ICplxTrans | kdb.DCplxTrans,
) -> Any
```

Applies geometric transformations including rotation, translation, scaling, and mirroring.

### 4.2 Geometric Utilities (component_layout.py)

#### 4.2.1 Point Rotation

```python
def rotate_points(
    points: npt.NDArray[np.floating[Any]],
    angle: float = 45,
    center: Coordinate = (0, 0),
) -> npt.NDArray[np.floating[Any]]
```

Rotates points around a centerpoint.

#### 4.2.2 Point Reflection

```python
def reflect_points(
    points: npt.NDArray[np.floating[Any]],
    p1: Coordinate = (0, 0),
    p2: Coordinate = (1, 0),
) -> npt.NDArray[np.floating[Any]]
```

Reflects points across a line defined by two points.

---

## 5. Boolean Operations

### 5.1 Component-level Boolean Operations (component.py)

```python
def boolean(
    self,
    component: ComponentSpec,
    operation: Literal["not", "and", "or", "xor"] = "not",
    layer: LayerSpec | None = None,
    **kwargs,
) -> Component
```

Performs boolean operations between components on specified layers.

### 5.2 Region-based Boolean Operations (component.py)

```python
# Helper functions for boolean operations on regions
def boolean_or(region1: kdb.Region, region2: kdb.Region) -> kdb.Region:
    return (region1.__or__(region2)).merge()

def boolean_not(region1: kdb.Region, region2: kdb.Region) -> kdb.Region:
    return kdb.Region.__sub__(region1, region2)

def boolean_xor(region1: kdb.Region, region2: kdb.Region) -> kdb.Region:
    return kdb.Region.__xor__(region1, region2)

def boolean_and(region1: kdb.Region, region2: kdb.Region) -> kdb.Region:
    return kdb.Region.__and__(region1, region2)
```

### 5.3 Layer-level Boolean Operations (layer_stack.py)

The layer stack system supports logical layer combinations:

```python
class DerivedLayer(AbstractLayer):
    """Derived layer from boolean operations."""
    layer1: DerivedLayer | LogicalLayer
    layer2: DerivedLayer | LogicalLayer
    operation: Literal["and", "&", "or", "|", "xor", "^", "not", "-"]
```

Example from the generic layer stack:

```python
core=LayerLevel(
    layer=layer_core - layer_deep_etch - layer_shallow_etch,  # Boolean NOT
    thickness=thickness_wg,
    zmin=0.0,
    material="si",
    mesh_order=2,
)
```

---

## 6. Grid and Snapping Operations (snap.py)

### 6.1 Grid Snapping

```python
def snap_to_grid(
    x: float | Sequence[float] | npt.NDArray[np.floating[Any]],
    nm: int | None = None,
    grid_factor: int = 1,
) -> _T | float
```

Snaps coordinates to a specified grid resolution (typically 1nm for GDS).

```python
def assert_on_grid(
    x: Value,
    nm: int | None = None,
    grid_factor: int = 1,
) -> None
```

Validates that values are on the grid, raising ValueError if not.

### 6.2 Grid Checking

```python
def is_on_grid(
    x: Value,
    nm: int | None = None,
    grid_factor: int = 1,
) -> bool
```

Checks if coordinates are aligned to the grid.

---

## 7. Layer Stack and 3D Extrusion

### 7.1 LayerStack Architecture (technology/layer_stack.py)

The `LayerStack` class manages the vertical structure of a device, mapping 2D layers to 3D volumes.

```python
class LayerLevel(BaseModel):
    """Level for 3D LayerStack."""
    name: str | None = None
    layer: BroadLayer                          # GDS layer reference
    derived_layer: LogicalLayer | None = None  # For derived layers

    # Extrusion rules
    thickness: float                           # Layer thickness in um
    thickness_tolerance: float | None = None
    zmin: float                                # Height position in um
    zmin_tolerance: float | None = None

    # Sidewall geometry
    sidewall_angle: float = 0.0               # Degrees from normal
    sidewall_angle_tolerance: float | None = None
    width_to_z: float = 0.0                    # Reference for sidewall

    # Advanced extrusion
    z_to_bias: tuple[list[float], list[float]] | None = None  # Bias curves
    bias: tuple[float, float] | float | None = None            # Size offset

    # Material and mesh
    mesh_order: int = 3                        # Priority in overlapping regions
    material: str | None = None                # Material name
    info: dict[str, Any] = Field(default_factory=dict)
```

### 7.2 Generic Layer Stack Example

```python
core=LayerLevel(
    layer=layer_core - layer_deep_etch - layer_shallow_etch,
    thickness=220e-3,          # 220nm
    zmin=0.0,
    material="si",
    mesh_order=2,
    sidewall_angle=10,         # 10° from vertical
    width_to_z=0.5,            # Taper reference at midpoint
)
```

### 7.3 3D Scene Generation (export/to_3d.py)

```python
def to_3d(
    component: Component,
    layer_views: LayerViews | str | PathType | None = None,
    layer_stack: LayerStack | None = None,
    exclude_layers: LayerSpecs | None = None,
) -> Scene
```

Key steps in 3D generation:

1. Extract polygons per layer using `component.get_polygons_points(merge=True)`
2. Create shapely.Polygon from coordinates
3. Extrude polygons using trimesh:
   ```python
   mesh = trimesh.creation.extrude_polygon(p, height=height)
   mesh.apply_translation((0, 0, zmin))
   ```
4. Apply layer colors from LayerViews
5. Concatenate meshes into a Scene

### 7.4 STL Export (export/to_stl.py)

```python
def to_stl(
    component: Component,
    filepath: PathType,
    layer_stack: LayerStack | None = None,
    exclude_layers: LayerSpecs | None = None,
    hull_invalid_polygons: bool = False,
    scale: float | None = None,
) -> None
```

Features:
- Exports per-layer STL files
- Handles invalid polygons (uses convex hull if needed)
- Optional scaling for different units

---

## 8. Polygon Processing Functions (functions.py)

### 8.1 Polygon Area and Sign

```python
def sign_shape(pts: npt.NDArray[np.floating[Any]]) -> float:
    """Returns signed area of polygon (positive = CCW, negative = CW)."""
    pts2 = np.roll(pts, 1, axis=0)
    dx = pts2[:, 0] - pts[:, 0]
    y = pts2[:, 1] + pts[:, 1]
    return float(np.sign((dx * y).sum()))

def area(pts: npt.NDArray[np.floating[Any]]) -> float:
    """Returns absolute area of polygon."""
    pts2 = np.roll(pts, 1, axis=0)
    dx = pts2[:, 0] - pts[:, 0]
    y = pts2[:, 1] + pts[:, 1]
    return float(np.sum(dx * y) / 2)
```

### 8.2 Curvature Computation

```python
def curvature(
    points: npt.NDArray[np.floating[Any]],
    t: npt.NDArray[np.floating[Any]]
) -> npt.NDArray[np.floating[Any]]:
    """Computes curvature at each point of a parametric curve.

    Formula: κ = (x' y'' - x'' y') / (x'² + y'²)^(3/2)
    """
```

### 8.3 Point-in-Polygon Detection

```python
def get_point_inside(
    component_or_instance: Component | ComponentReference,
    layer: LayerSpec
) -> npt.NDArray[np.floating[Any]]:
    """Returns a point guaranteed to be inside the component."""
```

---

## 9. Technology Layer Definitions

### 9.1 Layer Map (generic_tech/layer_map.py)

Defines standard GDS layer numbers used in the generic technology:

```python
class LAYER(Enum):
    WAFER = (100, 0)       # Substrate/wafer
    WG = (1, 0)            # Waveguide core
    WGN = (2, 0)           # Nitride waveguide
    SLAB150 = (2, 1)       # 150nm slab
    SLAB90 = (2, 2)        # 90nm slab
    DEEP_ETCH = (6, 0)     # Deep etch
    SHALLOW_ETCH = (5, 0)  # Shallow etch
    M1 = (3, 0)            # Metal 1
    M2 = (4, 0)            # Metal 2
    M3 = (5, 0)            # Metal 3
    VIAC = (3, 1)          # Via to metal1
    VIA1 = (4, 1)          # Via to metal2
    VIA2 = (5, 1)          # Via to metal3
```

### 9.2 Layer Views (technology/layer_views.py)

Manages visual representation of layers for KLayout and other viewers.

---

## 10. Geometric Data Structures

### 10.1 Polygon Representation

gdsfactory uses a multi-format approach for polygon data:

1. **Internal**: kdb.Polygon (native KLayout format)
2. **Points**: NumPy arrays `npt.NDArray[np.floating[Any]]` shape `(N, 2)`
3. **Geometry**: shapely.Polygon for advanced operations
4. **Mesh**: trimesh.Trimesh for 3D visualization

### 10.2 Type Aliases

```python
_PolygonPoints: TypeAlias = """npt.NDArray[np.floating[Any]] |
                              kdb.Polygon | kdb.DPolygon |
                              kdb.DSimplePolygon | kdb.Region |
                              Coordinates"""

BroadLayer: TypeAlias = """LogicalLayer | DerivedLayer |
                          int | str | tuple[int, int] | LayerEnum"""
```

---

## 11. Key Processing Workflows

### 11.1 Polygon-to-Mesh Pipeline

```
GDS Component
    ↓
get_polygons_points() → NumPy point arrays
    ↓
shapely.geometry.Polygon() → Shapely polygons
    ↓
trimesh.creation.extrude_polygon() → 3D meshes
    ↓
Scene/Mesh export (STL, GLTF)
```

### 11.2 Boolean Operation Pipeline

```
Component A + Component B
    ↓
get_region() → kdb.Region (per layer)
    ↓
boolean_* operations → Combined region
    ↓
shapes().insert() → New component
```

### 11.3 Layer Stack Processing

```
Layer Level Definition
    ↓
layer.get_shapes(component) → kdb.Region
    ↓
Extract polygons at zmin
    ↓
Extrude to thickness
    ↓
Merge with mesh_order priority
```

---

## 12. Important Implementation Details

### 12.1 Coordinate Systems

- **GDS units**: Database units (dbu), typically 1nm = 1e-3 µm
- **User units**: Micrometers (µm)
- **Conversion**: `dbu = kcl.dbu` (from KLayout cell)

### 12.2 Polygon Winding

The library preserves polygon winding direction, which affects:
- Boolean operation results
- Point-in-polygon tests
- Visual rendering

### 12.3 Merging Behavior

Polygon merging is critical for:
- Combining overlapping geometries
- Preparing for export
- Simplifying topology

### 12.4 Grid Resolution

The default grid resolution is 1nm, ensuring compatibility with standard GDS processing tools while maintaining geometric precision.

---

## 13. Summary

The gdsfactory library provides a comprehensive geometric and topology processing framework built on robust underlying libraries (kfactory, klayout.db, shapely, trimesh). Key architectural components include:

| Component | Purpose | Key Classes/Functions |
|-----------|---------|----------------------|
| component.py | Core geometry container | Component, get_polygons, get_region |
| path.py | Parametric curves | Path, offset, transform |
| layer_stack.py | 3D layer definition | LayerLevel, LayerStack, DerivedLayer |
| snap.py | Grid operations | snap_to_grid, assert_on_grid |
| functions.py | Polygon utilities | area, sign_shape, curvature |
| export/to_3d.py | 3D generation | to_3d, extrude_polygon |
| export/to_stl.py | STL export | to_stl |

The separation between geometric representation (polygons, paths) and technology definition (layer stack) enables flexible 3D reconstruction while maintaining compatibility with the GDS format's 2D nature.

---

## References

1. gdsfactory GitHub Repository: https://github.com/gdsfactory/gdsfactory
2. KLayout Database Documentation: https://www.klayout.de/db.html
3. kfactory Library: https://github.com/kfengine/kfactory
4. Shapely Documentation: https://shapely.readthedocs.io/
5. Trimesh Documentation: https://trimsh.org/
6. GDS II Format Specification

---

*Report generated for non-uniform voxelization analysis project*
*Author: MiniMax Agent*
*Date: 2026-03-27*
