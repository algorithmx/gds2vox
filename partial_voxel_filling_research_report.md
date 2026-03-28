# Partial Voxel Filling Research Report

**Date:** 2026-03-28
**Topic:** Computational Geometry Techniques for Partial Voxel Filling in Non-Uniform Grids
**Objective:** Research algorithms, methods, and existing tools for computing fractional voxel occupancy when converting GDS polygon layouts to volumetric voxel grids.

---

## Executive Summary

This report covers computational geometry techniques for calculating the fractional volume of voxels that are partially occupied by polygons, with direct application to the GDS-to-voxel conversion tool in this project. The current implementation (`gds_voxelizer/voxelizer.py`) uses a binary center-point test -- a voxel is either fully inside or fully outside a polygon. Partial voxel filling would improve accuracy by tracking what fraction of each boundary voxel is occupied.

**Key Findings:**

1. **Sutherland-Hodgman clipping** is the most practical exact method for the 2D polygon-rectangle intersection this project needs -- it is simple, fast, and well-suited to axis-aligned voxels.
2. The **Shoelace formula** (derived from Green's theorem) provides O(n) area computation for the clipped polygon.
3. For 3D, the **r3d algorithm** (Powell & Abel) and the **Interface Reconstruction Library (IRL)** are the leading open-source tools for polyhedron-voxel intersection volume.
4. The **NIST OOF project** has a published, robust algorithm specifically for voxel-polyhedron intersection in the context of meshing images.
5. For this project's GDS pipeline (2D polygons extruded along Z), partial filling reduces to a 2D problem: clip the polygon to each XY voxel cell and compute the clipped area.
6. Non-uniform grids do not fundamentally complicate partial filling -- each voxel is clipped independently with its own bounds.
7. GDS files carry no physical thickness information -- thickness comes from an external layer stack definition, which determines Z-axis voxel resolution.

---

## 1. The Problem Statement

### 1.1 Current Behavior

The current voxelizer (`gds_voxelizer/voxelizer.py`) works as follows:

```
For each polygon on a layer:
  1. Find voxels whose XY centers fall inside the polygon (point-in-polygon test)
  2. Assign material ID to those voxels across the Z-slice range of the layer
```

This is a binary (all-or-nothing) assignment. Boundary voxels -- those that straddle a polygon edge -- are either fully included or fully excluded depending on where the center point falls.

### 1.2 The Staircase Error

```
Actual polygon edge:        Binary voxelization:

    /‾‾‾‾‾‾‾‾‾\            +--+--+--+--+
   /            \            |  |XX|  |  |     XX = center inside polygon
  |              |    -->    +--+--+--+--+     (empty) = center outside
  |              |            |XX|XX|XX|  |
   \            /             +--+--+--+--+
    \__________/              |XX|XX|XX|XX|
                              +--+--+--+--+

Volume error = sum of partial voxels misclassified
```

### 1.3 Desired Behavior: Fractional Fill

```
Partial fill voxelization:

    +--+--+--+--+
    |  |.7|  |  |     0.7 = 70% of voxel inside polygon
    +--+--+--+--+
    |.9|XX|.6|  |     Values between 0 and 1 at boundaries
    +--+--+--+--+
    |XX|XX|XX|.8|
    +--+--+--+--+

Material volume = sum(fill_fraction[i,j,k] * voxel_volume[i,j,k])
```

For a non-uniform grid, each voxel has potentially different dimensions (dx, dy, dz), so the fill fraction must be computed geometrically, not via uniform-counting approaches.

---

## 2. Analytical Methods: Exact Computation

### 2.1 Sutherland-Hodgman Polygon Clipping (2D -- Recommended)

This is the most directly applicable algorithm for the gds2vox project. It clips a polygon against each edge of a convex clip rectangle (the voxel cell) in sequence.

**Algorithm:**
```
Input:  Subject polygon P = [v1, v2, ..., vn]
        Clip rectangle R = [xmin, ymin, xmax, ymax]

For each of the 4 edges of R (left, right, bottom, top):
    output_list = []
    for each edge (v_i, v_{i+1}) in input_list:
        if both endpoints inside clip edge:
            add v_{i+1} to output_list
        elif v_i inside, v_{i+1} outside:
            add intersection point to output_list
        elif v_i outside, v_{i+1} inside:
            add intersection point AND v_{i+1} to output_list
        # else: both outside, add nothing
    input_list = output_list

Output: clipped polygon (intersection of P and R)
```

**Complexity:** O(n) per clip edge, O(4n) total for rectangular clip region.

**Area of clipped polygon** using the Shoelace formula:
```
Area = 0.5 * |sum(x_i * y_{i+1} - x_{i+1} * y_i)|
```

**Fill fraction:**
```
fill_fraction = clipped_area / voxel_area
```

where for a non-uniform voxel:
```
voxel_area = (gx[i+1] - gx[i]) * (gy[j+1] - gy[j])
```

**Advantages for this project:**
- Exact analytical result (no sampling error)
- Handles non-uniform voxels naturally (each cell has its own clip rectangle)
- Simple to implement (~50 lines of Python)
- Works for arbitrary (non-convex) subject polygons
- Fast: each voxel processes only the polygon edges that cross it

**Reference:** Sutherland, I.E., Hodgman, G.W. (1974). "Reentrant Polygon Clipping." *Communications of the ACM*, 17(1), 32-42.

### 2.2 Green's Theorem / Shoelace Formula for Area

The Shoelace formula is a discrete application of Green's theorem:

```
Green's Theorem:
  Area(D) = (1/2) * |oint_C (x dy - y dx)|

Discrete form (Shoelace):
  Area = (1/2) * |sum_{i=0}^{n-1} (x_i * y_{i+1} - x_{i+1} * y_i)|
```

This gives the exact signed area of any simple polygon in O(n) time. It is used as the final step after Sutherland-Hodgman clipping.

**Important for non-uniform grids:** The area is computed in physical coordinates (micrometers), not in grid-index space, so no coordinate transformation is needed.

### 2.3 Weiler-Atherton Algorithm (General Polygons)

For clipping non-convex polygons against non-convex windows, the Weiler-Atherton algorithm handles arbitrary cases. However, since our clip region (voxel cell) is always a convex rectangle, Sutherland-Hodgman is sufficient and simpler.

### 2.4 Divergence Theorem for 3D Volume

In 3D, the divergence theorem generalizes the Shoelace formula:

```
Volume = (1/3) * |oint_S (r . n_hat) dS|
```

For a polyhedron with triangular faces:
```
Volume = (1/6) * |sum over faces: (v0 . (v1 x v2))|
```

This is used by the r3d and IRL libraries (Section 4) for exact 3D volume computation.

---

## 3. 3D Polyhedron-Voxel Intersection

### 3.1 Why 3D Matters for GDS

For the GDS-to-voxel pipeline, the 3D case can be decomposed:

```
GDS polygon + layer thickness = extruded prism (3D)
Voxel grid = non-uniform Cartesian (3D)

But the extrusion is axis-aligned along Z, so:
  Volume(polygon, voxel) = Area(polygon_clipped_to_voxel_XY) * Z_overlap
```

The Z_overlap is straightforward:
```python
z_lo = max(layer.zmin, gz[k])
z_hi = min(layer.zmax, gz[k+1])
z_overlap = max(0, z_hi - z_lo)
voxel_fill_volume = clipped_area_xy * z_overlap
voxel_total_volume = dx * dy * dz
fill_fraction = voxel_fill_volume / voxel_total_volume
```

This decomposition is exact because the polygon is extruded along Z, making the 3D problem separable into a 2D area calculation times a 1D Z-overlap.

### 3.2 For General 3D Polyhedra

When the geometry is not simply an extruded polygon (e.g., tilted surfaces, arbitrary meshes), the full 3D polyhedron-box intersection is needed. The leading algorithms are:

**a) Plane-Clip Method (r3d / Powell-Abel):**
```
1. Represent the voxel as intersection of 6 half-spaces (planes)
2. Start with the input polyhedron
3. For each plane, clip the polyhedron:
   - Split faces that cross the plane
   - Keep only the "inside" portion
4. Compute volume of the resulting convex polyhedron
```

