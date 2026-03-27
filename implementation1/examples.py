"""
Example Usage of Non-Uniform Voxelization with gdsfactory

This script demonstrates the voxelization capabilities using
gdsfactory's built-in components.

Author: MiniMax Agent
Date: 2026-03-27
"""

import sys
import time
from pathlib import Path

# Add the implementation to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np

# Import gdsfactory components
import gdsfactory as gf
from gdsfactory.gpdk import PDK

# Import our voxelization implementation
from voxelizer import (
    component_to_voxel_grid,
    DiagonalAwareVoxelizer,
    VoxelGrid,
    save_voxel_grid,
)


def example_basic_straight_waveguide():
    """Example 1: Basic straight waveguide voxelization."""
    print("\n" + "=" * 60)
    print("Example 1: Straight Waveguide")
    print("=" * 60)

    # Activate PDK to get layer stack
    PDK.activate()

    # Create a simple straight waveguide component
    component = gf.components.straight(length=10, width=0.5, cross_section="strip")

    print(f"Component: {component.name}")
    print(f"Bounding box: {component.dbbox()}")

    # Get layers in component
    layers = component.layers
    print(f"Layers: {layers}")

    # Voxelize
    voxel_grid = component_to_voxel_grid(
        component,
        min_grid_size=0.05,
        max_grid_size=2.0,
        padding=1.0,
    )

    print("\nVoxelization Results:")
    print(voxel_grid.summary())

    return voxel_grid


def example_mmi():
    """Example 2: MMI coupler voxelization."""
    print("\n" + "=" * 60)
    print("Example 2: MMI Coupler")
    print("=" * 60)

    PDK.activate()

    # Create MMI component
    component = gf.components.mmi1x2(width_mmi=5, length_mmi=10)

    print(f"Component: {component.name}")
    print(f"Bounding box: {component.dbbox()}")

    layers = component.layers
    print(f"Layers: {layers}")

    # Voxelize with finer resolution
    voxel_grid = component_to_voxel_grid(
        component,
        min_grid_size=0.02,
        max_grid_size=1.0,
        padding=0.5,
    )

    print("\nVoxelization Results:")
    print(voxel_grid.summary())

    return voxel_grid


def example_bend_s():
    """Example 3: S-bend with diagonal edges."""
    print("\n" + "=" * 60)
    print("Example 3: S-Bend (Diagonal Edges)")
    print("=" * 60)

    PDK.activate()

    # Create S-bend component (has diagonal elements)
    component = gf.components.bend_s(size=(10, 5), cross_section="strip")

    print(f"Component: {component.name}")
    print(f"Bounding box: {component.dbbox()}")

    layers = component.layers
    print(f"Layers: {layers}")

    # Voxelize with diagonal-aware voxelizer
    voxel_grid = component_to_voxel_grid(
        component,
        min_grid_size=0.05,
        max_grid_size=2.0,
        padding=0.5,
        handle_diagonals=True,
    )

    print("\nVoxelization Results:")
    print(voxel_grid.summary())

    return voxel_grid


def example_ring_resonator():
    """Example 4: Ring resonator (simplified for performance)."""
    print("\n" + "=" * 60)
    print("Example 4: Ring Resonator (simplified)")
    print("=" * 60)

    PDK.activate()

    # Create ring with larger grid for performance
    component = gf.components.ring_single(radius=5)

    print(f"Component: {component.name}")
    print(f"Bounding box: {component.dbbox()}")

    layers = component.layers
    print(f"Layers: {layers}")

    # Voxelize with coarse resolution for speed
    voxel_grid = component_to_voxel_grid(
        component,
        min_grid_size=0.1,
        max_grid_size=2.0,
        padding=0.5,
        handle_diagonals=False,  # Faster without diagonal handling
    )

    print("\nVoxelization Results:")
    print(voxel_grid.summary())

    return voxel_grid


