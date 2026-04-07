"""Tests for gds_voxelizer.voxelizer — Voxelizer engine and PiP."""

import numpy as np
import pytest

from gds_voxelizer.voxelizer import Voxelizer, _simplify_polygon
from gds_voxelizer.layer_stack import LayerStack

# -----------------------------------------------------------------------
#  _simplify_polygon
# -----------------------------------------------------------------------

class TestSimplifyPolygon:
    def test_standard_rectangle(self):
        """A simple rectangle with no collinear points should remain unchanged."""
        poly = np.array([
            [0, 0], [10, 0], [10, 5], [0, 5], [0, 0],
        ], dtype=np.float64)
        simplified = _simplify_polygon(poly)
        assert np.array_equal(simplified, poly)
        assert len(simplified) == 5

    def test_collinear_points_horizontal(self):
        """Collinear points along a horizontal edge should be removed."""
        poly = np.array([
            [0, 0], [5, 0], [10, 0],  # (5,0) is collinear
            [10, 5], [0, 5], [0, 0]
        ], dtype=np.float64)
        expected = np.array([
            [0, 0], [10, 0], [10, 5], [0, 5], [0, 0],
        ], dtype=np.float64)
        simplified = _simplify_polygon(poly)
        assert np.array_equal(simplified, expected)
        assert len(simplified) == 5

    def test_collinear_points_vertical(self):
        """Collinear points along a vertical edge should be removed."""
        poly = np.array([
            [0, 0], [10, 0], [10, 2], [10, 5],  # (10,2) is collinear
            [0, 5], [0, 0]
        ], dtype=np.float64)
        expected = np.array([
            [0, 0], [10, 0], [10, 5], [0, 5], [0, 0],
        ], dtype=np.float64)
        simplified = _simplify_polygon(poly)
        assert np.array_equal(simplified, expected)
        assert len(simplified) == 5

    def test_diagonal_points_preserved(self):
        """Diagonal points (even if visually collinear) should not be removed as they are non-Manhattan."""
        poly = np.array([
            [0, 0], [5, 5], [10, 10],  # (5,5) is diagonally collinear
            [0, 10], [0, 0]
        ], dtype=np.float64)
        simplified = _simplify_polygon(poly)
        # Our implementation only simplifies axis-aligned collinear points safely.
        assert np.array_equal(simplified, poly)
        assert len(simplified) == 5

    def test_small_polygon(self):
        """Small polygons (<= 4 vertices, typical triangle or line) should short-circuit."""
        poly = np.array([
            [0, 0], [10, 0], [5, 5], [0, 0]
        ], dtype=np.float64)
        simplified = _simplify_polygon(poly)
        assert np.array_equal(simplified, poly)


# -----------------------------------------------------------------------
#  Voxelizer — synthetic tests
# -----------------------------------------------------------------------

