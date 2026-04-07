"""Voxelizer engine — converts GDS polygons + layer stack into a VoxelGrid.

Pipeline:
  1. Collect polygon vertices → build non-uniform Grid (XY from vertices, Z from layers)
  2. For each layer (painter's algorithm order):
     a. Find the Z-slice range occupied by the layer
     b. Rasterize that layer's polygons onto the XY voxel centres
     c. Assign material ID to matching voxels
  3. Return VoxelGrid
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .grid import Grid, _deduplicate_axis
from .interval_tree import Interval, IntervalTree
from .io import load_gds_polygons
from .layer_stack import LayerInfo, LayerStack
from .voxel_grid import VoxelGrid


class NonManhattanEdgeError(ValueError):
    """Raised when a polygon contains a non-axis-aligned (diagonal) edge."""


def _check_manhattan(
    polygons_per_layer: dict[tuple[int, int], list[np.ndarray]],
    tolerance: float,
) -> None:
    """Raise :class:`NonManhattanEdgeError` if any polygon edge is diagonal.

    An edge is diagonal when *both* ``abs(dx)`` and ``abs(dy)`` exceed
    *tolerance*.  Axis-aligned edges (horizontal or vertical within
    tolerance) pass.
    """
    for layer_key, polys in polygons_per_layer.items():
        for pidx, poly in enumerate(polys):
            dx = np.abs(np.diff(poly[:, 0]))
            dy = np.abs(np.diff(poly[:, 1]))
            diag = (dx > tolerance) & (dy > tolerance)
            if np.any(diag):
                indices = np.nonzero(diag)[0]
                edges = [
                    (
                        float(poly[i, 0]), float(poly[i, 1]),
                        float(poly[i + 1, 0]), float(poly[i + 1, 1]),
                    )
                    for i in indices
                ]
                raise NonManhattanEdgeError(
                    f"Layer {layer_key}, polygon {pidx}: "
                    f"{len(edges)} non-axis-aligned edge(s): "
                    f"first edge ({edges[0][0]:.4g}, {edges[0][1]:.4g})"
                    f"→({edges[0][2]:.4g}, {edges[0][3]:.4g})"
                )


def _simplify_polygon(poly: np.ndarray, tol: float = 1e-9) -> np.ndarray:
    """Remove collinear vertices from polygon.
    
    A vertex is collinear if it lies on the straight line between
    its previous and next neighbors (for axis-aligned Manhattan edges).
    
    Parameters
    ----------
    poly : (N, 2) array
        Closed polygon (first vertex == last vertex).
    tol : float
        Tolerance for collinearity check.
    
    Returns
    -------
    np.ndarray
        Simplified polygon with collinear vertices removed.
    """
    n = len(poly)
    if n <= 4:  # Need at least 4 vertices for a closed rectangle
        return poly
    
    # Vectorized collinearity check (exclude closing vertex)
    v1 = poly[1:-1] - poly[:-2]
    v2 = poly[2:] - poly[1:-1]
    
    is_horizontal = (np.abs(v1[:, 1]) < tol) & (np.abs(v2[:, 1]) < tol)
    is_vertical = (np.abs(v1[:, 0]) < tol) & (np.abs(v2[:, 0]) < tol)
    collinear = is_horizontal | is_vertical
    
    if not np.any(collinear):
        return poly
    
    mask = np.ones(n, dtype=bool)
    mask[1:-1] = ~collinear
    return poly[mask]


def _simplify_polygons(
    polygons_per_layer: dict[tuple[int, int], list[np.ndarray]],
    tol: float = 1e-9,
) -> dict[tuple[int, int], list[np.ndarray]]:
    """Simplify all polygons by removing collinear vertices."""
    result: dict[tuple[int, int], list[np.ndarray]] = {}
    for layer_key, polys in polygons_per_layer.items():
        result[layer_key] = [_simplify_polygon(p, tol) for p in polys]
    return result


@dataclass(frozen=True, slots=True)
class _ScanEdge:
    """Non-horizontal polygon edge for scanline filling."""

    ymin: float
    ymax: float
    x1: float
    y1: float
    inv_slope: float

    def x_at(self, y: float) -> float:
        return self.x1 + (y - self.y1) * self.inv_slope


def _build_edge_interval_tree(
    polygon: np.ndarray,
    tolerance: float,
) -> IntervalTree[_ScanEdge] | None:
    """Create an interval tree over a polygon's non-horizontal edges."""
    intervals: list[Interval[_ScanEdge]] = []

    for x1, y1, x2, y2 in zip(
        polygon[:-1, 0],
        polygon[:-1, 1],
        polygon[1:, 0],
        polygon[1:, 1],
        strict=False,
    ):
        dy = float(y2 - y1)
        dx = float(x2 - x1)
        if abs(dy) <= tolerance:
            continue

        ymin = min(float(y1), float(y2))
        ymax = max(float(y1), float(y2))
        if ymax - ymin <= tolerance:
            continue

        intervals.append(Interval(
            start=ymin,
            end=ymax,
            payload=_ScanEdge(
                ymin=ymin,
                ymax=ymax,
                x1=float(x1),
                y1=float(y1),
                inv_slope=dx / dy,
            ),
        ))

    if not intervals:
        return None
    return IntervalTree(intervals)


