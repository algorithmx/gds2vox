"""
Non-Uniform Voxelization Implementation for gdsfactory

This module provides functionality to convert GDS components into non-uniform
3D voxel grids, where voxel dimensions vary based on geometric features.
Includes handling for 45-degree diagonal Manhattan paths.

Author: MiniMax Agent
Date: 2026-03-27
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Optional
import pathlib

import numpy as np
import numpy.typing as npt

if TYPE_CHECKING:
    from gdsfactory.component import Component
    from gdsfactory.technology import LayerStack, LayerLevel


@dataclass
class VoxelGrid:
    """Represents a non-uniform 3D voxel grid.

    Attributes:
        x_coords: Array of x-boundary coordinates (length Nx+1)
        y_coords: Array of y-boundary coordinates (length Ny+1)
        z_coords: Array of z-boundary coordinates (length Nz+1)
        voxel_map: 3D array (Nx, Ny, Nz) of material IDs
        material_map: Dictionary mapping material IDs to material names
        layer_map: Optional dictionary mapping material IDs to layer info
    """

    x_coords: npt.NDArray[np.float64]
    y_coords: npt.NDArray[np.float64]
    z_coords: npt.NDArray[np.float64]
    voxel_map: npt.NDArray[np.int32]
    material_map: dict[int, str]
    layer_map: dict[int, Any] | None = None

    @property
    def nx(self) -> int:
        """Number of voxels in x-direction."""
        return len(self.x_coords) - 1

    @property
    def ny(self) -> int:
        """Number of voxels in y-direction."""
        return len(self.y_coords) - 1

    @property
    def nz(self) -> int:
        """Number of voxels in z-direction."""
        return len(self.z_coords) - 1

    @property
    def total_voxels(self) -> int:
        """Total number of voxels."""
        return self.nx * self.ny * self.nz

    def get_voxel_size(self, i: int, j: int, k: int) -> tuple[float, float, float]:
        """Get dimensions of a specific voxel.

        Args:
            i: x-index
            j: y-index
            k: z-index

        Returns:
            Tuple of (dx, dy, dz) dimensions
        """
        dx = self.x_coords[i + 1] - self.x_coords[i]
        dy = self.y_coords[j + 1] - self.y_coords[j]
        dz = self.z_coords[k + 1] - self.z_coords[k]
        return dx, dy, dz

    def get_voxel_volume(self, i: int, j: int, k: int) -> float:
        """Get volume of a specific voxel.

        Args:
            i: x-index
            j: y-index
            k: z-index

        Returns:
            Volume in cubic microns
        """
        dx, dy, dz = self.get_voxel_size(i, j, k)
        return dx * dy * dz

    def get_material_volume(self, material_id: int) -> float:
        """Calculate total volume for a specific material.

        Args:
            material_id: ID of the material to calculate volume for

        Returns:
            Total volume in cubic microns
        """
        total_volume = 0.0
        for i in range(self.nx):
            for j in range(self.ny):
                for k in range(self.nz):
                    if self.voxel_map[i, j, k] == material_id:
                        total_volume += self.get_voxel_volume(i, j, k)
        return total_volume

    def get_voxel_centers(self) -> tuple[npt.NDArray, npt.NDArray, npt.NDArray]:
        """Get arrays of voxel center coordinates.

        Returns:
            Tuple of (x_centers, y_centers, z_centers) as 3D grids
        """
        x_centers = (self.x_coords[:-1] + self.x_coords[1:]) / 2
        y_centers = (self.y_coords[:-1] + self.y_coords[1:]) / 2
        z_centers = (self.z_coords[:-1] + self.z_coords[1:]) / 2
        return x_centers, y_centers, z_centers

    def get_bounds(self) -> dict[str, float]:
        """Get bounding box of the voxel grid.

        Returns:
            Dictionary with 'xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax'
        """
        return {
            'xmin': float(self.x_coords.min()),
            'xmax': float(self.x_coords.max()),
            'ymin': float(self.y_coords.min()),
            'ymax': float(self.y_coords.max()),
            'zmin': float(self.z_coords.min()),
            'zmax': float(self.z_coords.max()),
        }

    @property
    def shape(self) -> tuple[int, int, int]:
        """Grid shape (nx, ny, nz)."""
        return (self.nx, self.ny, self.nz)

    @property
    def num_filled_voxels(self) -> int:
        """Number of non-empty voxels."""
        return int(np.count_nonzero(self.voxel_map))

    def export_numpy(self, filepath: str | pathlib.Path) -> None:
        """Export voxel grid to compressed NPZ file.

        Args:
            filepath: Output file path (should have .npz extension)
        """
        save_voxel_grid(self, filepath)

    def summary(self) -> str:
        """Generate a summary string of the voxel grid."""
        lines = [
            "VoxelGrid Summary",
            "=" * 40,
            f"Dimensions: {self.nx} x {self.ny} x {self.nz}",
            f"Total voxels: {self.total_voxels:,}",
            f"Filled voxels: {self.num_filled_voxels:,}",
            f"X range: [{self.x_coords.min():.4f}, {self.x_coords.max():.4f}] um",
            f"Y range: [{self.y_coords.min():.4f}, {self.y_coords.max():.4f}] um",
            f"Z range: [{self.z_coords.min():.4f}, {self.z_coords.max():.4f}] um",
            "",
            "Materials:",
        ]
        for mid, name in sorted(self.material_map.items()):
            if mid != 0:
                vol = self.get_material_volume(mid)
                lines.append(f"  {mid}: {name} = {vol:.4f} um^3")

        return "\n".join(lines)


class NonUniformVoxelizer:
    """Creates non-uniform voxel representation of GDS components.

    This class handles the conversion of a gdsfactory Component with its
    associated LayerStack into a VoxelGrid with variable resolution
    based on geometric features.

    Attributes:
        component: The GDS Component to voxelize
        layer_stack: The LayerStack defining z-dimensions and materials
        min_grid_size: Minimum allowed voxel dimension (merging threshold)
        max_grid_size: Maximum allowed voxel dimension (subdivision threshold)
        padding: Extra space around component bounding box
    """

    def __init__(
        self,
        component: Component,
        layer_stack: LayerStack,
        min_grid_size: float = 0.01,
        max_grid_size: float = 10.0,
        padding: float = 0.1,
    ):
        """Initialize the voxelizer.

        Args:
            component: GDS Component to voxelize
            layer_stack: Layer stack with thickness and zmin for each layer
            min_grid_size: Minimum voxel size (merges smaller gaps)
            max_grid_size: Maximum voxel size (subdivides larger gaps)
            padding: Padding around component bounding box
        """
        self.component = component
        self.layer_stack = layer_stack
        self.min_grid_size = min_grid_size
        self.max_grid_size = max_grid_size
        self.padding = padding

        # Extract polygons per layer as point arrays
        self.polygons_per_layer = component.get_polygons_points(by="tuple")

        # Grid coordinates (initialized by build_xy_grid and build_z_grid)
        self.x_grid: Optional[npt.NDArray[np.float64]] = None
        self.y_grid: Optional[npt.NDArray[np.float64]] = None
        self.z_grid: Optional[npt.NDArray[np.float64]] = None

    def _extract_xy_coordinates(self) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
        """Extract unique coordinates from polygon vertices.

        Returns:
            Tuple of (x_coords, y_coords) as sorted arrays
        """
        x_coords = set()
        y_coords = set()

        for layer_tuple, polygons in self.polygons_per_layer.items():
            for polygon in polygons:
                x_coords.update(polygon[:, 0].tolist())
                y_coords.update(polygon[:, 1].tolist())

        # Add bounding box with padding
        bbox = self.component.dbbox()
        x_coords.add(float(bbox.left - self.padding))
        x_coords.add(float(bbox.right + self.padding))
        y_coords.add(float(bbox.bottom - self.padding))
        y_coords.add(float(bbox.top + self.padding))

        return (
            np.array(sorted(x_coords), dtype=np.float64),
            np.array(sorted(y_coords), dtype=np.float64),
        )

    def _merge_close_coordinates(
        self, coords: npt.NDArray[np.float64]
    ) -> npt.NDArray[np.float64]:
        """Merge coordinates closer than min_grid_size.

        Args:
            coords: Array of coordinate values

        Returns:
            Array with merged close coordinates
        """
        if len(coords) < 2:
            return coords

        merged = [coords[0]]
        for coord in coords[1:]:
            if coord - merged[-1] >= self.min_grid_size:
                merged.append(float(coord))

        return np.array(merged, dtype=np.float64)

    def _subdivide_large_gaps(
        self, coords: npt.NDArray[np.float64]
    ) -> npt.NDArray[np.float64]:
        """Subdivide coordinate spans larger than max_grid_size.

        Args:
            coords: Array of coordinate values

        Returns:
            Array with subdivided spans
        """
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

    def build_xy_grid(self) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
        """Build non-uniform XY grid from geometry.

        Returns:
            Tuple of (x_grid, y_grid) arrays
        """
        x_arr, y_arr = self._extract_xy_coordinates()

        # Apply merge and subdivide
        x_arr = self._merge_close_coordinates(x_arr)
        y_arr = self._merge_close_coordinates(y_arr)
        x_arr = self._subdivide_large_gaps(x_arr)
        y_arr = self._subdivide_large_gaps(y_arr)

        self.x_grid = x_arr
        self.y_grid = y_arr
        return x_arr, y_arr

    def build_z_grid(self) -> npt.NDArray[np.float64]:
        """Build Z grid from layer stack.

        Returns:
            Array of z-boundary coordinates
        """
        z_coords = set()

        for level_name, level in self.layer_stack.layers.items():
            if level.zmin is not None and level.thickness is not None:
                z_coords.add(float(level.zmin))
                z_coords.add(float(level.zmin + level.thickness))

        z_arr = np.array(sorted(z_coords), dtype=np.float64)
        self.z_grid = z_arr
        return z_arr

    @staticmethod
    def _point_in_polygon(
        x: float, y: float, polygon: npt.NDArray[np.floating[Any]]
    ) -> bool:
        """Ray casting algorithm for point-in-polygon test.

        Args:
            x: X coordinate to test
            y: Y coordinate to test
            polygon: Nx2 array of polygon vertices

        Returns:
            True if point is inside polygon
        """
        n = len(polygon)
        inside = False
        j = n - 1

        for i in range(n):
            xi, yi = polygon[i]
            xj, yj = polygon[j]

            if ((yi > y) != (yj > y)) and (
                x < (xj - xi) * (y - yi) / (yj - yi) + xi
            ):
                inside = not inside
            j = i

        return inside

    def _get_layer_tuple(self, level: LayerLevel) -> Optional[tuple[int, int]]:
        """Extract layer tuple from LayerLevel.

        Args:
            level: LayerLevel to extract from

        Returns:
            Layer tuple (gds_layer, datatype) or None
        """
        from gdsfactory.pdk import get_layer_tuple

        layer = level.layer
        layer_tuple = None

        if hasattr(layer, "layer"):
            layer_val = layer.layer
            if isinstance(layer_val, tuple):
                layer_tuple = layer_val
            else:
                try:
                    layer_tuple = get_layer_tuple(layer_val)
                except Exception:
                    pass

        if layer_tuple is None and hasattr(level, "derived_layer"):
            derived = level.derived_layer
            if hasattr(derived, "layer"):
                try:
                    layer_tuple = get_layer_tuple(derived.layer)
                except Exception:
                    pass

        return layer_tuple

    def fill_voxels(self, default_material: str = "air") -> VoxelGrid:
        """Fill voxel grid with materials based on layers.

        Args:
            default_material: Name for background material (typically "air")

        Returns:
            Filled VoxelGrid object
        """
        if self.x_grid is None:
            self.build_xy_grid()
        if self.z_grid is None:
            self.build_z_grid()

        nx, ny, nz = len(self.x_grid) - 1, len(self.y_grid) - 1, len(self.z_grid) - 1

        # Initialize material map
        material_map = {0: default_material}
        material_id_counter = 1
        layer_materials: dict[tuple[int, int], int] = {}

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

        # Initialize voxel array with background
        voxel_array = np.zeros((nx, ny, nz), dtype=np.int32)

        # Process layers in mesh_order
        sorted_layers = sorted(
            self.layer_stack.layers.items(), key=lambda x: x[1].mesh_order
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
            k_start = np.searchsorted(self.z_grid, level.zmin, side="left")
            k_end = np.searchsorted(
                self.z_grid, level.zmin + level.thickness, side="right"
            )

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

        return VoxelGrid(
            self.x_grid, self.y_grid, self.z_grid, voxel_array, material_map
        )


class DiagonalAwareVoxelizer(NonUniformVoxelizer):
    """Extended voxelizer with 45-degree diagonal edge handling.

    This class extends NonUniformVoxelizer to specifically handle
    45-degree diagonal edges commonly found in Manhattan routing
    by refining the grid at diagonal edge intersections.
    """

    def _find_diagonal_edges(
        self, polygon: npt.NDArray[np.floating[Any]]
    ) -> list[tuple[int, int, tuple[float, float], tuple[float, float]]]:
        """Identify 45-degree diagonal edges in polygon.

        Args:
            polygon: Nx2 array of polygon vertices

        Returns:
            List of (start_idx, end_idx, start_point, end_point) for diagonal edges
        """
        diagonal_edges = []
        n = len(polygon)

        for i in range(n):
            j = (i + 1) % n
            x1, y1 = polygon[i]
            x2, y2 = polygon[j]

            dx = abs(x2 - x1)
            dy = abs(y2 - y1)

            # Check for 45-degree edges (allowing small tolerance)
            if dx > 0 and abs(dx - dy) < 1e-9:
                diagonal_edges.append((i, j, (float(x1), float(y1)), (float(x2), float(y2))))

        return diagonal_edges

    def _refine_grid_for_diagonal(
        self,
        polygon: npt.NDArray[np.floating[Any]],
        x_grid: npt.NDArray[np.float64],
        y_grid: npt.NDArray[np.float64],
    ) -> tuple[list[float], list[float]]:
        """Add grid refinement points for diagonal edges.

        Args:
            polygon: Nx2 polygon vertices
            x_grid: Current x-grid coordinates
            y_grid: Current y-grid coordinates

        Returns:
            Tuple of (new_x_points, new_y_points) to add to grid
        """
        new_x = []
        new_y = []

        diagonal_edges = self._find_diagonal_edges(polygon)

        for _, _, (x1, y1), (x2, y2) in diagonal_edges:
            # Find grid line crossings and compute intersection points
            for x in x_grid:
                if min(x1, x2) < x < max(x1, x2):
                    t = (x - x1) / (x2 - x1)
                    y_intersect = y1 + t * (y2 - y1)
                    new_y.append(float(y_intersect))

            for y in y_grid:
                if min(y1, y2) < y < max(y1, y2):
                    t = (y - y1) / (y2 - y1)
                    x_intersect = x1 + t * (x2 - x1)
                    new_x.append(float(x_intersect))

        return new_x, new_y

    def build_xy_grid(self) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
        """Build XY grid with diagonal edge refinement.

        Returns:
            Tuple of (x_grid, y_grid) arrays
        """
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

        self.x_grid = x_arr
        self.y_grid = y_arr
        return x_arr, y_arr


def component_to_voxel_grid(
    component: Component,
    layer_stack: Optional[LayerStack] = None,
    min_grid_size: float = 0.01,
    max_grid_size: float = 10.0,
    padding: float = 0.1,
    default_material: str = "air",
    handle_diagonals: bool = True,
) -> VoxelGrid:
    """Convert a gdsfactory Component to a non-uniform voxel grid.

    This is the main entry point for voxelizing a GDS component.

    Args:
        component: The Component to voxelize
        layer_stack: LayerStack with thickness and zmin. If None, uses active PDK.
        min_grid_size: Minimum voxel dimension (merging threshold)
        max_grid_size: Maximum voxel dimension (subdivision threshold)
        padding: Extra space around component
        default_material: Background material name
        handle_diagonals: If True, uses DiagonalAwareVoxelizer

    Returns:
        VoxelGrid with discretized representation

    Example:
        >>> import gdsfactory as gf
        >>> from gdsfactory.gpdk import PDK
        >>> PDK.activate()
        >>> c = gf.components.straight(length=10)
        >>> grid = component_to_voxel_grid(c)
        >>> print(grid.summary())
    """
    if layer_stack is None:
        from gdsfactory.pdk import get_layer_stack
        layer_stack = get_layer_stack()

    if handle_diagonals:
        voxelizer = DiagonalAwareVoxelizer(
            component, layer_stack, min_grid_size, max_grid_size, padding
        )
    else:
        voxelizer = NonUniformVoxelizer(
            component, layer_stack, min_grid_size, max_grid_size, padding
        )

    voxelizer.build_xy_grid()
    voxelizer.build_z_grid()
    return voxelizer.fill_voxels(default_material)


def save_voxel_grid(
    voxel_grid: VoxelGrid,
    filepath: str | pathlib.Path,
    format: str = "npz",
) -> None:
    """Save voxel grid to file.

    Args:
        voxel_grid: The VoxelGrid to save
        filepath: Output file path (should have .npz extension)
        format: Format ('npz' or 'npy'). Default is 'npz' (recommended).

    Note:
        NPZ format stores:
        - x_coords, y_coords, z_coords: Grid boundary arrays
        - voxel_map: 3D array of material IDs (occupation)
        - material_map: Dict mapping material IDs to names
        - layer_map: Optional dict mapping material IDs to layer info
        - metadata: Version and shape info for validation
    """
    filepath = pathlib.Path(filepath)

    if format == "npz":
        data = {
            "x_coords": voxel_grid.x_coords,
            "y_coords": voxel_grid.y_coords,
            "z_coords": voxel_grid.z_coords,
            "voxel_map": voxel_grid.voxel_map,
            "material_map": voxel_grid.material_map,
            "layer_map": voxel_grid.layer_map if voxel_grid.layer_map else {},
            "_metadata": {
                "version": "1.0",
                "shape": voxel_grid.shape,
                "num_filled": voxel_grid.num_filled_voxels,
            },
        }
        np.savez_compressed(filepath, **data)
    elif format == "npy":
        # Simple format: just the voxel map
        np.save(filepath, voxel_grid.voxel_map)
    else:
        raise ValueError(f"Unknown format: {format}")


def load_voxel_grid(filepath: str | pathlib.Path) -> VoxelGrid:
    """Load voxel grid from NPZ file.

    Args:
        filepath: Path to saved voxel grid (.npz file)

    Returns:
        Loaded VoxelGrid with all coordinates and occupation data

    Raises:
        ValueError: If file format is not supported
        FileNotFoundError: If file does not exist

    Example:
        >>> grid = load_voxel_grid("my_design.npz")
        >>> print(grid.summary())
        >>> print(f"Grid shape: {grid.shape}")
        >>> print(f"X coords: {grid.x_coords}")
        >>> print(f"Voxel occupation: {grid.voxel_map}")
    """
    filepath = pathlib.Path(filepath)

    if filepath.suffix != ".npz":
        raise ValueError(f"Only .npz format supported, got: {filepath.suffix}")

    data = np.load(filepath, allow_pickle=True)

    # Extract layer_map if present
    layer_map = data.get("layer_map", None)
    if layer_map is not None:
        layer_map = layer_map.item()
        if layer_map == {}:
            layer_map = None

    return VoxelGrid(
        x_coords=data["x_coords"],
        y_coords=data["y_coords"],
        z_coords=data["z_coords"],
        voxel_map=data["voxel_map"],
        material_map=data["material_map"].item(),
        layer_map=layer_map,
    )
