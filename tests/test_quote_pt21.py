"""MICRO-PT21 §4 (E.D., 8 Dec 2026: «niente superficie che non rispetta i punti») — in
the plugin «quote» a surface whose residual on its cited points exceeds the tolerance is
REFUSED with a clear message (which point, by how much, the smallest tension that
passes): nothing is written. And the import of the boreholes writes the core in E.D.'s
form (the place combiner, s3Dgraphy 1.6.0.dev175)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

pytest.importorskip("numpy")
_CODE = Path(__file__).resolve().parents[1] / "profiles" / "quote" / "code"
if str(_CODE) not in sys.path:
    sys.path.insert(0, str(_CODE))

import quote_core as C  # noqa: E402
from s3dgraphy import paleosurface as G  # noqa: E402
from s3dgraphy import readings as R  # noqa: E402
from s3dgraphy.graph import Graph  # noqa: E402
from s3dgraphy.nodes.epoch_node import EpochNode  # noqa: E402
from quote import boreholes as QB  # noqa: E402
from quote import commands as QC  # noqa: E402
from quote import paleo as QP  # noqa: E402

CRS = "EPSG:3004"
AMBA = Path("/Users/emanueldemetrescu/Documents/GitHub/_cc-runs/banco-amba/carotaggi/carotaggi_asinaria_fori_v2_buffer.shp")


def _graph():
    g = Graph("PT21q", name="banco PT21 quote")
    g.add_node(EpochNode("EP.G", "Non antropico", -100000, -1000))
    g.add_node(EpochNode("EP.MOD", "Moderno", 1800, 2026))
    return g


def _amba():
    t = QB.read_table(str(AMBA))
    cats = QB.guess_categories(t["fields"], rows=t["rows"])
    for c in cats:
        c["epoch"] = "EP.G"
    g = _graph()
    QB.import_boreholes(g, t["rows"], {"name": "NOME", "collar": "BOCCAF", "categories": cats, "keep": ["ATTGEO"],
                                       "present": True, "present_epoch": "EP.MOD"}, crs=CRS, table=AMBA.name)
    return g


def _cat(g, cat):
    return [s["extractor"] for s in G.spot_heights(g) if s["category"] == cat and s.get("code") in (None, "PQ1")]


def test_the_core_measures_the_residual_and_finds_the_tension():
    pts = [[0, 0, 1.0], [10, 0, 2.0], [0, 10, 3.0], [10, 10, 1.5], [5, 5, 2.2]]
    r = C.residuals_on_points(pts, "rst", {"tension": 300.0, "smooth": 0.0, "normalization": "grass"})
    assert r["max_abs"] < 1e-9 and r["coincident"] == []
    # two heights on the same spot cannot both be passed: listed, not counted
    r2 = C.residuals_on_points(pts + [[5.001, 5.0, 9.0]], "rst", {"tension": 300.0, "smooth": 0.0})
    assert r2["coincident"] == [4, 5] and r2["worst"] not in (4, 5)


@pytest.mark.skipif(not AMBA.exists(), reason="the Amba bench is not on this machine")
def test_amba_refused_at_low_tension_and_written_at_the_suggested_one():
    g = _amba()
    ids = _cat(g, "TA")
    n0 = (len(g.nodes), len(g.edges))
    with pytest.raises(QP.SurfaceRefused) as got:
        QP.write_interpolation(g, ids, category="TA", epoch="EP.G", crs=CRS, params={"tension": 40.0, "smooth": 0.0})
    e = got.value
    assert (len(g.nodes), len(g.edges)) == n0                       # nothing written
    assert abs(e.residual) > 1.0 and e.tension == 40.0 and e.point["extractor"] in ids
    assert e.suggested is not None and e.suggested > 40.0
    assert f"{e.suggested:g}" in e.en and f"{e.suggested:g}" in e.it and "manca la quota" in e.it
    # the suggested tension passes on every point
    r = QP.write_interpolation(g, ids, category="TA", epoch="EP.G", crs=CRS,
                               params={"tension": e.suggested, "smooth": 0.0})
    res = QP.residuals(g, r["unit_id"], tolerance=QP.RESIDUAL_TOLERANCE)
    assert res["max_abs"] <= QP.RESIDUAL_TOLERANCE
    # a smoothing > 0 does not pass by design: not refused
    QP.write_interpolation(g, ids, category="TA", epoch="EP.G", crs=CRS, params={"tension": 40.0, "smooth": 0.1},
                           name="TA liscia")
    # the tensions of PT12 / PT13 pass, as before
    for t in (1800.0, 300.0):
        QP.write_interpolation(g, ids, category="TA", epoch="EP.G", crs=CRS, params={"tension": t, "smooth": 0.0},
                               name=f"TA {t:g}")


@pytest.mark.skipif(not AMBA.exists(), reason="the Amba bench is not on this machine")
def test_the_command_says_the_refusal_in_two_languages(monkeypatch):
    g = _amba()
    ids = _cat(g, "GEO")

    def fake_act(label, fn):
        return fn(g)
    monkeypatch.setattr(QC, "_act", fake_act)
    with pytest.raises(QC.Said) as got:
        QC.interpolate({"extractors": ids, "category": "GEO", "params": {"tension": 40.0, "smooth": 0.0}})
    msg = got.value.messages
    assert "tension of at least" in msg["en"] and "tensione di almeno" in msg["it"]


@pytest.mark.skipif(not AMBA.exists(), reason="the Amba bench is not on this machine")
def test_amba_import_is_in_eds_form():
    g = _amba()
    assert R.unlinked_readings(g) == [] and R.data_keys(g) == []
    sp = G.spot_heights(g)
    assert len(sp) == 982
    with_place = [s for s in sp if R.place_combiner_of(g, s["extractor"])]
    assert len(with_place) == 982
    s = sp[0]
    u = s["units"][0]
    pos = g.find_node_by_id(f"{u}.absolute_position")
    assert pos is not None and pos.value == pytest.approx(s["position"]) and pos.data["crs"] == CRS
    # no act quale tied to a unit
    for e in g.edges:
        if e.edge_type == "has_property":
            p = g.find_node_by_id(e.edge_target)
            assert not R.is_act(getattr(p, "property_type", None)), e.edge_id


def test_an_inclined_borehole_through_the_plugin():
    rows = [{"NOME": "S1", "X": 100.0, "Y": 200.0, "BOCCAF": 50.0, "INC": 30.0, "AZ": 90.0,
             "TA_MAX": 10.0, "TA_MIN": 12.0, "N_TA_MX": "PQ1"}]
    g = _graph()
    QB.import_boreholes(g, rows, {"name": "NOME", "x": "X", "y": "Y", "collar": "BOCCAF", "depths": True,
                                  "inclination": "INC", "azimuth": "AZ",
                                  "categories": [{"key": "TA", "max": "TA_MAX", "min": "TA_MIN",
                                                  "type_max": "N_TA_MX", "epoch": "EP.G"}]}, crs=CRS)
    x = next(n.node_id for n in g.nodes if n.node_id.endswith(".TA.x"))
    u = x[:-2]
    c = R.place_combiner_of(g, x)
    assert c is not None
    e = {(a.edge_source, a.edge_type, a.edge_target) for a in g.edges}
    assert (f"{u}.elevation_max_absolute", "has_data_provenance", c) in e
    assert g.find_node_by_id(f"{u}.elevation_max_absolute").value == pytest.approx(50 - 10 * math.cos(math.radians(30)), abs=1e-3)
    assert g.find_node_by_id(f"{u}.absolute_position").value == pytest.approx([105.0, 200.0])
