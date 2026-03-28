"""GDS file I/O — polygon extraction via klayout.

Provides a single function to load a GDS/OAS file and return the
polygon geometry keyed by ``(layer_number, datatype)``.
"""

from __future__ import annotations

import numpy as np


def load_gds_polygons(
    path: str,
) -> dict[tuple[int, int], list[np.ndarray]]:
    """Load a GDS file and extract polygon geometry.

    Parameters
    ----------
    path : str
        Path to a ``.gds`` / ``.GDS`` file.

    Returns
    -------
    dict[tuple[int, int], list[np.ndarray]]
        ``{(layer_number, datatype): [Nx2 float64 arrays]}``.
        Each polygon is a closed loop (first vertex repeated as last).
        Coordinates are in microns.

    Raises
    ------
    FileNotFoundError
        If *path* does not exist.
    RuntimeError
        If the file has no top cell.
    """
    import klayout.db as kdb

    layout = kdb.Layout()
    layout.read(path)

    if len(layout.top_cells()) == 0:
        raise RuntimeError(f"No top cell found in {path!r}")

    top_cell = layout.top_cells()[0]
    dbu: float = layout.dbu  # database units → microns

    polygons: dict[tuple[int, int], list[np.ndarray]] = {}

    for layer_info in layout.layer_infos():
        layer_idx = layout.layer(layer_info.layer, layer_info.datatype)
        key = (layer_info.layer, layer_info.datatype)

        for shape in top_cell.each_shape(layer_idx):
            if shape.is_polygon and shape.polygon is not None:
                pts = [
                    (float(pt.x) * dbu, float(pt.y) * dbu)
                    for pt in shape.polygon.each_point_hull()
                ]
                _close_polygon(pts)
                if len(pts) >= 3:
                    polygons.setdefault(key, []).append(
                        np.array(pts, dtype=np.float64)
                    )

            elif shape.is_box and shape.box is not None:
                box = shape.box
                x1 = float(box.p1.x) * dbu
                y1 = float(box.p1.y) * dbu
                x2 = float(box.p2.x) * dbu
                y2 = float(box.p2.y) * dbu
                pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]
                polygons.setdefault(key, []).append(
                    np.array(pts, dtype=np.float64)
                )

            elif shape.is_path and shape.path is not None:
                path_obj = shape.path
                simple = path_obj.to_simple_polygon()
                if simple is not None:
                    pts = [
                        (float(pt.x) * dbu, float(pt.y) * dbu)
                        for pt in simple.each_point_hull()
                    ]
                    _close_polygon(pts)
                    if len(pts) >= 3:
                        polygons.setdefault(key, []).append(
                            np.array(pts, dtype=np.float64)
                        )

    return polygons


def _close_polygon(pts: list[tuple[float, float]]) -> None:
    """Ensure the polygon is explicitly closed (first == last)."""
    if len(pts) >= 2 and pts[0] != pts[-1]:
        pts.append(pts[0])