**b) Half-Edge Data Structure Method (IRL / Ahn-Shashkov):**
```
1. Represent polyhedra using half-edge data structure
2. Intersect plane with polyhedron to create new faces
3. Traverse resulting polyhedron to compute moments (volume, centroid)
```

These are needed for fully general 3D cases but are unnecessary for the GDS extrusion pipeline.

---

## 4. Key Libraries and Tools

### 4.1 r3d (Powell & Abel)

- **Source:** https://github.com/devonmpowell/r3d (C library with Python bindings potential)
- **Paper:** Powell, D., & Abel, T. (2015). "An exact general remeshization scheme applied to physically conservative voxelization." *J. Comp. Phys.*, 297, 340-356.
- **Method:** Robust plane-clipping algorithm for convex polyhedron intersection
- **Features:**
  - Exact volume and moment computation
  - Handles convex polyhedra in 3D
  - Robust against degenerate cases (faces parallel to clip planes)
  - Used by NIST OOF3D project
- **Relevance:** Could be used if 3D polyhedron intersection is ever needed, but overkill for 2D extruded polygons.

### 4.2 Interface Reconstruction Library (IRL)

- **Source:** https://github.com/pcaplier/IRL (C++ with Fortran interface)
- **Paper:** Ahn, H.-T., & Shashkov, M. (2007+). Multiple papers on geometric VOF methods.
- **Method:** Half-edge data structure for general polyhedron operations
- **Features:**
  - Supports convex and non-convex polyhedra
  - Volume, centroid, and moment computation
  - Benchmarked as faster than r3d for many cases
  - Used in multi-material interface reconstruction
- **Relevance:** Advanced option for complex 3D voxelization beyond GDS.

### 4.3 NIST OOF (Object-Oriented Finite Element Analysis)

- **Source:** https://www.ctcms.nist.gov/oof/vsb/
- **Paper:** Langer, S.A., et al. "Calculating Voxel-Polyhedron Intersections for Meshing Images." NIST.
  - PDF: https://www.ctcms.nist.gov/oof/vsb/meshing.pdf
- **Method:** Based on r3d algorithm adapted for voxel-polyhedron intersection
- **Key contribution:** Demonstrates numerical instability in naive implementations and provides a robust solution
- **Relevance:** Directly analogous to our problem -- meshing image data into finite elements with partial voxel contributions.

### 4.4 VOFTools

- **Source:** Part of PARIS Simulator (Fortran/C++)
- **Method:** Geometric volume-of-fluid advection with polyhedron intersection
- **Benchmarked:** Compared with r3d and IRL in the IRL paper
- **Relevance:** Another reference implementation for 3D volume fraction computation.

### 4.5 Shapely (Python)

- **Source:** https://shapely.readthedocs.io/
- **Already used** in the current voxelizer for point-in-polygon
- **Relevant operations:**
  - `polygon.intersection(box)` -- clips polygon to axis-aligned rectangle
  - `polygon.area` -- exact area via Shoelace
  - These provide the exact 2D partial fill computation
- **Performance:** Shapely uses GEOS (C++ library), so `polygon.intersection(box).area` is fast and exact
- **Relevance:** The simplest path to adding partial fill -- replace the center-point test with Shapely intersection + area computation for boundary voxels.

### 4.6 gVOF

- **Source:** Open-source, published in *Computer Physics Communications* (2022)
- **Paper:** "gVOF: An open-source package for unsplit geometric volume of fluid methods on arbitrary grids"
- **Features:** Multiple VOF methods for structured and unstructured grids
- **Relevance:** Reference for how to handle volume fractions on non-uniform grids.

---

## 5. Slicing-Based Approaches

### 5.1 Z-Slice Decomposition (Directly Applicable to GDS)

For GDS layouts with layer stacks, the Z dimension is naturally sliced:

```
Z-axis slicing for GDS:

Layer:  m0_ground (Nb, z=0.0 to z=0.15 um)
Layer:  m1_wire   (Nb, z=0.3 to z=0.45 um)
Layer:  m2_top    (Nb, z=0.6 to z=0.75 um)

Z coordinates:  [0.0, 0.15, 0.3, 0.45, 0.6, 0.75]
                 |----|  |----|  |----|  |----|
                 layer0  gap    layer1  gap
```

