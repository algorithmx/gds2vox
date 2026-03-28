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
    """

    __slots__ = (
        "polygons_per_layer",
        "layer_stack",
        "merge_tolerance",
        "padding",
        "_grid",
    )

    def __init__(
        self,
        polygons_per_layer: dict[tuple[int, int], list[np.ndarray]],
        layer_stack: LayerStack,
        merge_tolerance: float = 1e-6,
        padding: float | None = None,
    ) -> None:
        self.polygons_per_layer = polygons_per_layer
        self.layer_stack = layer_stack
        self.merge_tolerance = merge_tolerance
        if padding is None:
            padding = layer_stack.voxelization_params.get("padding", 0.0)
        self.padding = float(padding)
        self._grid: Grid | None = None

    @classmethod
    def from_gds(
        cls,
        gds_path: str,
        layer_stack: LayerStack | str,
        merge_tolerance: float = 1e-6,
        padding: float | None = None,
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
        """
        if isinstance(layer_stack, str):
            layer_stack = LayerStack.from_json(layer_stack)
        polygons = load_gds_polygons(gds_path)
        return cls(polygons, layer_stack, merge_tolerance, padding)

    # --- grid construction --------------------------------------------------

    def build_grid(self) -> Grid:
        """Build the non-uniform Grid from polygon vertices + layer Z coords."""
        if self._grid is not None:
            return self._grid

        # Collect all XY vertices
        all_xy: list[np.ndarray] = []
        for polys in self.polygons_per_layer.values():
            for poly in polys:
                all_xy.append(poly[:, :2])

        if not all_xy:
            raise ValueError("No polygon vertices found in input")

        xy_vertices = np.vstack(all_xy)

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
