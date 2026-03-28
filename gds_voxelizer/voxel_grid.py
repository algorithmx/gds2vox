"""Voxel grid — 3D material-assigned output of voxelization.

Stores the non-uniform coordinate grid, the per-voxel material ID map,
and the material name lookup.  Supports volume computation and NPZ I/O.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .grid import Grid


@dataclass
class VoxelGrid:
    """3D voxel grid with material assignment.

    Attributes
    ----------
    grid : Grid
        Non-uniform coordinate grid (X, Y, Z boundary coordinates).
    voxel_map : np.ndarray
        ``int32`` array of shape ``(nx, ny, nz)``.  0 = air.
    material_map : dict[int, str]
        Material ID → name, e.g. ``{0: "air", 1: "nb_m0_ground"}``.
    """

    grid: Grid
    voxel_map: np.ndarray
    material_map: dict[int, str]

    # --- properties ---------------------------------------------------------

    @property
    def nx(self) -> int:
        return self.grid.shape[0]

    @property
    def ny(self) -> int:
        return self.grid.shape[1]

    @property
    def nz(self) -> int:
        return self.grid.shape[2]

    @property
    def shape(self) -> tuple[int, ...]:
        return self.grid.shape

    @property
    def num_voxels(self) -> int:
        return self.grid.n_cells

    @property
    def num_filled(self) -> int:
        return int(np.count_nonzero(self.voxel_map))

    # --- per-voxel queries --------------------------------------------------

    def voxel_size(self, i: int, j: int, k: int) -> tuple[float, float, float]:
        """Physical size ``(dx, dy, dz)`` of voxel ``(i, j, k)``."""
        gx, gy, gz = self.grid.coords
        return (
            float(gx[i + 1] - gx[i]),
            float(gy[j + 1] - gy[j]),
            float(gz[k + 1] - gz[k]),
        )

    def voxel_volume(self, i: int, j: int, k: int) -> float:
        dx, dy, dz = self.voxel_size(i, j, k)
        return dx * dy * dz

    def _volume_array(self) -> np.ndarray:
        """Vectorised volume per voxel, shape ``(nx, ny, nz)``."""
        gx, gy, gz = self.grid.coords
        dx = np.diff(gx)  # (nx,)
        dy = np.diff(gy)  # (ny,)
        dz = np.diff(gz)  # (nz,)
        return dx[:, None, None] * dy[None, :, None] * dz[None, None, :]

    # --- material volumes ---------------------------------------------------

    def material_volume(self, material_id: int) -> float:
        """Total volume (um^3) of all voxels with *material_id*."""
        vols = self._volume_array()
        return float(vols[self.voxel_map == material_id].sum())

    def material_volumes(self) -> dict[str, float]:
        """``{material_name: total_volume_um3}`` for every material."""
        vols = self._volume_array()
        result: dict[str, float] = {}
        for mid, mname in self.material_map.items():
            if mid == 0:
                continue
            total = float(vols[self.voxel_map == mid].sum())
            if total > 0:
                result[mname] = total
        return result

    # --- convenience --------------------------------------------------------

    def voxel_centers(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """1-D arrays of voxel centre coordinates per axis."""
        return tuple(
            (c[:-1] + c[1:]) * 0.5 for c in self.grid.coords
        )  # type: ignore[return-value]

    def bounds(self) -> dict[str, float]:
        """Bounding box ``{xmin, xmax, ymin, ymax, zmin, zmax}``."""
        gx, gy, gz = self.grid.coords
        return {
            "xmin": float(gx[0]), "xmax": float(gx[-1]),
            "ymin": float(gy[0]), "ymax": float(gy[-1]),
            "zmin": float(gz[0]), "zmax": float(gz[-1]),
        }

    def summary(self) -> str:
        """Human-readable multi-line summary."""
        b = self.bounds()
        lines = [
            f"VoxelGrid: {self.nx} x {self.ny} x {self.nz} = {self.num_voxels} voxels",
            f"  Filled: {self.num_filled} ({100 * self.num_filled / max(self.num_voxels, 1):.1f}%)",
            f"  X: [{b['xmin']:.3f}, {b['xmax']:.3f}]",
            f"  Y: [{b['ymin']:.3f}, {b['ymax']:.3f}]",
            f"  Z: [{b['zmin']:.3f}, {b['zmax']:.3f}]",
            "  Materials:",
        ]
        for mname, vol in sorted(self.material_volumes().items()):
            lines.append(f"    {mname}: {vol:.6f} um^3")
        return "\n".join(lines)

    # --- I/O ----------------------------------------------------------------

    def save(self, path: str) -> None:
        """Save to ``.npz`` (compressed).

        Stores ``material_ids`` and ``material_names`` as separate typed
        arrays for JavaScript compatibility (readable via numpy-ts).
        Material names are stored as UTF-8 byte strings for compatibility.
        """
        gx, gy, gz = self.grid.coords
        ids = np.array(sorted(self.material_map.keys()), dtype=np.int32)
        # Store names as UTF-8 byte strings (numpy-ts doesn't support Unicode)
        names = np.array(
            [self.material_map[int(i)].encode('utf-8') for i in ids],
            dtype='S'
        )
        np.savez_compressed(
            path,
            x_coords=gx,
            y_coords=gy,
            z_coords=gz,
            voxel_map=self.voxel_map,
            material_ids=ids,
            material_names=names,
            snap_tol=np.array([self.grid.snap_tol]),
        )

    @classmethod
    def load(cls, path: str) -> VoxelGrid:
        """Load from ``.npz``.

        Expects the format with ``material_ids`` and ``material_names`` arrays.
        Raises KeyError if these arrays are missing.
        """
        data = np.load(path)
        gx = data["x_coords"]
        gy = data["y_coords"]
        gz = data["z_coords"]
        snap_tol = float(data["snap_tol"][0])
        grid = Grid(coords=[gx, gy, gz], snap_tol=snap_tol)

        ids = data["material_ids"]
        names = data["material_names"]
        # Decode UTF-8 byte strings (stored as 'S' dtype for JS compatibility)
        material_map = {}
        for i in range(len(ids)):
            name = names[i]
            if isinstance(name, bytes):
                name = name.decode('utf-8')
            material_map[int(ids[i])] = str(name)

        return cls(
            grid=grid,
            voxel_map=data["voxel_map"],
            material_map=material_map,
        )

    def __repr__(self) -> str:
        return (
            f"VoxelGrid({self.nx}x{self.ny}x{self.nz}, "
            f"filled={self.num_filled}, "
            f"materials={len(self.material_map) - 1})"
        )
