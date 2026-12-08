# -*- coding: utf-8 -*-
"""quote.boreholes — the boreholes of the Metro C tables (Amba Aradam, 2011)
into the graph (GPL-3.0-or-later).

Moved from ``s3dgraphy.paleosurface`` (MICRO-PT9, PT12, PT13) by MICRO-PT17:
the ACRONYMS of those tables (:data:`KNOWN_CATEGORIES`, a habit of a
community, not EM's grammar — their concepts are the profile's vocabulary
``vocab/categorie-metro-c.ttl``), the guess of their columns
(``X_MAX`` / ``N_X_MX``…), the CENTROID of a buffer polygon (where the hole
is: a geometric computation, :func:`quote_core.centroid`) and the import that
writes, through s3Dgraphy's grammar, documents, extractors with their point
regions, USD with their heights, the stratigraphy inside the core and the
campaigns. The generic way is s3Dgraphy's mapped import ``spot_heights``
(MICRO-PT16) with the profile's mappings; this is the dialog of PT9–PT13,
kept for EMStudio's «Importa sondaggi…».

MICRO-PT17 [scelta]: the import writes ``natural`` (GEO) in the reading's
``spot_height`` — the flag s3Dgraphy's :func:`core_stratigraphy` reads —
instead of s3Dgraphy reading the Metro C acronyms.
"""
from __future__ import annotations

import csv
import math
from typing import Any, Dict, List, Optional, Sequence

from quote_core.geometry import centroid as _centroid
from s3dgraphy import readings as R
from s3dgraphy.paleosurface import BOREHOLE_KEY, COLLAR_KEY, SPOT_KEY, core_stratigraphy, write_campaigns


def _node(graph: Any, nid: str) -> Any:
    return graph.find_node_by_id(nid)


def _type_of(node: Any) -> str:
    return str(getattr(node, "node_type", "") or type(node).__name__)


#: the categories of the Metro C tables (Amba Aradam, 2011), confirmed by E.D.
#: on 8 Dec 2026: the LABEL written on import and the EPOCH proposed in the
#: dialog (``epoch_words`` matched against the names of the graph's epochs; the
#: person confirms). An acronym not here is kept as it is.
KNOWN_CATEGORIES: Dict[str, Dict[str, Any]] = {
    "MOD": {"label": {"en": "modern", "it": "moderno"}, "epoch_words": ("modern", "moderno", "moderna")},
    "AL_M": {"label": {"en": "medieval alluvial", "it": "alluvionale medievale"},
             "epoch_words": ("medieval", "medievale", "medioevo")},
    "AL_A": {"label": {"en": "ancient alluvial", "it": "alluvionale antico"},
             "epoch_words": ("ancient", "antico", "antica", "roman", "romano", "romana")},
    "TA": {"label": {"en": "late antique", "it": "tardoantico"},
           "epoch_words": ("late antique", "late antiquity", "tardoantico", "tardoantica", "tardo antico")},
    "ATT": {"label": {"en": "present ground (collar)", "it": "piano attuale (boccaforo)"},
            "epoch_words": ("present", "attuale", "contemporary", "contemporaneo", "contemporanea",
                            "modern", "moderno", "moderna"), "present": True},
    "GEO": {"label": {"en": "geological (not anthropic)", "it": "geologico (non antropico)"}, "natural": True,
            "epoch_words": ("not anthropic", "non antropico", "non antropica", "natural", "naturale",
                            "geologic", "geologico")},
    "ST_I": {"label": {"en": "imperial structures", "it": "strutture imperiali"},
             "epoch_words": ("imperial", "imperiale", "ancient", "antico", "antica", "roman", "romano", "romana")},
    "S_A1": {"label": {"en": "ancient structures, phase 1", "it": "strutture antiche, fase 1"},
             "epoch_words": ("imperial", "imperiale", "ancient", "antico", "antica", "roman", "romano", "romana")},
    "S_A2": {"label": {"en": "ancient structures, phase 2", "it": "strutture antiche, fase 2"},
             "epoch_words": ("imperial", "imperiale", "ancient", "antico", "antica", "roman", "romano", "romana")},
    "S_A5": {"label": {"en": "ancient structures, phase 5", "it": "strutture antiche, fase 5"},
             "epoch_words": ("imperial", "imperiale", "ancient", "antico", "antica", "roman", "romano", "romana")},
    "S_MD1": {"label": {"en": "medieval structures, phase 1", "it": "strutture medievali, fase 1"},
              "epoch_words": ("medieval", "medievale", "medioevo")},
}
KNOWN_CATEGORIES_SOURCE = "E.D., 8 Dec 2026 (Metro C, Amba Aradam, 2011 tables)"

