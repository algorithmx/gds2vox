"""Non-uniform Cartesian grid discovered from GDS vertex coordinates.

Design follows the reference project (stl_to_nas_grid_utils.py):
  - Grid coordinates are derived **purely from polygon vertices**.
  - No sampling of diagonal edges — diagonals are handled at rasterization
    time, not by injecting fake grid points.
  - Two-pass tolerance discovery: coarse dedup to find gaps, then
    snap_tol = min_gap / 100.
  - Single-level grid (canonical) — no refined/subdivided level.
"""

from __future__ import annotations

import numpy as np


# -----------------------------------------------------------------------
#  Internal helpers
# -----------------------------------------------------------------------

def _deduplicate_axis(coords: np.ndarray, tol: float) -> np.ndarray:
    """Sort *coords* and merge values closer than *tol* (first-wins)."""
    if len(coords) == 0:
        return np.array([], dtype=np.float64)
    c = np.sort(coords.ravel().astype(np.float64))
    mask = np.empty(len(c), dtype=bool)
    mask[0] = True
    mask[1:] = np.diff(c) > tol
    return c[mask]


def _auto_snap_tolerance(
    vertices: np.ndarray,
    merge_tolerance: float,
) -> tuple[float, list[np.ndarray]]:
    """Auto-discover snap tolerance and canonical grid from vertices.

    Two-pass approach (same as reference project):

    1. Coarse dedup with a generous tolerance to discover the true
       discrete design coordinates on each axis.
    2. Find the smallest inter-coordinate gap across all axes.
    3. Set snap tolerance to ``gap / 100``.
    4. Final dedup with the auto tolerance.
    """
    n_axes = vertices.shape[1]

    # Pass 1: coarse dedup to discover axis gaps.
    # Use 1% of smallest bounding-box extent as generous tolerance.
    extents = vertices.max(axis=0) - vertices.min(axis=0)
    positive = extents[extents > 0]
    coarse_tol = float(positive.min()) * 0.01 if len(positive) > 0 else merge_tolerance
    coarse_tol = max(coarse_tol, merge_tolerance)

    coarse = [
        _deduplicate_axis(vertices[:, ax], coarse_tol)
        for ax in range(n_axes)
    ]

    # Smallest true gap across all axes.
    min_gap = float("inf")
    for coords in coarse:
        if len(coords) >= 2:
            gaps = np.diff(coords)
            pos = gaps[gaps > 0]
            if len(pos) > 0:
                min_gap = min(min_gap, float(pos.min()))

    if not np.isfinite(min_gap) or min_gap <= 0:
        snap_tol = merge_tolerance
    else:
        snap_tol = min_gap / 100.0

    # Pass 2: final dedup with the auto-deduced tolerance.
    canonical = [
        _deduplicate_axis(vertices[:, ax], snap_tol)
        for ax in range(n_axes)
    ]
    return snap_tol, canonical


# -----------------------------------------------------------------------
#  Grid class
# -----------------------------------------------------------------------

