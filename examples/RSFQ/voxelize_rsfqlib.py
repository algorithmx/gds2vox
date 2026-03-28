#!/usr/bin/env python
"""Voxelize Manhattan-only RSFQlib cells.

Usage:
    conda run -n PEEC python examples/RSFQ/voxelize_rsfqlib.py [--outdir DIR]

Scans RSFQlib GDS files, skips those with diagonal edges, voxelizes
the rest, prints a summary table, and optionally saves each result as .npz.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

# -- project root & package import -------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]  # examples/RSFQ/ → repo root
sys.path.insert(0, str(PROJECT_ROOT))

from gds_voxelizer import LayerStack, NonManhattanEdgeError, Voxelizer

# -- paths --------------------------------------------------------------------
RSFQLIB_ROOT = (
    Path("/home/dabajabaza/Nutstore/Work/Project/sc_transmission_line")
    / "Rapid_Single_Flux_Quantum" / "RSFQlib"
)

LAYER_STACK_JSON = Path(__file__).resolve().parent / "rsfq_layer_stack.json"


def _scan_gds(root: Path) -> list[Path]:
    """Collect all .gds/.GDS files under *root*, sorted."""
    return sorted(p for p in root.rglob("*") if p.suffix.lower() == ".gds")


def main() -> None:
    parser = argparse.ArgumentParser(description="Voxelize RSFQlib cells")
    parser.add_argument(
        "--outdir", default=None,
        help="Directory for .npz output (default: print only, no save)",
    )
    args = parser.parse_args()
    outdir = Path(args.outdir) if args.outdir else None
    if outdir:
        outdir.mkdir(parents=True, exist_ok=True)

    if not RSFQLIB_ROOT.exists():
        print(f"RSFQlib root not found: {RSFQLIB_ROOT}")
        sys.exit(1)

    layer_stack = LayerStack.from_json(str(LAYER_STACK_JSON))
    print(f"Layer stack : {layer_stack.name} ({len(layer_stack)} layers)")
    print(f"Padding     : {layer_stack.voxelization_params.get('padding', 0)} um")
    print()

    gds_files = _scan_gds(RSFQLIB_ROOT)
    print(f"Found {len(gds_files)} GDS file(s) under {RSFQLIB_ROOT.name}\n")

    results: list[dict] = []

    for path in gds_files:
        rel = path.relative_to(RSFQLIB_ROOT)
        cell = rel.stem
        try:
            vox = Voxelizer.from_gds(str(path), layer_stack)
            t0 = time.perf_counter()
            vg = vox.voxelize()
            dt = time.perf_counter() - t0
        except NonManhattanEdgeError as exc:
            results.append({"cell": cell, "status": "diagonal",
                            "detail": str(exc).split(":")[0]})
            continue
        except Exception as exc:
            results.append({"cell": cell, "status": "error",
                            "detail": str(exc)})
            continue

        vols = vg.material_volumes()
        results.append({
            "cell": cell,
            "status": "ok",
            "shape": f"{vg.nx}x{vg.ny}x{vg.nz}",
            "voxels": vg.num_voxels,
            "filled": vg.num_filled,
            "fill_pct": 100 * vg.num_filled / max(vg.num_voxels, 1),
            "materials": len(vols),
            "time_s": dt,
        })

        if outdir:
            outpath = outdir / f"{cell}.npz"
            vg.save(str(outpath))

    # -- report ----------------------------------------------------------------
    ok   = [r for r in results if r["status"] == "ok"]
    diag = [r for r in results if r["status"] == "diagonal"]
    err  = [r for r in results if r["status"] == "error"]

    if ok:
        width = 100
        print("=" * width)
        print(f"VOXELIZED  ({len(ok)} files)")
        print("=" * width)
        hdr = (f"{'Cell':<40} {'Grid':>12} {'Voxels':>10} "
               f"{'Filled':>8} {'%':>6} {'Mat':>4} {'t(s)':>7}")
        print(hdr)
        print("-" * width)
        for r in ok:
            print(f"{r['cell']:<40} {r['shape']:>12} {r['voxels']:>10} "
                  f"{r['filled']:>8} {r['fill_pct']:>5.1f}% "
                  f"{r['materials']:>4} {r['time_s']:>7.3f}")

    if diag:
        print(f"\nSKIPPED (diagonal edges): {len(diag)} files")
        for r in diag:
            print(f"  {r['cell']}")

    if err:
        print(f"\nERRORS: {len(err)} files")
        for r in err:
            print(f"  {r['cell']}: {r['detail']}")

    if ok:
        total_vox  = sum(r["voxels"]  for r in ok)
        total_fill = sum(r["filled"]  for r in ok)
        total_time = sum(r["time_s"]  for r in ok)
        print(f"\nSummary: {len(ok)} voxelized | "
              f"{total_vox:,} total voxels | "
              f"{total_fill:,} filled | "
              f"{total_time:.2f}s total")


if __name__ == "__main__":
    main()