def example_cross_section_analysis():
    """Example 5: Analyze cross-section through voxel grid."""
    print("\n" + "=" * 60)
    print("Example 5: Cross-Section Analysis")
    print("=" * 60)

    PDK.activate()

    component = gf.components.straight(length=20, width=1.0, cross_section="strip")

    voxel_grid = component_to_voxel_grid(
        component,
        min_grid_size=0.05,
        max_grid_size=2.0,
        padding=0.5,
    )

    # Get bounds
    bounds = voxel_grid.get_bounds()
    print(f"\nBounds: {bounds}")

    # Find center slice
    nx = voxel_grid.nx
    center_i = nx // 2
    x_center = (voxel_grid.x_coords[center_i] + voxel_grid.x_coords[center_i + 1]) / 2

    print(f"\nCross-section at x = {x_center:.3f} um")
    print(f"  Grid i-index: {center_i}")

    # Get slice data
    slice_data = voxel_grid.voxel_map[center_i, :, :]

    # Analyze materials at each z-level
    print("\nMaterials at center cross-section (y-z plane):")
    for k in range(voxel_grid.nz):
        unique_materials = np.unique(slice_data[:, k])
        z_center = (voxel_grid.z_coords[k] + voxel_grid.z_coords[k + 1]) / 2
        z_material_names = [
            voxel_grid.material_map.get(m, "unknown") for m in unique_materials
        ]
        print(f"  z = {z_center:.4f} um: {z_material_names}")

    return voxel_grid


def example_layer_volumes():
    """Example 6: Calculate volumes per layer."""
    print("\n" + "=" * 60)
    print("Example 6: Layer Volume Analysis")
    print("=" * 60)

    PDK.activate()

    # Use straight waveguide for reliable results
    component = gf.components.straight(length=20, width=1.0, cross_section="strip")

    print(f"Component: {component.name}")

    voxel_grid = component_to_voxel_grid(
        component,
        min_grid_size=0.1,
        max_grid_size=5.0,
        padding=0.5,
        handle_diagonals=False,
    )

    print("\nVolume Analysis by Material:")
    print("-" * 40)

    total_device_volume = 0.0

    for material_id, material_name in sorted(voxel_grid.material_map.items()):
        if material_id == 0:
            continue

        volume = voxel_grid.get_material_volume(material_id)
        total_device_volume += volume

        # Calculate percentage if we have a substrate
        for mid2, mname2 in voxel_grid.material_map.items():
            if mname2 == "si" or mname2 == "silicon":
                substrate_vol = voxel_grid.get_material_volume(mid2)
                if substrate_vol > 0:
                    pct = 100 * volume / substrate_vol
                    print(f"  {material_name}: {volume:.6f} um^3 ({pct:.4f}% of substrate)")
                else:
                    print(f"  {material_name}: {volume:.6f} um^3")
                break
        else:
            print(f"  {material_name}: {volume:.6f} um^3")

    print(f"\nTotal device material volume: {total_device_volume:.6f} um^3")

    return voxel_grid


def example_performance_comparison():
    """Example 7: Compare uniform vs non-uniform voxelization."""
    print("\n" + "=" * 60)
    print("Example 7: Performance Comparison")
    print("=" * 60)

    PDK.activate()

    component = gf.components.straight(length=20, width=1.0, cross_section="strip")

    print(f"Component: {component.name}")
    print(f"Bounding box: {component.dbbox()}")

    # Non-uniform voxelization
    print("\nNon-uniform voxelization:")
    start = time.time()
    grid_nonuniform = component_to_voxel_grid(
        component,
        min_grid_size=0.1,
        max_grid_size=5.0,
        padding=1.0,
    )
    time_nonuniform = time.time() - start

    print(f"  Voxels: {grid_nonuniform.total_voxels}")
    print(f"  Time: {time_nonuniform:.4f} s")
    print(f"  Grid points: {len(grid_nonuniform.x_coords)} x {len(grid_nonuniform.y_coords)} x {len(grid_nonuniform.z_coords)}")

    # Estimate uniform grid for comparison
    # Assume we need 0.1 um resolution for fine features
    uniform_resolution = 0.1
    bbox = component.dbbox()
    nx_est = int((bbox.right - bbox.left + 2) / uniform_resolution)
    ny_est = int((bbox.top - bbox.bottom + 2) / uniform_resolution)
    nz_est = 5  # Typical layer count
    uniform_voxels = nx_est * ny_est * nz_est

    print(f"\nComparison with uniform {uniform_resolution} um grid:")
    print(f"  Estimated uniform voxels: {uniform_voxels:,}")
    print(f"  Compression ratio: {uniform_voxels / grid_nonuniform.total_voxels:.1f}x")

    return grid_nonuniform


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("Non-Uniform Voxelization Examples with gdsfactory")
    print("=" * 60)

    try:
        # Run examples
        example_basic_straight_waveguide()
        example_mmi()
        example_bend_s()
        example_ring_resonator()
        example_cross_section_analysis()
        example_layer_volumes()
        example_performance_comparison()

        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"\nError during voxelization: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
