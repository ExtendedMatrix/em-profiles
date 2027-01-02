"""MICRO-PYA1 (E.D., 29 Dec 2026): the community package «pyarchinit» — the
mapping of the SU sheets, its versions, its example, its place in s3Dgraphy."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "profiles" / "pyarchinit"
MAPPING = PKG / "data" / "mappings" / "pyarchinit_us_mapping.json"


def _json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def test_the_package_declares_the_mapping_as_a_database_one():
    prof = _json(PKG / "data" / "profile.json")
    assert prof["name"] == "pyarchinit" and prof["scope"] == "project"
    declared = {row["path"] for row in prof["mappings"]}
    assert all(row["kind"] == "pyarchinit" for row in prof["mappings"])
    assert declared == {f"mappings/{p.name}" for p in MAPPING.parent.glob("*.json")}
    assert "Enzo Cocca" in prof["curators"][0]


def test_the_mapping_is_1_6_18_and_keeps_the_contract():
    from s3dgraphy.mappings import annotations, contract
    from s3dgraphy.mappings.authoring import validate_mapping
    m = _json(MAPPING)
    assert m["version"] == "1.6.18" and m["version_equivalences"] == {"1.7.0": "1.6.11"}
    assert contract.validate_file(str(MAPPING))["ok"]
    assert validate_mapping(m)["ok"] and annotations.check_notes(m) == []


def test_every_mapping_of_the_repository_is_of_the_1_6_series():
    for path in ROOT.glob("profiles/*/data/mappings/*.json"):
        assert _json(path)["version"].startswith("1.6."), path


def _envelope():
    try:
        import tomllib
    except ModuleNotFoundError:          # Python 3.10
        import tomli as tomllib
    return tomllib.loads((PKG / "em-extension.toml").read_text(encoding="utf-8"))


def test_the_lists_are_inside_with_their_licence_and_attribution():
    """E.D., 29 Dec 2026 (MICRO-PYA8): the GPL lets a vocabulary travel."""
    import hashlib
    env = _envelope()
    assert "vocabularies" not in env["requires"]
    carried = env["data"]["vocabularies"]
    assert len(carried) == 8
    for v in carried:
        blob = (PKG / "data" / v["path"]).read_bytes()
        assert v["digest"] == "sha256:" + hashlib.sha256(blob).hexdigest()
        assert v["tier"] == "B" and v["license"] == "SPDX:GPL-2.0-or-later"
        assert "Enzo Cocca" in v["attribution"] and "fetch" not in v
    assert "Version 2, June 1991" in (PKG / "data/vocab/GPL-2.0.txt").read_text(encoding="utf-8")


def test_every_list_a_column_names_is_in_a_module_of_the_package():
    from s3dgraphy.vocabularies import scheme_versions
    inside = set()
    for v in _envelope()["data"]["vocabularies"]:
        inside |= set(scheme_versions((PKG / "data" / v["path"]).read_bytes(), "ttl"))
    named = {c["source_list"]["scheme"] for p in PKG.glob("data/mappings/*.json")
             for c in _json(p)["column_mappings"].values()
             if (c.get("source_list") or {}).get("scheme")}
    assert named and named <= inside, sorted(named - inside)


def test_the_older_components_are_read_when_the_new_ones_are_empty():
    cols = _json(MAPPING)["column_mappings"]
    assert cols["componenti_organici"]["when_empty"] == ["organici"]
    assert cols["componenti_inorganici"]["when_empty"] == ["inorganici"]
    assert cols["colore"]["source_list"]["scheme"].startswith(
        "https://w3id.org/extendedmatrix/vocab/pyarchinit/")


def test_the_example_has_no_undeclared_data():
    from s3dgraphy.undeclared import undeclared_in_document
    doc = _json(PKG / "data" / "examples" / "scavo-archeologico.em.json")
    assert undeclared_in_document(doc) == []


def test_installed_it_is_the_mapping_the_registry_opens(tmp_path, monkeypatch):
    monkeypatch.setenv("S3DGRAPHY_PROFILES_DIR", str(tmp_path / "profiles"))
    from s3dgraphy.mappings import mapping_registry
    from s3dgraphy.profiles.store import install
    before = mapping_registry.find_mapping_file("pyarchinit_us_mapping", "pyarchinit")
    assert "s3dgraphy" in before and str(tmp_path) not in before
    install(str(PKG))
    found = mapping_registry.find_mapping_file("pyarchinit_us_mapping", "pyarchinit")
    assert str(tmp_path) in found and _json(found) == _json(MAPPING)


# ── MICRO-PYA2 (E.D., 29 Dec 2026): the other tables ─────────────────────────

OTHERS = sorted(p for p in MAPPING.parent.glob("*.json") if p != MAPPING)
DRAFTS = sorted((PKG / "data" / "drafts").glob("*.json"))


def test_the_other_tables_keep_the_contract():
    from s3dgraphy.mappings import annotations, contract
    from s3dgraphy.mappings.authoring import validate_mapping
    assert len(OTHERS) == 13 and len(DRAFTS) == 8
    for path in OTHERS + DRAFTS:
        m = _json(path)
        assert contract.validate_file(str(path))["ok"], path.name
        assert validate_mapping(m)["ok"] and annotations.check_notes(m) == [], path.name
        assert m["version"].startswith("1.6."), path.name
        assert m["table_settings"]["reader"] == "records", path.name


def test_every_column_has_the_note_of_enzo_and_a_state():
    for path in OTHERS + DRAFTS:
        m = _json(path)
        assert not set(m["column_mappings"]) & set(m["excluded_columns"]), path.name
        for name, col in {**m["column_mappings"], **m["excluded_columns"]}.items():
            said = any("E. Cocca, 2026" in n["text"] for n in col["notes"])
            assert said or "constant" in col, (path.name, name)      # a stated value


def test_a_draft_is_open_and_is_not_offered():
    declared = json.dumps(_json(PKG / "data" / "profile.json")["mappings"])
    for path in DRAFTS:
        m = _json(path)
        assert "DRAFT" in m["description"] and path.name not in declared
        for name, col in m["column_mappings"].items():
            assert name in ("sito", "area") or any(
                n["status"] in ("uncertain", "to_validate") for n in col["notes"]), (path.name, name)


def test_no_personal_data_leaves_the_database():
    m = _json(MAPPING.parent / "pyarchinit_personale_mapping.json")
    assert set(m["column_mappings"]) == {"sito", "nome", "cognome", "entity_uuid"}
    m = _json(MAPPING.parent / "pyarchinit_presenze_mapping.json")
    assert "Malattia" in m["column_mappings"]["tipo_giornata"]["required"]["except"]
    assert "costo_giornata" in m["excluded_columns"]


def test_a_link_names_a_mapping_of_this_package():
    decided = {p.stem: p for p in MAPPING.parent.glob("*.json")}
    drafts = {p.stem: p for p in DRAFTS}
    for path in OTHERS + DRAFTS:
        for name, col in _json(path)["column_mappings"].items():
            link = col.get("row_link")
            if link:
                # a decided table never waits for a draft
                names = {**decided, **drafts} if path in DRAFTS else decided
                assert link["mapping"] in names, (path.name, name)
                target = _json(names[link["mapping"]])
                assert target["table_settings"]["table_name"] == link["table"], (path.name, name)


# ── MICRO-PYA6 (E.D., 29 Dec 2026): the answers on the tables ────────────────

def _cols(name, folder="mappings"):
    return _json(PKG / "data" / folder / f"pyarchinit_{name}_mapping.json")["column_mappings"]


def test_the_rim_is_not_the_find():
    finds = _cols("inventario_materiali")
    assert finds["diametro_orlo"]["property_name"] == "rim_diameter"
    assert finds["misurazioni"]["measures"]["qualia"]["Diametro"] == "diameter"
    assert _cols("pottery", "drafts")["diametro_rim"]["property_name"] == "rim_diameter"


def test_a_count_says_what_which_part_and_how_many():
    for cols, names in ((_cols("tma_ripetibili"), ("macc", "macl", "macd", "macq")),
                        (_cols("pottery_conteggi", "drafts"), ("material", "ware", "specific_form", "qty"))):
        what, kind, part, number = (cols[n] for n in names)
        assert [c["property_element"] for c in (what, kind, part)] == ["find_class", "concept", "find_part"]
        assert number["property_part"] == "value"
        keys = {t["concept"].rsplit("/", 1)[1] for t in part["value_terms"]["terms"].values()}
        assert keys == {"rim", "base", "body", "handle"}
    # E.D.'s own question: «quanti orli di ceramica comune»
    assert "Ceramica comune" in _cols("tma_ripetibili")["macl"]["value_terms"]["terms"]


def test_a_proposal_is_signed_and_a_question_is_asked_to_the_curator():
    said = {}
    for path in [MAPPING] + OTHERS + DRAFTS:
        m = _json(path)
        for name, col in {**m["column_mappings"], **m["excluded_columns"]}.items():
            for n in col["notes"]:
                if "MICRO-PYA6" in n["text"]:
                    said.setdefault(n["status"], []).append((path.stem, name))
                    if n["status"] == "to_validate":
                        assert n["author"] == "Emanuel Demetrescu", (path.stem, name)
                    if n["status"] == "uncertain":
                        assert "question for E. Cocca" in n["text"] and "?" in n["text"]
    asked = {name for _path, name in said["uncertain"]}
    assert {"criterio_schedatura", "tipo", "nr_campione", "campioni", "id_number"} <= asked


def test_the_curator_s_answers_stand_beside_their_questions():
    finds = _json(MAPPING.with_name("pyarchinit_inventario_materiali_mapping.json"))
    assert finds["column_mappings"]["tipo"]["property_name"] == "type"
    assert "criterio_schedatura" in finds["excluded_columns"]
    for path in [MAPPING] + OTHERS + DRAFTS:
        m = _json(path)
        for name, col in {**m["column_mappings"], **m["excluded_columns"]}.items():
            if name in ("criterio_schedatura", "tipo", "nr_campione", "campioni", "id_number", "qty") \
                    and any("question for E. Cocca" in n["text"] for n in col["notes"]):
                assert any(n["text"].startswith("Answer of the curator") and n["author"] == "Enzo Cocca"
                           for n in col["notes"]), (path.name, name)


def test_a_grave_is_linked_to_the_remains_of_its_individual():
    link = _cols("tomba", "drafts")["nr_individuo"]["row_link"]
    assert (link["mapping"], link["target_column"]) == ("pyarchinit_individui_mapping", "nr_individuo")
    assert link["match"] == {"sito": "sito"}


def test_the_drafts_follow_the_decisions():
    assert _cols("fauna", "drafts")["id_fauna"]["node_type"] == "FindsBagNode"
    assert _cols("tomba", "drafts")["rito"]["cidoc"] == "crm:E7_Activity"
    assert _cols("individui", "drafts")["nr_individuo"]["cidoc"] == "crm:E20_Biological_Object"
    person = _cols("individui_persone", "drafts")
    assert person["nr_individuo"]["cidoc"] == "crm:E21_Person" and {"sesso", "classi_eta"} <= set(person)


# ── MICRO-PYA12/13 (E.D., 2 Jan 2027): the components of a wall ──────────────

def test_the_bricks_the_stone_and_the_binder_are_components_of_the_wall():
    m = _json(MAPPING)
    groups = {s["name"]: s for s in m["sub_units"]}
    assert set(groups) == {"laterizi", "pietra", "legante"}
    for s in groups.values():
        assert (s["node_type"], s["edge_type"], s["when_unit_type"]) == ("serCOMP", "is_part_of", ["USM"])
        for name, col in s["column_mappings"].items():
            assert name not in m["column_mappings"] and name not in m["excluded_columns"], name
            assert any("E. Cocca, 2026" in n["text"] for n in col["notes"]), name
    assert groups["legante"]["column_mappings"]["spessore_usm"]["property_name"] == "thickness"


def test_the_measures_of_the_wall_and_the_office():
    cols = _cols("us")
    assert cols["altezza_max"]["property_name"] == "Thickness"
    assert cols["lunghezza_usm"]["when_unit_type"] == cols["altezza_usm"]["when_unit_type"] == ["USM"]
    assert cols["soprintendenza"]["link_from_act"] == "excavation"