def _fill_polygon_scanlines(
    voxel_map: np.ndarray,
    polygon: np.ndarray,
    cx: np.ndarray,
    cy: np.ndarray,
    i_start: int,
    i_end: int,
    j_start: int,
    j_end: int,
    k_start: int,
    k_end: int,
    material_id: int,
    tolerance: float,
) -> None:
    """Rasterize one polygon with a physical-space scanline fill.

    Voxel centers that land exactly on a polygon boundary are treated as
    filled. This makes the scanline path robust for diagonal edges on a
    non-uniform grid, where a center can legitimately align with an edge.
    """
    edge_tree = _build_edge_interval_tree(polygon, tolerance)
    if edge_tree is None:
        return

    sub_cx = cx[i_start:i_end]
    sub_cy = cy[j_start:j_end]

    for j_offset, y in enumerate(sub_cy):
        active_edges = edge_tree.query_point(float(y))
        if len(active_edges) < 2:
            continue

        intersections = np.array(
            [edge.x_at(float(y)) for edge in active_edges],
            dtype=np.float64,
        )
        intersections.sort()

        n_pairs = len(intersections) // 2
        if n_pairs == 0:
            continue

        spans = intersections[: 2 * n_pairs].reshape(n_pairs, 2)
        row_index = j_start + j_offset
        for x_left, x_right in spans:
            span_tol = max(
                tolerance,
                np.finfo(np.float64).eps * max(1.0, abs(x_left), abs(x_right)),
            )
            left = int(np.searchsorted(sub_cx, x_left - span_tol, side="left"))
            right = int(np.searchsorted(sub_cx, x_right + span_tol, side="right"))
            if left < right:
                voxel_map[
                    i_start + left:i_start + right,
                    row_index,
                    k_start:k_end,
                ] = material_id


# -----------------------------------------------------------------------
#  Axis-separable coordinate merging (sweep-merge)
# -----------------------------------------------------------------------

