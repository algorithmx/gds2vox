"""Layer stack definition for GDS voxelization.

Reads the JSON layer stack format used by the RSFQ project and provides
a lightweight, gdsfactory-free representation of the fabrication layers
with their Z positions, materials, and GDS layer mappings.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np


@dataclass
class LayerInfo:
    """One fabrication layer in the stack.

    Attributes
    ----------
    name : str
        Layer name, e.g. ``"m0_ground"``.
    gds_layer : tuple[int, int]
        ``(layer_number, datatype)`` in the GDS file.
    material : str
        Material name, e.g. ``"nb"``, ``"si"``, ``"mn"``.
    zmin : float
        Bottom Z position in microns.
    thickness : float
        Layer thickness in microns.
    mesh_order : int
        Overlap priority.  Higher values are drawn first and get
        overwritten by lower values (painter's algorithm).
    """

    name: str
    gds_layer: tuple[int, int]
    material: str
    zmin: float
    thickness: float
    mesh_order: int

    @property
    def zmax(self) -> float:
        return self.zmin + self.thickness


class LayerStack:
    """Ordered collection of fabrication layers.

    Layers are stored sorted by ``mesh_order`` descending so that
    iteration naturally follows the painter's algorithm (highest
    mesh_order drawn first, lowest drawn last and wins overlaps).

    Attributes
    ----------
    layers : list[LayerInfo]
        Layers sorted by mesh_order descending.
    name : str
        Stack name (from JSON).
    voxelization_params : dict
        ``{"min_grid_size", "max_grid_size", "padding"}`` from JSON.
    """

    __slots__ = ("layers", "name", "voxelization_params")

    def __init__(
        self,
        layers: list[LayerInfo],
        name: str = "",
        voxelization_params: dict | None = None,
    ) -> None:
        self.layers = sorted(layers, key=lambda l: l.mesh_order, reverse=True)
        self.name = name
        self.voxelization_params = voxelization_params or {}

    # --- construction -------------------------------------------------------

    @classmethod
    def from_json(cls, path: str) -> LayerStack:
        """Load from the rsfq_layer_stack JSON format."""
        with open(path) as f:
            data = json.load(f)

        layers: list[LayerInfo] = []
        for name, info in data.get("layers", {}).items():
            layers.append(LayerInfo(
                name=name,
                gds_layer=tuple(info["layer"]),
                material=info["material"],
                zmin=float(info["zmin"]),
                thickness=float(info["thickness"]),
                mesh_order=int(info["mesh_order"]),
            ))

        return cls(
            layers=layers,
            name=data.get("name", ""),
            voxelization_params=data.get("voxelization_params", {}),
        )

    # --- queries ------------------------------------------------------------

    def z_coordinates(self) -> np.ndarray:
        """All unique Z boundary values (zmin and zmax), sorted."""
        zs: set[float] = set()
        for layer in self.layers:
            zs.add(layer.zmin)
            zs.add(layer.zmax)
        return np.array(sorted(zs), dtype=np.float64)

    def material_map(self) -> dict[int, str]:
        """``{material_id: name}`` mapping.

        ID 0 is always ``"air"``.  Each layer gets a unique ID.
        Material name is ``"{material}_{layer_name}"``, e.g.
        ``"nb_m0_ground"``.
        """
        m: dict[int, str] = {0: "air"}
        for i, layer in enumerate(self.layers, start=1):
            m[i] = f"{layer.material}_{layer.name}"
        return m

    def layer_by_gds(self, gds_layer: tuple[int, int]) -> LayerInfo | None:
        """Find a layer by its GDS ``(layer, datatype)`` tuple."""
        for layer in self.layers:
            if layer.gds_layer == gds_layer:
                return layer
        return None

    def __len__(self) -> int:
        return len(self.layers)

    def __repr__(self) -> str:
        return f"LayerStack(name={self.name!r}, layers={len(self.layers)})"
