"""Tests for gds_voxelizer.layer_stack — LayerInfo and LayerStack."""

import json
import pathlib
import tempfile

import numpy as np
import pytest

from gds_voxelizer.layer_stack import LayerInfo, LayerStack


# -----------------------------------------------------------------------
#  Fixtures
# -----------------------------------------------------------------------

@pytest.fixture
def simple_json(tmp_path):
    """Write a minimal layer stack JSON and return its path."""
    data = {
        "name": "test_stack",
        "layers": {
            "substrate": {
                "layer": [99, 0],
                "material": "si",
                "zmin": -1.0,
                "thickness": 1.0,
                "mesh_order": 100,
            },
            "metal1": {
                "layer": [10, 0],
                "material": "nb",
                "zmin": 0.0,
                "thickness": 0.2,
                "mesh_order": 50,
            },
            "dielectric": {
                "layer": [70, 0],
                "material": "sio2",
                "zmin": 0.2,
                "thickness": 0.3,
                "mesh_order": 10,
            },
        },
    }
    p = tmp_path / "test_layer_stack.json"
    p.write_text(json.dumps(data))
    return str(p)


@pytest.fixture
def real_json():
    """Path to the actual RSFQ layer stack JSON."""
    path = pathlib.Path(__file__).resolve().parents[1] / "examples" / "RSFQ" / "rsfq_layer_stack.json"
    return str(path)


# -----------------------------------------------------------------------
#  LayerInfo
# -----------------------------------------------------------------------

class TestLayerInfo:
    def test_basic(self):
        li = LayerInfo("m0", (10, 0), "nb", 0.0, 0.2, 90)
        assert li.name == "m0"
        assert li.gds_layer == (10, 0)
        assert li.material == "nb"
        assert li.zmin == 0.0
        assert li.thickness == 0.2
        assert li.mesh_order == 90

    def test_zmax(self):
        li = LayerInfo("m0", (10, 0), "nb", 1.0, 0.5, 90)
        assert li.zmax == pytest.approx(1.5)


# -----------------------------------------------------------------------
#  LayerStack from JSON
# -----------------------------------------------------------------------

class TestLayerStackFromJson:
    def test_from_simple_json(self, simple_json):
        ls = LayerStack.from_json(simple_json)
        assert ls.name == "test_stack"
        assert len(ls) == 3

    def test_from_real_json(self, real_json):
        with open(real_json) as f:
            data = json.load(f)

        ls = LayerStack.from_json(real_json)
        assert ls.name == data["name"]
        assert len(ls) == len(data["layers"])

    def test_sorted_by_mesh_order_descending(self, simple_json):
        ls = LayerStack.from_json(simple_json)
        orders = [l.mesh_order for l in ls.layers]
        assert orders == sorted(orders, reverse=True)


# -----------------------------------------------------------------------
#  z_coordinates
# -----------------------------------------------------------------------

class TestZCoordinates:
    def test_simple(self, simple_json):
        ls = LayerStack.from_json(simple_json)
        zc = ls.z_coordinates()
        # substrate: -1.0, 0.0   metal1: 0.0, 0.2   dielectric: 0.2, 0.5
        # unique sorted: -1.0, 0.0, 0.2, 0.5
        np.testing.assert_allclose(zc, [-1.0, 0.0, 0.2, 0.5])

    def test_real(self, real_json):
        ls = LayerStack.from_json(real_json)
        zc = ls.z_coordinates()
        assert len(zc) > 0
        assert zc[0] == pytest.approx(-500.0)
        # Should be sorted
        assert np.all(np.diff(zc) >= 0)


# -----------------------------------------------------------------------
#  material_map
# -----------------------------------------------------------------------

class TestMaterialMap:
    def test_simple(self, simple_json):
        ls = LayerStack.from_json(simple_json)
        mm = ls.material_map()
        assert 0 in mm
        assert mm[0] == "air"
        assert len(mm) == 4  # air + 3 layers

    def test_naming_convention(self, simple_json):
        ls = LayerStack.from_json(simple_json)
        mm = ls.material_map()
        # Check format: "{material}_{name}"
        names = list(mm.values())
        assert "air" in names
        for name in names:
            if name != "air":
                parts = name.split("_", 1)
                assert len(parts) == 2


# -----------------------------------------------------------------------
#  layer_by_gds
# -----------------------------------------------------------------------

class TestLayerByGds:
    def test_found(self, simple_json):
        ls = LayerStack.from_json(simple_json)
        layer = ls.layer_by_gds((10, 0))
        assert layer is not None
        assert layer.name == "metal1"

    def test_not_found(self, simple_json):
        ls = LayerStack.from_json(simple_json)
        assert ls.layer_by_gds((999, 0)) is None


# -----------------------------------------------------------------------
#  repr
# -----------------------------------------------------------------------

def test_repr(simple_json):
    ls = LayerStack.from_json(simple_json)
    r = repr(ls)
    assert "test_stack" in r
    assert "3" in r