Each layer's polygon geometry is constant across its Z range, so:
1. For each layer, the 3D problem is 2D within each Z-slice
2. Partial fill in XY is computed per voxel using polygon-rectangle clipping
3. Z-overlap is computed analytically (1D interval intersection)

### 5.2 GPU Slicing Voxelization

From the literature on GPU-based voxelization (Eisemann & Decoret, 2006; Schwarz & Seidel, 2010):

```
Slicing method:
1. Set near/far clipping planes to one Z-slice thickness
2. Rasterize the scene into that slice
3. Advance to next slice
4. Repeat

For 1024^3 volume: 1024 slices needed
```

This is useful for real-time rendering but not needed for our offline voxelization pipeline. The concept of Z-slice independence is what matters.

### 5.3 Scanline-Based Area Calculation

For 2D polygon rasterization, scanline algorithms compute exact area coverage:

```
For each row y of pixels:
  1. Find all polygon edge intersections with scanline y
  2. Sort intersections by x-coordinate
  3. Fill between pairs of intersections

For partial coverage at row y in pixel [x_lo, x_hi]:
  coverage = length_of_polygon_span_in_pixel / pixel_width
```

This is essentially what Sutherland-Hodgman clipping does, but formulated differently. The clipping approach is cleaner for non-uniform grids.

---

## 6. Monte Carlo Methods

### 6.1 Basic Monte Carlo Sampling

```python
def monte_carlo_fill_fraction(polygon, voxel_bounds, n_samples=100):
    """Estimate fill fraction by random sampling."""
    xmin, ymin, xmax, ymax = voxel_bounds
    px = np.random.uniform(xmin, xmax, n_samples)
    py = np.random.uniform(ymin, ymax, n_samples)

    inside = point_in_polygon(px, py, polygon)
    return np.sum(inside) / n_samples
```

**Convergence:** Error = O(1/sqrt(n_samples))
- 100 samples: ~10% error
- 10,000 samples: ~1% error
- 1,000,000 samples: ~0.1% error

**Advantages:**
- Trivial to implement
- Works for any polygon shape
- Naturally handles non-uniform voxels
- Easily parallelized

**Disadvantages:**
- Slow for high accuracy
- Non-deterministic (different runs give different results)
- Much slower than analytical methods for equivalent accuracy

### 6.2 Stratified Sampling (Quasi-Monte Carlo)

Divide the voxel into a regular sub-grid and sample at sub-cell centers:

```python
def stratified_fill_fraction(polygon, voxel_bounds, n_subdivisions=10):
    """Estimate fill fraction by stratified sampling."""
    xmin, ymin, xmax, ymax = voxel_bounds
    dx = (xmax - xmin) / n_subdivisions
    dy = (ymax - ymin) / n_subdivisions

    # Sub-cell centers
    cx = xmin + (np.arange(n_subdivisions) + 0.5) * dx
    cy = ymin + (np.arange(n_subdivisions) + 0.5) * dy
    xx, yy = np.meshgrid(cx, cy)

    inside = point_in_polygon(xx.ravel(), yy.ravel(), polygon)
    return np.sum(inside) / inside.size
```

**Convergence:** Better than pure Monte Carlo. Error = O(1/n_subdivisions) for smooth boundaries.

With n_subdivisions=100 (10,000 sub-cells), accuracy is typically better than 1%.

**This is already partially implemented** in the concept described in the FDTD report as "subvoxel sampling" (Section 4.2 of `fdtd_voxelization_research_report.md`).

### 6.3 When Monte Carlo Is Appropriate

Monte Carlo is useful when:
- Exact computation is too complex (non-convex polygons with holes)
- Quick prototyping before implementing analytical methods
- Validation/testing of analytical implementations
- Very high voxel counts where per-voxel exact computation is too slow

For the GDS voxelizer, where polygons are typically simple rectangles, trapezoids, and Manhattan polygons, analytical methods are preferred.

---

## 7. Anti-Aliasing Techniques Applicable to Voxelization

### 7.1 A-Buffer (Anti-Aliased Z-Buffer)

The A-Buffer algorithm (Carpenter, 1984) computes exact pixel coverage for polygon rendering:

```
For each pixel that a polygon covers:
  1. Clip the polygon to the pixel's bounding box
  2. Compute the area of the clipped polygon
  3. Store the coverage (0.0 to 1.0) as the alpha value
```

This is **exactly** the partial fill fraction computation we need. The A-Buffer was designed for the same geometric problem -- determining how much of a pixel is covered by a polygon edge.

**Reference:** Carpenter, L. (1984). "The A-buffer, an antialiased hidden surface method." *SIGGRAPH Computer Graphics*, 18(3), 103-108.

### 7.2 Coverage Masks (Subpixel Masks)

Instead of computing a continuous coverage value, use a bitmask:

```
8x4 subpixel mask (32 bits):

Pixel:  +--+--+--+--+--+--+--+--+
        |  |  |XX|XX|XX|XX|  |  |
        +--+--+--+--+--+--+--+--+
        |  |XX|XX|XX|XX|XX|XX|  |
        +--+--+--+--+--+--+--+--+
        |XX|XX|XX|XX|XX|XX|XX|  |
        +--+--+--+--+--+--+--+--+
        |XX|XX|XX|XX|XX|XX|  |  |
        +--+--+--+--+--+--+--+--+

Coverage = count(XX) / 32 = 23/32 = 0.71875
```

This provides a fast integer-based approximation. 32-bit masks are common in GPU antialiasing.

**For voxelization:** This is equivalent to the stratified sampling approach with an 8x4 grid, providing about 2 significant digits of accuracy.

### 7.3 Scanline Edge-Flag Algorithm

An efficient algorithm for exact area coverage:

```
Kallio, K. (2007). "Scanline Edge-Flag Algorithm for Antialiasing."
Graphics Programming Methods, 203-226.
```

