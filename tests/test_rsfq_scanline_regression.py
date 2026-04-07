"""Regression tests for RSFQ scanline rasterization behavior.

These tests exercise the historical RSFQ cells where the legacy strict
point-in-polygon interpretation differed from the current boundary-inclusive
semantics. They require the external RSFQlib checkout referenced by the repo.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from gds_voxelizer import LayerStack, VoxelGrid, Voxelizer
from gds_voxelizer.voxelizer import _contains_points, _pip_ray_cast

try:
    from shapely import contains_xy as _strict_shapely_contains_xy
    from shapely.geometry import Polygon as _StrictShapelyPolygon

    _HAS_STRICT_SHAPELY = True
except ImportError:
    _strict_shapely_contains_xy = None  # type: ignore[assignment]
    _StrictShapelyPolygon = None  # type: ignore[assignment]
    _HAS_STRICT_SHAPELY = False


RSFQLIB_ROOT = Path(
    "/home/dabajabaza/Nutstore/Work/Project/sc_transmission_line/"
    "Rapid_Single_Flux_Quantum/RSFQlib/RSFQlib"
)
LAYER_STACK_JSON = (
    Path(__file__).resolve().parents[1] / "examples" / "RSFQ" / "rsfq_layer_stack.json"
)

HISTORICAL_BOUNDARY_CASES: dict[str, int] = {
    "mitll_AND2T/THmitll_AND2T_v3p0.GDS": 3,
    "mitll_DCSFQ-PTLTX/THmitll_DCSFQ-PTLTX_v3p0.GDS": 1,
    "mitll_DFF/THmitll_DFF_v3p0.GDS": 1,
    "mitll_MERGE/THmitll_MERGE_v3p0.GDS": 4,
    "mitll_MERGET/THmitll_MERGET_v3p0.GDS": 2,
    "mitll_NDROT/THmitll_NDROT_v3p0.GDS": 2,
    "mitll_PTLRX-SFQDC/THmitll_PTLRX-SFQDC_v3p0.gds": 2,
    "mitll_PTLRX/THmitll_PTLRX_v3p0.GDS": 1,
    "mitll_SPLIT/THmitll_SPLIT_v3p0.GDS": 2,
    "mitll_XOR/THmitll_XOR_v3p0.GDS": 1,
    "mitll_XORT/THmitll_XORT_v3p0.GDS": 3,
}


pytestmark = pytest.mark.skipif(
    not RSFQLIB_ROOT.exists(),
    reason="External RSFQlib checkout not available",
)


def _strict_contains_points(
    polygon: np.ndarray,
    px: np.ndarray,
    py: np.ndarray,
) -> np.ndarray:
    poly_xy = polygon[:, :2]
    if _HAS_STRICT_SHAPELY:
        shp = _StrictShapelyPolygon(poly_xy)
        return _strict_shapely_contains_xy(shp, px, py)
    return _pip_ray_cast(px, py, poly_xy)


def _voxelize_with_contains(vox: Voxelizer, contains_fn) -> VoxelGrid:
    grid = vox.build_grid()
    gx, gy, gz = grid.coords
    nx, ny, nz = grid.shape
    cx = (gx[:-1] + gx[1:]) * 0.5
    cy = (gy[:-1] + gy[1:]) * 0.5
    cz = (gz[:-1] + gz[1:]) * 0.5

    voxel_map = np.zeros((nx, ny, nz), dtype=np.int32)
    material_map = vox.layer_stack.material_map()

    for mid, layer in enumerate(vox.layer_stack.layers, start=1):
        k_start = int(np.searchsorted(cz, layer.zmin, side="left"))
        k_end = int(np.searchsorted(cz, layer.zmin + layer.thickness, side="right"))
        k_end = min(k_end, nz)
        if k_start >= k_end:
            continue

        polygons = vox.polygons_per_layer.get(layer.gds_layer, [])
        if not polygons:
            continue

        for polygon in polygons:
            x_lo, x_hi = float(polygon[:, 0].min()), float(polygon[:, 0].max())
            y_lo, y_hi = float(polygon[:, 1].min()), float(polygon[:, 1].max())
            i_start = int(np.searchsorted(cx, x_lo, side="left"))
            i_end = int(np.searchsorted(cx, x_hi, side="right"))
            j_start = int(np.searchsorted(cy, y_lo, side="left"))
            j_end = int(np.searchsorted(cy, y_hi, side="right"))
            if i_start >= i_end or j_start >= j_end:
                continue

            sub_cx = cx[i_start:i_end]
            sub_cy = cy[j_start:j_end]
            xx, yy = np.meshgrid(sub_cx, sub_cy, indexing="ij")
            mask = contains_fn(polygon, xx.ravel(), yy.ravel()).reshape(xx.shape)
            if np.any(mask):
                voxel_map[i_start:i_end, j_start:j_end, k_start:k_end][mask] = mid

    return VoxelGrid(grid=grid, voxel_map=voxel_map, material_map=material_map)


@pytest.fixture(scope="module")
def rsfq_layer_stack() -> LayerStack:
    return LayerStack.from_json(str(LAYER_STACK_JSON))


@pytest.mark.parametrize("rel_path", sorted(HISTORICAL_BOUNDARY_CASES))
def test_scanline_matches_closed_meshgrid_on_historical_boundary_cases(
    rsfq_layer_stack: LayerStack,
    rel_path: str,
) -> None:
    vox = Voxelizer.from_gds(str(RSFQLIB_ROOT / rel_path), rsfq_layer_stack)

    closed_mesh = _voxelize_with_contains(vox, _contains_points)
    scanline = vox.voxelize()

    assert np.array_equal(closed_mesh.voxel_map, scanline.voxel_map), rel_path


def test_historical_boundary_cases_remain_boundary_only(
    rsfq_layer_stack: LayerStack,
) -> None:
    transitions = Counter()

    for rel_path, expected_diffs in HISTORICAL_BOUNDARY_CASES.items():
        vox = Voxelizer.from_gds(str(RSFQLIB_ROOT / rel_path), rsfq_layer_stack)

        strict_mesh = _voxelize_with_contains(vox, _strict_contains_points)
        closed_mesh = _voxelize_with_contains(vox, _contains_points)

        diff_idx = np.argwhere(strict_mesh.voxel_map != closed_mesh.voxel_map)
        assert len(diff_idx) == expected_diffs, rel_path

        for idx in diff_idx:
            i, j, k = map(int, idx)
            old_mid = int(strict_mesh.voxel_map[i, j, k])
            new_mid = int(closed_mesh.voxel_map[i, j, k])
            transitions[(old_mid, new_mid)] += 1

    assert transitions == Counter({(0, 18): 22})
