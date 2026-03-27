# FDTD Grid Treatment Research Report

**Date:** 2026-03-27  
**Topic:** Lessons from FDTD Methods for GDS Voxelization  
**Objective:** Understand how FDTD methods handle geometric shapes on grids to inform our voxelization approach

---

## Executive Summary

This report summarizes findings from research on how FDTD (Finite-Difference Time-Domain) methods handle geometric shapes on computational grids. FDTD is particularly relevant to our GDS voxelization problem because:

1. Both require discretizing continuous geometry onto a grid
2. Both face the "staircase" or "pixellization" problem at material boundaries
3. Both must balance accuracy vs. computational cost
4. FDTD has decades of research on non-uniform grids and subcell modeling

**Key Insights for GDS Voxelization:**
- Non-uniform grids can reduce computational cost by 20-64x while maintaining accuracy
- **Subpixel smoothing** is crucial for second-order convergence (vs. first-order without)
- Effective material properties at interfaces can significantly improve accuracy
- Grid alignment with material boundaries is the most important factor for accuracy

---

## 1. FDTD Grid Fundamentals

### 1.1 The Yee Grid

FDTD uses the Yee grid - a staggered Cartesian grid where:
- Electric field components (Ex, Ey, Ez) are defined on cell edges
- Magnetic field components (Hx, Hy, Hz) are defined on cell faces
- Material properties (ε, μ) are defined at cell centers

```
Yee Cell (2D cross-section):

    Ex(i,j+1)   Ex(i+1,j+1)
         |           |
    ----●-----------●----  ← Hy(i,j+1)
         |           |
    Ey(i,j)   ε(i,j)  Ey(i+1,j)
         |     ●     |
    ----●-----------●----  ← Hy(i,j)
         |           |
    Ex(i,j)     Ex(i+1,j)
```

### 1.2 The Staircase Problem

When curved or diagonal boundaries are discretized on a Cartesian grid:

```
Continuous Boundary:    Staircase Approximation:

    /‾‾‾‾‾‾‾‾\              +--+--+--+--+
   /          \             |  |XX|XX|  |
  /            \     →      +--+--+--+--+
 |              |            |XX|XX|XX|XX|
  \            /             +--+--+--+--+
   \          /              |XX|XX|XX|XX|
    \________/               +--+--+--+--+
```

**Consequences:**
- First-order error (O(Δx)) at material interfaces
- Spurious resonant modes
- Field singularities at corners
- Area/volume errors in geometric representation

**For GDS Voxelization:** This is directly analogous to our voxelization problem - we must decide how to represent polygon edges that don't align with our grid.

---

## 2. Non-Uniform and Adaptive Grids in FDTD

### 2.1 Types of Non-Uniform Grids

| Type | Description | Use Case |
|------|-------------|----------|
| **Graded Mesh** | Smoothly varying cell sizes | Large domains with localized features |
| **Subgridding** | Fine grid nested in coarse grid | Critical regions requiring high resolution |
| **AMR** (Adaptive Mesh Refinement) | Dynamically refined during simulation | Time-evolving problems |
| **Conformal** | Grid follows boundaries | Curved surfaces |

### 2.2 Subgridding Benefits

From research papers:
- **Speedup:** Up to 64x faster than uniform fine grid (1/4 subgrid in 3D = 4³ = 64x fewer cells)
- **Memory reduction:** Proportional to cell count reduction
- **Accuracy:** Maintained if subgrid boundaries are handled correctly

**Key Challenge:** Reflections at coarse-fine boundaries must be minimized (< 10⁻⁸ demonstrated).

### 2.3 Grid Generation Rules (from FDTD Literature)

Empirically derived best practices:

1. **Maximum cell size:** λ/10 (wavelength/10) for propagation problems
2. **Minimum feature resolution:** At least 2 cells across smallest feature
3. **Grading ratio:** ≤ 1.2 (cell size should not change by more than 20% between adjacent cells)
4. **Courant stability:** Δt ≤ 1/(c√(Σ1/Δxᵢ²))