class TestVoxelizer:
    def _make_simple_stack(self) -> LayerStack:
        """2-layer stack: substrate (99,0) + metal (10,0)."""
        from gds_voxelizer.layer_stack import LayerInfo
        return LayerStack(layers=[
            LayerInfo("substrate", (99, 0), "si", -1.0, 1.0, 100),
            LayerInfo("metal", (10, 0), "nb", 0.0, 0.2, 50),
        ])

    def test_single_rectangle(self):
        """A single 10x5 rectangle on metal layer → full Z-slice filled."""
        rect = np.array([
            [0, 0], [10, 0], [10, 5], [0, 5], [0, 0],
        ], dtype=np.float64)
        stack = self._make_simple_stack()
        vox = Voxelizer({(10, 0): [rect]}, stack)
        vg = vox.voxelize()

        # Should have at least some filled voxels
        assert vg.num_filled > 0
        # Metal should appear in material_volumes
        vols = vg.material_volumes()
        assert any("nb_metal" in name for name in vols)

    def test_no_polygons_for_layer(self):
        """Layer in stack with no matching polygons → only air."""
        stack = self._make_simple_stack()
        vox = Voxelizer({}, stack)  # empty polygons
        with pytest.raises(ValueError, match="No polygon vertices"):
            vox.voxelize()

    def test_mesh_order_overlap(self):
        """Lower mesh_order layer wins in overlap region."""
        from gds_voxelizer.layer_stack import LayerInfo

        # Two overlapping rectangles on different layers
        big_rect = np.array([
            [0, 0], [10, 0], [10, 10], [0, 10], [0, 0],
        ], dtype=np.float64)
        small_rect = np.array([
            [2, 2], [8, 2], [8, 8], [2, 8], [2, 8],
        ], dtype=np.float64)
        # small needs to be closed
        small_rect_closed = np.array([
            [2, 2], [8, 2], [8, 8], [2, 8], [2, 2],
        ], dtype=np.float64)

        stack = LayerStack(layers=[
            LayerInfo("background", (10, 0), "nb", 0.0, 0.5, 100),
            LayerInfo("foreground", (20, 0), "al", 0.0, 0.5, 50),
        ])
        # mesh_order 100 drawn first, 50 drawn last → 50 wins

        polygons = {
            (10, 0): [big_rect],
            (20, 0): [small_rect_closed],
        }
        vox = Voxelizer(polygons, stack)
        vg = vox.voxelize()

        # The center voxels should have the foreground material (id=2,
        # since mesh_order 50 is the "foreground" layer at index 2)
        # Outer voxels should have background (id=1)
        vm = vg.voxel_map
        assert 1 in vm  # background present
        assert 2 in vm  # foreground present

    def test_z_slicing(self):
        """Layer at non-zero zmin only fills correct Z range."""
        from gds_voxelizer.layer_stack import LayerInfo

        rect = np.array([
            [0, 0], [5, 0], [5, 5], [0, 5], [0, 0],
        ], dtype=np.float64)

        stack = LayerStack(layers=[
            LayerInfo("bottom", (10, 0), "nb", 0.0, 1.0, 100),
            LayerInfo("top", (20, 0), "nb", 2.0, 1.0, 50),
        ])

        polygons = {
            (10, 0): [rect],
            (20, 0): [rect],
        }
        vox = Voxelizer(polygons, stack)
        vg = vox.voxelize()

        # Check that we have different Z slices
        gz = vg.grid.coords[2]
        assert len(gz) >= 2

    def test_grid_construction_cached(self):
        """build_grid called twice returns same grid."""
        rect = np.array([
            [0, 0], [5, 0], [5, 5], [0, 5], [0, 0],
        ], dtype=np.float64)
        stack = self._make_simple_stack()
        vox = Voxelizer({(10, 0): [rect]}, stack)
        g1 = vox.build_grid()
        g2 = vox.build_grid()
        assert g1 is g2


# -----------------------------------------------------------------------
#  Voxelizer — L-shaped polygon
# -----------------------------------------------------------------------

class TestVoxelizerLShape:
    def _l_shape_polygon(self):
        """L-shaped polygon: 0≤x≤5, 0≤y≤2 union 0≤x≤2, 2≤y≤5."""
        return np.array([
            [0, 0], [5, 0], [5, 2], [2, 2], [2, 5], [0, 5], [0, 0],
        ], dtype=np.float64)

    def test_l_shape_filled(self):
        from gds_voxelizer.layer_stack import LayerInfo

        poly = self._l_shape_polygon()
        stack = LayerStack(layers=[
            LayerInfo("metal", (10, 0), "nb", 0.0, 0.2, 50),
        ])
        vox = Voxelizer({(10, 0): [poly]}, stack)
        vg = vox.voxelize()

        assert vg.num_filled > 0
        # L-shape should NOT fill all grid cells (upper-right corner is empty)
        assert vg.num_filled < vg.num_voxels


# -----------------------------------------------------------------------
#  Voxelizer — diagonal polygon
# -----------------------------------------------------------------------

