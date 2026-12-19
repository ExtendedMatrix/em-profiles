"""The «starc» package (MICRO-PT67, 18 Dec 2026): The Cyprus Institute's XML records.

The package is DATA first — nine import mappings (STARC CS03, eight Derynia
files), three vocabularies — and a small plugin: the reader of «Porta dentro…»
that recognises which mapping an XML is and imports it into the open graph as
one act, and the panel around it. These tests run on two synthetic XMLs in the
shape of STARC and of Derynia's Object1.xml (tests/fixtures/starc), never on
the partner's files.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("s3dgraphy.em.plugins")

REPO = Path(__file__).resolve().parents[1]
PKG = REPO / "profiles" / "starc"
MAPS = PKG / "data" / "mappings"
FIX = Path(__file__).resolve().parent / "fixtures" / "starc"
CODE = PKG / "code"


def _importer():
    """The plugin's importer under a name of the test's own: importing it as
    ``starc`` would shadow the plugin the session loads (plugin_shadow)."""
    import importlib.util
    name = "_starc_test_importer"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, CODE / "starc" / "importer.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]

AUTHOR = "https://orcid.org/0000-0002-0000-0001"


def _maps():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(MAPS.glob("*.json"))}


def test_the_package_is_valid_as_the_index_will_list_it():
    from s3dgraphy.extensions.validate import validate_archive
    r = validate_archive(PKG)
    assert not [p for p in r.problems if p.level == "error"], [str(p) for p in r.problems]


def test_the_profile_names_every_mapping_it_carries():
    prof = json.loads((PKG / "data" / "profile.json").read_text(encoding="utf-8"))
    named = sorted(Path(m["path"]).stem for m in prof["mappings"])
    assert named == sorted(_maps()) and len(named) == 9
    assert all(m["kind"] == "generic" for m in prof["mappings"])


@pytest.mark.parametrize("name", sorted(p.stem for p in MAPS.glob("*.json")))
def test_every_mapping_holds_the_contract_and_says_its_doubts(name):
    from s3dgraphy import api
    from s3dgraphy.mappings.annotations import check_notes, entries, notes_of
    from s3dgraphy.mappings.contract import validate_file
    m = _maps()[name]
    assert api.mapping_validate(m)["ok"], api.mapping_validate(m)["errors"]
    verdict = validate_file(str(MAPS / f"{name}.json"))
    assert verdict["ok"], verdict
    assert check_notes(m) == []
    # every column of every record carries a note (its state on the desk)
    cols = [(w, e) for w, c, e in entries(m) if ".column_mappings." in w]
    assert cols and all(notes_of(e) for _w, e in cols), [w for w, e in cols if not notes_of(e)]
    assert m["_validated_against"]["schema_version"] >= "1.5"


def test_the_decorations_of_derynia_are_e25_not_e26():
    m = _maps()["derynia_object"]
    dec = next(r for r in m["records"] if r["key"] == "decoration")
    col = dec["column_mappings"]["DecorationPosition"]
    assert col["cidoc"] == "crm:E25_Human-Made_Feature"
    assert any("E26" in n["text"] and n["status"] == "to_validate" for n in col["notes"])
    # the strata are US by value (PT72, decision 2); the gilding is a stratum
    # too since MICRO-PT77 (E.D., 19 Dec 2026: «doratura … come US dell'HC3»)
    assert set(col["class_by_value"].values()) == {"US"}
    assert col["class_by_value"]["Gilding"] == "US"


def test_a_file_is_recognised_by_its_records():
    importer = _importer()
    assert importer.recognise(str(FIX / "starc_min.xml"), root=PKG / "data")[0]["name"] == "starc_cs03"
    best = importer.recognise(str(FIX / "derynia_min.xml"), root=PKG / "data")[0]
    assert best["name"] == "derynia_object"
    assert importer.recognise(str(FIX / "derynia_min.xml"), root=PKG / "data")[0]["matched"] >= 2


@pytest.fixture
def session(tmp_path, monkeypatch):
    """A clean machine, the package as the development folder, a graph on a ScriptHost."""
    for var, sub in (("S3DGRAPHY_EXTENSIONS_DIR", "extensions"), ("S3DGRAPHY_PROFILES_DIR", "profiles"),
                     ("S3DGRAPHY_PLUGINS_DIR", "plugins"), ("S3DGRAPHY_PLUGINS_DATA_DIR", "plugins-data"),
                     ("S3DGRAPHY_AUTHORITIES_DIR", "authorities")):
        monkeypatch.setenv(var, str(tmp_path / "machine" / sub))
    monkeypatch.setenv("S3DGRAPHY_PLUGINS_DEV_DIR", str(PKG))
    from s3dgraphy.em import host as H
    from s3dgraphy.em import plugins as PL
    from s3dgraphy.graph import Graph
    PL.reset()
    got = [p for p in PL.sync("emstudio", dev=True) if p.id == "starc"]
    assert got and got[0].state == "loaded", got and got[0].problems
    host = H.ScriptHost(Graph(graph_id="cyi"), author=AUTHOR)
    previous = H.install(host)

    def run(command, **slots):
        res = PL.invoke("starc", command, slots, author=AUTHOR)
        if not res.ok:
            raise AssertionError(res.data.get("messages") or res.message)
        return res.data.get("value")
    run.host = host
    try:
        yield run
    finally:
        PL.reset()
        H.uninstall()
        if previous is not None and not isinstance(previous, H.ScriptHost):
            H.install(previous)


def _concepts(graph):
    """The IRIs of the terms the PropertyNodes carry (data.concept, PT66)."""
    out = set()
    for n in graph.nodes:
        c = (getattr(n, "data", None) or {}).get("concept")
        if c:
            out.add(c.get("concept") if isinstance(c, dict) else c)
    return out


def _types(graph):
    return [getattr(n, "node_type", "") for n in graph.nodes]


def test_starc_is_imported_with_one_gesture(session):
    res = session("starc.read", path=str(FIX / "starc_min.xml"))
    assert res["mapping"] == "starc_cs03" and res["written"], res
    g = session.host.graph()
    names = {n.name for n in g.nodes}
    assert {"Test church", "Test collection", "stone", "wood"} <= names
    assert "heritage_entity" in _types(g)
    # the material «stone» carries its Getty AAT term (PT66) on a PropertyNode
    concepts = _concepts(g)
    assert any("aat" in str(c) for c in concepts), concepts


def test_derynia_reads_the_repeated_siblings_and_the_e25(session):
    res = session("starc.import", path=str(FIX / "derynia_min.xml"), mapping="derynia_object")
    assert res["written"], res
    g = session.host.graph()
    mats = sorted(n.name for n in g.nodes if getattr(n, "node_type", "") == "crm:E57_Material")
    assert mats == ["Lead white", "Red ochre"]
    conds = sorted(n.name for n in g.nodes if getattr(n, "node_type", "") == "crm:E3_Condition_State")
    assert conds == ["Craqueleurs", "Yellowish varnish aging"]
    # a stratum of the icon is a US of the object (PT72, decision 2), not a UL
    dec = next(n for n in g.nodes if n.name == "Pictorial - original layer")
    assert dec.node_type == "US"
    # the icon: ONE HC3 Tangible Heritage Entity, as ECHOES D7.1 Fig. 11 draws it
    # (MICRO-PT75; PT72's Special Find beside an HC1 is gone)
    obj = [n for n in g.nodes if n.name == "Test icon"]
    assert [n.node_type for n in obj] == ["hdto:HC3_Tangible_Heritage_Entity"], [n.node_type for n in obj]
    # the stratum is a part of the HC3
    assert any(e.edge_type == "crm:P46i_forms_part_of" and e.edge_source == dec.node_id
               and e.edge_target == obj[0].node_id for e in g.edges)
    # the materials on the package's vocabulary (value_terms → data.concept)
    concepts = _concepts(g)
    assert "https://w3id.org/extendedmatrix/profile/starc/vocab/materials/lead-white" in concepts
    assert "https://w3id.org/extendedmatrix/profile/starc/vocab/condition/craqueleurs" in concepts


def test_the_panel_says_what_the_file_is(session):
    out = session("starc.recognise", path=str(FIX / "derynia_min.xml"))
    assert out[0]["value"]["en"] == "derynia_object"


def test_a_file_no_mapping_fits_is_refused_in_both_languages(session, tmp_path):
    other = tmp_path / "other.xml"
    other.write_text("<root><Nothing/></root>", encoding="utf-8")
    from s3dgraphy.em import plugins as PL
    res = PL.invoke("starc", "starc.read", {"path": str(other)}, author=AUTHOR)
    assert not res.ok
    msgs = res.data["messages"]
    assert msgs["en"] and msgs["it"] and msgs["en"] != msgs["it"]


def test_bring_in_takes_an_xml_straight_away(session):
    """«Bring in…» with an XML: starc.read ACCEPTS it (read in one gesture),
    with no panel in between — the panel stays for choosing by hand."""
    from s3dgraphy.em import plugins as PL
    readers = [c for c in PL.readers_for(str(FIX / "starc_min.xml"), False) if c.plugin == "starc"]
    assert [c.id for c in readers] == ["starc.read"]
    assert readers[0].panel == ""


def test_the_stratigraphy_of_the_icon_is_a_matrix():
    """MICRO-PT77 · the stratigraphy of the icon (proposal, to discuss with
    CyI): the support, the canvas, the bole and the losses stated by the
    mapping, the five strata of the record, the two epochs with dates, the
    documents of the analyses — on the synthetic record with decorations."""
    from s3dgraphy import api
    from s3dgraphy.graph import Graph
    m = _maps()["derynia_object"]
    g = Graph(graph_id="icon")
    r = api.mapping_apply(m, str(FIX / "derynia_min.xml"), graph=g, mode="bake")
    assert r["ok"], r["errors"]
    by_id = {n.node_id: n for n in g.nodes}
    named = {n.name: n for n in g.nodes}
    edges = {(by_id[e.edge_source].name, e.edge_type, by_id[e.edge_target].name) for e in g.edges}
    for name in ("Wooden support (pine panel)", "Canvas", "Red bole (preparation of the gilding)"):
        assert named[name].node_type == "US"
    assert named["Losses of the original paint"].node_type == "USN"
    paint = named["Painting of the icon (16th–17th century)"]
    assert paint.node_type == "EpochNode" and (paint.start_time, paint.end_time) == (1500, 1699)
    assert ("Canvas", "overlies", "Wooden support (pine panel)") in edges
    assert ("Wooden support (pine panel)", "has_first_epoch", paint.name) in edges
    # the epochs are linked by the value relations, not to the object
    assert not any(t == paint.name and s.startswith("Icon") for s, _e, t in edges)
    # every relation of the proposal says whether the data carry it
    dec = next(x for x in m["records"] if x["key"] == "decoration")
    assert all(n["status"] in ("certain", "to_validate")
               for rel in dec["value_relations"] for n in rel["notes"])
    assert not [w for w in r.get("warnings", []) if "value relation" in w and "Gilding" not in w
                and "Pictorial" not in w and "Preparation" not in w]
