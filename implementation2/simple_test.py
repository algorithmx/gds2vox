#!/usr/bin/env python3
"""
Simple RSFQ test for implementation2 - tests a few files quickly
"""

import sys
import os
import time

sys.path.insert(0, "/home/dabajabaza/Nutstore/Work/Project/gds2vox/implementation2")
import gdsfactory as gf

gf.gpdk.PDK.activate()

from gdsfactory_voxelization_complete import NonUniformVoxelizer
from gdsfactory.technology import LayerLevel, LayerStack, LogicalLayer


def test_few_files():
    # Simple RSFQ layer stack matching implementation1
    layer_stack = LayerStack(
        layers=dict(
            substrate=LayerLevel(
                layer=LogicalLayer(layer=(99, 0)),
                thickness=500.0,
                zmin=-500.0,
                material="si",
                mesh_order=100,
            ),
            M0_ground=LayerLevel(
                layer=LogicalLayer(layer=(10, 0)),
                thickness=0.2,
                zmin=0.0,
                material="nb",
                mesh_order=90,
            ),
            M1=LayerLevel(
                layer=LogicalLayer(layer=(19, 0)),
                thickness=0.2,
                zmin=0.5,
                material="nb",
                mesh_order=80,
            ),
            M2=LayerLevel(
                layer=LogicalLayer(layer=(21, 0)),
                thickness=0.2,
                zmin=1.0,
                material="nb",
                mesh_order=70,
            ),
            M3_ground=LayerLevel(
                layer=LogicalLayer(layer=(31, 0)),
                thickness=0.3,
                zmin=1.5,
                material="nb",
                mesh_order=60,
            ),
            R5_resistor=LayerLevel(
                layer=LogicalLayer(layer=(52, 0)),
                thickness=0.05,
                zmin=2.0,
                material="mn",
                mesh_order=50,
            ),
            M5=LayerLevel(
                layer=LogicalLayer(layer=(50, 0)),
                thickness=0.4,
                zmin=2.2,
                material="nb",
                mesh_order=40,
            ),
            J5_junction=LayerLevel(
                layer=LogicalLayer(layer=(55, 0)),
                thickness=0.1,
                zmin=2.65,
                material="jj",
                mesh_order=30,
            ),
            M6=LayerLevel(
                layer=LogicalLayer(layer=(61, 0)),
                thickness=0.5,
                zmin=2.8,
                material="nb",
                mesh_order=20,
            ),
            M7_passivation=LayerLevel(
                layer=LogicalLayer(layer=(70, 0)),
                thickness=0.5,
                zmin=3.3,
                material="sio2",
                mesh_order=10,
            ),
        )
    )

    rsfqlib_path = "/home/dabajabaza/Nutstore/Work/Project/sc_transmission_line/Rapid_Single_Flux_Quantum/RSFQlib/RSFQlib"

    # Test just 3 files
    test_files = [
        "mitll_NOT/THmitll_NOT_v3p0.GDS",
        "mitll_AND2/THmitll_AND2_v3p0.GDS",
        "mitll_OR2/THmitll_OR2_v3p0.GDS",
    ]

    print("Testing RSFQ voxelization with implementation2")
    print("=" * 50)

    for gds_rel_path in test_files:
        gds_path = os.path.join(rsfqlib_path, gds_rel_path)
        component_name = os.path.basename(os.path.dirname(gds_path))
        print(f"\nProcessing: {component_name}")

        try:
            start_time = time.time()
            component = gf.import_gds(gds_path)
            print(f"  Loaded component: {component.name}")

            voxelizer = NonUniformVoxelizer(
                component=component,
                layer_stack=layer_stack,
                min_grid_size=0.5,
                max_grid_size=10.0,
                padding=2.0,
            )

            print("  Building grids...")
            voxelizer.build_xy_grid()
            voxelizer.build_z_grid()
            x_len = len(voxelizer.x_grid) if voxelizer.x_grid is not None else 0
            y_len = len(voxelizer.y_grid) if voxelizer.y_grid is not None else 0
            z_len = len(voxelizer.z_grid) if voxelizer.z_grid is not None else 0
            print(f"  Grid: {x_len} x {y_len} x {z_len}")

            print("  Voxelizing...")
            voxel_grid = voxelizer.voxelize()

            elapsed = time.time() - start_time

            print(
                f"  Result: {voxel_grid.nx} x {voxel_grid.ny} x {voxel_grid.nz} = {voxel_grid.num_voxels:,} voxels"
            )
            print(f"  Filled: {voxel_grid.num_filled_voxels:,} voxels")
            print(f"  Time: {elapsed:.2f}s")

            # Show some material volumes
            print("  Material volumes:")
            for mat_id, mat_name in sorted(voxel_grid.material_map.items()):
                if mat_id == 0:  # Skip air
                    continue
                vol = voxel_grid.get_material_volume(mat_id)
                if vol > 0:
                    print(f"    {mat_name}: {vol:.2f} um^3")

        except Exception as e:
            print(f"  ERROR: {e}")
            import traceback

            traceback.print_exc()


if __name__ == "__main__":
    test_few_files()
