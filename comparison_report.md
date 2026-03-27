# GDS Voxelizer Implementation Comparison Report

**Date:** 2026-03-27  
**Purpose:** Compare two implementations of non-uniform GDS voxelization to inform a balanced final implementation

---

## Executive Summary

This report compares two independent implementations of a GDS (Graphic Data System) non-uniform voxelizer, both designed to convert 2D GDS layouts into 3D voxel representations. While both implementations share the same core concept—using non-uniform grids aligned with geometric features—they differ significantly in architecture, feature sets, and integration approaches with the gdsfactory ecosystem.

| Aspect | Implementation 1 | Implementation 2 |
|--------|------------------|------------------|
| **Main File** | `voxelizer.py` (668 lines) | `gdsfactory_voxelization_complete.py` (425 lines) |
| **Architecture** | Two-class hierarchy | Single consolidated class |
| **Diagonal Handling** | Grid intersection refinement | Sampling-based detection |
| **RSFQ Test** | Custom KLayout loader | Native gdsfactory import |
| **Layer Stack** | Dictionary-based config | Native `LayerStack` objects |
| **Serialization** | NPZ + NPY formats | NumPy export only |

---

## 1. Architecture Comparison

### 1.1 Class Hierarchy

**Implementation 1** uses an inheritance-based design:

```
NonUniformVoxelizer (base class)
    ├── Core grid building logic
    ├── Point-in-polygon testing
    └── Material mapping
    
DiagonalAwareVoxelizer (extends base)
    ├── Grid intersection for diagonals
    └── Two-pass coordinate extraction
```

**Implementation 2** uses a single consolidated class:

```
NonUniformVoxelizer
    ├── Integrated diagonal handling via sampling
    ├── Configurable threshold parameters
    └── Unified grid generation
```

**Analysis:**
- Implementation 1's inheritance allows clear separation of concerns but may be overkill if diagonal handling is always desired
- Implementation 2's unified approach is simpler but mixes concerns
- **Recommendation:** Consider a strategy pattern or configuration-based approach for the final implementation

### 1.2 Data Structures

Both implementations share similar `VoxelGrid` dataclass structure:

| Feature | Impl 1 | Impl 2 |
|---------|--------|--------|
| `x/y/z_coords` | ✓ | ✓ |
| `voxel_map` | ✓ | ✓ |
| `material_map` | ✓ | ✓ |
| `layer_map` | ✗ | ✓ (optional) |
| `shape` property | manual | computed |
| `num_filled_voxels` | ✗ | ✓ |

**Analysis:**
- Implementation 2 tracks filled voxel count, useful for sparse representation analysis
- Implementation 1 has more comprehensive volume calculation methods
- **Recommendation:** Combine both feature sets in final implementation

---

## 2. Grid Generation Algorithms

### 2.1 XY Grid Construction

**Implementation 1 - Two-Pass Extraction:**
```python
# First pass: standard coordinate extraction
x_arr, y_arr = self._extract_xy_coordinates()

# Second pass: refine for diagonals (DiagonalAwareVoxelizer only)
for polygon in polygons:
    dx, dy = self._refine_grid_for_diagonal(polygon, x_arr, y_arr)
    x_arr = np.concatenate([x_arr, dx])
    y_arr = np.concatenate([y_arr, dy])
```

**Implementation 2 - Single-Pass with Sampling:**
```python
for edge in polygon:
    if self._is_diagonal_segment(x1, y1, x2, y2):
        # Sample along diagonal
        num_samples = max(2, int(length * self.diagonal_samples_per_um) + 1)
        for j in range(num_samples):
            t = j / (num_samples - 1)
            x_coords.add(x1 + t * (x2 - x1))
```

**Comparison:**

| Approach | Pros | Cons |
|----------|------|------|
| Impl 1: Grid Intersection | Exact alignment with grid lines | Two-pass overhead, complex intersection math |
| Impl 2: Sampling | Simpler, single-pass, configurable density | May miss optimal grid alignment |

### 2.2 Diagonal Detection

**Implementation 1:**
```python
# Exact 45-degree check with tolerance
if dx > 0 and abs(dx - dy) < 1e-9:
    # Handle as diagonal
```

**Implementation 2:**
```python
# Configurable angular threshold
angle = np.degrees(np.arctan2(y2 - y1, x2 - x1)) % 180
is_manhattan = (
    angle < self.diagonal_threshold or
    abs(angle - 90) < self.diagonal_threshold or
    abs(angle - 180) < self.diagonal_threshold
)
```

**Analysis:**
- Implementation 1 strictly targets 45-degree edges (Manhattan diagonal)
- Implementation 2 supports arbitrary angle thresholds (more flexible)
- **Recommendation:** Support both exact and threshold-based detection modes

---

## 3. gdsfactory Integration

### 3.1 Layer Stack Handling

**Implementation 1:**
- Uses dictionary-based layer configuration
- Manual layer tuple extraction from `LayerLevel` objects
- More defensive coding with try/except blocks

