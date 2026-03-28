"""
Complete Non-Uniform Voxelization Implementation for gdsfactory.

This module provides comprehensive functionality to convert GDS components into 
non-uniform 3D voxel grids, with support for:
- Manhattan and 45-degree diagonal geometry
- Layer stack-based Z discretization
- Material composition tracking
- Multiple export formats
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple, Union
import pathlib

import numpy as np
import numpy.typing as npt

if TYPE_CHECKING:
    from gdsfactory.component import Component
    from gdsfactory.technology import LayerStack, LayerLevel


@dataclass
class VoxelGrid:
    """Represents a non-uniform 3D voxel grid."""
    x_coords: npt.NDArray[np.float64]
    y_coords: npt.NDArray[np.float64]
    z_coords: npt.NDArray[np.float64]
    voxel_map: npt.NDArray[np.int32]
    material_map: Dict[int, str]
    layer_map: Optional[Dict[int, Any]] = None

    @property
    def nx(self) -> int:
        return len(self.x_coords) - 1

    @property
    def ny(self) -> int:
        return len(self.y_coords) - 1

    @property
    def nz(self) -> int:
        return len(self.z_coords) - 1

    @property
    def shape(self) -> Tuple[int, int, int]:
        return (self.nx, self.ny, self.nz)

    @property
    def num_voxels(self) -> int:
        return self.nx * self.ny * self.nz

    @property
    def num_filled_voxels(self) -> int:
        return np.count_nonzero(self.voxel_map)

    def get_voxel_size(self, i: int, j: int, k: int) -> Tuple[float, float, float]:
        dx = self.x_coords[i + 1] - self.x_coords[i]
        dy = self.y_coords[j + 1] - self.y_coords[j]
        dz = self.z_coords[k + 1] - self.z_coords[k]
        return dx, dy, dz

    def get_voxel_volume(self, i: int, j: int, k: int) -> float:
        dx, dy, dz = self.get_voxel_size(i, j, k)
        return dx * dy * dz

    def get_material_volume(self, material_id: int) -> float:
        total_volume = 0.0
        for i in range(self.nx):
            for j in range(self.ny):
                for k in range(self.nz):
                    if self.voxel_map[i, j, k] == material_id:
                        total_volume += self.get_voxel_volume(i, j, k)
        return total_volume

    def export_numpy(self, filename: str | pathlib.Path) -> None:
        """Export voxel grid to compressed NPZ file.

        Args:
            filename: Output file path (should have .npz extension)

        Note:
            Stores: x_coords, y_coords, z_coords, voxel_map, material_map, layer_map
        """
        save_voxel_grid(self, filename)


class NonUniformVoxelizer:
    """Creates non-uniform voxel representation of GDS components."""

    def __init__(
        self,
        component: Component,
        layer_stack: LayerStack,
        min_grid_size: float = 0.01,
        max_grid_size: Optional[float] = None,
        padding: float = 0.1,
        diagonal_threshold: float = 5.0,
        diagonal_samples_per_um: float = 1.0
    ):
        self.component = component
        self.layer_stack = layer_stack
        self.min_grid_size = min_grid_size
        self.max_grid_size = max_grid_size or 10.0
        self.padding = padding
        self.diagonal_threshold = diagonal_threshold
        self.diagonal_samples_per_um = diagonal_samples_per_um

        self._extract_polygons()

        self.x_grid: Optional[npt.NDArray[np.float64]] = None
        self.y_grid: Optional[npt.NDArray[np.float64]] = None
        self.z_grid: Optional[npt.NDArray[np.float64]] = None

        self._material_id_counter = 1
        self._layer_materials: Dict[Tuple[int, int], int] = {}
        self._material_names: Dict[int, str] = {}

    def _extract_polygons(self) -> None:
        from gdsfactory.pdk import get_layer_tuple

        component_derived = self.layer_stack.get_component_with_derived_layers(
            self.component
        )
        self.polygons_per_layer = component_derived.get_polygons_points(
            by="tuple", merge=True
        )

        self.layer_to_index: Dict[Tuple[int, int], int] = {}
        for layer_tuple in self.polygons_per_layer.keys():
            try:
                idx = get_layer_tuple(layer_tuple)
                self.layer_to_index[layer_tuple] = idx
            except Exception:
                pass

    def _merge_close_coordinates(
        self, 
        coords: npt.NDArray[np.float64]
    ) -> npt.NDArray[np.float64]:
        if len(coords) < 2:
            return coords

        merged = [coords[0]]
        for coord in coords[1:]:
            if coord - merged[-1] >= self.min_grid_size:
                merged.append(float(coord))

        return np.array(merged, dtype=np.float64)

    def _subdivide_large_gaps(
        self, 
        coords: npt.NDArray[np.float64]
    ) -> npt.NDArray[np.float64]:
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

    def _is_diagonal_segment(
        self, 
        x1: float, y1: float, x2: float, y2: float
    ) -> bool:
        angle = np.degrees(np.arctan2(y2 - y1, x2 - x1)) % 180

        is_manhattan = (
            angle < self.diagonal_threshold or
            abs(angle - 90) < self.diagonal_threshold or
            abs(angle - 180) < self.diagonal_threshold
        )

        return not is_manhattan

    def build_xy_grid(self) -> Tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
        x_coords: set = set()
        y_coords: set = set()

        for layer_tuple, polygons in self.polygons_per_layer.items():
            for polygon in polygons:
                n = len(polygon)
                for i in range(n):
                    x1, y1 = polygon[i]
                    x2, y2 = polygon[(i + 1) % n]

                    if self._is_diagonal_segment(x1, y1, x2, y2):
                        length = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                        num_samples = max(2, int(length * self.diagonal_samples_per_um) + 1)

                        for j in range(num_samples):
                            t = j / (num_samples - 1)
                            x_coords.add(x1 + t * (x2 - x1))
                            y_coords.add(y1 + t * (y2 - y1))
                    else:
                        x_coords.update([x1, x2])
                        y_coords.update([y1, y2])

        bbox = self.component.dbbox()
        x_coords.add(float(bbox.left - self.padding))
        x_coords.add(float(bbox.right + self.padding))
        y_coords.add(float(bbox.bottom - self.padding))
        y_coords.add(float(bbox.top + self.padding))

        x_arr = np.array(sorted(x_coords), dtype=np.float64)
        y_arr = np.array(sorted(y_coords), dtype=np.float64)

        x_arr = self._merge_close_coordinates(x_arr)
        y_arr = self._merge_close_coordinates(y_arr)

        x_arr = self._subdivide_large_gaps(x_arr)
        y_arr = self._subdivide_large_gaps(y_arr)

        self.x_grid = x_arr
        self.y_grid = y_arr

        return x_arr, y_arr

    def build_z_grid(self) -> npt.NDArray[np.float64]:
        z_coords: set = set()

        for level_name, level in self.layer_stack.layers.items():
            if level.zmin is not None and level.thickness is not None:
                z_coords.add(float(level.zmin))
                z_coords.add(float(level.zmin + level.thickness))

        z_arr = np.array(sorted(z_coords), dtype=np.float64)
        self.z_grid = z_arr

        return z_arr

    def _get_layer_tuple(self, level) -> Optional[Tuple[int, int]]:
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

        if layer_tuple is None and hasattr(level, "derived_layer") and level.derived_layer is not None:
            derived = level.derived_layer
            if hasattr(derived, "layer"):
                try:
                    layer_tuple = get_layer_tuple(derived.layer)
                except Exception:
                    pass

        return layer_tuple

    def _build_material_map(self) -> Dict[int, str]:
        material_map = {0: "air"}
        material_id = 1

        for level_name, level in self.layer_stack.layers.items():
            layer_tuple = self._get_layer_tuple(level)
            if layer_tuple is not None:
                # Use level_name for unique identification, include material in name
                material_name = level.material or "unknown"
                unique_name = f"{material_name}_{level_name}"

                if layer_tuple not in self._layer_materials:
                    self._layer_materials[layer_tuple] = material_id
                    material_map[material_id] = unique_name
                    material_id += 1

        self._material_names = material_map
        return material_map

    def _point_in_polygon(
        self, 
        x: float, y: float, 
        polygon: npt.NDArray[np.float64]
    ) -> bool:
        n = len(polygon)
        inside = False
        j = n - 1

        for i in range(n):
            xi, yi = polygon[i]
            xj, yj = polygon[j]

            if ((yi > y) != (yj > y)):
                x_intersect = (xj - xi) * (y - yi) / (yj - yi) + xi
                if x < x_intersect:
                    inside = not inside
            j = i

        return inside

    def fill_voxels(
        self, 
        default_material: str = "air",
        use_mesh_order: bool = True
    ) -> VoxelGrid:
        if self.x_grid is None:
            self.build_xy_grid()
        if self.z_grid is None:
            self.build_z_grid()

        assert self.x_grid is not None and self.y_grid is not None and self.z_grid is not None

        nx = len(self.x_grid) - 1
        ny = len(self.y_grid) - 1
        nz = len(self.z_grid) - 1

        material_map = self._build_material_map()
        if default_material not in material_map.values():
            default_id = max(material_map.keys()) + 1
            material_map[default_id] = default_material

        voxel_array = np.zeros((nx, ny, nz), dtype=np.int32)

        layer_items = list(self.layer_stack.layers.items())
        if use_mesh_order:
            layer_items.sort(key=lambda x: x[1].mesh_order)

        # Pre-compute x and y centers for efficiency
        x_centers = (self.x_grid[:-1] + self.x_grid[1:]) / 2
        y_centers = (self.y_grid[:-1] + self.y_grid[1:]) / 2
        
        # Create 2D grid of voxel centers
        xx, yy = np.meshgrid(x_centers, y_centers, indexing='ij')
        
        # Import shapely for vectorized point-in-polygon testing
        try:
            from shapely.geometry import Polygon, Point
            from shapely.vectorized import contains
            HAS_SHAPELY = True
        except ImportError:
            HAS_SHAPELY = False

        for level_name, level in layer_items:
            layer_tuple = self._get_layer_tuple(level)
            if layer_tuple is None or layer_tuple not in self.polygons_per_layer:
                continue

            polygons = self.polygons_per_layer[layer_tuple]
            material_id = self._layer_materials.get(layer_tuple, 0)

            if material_id == 0:
                continue

            k_start = np.searchsorted(self.z_grid, level.zmin, side="left")
            k_end = np.searchsorted(
                self.z_grid, level.zmin + level.thickness, side="right"
            )

            for k in range(k_start, min(k_end, nz)):
                for polygon_pts in polygons:
                    # Find bounding box of polygon for early pruning
                    poly_xmin, poly_ymin = polygon_pts.min(axis=0)
                    poly_xmax, poly_ymax = polygon_pts.max(axis=0)
                    
                    # Find range of indices to check
                    i_start = np.searchsorted(x_centers, poly_xmin, side='left')
                    i_end = np.searchsorted(x_centers, poly_xmax, side='right')
                    j_start = np.searchsorted(y_centers, poly_ymin, side='left')
                    j_end = np.searchsorted(y_centers, poly_ymax, side='right')
                    
                    # Clamp to valid range
                    i_start = max(0, i_start)
                    i_end = min(nx, i_end)
                    j_start = max(0, j_start)
                    j_end = min(ny, j_end)
                    
                    if i_start >= i_end or j_start >= j_end:
                        continue
                    
                    # Extract subgrid for this polygon's bounding box
                    sub_xx = xx[i_start:i_end, j_start:j_end]
                    sub_yy = yy[i_start:i_end, j_start:j_end]
                    
                    if HAS_SHAPELY:
                        # Vectorized point-in-polygon test using shapely
                        poly = Polygon(polygon_pts)
                        # Flatten arrays for vectorized operation
                        mask = contains(poly, sub_xx.ravel(), sub_yy.ravel()).reshape(sub_xx.shape)
                        voxel_array[i_start:i_end, j_start:j_end, k][mask] = material_id
                    else:
                        # Fallback to naive loop
                        for i in range(i_start, i_end):
                            for j in range(j_start, j_end):
                                if self._point_in_polygon(x_centers[i], y_centers[j], polygon_pts):
                                    voxel_array[i, j, k] = material_id

        return VoxelGrid(
            x_coords=self.x_grid,
            y_coords=self.y_grid,
            z_coords=self.z_grid,
            voxel_map=voxel_array,
            material_map=material_map
        )

    def voxelize(self, default_material: str = "air") -> VoxelGrid:
        self.build_xy_grid()
        self.build_z_grid()
        return self.fill_voxels(default_material=default_material)


def component_to_voxel_grid(
    component: Component,
    layer_stack: Optional[LayerStack] = None,
    min_grid_size: float = 0.01,
    max_grid_size: Optional[float] = None,
    padding: float = 0.1,
    default_material: str = "air"
) -> VoxelGrid:
    if layer_stack is None:
        from gdsfactory.pdk import get_layer_stack
        layer_stack = get_layer_stack()

    voxelizer = NonUniformVoxelizer(
        component=component,
        layer_stack=layer_stack,
        min_grid_size=min_grid_size,
        max_grid_size=max_grid_size,
        padding=padding
    )

    return voxelizer.voxelize(default_material=default_material)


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
        data: dict[str, Any] = {
            "x_coords": voxel_grid.x_coords,
            "y_coords": voxel_grid.y_coords,
            "z_coords": voxel_grid.z_coords,
            "voxel_map": voxel_grid.voxel_map,
            "material_map": voxel_grid.material_map,
            "_metadata": {
                "version": "1.0",
                "shape": voxel_grid.shape,
                "num_filled": voxel_grid.num_filled_voxels,
            },
        }
        if voxel_grid.layer_map is not None:
            data["layer_map"] = voxel_grid.layer_map
        np.savez_compressed(filepath, **data)
    elif format == "npy":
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
        >>> print(f"Grid shape: {grid.shape}")
        >>> print(f"X coords: {grid.x_coords}")
        >>> print(f"Voxel occupation: {grid.voxel_map}")
    """
    filepath = pathlib.Path(filepath)

    if filepath.suffix != ".npz":
        raise ValueError(f"Only .npz format supported, got: {filepath.suffix}")

    data = np.load(filepath, allow_pickle=True)

    layer_map = data.get("layer_map", None)
    if layer_map is not None:
        layer_map = layer_map.item()

    return VoxelGrid(
        x_coords=data["x_coords"],
        y_coords=data["y_coords"],
        z_coords=data["z_coords"],
        voxel_map=data["voxel_map"],
        material_map=data["material_map"].item(),
        layer_map=layer_map,
    )


# Synthetic test classes for demonstration without gdsfactory
def create_rectangle_polygon(xmin, ymin, xmax, ymax):
    return np.array([
        [xmin, ymin],
        [xmax, ymin],
        [xmax, ymax],
        [xmin, ymax]
    ])


def create_diagonal_polygon(x1, y1, x2, y2, width):
    dx = x2 - x1
    dy = y2 - y1
    length = np.sqrt(dx**2 + dy**2)
    perp_x = -dy / length * width / 2
    perp_y = dx / length * width / 2

    return np.array([
        [x1 + perp_x, y1 + perp_y],
        [x2 + perp_x, y2 + perp_y],
        [x2 - perp_x, y2 - perp_y],
        [x1 - perp_x, y1 - perp_y]
    ])


if __name__ == "__main__":
    print("GDSFactory Non-Uniform Voxelization Module")
    print("Import this module to use the voxelization functionality.")
    print("\nExample:")
    print("  from gdsfactory_voxelization_complete import component_to_voxel_grid")
    print("  voxel_grid = component_to_voxel_grid(component)")
