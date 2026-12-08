"""MICRO-PT23 §1 (E.D., 8 Dec 2026: «procedi con tutto») — the tolerance of the refusal
(PT21, 1 mm, RST with smoothing 0 only) is a parameter DECLARED by the profile «quote»
(``computation_parameters``), 1 mm by default; the value used is archived among the
combiner's computation parameters (a ``computation_parameter``, like the tension), and
the refusal says the tolerance used, in EN and IT."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("numpy")
REPO = Path(__file__).resolve().parents[1]
_CODE = REPO / "profiles" / "quote" / "code"
if str(_CODE) not in sys.path:
    sys.path.insert(0, str(_CODE))

from s3dgraphy import readings as R  # noqa: E402
from quote import commands as QC  # noqa: E402
from quote import paleo as QP  # noqa: E402

from test_quote_pt9 import bench  # noqa: E402
from test_quote_pt21 import AMBA, CRS, _amba, _cat  # noqa: E402

PROFILE = REPO / "profiles" / "quote" / "data" / "profile.json"
XS = [f"X{i}" for i in range(1, 9)]


def _param_nodes(g, cid):
    return {g.find_node_by_id(p).data.get("key"): g.find_node_by_id(p)
            for p in R.descriptor_ids(g, cid, "interpolation")
            if getattr(g.find_node_by_id(p), "property_type", None) == R.PARAM_QUALE}


def test_the_profile_declares_the_tolerance_and_validates():
    m = json.loads(PROFILE.read_text(encoding="utf-8"))
    decl = [p for p in m["computation_parameters"] if p["key"] == "residual_tolerance"]
    assert len(decl) == 1
    d = decl[0]
    assert d["value"] == 0.001 and d["unit"] == "m" and d["applies_to"] == {"method": "rst", "smooth": 0}
    assert set(d["label"]) == {"en", "it"} and set(d["description"]) == {"en", "it"}
    from s3dgraphy.profiles.package import validate
    rep = validate(str(REPO / "profiles" / "quote"))
    assert not rep.errors, [str(p) for p in rep.errors]


def test_the_plugin_reads_the_declared_tolerance():
    t = QP.declared_tolerance()
    assert t["value"] == pytest.approx(0.001) and t["origin"] == "declared"
    assert "profile quote" in t["note"]


def test_the_tolerance_used_is_a_computation_parameter():
    g = bench()
    r = QP.write_interpolation(g, XS, method="rst", params={"tension": 200, "smooth": 0}, epoch="EP.R",
                               category="GEO")
    params = _param_nodes(g, r["combiner_id"])
    assert set(params) >= {"tension", "smooth", "residual_tolerance"}
    tol = params["residual_tolerance"]
    assert tol.value == pytest.approx(0.001)
    assert tol.data["origin"] == "declared" and "profile quote" in tol.data["note"]
    # the tension is archived the same way, beside it
    assert params["tension"].property_type == tol.property_type == "computation_parameter"


def test_the_tolerance_does_not_change_the_surface_identity():
    g1, g2 = bench(), bench()
    a = QP.write_interpolation(g1, XS, method="rst", params={"tension": 200, "smooth": 0}, epoch="EP.R")
    b = QP.write_interpolation(g2, XS, method="rst", params={"tension": 200, "smooth": 0}, epoch="EP.R",
                               tolerance=0.002)
    assert a["combiner_id"] == b["combiner_id"]
    tol = _param_nodes(g2, b["combiner_id"])["residual_tolerance"]
    assert tol.value == pytest.approx(0.002) and tol.data["note"] == "given with the request"


def test_no_tolerance_where_it_does_not_apply():
    g = bench()
    r = QP.write_interpolation(g, XS, method="rst", params={"tension": 200, "smooth": 0.1}, epoch="EP.R")
    assert "residual_tolerance" not in _param_nodes(g, r["combiner_id"])
    g = bench()
    r = QP.write_interpolation(g, XS, method="idw", epoch="EP.R")
    assert "residual_tolerance" not in _param_nodes(g, r["combiner_id"])


def test_the_default_when_no_profile_declares_it(monkeypatch):
    monkeypatch.setattr(QP, "declared_tolerance", lambda: {"value": QP.RESIDUAL_TOLERANCE, "origin": "default",
                                                           "note": "1 mm: no profile"})
    g = bench()
    r = QP.write_interpolation(g, XS, method="rst", params={"tension": 200, "smooth": 0}, epoch="EP.R")
    tol = _param_nodes(g, r["combiner_id"])["residual_tolerance"]
    assert tol.value == pytest.approx(0.001) and tol.data["origin"] == "default"


def test_the_message_says_the_tolerance():
    e = QP.SurfaceRefused(point={"extractor": "X1", "name": "C1 tetto", "z": 20.0}, residual=0.25, tension=40.0,
                          suggested=60.0, tolerance=0.001, n=5, tolerance_origin="profile")
    assert "tolerance 1 mm, declared in the profile «quote»" in e.en
    assert "tolleranza 1 mm, dichiarata nel profilo «quote»" in e.it
    e = QP.SurfaceRefused(point={"extractor": "X1", "z": 20.0}, residual=0.25, tension=40.0, suggested=None,
                          tolerance=0.0025, n=5)
    assert "tolerance 2.5 mm" in e.en and "tolleranza 2.5 mm" in e.it


@pytest.mark.skipif(not AMBA.exists(), reason="the Amba bench is not on this machine")
def test_amba_refusal_says_the_declared_tolerance(monkeypatch):
    g = _amba()
    ids = _cat(g, "GEO")

    def fake_act(label, fn):
        return fn(g)
    monkeypatch.setattr(QC, "_act", fake_act)
    with pytest.raises(QC.Said) as got:
        QC.interpolate({"extractors": ids, "category": "GEO", "params": {"tension": 40.0, "smooth": 0.0}})
    msg = got.value.messages
    assert "tolerance 1 mm, declared in the profile «quote»" in msg["en"]
    assert "tolleranza 1 mm, dichiarata nel profilo «quote»" in msg["it"]
