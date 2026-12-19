"""ECHOES D7.1 Fig. 11 is the reference of the Derynia mapping (MICRO-PT75, E.D. 19 Dec 2026).

The figure — the icon of the Nativity of Derynia as an HC3 Tangible Heritage
Entity — is written as an expected graph (``fixtures/starc/derynia_fig11.expected.json``).
A SYNTHETIC record in the shape of Derynia's Object1.xml carrying the figure's
values (``fixtures/starc/derynia_fig11.xml``, never the partner's file) is imported
with the package's ``derynia_object.json``; the graph it gives, and the RDF
projection of that graph, are compared with the figure node by node and edge by
edge. The differences the fixture declares (``residuals``, one per line with its
reason) are the only ones accepted: a new difference fails, and so does a declared
one that has gone (the fixture must then say so).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

pytest.importorskip("s3dgraphy.mappings.authoring")
rdflib = pytest.importorskip("rdflib")

REPO = Path(__file__).resolve().parents[1]
FIX = Path(__file__).resolve().parent / "fixtures" / "starc"
EXPECTED = json.loads((FIX / "derynia_fig11.expected.json").read_text(encoding="utf-8"))
MAPPING = REPO / "profiles" / "starc" / "data" / "mappings" / "derynia_object.json"


@pytest.fixture(scope="module")
def produced():
    from s3dgraphy import api
    from s3dgraphy.graph import Graph
    g = Graph(graph_id="fig11")
    mapping = json.loads(MAPPING.read_text(encoding="utf-8"))
    r = api.mapping_apply(mapping, str(FIX / "derynia_fig11.xml"), graph=g, mode="bake")
    assert r["ok"], r["errors"]
    rdf = rdflib.Graph()
    rdf.parse(data=api.project_ttl(g), format="turtle")
    return g, rdf


def _declared(where_prefix):
    out = set()
    for r in EXPECTED["residuals"]:
        if not r["where"].startswith(where_prefix) and r["where"] != "graph+rdf":
            continue
        out.add(("node", r["node"]) if "node" in r else ("edge", tuple(r["edge"])))
    return out


# ── the EM graph ─────────────────────────────────────────────────────────────

def _em_match(g, spec, icon=None):
    """The nodes of the EM graph that carry an expected node."""
    em = spec.get("em") or {}
    if "quale" in em:
        out = []
        for n in g.nodes:
            if n.node_type != "property" or getattr(n, "property_type", None) != em["quale"]:
                continue
            if str(getattr(n, "value", "")) != em["value"]:
                continue
            if "unit" in em and (n.data or {}).get("unit") != em["unit"]:
                continue
            if icon is not None and not any(e.edge_source == icon.node_id and e.edge_target == n.node_id
                                            for e in g.edges):
                continue
            out.append(n)
        return out
    node_type = em.get("node_type", spec["class"])
    out = [n for n in g.nodes if n.node_type == node_type and n.name == spec["label"]]
    if "media_role" in em:
        out = [n for n in out if (getattr(n, "data", None) or {}).get("media_role") == em["media_role"]]
    return out


def _graph_differences(g):
    nodes = {s["key"]: s for s in EXPECTED["nodes"]}
    icon_spec = nodes["icon"]
    icons = _em_match(g, icon_spec)
    icon = icons[0] if len(icons) == 1 else None
    found, diffs = {}, set()
    for key, spec in nodes.items():
        hits = _em_match(g, spec, icon if "quale" in (spec.get("em") or {}) else None)
        if len(hits) != 1:
            diffs.add(("node", key))
        else:
            found[key] = hits[0]
    for e in EXPECTED["edges"]:
        s, t = found.get(e["source"]), found.get(e["target"])
        want = e.get("em", e["property"])
        ok = s is not None and t is not None and any(
            x.edge_source == s.node_id and x.edge_target == t.node_id and x.edge_type == want
            for x in g.edges)
        if not ok:
            diffs.add(("edge", (e["source"], e["property"], e["target"])))
    return diffs, found


def test_the_mapping_gives_the_figure_in_the_em_graph(produced):
    g, _rdf = produced
    diffs, found = _graph_differences(g)
    assert diffs == _declared("graph"), sorted(diffs ^ _declared("graph"))
    # one HC3 only, no Special Find beside it (PT72's SF is gone)
    assert [n.node_type for n in g.nodes if n.name == found["icon"].name] \
        == ["hdto:HC3_Tangible_Heritage_Entity"]
    assert not [n for n in g.nodes if n.node_type == "SF"]
    assert not [e for e in g.edges if e.edge_type == "generic_connection"]


# ── the RDF projection ───────────────────────────────────────────────────────

def _iri(term):
    from s3dgraphy import cidoc_registry as cr
    entry = cr.lookup(term)
    return rdflib.URIRef(entry["iri"]) if entry else None


CRM = rdflib.Namespace("http://www.cidoc-crm.org/cidoc-crm/")
LABEL = rdflib.RDFS.label


def _rdf_match(rdf, spec):
    cls = _iri(spec["class"])
    if cls is None:
        return [], False
    typed = set(rdf.subjects(rdflib.RDF.type, cls))
    labelled = [s for s in typed if str(spec["label"]) in {str(o) for o in rdf.objects(s, LABEL)}]
    if labelled:
        return labelled, True
    em = spec.get("em") or {}
    # a quale: the right class, reached as the figure says, with its value (and unit)
    if "quale" in em:
        out = []
        for s in typed:
            if str(em["value"]) not in {str(o) for o in rdf.objects(s, CRM.P90_has_value)}:
                continue
            if "unit" in em:
                units = list(rdf.objects(s, CRM.P91_has_unit))
                if not units or em["unit"] not in {str(o) for u in units for o in rdf.objects(u, LABEL)}:
                    continue
                kinds = [str(o) for t in rdf.objects(s, CRM.P2_has_type) for o in rdf.objects(t, LABEL)]
                if em["quale"] not in kinds:
                    continue
            # MICRO-PT82 (s3Dgraphy qualia 1.6.32) · a property that carries a
            # term is typed by it, and the unit has THE TERM as its type: the
            # figure's E55 is the term (<icon> P2 <term>)
            terms = [t for t in rdf.objects(s, CRM.P2_has_type)
                     if isinstance(t, rdflib.URIRef) and (t, rdflib.RDF.type, cls) in rdf
                     and "unit" not in em]
            out.append(terms[0] if len(terms) == 1 else s)
        return out, False
    return [], False


def _rdf_differences(rdf):
    found, diffs = {}, set()
    for spec in EXPECTED["nodes"]:
        hits, by_label = _rdf_match(rdf, spec)
        if len(hits) != 1:
            diffs.add(("node", spec["key"]))
            continue
        found[spec["key"]] = hits[0]
        if not by_label:
            diffs.add(("node", spec["key"]))           # found, but not under the figure's label
    for e in EXPECTED["edges"]:
        s, t, p = found.get(e["source"]), found.get(e["target"]), _iri(e["property"])
        if s is None or t is None or p is None or (s, p, t) not in rdf:
            diffs.add(("edge", (e["source"], e["property"], e["target"])))
    return diffs, found


def test_the_rdf_projection_gives_the_figure(produced):
    _g, rdf = produced
    diffs, found = _rdf_differences(rdf)
    assert diffs == _declared("rdf"), sorted(diffs ^ _declared("rdf"))
    # the measures: E54 with P2 (E55), P90 as a number, P91 (E58)
    for key in ("dim_length", "dim_width", "dim_thickness"):
        d = found[key]
        assert [o for o in rdf.objects(d, CRM.P90_has_value) if getattr(o, "datatype", None) == rdflib.XSD.double]
        unit = next(rdf.objects(d, CRM.P91_has_unit))
        assert (unit, rdflib.RDF.type, CRM.E58_Measurement_Unit) in rdf
    # the image is the E36 the figure draws, and the icon is an E18 as HC3
    assert (found["icon"], rdflib.RDF.type, CRM.E18_Physical_Thing) in rdf


def test_every_residual_says_why():
    for r in EXPECTED["residuals"]:
        assert r.get("reason") and len(r["reason"]) > 20, r
        assert r["where"] in ("graph+rdf", "rdf-label", "graph", "rdf"), r


# ── MICRO-PT81 (E.D., 19 Dec 2026) · the nature of the layer, an EM quale ────

NATURE = "https://w3id.org/extendedmatrix/vocab/layer-nature/pictorial"


def test_pt81_the_mapping_aligns_the_starc_positions_to_the_em_term():
    """The five positions of a painted icon (STARC terms, here) are aligned to
    the EM term pictorial of the quale layer_nature; the core lists none."""
    m = json.loads(MAPPING.read_text(encoding="utf-8"))
    col = m["records"][1]["column_mappings"]["LayerNature"]
    assert col["property_name"] == "layer_nature" and col["source_path"] == "DecorationPosition"
    terms = col["value_terms"]["terms"]
    assert set(terms) == {"Preparation - lower layer", "Preparation - upper layer",
                          "Pictorial - original layer", "Pictorial - inpaint layer", "Gilding"}
    assert {t["concept"] for t in terms.values()} == {NATURE}
    bole = m["records"][0]["column_mappings"]["#stratum_bole_nature"]
    assert bole["link"] is False and bole["value_terms"]["quale"] == "layer_nature"


def test_pt81_the_bole_is_pictorial_the_support_and_the_canvas_are_not(produced):
    g, _rdf = produced
    from s3dgraphy.pictorial import is_pictorial
    units = {n.name: n.node_id for n in g.nodes if n.node_type == "US"}
    assert is_pictorial(g, units["Red bole (preparation of the gilding)"])
    assert not is_pictorial(g, units["Wooden support (pine panel)"])
    assert not is_pictorial(g, units["Canvas"])
    # one bole, its nature a property beside its technique (no second stratum)
    assert sum(1 for n in g.nodes if n.name == "Red bole (preparation of the gilding)") == 1


# ── MICRO-PT82 (E.D., 19 Dec 2026) · the support and the canvas: «support» ───

SUPPORT = "https://w3id.org/extendedmatrix/vocab/layer-nature/support"


def _natures(g, unit_id):
    out = []
    for e in g.edges:
        if e.edge_type == "has_property" and e.edge_source == unit_id:
            p = g.find_node_by_id(e.edge_target)
            if getattr(p, "property_type", None) == "layer_nature":
                out.append(((p.data or {}).get("concept") or {}).get("concept"))
    return out


def test_pt82_the_support_and_the_canvas_carry_the_nature_support(produced):
    g, rdf = produced
    units = {n.name: n.node_id for n in g.nodes if n.node_type == "US"}
    for name in ("Wooden support (pine panel)", "Canvas"):
        assert _natures(g, units[name]) == [SUPPORT], name
        assert sum(1 for n in g.nodes if n.name == name) == 1   # the same stratum
    # in RDF the support has the term as its type (qualia 1.6.32)
    from s3dgraphy.pictorial import is_pictorial
    assert not is_pictorial(g, units["Canvas"])
    supports = set(rdf.subjects(CRM.P2_has_type, rdflib.URIRef(SUPPORT)))
    assert len(supports) >= 2