Computes exact subpixel coverage using edge-flag traversal along scanlines. Very efficient for rendering but the Sutherland-Hodgman approach is cleaner for our voxelization use case.

### 7.4 Analytic Prefiltering

From the GigaVoxels / Crassin thesis work:

```
Instead of sampling the polygon at discrete points,
analytically integrate the polygon's coverage over each
voxel's footprint.

For a straight-edge polygon clipped to a rectangular voxel,
this integral has a closed-form solution that reduces to
the Shoelace formula.
```

This confirms that the Sutherland-Hodgman + Shoelace approach gives the exact answer.

---

## 8. Handling Non-Uniform Grids

### 8.1 The Non-Uniform Grid in This Project

The current `Grid` class stores coordinates as sorted arrays:

```python
class Grid:
    coords: list[np.ndarray]  # [X_coords, Y_coords, Z_coords]
    # Voxel (i,j,k) spans:
    #   X: [gx[i], gx[i+1]]
    #   Y: [gy[j], gy[j+1]]
    #   Z: [gz[k], gz[k+1]]
```

Each voxel potentially has a different size. The grid is derived from polygon vertex coordinates, so voxels naturally align with polygon edges where possible.

### 8.2 Partial Filling on Non-Uniform Grids

Partial filling on non-uniform grids is no harder than on uniform grids. Each voxel is simply an axis-aligned box with its own bounds:

```python
def compute_fill_fraction_2d(polygon, gx, gy, i, j):
    """Compute exact fill fraction for voxel (i,j) on non-uniform grid."""
    # Voxel bounds (unique to this voxel)
    xmin, xmax = gx[i], gx[i+1]
    ymin, ymax = gy[j], gy[j+1]

    # Clip polygon to voxel rectangle
    clipped = sutherland_hodgman_clip(polygon, xmin, ymin, xmax, ymax)

    if clipped is None or len(clipped) < 3:
        return 0.0

    # Exact area via Shoelace formula
    clipped_area = shoelace_area(clipped)
    voxel_area = (xmax - xmin) * (ymax - ymin)

    return clipped_area / voxel_area
```

The algorithm does not depend on voxel size uniformity. This is a key advantage over approaches that assume uniform cells (e.g., simple counting methods).

### 8.3 Optimization: Skip Interior Voxels

For voxels fully inside or fully outside the polygon, no clipping is needed:

```
1. For each polygon, find the bounding box of voxels it might touch
2. For voxels fully inside the bbox:
   a. Test if all 4 corners are inside the polygon
   b. If yes: fill_fraction = 1.0 (no clipping needed)
3. For voxels on the polygon boundary:
   a. Apply Sutherland-Hodgman clipping
   b. Compute fill_fraction
4. For voxels outside the bbox:
   fill_fraction = 0.0
```

This means the expensive clipping operation is only applied to boundary voxels, which are typically a small fraction of the total.

### 8.4 Immersed Boundary / Cut-Cell Methods (CFD Perspective)

In CFD, the immersed boundary method (IBM) faces the identical problem: computing how much of a Cartesian cell is occupied by a solid body.

**Cut-cell approach:**
```
1. Identify cells cut by the boundary
2. Compute exact intersection volume (cut-cell volume)
3. Compute face areas for flux calculation
4. Use volume-weighted quantities for conservation
```

**Volume fraction classification:**
```
alpha = 0.0  ->  fully fluid (empty)
alpha = 1.0  ->  fully solid (filled)
0 < alpha < 1 ->  boundary cell (partial)
```

Key references from CFD:
- Seo & Mittal (2011). "A sharp-interface immersed boundary method with improved mass conservation." *J. Computational Physics*, 230, 7347-7363.
- Baskaya et al. (2023). "A Conservative Cut-Cell Immersed Boundary Method." INCA solver.
- Berger & Aftosmis (2012). "Progress Towards a Cartesian Cut-Cell Method for Viscous Flows." NASA.

---

## 9. GDS Layer Thickness and Z-Axis Resolution

### 9.1 GDS File Structure

GDSII files contain:
- 2D geometric shapes (polygons, paths, references)
- Layer numbers (integer) and datatypes
- Hierarchy (cells and cell references)
- Text labels and properties

**GDS does NOT contain:**
- Physical thickness information
- Material properties
- Z-axis / elevation data
- Process information

### 9.2 How Z Information Enters

In the current pipeline, Z-axis information comes from the **layer stack JSON file** (`LayerStack`):

```json
{
  "layers": {
    "m0_ground": {
      "layer": [1, 0],
      "material": "nb",
      "zmin": 0.0,
      "thickness": 0.15,
      "mesh_order": 3
    },
    "m1_wire": {
      "layer": [3, 0],
      "material": "nb",
      "zmin": 0.3,
      "thickness": 0.15,
      "mesh_order": 2
    }
  }
}
```

Each layer defines:
- `zmin`: Bottom Z coordinate (micrometers)
- `thickness`: Layer height (micrometers)
- `zmax = zmin + thickness`: Top Z coordinate

### 9.3 Z-Axis Voxel Resolution

The Z-axis grid coordinates are derived from the layer stack:

```python
def z_coordinates(self) -> np.ndarray:
    """All unique Z boundary values (zmin and zmax), sorted."""
    zs = set()
    for layer in self.layers:
        zs.add(layer.zmin)
        zs.add(layer.zmax)
    return np.array(sorted(zs))
```

This means Z-voxel boundaries naturally align with layer boundaries. A Z-voxel either fully belongs to a layer's range or is outside it. **Partial Z-filling typically does not occur** because the grid is constructed to align with layer boundaries.

### 9.4 When Z Partial Fill Could Occur

Z-axis partial fill would be needed only if:
1. The voxel grid has Z-coordinates that do not align with layer boundaries (e.g., a uniform Z-grid imposed externally)
2. Tapered or sloped layer transitions are modeled
3. A refinement grid inserts Z-points between layer boundaries

In the current design, this does not happen. The Z-overlap calculation is always either 0% or 100%.

### 9.5 Comparison with Other Tools

**Tidy3D** (Flexcompute): Loads GDS files and extrudes layers with thickness into a 3D FDTD grid. Uses conformal meshing and subpixel smoothing for material interfaces.