#: the category of the present ground read on the collar (MICRO-PT13)
PRESENT_CATEGORY = "ATT"


def read_table(path: str, *, encoding: Optional[str] = None) -> Dict[str, Any]:
    """A table of boreholes: CSV (any of , ; tab), DBF, or a shapefile (its
    attributes, and its geometry: a point, or the CENTROID of a polygon — the
    small buffers around the holes of the Metro C tables).
    ``{fields, rows: [{…, _x, _y}], has_geometry}``."""
    low = path.lower()
    if low.endswith(".shp"):
        from s3dgraphy.gis.shapefile import read_shapefile  # noqa: PLC0415
        shp = read_shapefile(path)
        rows = []
        for f in shp["features"]:
            r = dict(f.get("attributes") or {})
            c = _centroid(f.get("coords"))
            if c:
                r["_x"], r["_y"] = c
            rows.append(r)
        fields = [f["name"] if isinstance(f, dict) else str(f) for f in shp.get("fields") or []] or (list(rows[0]) if rows else [])
        return {"fields": [f for f in fields if not f.startswith("_")], "rows": rows, "has_geometry": True}
    if low.endswith(".dbf"):
        from s3dgraphy.gis.shapefile import _read_dbf  # noqa: PLC0415
        rows = _read_dbf(path, encoding or "latin-1")
        return {"fields": list(rows[0]) if rows else [], "rows": rows, "has_geometry": False}
    with open(path, "r", encoding=encoding or "utf-8-sig", newline="") as fh:
        text = fh.read()
    dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t")
    rd = csv.DictReader(text.splitlines(), dialect=dialect)
    rows = []
    for r in rd:
        rows.append({k: _num(v) for k, v in r.items()})
    return {"fields": list(rd.fieldnames or []), "rows": rows, "has_geometry": False}


def _num(v: Any) -> Any:
    if isinstance(v, str):
        s = v.strip().replace(",", ".") if v.count(",") == 1 and "." not in v else v.strip()
        try:
            return float(s)
        except ValueError:
            return v
    return v



