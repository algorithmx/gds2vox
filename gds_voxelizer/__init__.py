"""GDS voxelizer — non-uniform grid construction and voxelization."""

from .grid import Grid
from .io import load_gds_polygons
from .layer_stack import LayerInfo, LayerStack
from .voxel_grid import VoxelGrid
from .voxelizer import NonManhattanEdgeError, Voxelizer

__all__ = [
    "Grid",
    "LayerInfo",
    "LayerStack",
    "NonManhattanEdgeError",
    "VoxelGrid",
    "Voxelizer",
    "load_gds_polygons",
]