**Implementation 2:**
- Native use of `LayerStack` and `LogicalLayer`
- Cleaner integration with gdsfactory PDK system
- Uses `get_component_with_derived_layers()` for boolean operations

### 3.2 Polygon Extraction

**Implementation 1:**
```python
# Direct extraction from component
self.polygons_per_layer = component.get_polygons_points(by="tuple")
```

**Implementation 2:**
```python
# With derived layer computation
component_derived = self.layer_stack.get_component_with_derived_layers(self.component)
self.polygons_per_layer = component_derived.get_polygons_points(by="tuple", merge=True)
```

**Analysis:**
- Implementation 2 properly handles derived layers (boolean-computed layers)
- Implementation 1 is simpler but may miss layer stack transformations
- **Recommendation:** Use Implementation 2's approach for production

### 3.3 RSFQlib Testing

**Implementation 1 (`test_rsfqlib.py`):**
- Custom KLayout-based GDS loader (`load_gds_with_polygons()`)
- Manual polygon extraction and coordinate conversion
- Self-contained `RSFQVoxelizer` class

**Implementation 2 (`test_rsfqlib.py`):**
- Uses `gf.import_gds()` for component loading
- Relies on gdsfactory's native layer handling
- Simpler, more maintainable code

**Analysis:**
- Implementation 1's custom loader provides more control but duplicates gdsfactory functionality
- Implementation 2 leverages the framework more effectively
- **Recommendation:** Use native gdsfactory imports with fallback to KLayout for edge cases

---

## 4. Voxel Filling Algorithms

### 4.1 Point-in-Polygon Testing

Both implementations use the same ray-casting algorithm:

```python
def _point_in_polygon(self, x, y, polygon):
    n = len(polygon)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside
```

### 4.2 Layer Processing Order

Both sort by `mesh_order` for proper material overlap handling:

```python
sorted_layers = sorted(
    self.layer_stack.layers.items(),
    key=lambda x: x[1].mesh_order
)
```

### 4.3 Z-Range Calculation

Both use `np.searchsorted()` for efficient z-index lookup:

```python
k_start = np.searchsorted(self.z_grid, level.zmin, side="left")
k_end = np.searchsorted(self.z_grid, level.zmin + level.thickness, side="right")
```

---

## 5. Feature Comparison Matrix

| Feature | Impl 1 | Impl 2 | Notes |
|---------|--------|--------|-------|
| **Core Voxelization** | ✓ | ✓ | Both functional |
| **Non-uniform grids** | ✓ | ✓ | Core feature |
| **45° diagonal handling** | Grid intersection | Sampling | Different approaches |
| **Material mapping** | ✓ | ✓ | Both support |
| **Mesh order support** | ✓ | ✓ | Layer priority |
| **Volume calculation** | Per-material | Per-material | Same capability |
| **Serialization (NPZ)** | ✓ | ✓ | Both support |
| **Serialization (NPY)** | ✓ | ✗ | Impl 1 only |
| **Load from file** | ✓ | ✗ | Impl 1 only |
| **Voxel center coords** | ✓ | ✗ | Impl 1 only |
| **Filled voxel count** | ✗ | ✓ | Impl 2 only |
| **Grid bounds query** | ✓ | ✗ | Impl 1 only |
| **Summary string** | ✓ | ✗ | Impl 1 only |
| **Diagonal toggle** | Via class selection | Via parameter | Different paradigms |
| **Export VTK** | ✗ | Mentioned in README | Not implemented in either |

---

## 6. Code Quality Comparison

### 6.1 Documentation

**Implementation 1:**
- Extensive docstrings for all methods
- Type hints throughout
- Detailed comments on algorithm steps

**Implementation 2:**
- Good docstrings on public methods
- Some internal methods lack documentation
- Cleaner, more concise code

### 6.2 Error Handling

**Implementation 1:**
```python
try:
    layer_tuple = get_layer_tuple(layer_val)
except:
    pass  # Silently continue
```

**Implementation 2:**
```python
assert self.x_grid is not None and self.y_grid is not None and self.z_grid is not None
```

**Analysis:**
- Implementation 1 is more defensive but may hide errors
- Implementation 2 uses assertions (fail-fast approach)
- **Recommendation:** Use explicit validation with meaningful error messages

### 6.3 Code Organization

| Aspect | Impl 1 | Impl 2 |
|--------|--------|--------|
| File count | 2 main + 2 test | 1 main + 1 test |
| Lines of code | ~1200 total | ~800 total |
| Cyclomatic complexity | Higher (inheritance) | Lower (flat structure) |
| Test coverage | More comprehensive | Basic functionality |

---

## 7. Performance Considerations

### 7.1 Grid Construction

- **Implementation 1:** Two-pass for diagonal handling = O(2n) complexity
- **Implementation 2:** Single-pass with conditional sampling = O(n) average case

### 7.2 Voxel Filling