def _sweep_merge_1d(
    coords: np.ndarray,
    grid_size: float,
    protected: np.ndarray | None = None,
) -> np.ndarray:
    """Merge nearby 1-D coordinates via vectorized sorted-sweep clustering.

    Exploits axis separability of the non-uniform Cartesian grid:
    each axis is processed independently in O(N log N) time (sort) +
    O(N) sweep, fully vectorized with numpy — no Python loops over
    coordinate values.

    Algorithm
    ---------
    1. ``np.unique`` — sort and exact-dedup.
    2. Label clusters via ``cumsum`` on boolean gap mask (gap > grid_size).
    3. Per-cluster centroid, snapped to nearest ``grid_size`` multiple.
    4. Final ``np.unique`` (snapping can merge distinct clusters).
    5. Protected coordinates (bounding-box limits) override nearest rep.

    Parameters
    ----------
    coords : 1-D float array
        Raw coordinate values (unsorted, may contain duplicates).
    grid_size : float
        Design grid spacing; coordinates within this distance cluster.
    protected : 1-D float array or None
        Coordinates that must be preserved exactly.

    Returns
    -------
    np.ndarray
        Sorted, merged representative coordinates.
    """
    uniq = np.unique(coords)
    if len(uniq) <= 1:
        return uniq

    # ---- cluster assignment (vectorized) ----
    gaps = np.diff(uniq)
    cluster_ids = np.empty(len(uniq), dtype=np.intp)
    cluster_ids[0] = 0
    cluster_ids[1:] = np.cumsum(gaps > grid_size)
    n_clusters = int(cluster_ids[-1]) + 1

    # ---- per-cluster representative ----
    counts = np.bincount(cluster_ids, minlength=n_clusters).astype(np.float64)
    sums = np.bincount(cluster_ids, weights=uniq, minlength=n_clusters)
    centroids = sums / counts
    # Snap centroid to nearest grid multiple
    reps = np.round(centroids / grid_size) * grid_size

    # Snapping can merge originally distinct clusters → dedup
    reps = np.unique(reps)

    # ---- override with protected (boundary) coordinates ----
    if protected is not None and len(protected) > 0:
        protected = np.asarray(protected, dtype=np.float64)
        idx = np.searchsorted(reps, protected).clip(0, len(reps) - 1)
        left = (idx - 1).clip(0, len(reps) - 1)
        d_at = np.abs(reps[idx] - protected)
        d_left = np.abs(reps[left] - protected)
        nearest = np.where(d_left < d_at, left, idx)
        nearest_dist = np.minimum(d_left, d_at)

        # Replace nearest reps that are within grid_size
        within = nearest_dist <= grid_size
        if np.any(within):
            reps[nearest[within]] = protected[within]

        # Insert protected coords far from every existing rep
        far = ~within
        if np.any(far):
            reps = np.concatenate([reps, protected[far]])

        reps = np.unique(reps)  # re-sort after modifications

    return reps


# -----------------------------------------------------------------------
#  Voxelizer
# -----------------------------------------------------------------------

