"""Centered interval tree for half-open point stabbing queries."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

import numpy as np


T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class Interval(Generic[T]):
    """Half-open interval with attached payload.

    The tree uses ``[start, end)`` semantics so a point on ``end`` is not
    considered inside the interval.
    """

    start: float
    end: float
    payload: T

    def __post_init__(self) -> None:
        if not self.start < self.end:
            raise ValueError("Interval start must be strictly less than end")

    def contains(self, point: float) -> bool:
        return self.start <= point < self.end


@dataclass(slots=True)
class _IntervalNode(Generic[T]):
    """Centered node for a static interval tree."""

    center: float
    overlaps_by_start: list[Interval[T]]
    overlaps_by_end: list[Interval[T]]
    left: _IntervalNode[T] | None
    right: _IntervalNode[T] | None


class IntervalTree(Generic[T]):
    """Static interval tree optimized for point queries.

    Intervals that overlap a node's center are stored on that node. Intervals
    entirely to the left or right are stored recursively in child nodes.
    """

    __slots__ = ("_root",)

    def __init__(self, intervals: list[Interval[T]] | None = None) -> None:
        self._root = self._build(intervals or [])

    @classmethod
    def from_tuples(cls, intervals: list[tuple[float, float, T]]) -> IntervalTree[T]:
        return cls([Interval(start, end, payload) for start, end, payload in intervals])

    @classmethod
    def _build(cls, intervals: list[Interval[T]]) -> _IntervalNode[T] | None:
        if not intervals:
            return None

        midpoints = np.array(
            [(interval.start + interval.end) * 0.5 for interval in intervals],
            dtype=np.float64,
        )
        center = float(np.median(midpoints))

        left: list[Interval[T]] = []
        right: list[Interval[T]] = []
        overlaps: list[Interval[T]] = []

        for interval in intervals:
            if interval.end <= center:
                left.append(interval)
            elif interval.start > center:
                right.append(interval)
            else:
                overlaps.append(interval)

        return _IntervalNode(
            center=center,
            overlaps_by_start=sorted(overlaps, key=lambda interval: interval.start),
            overlaps_by_end=sorted(overlaps, key=lambda interval: interval.end, reverse=True),
            left=cls._build(left),
            right=cls._build(right),
        )

    def query_point(self, point: float) -> list[T]:
        """Return payloads whose intervals contain *point*."""
        return self._query_point(self._root, point)

    def _query_point(self, node: _IntervalNode[T] | None, point: float) -> list[T]:
        if node is None:
            return []

        if point < node.center:
            hits = [
                interval.payload
                for interval in node.overlaps_by_start
                if interval.start <= point
            ]
            return hits + self._query_point(node.left, point)

        if point > node.center:
            hits = [
                interval.payload
                for interval in node.overlaps_by_end
                if interval.end > point
            ]
            return hits + self._query_point(node.right, point)

        return [interval.payload for interval in node.overlaps_by_start]
