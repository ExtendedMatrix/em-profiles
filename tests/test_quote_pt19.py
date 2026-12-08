"""MICRO-PT19 §5 (E.D., 8 Dec 2026) — «la ricostruzione deve passare come v.surf.rst per i
punti dati, che vanno rispettati»: the acceptance test of residual zero (within numerical
tolerance) on EVERY cited point, extended from PT18 (GEO and the present ground) to EVERY
category of the Amba table that has at least 4 points on the interface (PQ1), and to the
synthetic bench of PT16 when it is beside.

What the run of 8 Dec 2026 found and this file holds: with tension 1800 (PT12) and 300 (the
calibrated one of PT13) every surface passes (max |residual| ≤ 5·10⁻¹¹ m); with a LOW
tension (40) and smoothing 0 the dense system is ill-conditioned and the surface MISSES its
points by metres on the large categories (TA 73.8 m, ATT 6.6 m, GEO 2.8 m): the criterion
catches it. MICRO-PT21 (E.D. 8 Dec 2026: «niente superficie che non rispetta i punti»):
the plugin now REFUSES such a surface (quote.paleo.SurfaceRefused: which point, by how
much, the smallest tension that passes) — the xfail(strict) became the test of the
refusal."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

pytest.importorskip("numpy")
_CODE = Path(__file__).resolve().parents[1] / "profiles" / "quote" / "code"
if str(_CODE) not in sys.path:
    sys.path.insert(0, str(_CODE))

from s3dgraphy import paleosurface as G  # noqa: E402
from s3dgraphy.graph import Graph  # noqa: E402
from s3dgraphy.nodes.epoch_node import EpochNode  # noqa: E402
from quote import boreholes as QB  # noqa: E402
from quote import paleo as QP  # noqa: E402

CRS = "EPSG:3004"
AMBA = Path("/Users/emanueldemetrescu/Documents/GitHub/_cc-runs/banco-amba/carotaggi/carotaggi_asinaria_fori_v2_buffer.shp")
SYNTH = Path("/tmp/pt16/T/sintetico.xlsx")
TOL = 1e-6


def _graph():
    g = Graph("PT19q", name="banco PT19 quote")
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


def _surfaces(g, tension):
    """(category, n, max |residual| out of coincident holes) for every category with ≥ 4 PQ1 points"""
    out = []
    for cat in sorted({s["category"] for s in G.spot_heights(g) if s["category"]}):
        ids = [s["extractor"] for s in G.spot_heights(g)
               if s["category"] == cat and s.get("z_max") is not None and s.get("code") in (None, "PQ1")]
        if len(ids) < 4:
            continue
        try:
            r = QP.write_interpolation(g, ids, category=cat, epoch="EP.G", crs=CRS,
                                       params={"tension": tension, "smooth": 0.0})
        except QP.SurfaceRefused:
            raise
        except ValueError:      # the plugin admits none of them (structures): no surface to test
            continue
        res = QP.residuals(g, r["unit_id"])
        skip = {x["extractor"] for grp in res["coincident"] for x in grp}
        out.append((cat, res["n"], max([abs(x["residual"]) for x in res["rows"] if x["extractor"] not in skip] or [0.0])))
    return out


@pytest.mark.skipif(not AMBA.exists(), reason="the Amba bench is not on this machine")
@pytest.mark.parametrize("tension", [1800.0, 300.0])
def test_amba_every_category_passes_on_its_points(tension):
    got = _surfaces(_amba(), tension)
    assert {c for c, _, _ in got} >= {"GEO", "ATT", "TA", "AL_A", "MOD"}
    bad = [x for x in got if x[2] >= TOL]
    assert not bad, bad


@pytest.mark.skipif(not AMBA.exists(), reason="the Amba bench is not on this machine")
def test_amba_low_tension_is_refused():
    """tension 40, smoothing 0: the dense RST system is ill-conditioned on Amba (TA misses
    its points by 73.8 m, ATT 6.6, GEO 2.8 on 8 Dec 2026, MICRO-PT19 §5) — MICRO-PT21: the
    surface is refused, nothing is written, the message says the point, the miss, the
    tension that passes."""
    with pytest.raises(QP.SurfaceRefused) as got:
        _surfaces(_amba(), 40.0)
    e = got.value
    assert abs(e.residual) > 1e-3 and e.suggested is not None and e.suggested > 40.0
    assert "tension of at least" in e.en and "tensione di almeno" in e.it and e.point["extractor"] in e.en


@pytest.mark.skipif(not SYNTH.exists(), reason="the synthetic bench of PT16 is not on this machine")
@pytest.mark.parametrize("tension", [1800.0, 300.0, 40.0])
def test_the_synthetic_bench_passes_on_its_points(tension):
    import json
    from s3dgraphy.importer import spot_heights as SH
    g = _graph()
    SH.run(g, json.loads((SYNTH.parent / "sintetico_mapping.json").read_text()), str(SYNTH))
    got = _surfaces(g, tension)
    assert got and not [x for x in got if x[2] >= TOL], got
