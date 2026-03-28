"""Tests for gds_voxelizer.grid — Grid construction and queries."""

import numpy as np
import pytest

from gds_voxelizer.grid import Grid, _deduplicate_axis, _auto_snap_tolerance


# -----------------------------------------------------------------------
#  _deduplicate_axis
# -----------------------------------------------------------------------

class TestDeduplicateAxis:
    def test_empty(self):
        result = _deduplicate_axis(np.array([]), tol=0.1)
        assert len(result) == 0

    def test_single(self):
        result = _deduplicate_axis(np.array([5.0]), tol=0.1)
        np.testing.assert_array_equal(result, [5.0])

    def test_no_merge(self):
        coords = np.array([1.0, 2.0, 3.0])
        result = _deduplicate_axis(coords, tol=0.1)
        np.testing.assert_array_equal(result, [1.0, 2.0, 3.0])

    def test_merge_close(self):
        coords = np.array([1.0, 1.0001, 2.0, 2.00005, 3.0])
        result = _deduplicate_axis(coords, tol=0.01)
        assert len(result) == 3
        assert result[0] == pytest.approx(1.0)
        assert result[1] == pytest.approx(2.0)
        assert result[2] == pytest.approx(3.0)

    def test_sorted_output(self):
        coords = np.array([3.0, 1.0, 2.0])
        result = _deduplicate_axis(coords, tol=0.01)
        np.testing.assert_array_equal(result, [1.0, 2.0, 3.0])


# -----------------------------------------------------------------------
#  _auto_snap_tolerance
# -----------------------------------------------------------------------

class TestAutoSnapTolerance:
    def test_basic_2d(self):
        verts = np.array([
            [0, 0], [10, 0], [10, 5], [0, 5],
        ], dtype=np.float64)
        tol, canonical = _auto_snap_tolerance(verts, 1e-6)
        assert tol > 0
        assert len(canonical) == 2
        assert len(canonical[0]) == 2  # x: 0, 10
        assert len(canonical[1]) == 2  # y: 0, 5

    def test_more_vertices(self):
        verts = np.array([
            [0, 0], [5, 0], [5, 3], [3, 3], [3, 5], [0, 5],
        ], dtype=np.float64)
        tol, canonical = _auto_snap_tolerance(verts, 1e-6)
        # x: 0, 3, 5  y: 0, 3, 5
        assert len(canonical[0]) == 3
        assert len(canonical[1]) == 3


# -----------------------------------------------------------------------
#  Grid construction
# -----------------------------------------------------------------------

class TestGridConstruction:
    def test_from_vertices_2d(self):
        verts = np.array([
            [0, 0], [10, 0], [10, 5], [0, 5],
        ], dtype=np.float64)
        g = Grid.from_vertices(verts)
        assert g.n_axes == 2
        assert g.shape == (1, 1)  # 2 X coords → 1 cell, 2 Y coords → 1 cell
        assert g.n_cells == 1

    def test_from_vertices_3d(self):
        verts = np.array([
            [0, 0, 0], [1, 0, 0], [1, 2, 0], [0, 2, 0],
            [0, 0, 3], [1, 0, 3], [1, 2, 3], [0, 2, 3],
        ], dtype=np.float64)
        g = Grid.from_vertices(verts)
        assert g.n_axes == 3
        assert g.shape == (1, 1, 1)

    def test_from_xy_and_z(self):
        xy = np.array([
            [0, 0], [5, 0], [5, 3], [0, 3],
        ], dtype=np.float64)
        z = np.array([0.0, 0.2, 1.0, 1.5], dtype=np.float64)
        g = Grid.from_xy_and_z(xy, z)
        assert g.n_axes == 3
        assert len(g.coords[0]) >= 2  # X
        assert len(g.coords[1]) >= 2  # Y
        assert len(g.coords[2]) >= 2  # Z
        assert g.n_cells >= 1

    def test_from_xy_and_z_preserves_z_coords(self):
        xy = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=np.float64)
        z = np.array([0.0, 0.5, 1.0], dtype=np.float64)
        g = Grid.from_xy_and_z(xy, z)
        # All input Z coords should appear in grid
        for zv in z:
            assert any(abs(g.coords[2] - zv) < g.snap_tol)


# -----------------------------------------------------------------------
#  Grid properties
# -----------------------------------------------------------------------

class TestGridProperties:
    def _make_grid(self):
        xy = np.array([[0, 0], [2, 0], [2, 3], [0, 3]], dtype=np.float64)
        z = np.array([0.0, 1.0, 2.0], dtype=np.float64)
        return Grid.from_xy_and_z(xy, z)

    def test_shape(self):
        g = self._make_grid()
        assert isinstance(g.shape, tuple)
        assert all(isinstance(s, int) for s in g.shape)

    def test_cell_counts(self):
        g = self._make_grid()
        cc = g.cell_counts()
        assert "nx" in cc
        assert "ny" in cc
        assert "nz" in cc

    def test_n_cells(self):
        g = self._make_grid()
        assert g.n_cells == g.shape[0] * g.shape[1] * g.shape[2]

    def test_repr(self):
        g = self._make_grid()
        s = repr(g)
        assert "Grid" in s
        assert "snap_tol" in s


# -----------------------------------------------------------------------
#  Grid snap
# -----------------------------------------------------------------------

class TestGridSnap:
    def test_snap_onto_grid(self):
        verts = np.array([[0, 0], [10, 0], [10, 5], [0, 5]], dtype=np.float64)
        g = Grid.from_vertices(verts)

        # Points very close to grid lines should snap
        test = np.array([[0.0001, 0.0001], [10.0001, 5.0001]], dtype=np.float64)
        snapped = g.snap(test)
        assert abs(snapped[0, 0] - 0.0) < g.snap_tol
        assert abs(snapped[0, 1] - 0.0) < g.snap_tol
        assert abs(snapped[1, 0] - 10.0) < g.snap_tol
        assert abs(snapped[1, 1] - 5.0) < g.snap_tol

    def test_snap_far_points_unchanged(self):
        verts = np.array([[0, 0], [10, 0], [10, 5], [0, 5]], dtype=np.float64)
        g = Grid.from_vertices(verts)

        # Points far from any grid line should stay unchanged
        test = np.array([[5.0, 2.5]], dtype=np.float64)
        snapped = g.snap(test)
        assert abs(snapped[0, 0] - 5.0) < 1e-10
        assert abs(snapped[0, 1] - 2.5) < 1e-10


# -----------------------------------------------------------------------
#  Grid slice_axis
# -----------------------------------------------------------------------

class TestGridSliceAxis:
    def test_slice(self):
        verts = np.array([[0, 0], [2, 0], [2, 3], [0, 3]], dtype=np.float64)
        g = Grid.from_vertices(verts)
        s = g.slice_axis(0, 0.0, 2.0)
        assert len(s) >= 2  # 0 and 2 should both be present

    def test_slice_empty_range(self):
        verts = np.array([[0, 0], [10, 0], [10, 5], [0, 5]], dtype=np.float64)
        g = Grid.from_vertices(verts)
        s = g.slice_axis(0, 100.0, 200.0)
        assert len(s) == 0