**Lumerical FDTD** (Ansys): Similar approach -- GDS import with layer mapping that specifies thickness and material. Uses a uniform Yee grid with conformal mesh refinement at boundaries.

**Sonnet / HFSS**: EM simulators that import GDS. Use non-uniform meshing with adaptive refinement at material boundaries.

---

## 10. Practical Algorithm Recommendations for gds2vox

### 10.1 Recommended Approach: Hybrid Binary + Partial Fill

```
Phase 1: Fast binary classification (existing approach)
  - Test voxel centers for inside/outside
  - Fully inside voxels: fill_fraction = 1.0
  - Fully outside voxels: fill_fraction = 0.0

Phase 2: Partial fill for boundary voxels only
  - Identify boundary voxels (centers inside but not all corners inside,
    OR polygon bbox edge intersects voxel)
  - Apply Sutherland-Hodgman clipping
  - Compute exact fill fraction
```

### 10.2 Implementation Sketch

```python
def compute_fill_fractions_2d(polygon, gx, gy, i_start, i_end, j_start, j_end):
    """Compute exact fill fractions for a grid region overlapping a polygon."""
    cx = (gx[:-1] + gx[1:]) * 0.5
    cy = (gy[:-1] + gy[1:]) * 0.5

    fill = np.zeros((i_end - i_start, j_end - j_start), dtype=np.float64)

    for di, i in enumerate(range(i_start, i_end)):
        for dj, j in enumerate(range(j_start, j_end)):
            xmin, xmax = gx[i], gx[i+1]
            ymin, ymax = gy[j], gy[j+1]

            # Quick check: all corners inside polygon?
            corners_inside = test_corners_inside(polygon, xmin, ymin, xmax, ymax)
            if all_corners_inside(corners_inside):
                fill[di, dj] = 1.0
                continue

            # Quick check: center inside? (existing logic)
            if _contains_points(polygon, np.array([cx[i]]), np.array([cy[j]]))[0]:
                # Center is inside -- might be partial or full
                if no_corners_inside(corners_inside):
                    # Small polygon entirely within voxel
                    fill[di, dj] = polygon_area(polygon) / ((xmax-xmin) * (ymax-ymin))
                else:
                    # Boundary voxel -- clip
                    clipped = clip_polygon_to_rect(polygon, xmin, ymin, xmax, ymax)
                    fill[di, dj] = shoelace_area(clipped) / ((xmax-xmin) * (ymax-ymin))
            else:
                # Center outside -- could still have partial coverage
                # Check if polygon bbox overlaps voxel
                if polygon_bbox_overlaps(polygon, xmin, ymin, xmax, ymax):
                    clipped = clip_polygon_to_rect(polygon, xmin, ymin, xmax, ymax)
                    if clipped is not None and len(clipped) >= 3:
                        fill[di, dj] = shoelace_area(clipped) / ((xmax-xmin) * (ymax-ymin))

    return fill
```

### 10.3 Using Shapely (Simplest Implementation)

Since Shapely is already a dependency:

```python
from shapely.geometry import Polygon as ShapelyPolygon, box

def shapely_fill_fraction(polygon_xy, xmin, ymin, xmax, ymax):
    """Exact fill fraction using Shapely intersection."""
    voxel_box = box(xmin, ymin, xmax, ymax)
    poly = ShapelyPolygon(polygon_xy)

    if not voxel_box.intersects(poly):
        return 0.0

    intersection = voxel_box.intersection(poly)
    if intersection.is_empty:
        return 0.0

    return intersection.area / voxel_box.area
```

**Performance note:** Creating a Shapely Polygon object per call is expensive. For bulk processing, create the polygon once and reuse it.

### 10.4 Performance Optimization Strategies

1. **Bbox pruning** (already implemented): Only process voxels inside polygon's bounding box.

2. **Edge voxels only**: The clipping computation is only needed for voxels that a polygon edge crosses. Detect these by checking if any edge of the polygon intersects the voxel rectangle.

3. **Vectorized corner tests**: Test all 4 corners of all candidate voxels simultaneously using NumPy broadcasting.

4. **Rasterization-accelerated**: For initial binary classification, keep the fast center-point test. Only compute partial fill for voxels where the classification might change.

5. **Caching**: For polygons that appear on multiple Z-slices, compute the XY fill fractions once and reuse.

---

## 11. Interaction with Painter's Algorithm (mesh_order)

The current voxelizer processes layers in descending `mesh_order` (highest first, lowest drawn last). Lower mesh_order layers overwrite higher ones wherever they overlap. This painter's algorithm must be reconciled with partial fills.

### 11.1 The Composition Problem

Consider two overlapping layers on the same Z-slice:

```
Layer A (mesh_order=3, material=Nb):  covers voxel at 70%
Layer B (mesh_order=2, material=SiO2): covers voxel at 40%

Painter's algorithm: B wins because lower mesh_order.
But B only covers 40%. What about the remaining 60%?

Correct answer:
  40% SiO2 (from B)
  30% Nb   (from A, in the region B doesn't cover)
  30% air   (neither covers)
```

This is **not** a simple min/max of fill fractions. The composition depends on the **spatial overlap** of the two clipped regions within the voxel.

### 11.2 Exact Multi-Material Composition

For two layers A (drawn first, higher mesh_order) and B (drawn second, lower mesh_order), the exact composition within a single voxel is:

```
fraction_B = clip_area(B, voxel) / voxel_area
fraction_A_only = clip_area(A \ B, voxel) / voxel_area   # A minus B
fraction_air = 1.0 - fraction_B - fraction_A_only
```

Where `A \ B` is the set difference, computed via Shapely as `A.difference(B)`.