class TestVoxelizerDiagonal:
    def _diagonal_polygon(self):
        """Pentagon with a diagonal edge: (5,2)-(2,5)."""
        return np.array([
            [0, 0], [5, 0], [5, 2], [2, 5], [0, 5], [0, 0],
        ], dtype=np.float64)

    def test_diagonal_filled(self):
        """Diagonal polygons should rasterize with the scanline filler."""
        from gds_voxelizer.layer_stack import LayerInfo

        poly = self._diagonal_polygon()
        stack = LayerStack(layers=[
            LayerInfo("metal", (10, 0), "nb", 0.0, 0.2, 50),
        ])
        vox = Voxelizer({(10, 0): [poly]}, stack)
        vg = vox.voxelize()

        assert vg.shape == (2, 2, 1)
        assert vg.num_filled == 4
        assert np.array_equal(
            vg.voxel_map[:, :, 0],
            np.array([[1, 1], [1, 1]], dtype=np.int32),
        )

    def test_diagonal_boundary_center_filled(self):
        """Centers that lie exactly on a diagonal boundary should be included."""
        from gds_voxelizer.layer_stack import LayerInfo

        triangle = np.array([
            [0, 0], [2, 2], [4, 0], [0, 0],
        ], dtype=np.float64)
        # Dummy geometry adds x=3 and y=1 grid lines without affecting z=0 slice.
        dummy = np.array([
            [3, 0], [4, 0], [4, 1], [3, 1], [3, 0],
        ], dtype=np.float64)

        stack = LayerStack(layers=[
            LayerInfo("target", (10, 0), "nb", 0.0, 0.2, 50),
            LayerInfo("dummy", (20, 0), "nb", 1.0, 0.2, 40),
        ])
        vox = Voxelizer({(10, 0): [triangle], (20, 0): [dummy]}, stack)
        vg = vox.voxelize()

        assert vg.shape == (3, 2, 3)
        assert np.array_equal(
            vg.voxel_map[:, :, 0],
            np.array([[1, 0], [1, 1], [1, 0]], dtype=np.int32),
        )


# -----------------------------------------------------------------------
#  Voxelizer — padding
# -----------------------------------------------------------------------

class TestVoxelizerPadding:
    def test_padding_creates_air_boundary(self):
        """Padding adds air voxels around the design on all 6 faces."""
        from gds_voxelizer.layer_stack import LayerInfo

        rect = np.array([
            [0, 0], [5, 0], [5, 5], [0, 5], [0, 0],
        ], dtype=np.float64)
        stack = LayerStack(layers=[
            LayerInfo("metal", (10, 0), "nb", 0.0, 0.2, 50),
        ])

        # Without padding
        vox_no_pad = Voxelizer({(10, 0): [rect]}, stack, padding=0.0)
        vg_no_pad = vox_no_pad.voxelize()

        # With padding
        vox_pad = Voxelizer({(10, 0): [rect]}, stack, padding=1.0)
        vg_pad = vox_pad.voxelize()

        # Padded grid should be larger in all dimensions
        assert vg_pad.nx > vg_no_pad.nx
        assert vg_pad.ny > vg_no_pad.ny
        assert vg_pad.nz > vg_no_pad.nz

        # Outermost XY voxels should all be air (material_id=0)
        vm = vg_pad.voxel_map
        assert np.all(vm[0, :, :] == 0)   # left air wall
        assert np.all(vm[-1, :, :] == 0)   # right air wall
        assert np.all(vm[:, 0, :] == 0)   # bottom air wall
        assert np.all(vm[:, -1, :] == 0)   # top air wall
        assert np.all(vm[:, :, 0] == 0)   # Z floor air
        assert np.all(vm[:, :, -1] == 0)   # Z ceiling air

        # Inner voxels should still contain the metal material
        assert vg_pad.num_filled > 0

    def test_padding_from_layer_stack_params(self):
        """Padding reads from layer_stack.voxelization_params when not specified."""
        from gds_voxelizer.layer_stack import LayerInfo

        rect = np.array([
            [0, 0], [5, 0], [5, 5], [0, 5], [0, 0],
        ], dtype=np.float64)
        stack = LayerStack(
            layers=[LayerInfo("metal", (10, 0), "nb", 0.0, 0.2, 50)],
            voxelization_params={"padding": 0.5},
        )

        vox = Voxelizer({(10, 0): [rect]}, stack)
        assert vox.padding == 0.5

        # Should also produce a valid result
        vg = vox.voxelize()
        assert vg.num_filled > 0