class Voxelizer:
    """Convert GDS polygons + layer stack into a VoxelGrid.

    Parameters
    ----------
    polygons_per_layer : dict
        ``{(layer_num, datatype): [Nx2 float64 arrays]}`` from
        :func:`load_gds_polygons`.
    layer_stack : LayerStack
        Fabrication layer definitions with Z positions and materials.
    merge_tolerance : float
        Coordinate snap tolerance for grid construction.
    padding : float or None
        Air boundary thickness in um.  ``None`` reads from the layer
        stack's ``voxelization_params["padding"]``.
    design_grid_size : float or None
        If set, snap all XY coordinates to this regular grid spacing
        to avoid over-fragmentation from cross-layer vertices.
        Polygon boundaries are preserved exactly.
    simplify : bool
        If True, remove collinear vertices (fabrication artifacts) from
        polygons before grid construction. Default is False for backward
        compatibility.
    """

    __slots__ = (
        "polygons_per_layer",
        "layer_stack",
        "merge_tolerance",
        "padding",
        "design_grid_size",
        "simplify",
        "_grid",
    )

    def __init__(
        self,
        polygons_per_layer: dict[tuple[int, int], list[np.ndarray]],
        layer_stack: LayerStack,
        merge_tolerance: float = 1e-6,
        padding: float | None = None,
        design_grid_size: float | None = None,
        simplify: bool = False,
    ) -> None:
        self.polygons_per_layer = polygons_per_layer
        self.layer_stack = layer_stack
        self.merge_tolerance = merge_tolerance
        if padding is None:
            padding = layer_stack.voxelization_params.get("padding", 0.0)
        self.padding = float(padding)
        self.design_grid_size = design_grid_size
        self.simplify = simplify
        self._grid: Grid | None = None

    @classmethod
    def from_gds(
        cls,
        gds_path: str,
        layer_stack: LayerStack | str,
        merge_tolerance: float = 1e-6,
        padding: float | None = None,
        design_grid_size: float | None = None,
        simplify: bool = False,
    ) -> Voxelizer:
        """Convenience: load GDS file and return a Voxelizer.

        Parameters
        ----------
        gds_path : str
            Path to the GDS file.
        layer_stack : LayerStack or str
            A :class:`LayerStack` instance, or a path to the JSON file.
        merge_tolerance : float
            Coordinate snap tolerance.
        padding : float or None
            Air boundary thickness in um.  ``None`` reads from the layer
            stack's ``voxelization_params["padding"]``.
        design_grid_size : float or None
            If set, snap all XY coordinates to this regular grid spacing.
        simplify : bool
            If True, remove collinear vertices from polygons.
        """
        if isinstance(layer_stack, str):
            layer_stack = LayerStack.from_json(layer_stack)
        polygons = load_gds_polygons(gds_path)
        return cls(polygons, layer_stack, merge_tolerance, padding, design_grid_size, simplify)

    # --- grid construction --------------------------------------------------

    def build_grid(self) -> Grid:
        """Build the non-uniform Grid from polygon vertices + layer Z coords.

        Exploits axis separability and layered structure:

        * X, Y coordinates are processed per-axis independently — no
          2-D ``np.unique`` needed.
        * Per-layer dedup reduces cross-layer merge input.
        * When ``design_grid_size`` is set, a vectorized sweep-merge
          clusters nearby coordinates in O(N log N) with no Python loops.
        """
        if self._grid is not None:
            return self._grid

        # Simplify polygons if requested (remove collinear vertices)
        polygons = self.polygons_per_layer
        if self.simplify:
            polygons = _simplify_polygons(polygons, self.merge_tolerance)

        # --- Per-layer, per-axis unique coordinate extraction ---
        # Dedup within each layer first → the cross-layer merge sees
        # only unique-per-layer values, not raw vertex duplicates.
        layer_x_sets: list[np.ndarray] = []
        layer_y_sets: list[np.ndarray] = []
        for polys in polygons.values():
            lx: list[np.ndarray] = []
            ly: list[np.ndarray] = []
            for poly in polys:
                lx.append(poly[:, 0])
                ly.append(poly[:, 1])
            if lx:
                layer_x_sets.append(np.unique(np.concatenate(lx)))
                layer_y_sets.append(np.unique(np.concatenate(ly)))

        if not layer_x_sets:
            raise ValueError("No polygon vertices found in input")

        all_x = np.concatenate(layer_x_sets)
        all_y = np.concatenate(layer_y_sets)

        # --- Axis-separable coordinate merging ---
        if self.design_grid_size is not None and self.design_grid_size > 0:
            # Vectorized sweep-merge with design grid (no Python loops).
            gs = self.design_grid_size
            x_bounds = np.array([all_x.min(), all_x.max()])
            y_bounds = np.array([all_y.min(), all_y.max()])
            x_coords = _sweep_merge_1d(all_x, gs, protected=x_bounds)
            y_coords = _sweep_merge_1d(all_y, gs, protected=y_bounds)
        else:
            # Two-pass auto-tolerance dedup — axis-separable version of
            # the algorithm in grid._auto_snap_tolerance.
            x_uniq = np.unique(all_x)
            y_uniq = np.unique(all_y)

            extents = np.array([
                (x_uniq[-1] - x_uniq[0]) if len(x_uniq) else 0.0,
                (y_uniq[-1] - y_uniq[0]) if len(y_uniq) else 0.0,
            ])
            positive = extents[extents > 0]
            coarse_tol = (
                max(float(positive.min()) * 0.01, self.merge_tolerance)
                if len(positive) > 0
                else self.merge_tolerance
            )

            x_coarse = _deduplicate_axis(all_x, coarse_tol)
            y_coarse = _deduplicate_axis(all_y, coarse_tol)

            min_gap = float("inf")
            for coarse in (x_coarse, y_coarse):
                if len(coarse) >= 2:
                    g = np.diff(coarse)
                    pos = g[g > 0]
                    if len(pos) > 0:
                        min_gap = min(min_gap, float(pos.min()))

            snap_tol_xy = (
                min_gap / 100.0
                if np.isfinite(min_gap) and min_gap > 0
                else self.merge_tolerance
            )

            x_coords = _deduplicate_axis(all_x, snap_tol_xy)
            y_coords = _deduplicate_axis(all_y, snap_tol_xy)

        # --- Padding (air boundary) ---
        if self.padding > 0:
            pad = self.padding
            x_coords = np.concatenate(
                [[x_coords[0] - pad], x_coords, [x_coords[-1] + pad]]
            )
            y_coords = np.concatenate(
                [[y_coords[0] - pad], y_coords, [y_coords[-1] + pad]]
            )

        # --- Z coordinates from layer stack ---
        z_coords = self.layer_stack.z_coordinates()
        if self.padding > 0:
            z_coords = np.concatenate([
                [z_coords[0] - self.padding],
                z_coords,
                [z_coords[-1] + self.padding],
            ])

        # --- Snap tolerance from final grid coordinates ---
        snap_tol = self.merge_tolerance
        for c in (x_coords, y_coords, z_coords):
            if len(c) >= 2:
                g = np.diff(c)
                pos = g[g > 0]
                if len(pos) > 0:
                    snap_tol = min(snap_tol, float(pos.min()) / 100.0)

        self._grid = Grid(
            coords=[x_coords, y_coords, z_coords], snap_tol=snap_tol
        )
        return self._grid

    # --- voxelization -------------------------------------------------------

    def voxelize(self) -> VoxelGrid:
        """Run the full voxelization pipeline and return a VoxelGrid.
        """
        grid = self.build_grid()
        gx, gy, gz = grid.coords
        nx, ny, nz = grid.shape

        # Voxel centres
        cx = (gx[:-1] + gx[1:]) * 0.5
        cy = (gy[:-1] + gy[1:]) * 0.5
        cz = (gz[:-1] + gz[1:]) * 0.5

        # Build material map
        material_map = self.layer_stack.material_map()

        # Build reverse: gds_layer → material_id
        gds_to_mid: dict[tuple[int, int], int] = {}
        for i, layer in enumerate(self.layer_stack.layers, start=1):
            gds_to_mid[layer.gds_layer] = i

        # Initialize voxel array
        voxel_map = np.zeros((nx, ny, nz), dtype=np.int32)

        # Painter's algorithm: process layers by mesh_order DESCENDING
        # → highest mesh_order drawn first, lowest drawn last and wins
        for i, layer in enumerate(self.layer_stack.layers, start=1):
            mid = i  # material_id

            # Z-slice range for this layer (center-based, matches XY logic)
            z_lo = layer.zmin
            z_hi = layer.zmin + layer.thickness
            k_start = int(np.searchsorted(cz, z_lo, side="left"))
            k_end = int(np.searchsorted(cz, z_hi, side="right"))
            k_end = min(k_end, nz)

            if k_start >= k_end:
                continue

            # Get polygons for this layer's GDS layer
            polygons = self.polygons_per_layer.get(layer.gds_layer, [])
            if not polygons:
                continue

            # For each polygon, test voxel centres inside bbox
            for polygon in polygons:
                poly_x = polygon[:, 0]
                poly_y = polygon[:, 1]
                x_lo, x_hi = float(poly_x.min()), float(poly_x.max())
                y_lo, y_hi = float(poly_y.min()), float(poly_y.max())

                # Bbox pruning: find subgrid of voxel centres inside polygon bbox
                i_start = int(np.searchsorted(cx, x_lo, side="left"))
                i_end = int(np.searchsorted(cx, x_hi, side="right"))
                j_start = int(np.searchsorted(cy, y_lo, side="left"))
                j_end = int(np.searchsorted(cy, y_hi, side="right"))

                if i_start >= i_end or j_start >= j_end:
                    continue

                _fill_polygon_scanlines(
                    voxel_map=voxel_map,
                    polygon=polygon,
                    cx=cx,
                    cy=cy,
                    i_start=i_start,
                    i_end=i_end,
                    j_start=j_start,
                    j_end=j_end,
                    k_start=k_start,
                    k_end=k_end,
                    material_id=mid,
                    tolerance=self.merge_tolerance,
                )

        return VoxelGrid(grid=grid, voxel_map=voxel_map, material_map=material_map)
