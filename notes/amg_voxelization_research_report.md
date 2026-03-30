# Algebraic Multigrid (AMG) Research Report
**Date:** 2026-03-27  
**Topic:** Lessons from AMG for GDS Voxelization  
**Objective:** Learn from algebraic multigrid grid coarsening and agglomeration techniques
---
## Executive Summary
Algebraic Multigrid (AMG) methods, widely used in computational fluid dynamics (CFD), heat transfer, and structural analysis, provide powerful techniques for generating hierarchical grids and coarsening fine meshes. Unlike geometric multigrid (GMG) which requires predefined mesh hierarchies, AMG constructs coarse grids algebraically from the fine grid structure.
**Key Insights for GDS Voxelization:**
1. **Element Agglomeration**: Grouping fine cells into coarse macro-elements can preserve geometric fidelity
2. **Quadtree/Octree-based coarsening**: Hierarchical spatial partitioning for controlled grid refinement
3. **Strength of Connection**: Matrix-based criteria for deciding which cells to group
4. **Volume-weighted averaging**: Preserving physical quantities during coarsening
---
## 1. Introduction to AMG
### 1.1 What is AMG?
Algebraic Multigrid is a class of methods for solving large sparse linear systems arising from PDE discretizations. Unlike Geometric Multigrid (GMG) which requires:
- Predefined mesh hierarchies
- Nested coarse-to-fine grids
- Geometric refinement rules
AMG builds coarse levels **algebraically** from the system matrix:
- Only requires the finest grid
- Constructs coarser matrices by agglomeration/aggregation
- No geometric mesh generation needed
```
GMG Hierarchy:           AMG Hierarchy:
Fine mesh               Fine grid matrix A
    ↓                          ↓
Coarse mesh             Agglomeration/aggregation
    ↓                          ↓
Coarser mesh            Coarse matrix A_c
    ↓                          ↓
...                     ...
```
### 1.2 AMG vs GMG Comparison
| Aspect | GMG | AMG |
|--------|-----|-----|
| **Mesh requirement** | Hierarchical meshes | Single fine mesh only |
| **Coarsening** | Geometric (h→2h) | Algebraic (matrix-based) |
| **Complex geometry** | Difficult | Robust |
| **Small features** | Coarse mesh issues | Handles naturally |
| **Setup cost** | Low | Higher (analysis phase) |
| **Performance** | Optimal when applicable | Slightly slower but more robust |
**For GDS Voxelization:** AMG's approach of building coarse grids from fine ones is directly applicable to hierarchical voxel representation.
---
## 2. Coarsening Strategies in AMG
### 2.1 Classical AMG Coarsening (Ruge-Stüben)
Based on **strength of connection** in the matrix graph:
```
Node i is strongly connected to j if:
    |A_ij| ≥ θ · max_{k≠i} |A_ik|
    
where θ is the strength threshold (typically 0.25-0.5)
```
**Coarsening Process:**
1. Build graph from matrix sparsity pattern
2. Identify strongly connected nodes
3. Select coarse nodes (C-points) such that:
   - Every fine node (F-point) is strongly connected to at least one C-point
   - C-points should not be strongly connected to each other
