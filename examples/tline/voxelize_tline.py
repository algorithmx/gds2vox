#!/usr/bin/env python
"""Voxelize transmission line GDS files.

Usage:
    conda run -n PEEC python examples/tline/voxelize_tline.py [--outdir DIR]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from gds_voxelizer import LayerStack, Voxelizer

TLINE_DIR = Path(__file__).resolve().parent
LAYER_STACK_JSON = TLINE_DIR / "tline_layerstack.json"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", default=None)
    args = parser.parse_args()
    outdir = Path(args.outdir) if args.outdir else None
    if outdir:
        outdir.mkdir(parents=True, exist_ok=True)

    layer_stack = LayerStack.from_json(str(LAYER_STACK_JSON))
    gds_files = sorted(p for p in TLINE_DIR.rglob("*.gds"))

    for path in gds_files:
        cell = path.stem
        # Use simplify=True to remove collinear vertices (fabrication artifacts)
        vox = Voxelizer.from_gds(str(path), layer_stack, simplify=True)
        vg = vox.voxelize()
        if outdir:
            vg.save(str(outdir / f"{cell}.npz"))


if __name__ == "__main__":
    main()