For N overlapping layers (processed in painter's order):
```
remaining = voxel_box
for layer in layers_sorted_by_mesh_order_desc:
    piece = remaining.intersection(layer_polygon_clipped_to_voxel)
    composition[layer.material] = piece.area / voxel_area
    remaining = remaining.difference(piece)
composition["air"] = remaining.area / voxel_area
```

### 11.3 Practical Simplification

In typical RSFQ layouts, multi-layer overlap at a single XY voxel is rare — layers represent different fabrication steps and usually don't spatially overlap. The common case is:

- **Single layer covers voxel partially** → one material + air
- **Two layers overlap** → lower mesh_order material wins in the overlap region

For the common case, the simpler approach works:
```python
# Process layers in painter's order (highest mesh_order first)
for layer in layers_by_mesh_order_desc:
    ff = fill_fraction(layer.polygon, voxel)
    if ff > 0:
        voxel_map[i,j,k] = layer.material_id
        fill_frac[i,j,k] = ff  # overwritten by later (lower mesh_order) layers
```

The full multi-material decomposition (Section 11.2) should only be used when the downstream consumer needs per-material volume fractions.

### 11.4 Implication for Fill Fraction Storage

This analysis leads to two storage modes:

| Mode | Storage | Use Case |
|------|---------|----------|
| **Dominant material** | `int32 voxel_map` + `float32 fill_frac` | Most consumers; know the winning material and its fraction |
| **Full composition** | `float32 volume_frac[nx,ny,nz,n_materials]` | Subpixel smoothing, effective property computation |

The dominant-material mode adds only one extra array and is backward-compatible with the existing `VoxelGrid` structure.

---

## 12. Data Structure Design for the Current Codebase

### 12.1 Current Structure

The existing `VoxelGrid` in `gds_voxelizer/voxel_grid.py` stores:
```python
voxel_map: np.ndarray   # shape (nx, ny, nz), dtype=int32
material_map: dict       # {material_id: material_name}
```

### 12.2 Option A: Single Fill Fraction Array (Minimal Change)

```python
@dataclass
class VoxelGrid:
    grid: Grid
    voxel_map: np.ndarray      # (nx, ny, nz) int32 — dominant material ID
    fill_frac: np.ndarray      # (nx, ny, nz) float32 — fraction of dominant material
    material_map: dict          # {int: str}
```

- `fill_frac == 1.0` for interior voxels (unchanged from binary behavior)
- `0.0 < fill_frac < 1.0` for boundary voxels
- `fill_frac == 0.0` for air voxels (material_id == 0)
- Memory overhead: one float32 per voxel (~same size as existing voxel_map)
- Backward-compatible: downstream code that ignores `fill_frac` still works

### 12.3 Option B: Sparse Multi-Material Storage

For the rare multi-material case, store only the non-trivial voxels:

```python
@dataclass
class VoxelGrid:
    grid: Grid
    voxel_map: np.ndarray      # (nx, ny, nz) int32 — dominant material
    fill_frac: np.ndarray      # (nx, ny, nz) float32 — dominant material fraction
    mixed: dict                 # {(i,j,k): {material_id: fraction}}
    material_map: dict
```

The `mixed` dict is populated only for voxels with 3+ materials. Typically empty or very small.

### 12.4 Option C: Dense Multi-Material Array

```python
@dataclass
class VoxelGrid:
    grid: Grid
    volume_frac: np.ndarray     # (nx, ny, nz, n_materials) float32
    material_map: dict          # {int: str}
```

- `volume_frac[:,:,:,0]` = air fraction
- `volume_frac[:,:,:,1]` = material_1 fraction
- Dominant material is `argmax` along the material axis
- Memory: `n_materials` float32 per voxel. For 8 materials on a 1000x1000x20 grid: ~600 MB
- Only justified when full composition is needed (e.g., effective permittivity computation)

### 12.5 Recommendation

**Option A** is the right starting point. It adds the minimum needed data structure with full backward compatibility. The `fill_frac` array can be added to `VoxelGrid.__init__` and populated only when the voxelizer is configured for partial filling.

---

## 13. Numerical Robustness

### 13.1 Degenerate Cases in Sutherland-Hodgman Clipping

When a polygon vertex lies exactly on a clip edge (or a polygon edge is collinear with a clip edge), the basic Sutherland-Hodgman algorithm can produce:
- Duplicate vertices (zero-area slivers)
- Near-zero-area triangles that contribute floating-point noise
- Inconsistent inside/outside classification

These are guaranteed to occur in this project because the grid is built from polygon vertex coordinates — grid lines pass through polygon vertices by construction.

### 13.2 Robust Clipping Strategies

**a) Epsilon expansion:** Expand each clip rectangle outward by a small epsilon before clipping:
```python
eps = 1e-12  # much smaller than grid resolution
clip_rect = (gx[i] - eps, gy[j] - eps, gx[i+1] + eps, gy[j+1] + eps)
```
This avoids on-edge ambiguity but introduces a tiny systematic area bias.

**b) Consistent tie-breaking:** Use a consistent rule for on-edge points:
```python
def is_inside(val, boundary, side):
    if side == 'left':   return val >= boundary
    if side == 'right':  return val <= boundary
    if side == 'bottom': return val >= boundary
    if side == 'top':    return val <= boundary
```
This ensures vertices on shared grid lines are consistently assigned to one cell or the other.

**c) Post-clip cleanup:** After clipping, remove collinear vertices and degenerate edges:
```python
def cleanup_polygon(vertices, tol=1e-12):
    """Remove duplicate and collinear vertices."""
    cleaned = [vertices[0]]
    for v in vertices[1:]:
        if np.linalg.norm(v - cleaned[-1]) > tol:
            cleaned.append(v)
    # Check for near-collinear triples
    ...
    return cleaned
```

### 13.3 Shapely's Built-in Robustness

Shapely (via GEOS) uses the GEOS precision model and snap-rounding to handle these cases. `polygon.intersection(box)` is numerically robust out of the box. For this reason, the Shapely-based implementation path is recommended as Phase 1 — it handles edge cases that a naive Sutherland-Hodgman implementation would not.

### 13.4 Area Conservation Check

Regardless of implementation, a conservation check should be included:
```python
total_polygon_area = shoelace_area(polygon)
sum_of_clipped_areas = sum(fill_frac[i,j] * voxel_area[i,j]
                           for all boundary voxels)
assert abs(total_polygon_area - sum_of_clipped_areas) / total_polygon_area < 1e-6
```

This serves as both a validation test and a runtime sanity check during development.

---

