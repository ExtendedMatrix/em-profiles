"""Which mapping of the package an XML is, and its import into the open graph.

A mapping of this package is a PACKAGE of records (s3Dgraphy's mapping grammar,
MICRO-PT55): each record names its ``record_path`` in the XML. A file is
recognised by how many of a mapping's records it holds — measured, not guessed
from the file name: ``/STARC_collection/Object`` is STARC CS03,
``/root/Object/…/Decoration`` is Derynia's Object1.xml, ``/root/Examination``
its Examinations.xml.

The import is ``s3dgraphy.api.mapping_apply`` inside one ``em.write``: one act
in the Log, one undo step, refused whole by the seam if the language refuses
it. Nothing here writes a node by hand.
"""
from __future__ import annotations

import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional

from s3dgraphy.em import EmError

PACKAGE = "starc"


class Said(EmError):
    """A refusal with its words in EN and IT."""

    def __init__(self, en: str, it: str):
        super().__init__({"en": en, "it": it})


# ── where the mappings are ──────────────────────────────────────────────────

def mappings_dir(root: Optional[Any] = None) -> Optional[Path]:
    """The package's ``mappings/``: the data root the host gave (``ctx.package``),
    else the installed package, else the source tree beside this code (a
    development checkout of em-profiles)."""
    candidates: List[Path] = []
    if root:
        candidates.append(Path(str(root)) / "mappings")
    try:
        from s3dgraphy.profiles.store import find
        prof = find(PACKAGE)
        if prof is not None and prof.root:
            candidates.append(Path(str(prof.root)) / "mappings")
    except Exception:  # noqa: BLE001 — no store: the other places
        pass
    candidates.append(Path(__file__).resolve().parents[2] / "data" / "mappings")
    for c in candidates:
        if c.is_dir() and any(c.glob("*.json")):
            return c
    return None


def mappings(root: Optional[Any] = None) -> Dict[str, Dict[str, Any]]:
    """``{name: mapping}`` — every mapping the package carries."""
    d = mappings_dir(root)
    if d is None:
        raise Said("the «starc» package's mappings are not installed",
                   "le mappature del pacchetto «starc» non sono installate")
    out: Dict[str, Dict[str, Any]] = {}
    for f in sorted(d.glob("*.json")):
        try:
            m = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(m, dict) and m.get("records"):
            out[f.stem] = m
    return out


def listing(root: Optional[Any] = None) -> List[Dict[str, Any]]:
    """The mappings, for a console or a list: name, description, records."""
    return [{"name": n, "description": m.get("description", ""), "version": m.get("version"),
             "records": [r.get("record_path") for r in m.get("records") or []]}
            for n, m in mappings(root).items()]


# ── which mapping a file is ─────────────────────────────────────────────────

def _local(tag: str) -> str:
    return tag.split("}", 1)[-1]


def _paths(root: ET.Element) -> Dict[str, int]:
    """``{absolute element path: count}`` of a parsed XML."""
    out: Dict[str, int] = {}

    def walk(e: ET.Element, prefix: str) -> None:
        here = f"{prefix}/{_local(e.tag)}"
        out[here] = out.get(here, 0) + 1
        for child in e:
            walk(child, here)

    walk(root, "")
    return out


def recognise(path: str, root: Optional[Any] = None) -> List[Dict[str, Any]]:
    """The mappings this XML fits, best first: ``[{name, matched, of, records}]``
    — ``matched`` of ``of`` record paths hold at least one element; only the
    mappings whose FIRST record (the main one) is in the file."""
    try:
        tree = ET.parse(path)
    except (ET.ParseError, OSError) as exc:
        raise Said(f"{os.path.basename(path)}: not a readable XML ({exc})",
                   f"{os.path.basename(path)}: non è un XML leggibile ({exc})") from exc
    present = _paths(tree.getroot())
    found = []
    for name, m in mappings(root).items():
        recs = [str(r.get("record_path") or "").rstrip("/") for r in m.get("records") or []]
        hits = {p: present.get(p, 0) for p in recs}
        if not recs or not hits.get(recs[0]):
            continue
        found.append({"name": name, "matched": sum(1 for v in hits.values() if v), "of": len(recs),
                      "records": hits, "description": m.get("description", "")})
    found.sort(key=lambda f: (-f["matched"] / f["of"], -f["matched"], f["name"]))
    return found


