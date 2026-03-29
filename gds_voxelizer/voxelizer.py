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

import numpy as np

from .grid import Grid
from .io import load_gds_polygons
from .layer_stack import LayerInfo, LayerStack
from .voxel_grid import VoxelGrid

# Try shapely for vectorised point-in-polygon (much faster).
_HAS_SHAPELY = False
try:
    from shapely import contains_xy as _shapely_contains_xy

    _HAS_SHAPELY = True
except ImportError:
    _shapely_contains_xy = None  # type: ignore[assignment]


# -----------------------------------------------------------------------
#  Point-in-polygon fallback (ray casting)
# -----------------------------------------------------------------------

def _pip_ray_cast(
    px: np.ndarray,
    py: np.ndarray,
    polygon: np.ndarray,
) -> np.ndarray:
    """Vectorised ray-casting point-in-polygon.

    Parameters
    ----------
    px, py : 1-D arrays of test point coordinates.
    polygon : (N, 2) array, closed (first == last).

    Returns
    -------
    np.ndarray[bool]
    """
    n = len(polygon) - 1  # last == first
    inside = np.zeros(len(px), dtype=bool)
    x1, y1 = polygon[:-1, 0], polygon[:-1, 1]
    x2, y2 = polygon[1:, 0], polygon[1:, 1]

    for i in range(n):
        cond_y = (y1[i] > py) != (y2[i] > py)
        slope = (x2[i] - x1[i]) * (py - y1[i]) / (y2[i] - y1[i] + 1e-30) + x1[i]
        cond_x = px < slope
        inside ^= (cond_y & cond_x)

    return inside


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
    
    # Find collinear vertices (exclude closing vertex)
    n_closed = n - 1  # Exclude closing vertex
    to_remove = []
    
    for i in range(1, n_closed):
        prev_idx = i - 1
        next_idx = (i + 1) % n_closed  # Wrap around for last vertex
        
        p_prev = poly[prev_idx]
        p_curr = poly[i]
        p_next = poly[next_idx]
        
        # Vector from prev to curr and curr to next
        v1 = p_curr - p_prev
        v2 = p_next - p_curr
        
        # For Manhattan (axis-aligned) polygons:
        # Collinear if both vectors are horizontal (dy≈0) or both vertical (dx≈0)
        is_horizontal = abs(v1[1]) < tol and abs(v2[1]) < tol
        is_vertical = abs(v1[0]) < tol and abs(v2[0]) < tol
        
        if is_horizontal or is_vertical:
            to_remove.append(i)
    
    if not to_remove:
        return poly
    
    # Remove collinear vertices
    mask = np.ones(n, dtype=bool)
    mask[to_remove] = False
    simplified = poly[mask]
    
    return simplified


def _simplify_polygons(
    polygons_per_layer: dict[tuple[int, int], list[np.ndarray]],
    tol: float = 1e-9,
) -> dict[tuple[int, int], list[np.ndarray]]:
    """Simplify all polygons by removing collinear vertices."""
    result: dict[tuple[int, int], list[np.ndarray]] = {}
    for layer_key, polys in polygons_per_layer.items():
        result[layer_key] = [_simplify_polygon(p, tol) for p in polys]
    return result


def _contains_points(
    polygon: np.ndarray,
    px: np.ndarray,
    py: np.ndarray,
) -> np.ndarray:
    """Point-in-polygon test (shapely fast path, ray-cast fallback)."""
    poly_xy = polygon[:, :2]
    if _HAS_SHAPELY:
        from shapely.geometry import Polygon as ShapelyPolygon

        shp = ShapelyPolygon(poly_xy)
        return _shapely_contains_xy(shp, px, py)
    return _pip_ray_cast(px, py, poly_xy)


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
        """Build the non-uniform Grid from polygon vertices + layer Z coords."""
        if self._grid is not None:
            return self._grid

        # Simplify polygons if requested (remove collinear vertices)
        polygons = self.polygons_per_layer
        if self.simplify:
            polygons = _simplify_polygons(polygons, self.merge_tolerance)

        # Collect all XY vertices
        all_xy: list[np.ndarray] = []
        x_mins, x_maxs, y_mins, y_maxs = [], [], [], []
        for polys in polygons.values():
            for poly in polys:
                all_xy.append(poly[:, :2])
                x_mins.append(poly[:, 0].min())
                x_maxs.append(poly[:, 0].max())
                y_mins.append(poly[:, 1].min())
                y_maxs.append(poly[:, 1].max())

        if not all_xy:
            raise ValueError("No polygon vertices found in input")

        xy_vertices = np.vstack(all_xy)
        global_xmin, global_xmax = min(x_mins), max(x_maxs)
        global_ymin, global_ymax = min(y_mins), max(y_maxs)

        # Apply design grid snapping if specified
        if self.design_grid_size is not None and self.design_grid_size > 0:
            grid_size = self.design_grid_size

            def snap_to_grid(vals: np.ndarray) -> np.ndarray:
                """Snap coordinates to grid, preserving exact boundaries."""
                result = vals.copy()
                for i, v in enumerate(vals):
                    # Check if at boundary
                    is_boundary = (
                        abs(v - global_xmin) < 1e-9 or abs(v - global_xmax) < 1e-9 or
                        abs(v - global_ymin) < 1e-9 or abs(v - global_ymax) < 1e-9
                    )
                    if not is_boundary:
                        result[i] = round(v / grid_size) * grid_size
                return result

            xy_vertices = np.column_stack([
                snap_to_grid(xy_vertices[:, 0]),
                snap_to_grid(xy_vertices[:, 1]),
            ])

            # Deduplicate after snapping
            xy_vertices = np.unique(xy_vertices, axis=0)

        # Apply XY padding (conceptual closure — air boundary)
        if self.padding > 0:
            xmin, ymin = xy_vertices.min(axis=0)
            xmax, ymax = xy_vertices.max(axis=0)
            pad = self.padding
            pad_pts = np.array([
                [xmin - pad, ymin - pad],
                [xmax + pad, ymax + pad],
            ])
            xy_vertices = np.vstack([xy_vertices, pad_pts])

        # Z coordinates from layer stack
        z_coords = self.layer_stack.z_coordinates()

        # Apply Z padding (floor + ceiling air boundary)
        if self.padding > 0:
            z_coords = np.concatenate([
                [z_coords[0] - self.padding],
                z_coords,
                [z_coords[-1] + self.padding],
            ])

        self._grid = Grid.from_xy_and_z(xy_vertices, z_coords, self.merge_tolerance)
        return self._grid

    # --- voxelization -------------------------------------------------------

    def voxelize(self) -> VoxelGrid:
        """Run the full voxelization pipeline and return a VoxelGrid.

        Raises
        ------
        NonManhattanEdgeError
            If any polygon edge is not axis-aligned (diagonal).
        """
        _check_manhattan(self.polygons_per_layer, self.merge_tolerance)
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

                sub_cx = cx[i_start:i_end]
                sub_cy = cy[j_start:j_end]
                xx, yy = np.meshgrid(sub_cx, sub_cy, indexing="ij")

                mask = _contains_points(polygon, xx.ravel(), yy.ravel())
                mask = mask.reshape(xx.shape)

                # Assign material ID to all matching voxels across Z slices
                for k in range(k_start, k_end):
                    voxel_map[i_start:i_end, j_start:j_end, k][mask] = mid

        return VoxelGrid(grid=grid, voxel_map=voxel_map, material_map=material_map)