## 14. Quantitative Error Analysis: Binary vs. Partial Fill

### 14.1 Expected Error for RSFQ Layouts

For a polygon edge that crosses voxels at an angle θ to the grid:

```
Binary volume error per boundary voxel ≤ voxel_area
Number of boundary voxels ≈ perimeter / min(voxel_width, voxel_height)

For a Manhattan edge (θ = 0° or 90°):
  Error = 0  (grid aligns with edge)

For a 45° diagonal edge:
  Error per voxel ≈ 0.5 × voxel_area  (on average)
  Total error ≈ 0.5 × (perimeter / voxel_size) × voxel_area
              = 0.5 × perimeter × voxel_size
```

For a typical RSFQ layout with mostly Manhattan geometry and occasional 45° diagonals:
- **Manhattan edges**: 0% error (grid aligns)
- **45° diagonals**: proportional to voxel size along the diagonal
- **Overall**: The error is small relative to total volume, but concentrated at diagonal boundaries, which are often electrically critical (e.g., transmission line bends, Josephson junction features)

### 14.2 When Binary Fill Is Sufficient

Binary center-point filling is adequate when:
1. All polygon edges are axis-aligned (Manhattan geometry)
2. Grid coordinates are derived from polygon vertices (so edges align with grid lines)
3. Volume conservation is not critical

This describes most of the current RSFQ use case. The current implementation's `NonManhattanEdgeError` explicitly rejects diagonal edges, so within its operating domain, binary filling introduces **zero volume error**.

### 14.3 When Partial Fill Becomes Necessary

Partial filling becomes important when:
1. **Diagonal polygons must be supported** (current blocker)
2. **Volume conservation** is required (e.g., computing material volumes for process verification)
3. **Downstream simulation needs effective material properties** (FDTD subpixel smoothing)
4. **The grid cannot perfectly align with all edges** (e.g., externally imposed uniform grid)

---

## 15. Efficient Boundary Voxel Identification

The key performance insight is that clipping is expensive but only needed for a small fraction of voxels. The challenge is identifying **which** voxels are boundary voxels cheaply.

### 15.1 Edge-Adjacency Scan

For each polygon edge, walk the grid cells that the edge passes through:

```python
def edge_voxels(x1, y1, x2, y2, gx, gy):
    """Return (i,j) indices of voxels crossed by edge (x1,y1)->(x2,y2)."""
    # Parametric line: P(t) = (x1,y1) + t*((x2,y2)-(x1,y1))
    # Find t values where line crosses each gx[i] and gy[j]
    dx, dy = x2 - x1, y2 - y1

    t_values = [0.0, 1.0]

    if abs(dx) > 1e-15:
        for i, x in enumerate(gx):
            if min(x1,x2) < x < max(x1,x2):
                t_values.append((x - x1) / dx)

    if abs(dy) > 1e-15:
        for j, y in enumerate(gy):
            if min(y1,y2) < y < max(y1,y2):
                t_values.append((y - y1) / dy)

    t_values.sort()

    # Each interval [t_k, t_{k+1}] lies in a specific voxel
    voxel_set = set()
    for k in range(len(t_values) - 1):
        t_mid = 0.5 * (t_values[k] + t_values[k+1])
        xm = x1 + t_mid * dx
        ym = y1 + t_mid * dy
        i = np.searchsorted(gx, xm) - 1
        j = np.searchsorted(gy, ym) - 1
        if 0 <= i < len(gx)-1 and 0 <= j < len(gy)-1:
            voxel_set.add((i, j))

    return voxel_set
```

This directly identifies only the voxels that need clipping, in time proportional to the number of grid crossings (typically O(sqrt(N)) for a grid with N cells along one axis).

### 15.2 Bounding-Box + Corner Test

A simpler (but less selective) approach:

```
1. Compute polygon bounding box
2. Find grid index range [i_lo, i_hi] × [j_lo, j_hi] from bbox
3. For each voxel in this range:
   a. Test all 4 corners against the polygon (vectorized)
   b. All inside → fill = 1.0 (skip clipping)
   c. All outside → fill = 0.0 (skip clipping)
   d. Mixed → boundary voxel → apply clipping
```

Step 3a can be vectorized across all voxels in the bbox range simultaneously, making the classification very fast.

### 15.3 Performance Comparison

| Strategy | Voxels Requiring Clipping | Classification Cost |
|----------|--------------------------|-------------------|
| Naive (clip every voxel) | All in bbox | Very high |
| Edge-adjacency scan | Only edge-adjacent | Low (O(perimeter)) |
| Corner test filtering | Mixed + boundary | Moderate (O(bbox area)) |

The edge-adjacency scan is optimal but harder to implement. The corner test filtering is a good practical balance — it eliminates most voxels cheaply and only calls clipping for the mixed ones.

---

## 16. Existing Tools by Application Domain

### 16.1 Medical Imaging

- **DICOM-to-mesh** converters compute partial volume effects at organ boundaries
- **Partial volume effect** is a well-studied phenomenon in CT/MRI where a voxel contains multiple tissue types
- Methods: Gaussian mixture models, Markov random fields, and geometric intersection
- Libraries: ITK/VTK (via `itk::BoxSpatialObject`, `vtkPolyDataToImageStencil`)

### 16.2 CFD Meshing

- **Cut-cell methods** (cart3d, NASA): Exact polyhedron intersection for Cartesian grids
- **Volume-of-Fluid (VOF)** methods: Track fluid fraction per cell using geometric reconstruction
- **Immersed boundary methods**: Volume fraction weighting for fluid-solid interfaces
- Key software: INCA, PARIS Simulator, OpenFOAM (with ibmFoam)

### 16.3 3D Printing

- **Voxel-based slicers** (Monolith, nTopology): Multi-material voxel representation
- **Fill fraction** determines material mixing at boundaries
- **Marching cubes** is used to extract surfaces from fill-fraction voxel grids
- Patent: WO2019161218A9 -- "Multi-material mesh generation from fill-fraction voxel model data"

### 16.4 Electromagnetic Simulation

