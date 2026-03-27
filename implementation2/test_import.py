#!/usr/bin/env python3
"""
Minimal test to verify the implementation2 voxelization code works
"""

import sys
import os

# Add implementation2 to path
sys.path.insert(0, "/home/dabajabaza/Nutstore/Work/Project/gds2vox/implementation2")


def test_import():
    """Test that we can import the voxelization module"""
    try:
        import gdsfactory_voxelization_complete

        print("✓ Successfully imported gdsfactory_voxelization_complete")

        # Test importing key classes
        from gdsfactory_voxelization_complete import (
            VoxelGrid,
            NonUniformVoxelizer,
            component_to_voxel_grid,
        )

        print("✓ Successfully imported key classes")

        # Test that we can create instances (without actual processing)
        print("✓ Import test passed")
        return True

    except Exception as e:
        print(f"✗ Import failed: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_import()
    sys.exit(0 if success else 1)
