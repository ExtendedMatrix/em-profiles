# -*- coding: utf-8 -*-
"""quote.commands — the commands of the plugin, for any host of the ``em``
API (GPL-3.0-or-later, MICRO-PT17).

Each command computes with :mod:`quote.paleo` on the WORKING COPY of an act
(``em.write``: one step, one Log line, one undo; nothing applied when it
fails) and answers plain values. A file goes under ``folder`` (the em.json's
folder: the host fills it), in ``paleosurface/`` as EMStudio writes them.

* ``quote.interpolate`` {category | extractors, method, params, admitted,
  epoch, name} → the combiner and its USV/s;
* ``quote.calibrate`` {unit, path, level_field, remembered} → the tension
  calibrated on the vertices of contour lines;
* ``quote.dem`` / ``quote.contours`` {interval} / ``quote.mesh`` {unit,
  folder} → the chain that leaves the host;
* ``quote.burial`` {top, bottom, folder, step} → the carta degli interri;
* ``quote.attgeo`` {unit, field} → the control on the boreholes (reads only).
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional


from s3dgraphy.em import EmError


class Said(EmError):
    """A refusal with its words in EN and IT (the host shows the reader's)."""

    def __init__(self, en: str, it: str):
        super().__init__({"en": en, "it": it})


def _json(v: Any, name: str) -> Any:
    if v is None or v == "":
        return None
    if isinstance(v, (dict, list)):
        return v
    try:
        return json.loads(str(v))
    except ValueError as exc:
        raise Said(f"{name}: not JSON ({exc})", f"{name}: non è JSON ({exc})") from exc


def _list(v: Any) -> List[str]:
    got = _json(v, "list") if isinstance(v, str) and v.strip().startswith("[") else v
    if isinstance(got, str):
        return [x.strip() for x in got.split(",") if x.strip()]
    return [str(x) for x in got or []]


def _folder(slots: Dict[str, Any]) -> str:
    f = slots.get("folder")
    if not f:
        raise Said("which folder? (the em.json's: the files are written beside it)",
                   "quale cartella? (quella dell'em.json: i file vanno accanto)")
    return str(f)


def _slug(text: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in str(text))[:60]


def _act(label: str, fn):
    from s3dgraphy import em
    with em.write(label) as tx:
        out = fn(tx.graph)
    return out


def interpolate(slots: Dict[str, Any]) -> Dict[str, Any]:
    from s3dgraphy import paleosurface as G
    from . import paleo
    ids = _list(slots.get("extractors"))
    cat = slots.get("category") or None
    if not ids and cat:
        from s3dgraphy import em
        ids = [s["extractor"] for s in G.spot_heights(em.host.current().graph()) if str(s.get("category")) == str(cat)]
    if not ids:
        raise Said("no spot height to interpolate (a category, or extractors)",
                   "nessun punto quota da interpolare (una categoria, o gli estrattori)")
    kw = dict(method=str(slots.get("method") or "rst"), params=_json(slots.get("params"), "params"),
              admitted=_list(slots.get("admitted")) or None, category=cat, epoch=slots.get("epoch") or None,
              name=slots.get("name") or None)
    try:
        got = _act(f"Interpolazione {cat or ''}".strip(), lambda g: paleo.write_interpolation(g, ids, **kw))
    except paleo.SurfaceRefused as exc:
        # MICRO-PT21: no surface that does not respect its points
        raise Said(exc.en, exc.it) from exc
    return {"combiner_id": got["combiner_id"], "unit_id": got["unit_id"], "cited": len(got["cited"]),
            "excluded": len(got["excluded"]),
            "cross_validation": {k: got["cross_validation"][k] for k in ("rmse", "mae", "max_abs", "bias")},
            "unstable": got["unstable"]}


def calibrate(slots: Dict[str, Any]) -> Dict[str, Any]:
    from s3dgraphy.gis.shapefile import read_shapefile
    from . import paleo
    path, field = str(slots.get("path") or ""), str(slots.get("level_field") or "level")
    if not os.path.isfile(path):
        raise Said(f"no such reference: {path}", f"riferimento inesistente: {path}")
    ref = []
    for f in read_shapefile(path)["features"]:
        lv = (f.get("attributes") or {}).get(field)
        lines = f.get("coords") or []
        if lv is None or not lines:
            continue
        if isinstance(lines[0][0], (int, float)):
            lines = [lines]
        ref += [(q[0], q[1], float(lv)) for ln in lines for q in ln]
    rem = [float(x) for x in _list(slots.get("remembered"))] or None
    try:
        got = _act("Taratura della tensione", lambda g: paleo.calibrate_combiner(
            g, str(slots.get("unit") or ""), ref, reference_name=os.path.basename(path), remembered=rem))
    except paleo.SurfaceRefused as exc:
        raise Said(exc.en, exc.it) from exc
    return {"tension": got["tension"], "phi_per_m": got["phi_per_m"], "best": got["calibration"]["best"]}


def _unit_slug(graph: Any, unit: str) -> str:
    from s3dgraphy import paleosurface as G
    it = G.interpolation_of(graph, G.combiner_of(graph, unit) or "") or {}
    return _slug(it.get("name") or unit)


def dem(slots: Dict[str, Any]) -> Dict[str, Any]:
    from s3dgraphy import em
    from s3dgraphy import paleosurface as G
    from . import paleo
    folder, unit = _folder(slots), str(slots.get("unit") or "")
    rel = f"{G.CHAIN_FOLDER}/{_unit_slug(em.host.current().graph(), unit)}.tif"
    got = _act("DEM della paleosuperficie", lambda g: paleo.export_dem(
        g, unit, os.path.join(folder, rel), url=rel, base_dir=folder, at=slots.get("at") or None))
    return {"resource_id": got["resource_id"], "url": rel, "grid": got["grid"]}


def contours(slots: Dict[str, Any]) -> Dict[str, Any]:
    from s3dgraphy import em
    from s3dgraphy import paleosurface as G
    from . import paleo
    folder, unit = _folder(slots), str(slots.get("unit") or "")
    iv = float(slots.get("interval") or 1.0)
    rel = f"{G.CHAIN_FOLDER}/{_unit_slug(em.host.current().graph(), unit)}_curve_{iv:g}m.geojson"
    got = _act("Curve di livello", lambda g: paleo.palaeo_contours(
        g, unit, os.path.join(folder, rel), interval=iv, base_dir=folder, url=rel, at=slots.get("at") or None))
    return {"resource_id": got["resource_id"], "lines": got["lines"], "levels": len(got["levels"]), "url": rel}


def mesh(slots: Dict[str, Any]) -> Dict[str, Any]:
    from s3dgraphy import em
    from . import paleo
    folder, unit = _folder(slots), str(slots.get("unit") or "")
    rel = str(slots.get("url") or f"proxies/{_unit_slug(em.host.current().graph(), unit)}.glb")
    if rel.startswith(("/", "..")) or "/../" in rel:
        raise Said("the mesh goes beside the em.json", "la mesh va accanto all'em.json")
    got = _act("Mesh della paleosuperficie", lambda g: paleo.surface_mesh(
        g, unit, os.path.join(folder, rel), url=rel, base_dir=folder, at=slots.get("at") or None))
    return {"unit_id": got["unit_id"], "resource_id": got["resource_id"], "triangles": got["triangles"], "url": rel}


def burial(slots: Dict[str, Any]) -> Dict[str, Any]:
    from s3dgraphy import paleosurface as G
    from . import paleo
    folder = _folder(slots)
    step = float(slots.get("step") or paleo.DEFAULT_CLASS_STEP)
    if step <= 0:
        raise Said("the class step must be positive", "il passo delle classi dev'essere positivo")
    got = _act("Carta degli interri", lambda g: paleo.write_burial_map(
        g, str(slots.get("top") or ""), str(slots.get("bottom") or ""), os.path.join(folder, G.CHAIN_FOLDER),
        step=step, base_dir=folder, at=slots.get("at") or None))
    return {"combiner_id": got["combiner_id"], "raster_id": got["raster_id"], "stats": got["stats"],
            "classes": [{k: r[k] for k in ("label", "cells", "area_m2")} for r in got["classes_rows"]]}


def attgeo(slots: Dict[str, Any]) -> Dict[str, Any]:
    from s3dgraphy import em
    from . import paleo
    got = paleo.thickness_check(em.host.current().graph(), str(slots.get("unit") or ""),
                                field=str(slots.get("field") or "ATTGEO"), base_dir=slots.get("folder") or None)
    return {k: got[k] for k in ("field", "n", "equal", "at_least", "tolerance")}


__all__ = ["Said", "interpolate", "calibrate", "dem", "contours", "mesh", "burial", "attgeo"]