**For GDS Voxelization:**
- Our min_grid_size/max_grid_size parameters in Impl1/Impl2 follow similar logic
- The 1.2 grading ratio is a useful constraint we could add
- We don't have time-step stability concerns, but memory efficiency is similar

---

## 3. Subpixel Smoothing: The Key Innovation

### 3.1 The Problem

Standard FDTD assigns a single material to each cell based on center-point sampling:

```
Cell partially filled with Material 2 (red):

+----------+
|  /‾‾‾‾\  |
| /      \ |   ← If center is in Material 1,
||   XX   ||       entire cell becomes Material 1
||   XX   ||       → Volume error
| \      / |
|  \____/  |
+----------+
```

This creates:
- First-order convergence (error ∝ Δx)
- Discontinuous jumps when geometry moves slightly
- Poor accuracy for resonant structures

### 3.2 The Solution: Anisotropic Subpixel Smoothing

Meep (MIT's FDTD package) uses perturbation theory to derive an **effective permittivity tensor**:

```
ε_eff = ε_∥(I - n⊗n) + ε_⊥(n⊗n)

where:
- n = unit normal vector to interface
- ε_∥ = arithmetic mean = s·ε₂ + (1-s)·ε₁
- ε_⊥ = harmonic mean = [s/ε₂ + (1-s)/ε₁]⁻¹
- s = filling ratio (volume fraction of material 2)
```

**Physical Interpretation:**
- Fields **parallel** to interface use arithmetic mean (continuous across boundary)
- Fields **perpendicular** to interface use harmonic mean (discontinuous across boundary)

### 3.3 Convergence Comparison

From Meep documentation and Farjadpour et al. (2006):

| Method | Convergence | Comment |
|--------|-------------|---------|
| Staircase (no smoothing) | O(Δx) | First-order, discontinuous |
| Isotropic averaging | O(Δx) | First-order, continuous |
| Anisotropic subpixel | O(Δx²) | **Second-order**, continuous |

**Visual convergence comparison:**

```
Error vs Resolution:

1e0 ┤
    │  ● Staircase
1e-1┤     ●
    │        ●
1e-2┤           ●
    │              ●
1e-3┤  ■ Anisotropic
    │     ■
    │        ■
1e-4┤           ■
    │              ■
1e-5┤─────────────────────
      10  20   40   80  160  Resolution
```

### 3.4 Implementation in Meep

For interface voxels, Meep computes:
1. **Filling fraction** (s): Volume of material 2 in voxel
2. **Local normal vector** (n): Direction of interface
3. **Effective tensor**: Using analytic formulas

**Key Papers:**
- Farjadpour et al., "Improving accuracy by subpixel smoothing...", Optics Letters (2006)
- Oskooi et al., "Accurate finite-difference...", Optics Letters (2009)

---

## 4. Voxel-Based Material Representation

### 4.1 Voxel-in-Cell (VIC) Method

The VIC method allows subcell structures within FDTD cells:

```
FDTD Cell (coarse):
+------------------+
|  Voxel 1 | Vox 2 |    Each voxel can have
|----------|-------|    different material
|  Voxel 3 | Vox 4 |
+------------------+

Effective permittivity:
1/ε** = (1/V_cell) · Σ (V_k/ε_k)
```

**Benefits:**
- Accounts for discontinuity of normal E-field
- More accurate than simple volume averaging
- Can handle dispersive materials in subcells

**For GDS Voxelization:** We could track not just "which material is in voxel" but "what fraction of voxel is filled" for boundary voxels.

### 4.2 Filling Ratio Computation

FDTD methods use various approaches to compute material filling in partially-filled cells:

1. **Subcell sampling:** Divide cell into N×N×N subcells, count fractions
2. **Analytic geometry:** Compute intersection of primitive shapes with cell
3. **Level set methods:** Use signed distance functions

**Trade-offs:**
- Subcell sampling: Simple but expensive for high N
- Analytic: Fast and exact but complex for arbitrary polygons
- Level set: Good for smooth surfaces, not ideal for Manhattan geometry

---

## 5. Diagonal and Curved Surface Handling

### 5.1 Conformal FDTD (CFDTD)

Instead of staircasing, conformal methods modify update equations near boundaries:

```
Standard FDTD:          Conformal FDTD:

+--+--+--+              +--+--+--+
|  |XX|  |              |  /‾‾\  |
+--+--+--+              +-/----\-+
|XX|XX|XX|      →      |XX|    XX|
+--+--+--+              +-\____/-+
|XX|XX|XX|              |  \__/  |
+--+--+--+              +--+--+--+
```

**Techniques:**
- **Contour Path FDTD (CP-FDTD):** Maxwell's equations in integral form
- **Yu-Mittra methods:** Weighted effective permittivities
- **Uniformly Stable Conformal (USC):** Maintains CFL stability

### 5.2 Yu-Mittra Methods

For PEC/dielectric interfaces:

```
Method 1 (PEC):         Method 2 (Dielectric):

Reduce contour C        Weight ε by fraction
+----------+            +----------+
|    C1    |            |  ε1 | ε2 |
|  +----+  |            |-----|----|
|  |    |  |            |  ε1 | ε2 |
|  +----+  |            +----------+
|    C2    |
+----------+
```

**For GDS Voxelization:** The Yu-Mittra approach of weighting by fraction could inspire our handling of partially-filled voxels at material boundaries.

---

## 6. Lessons for GDS Voxelization

### 6.1 Grid Generation Insights

**From FDTD practice:**

| Lesson | Application to GDS Voxelization |
|--------|--------------------------------|
| Grid boundaries should align with material interfaces | Our vertex-based grid generation is correct |
| Grading ratio ≤ 1.2 prevents numerical artifacts | Add constraint to merge/subdivide logic |
| Fine resolution only where needed | Our non-uniform approach is optimal |
| Subgridding for critical features | Could add "refinement regions" around small features |

### 6.2 Material Interface Handling

**Current approach (Impl1 & Impl2):**
- Binary assignment: voxel is material A or B
- Based on center-point test (point-in-polygon)

**FDTD-inspired improvements:**

1. **Filling Fraction Tracking:**
   ```python
   @dataclass
   class Voxel:
       primary_material: int  # Material with largest fraction
       filling_fraction: float  # Fraction of primary material (0.5-1.0)
       # Could also track interface normal for anisotropic properties
   ```

2. **Effective Material Computation:**
   For voxels at material interfaces, could compute effective properties:
   ```python
   def compute_effective_property(voxel, material_props):
       if voxel.filling_fraction > 0.9:
           return material_props[voxel.primary_material]
       else:
           # Weighted average or anisotropic tensor
           return blend_properties(voxel, material_props)
   ```

3. **Subvoxel Sampling:**
   For critical boundary voxels, sample at subvoxel resolution:
   ```python
   def compute_filling_fraction(polygon, voxel_bounds, n_samples=5):
       # Monte Carlo or grid sampling within voxel
       # Return fraction of samples inside polygon
   ```

### 6.3 Diagonal Edge Handling Comparison

| Approach | FDTD Method | Our Voxelization |
|----------|-------------|------------------|
| Staircasing | Standard, first-order error | Current default |
| Subpixel smoothing | Anisotropic averaging | Not implemented |
| Conformal | Modified update equations | Not applicable (no field update) |
| Grid alignment | Mesh refinement | DiagonalAwareVoxelizer (Impl1) |

**Recommendation:** Add subpixel filling fraction computation for boundary voxels along diagonal edges.

### 6.4 Accuracy-Convergence Trade-offs

From FDTD literature:

```
Convergence Rate vs Method:

Staircasing (current):      O(Δx)    - First order
Volume averaging:           O(Δx)    - First order, but smoother
Anisotropic smoothing:      O(Δx²)   - Second order
```

**For voxelization:** If our voxelized output will be used for:
- **Volume calculations:** Current approach may be sufficient
- **FDTD input:** Implement filling fractions for better accuracy
- **Manufacturing:** Need exact boundary representation

---

## 7. Specific Recommendations

### 7.1 Immediate Improvements

Based on FDTD research, add these features:

1. **Filling Fraction Computation:**
   ```python
   def compute_voxel_filling(polygon, x_bounds, y_bounds, z_bounds, 
                            n_subsamples=5):
       """Compute material filling fraction using subvoxel sampling."""
       # For boundary voxels, sample at higher resolution
       # Return fraction [0,1] for material occupancy
   ```

2. **Grading Ratio Constraint:**
   ```python
   def enforce_grading_ratio(coords, max_ratio=1.2):
       """Ensure adjacent cell sizes differ by at most 20%."""
       # Insert intermediate points if ratio exceeded
   ```

3. **Interface Normal Tracking:**
   ```python
   @dataclass
   class VoxelGrid:
       # ... existing fields ...
       interface_normals: Optional[np.ndarray] = None  # Shape: (nx, ny, nz, 3)
   ```

### 7.2 Advanced Features

1. **Adaptive Refinement:**
   ```python
   def refine_critical_regions(voxel_grid, refinement_regions):
       """Increase resolution in specified regions."""
       # Similar to FDTD subgridding
   ```

2. **Multi-Material Voxels:**
   ```python
   @dataclass
   class MultiMaterialVoxel:
       materials: Dict[int, float]  # material_id -> fraction
   ```

### 7.3 Validation Approach

From FDTD validation methodology:

1. **Analytic test cases:** Sphere, cylinder (known volume)
2. **Convergence studies:** Show error vs. resolution
3. **Conservation checks:** Total material volume should be preserved
4. **Comparison to high-resolution:** Use fine grid as "exact" solution

---

## 8. Summary Table: FDTD → GDS Voxelization

| FDTD Concept | GDS Voxelization Equivalent | Implementation Priority |
|--------------|----------------------------|------------------------|
| Yee grid | Voxel grid center/material | ✓ Already implemented |
| Staircasing | Binary voxel assignment | ✓ Default behavior |
| Subpixel smoothing | Filling fraction tracking | High - add for accuracy |
| Anisotropic ε tensor | Interface normal tracking | Medium - for anisotropic props |
| Graded mesh | Non-uniform grid | ✓ Already implemented |
| Subgridding | Local refinement | Medium - for critical features |
| Conformal mesh | Grid alignment with edges | ✓ DiagonalAwareVoxelizer |
| Yu-Mittra | Weighted material assignment | High - for interfaces |
| VIC method | Subvoxel sampling | Medium - for accuracy |

---

## 9. References

### Key Papers

1. **Farjadpour et al.** (2006). "Improving accuracy by subpixel smoothing in the finite-difference time domain." *Optics Letters*, 31(20), 2972-2974.
   - Foundation of anisotropic subpixel smoothing

2. **Oskooi et al.** (2009). "Accurate finite-difference time-domain simulation of anisotropic media by subpixel smoothing." *Optics Letters*, 34(18), 2778-2780.
   - Extension to anisotropic materials

3. **Yu & Mittra** (2001). "A conformal finite difference time domain technique for modeling curved dielectric surfaces." *IEEE Microwave and Wireless Components Letters*, 11(1), 25-27.
   - Conformal FDTD methods

4. **Zagorodnov et al.** (2003). "A uniformly stable conformal FDTD-method in Cartesian grids." *IEEE Transactions on Antennas and Propagation*.
   - Stability in conformal methods

5. **Nehls** (2023). "Locally-Refined and Semi-Conformal Mesh for FDTD." PhD Thesis, University of Arizona.
   - Comprehensive review of FDTD grid techniques

### Software Documentation

- **Meep:** https://meep.readthedocs.io/en/latest/Subpixel_Smoothing/
- **Lumerical FDTD:** https://optics.ansys.com/hc/en-us/articles/360034382614
- **Tidy3D:** https://www.flexcompute.com/tidy3d/examples/notebooks/AutoGrid/

---

*Report prepared to inform the balanced final implementation of GDS voxelizer.*