Both use the same O(nx × ny × nz × P) algorithm where P = number of polygons.

**Optimization opportunities identified in both:**
1. No spatial indexing for polygon queries
2. No parallel processing
3. Full 3D array allocation (not sparse)

### 7.3 Memory Usage

Both store full `voxel_map` as dense NumPy array. For large components, this could be prohibitive.

---

## 8. Strengths and Weaknesses

### Implementation 1

**Strengths:**
1. More comprehensive feature set (save/load, bounds, summary)
2. Precise 45-degree diagonal handling via grid intersection
3. Well-documented with extensive docstrings
4. Modular design allows swapping diagonal handling strategies
5. Comprehensive examples (`examples.py`)

**Weaknesses:**
1. More complex class hierarchy may be overkill
2. Custom RSFQ loader duplicates gdsfactory functionality
3. Two-pass grid generation less efficient
4. Some silent error handling (empty except blocks)

### Implementation 2

**Strengths:**
1. Cleaner, more maintainable codebase
2. Better gdsfactory integration (native LayerStack usage)
3. Configurable diagonal detection threshold
4. Single-pass grid generation more efficient
5. Tracks filled voxel count (useful for sparse analysis)

**Weaknesses:**
1. Missing serialization (load/save) functionality
2. No bounds query or summary methods
3. Less comprehensive documentation
4. Sampling-based diagonal handling may be less precise
5. No class hierarchy for extensibility

---

## 9. Recommendations for Final Implementation

Based on this comparison, the following hybrid approach is recommended:

### 9.1 Architecture
```python
@dataclass
class VoxelizerConfig:
    min_grid_size: float = 0.01
    max_grid_size: float = 10.0
    padding: float = 0.1
    diagonal_mode: Literal["none", "sampling", "intersection"] = "sampling"
    diagonal_threshold: float = 5.0  # degrees
    use_spatial_index: bool = False  # Future optimization

class Voxelizer:
    def __init__(self, config: VoxelizerConfig):
        self.config = config
```

### 9.2 Core Features to Include

**From Implementation 1:**
- Comprehensive VoxelGrid utility methods (bounds, summary, volume calculation)
- NPZ/NPY serialization with load/save
- Two diagonal handling strategies (make configurable)
- Extensive examples and documentation

**From Implementation 2:**
- Native gdsfactory integration (`get_component_with_derived_layers`)
- Configurable diagonal detection threshold
- Filled voxel tracking
- Cleaner, flatter code structure

### 9.3 Interface Design

```python
# Unified entry point
def component_to_voxel_grid(
    component: Component,
    layer_stack: Optional[LayerStack] = None,
    config: Optional[VoxelizerConfig] = None,
) -> VoxelGrid:
    ...

# VoxelGrid with all utility methods
@dataclass
class VoxelGrid:
    x_coords: np.ndarray
    y_coords: np.ndarray
    z_coords: np.ndarray
    voxel_map: np.ndarray
    material_map: Dict[int, str]
    
    # From Impl 1
    def get_bounds(self) -> Dict[str, float]: ...
    def get_material_volume(self, material_id: int) -> float: ...
    def summary(self) -> str: ...
    def save(self, filepath: Path) -> None: ...
    @staticmethod
    def load(filepath: Path) -> "VoxelGrid": ...
    
    # From Impl 2
    @property
    def num_filled_voxels(self) -> int: ...
    @property
    def fill_ratio(self) -> float: ...
```

### 9.4 Testing Strategy

Combine both test approaches:
- Implementation 2's clean gdsfactory-based testing
- Implementation 1's comprehensive RSFQlib validation
- Add unit tests for each algorithm component

---

## 10. Conclusion

Both implementations successfully demonstrate non-uniform voxelization of GDS structures. **Implementation 1** prioritizes feature completeness and precision, while **Implementation 2** prioritizes clean integration and maintainability.

For a production-ready final implementation, the hybrid approach outlined above should be adopted, leveraging:
- Implementation 2's clean architecture as the foundation
- Implementation 1's comprehensive feature set for the VoxelGrid API
- A configurable approach to diagonal handling supporting both strategies
- Native gdsfactory integration as the primary path

The resulting implementation should provide a robust, well-documented, and maintainable solution for GDS voxelization that serves both research and production use cases.

---

## Appendix: File Locations

| File | Path |
|------|------|
| Implementation 1 Core | `./implementation1/voxelizer.py` |
| Implementation 1 Examples | `./implementation1/examples.py` |
| Implementation 1 RSFQ Test | `./implementation1/test_rsfqlib.py` |
| Implementation 1 Reports | `./implementation1/reports/` |
| Implementation 2 Core | `./implementation2/gdsfactory_voxelization_complete.py` |
| Implementation 2 RSFQ Test | `./implementation2/test_rsfqlib.py` |
| Implementation 2 README | `./implementation2/README.md` |
| Implementation 2 Reports | `./implementation2/reports/` |

---

*Report generated to inform final balanced implementation of GDS voxelizer.*
