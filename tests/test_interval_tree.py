"""Tests for the standalone interval tree implementation."""

from collections import Counter

import numpy as np
import pytest

from gds_voxelizer.interval_tree import Interval, IntervalTree
from gds_voxelizer.voxelizer import _ScanEdge, _build_edge_interval_tree


def _naive_query(intervals: list[Interval[int]], point: float) -> list[int]:
    return [interval.payload for interval in intervals if interval.contains(point)]


class TestInterval:
    def test_contains_uses_half_open_semantics(self):
        interval = Interval(1.0, 3.0, "edge")
        assert interval.contains(1.0)
        assert interval.contains(2.999999)
        assert not interval.contains(3.0)
        assert not interval.contains(0.999999)

    def test_invalid_interval_rejected(self):
        with pytest.raises(ValueError, match="strictly less"):
            Interval(2.0, 2.0, None)

        with pytest.raises(ValueError, match="strictly less"):
            Interval(3.0, 2.0, None)


class TestIntervalTree:
    def test_empty_tree_returns_no_hits(self):
        tree = IntervalTree[str]()
        assert tree.query_point(0.0) == []

    def test_from_tuples_constructs_tree(self):
        tree = IntervalTree.from_tuples([
            (0.0, 2.0, "a"),
            (1.0, 3.0, "b"),
            (2.0, 4.0, "c"),
        ])
        assert set(tree.query_point(1.5)) == {"a", "b"}
        assert set(tree.query_point(2.5)) == {"b", "c"}

    def test_query_walks_left_and_right_branches(self):
        tree = IntervalTree([
            Interval(-5.0, -1.0, "left"),
            Interval(-2.0, 2.0, "center"),
            Interval(1.0, 5.0, "right"),
        ])

        assert set(tree.query_point(-1.5)) == {"left", "center"}
        assert set(tree.query_point(1.5)) == {"center", "right"}

    def test_query_preserves_all_overlaps_at_center(self):
        tree = IntervalTree([
            Interval(-1.0, 1.0, "a"),
            Interval(-2.0, 3.0, "b"),
            Interval(-4.0, 5.0, "c"),
        ])
        assert set(tree.query_point(0.0)) == {"a", "b", "c"}

    def test_query_uses_half_open_intervals(self):
        tree = IntervalTree([
            Interval(1.0, 3.0, "edge"),
        ])
        assert tree.query_point(0.999999) == []
        assert tree.query_point(1.0) == ["edge"]
        assert tree.query_point(2.999999) == ["edge"]
        assert tree.query_point(3.0) == []

    def test_query_preserves_duplicate_payload_hits(self):
        intervals = [
            Interval(0.0, 2.0, "dup"),
            Interval(0.5, 1.5, "dup"),
            Interval(0.75, 1.25, "other"),
        ]
        tree = IntervalTree(intervals)

        hits = tree.query_point(1.0)
        assert Counter(hits) == Counter(["dup", "dup", "other"])

    def test_randomized_queries_match_naive_oracle(self):
        rng = np.random.default_rng(42)
        starts = rng.uniform(-50.0, 50.0, size=250)
        lengths = rng.uniform(1e-3, 20.0, size=250)
        intervals = [
            Interval(float(start), float(start + length), idx)
            for idx, (start, length) in enumerate(zip(starts, lengths, strict=False))
        ]
        tree = IntervalTree(intervals)

        query_points = np.concatenate([
            rng.uniform(-60.0, 70.0, size=300),
            starts[:40],
            starts[:40] + lengths[:40],
            starts[:40] + 0.5 * lengths[:40],
        ])

        for point in query_points:
            expected = Counter(_naive_query(intervals, float(point)))
            actual = Counter(tree.query_point(float(point)))
            assert actual == expected

    def test_randomized_queries_match_naive_oracle_with_nested_intervals(self):
        intervals = [
            Interval(-100.0, 100.0, 0),
            Interval(-50.0, 50.0, 1),
            Interval(-25.0, 25.0, 2),
            Interval(-10.0, 10.0, 3),
            Interval(-5.0, 5.0, 4),
        ]
        tree = IntervalTree(intervals)

        for point in np.linspace(-110.0, 110.0, 221):
            expected = Counter(_naive_query(intervals, float(point)))
            actual = Counter(tree.query_point(float(point)))
            assert actual == expected


class TestEdgeIntervalTree:
    def test_build_edge_interval_tree_skips_horizontal_edges(self):
        poly = np.array([
            [0, 0], [2, 0], [2, 2], [0, 0],
        ], dtype=np.float64)

        tree = _build_edge_interval_tree(poly, tolerance=1e-9)
        assert tree is not None

        y_hits = tree.query_point(1.0)
        intersections = sorted(edge.x_at(1.0) for edge in y_hits)
        assert len(intersections) == 2
        assert np.allclose(intersections, [1.0, 2.0])

        assert tree.query_point(-1e-9) == []
        base_row_hits = tree.query_point(0.0)
        assert len(base_row_hits) == 2
        assert np.allclose(sorted(edge.x_at(0.0) for edge in base_row_hits), [0.0, 2.0])

    def test_build_edge_interval_tree_payloads_are_scan_edges(self):
        poly = np.array([
            [0, 0], [0, 2], [2, 2], [2, 0], [0, 0],
        ], dtype=np.float64)

        tree = _build_edge_interval_tree(poly, tolerance=1e-9)
        assert tree is not None
        hits = tree.query_point(1.0)
        assert len(hits) == 2
        assert all(isinstance(edge, _ScanEdge) for edge in hits)
        assert np.allclose(sorted(edge.x_at(1.0) for edge in hits), [0.0, 2.0])

    def test_build_edge_interval_tree_excludes_top_vertex(self):
        poly = np.array([
            [0, 0], [0, 2], [2, 2], [2, 0], [0, 0],
        ], dtype=np.float64)

        tree = _build_edge_interval_tree(poly, tolerance=1e-9)
        assert tree is not None
        assert tree.query_point(2.0) == []

    def test_build_edge_interval_tree_matches_naive_scan_edges(self):
        poly = np.array([
            [0.0, 0.0],
            [2.0, 3.0],
            [5.0, 3.0],
            [7.0, 1.0],
            [4.0, -2.0],
            [1.0, -2.0],
            [0.0, 0.0],
        ], dtype=np.float64)

        tree = _build_edge_interval_tree(poly, tolerance=1e-9)
        assert tree is not None

        naive_edges = []
        for x1, y1, x2, y2 in zip(
            poly[:-1, 0], poly[:-1, 1], poly[1:, 0], poly[1:, 1], strict=False
        ):
            dy = float(y2 - y1)
            if abs(dy) <= 1e-9:
                continue
            ymin = min(float(y1), float(y2))
            ymax = max(float(y1), float(y2))
            if ymax - ymin <= 1e-9:
                continue
            naive_edges.append(_ScanEdge(
                ymin=ymin,
                ymax=ymax,
                x1=float(x1),
                y1=float(y1),
                inv_slope=float(x2 - x1) / dy,
            ))

        for y in np.linspace(-2.5, 3.5, 49):
            expected = sorted(
                edge.x_at(float(y))
                for edge in naive_edges
                if edge.ymin <= y < edge.ymax
            )
            actual = sorted(edge.x_at(float(y)) for edge in tree.query_point(float(y)))
            assert np.allclose(actual, expected)
