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
    (row,) = prof["mappings"]
    assert row["kind"] == "pyarchinit" and (PKG / "data" / row["path"]).is_file()
    assert "Enzo Cocca" in prof["curators"][0]


def test_the_mapping_is_1_6_12_and_keeps_the_contract():
    from s3dgraphy.mappings import annotations, contract
    from s3dgraphy.mappings.authoring import validate_mapping
    m = _json(MAPPING)
    assert m["version"] == "1.6.12" and m["version_equivalences"] == {"1.7.0": "1.6.11"}
    assert contract.validate_file(str(MAPPING))["ok"]
    assert validate_mapping(m)["ok"] and annotations.check_notes(m) == []


def test_every_mapping_of_the_repository_is_of_the_1_6_series():
    for path in ROOT.glob("profiles/*/data/mappings/*.json"):
        assert _json(path)["version"].startswith("1.6."), path


def test_the_lists_are_cited_and_not_carried():
    try:
        import tomllib
    except ModuleNotFoundError:          # Python 3.10
        import tomli as tomllib
    env = tomllib.loads((PKG / "em-extension.toml").read_text(encoding="utf-8"))
    cited = [v["scheme"] for v in env["requires"]["vocabularies"]]
    assert cited and all(s.startswith("https://w3id.org/extendedmatrix/vocab/pyarchinit/us/")
                         for s in cited)
    assert not list(PKG.rglob("*.ttl"))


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