class Grid:
    """Non-uniform Cartesian grid discovered from GDS vertex coordinates.

    The grid is determined **purely by real polygon vertices/corners**.
    Diagonal edges are NOT sampled — they are handled at rasterization time.

    Attributes
    ----------
    coords : list[np.ndarray]
        Grid coordinates per axis.
        For a 2-D GDS layout: ``[X, Y]``.
        With Z from layer stack: ``[X, Y, Z]``.
    snap_tol : float
        Auto-discovered coordinate-snap tolerance.
    """

    __slots__ = ("coords", "snap_tol")

    def __init__(
        self,
        coords: list[np.ndarray],
        snap_tol: float,
    ) -> None:
        self.coords = coords
        self.snap_tol = snap_tol

    # --- construction ----------------------------------------------------

    @classmethod
    def from_vertices(
        cls,
        vertices: np.ndarray,
        merge_tolerance: float = 1e-6,
    ) -> Grid:
        """Build a grid by discovering coordinates from vertices.

        Parameters
        ----------
        vertices : (N, 2) or (N, 3) float64
            Polygon vertex coordinates.
        merge_tolerance : float
            Floor tolerance for coordinate deduplication.
        """
        snap_tol, canonical = _auto_snap_tolerance(vertices, merge_tolerance)
        return cls(canonical, snap_tol)

    @classmethod
    def from_xy_and_z(
        cls,
        xy_vertices: np.ndarray,
        z_coords: np.ndarray,
        merge_tolerance: float = 1e-6,
    ) -> Grid:
        """Build a 3-D grid from 2-D polygon vertices + Z layer coordinates.

        Parameters
        ----------
        xy_vertices : (N, 2) float64
            2-D polygon vertices (X, Y).
        z_coords : (K,) float64
            Z coordinates from the layer stack (zmin + zmax of each layer).
        merge_tolerance : float
            Floor tolerance for deduplication.
        """
        snap_tol_xy, canonical_xy = _auto_snap_tolerance(xy_vertices, merge_tolerance)

        z_sorted = np.sort(z_coords.ravel().astype(np.float64))
        canonical_z = _deduplicate_axis(z_sorted, snap_tol_xy)

        # Use the tighter of XY auto-tol and Z min-gap / 100
        snap_tol = snap_tol_xy
        if len(canonical_z) >= 2:
            z_min_gap = float(np.diff(canonical_z).min())
            snap_tol = min(snap_tol_xy, z_min_gap / 100.0)

        return cls(
            coords=[canonical_xy[0], canonical_xy[1], canonical_z],
            snap_tol=snap_tol,
        )

    # --- snapping --------------------------------------------------------

    def snap(self, vertices: np.ndarray) -> np.ndarray:
        """Snap vertices onto the grid.

        Each coordinate is rounded to the nearest grid line within
        ``snap_tol``.  Coordinates beyond tolerance are left unchanged.
        """
        out = vertices.copy()
        for ax in range(min(vertices.shape[1], len(self.coords))):
            g = self.coords[ax]
            col = out[:, ax]
            idx = np.searchsorted(g, col)
            idx = np.clip(idx, 1, len(g) - 1)
            left = g[idx - 1]
            right = g[idx]
            d_left = np.abs(col - left)
            d_right = np.abs(col - right)
            closer_left = d_left <= d_right
            snapped = np.where(closer_left, left, right)
            col[:] = np.where(
                np.minimum(d_left, d_right) <= self.snap_tol,
                snapped,
                col,
            )
        return out

    # --- queries ---------------------------------------------------------

    @property
    def n_axes(self) -> int:
        return len(self.coords)

    @property
    def shape(self) -> tuple[int, ...]:
        """Number of cells per axis (``len(coords) - 1``)."""
        return tuple(max(0, len(c) - 1) for c in self.coords)

    @property
    def n_cells(self) -> int:
        s = self.shape
        if not s:
            return 0
        result = 1
        for n in s:
            result *= n
        return result

    def cell_counts(self) -> dict[str, int]:
        """Cell counts as ``{"nx": ..., "ny": ..., "nz": ...}``."""
        labels = ["nx", "ny", "nz", "n3", "n4"]
        return {labels[i]: self.shape[i] for i in range(self.n_axes)}

    def slice_axis(self, axis: int, lo: float, hi: float) -> np.ndarray:
        """Return grid coords on *axis* within ``[lo, hi]``."""
        g = self.coords[axis]
        tol = self.snap_tol
        return g[(g >= lo - tol) & (g <= hi + tol)]

    # --- repr ------------------------------------------------------------

    def __repr__(self) -> str:
        parts = []
        labels = ["X", "Y", "Z"]
        for i, c in enumerate(self.coords):
            label = labels[i] if i < 3 else f"ax{i}"
            parts.append(f"{label}={len(c)}")
        axes_str = ", ".join(parts)
        return (
            f"Grid(coords=[{axes_str}], "
            f"snap_tol={self.snap_tol:.4g})"
        )
