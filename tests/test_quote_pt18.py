"""MICRO-PT18 (E.D., 8 Dec 2026) — the plugin «quote» on the grammar of the
readings as properties: the borehole import writes nothing new in ``data``,
an inclined sounding places its readings along the axis, and every surface
PASSES ON THE POINTS ITS COMBINER CITES (§9: «la ricostruzione deve passare
come v.surf.rst per i punti dati, che vanno rispettati» — residual zero within
numerical tolerance), for every surface of the bench and on the Amba table
when it is beside."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

pytest.importorskip("numpy")
_CODE = Path(__file__).resolve().parents[1] / "profiles" / "quote" / "code"
if str(_CODE) not in sys.path:
    sys.path.insert(0, str(_CODE))

from s3dgraphy import paleosurface as G  # noqa: E402
from s3dgraphy import readings as R  # noqa: E402
from s3dgraphy.graph import Graph  # noqa: E402
from s3dgraphy.nodes.epoch_node import EpochNode  # noqa: E402
from quote import boreholes as QB  # noqa: E402
from quote import paleo as QP  # noqa: E402

CRS = "EPSG:3004"
AMBA = Path("/Users/emanueldemetrescu/Documents/GitHub/_cc-runs/banco-amba/carotaggi/carotaggi_asinaria_fori_v2_buffer.shp")


def _graph():
    g = Graph("PT18q", name="banco PT18 quote")
    g.add_node(EpochNode("EP.G", "Non antropico", -100000, -1000))
    g.add_node(EpochNode("EP.TA", "Tardoantico", 300, 600))
    return g


def _rows(n=7):
    out = []
    for i in range(n):
        x, y = 1000.0 + 37.0 * (i % 3) + 3.1 * i, 2000.0 + 29.0 * (i // 3) + 1.7 * i
        out.append({"NOME": f"S{i + 1}", "_x": x, "_y": y, "BOCCAF": 30.0 + 0.1 * i,
                    "GEO": 20.0 + 0.4 * math.sin(i) + 0.05 * i, "N_GEO": "PQ1",
                    "TA": 25.0 + 0.3 * math.cos(i), "N_TA": "PQ1", "ATTGEO": 10.0})
    return out


MAPPING = {"name": "NOME", "collar": "BOCCAF", "keep": ["ATTGEO"], "categories": [
    {"key": "GEO", "max": "GEO", "type_max": "N_GEO", "epoch": "EP.G"},
    {"key": "TA", "max": "TA", "type_max": "N_TA", "epoch": "EP.TA"}]}


def test_the_borehole_import_writes_no_key_in_data():
    g = _graph()
    got = QB.import_boreholes(g, _rows(), dict(MAPPING), crs=CRS, table="t.dbf")
    assert R.data_keys(g) == [] and got["regions"] == []
    for x in got["extractors"]:
        assert set(g.find_node_by_id(x).data) <= {"record"}
        assert R.reading_position(g, x)["source"] == "document"
    assert R.head_of(g, "sond.S1")["fields"] == {"ATTGEO": 10.0}
    assert G.check(g) == []


def test_every_surface_passes_on_the_points_it_cites():
    g = _graph()
    QB.import_boreholes(g, _rows(), dict(MAPPING), crs=CRS, table="t.dbf")
    for cat, ep in (("GEO", "EP.G"), ("TA", "EP.TA")):
        ids = [s["extractor"] for s in G.spot_heights(g) if s["category"] == cat]
        for params in ({"tension": 1800.0, "smooth": 0.0}, {"tension": 40.0, "smooth": 0.0}):
            r = QP.write_interpolation(g, ids, category=cat, epoch=ep, crs=CRS, params=params)
            res = QP.residuals(g, r["unit_id"])
            assert res["n"] == len(ids) and res["coincident"] == []
            assert res["ok"], res["max_abs"]
            assert res["max_abs"] < 1e-6


def test_two_points_on_the_same_spot_are_said_not_hidden():
    g = _graph()
    rows = _rows(5)
    rows.append(dict(rows[0], NOME="S1bis", GEO=rows[0]["GEO"] + 0.5))   # the same hole read twice, 0.5 m apart
    QB.import_boreholes(g, rows, dict(MAPPING), crs=CRS, table="t.dbf")
    ids = [s["extractor"] for s in G.spot_heights(g) if s["category"] == "GEO"]
    r = QP.write_interpolation(g, ids, category="GEO", epoch="EP.G", crs=CRS)
    res = QP.residuals(g, r["unit_id"])
    assert not res["ok"] and len(res["coincident"]) == 1 and len(res["coincident"][0]) == 2


def test_an_inclined_borehole_through_the_plugin():
    g = _graph()
    rows = [{"NOME": "I1", "_x": 100.0, "_y": 200.0, "BOCCAF": 50.0, "INC": 30.0, "AZ": 90.0, "GEO": 10.0, "N_GEO": "PQ1"}]
    QB.import_boreholes(g, rows, {"name": "NOME", "collar": "BOCCAF", "depths": True, "inclination": "INC",
                                  "azimuth": "AZ", "categories": [{"key": "GEO", "max": "GEO", "type_max": "N_GEO"}]},
                        crs=CRS)
    s = G.spot_heights(g)[0]
    assert s["z_max"] == pytest.approx(50.0 - 10.0 * math.cos(math.radians(30)), abs=1e-3)
    assert s["position"] == pytest.approx([105.0, 200.0])
    assert R.readings_of(g, s["extractor"])["depth_top"]["value"] == 10.0


@pytest.mark.skipif(not AMBA.exists(), reason="the Amba bench is not on this machine")
def test_amba_every_surface_passes_on_its_points():
    """The Amba table (read-only): the geological top and the present ground,
    with the tension of PT12 (1800 grass) and the calibrated one of PT13
    (300) — residual zero on every cited point, coincident holes said."""
    t = QB.read_table(str(AMBA))
    cats = QB.guess_categories(t["fields"], rows=t["rows"])
    g = _graph()
    g.add_node(EpochNode("EP.MOD", "Moderno", 1800, 2026))
    for c in cats:
        c["epoch"] = "EP.G" if c["key"] == "GEO" else "EP.TA"
    QB.import_boreholes(g, t["rows"], {"name": "NOME", "collar": "BOCCAF", "categories": cats, "keep": ["ATTGEO"],
                                       "present": True, "present_epoch": "EP.MOD"},
                        crs=CRS, table=AMBA.name)
    assert R.data_keys(g) == []
    out = []
    for cat, ep in (("GEO", "EP.G"), (QB.PRESENT_CATEGORY, "EP.MOD")):
        ids = [s["extractor"] for s in G.spot_heights(g) if s["category"] == cat and s["code"] == "PQ1"]
        for tension in (1800.0, 300.0):
            r = QP.write_interpolation(g, ids, category=cat, epoch=ep, crs=CRS,
                                       params={"tension": tension, "smooth": 0.0})
            res = QP.residuals(g, r["unit_id"])
            skip = {x["extractor"] for grp in res["coincident"] for x in grp}
            assert all(abs(x["residual"]) < 1e-6 for x in res["rows"] if x["extractor"] not in skip), cat
            out.append((cat, tension, res["n"], res["max_abs"], len(res["coincident"])))
    assert out