```
Fine grid:          Coarse grid selection:
                    
●───○───●           ● = C-point (coarse node)
│   │   │           ○ = F-point (fine node only)
○───●───○               
│   │   │           Strong connections shown
●───○───●           
```
### 2.2 Aggregation-Based AMG
Groups nodes into **aggregates** (non-overlapping sets):
```
Fine nodes:         Aggregates:
                    
1───2───3           (1,2,4,5)
│   │   │           (3,6)
4───5───6           (7,8,9)
│   │   │           
7───8───9           
```
**Aggregation Algorithms:**
- **Greedy aggregation**: Pick unaggregated node, aggregate with unaggregated neighbors
- **MIS-based**: Use Maximal Independent Set to select seeds, grow aggregates
- **Lloyd aggregation**: Iterative improvement for better-shaped aggregates
### 2.3 Element Agglomeration
For finite element/volume methods, elements (not nodes) are grouped:
```
Fine elements:      Agglomerated macro-elements:
┌─┬─┬─┐             ┌─────┬─┐
│ │ │ │             │     │ │
├─┼─┼─┤     →       ├─────┤ │
│ │ │ │             │  1  │2│
├─┼─┼─┤             │     │ │
│ │ │ │             └─────┴─┘
└─┴─┴─┘             
                    Macro-element = union of fine elements
```
**Properties:**
- Macro-elements are general polygons/polyhedra
- No remeshing required
- Naturally handles unstructured grids
**For GDS Voxelization:** Directly applicable - group fine voxels into coarse voxels.
---
## 3. Octree/Quadtree-Based Coarsening
### 3.1 Auxiliary Grid AMG
A hybrid approach combining geometric and algebraic multigrid:
```
Step 1: Build auxiliary structured grid
        (quadtree in 2D, octree in 3D)
        
Step 2: Associate fine mesh elements with octree cells
Step 3: Coarsen by merging children octants
```
**Depth Selection:**
```
For N fine grid vertices:
    Quadtree depth L ≤ floor(log(N)/log(4))
    Octree depth L ≤ floor(log(N)/log(8))
    
This ensures: 4^L < N (2D) or 8^L < N (3D)
```
### 3.2 Aggregation via Quadtree/Octree
```
Fine Level L:           Coarse Level L-1:
┌──┬──┬──┬──┐          
│ 0│ 1│ 2│ 3│          ┌────┬────┐
├──┼──┼──┤  │          │ A  │ B  │
│ 4│ 5│ 6│ 7│    →     ├────┼────┤
├──┼──┼──┼──┤          │ C  │ D  │
│ 8│ 9│10│11│          └────┴────┘
├──┼──┼──┼──┤          
│12│13│14│15│          A = aggregate(0,1,4,5)
└──┴──┴──┴──┘          B = aggregate(2,3,6,7)
                       etc.
```
**Benefits:**
- Predictable sparsity pattern (9-point stencil in 2D, 27-point in 3D)
- Explicit control of operator complexity
- Natural parallelism
- Efficient GPU implementation
**For GDS Voxelization:** Octree-based voxelization with controlled coarsening ratio.
---
## 4. Agglomeration Techniques
### 4.1 Volume Agglomeration for Finite Volume Methods
Coarse cells formed by fusing fine control volumes:
```
Algorithm: Volume Agglomeration
1. Select "seed" volume (typically near boundaries first)
2. Grow agglomerate by adding neighboring volumes
3. Stop when desired agglomeration ratio achieved
4. Mark volumes as agglomerated
5. Repeat until all volumes assigned
```
**Constraints:**
- **Convexity**: Agglomerated cells should be convex
- **Aspect ratio**: Avoid extreme elongations
- **Connectivity**: Must be simply connected
### 4.2 Graph-Based Agglomeration
Uses dual graph of the mesh:
```
Primal mesh:        Dual graph:
                    
┌─┬─┐               ┌───┐
│A│B│               │ A │───┐
├─┼─┤       →       └───┘   │
│C│D│                   │   │
└─┴─┘               ┌───┐   │
                    │ C │───┘
                    └───┘
                    
Edges connect elements sharing faces
```
**Coarsening:** Partition dual graph into connected subgraphs
- Use graph partitioners (METIS, ParMETIS)
- Each partition = one agglomerated element
### 4.3 Agglomeration Quality Metrics
| Metric | Formula | Target |
|--------|---------|--------|
| **Aspect ratio** | (longest edge)/(shortest edge) | < 10 |
| **Compactness** | Area/Perimeter² | Maximize |
| **Size ratio** | max(A_i)/min(A_i) | < 4 |
---
## 5. Restriction and Prolongation
### 5.1 Volume-Weighted Restriction
Transfer from fine to coarse:
```
For flow variables:
    W_coarse = (Σ w_i · A_i) / (Σ A_i)
    
where:
    w_i = fine grid variable
    A_i = fine cell area/volume
```
For residuals:
```
    R_coarse = Σ R_i   (direct sum)
```
### 5.2 Prolongation (Coarse-to-Fine Transfer)
```
Piecewise constant:       Linear interpolation:
                          
Coarse: ┌───┐            Coarse: ●─────●
        │ W │                    w₁    w₂
        └───┘                        
Fine:   ┌─┬─┐            Fine:   w₁'───w₂'
        │w₁│w₂│                    
        └─┴─┘            w₁' = (3w₁ + w₂)/4
        w₁ = w₂ = W      w₂' = (w₁ + 3w₂)/4
```
---
## 6. Lessons for GDS Voxelization
### 6.1 Hierarchical Voxel Representation
**Current approach (Impl1 & Impl2):**
- Single-level non-uniform grid
- Grid aligned with polygon vertices
**AMG-inspired improvement:**
```
Hierarchical Voxel Grid:
Level 0 (Coarse):       Level 1:                Level 2 (Fine):
┌─────┬─────┐          ┌───┬───┬───┬───┐      ┌─┬─┬─┬─┬─┬─┬─┬─┐
│     │     │          │   │   │   │   │      │ │ │ │ │ │ │ │
│  A  │  B  │    →     ├───┼───┼───┼───┤  →   ├─┼─┼─┼─┼─┼─┼─┤
│     │     │          │   │   │   │   │      │ │ │ │ │ │ │ │
├─────┼─────┤          ├───┼───┼───┼───┤      ├─┼─┼─┼─┼─┼─┼─┤
│  C  │  D  │          │   │   │   │   │      │ │ │ │ │ │ │ │
│     │     │          └───┴───┴───┴───┘      └─┴─┴─┴─┴─┴─┴─┘
└─────┴─────┘          
```
**Benefits:**
- Multi-resolution representation
- Efficient storage (store fine level only where needed)
- Fast traversal algorithms
### 6.2 Voxel Agglomeration
**Technique:** Group fine voxels into coarse voxels based on:
1. **Material homogeneity**: Only agglomerate same-material voxels
2. **Geometric proximity**: Spatial neighbors
3. **Boundary preservation**: Don't agglomerate across material interfaces
```python
def agglomerate_voxels(voxel_grid, target_ratio=8):
    """
    Group fine voxels into coarse voxels.
    target_ratio: 8 means 2x2x2 grouping in 3D
    """
    coarse_grid = {}
    
    for (i, j, k) in fine_voxels:
        # Compute coarse index
        ci, cj, ck = i//2, j//2, k//2
        
        # Check material consistency
        if all_same_material(fine_voxels_in_cell):
            coarse_grid[(ci, cj, ck)] = material
        else:
            # Mixed cell - mark as boundary
            coarse_grid[(ci, cj, ck)] = 'mixed'
    
    return coarse_grid
```
### 6.3 Quadtree/Octree-Based Voxelization
**Implementation:**
```python
class OctreeVoxelizer:
    def __init__(self, max_depth=6):
        self.max_depth = max_depth
        self.root = OctreeNode(level=0)
    
    def insert_polygon(self, polygon):
        """Insert polygon into octree, refining as needed."""
        self._insert_recursive(self.root, polygon)
    
    def _insert_recursive(self, node, polygon):
        if node.level == self.max_depth:
            # Leaf node - store material
            node.material = self.compute_material(polygon)
            return
        
        # Check if polygon intersects this node
        if not self.intersects(node.bounds, polygon):
            node.material = 'air'
            return
        
        # Subdivide
        node.subdivide()
        for child in node.children:
            self._insert_recursive(child, polygon)
```
**Advantages over current approach:**
- **Adaptive resolution**: Deeper levels only where needed
- **Fast queries**: O(log n) for point location
- **Memory efficient**: Don't store uniform regions at fine resolution
### 6.4 Volume-Preserving Coarsening
From AMG restriction operators:
```python
def compute_coarse_voxel(fine_voxels):
    """
    Compute coarse voxel properties from fine voxels.
    Preserves total material volume.
    """
    total_volume = 0
    material_volumes = defaultdict(float)
    
    for voxel in fine_voxels:
        vol = voxel.volume
        total_volume += vol
        material_volumes[voxel.material] += vol
    
    # Primary material: majority by volume
    primary_material = max(material_volumes, key=material_volumes.get)
    
    # Store volume fractions for mixed cells
    volume_fractions = {
        mat: vol/total_volume 
        for mat, vol in material_volumes.items()
    }
    
    return CoarseVoxel(
        primary_material=primary_material,
        volume_fractions=volume_fractions,
        is_mixed=len(material_volumes) > 1
    )
```
### 6.5 Strength of Connection for Voxel Grouping
Apply AMG's concept to decide which voxels to group:
```python
def voxel_strength_of_connection(voxel1, voxel2):
    """
    Measure how "strongly" two voxels should be grouped.
    Higher = more likely to agglomerate.
    """
    # Same material = strong connection
    if voxel1.material == voxel2.material:
        material_strength = 1.0
    else:
        material_strength = 0.0
    
    # Geometric proximity
    distance = np.linalg.norm(
        np.array(voxel1.center) - np.array(voxel2.center)
    )
    proximity_strength = 1.0 / (1.0 + distance)
    
    # Interface penalty
    if is_material_interface(voxel1, voxel2):
        interface_penalty = 0.0
    else:
        interface_penalty = 1.0
    
    return material_strength * proximity_strength * interface_penalty
```
---
## 7. Multi-Level Voxel Grid Structure
### 7.1 Proposed Data Structure
```python
@dataclass
class MultiLevelVoxelGrid:
    """
    Hierarchical voxel grid inspired by AMG coarsening.
    """
    # Level 0: Cost
    # Level n: Finest
    levels: List[VoxelGridLevel]
    
    # Parent-child relationships
    parent_map: Dict[Tuple[int, int, int, int],  # (level, i, j, k)
                     Tuple[int, int, int, int]]  # parent coords
    
    # Volume fractions at each level
    volume_data: List[np.ndarray]
@dataclass
class VoxelGridLevel:
    level: int
    nx: int
    ny: int
    nz: int
    dx: float  # cell size at this level
    material_map: np.ndarray  # (nx, ny, nz) of material IDs
    
    # For mixed cells: volume fractions
    volume_fractions: Optional[Dict[int, Dict[int, float]]] = None
```
### 7.2 Coarsening Strategy
```
Level N (Finest):       Level N-1:              Level N-2:
Non-uniform grid        2x2x2 agglomeration    4x4x4 agglomeration
aligned with            preserving material    preserving material
geometry                boundaries             boundaries
┌──┬──┬──┬──┐          
│Si│Si│  │  │          ┌──────┬──────┐        
├──┼──┼──┤  │          │  Si  │ Air  │        ┌────────┬────────┐
│Si│Si│  │  │    →     │ 80%  │      │   →    │  Si    │  Air   │
├──┼──┼──┼──┤          ├──────┼──────┤        │  40%   │        │
│  │  │Ox│Ox│          │ Air  │  Ox  │        ├────────┼────────┤
│  │  │Ox│Ox│          │      │ 20%  │        │  Air   │  Ox    │
└──┴──┴──┴──┘          └──────┴──────┘        │        │  20%   │
                                               └────────┴────────┘
```
### 7.3 Use Cases
| Use Case | Level Selection | Benefit |
|----------|----------------|---------|
| **Quick preview** | Level 0-1 | Fast rendering, low memory |
| **Volume calculation** | Level 1-2 | Good accuracy, reasonable speed |
| **FDTD input** | Level N (finest) | Full accuracy |
| **Manufacturing** | Level N with boundary tracking | Exact geometry |
| **Optimization** | Adaptive refinement | Focus compute where needed |
---
## 8. Implementation Recommendations
### 8.1 Immediate Improvements
**1. Add Octree-Based Refinement:**
```python
class AdaptiveVoxelizer:
    def voxelize_with_refinement(self, component, 
                                  base_grid_size=1.0,
                                  max_refinement=3):
        """
        Start with coarse grid, refine near boundaries.
        """
        # Start coarse
        coarse = self.build_coarse_grid(base_grid_size)
        
        # Refine where needed
        for level in range(max_refinement):
            refine_cells = self.identify_boundary_cells(coarse)
            coarse = self.refine_cells(coarse, refine_cells)
        
        return coarse
```
**2. Volume-Preserving Coarsening:**
```python
def coarsen_voxel_grid(voxel_grid, coarsening_ratio=2):
    """
    Create coarser representation preserving material volumes.
    """
    # Group voxels
    # Compute volume fractions
    # Store mixed-cell information
```
### 8.2 Advanced Features
**1. Multi-Level Access:**
```python
# Get voxel at any level
grid.get_voxel(level=2, i=10, j=20, k=5)
# Query at physical position (returns finest level)
grid.query(x=1.5, y=2.3, z=0.1)
```
**2. Adaptive Refinement Regions:**
```python
# Define refinement zones
grid.add_refinement_region(
    bounds={'xmin': 0, 'xmax': 10, 'ymin': 0, 'ymax': 5},
    level=3  # Extra refinement in this region
)
```
---
## 9. Summary Table: AMG → GDS Voxelization
| AMG Concept | GDS Voxelization Equivalent | Implementation Priority |
|-------------|----------------------------|------------------------|
| **Element agglomeration** | Voxel grouping | High - for multi-resolution |
| **Octree coarsening** | Hierarchical voxel grid | High - for adaptive meshing |
| **Strength of connection** | Material+proximity grouping | Medium - for quality |
| **Volume restriction** | Volume-preserving coarsening | High - for accuracy |
| **MIS coarsening** | Seed-based voxel grouping | Medium |
| **Graph partitioning** | METIS-based agglomeration | Low - advanced feature |
| **Prolongation** | Interpolation for mixed cells | Medium |
---
## 10. References
### Key Papers
1. **Ruge & Stüben** (1987). "Algebraic multigrid." In *Multigrid Methods*, 73-130.
   - Foundation of classical AMG coarsening
2. **Vaněk et al.** (1996). "Algebraic multigrid based on smoothed aggregation for second and fourth order problems." *Computing*, 56(3), 179-196.
   - Aggregation-based AMG
3. **Wang et al.** (2012). "A Parallel Auxiliary Grid AMG Method for GPU." arXiv:1209.5421.
   - Octree-based AMG for parallel computing
4. **Chan et al.** (1998). "Agglomeration Multigrid for 2-D Turbulent Viscous Flows."
   - Element agglomeration techniques
5. **Christensen** (2016). "Multilevel techniques for Reservoir Simulation." PhD Thesis, DTU.
   - AMGe (element-based AMG)
### Software Documentation
- **COMSOL AMG Solver**: https://www.comsol.com/blogs/using-the-algebraic-multigrid-amg-method-for-large-cfd-simulations
- **NGSolve AMG**: https://docu.ngsolve.org/v6.2.2406/i-tutorials/unit-2.1.5-amg/amg.html
- **Trilinos ML**: https://trilinos.github.io/ml.html
---
*Report prepared to inform the balanced final implementation of GDS voxelizer with hierarchical and adaptive capabilities.*