def describe(slots: Dict[str, Any], root: Optional[Any] = None) -> List[Dict[str, Any]]:
    """The panel's value: which mapping the file is, and what it will read."""
    W = lambda en, it: {"en": en, "it": it}  # noqa: E731
    path = str(slots.get("path") or "").strip()
    if not path:
        return [{"label": W("File", "File"),
                 "value": W("none yet: «Porta dentro…» an XML, or write its path above",
                            "ancora nessuno: «Porta dentro…» un XML, o scrivine il percorso sopra")}]
    if not os.path.isfile(path):
        return [{"label": W("File", "File"), "value": W(f"{path}: not found", f"{path}: non trovato")}]
    hits = recognise(path, root)
    if not hits:
        return [{"label": W("Mapping", "Mappatura"),
                 "value": W("no mapping of the package fits this XML",
                            "nessuna mappatura del pacchetto corrisponde a questo XML")}]
    best = hits[0]
    recs = ", ".join(f"{p.rsplit('/', 1)[-1]} ×{n}" for p, n in best["records"].items() if n)
    return [{"label": W("Mapping", "Mappatura"), "value": W(best["name"], best["name"])},
            {"label": W("Records", "Record"), "value": W(recs, recs)},
            {"label": W("What it is", "Che cos'è"), "value": W(best["description"], best["description"])}]


# ── the import ──────────────────────────────────────────────────────────────

def _needs(mapping: Dict[str, Any]) -> Optional[str]:
    """The mapping grammar this mapping was stamped with, when the library
    reads an older one (``repeated`` needs 1.3): the words to say, or None."""
    try:
        from s3dgraphy.mappings.authoring import SCHEMA_VERSION
    except ImportError:
        return None
    want = str(((mapping.get("_validated_against") or {}).get("schema_version")) or "")

    def key(v: str):
        return tuple(int(x) for x in v.split(".") if x.isdigit())
    if want and key(want) > key(str(SCHEMA_VERSION)):
        return want
    return None


def import_file(path: str, mapping: Optional[str] = None, *, root: Optional[Any] = None,
                lang: str = "en") -> Dict[str, Any]:
    """Import one XML with a mapping of the package (named, else recognised)
    into the open graph, as ONE act. Returns what s3Dgraphy's import says
    (records, nodes and edges added, warnings) and the act's message."""
    from s3dgraphy import api, em
    if not path or not os.path.isfile(str(path)):
        raise Said(f"{path}: not found", f"{path}: non trovato")
    available = mappings(root)
    if not mapping:
        hits = recognise(str(path), root)
        if not hits:
            raise Said(f"{os.path.basename(path)}: no mapping of the «starc» package fits it",
                       f"{os.path.basename(path)}: nessuna mappatura del pacchetto «starc» gli corrisponde")
        mapping = hits[0]["name"]
    if mapping not in available:
        raise Said(f"{mapping}: not a mapping of the «starc» package ({', '.join(available)})",
                   f"{mapping}: non è una mappatura del pacchetto «starc» ({', '.join(available)})")
    m = available[mapping]
    want = _needs(m)
    if want:
        raise Said(f"{mapping} needs s3Dgraphy's mapping grammar {want}: update s3Dgraphy",
                   f"{mapping} richiede la grammatica del mapping {want} di s3Dgraphy: aggiorna s3Dgraphy")
    it = str(lang or "").startswith("it")
    name = os.path.basename(str(path))
    title = f"Importazione di {name} ({mapping})" if it else f"Import of {name} ({mapping})"
    report: Dict[str, Any] = {}
    with em.write(title) as tx:
        report = api.mapping_apply(m, str(path), graph=tx.graph, mode="bake",
                                   injector=f"extension:{PACKAGE}")
        report.pop("graph", None)
        if not report.get("ok"):
            raise Said(f"{name}: the import failed — {'; '.join(map(str, report.get('errors') or []))}",
                       f"{name}: l'importazione non è riuscita — {'; '.join(map(str, report.get('errors') or []))}")
    wr = tx.result
    return {"mapping": mapping, "file": str(path), "records": report.get("records"),
            "links_added": report.get("links_added"), "nodes_added": report.get("nodes_added"),
            "edges_added": report.get("edges_added"), "warnings": report.get("warnings") or [],
            "written": bool(wr and wr.applied), "message": wr.message if wr is not None else ""}


def _lang() -> str:
    try:
        from s3dgraphy import em
        return (em.host.current().language() or "en")[:2]
    except Exception:  # noqa: BLE001 — no host: English
        return "en"


def command(slots: Dict[str, Any], root: Optional[Any] = None) -> Dict[str, Any]:
    """``starc.import``: the slots as the panel fills them (path, mapping)."""
    choice = str(slots.get("mapping") or "").strip() or None
    return import_file(str(slots.get("path") or ""), choice, root=root, lang=_lang())


def read(slots: Dict[str, Any], root: Optional[Any] = None) -> Dict[str, Any]:
    """``starc.read``: the reader of «Porta dentro…» — the file, recognised, imported."""
    path = slots.get("path") or slots.get("file")
    if not path:
        raise Said("which file? (the slot path)", "quale file? (lo slot path)")
    return import_file(str(path), None, root=root, lang=_lang())