def guess_categories(fields: Sequence[str], *, rows: Optional[Sequence[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """The categories a table seems to hold, for the dialog to OFFER (the
    person maps them): a value field ``X`` / ``X_MAX`` / ``X_MX`` (and its
    ``X_MIN`` / ``X_MN``) with a type field ``N_X…``. A numeric field with no
    type field is not proposed. The acronyms are never interpreted."""
    fs = list(fields)
    types = [f for f in fs if f.upper().startswith("N_")]
    used = set()
    out = []

    def base_of(f):
        u = f.upper()
        for suf, kind in (("_MAX", "max"), ("_MX", "max"), ("_MIN", "min"), ("_MN", "min")):
            if u.endswith(suf):
                return f[: -len(suf)], kind
        return f, "top"
    groups: Dict[str, Dict[str, Any]] = {}
    for f in fs:
        if f in types or f.startswith("_"):
            continue
        if rows is not None and not any(isinstance(r.get(f), (int, float)) for r in rows[:50]):
            continue
        b, kind = base_of(f)
        g = groups.setdefault(b, {"key": b})
        g["max" if kind in ("max", "top") else "min"] = f
    for b, g in groups.items():
        cands = [t for t in types if t[2:].upper().startswith(b.upper()) and t not in used]
        # a longer base that also matches (S_A1 vs S_A10) is not this one
        cands = [t for t in cands if not any(len(o) > len(b) and t[2:].upper().startswith(o.upper()) for o in groups)]
        if not cands:
            continue
        tmax = next((t for t in cands if t.upper().endswith(("_MX", "_MAX"))), None)
        tmin = next((t for t in cands if t.upper().endswith(("_MN", "_MIN"))), None)
        rest = [t for t in cands if t not in (tmax, tmin)]
        if tmax is None and rest:
            tmax = rest.pop(0)
        g["type_max"], g["type_min"] = tmax, tmin
        used.update(t for t in (tmax, tmin) if t)
        out.append({"key": b, "max": g.get("max"), "min": g.get("min"), "type_max": tmax, "type_min": tmin})
    return out


def _val(r: Dict[str, Any], f: Optional[str], zero_is_absent: bool) -> Optional[float]:
    if not f:
        return None
    v = r.get(f)
    if isinstance(v, str):
        v = _num(v)
    if not isinstance(v, (int, float)) or not math.isfinite(float(v)):
        return None
    if zero_is_absent and float(v) == 0.0:
        return None
    return float(v)


def category_label(key: str, lang: str = "it") -> Optional[str]:
    """The label of a known acronym (:data:`KNOWN_CATEGORIES`), else None."""
    k = KNOWN_CATEGORIES.get(str(key or "").strip().upper())
    return (k["label"].get(lang) or k["label"]["en"]) if k else None


def propose_epochs(graph: Any, keys: Sequence[str]) -> Dict[str, Optional[str]]:
    """For each category acronym, the epoch of the graph PROPOSED in the
    dialog (the person confirms): the first epoch whose name contains one of
    the category's ``epoch_words`` (:data:`KNOWN_CATEGORIES`, in their order —
    «tardoantico» before «antico»). None when nothing matches."""
    eps = [(n.node_id, str(getattr(n, "name", "") or "").lower()) for n in graph.nodes if _type_of(n) == "EpochNode"
           or type(n).__name__ == "EpochNode"]
    out: Dict[str, Optional[str]] = {}
    for key in keys:
        k = KNOWN_CATEGORIES.get(str(key or "").strip().upper())
        hit = None
        if k:
            for w in k["epoch_words"]:
                # «antico» must not take «tardoantico»: a word, not a substring
                hit = next((eid for eid, nm in eps if _has_word(nm, w)), None)
                if hit:
                    break
        out[key] = hit
    return out


def _has_word(text: str, word: str) -> bool:
    import re  # noqa: PLC0415
    return re.search(r"(?<![a-zà-ù])" + re.escape(word.lower()) + r"(?![a-zà-ù])", text) is not None


def import_boreholes(graph: Any, rows: Sequence[Dict[str, Any]], mapping: Dict[str, Any], *,
                     crs: Optional[str] = None, prefix: str = "sond", table: Optional[str] = None,
                     stratigraphy: bool = True, lang: str = "it") -> Dict[str, Any]:
    """«Import boreholes…»: the table becomes, through the grammar that
    exists,

    * one DocumentNode per borehole (the interpreted reading of the sounding:
      its row, ``data.borehole`` {table, row}) whose PLACE IS READ ON IT
      (MICRO-PT21, :func:`s3dgraphy.readings.set_head`): the head of the record
      states the collar — ``absolute_position`` [E, N] with the CRS and
      ``elevation`` —, the axis ``orientation`` when the mapping names
      ``inclination`` / ``azimuth`` columns (readings, not properties of the
      document); the kept fields are the document's (``record_field``: a
      control such as ATTGEO);
    * for each category read, one ExtractorNode (on it only the act: the row
      read, ``data.record``) extracted_from the document, and what it STATES
      as properties whose provenance it is (:func:`s3dgraphy.readings.write_spot`:
      the PQ codes, the category with its label and ``natural``, the depths
      along the axis when the table gave depths). No region is written: the
      extractor stays on the record;
    * for each category, one USD — the tract between max and min, or the
      point of a top — with PropertyNodes ``elevation_max_absolute`` /
      ``elevation_min_absolute``: read (provenance the extractor) when the
      table gives heights, written by the PLACE COMBINER of the reading when
      it gives depths (collar − depth·cos(inclination), MICRO-PT21,
      :func:`s3dgraphy.readings.declare_place`), which also writes the USD's
      ``absolute_position``; the USD HAS the heights and the reading's other
      properties of scope «unit» (its category: the second shore), in the
      epoch the person mapped the category on (``has_first_epoch``); the same
      epoch is the TIME THE READING REFERS TO, the property ``refers_to_time``
      (set_by ``import`` — what a person wrote by hand is kept);
    * with ``stratigraphy`` (default), the STRATIGRAPHY INSIDE THE CORE
      (:func:`core_stratigraphy`): ``overlies`` from the higher category to
      the lower where the heights say so; a natural reading above an
      anthropic one is FLAGGED «to verify», never corrected (MICRO-PT13);
    * with ``mapping.present`` (MICRO-PT13), the COLLAR read as a point of the
      PRESENT GROUND (category ``ATT``, PQ1: the collar is on the present
      interface), its USD in ``mapping.present_epoch``: the present surface is
      then interpolated as any other palaeosurface (the top of the carta degli
      interri present – geological);
    * with ``mapping.campaign`` (the field of the campaign, MICRO-PT13: «una
      campagna di carotaggio è un insieme di carote, come una campagna
      fotogrammetrica è un insieme di foto»), the CAMPAIGNS (:func:`write_campaigns`).

    ``crs`` is REQUIRED (MICRO-PT12: the CRS is declared in the dialog —
    proposed from the .prj when coherent — never guessed here). ``mapping`` =
    ``{name, x?, y?, collar, depths: bool, zero_is_absent: bool (default
    True), keep: [fields], categories: [{key, max, min, type_max, type_min,
    epoch?, label?}]}``; x / y absent = the row's geometry (``_x``, ``_y``);
    ``label`` absent = the label of a known acronym (:data:`KNOWN_CATEGORIES`).
    Ids are stable (``<prefix>.<name>…``): importing again updates.
    ``{documents, extractors, units, regions, skipped: [{row, why}],
    stratigraphy}``."""
    from s3dgraphy.nodes.annotation_region_node import AnnotationRegionNode  # noqa: PLC0415
    from s3dgraphy.nodes.document_node import DocumentNode  # noqa: PLC0415
    from s3dgraphy.nodes.extractor_node import ExtractorNode  # noqa: PLC0415
    from s3dgraphy.nodes.property_node import PropertyNode  # noqa: PLC0415
    from s3dgraphy.nodes.stratigraphic_node import DocumentaryStratigraphicUnit  # noqa: PLC0415
    if not crs:
        raise ValueError("declare the CRS of the positions (EPSG:<n>): a borehole is a place in the world")
    nf = mapping.get("name")
    xf, yf = mapping.get("x"), mapping.get("y")
    cf = mapping.get("collar")
    depths = bool(mapping.get("depths"))
    zabs = mapping.get("zero_is_absent", True)
    cats = [c for c in mapping.get("categories") or [] if c.get("key")]
    for c in cats:
        if c.get("epoch") and _node(graph, c["epoch"]) is None:
            raise KeyError(f"no epoch {c['epoch']!r} in this graph (category {c['key']})")
    if mapping.get("present"):
        if mapping.get("present_epoch") and _node(graph, mapping["present_epoch"]) is None:
            raise KeyError(f"no epoch {mapping['present_epoch']!r} in this graph (the present ground)")
        if not cf:
            raise ValueError("the present ground is read on the collar: map the collar field")
        cats = cats + [{"key": PRESENT_CATEGORY, "_present": True, "epoch": mapping.get("present_epoch")}]
    camp_field = mapping.get("campaign")
    by_campaign: Dict[str, Dict[str, Any]] = {}
    docs, exts, units, regions, skipped = [], [], [], [], []
    seen: Dict[str, int] = {}

    def slug(s: str) -> str:
        return "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in s)

    def add_edge(a, b, t):
        eid = f"{a}__{t}__{b}"
        if graph.find_edge_by_id(eid) is None:
            graph.add_edge(eid, a, b, t)

    for i, r in enumerate(rows):
        name = str(r.get(nf) if nf else "").strip() or f"{i + 1}"
        x = _val(r, xf, False) if xf else r.get("_x")
        y = _val(r, yf, False) if yf else r.get("_y")
        if x is None or y is None:
            skipped.append({"row": i, "name": name, "why": "no position"})
            continue
        collar = _val(r, cf, zabs) if cf else None
        if depths and collar is None:
            skipped.append({"row": i, "name": name, "why": "depths without a collar"})
            continue
        n = seen.get(name, 0)
        seen[name] = n + 1
        sid = slug(name) + (f"~{n + 1}" if n else "")
        did = f"{prefix}.{sid}"
        doc = _node(graph, did)
        # MICRO-PT18: data keeps WHICH row of WHICH table the document is; the
        # collar (position, height) and the kept fields are the document's
        # properties, read by the extractor of the head of the record
        bh = {"table": table, "row": i}
        fields = {k: r.get(k) for k in mapping.get("keep") or [] if k in r}
        ddata = {BOREHOLE_KEY: bh}
        if doc is None:
            graph.add_node(DocumentNode(did, name, description=f"Borehole {name}: the interpreted reading of the sounding",
                                        data=ddata))
        else:
            doc.data.update(ddata)
            doc.data.pop(COLLAR_KEY, None)
        incl = _val(r, mapping.get("inclination"), False) if mapping.get("inclination") else None
        azim = _val(r, mapping.get("azimuth"), False) if mapping.get("azimuth") else None
        R.set_head(graph, did, position=[float(x), float(y), collar], crs=crs, inclination=incl, azimuth=azim,
                   fields=fields or None)
        docs.append(did)
        if camp_field:
            cv_ = str(r.get(camp_field) or "").strip()
            if cv_:
                ck_ = " ".join(cv_.lower().split())
                b_ = by_campaign.setdefault(ck_, {"name": cv_, "forms": [], "members": []})
                if cv_ not in b_["forms"]:
                    b_["forms"].append(cv_)
                b_["members"].append((did, name, i))
        for c in cats:
            present = bool(c.get("_present"))
            if present:
                hi, lo = (float(collar) if collar is not None else None), None
            else:
                hi = _val(r, c.get("max"), zabs)
                lo = _val(r, c.get("min"), zabs)
            if hi is None and lo is None:
                continue
            dmax, dmin = (hi, lo) if (depths and not present) else (None, None)
            if depths and not present:
                # MICRO-PT18: a depth is ALONG THE AXIS; an inclined sounding
                # gives the height collar − depth·cos(inclination)
                ci = math.cos(math.radians(incl or 0.0))
                hi = None if hi is None else collar - hi * ci
                lo = None if lo is None else collar - lo * ci
                if hi is not None and lo is not None and lo > hi:
                    hi, lo = lo, hi
            tmax = "PQ1" if present else (r.get(c.get("type_max")) if c.get("type_max") else None)
            tmin = r.get(c.get("type_min")) if c.get("type_min") else None
            ck = slug(str(c["key"]))
            label = c.get("label") or category_label(c["key"], lang)
            xid, uid, rid = f"{did}.{ck}.x", f"{did}.{ck}", f"{did}.{ck}.r"
            # MICRO-PT17: a NATURAL category (GEO) said on the reading, the flag
            # s3Dgraphy's core_stratigraphy reads (it no longer knows the acronyms)
            natural = bool(c.get("natural") or (KNOWN_CATEGORIES.get(str(c["key"]).strip().upper()) or {}).get("natural"))
            ext = _node(graph, xid)
            shown = f"{c['key']} ({label})" if label else c["key"]
            if ext is None:
                graph.add_node(ExtractorNode(xid, f"{name} · {shown}",
                                             description="A spot height read from the borehole",
                                             data={"record": {"table": table, "row": i}}))
            else:
                ext.data.pop(SPOT_KEY, None)
                ext.data.pop("refers_to", None)
                ext.data["record"] = {"table": table, "row": i}
            # MICRO-PT18: what the reading states are properties whose provenance
            # it is (types, category, depths); its place is DERIVED from the
            # document's georeference — no region is written
            R.write_spot(graph, xid,
                         type_max=(str(tmax).strip() or None) if tmax is not None else None,
                         type_min=(str(tmin).strip() or None) if tmin is not None else None,
                         category=c["key"], label=label or None, natural=natural, present=present,
                         depth_top=dmax if (depths and not present) else None,
                         depth_bottom=dmin if (depths and not present) else None)
            if _node(graph, rid) is not None:
                graph.remove_node(rid)
            add_edge(xid, did, "extracted_from")
            exts.append(xid)
            if _node(graph, uid) is None:
                graph.add_node(DocumentaryStratigraphicUnit(uid, f"{name} {c['key']}"))
            units.append(uid)
            # MICRO-PT21: a depth along the core is not a height read — the
            # place combiner of s3Dgraphy (head + axis + reading) writes the
            # unit's heights and its position, with provenance from it
            computed = bool(depths and not present)
            if computed:
                R.declare_place(graph, xid, uid, heights={
                    "elevation_max_absolute": None if hi is None else round(hi, 3),
                    "elevation_min_absolute": None if lo is None else round(lo, 3)})
            for qual, val in (("elevation_max_absolute", hi), ("elevation_min_absolute", lo)):
                if val is None or computed:
                    continue
                pid = f"{uid}.{qual}"
                p = _node(graph, pid)
                if p is None:
                    graph.add_node(PropertyNode(pid, qual, value=round(val, 3), property_type=qual,
                                                data={"property_type": qual, "value": round(val, 3)}))
                else:
                    p.value = round(val, 3)
                    p.data["value"] = round(val, 3)
                add_edge(pid, xid, "has_data_provenance")
            # the second shore: the USD has the properties of scope «unit» the
            # reading states (MICRO-PT21: never its type, depth, time referred to)
            R.link_reading(graph, xid, uid)
            if not computed:
                # MICRO-PT21: the «where» of the unit, written by its place combiner
                R.declare_place(graph, xid, uid)
            if c.get("epoch"):
                add_edge(uid, c["epoch"], "has_first_epoch")
                # MICRO-PT14 · the time the reading REFERS TO, in bulk: the
                # category's epoch (a field of the extractor, set_by «import»;
                # what a person wrote by hand is kept)
                _refers_in_bulk(graph, xid, c["epoch"])
    strat = core_stratigraphy(graph, sorted(set(docs))) if stratigraphy else None
    camps = write_campaigns(graph, by_campaign, table=table, field=camp_field, prefix=prefix) if camp_field else None
    return {"documents": docs, "extractors": exts, "units": units, "regions": regions,
            "skipped": skipped, "stratigraphy": strat,
            "anomalies": (strat or {}).get("anomalies") or [], "campaigns": camps}


def _refers_in_bulk(graph: Any, extractor_id: str, epoch_id: str) -> None:
    # the time the reading refers to: a property it states (MICRO-PT18); what a
    # person wrote by hand is kept, an import's follows the mapping
    from s3dgraphy.extractors_space import _index, _refers_raw, set_refers_to  # noqa: PLC0415
    n = _node(graph, extractor_id)
    cur = _refers_raw(_index(graph), n) if n is not None else None
    if isinstance(cur, dict) and cur and cur.get("set_by") != "import":
        return
    set_refers_to(graph, [extractor_id], from_epoch=epoch_id, to_epoch=epoch_id, set_by="import")




__all__ = ["KNOWN_CATEGORIES", "KNOWN_CATEGORIES_SOURCE", "PRESENT_CATEGORY", "read_table", "guess_categories",
           "category_label", "propose_epochs", "import_boreholes"]