- **Tidy3D**: GDS import with conformal meshing, subpixel smoothing (anisotropic effective permittivity)
- **Meep (MIT)**: Subpixel smoothing with filling fraction for dielectric interfaces
- **Lumerical FDTD**: Conformal mesh refinement at material boundaries
- **Voxels-in-Cell (VIC)**: Subcell material representation for FDTD

### 16.5 Computer Graphics

- **A-Buffer**: Exact pixel coverage for anti-aliased rendering (Carpenter, 1984)
- **Conservative rasterization**: GPU hardware feature ensuring all touched pixels are flagged
- **Sparse Voxel Octrees**: Adaptive resolution voxelization (Laine & Karras, NVIDIA)
- **GigaVoxels**: Variable resolution voxel rendering with analytic prefiltering

---

## 17. Summary: Algorithm Comparison

| Method | Accuracy | Speed | Complexity | Best For |
|--------|----------|-------|------------|----------|
| **Center-point test** (current) | Low (binary) | Fastest | O(n) per polygon | Interior voxels |
| **Sutherland-Hodgman + Shoelace** | Exact | Fast | O(n) per voxel edge | 2D boundary voxels |
| **Shapely intersection** | Exact | Moderate | Library call | Quick implementation |
| **Stratified sampling** (NxN grid) | ~O(1/N^2) error | Moderate | O(N^2) per voxel | Prototyping, validation |
| **Monte Carlo** | ~O(1/sqrt(n)) | Slow for accuracy | O(n) per voxel | Complex shapes, testing |
| **r3d (3D polyhedron)** | Exact | Fast (C lib) | Complex setup | General 3D problems |
| **IRL (3D polyhedron)** | Exact | Faster than r3d | Complex setup | Multi-material 3D |
| **Coverage masks (A-buffer)** | ~2 digits | Very fast | Bit manipulation | GPU-accelerated |

### Recommended Implementation Order

1. **Phase 1 — Data structure:** Add `fill_frac: np.ndarray` (float32, same shape as `voxel_map`) to `VoxelGrid`. Initialize to 1.0 where `voxel_map != 0`, 0.0 where `voxel_map == 0`. Zero behavioral change.
2. **Phase 2 — Shapely boundary fill:** For boundary voxels (identified via corner test), compute exact fill fraction using `ShapelyPolygon(polygon).intersection(box(xmin,ymin,xmax,ymax)).area`. Store in `fill_frac`. Add area conservation assertion in debug mode.
3. **Phase 3 — Native Sutherland-Hodgman:** Replace Shapely calls with a hand-written clipping loop + Shoelace for performance. Add degenerate-case cleanup.
4. **Phase 4 — Diagonal polygon support:** Remove `NonManhattanEdgeError`. Use the edge-adjacency scan (Section 15.1) to identify boundary voxels crossed by diagonal edges, then apply partial fill to those voxels only.
5. **Phase 5 — Multi-material composition:** If downstream consumers need it, implement the full painter's-algorithm composition (Section 11.2) with sparse `mixed` storage (Section 12.3).

---

## 18. Key References

### Papers

1. **Sutherland & Hodgman** (1974). "Reentrant Polygon Clipping." *CACM*, 17(1), 32-42.
   - The polygon clipping algorithm; foundational for 2D partial fill.

2. **Carpenter** (1984). "The A-buffer, an antialiased hidden surface method." *SIGGRAPH*, 18(3), 103-108.
   - Exact pixel coverage computation; directly analogous to partial voxel fill.

3. **Powell & Abel** (2015). "An exact general remeshization scheme applied to physically conservative voxelization." *J. Comp. Phys.*, 297, 340-356.
   - The r3d algorithm for robust polyhedron intersection.

4. **Langer et al.** (NIST). "Calculating Voxel-Polyhedron Intersections for Meshing Images."
   - Robust voxel-polyhedron intersection using r3d, applied to image meshing.

5. **Ahn & Shashkov** (2007+). "Geometric algorithms for interface reconstruction." Multiple papers.
   - IRL library; half-edge data structure for polyhedron operations.

6. **Farjadpour et al.** (2006). "Improving accuracy by subpixel smoothing in FDTD." *Optics Letters*, 31(20), 2972-2974.
   - Anisotropic effective properties using filling fraction.

7. **Kallio** (2007). "Scanline Edge-Flag Algorithm for Antialiasing." *Graphics Programming Methods*, 203-226.
   - Efficient exact area coverage for polygon rasterization.

8. **Seo & Mittal** (2011). "A sharp-interface immersed boundary method." *J. Comp. Phys.*, 230, 7347-7363.
   - Cut-cell volume fraction computation in CFD.

9. **Icard et al.** (2022). "gVOF: An open-source package for unsplit geometric VOF methods." *Computer Physics Communications*.
   - VOF methods on arbitrary grids (structured and unstructured).

10. **Huang et al.** (1998). "An accurate method for voxelizing polygon meshes." *SI3D*.
    - Entry/exit intersection approach for mesh voxelization.

### Libraries

| Library | Language | Purpose | License |
|---------|----------|---------|---------|
| **Shapely** (GEOS) | Python/C++ | 2D polygon operations | BSD |
| **r3d** | C | 3D convex polyhedron intersection | MIT |
| **IRL** | C++ | General polyhedron intersection & moments | MIT |
| **gVOF** | Fortran/C++ | VOF methods for arbitrary grids | LGPL |
| **trimesh** | Python | 3D mesh voxelization (binary only) | MIT |
| **PyVista/VTK** | Python/C++ | General 3D visualization & mesh ops | BSD/MIT |
| **NIST OOF** | Python/C++ | Image-to-FEM meshing with voxel intersection | Public domain |

### Online Resources

- NIST OOF VSB page: https://www.ctcms.nist.gov/oof/vsb/
- Voxelization Algorithms Review (PMC): https://pmc.ncbi.nlm.nih.gov/articles/PMC8707769/
- Voxelisation Algorithms Encyclopedia (MDPI): https://encyclopedia.pub/entry/17782
- Carpenter A-Buffer paper: https://dl.acm.org/doi/pdf/10.1145/964965.808585

---

*Report prepared to inform the implementation of partial voxel filling in the gds2vox tool.*
