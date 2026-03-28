#!/usr/bin/env python
"""Probe RSFQlib GDS files for non-Manhattan (diagonal) polygon edges.

Usage:
    conda run -n PEEC python examples/RSFQ/probe_rsfqlib.py

Scans every .gds/.GDS file under the RSFQlib directory, loads polygons,
and reports which files contain non-axis-aligned edges (and which don't).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

# -- project root & package import -------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]  # examples/RSFQ/ → repo root
sys.path.insert(0, str(PROJECT_ROOT))

from gds_voxelizer.io import load_gds_polygons

RSFQLIB_ROOT = (
    Path("/home/dabajabaza/Nutstore/Work/Project/sc_transmission_line")
    / "Rapid_Single_Flux_Quantum" / "RSFQlib"
)

TOLERANCE = 1e-6  # same default as Voxelizer.merge_tolerance


# -- helpers ------------------------------------------------------------------

def _check_manhattan(polygons_per_layer: dict, tol: float) -> tuple[bool, list[str]]:
    """Return (is_all_manhattan, [detail_strings])."""
    details: list[str] = []
    all_ok = True
    for layer_key, polys in polygons_per_layer.items():
        for pidx, poly in enumerate(polys):
            dx = np.abs(np.diff(poly[:, 0]))
            dy = np.abs(np.diff(poly[:, 1]))
            diag = (dx > tol) & (dy > tol)
            if np.any(diag):
                all_ok = False
                indices = np.nonzero(diag)[0]
                for idx in indices:
                    x1, y1 = poly[idx]
                    x2, y2 = poly[idx + 1]
                    details.append(
                        f"  L{layer_key} poly#{pidx} edge#{idx}: "
                        f"({x1:.4g},{y1:.4g})→({x2:.4g},{y2:.4g})"
                    )
    return all_ok, details


def _scan_directory(root: Path) -> list[Path]:
    """Collect all .gds / .GDS files under *root*."""
    return sorted(
        p for p in root.rglob("*") if p.suffix.lower() == ".gds"
    )


# -- main ---------------------------------------------------------------------

def main() -> None:
    if not RSFQLIB_ROOT.exists():
        print(f"RSFQlib root not found: {RSFQLIB_ROOT}")
        sys.exit(1)

    gds_files = _scan_directory(RSFQLIB_ROOT)
    print(f"Found {len(gds_files)} GDS file(s) under {RSFQLIB_ROOT}\n")

    manhattan_files: list[str] = []
    diagonal_files: list[str] = []
    error_files: list[str] = []

    for path in gds_files:
        rel = path.relative_to(RSFQLIB_ROOT)
        try:
            polygons = load_gds_polygons(str(path))
        except Exception as exc:
            error_files.append(f"{rel}: LOAD ERROR: {exc}")
            continue

        n_polys = sum(len(v) for v in polygons.values())
        if n_polys == 0:
            error_files.append(f"{rel}: no polygons extracted")
            continue

        ok, details = _check_manhattan(polygons, TOLERANCE)
        if ok:
            manhattan_files.append(str(rel))
        else:
            diagonal_files.append(str(rel))
            n_diag = len(details)
            # Show first 3 diagonal edges
            for d in details[:3]:
                print(f"  {d}")
            if n_diag > 3:
                print(f"  ... and {n_diag - 3} more diagonal edge(s)")
            print()

    # -- report ----------------------------------------------------------------
    print("=" * 60)
    print(f"MANHATTAN ONLY  ({len(manhattan_files)} files)")
    print("=" * 60)
    for f in manhattan_files:
        print(f"  OK  {f}")

    print()
    print("=" * 60)
    print(f"HAS DIAGONAL EDGES  ({len(diagonal_files)} files)")
    print("=" * 60)
    for f in diagonal_files:
        print(f"  !!  {f}")

    if error_files:
        print()
        print("=" * 60)
        print(f"ERRORS  ({len(error_files)} files)")
        print("=" * 60)
        for f in error_files:
            print(f"  ??  {f}")

    print()
    print(f"Total: {len(manhattan_files)} manhattan, "
          f"{len(diagonal_files)} diagonal, "
          f"{len(error_files)} errors "
          f"out of {len(gds_files)} files")


if __name__ == "__main__":
    main()
