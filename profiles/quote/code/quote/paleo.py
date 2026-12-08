# -*- coding: utf-8 -*-
"""quote.paleo — the palaeosurface COMPUTED and written through s3Dgraphy's
grammar (GPL-3.0-or-later).

MICRO-PT17 (E.D., 8 Dec 2026): what ``s3dgraphy.paleosurface`` computed in
MICRO-PT9, PT12 and PT13 lives here, with the same signatures and the same
numbers. The NUMBERS are :mod:`quote_core` (pure, numpy); the GRAPH is read
and written by ``s3dgraphy.paleosurface`` (``spot_heights``,
``interpolation_of``, ``declare_interpolation``, ``declare_output``,
``attach_mesh``, ``declare_burial_map``…): this module only joins the two.

* :func:`write_interpolation` — «Interpola i punti quota…»: the admitted
  extractors through the spline (or IDW), the cross-validation and the
  limits into the combiner's descriptor;
* :func:`calibrate_combiner` — the tension calibrated on a reference;
* :func:`import_surface` — a raster computed elsewhere, declared external;
* :func:`surface_of` / :func:`full_surface` / :func:`surface_at` — the
  surface DERIVED from its combiner (cached), for drawing and for the DEM;
* the chain that leaves EMStudio: :func:`export_dem` (GeoTIFF),
  :func:`palaeo_contours`, :func:`surface_mesh` (the proxy of the USV/s);
* the carta degli interri: :func:`thickness_grid`, :func:`write_burial_map`,
  and its control on the boreholes, :func:`thickness_check`.
"""
from __future__ import annotations

import hashlib
import math
import os
from typing import Any, Dict, List, Optional, Sequence

import quote_core as C
from quote_core.surface import _Model
from s3dgraphy import paleosurface as G

#: the codes admitted by default: only PQ1 gives a number directly usable for
#: the buried interfaces (Demetrescu & Fontana 2011, p. 214)
DEFAULT_ADMITTED = ("PQ1",)
METHODS = C.METHODS
DEFAULT_TENSION = C.DEFAULT_TENSION
NORMALIZATIONS = C.NORMALIZATIONS
DEFAULT_NORMALIZATION = C.DEFAULT_NORMALIZATION
GRASS_NPMIN = C.GRASS_NPMIN
NODATA = C.NODATA
CHAIN_FOLDER = G.CHAIN_FOLDER
DEFAULT_CLASS_STEP = C.DEFAULT_CLASS_STEP
#: the plugin, the first software line of what it computes
PLUGIN = {"name": "quote", "version": "0.1.0"}
RESIDUAL_TOLERANCE = C.RESIDUAL_TOLERANCE
#: the key of the tolerance among the profile's ``computation_parameters`` and
#: among the combiner's ``computation_parameter`` (MICRO-PT23)
TOLERANCE_KEY = "residual_tolerance"


def declared_tolerance() -> Dict[str, Any]:
    """THE TOLERANCE OF THE REFUSAL AS THE PROFILE «quote» DECLARES IT
    (MICRO-PT23, E.D. 8 Dec 2026): ``computation_parameters`` of the package
    this code came with (``data/profile.json`` beside ``code/``), else of the
    profile «quote» installed, else :data:`RESIDUAL_TOLERANCE` (1 mm).
    ``{value, origin, note}`` — ``origin`` ``declared`` when a profile says
    it, ``default`` otherwise (the origins of ``params_origin``)."""
    import json
    from pathlib import Path

    def _from(manifest: Any, where: str) -> Optional[Dict[str, Any]]:
        for p in (manifest or {}).get("computation_parameters") or []:
            if isinstance(p, dict) and p.get("key") == TOLERANCE_KEY and isinstance(p.get("value"), (int, float)):
                v = float(p["value"])
                if v > 0:
                    return {"value": v, "origin": "declared",
                            "note": f"profile quote {manifest.get('version') or ''} ({where})".replace("  ", " ")}
        return None

    here = Path(__file__).resolve().parents[2] / "data" / "profile.json"
    try:
        got = _from(json.loads(here.read_text(encoding="utf-8")), "computation_parameters")
        if got:
            return got
    except (OSError, ValueError):
        pass
    try:
        from s3dgraphy.profiles import store
        prof = store.find("quote")
        got = _from(prof.manifest if prof is not None else None, "computation_parameters, installed")
        if got:
            return got
    except Exception:  # noqa: BLE001 — no store, no profile: the default
        pass
    return {"value": float(RESIDUAL_TOLERANCE), "origin": "default",
            "note": "1 mm: no profile «quote» declares residual_tolerance"}


def _mm(v: float) -> str:
    return f"{v * 1000:g} mm"


class SurfaceRefused(ValueError):
    """A SURFACE THAT DOES NOT PASS ON ITS POINTS IS REFUSED (MICRO-PT21, E.D.
    8 Dec 2026: «niente superficie che non rispetta i punti»). ``point`` (the
    extractor, its name, its height, the surface there), ``residual`` (m),
    ``tension``, ``suggested`` (the smallest tension that passes, or None),
    ``tolerance``; ``en`` / ``it`` the message."""

    def __init__(self, *, point: Dict[str, Any], residual: float, tension: Any, suggested: Optional[float],
                 tolerance: float, n: int, tolerance_origin: str = "given"):
        self.point, self.residual, self.tension, self.suggested = point, residual, tension, suggested
        self.tolerance, self.n, self.tolerance_origin = tolerance, n, tolerance_origin
        # MICRO-PT23: the message says the tolerance used and where it comes from
        en_t = {"profile": f"tolerance {_mm(tolerance)}, declared in the profile «quote»",
                "default": f"tolerance {_mm(tolerance)}, the default"}.get(tolerance_origin,
                                                                           f"tolerance {_mm(tolerance)}")
        it_t = {"profile": f"tolleranza {_mm(tolerance)}, dichiarata nel profilo «quote»",
                "default": f"tolleranza {_mm(tolerance)}, quella predefinita"}.get(tolerance_origin,
                                                                                  f"tolleranza {_mm(tolerance)}")
        who = point.get("name") or point.get("extractor")
        z = point.get("z")
        miss = abs(residual)
        if suggested is not None:
            en_s = f"use a tension of at least {suggested:g}"
            it_s = f"usa una tensione di almeno {suggested:g}"
        else:
            en_s = "no higher tension passes either: check the points (two heights too close?)"
            it_s = "neanche una tensione più alta passa: controlla i punti (due quote troppo vicine?)"
        self.en = (f"The surface does not pass through its points, so it is not written: at {who} "
                   f"({point.get('extractor')}) it misses the height {z:.3f} m by {miss:.3f} m "
                   f"({en_t}) with tension {tension:g} and smoothing 0 — at this tension the "
                   f"system is ill-conditioned; {en_s}.")
        self.it = (f"La superficie non passa per i suoi punti, quindi non viene scritta: a {who} "
                   f"({point.get('extractor')}) manca la quota {z:.3f} m di {miss:.3f} m "
                   f"({it_t}) con tensione {tension:g} e smussamento 0 — a questa tensione il "
                   f"sistema è mal condizionato; {it_s}.")
        super().__init__(self.en)


def _tolerance(given: Optional[float]) -> Dict[str, Any]:
    """The tolerance of a computation: the caller's (declared by whoever asks)
    or the profile's (:func:`declared_tolerance`)."""
    if given is not None:
        return {"value": float(given), "origin": "declared", "note": "given with the request", "said": "given"}
    got = declared_tolerance()
    return dict(got, said="profile" if got["origin"] == "declared" else "default")


def _applies(method: str, params: Dict[str, Any]) -> bool:
    """The tolerance applies to an RST with smoothing 0 only (MICRO-PT21)."""
    return method == "rst" and float(params.get("smooth", 0.0) or 0.0) == 0.0


def _refuse_if_off(cited: Sequence[Dict[str, Any]], method: str, params: Dict[str, Any],
                   polygons: Optional[Sequence[Dict[str, Any]]], tolerance: float,
                   tolerance_origin: str = "given") -> None:
    """Refuse (:class:`SurfaceRefused`) an RST with smoothing 0 whose surface
    misses one of its points by more than ``tolerance``; the points of a
    polygon are checked with their own model. A smoothing > 0 does not pass
    on the points by design; IDW passes by construction."""
    if not _applies(method, params):
        return
    groups: List[List[int]] = []
    if polygons:
        from quote_core.surface import _in_polygon
        for poly in polygons:
            idx = [i for i, s in enumerate(cited) if _in_polygon(s["position"][0], s["position"][1], poly.get("rings") or [])]
            if idx:
                groups.append(idx)
    else:
        groups.append(list(range(len(cited))))
    for idx in groups:
        pts = [[cited[i]["position"][0], cited[i]["position"][1], cited[i]["z"]] for i in idx]
        r = C.residuals_on_points(pts, "rst", params)
        if r["worst"] is not None and r["max_abs"] > tolerance:
            s = cited[idx[r["worst"]]]
            raise SurfaceRefused(point={"extractor": s["extractor"], "name": s.get("name"), "z": s["z"],
                                        "surface": s["z"] + r["residuals"][r["worst"]]
                                        if r["residuals"][r["worst"]] is not None else None},
                                 residual=r["residuals"][r["worst"]] or float("inf"),
                                 tension=float(params.get("tension")), n=len(pts), tolerance=tolerance,
                                 tolerance_origin=tolerance_origin,
                                 suggested=C.min_passing_tension(pts, params, tolerance=tolerance))


def _software() -> List[Dict[str, Any]]:
    """The software of a computation: the plugin that computed it first, then
    s3dgraphy (the grammar that wrote it) — MICRO-PT17: the descriptor says
    the tool that made the numbers."""
    return [dict(PLUGIN), {"name": "s3dgraphy", "version": G._version()}]


def _tool(method: str, params: Dict[str, Any]) -> str:
    if method != "rst":
        return "quote IDW (inverse distance weighting)"
    return ("quote RST (regularized spline with tension, Mitasova & Mitas 1993; the tension "
            + ("normalised as GRASS v.surf.rst: φ = tension / dnorm)" if params.get("normalization") == "grass"
               else "normalised as v.surf.rst -t: φ = tension / 1000)"))


def _admitted(admitted: Optional[Sequence[str]]) -> set:
    return {G.spot_type(a)["code"] or str(a) for a in (admitted if admitted is not None else DEFAULT_ADMITTED)}


def _xyz(spots) -> List[List[float]]:
    return [[s["position"][0], s["position"][1], s["z"]] for s in spots if s["z"] is not None]


# ── the interpolation ────────────────────────────────────────────────────────

def write_interpolation(graph: Any, extractor_ids: Sequence[str], *, method: str = "rst",
                        params: Optional[Dict[str, Any]] = None, admitted: Optional[Sequence[str]] = None,
                        category: Optional[str] = None, epoch: Optional[str] = None,
                        name: Optional[str] = None, polygons: Optional[Sequence[Dict[str, Any]]] = None,
                        polygons_source: Optional[str] = None, crs: Optional[str] = None,
                        cell: Optional[float] = None, k: int = 5, seed: int = 1,
                        author: Optional[str] = None, act_start: Optional[str] = None,
                        params_origin: Optional[Dict[str, Dict[str, Any]]] = None,
                        tolerance: Optional[float] = None) -> Dict[str, Any]:
    """«Interpolate the spot heights…»: a CombinerNode that ``combines`` the
    ADMITTED extractors and a USV/s whose PropertyNode ``palaeosurface`` has
    the combiner as its provenance; the cross-validation and the check of the
    limits go into the combiner's descriptor (``data.interpolation``).

    ``extractor_ids`` the candidates (a category, say); ``admitted`` the PQ
    codes let in (default :data:`DEFAULT_ADMITTED`); the others are EXCLUDED —
    named in the filter, not cited, still in the graph. An RST with smoothing
    0 whose surface misses one of its points by more than ``tolerance`` is
    REFUSED before anything is written (:class:`SurfaceRefused`: which point,
    by how much, the smallest tension that passes — MICRO-PT21); ``tolerance``
    None = the one the profile «quote» declares (:func:`declared_tolerance`,
    MICRO-PT23), archived with the parameters (``residual_tolerance``, a
    ``computation_parameter``) whenever it applied. ``{combiner_id,
    unit_id, property_id, cited, excluded, cross_validation, checks}``."""
    if method not in METHODS:
        raise ValueError(f"method {method!r}: one of {', '.join(METHODS)}")
    if epoch is not None and graph.find_node_by_id(epoch) is None:
        raise KeyError(f"no epoch {epoch!r} in this graph")
    adm = _admitted(admitted)
    spots = G.points_of(graph, extractor_ids)
    if not spots:
        raise ValueError("none of these extractors carries a spot height")
    cited = [s for s in spots if s["code"] in adm and s["z"] is not None]
    excluded = [s for s in spots if s not in cited]
    if len(cited) < 3:
        raise ValueError(f"{len(cited)} spot heights admitted: at least 3 are needed to interpolate")
    given = set((params or {}).keys())
    params = dict(params or {})
    if method == "rst":
        params.setdefault("tension", DEFAULT_TENSION)
        params.setdefault("smooth", 0.0)
        params.setdefault("normalization", DEFAULT_NORMALIZATION)
    else:
        params.setdefault("power", 2.0)
    # WHERE EACH PARAMETER COMES FROM (MICRO-PT13): said by the caller =
    # declared, filled here = default, unless params_origin says otherwise
    origins = {k2: {"origin": "declared" if k2 in given else "default"} for k2 in params if not k2.startswith("_")}
    for k2, o in (params_origin or {}).items():
        if not isinstance(o, dict) or o.get("origin") not in G.PARAM_ORIGINS:
            raise ValueError(f"params_origin[{k2!r}]: an origin among {', '.join(G.PARAM_ORIGINS)}")
        origins[k2] = dict(o)
    pts = _xyz(cited)
    tol = _tolerance(tolerance)
    _refuse_if_off(cited, method, params, polygons, tol["value"], tol["said"])
    crs = crs or next((s["crs"] for s in cited if s.get("crs")), None)
    g = C.grid_spec(pts, cell=cell)
    surf = C.interpolate(pts, method=method, params=params, grid=g, polygons=polygons, crs=crs)
    cv = C.cross_validate(pts, method=method, params=params, k=k, seed=seed)
    checks = C.check_limits(surf, excluded)
    cat = category or next((s.get("category") for s in cited if s.get("category")), None)
    key = G.stable_key(cat, epoch, method, sorted(s["extractor"] for s in cited), sorted(params.items()))
    # the tolerance is a parameter of the computation (not of the surface: the
    # key above does not see it) — archived only where it applied (MICRO-PT23)
    if _applies(method, params):
        params[TOLERANCE_KEY] = tol["value"]
        origins[TOLERANCE_KEY] = {"origin": tol["origin"], "note": tol["note"]}
    codes_seen = sorted({s["code"] or "—" for s in spots})
    descriptor = {
        "category": cat, "method": method, "tool": _tool(method, params),
        "params": params, "params_origin": origins, "crs": crs,
        "software": _software(),
        "phi_per_m": round(C.phi_of(params, pts), 6) if method == "rst" else None,
        "filter": {"admitted": sorted(adm), "excluded": sorted(c for c in codes_seen if c not in adm),
                   "excluded_extractors": [s["extractor"] for s in excluded],
                   "vocabulary": {"scheme": G.SPOT_TYPES_SCHEME, "version": G.SPOT_TYPES_VERSION}},
        "grid": {k2: surf[k2] for k2 in ("origin", "cell", "nx", "ny")},
        "polygons": [{"id": p.get("id"), "n": q["n"]} for p, q in zip(polygons or [], surf["polygons"])] or None,
        "polygons_source": polygons_source,
        "cross_validation": {k2: cv[k2] for k2 in ("k", "n", "seed", "rmse", "mae", "max_abs", "bias")},
        "checks": checks, "result": {"kind": "derived"},
        "overshoot_m": surf["overshoot_m"], "unstable": surf["unstable"],
    }
    ids = G.declare_interpolation(
        graph, key=key, cited=[s["extractor"] for s in cited], descriptor=descriptor,
        unit_name=name or f"Paleosuperficie {cat or ''}".strip(),
        combiner_name=f"Interpolazione {cat or ''} ({method})".strip(),
        combiner_description="Spot heights interpolated into the surface of the layer (MICRO-PT9, PT12)",
        unit_description=f"The {cat or ''} surface carried on between the spot heights (interpolation)".replace("  ", " "),
        value=f"interpolated ({method})", epoch=epoch, author=author, act_start=act_start)
    return {**ids, "cited": [s["extractor"] for s in cited], "excluded": [s["extractor"] for s in excluded],
            "cross_validation": cv, "checks": checks, "grid": descriptor["grid"],
            "overshoot_m": surf["overshoot_m"], "unstable": surf["unstable"]}


def calibrate_combiner(graph: Any, combiner_id: str, reference: Sequence[Sequence[float]], *,
                       reference_name: str, tensions: Optional[Sequence[float]] = None,
                       remembered: Optional[Sequence[float]] = None, remembered_note: Optional[str] = None,
                       metric: str = "rmse", tol: float = 1.0, k: int = 5, seed: int = 1) -> Dict[str, Any]:
    """The tension of an interpolation CALIBRATED on a reference (MICRO-PT13):
    the RST with smoothing 0, :func:`quote_core.calibrate_tension`, written IN
    PLACE on the combiner (``params_origin.tension`` = calibrated, with the
    curve; the REMEMBERED values beside it); φ, the cross-validation and the
    limits computed again. The combiner keeps its id. ``{tension, phi_per_m,
    calibration, cross_validation}``."""
    cid = G.combiner_of(graph, combiner_id)
    it = G.interpolation_of(graph, cid) if cid else None
    if not it or it.get("method") != "rst":
        raise ValueError(f"{combiner_id!r}: no RST interpolation computed here to calibrate")
    pts = _xyz(G.points_of(graph, it["cited"]))
    params = dict(it.get("params") or {})
    norm = params.get("normalization") or "scale"
    cal = C.calibrate_tension(pts, reference, tensions=tensions, normalization=norm,
                              npmin=int(params.get("npmin", GRASS_NPMIN)), smooth=0.0, metric=metric, tol=tol,
                              reference_name=reference_name)
    params["tension"] = cal["best"]["tension"]
    params["smooth"] = 0.0
    # MICRO-PT21: a calibrated tension that misses the points is refused too;
    # MICRO-PT23: with the tolerance the profile declares, archived with it
    tol = _tolerance(None)
    _refuse_if_off(G.points_of(graph, it["cited"]), "rst", params, None, tol["value"], tol["said"])
    params[TOLERANCE_KEY] = tol["value"]
    origin: Dict[str, Any] = {"origin": "calibrated",
                              "calibration": {k2: cal[k2] for k2 in ("metric", "normalization", "smooth", "npmin",
                                                                      "dnorm_m", "reference", "curve", "best")}}
    if remembered:
        origin["remembered"] = {"values": [float(v) for v in remembered],
                                "note": remembered_note or "remembered, not documented"}
    po = dict(it.get("params_origin") or {})
    po["tension"] = origin
    po["smooth"] = {"origin": "declared", "note": "0: the surface passes exactly on the points (v.surf.rst smooth=0)"}
    po[TOLERANCE_KEY] = {"origin": tol["origin"], "note": tol["note"]}
    cv = C.cross_validate(pts, method="rst", params=params, k=k, seed=seed)
    surf = C.interpolate(pts, method="rst", params=params, grid=it.get("grid"), crs=it.get("crs"))
    excluded = G.points_of(graph, (it.get("filter") or {}).get("excluded_extractors") or [])
    d = G.update_interpolation(
        graph, cid, params=params, params_origin=po, phi_per_m=round(C.phi_of(params, pts), 6),
        cross_validation={k2: cv[k2] for k2 in ("k", "n", "seed", "rmse", "mae", "max_abs", "bias")},
        checks=C.check_limits(surf, excluded), overshoot_m=surf["overshoot_m"], unstable=surf["unstable"],
        validation=[{"metric": f"{metric} on the reference", "reference": reference_name,
                     "value": cal["best"].get(metric), "n": cal["best"].get("n")},
                    {"metric": "cross-validation rmse", "reference": f"{cv['k']} folds, seed {cv['seed']}",
                     "value": cv["rmse"], "n": cv["n"]}],
        software=_software())
    return {"tension": params["tension"], "phi_per_m": d["phi_per_m"], "calibration": cal,
            "cross_validation": d["cross_validation"]}


def read_raster(path: str) -> Dict[str, Any]:
    """An ASCII grid or a GeoTIFF (read by :mod:`s3dgraphy.gis.geotiff`, no
    GDAL) as a grid of :mod:`quote_core`."""
    low = path.lower()
    if low.endswith((".asc", ".txt")):
        return C.read_ascii_grid(path)
    from s3dgraphy.gis import geotiff as GT  # noqa: PLC0415
    band = GT.read_band(path)
    return C.raster_from_band(band["rows"], band["info"]["affine"], band.get("nodata"))


def import_surface(graph: Any, raster_path: str, *, extractor_ids: Sequence[str] = (),
                   tool: str = "v.surf.rst (GRASS)", params: Optional[Dict[str, Any]] = None,
                   admitted: Optional[Sequence[str]] = None, category: Optional[str] = None,
                   epoch: Optional[str] = None, name: Optional[str] = None, crs: Optional[str] = None,
                   base_dir: Optional[str] = None) -> Dict[str, Any]:
    """The way (a): a surface computed OUTSIDE (GRASS, QGIS) brought in as the
    result of a combiner DECLARED external, with its tool, parameters and
    filter: the raster is read (refused when empty), its path kept relative to
    ``base_dir`` in ``data.interpolation.result``; a GeoTIFF is also the
    combiner's OUTPUT RESOURCE (a ``gis_layer`` DEM). The admitted extractors
    are cited, their misfit measured and the limits checked on it."""
    grid = read_raster(raster_path)
    rel = os.path.relpath(raster_path, base_dir) if base_dir else raster_path
    spots = G.points_of(graph, extractor_ids)
    adm = _admitted(admitted)
    cited = [s for s in spots if s["code"] in adm]
    excluded = [s for s in spots if s not in cited]
    key = G.stable_key("raster", rel, category, epoch)
    misfit = []
    for s in cited:
        zs = C.sample(grid, s["position"][0], s["position"][1])
        if zs is not None and s["z"] is not None:
            misfit.append(zs - s["z"])
    crs = crs or next((s["crs"] for s in cited if s.get("crs")), None)
    descriptor = {
        "category": category, "method": "external", "external": True, "tool": tool,
        "params": dict(params or {}), "crs": crs,
        "filter": {"admitted": sorted(adm), "excluded_extractors": [s["extractor"] for s in excluded],
                   "vocabulary": {"scheme": G.SPOT_TYPES_SCHEME, "version": G.SPOT_TYPES_VERSION}},
        "grid": {k2: grid[k2] for k2 in ("origin", "cell", "nx", "ny")},
        "result": {"kind": "raster", "path": rel},
        "fit_on_cited": None if not misfit else {
            "n": len(misfit), "rmse": round(math.sqrt(sum(m * m for m in misfit) / len(misfit)), 4),
            "max_abs": round(max(abs(m) for m in misfit), 4)},
        "checks": C.check_limits(grid, excluded),
    }
    ids = G.declare_interpolation(
        graph, key=key, cited=[s["extractor"] for s in cited], descriptor=descriptor,
        unit_name=name or f"Paleosuperficie {category or ''}".strip(),
        combiner_name=name or f"Superficie {category or ''} importata".strip(),
        combiner_description=f"A surface computed with {tool}, imported (MICRO-PT9, PT12)",
        value=f"imported ({tool})", epoch=epoch)
    dem = None
    if raster_path.lower().endswith((".tif", ".tiff")):
        got = G.declare_output(graph, ids["combiner_id"], raster_path, url=rel, crs=crs,
                               name=f"DEM · {name or category or ''}".strip(" ·"), raster_kind="dem")
        dem = got["resource_id"]
        G.set_result(graph, ids["combiner_id"], dem=dem)
    return {**ids, "cited": [s["extractor"] for s in cited], "fit_on_cited": descriptor["fit_on_cited"],
            "checks": descriptor["checks"], "grid": descriptor["grid"], "dem": dem}


# ── the surface, derived from its combiner ──────────────────────────────────

_SURF_CACHE: Dict[str, Dict[str, Any]] = {}


def surface_of(graph: Any, node_id: str, *, base_dir: Optional[str] = None,
               max_cells: int = 90000) -> Optional[Dict[str, Any]]:
    """The surface of a USV/s (or of its combiner), DERIVED: the combiner's
    method on the points it cites, or the raster it declares (thinned to
    ``max_cells`` for drawing). Cached on the signature (method, params,
    points, grid). None when the node has no interpolation."""
    if graph.find_node_by_id(node_id) is None:
        return None
    cid = G.combiner_of(graph, node_id)
    it = G.interpolation_of(graph, cid) if cid else None
    if not it:
        return None
    res = it.get("result") or {}
    if res.get("kind") == "raster":
        path = res.get("path") or ""
        full = path if os.path.isabs(path) else os.path.join(base_dir or "", path)
        sig = f"raster|{os.path.abspath(full)}|{os.path.getmtime(full) if os.path.exists(full) else 0}"
        if sig not in _SURF_CACHE:
            _SURF_CACHE[sig] = C.resample(read_raster(full), max_cells=max_cells)
        return {**_SURF_CACHE[sig], "combiner": cid, "method": "external", "crs": it.get("crs")}
    pts = _xyz(G.points_of(graph, it["cited"]))
    if len(pts) < 3:
        return None
    sig = repr((it.get("method"), sorted((it.get("params") or {}).items()), sorted(map(tuple, pts)), it.get("grid")))
    if sig not in _SURF_CACHE:
        if len(_SURF_CACHE) > 32:
            _SURF_CACHE.clear()
        _SURF_CACHE[sig] = C.interpolate(pts, method=it.get("method") or "rst", params=it.get("params"),
                                         grid=it.get("grid") or None, crs=it.get("crs"))
    return {**_SURF_CACHE[sig], "combiner": cid}


def full_surface(graph: Any, node_id: str, *, base_dir: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """The surface at the resolution of its combiner (its declared grid, or
    the raster as it is — not thinned for drawing): what the DEM is."""
    cid = G.combiner_of(graph, node_id)
    it = G.interpolation_of(graph, cid) if cid else None
    if not it:
        return None
    res = it.get("result") or {}
    if res.get("kind") == "raster":
        path = res.get("path") or ""
        full = path if os.path.isabs(path) else os.path.join(base_dir or "", path)
        return {**read_raster(full), "combiner": cid, "method": "external", "crs": it.get("crs")}
    return surface_of(graph, cid, base_dir=base_dir)


def surface_at(graph: Any, node_id: str, xy: Sequence[Sequence[float]], *,
               base_dir: Optional[str] = None) -> List[Optional[float]]:
    """The heights of a palaeosurface at points [[x, y]]: EXACT for a surface
    computed here (the model evaluated on the points), bilinear on the raster
    for an imported one."""
    cid = G.combiner_of(graph, node_id)
    it = G.interpolation_of(graph, cid) if cid else None
    if not it:
        return [None for _ in xy]
    if (it.get("result") or {}).get("kind") == "raster":
        g = full_surface(graph, cid, base_dir=base_dir)
        return [C.sample(g, p[0], p[1]) for p in xy]
    pts = _xyz(G.points_of(graph, it["cited"]))
    if len(pts) < 3:
        return [None for _ in xy]
    m = _Model(pts, it.get("method") or "rst", dict(it.get("params") or {}))
    return [float(v) for v in m.predict([p[0] for p in xy], [p[1] for p in xy])]


def residuals(graph: Any, node_id: str, *, base_dir: Optional[str] = None,
              tolerance: float = 1e-6) -> Dict[str, Any]:
    """THE ACCEPTANCE OF A SURFACE (MICRO-PT18 §9, E.D. 8 Dec 2026: «la
    ricostruzione deve passare come v.surf.rst per i punti dati, che vanno
    rispettati»): the surface at EVERY point its combiner cites, minus the
    height the point gives. ``{n, max_abs, ok, tolerance, rows: [{extractor,
    z, surface, residual}], coincident: [...]}`` — ``ok`` when every
    |residual| ≤ ``tolerance``. Two cited points on the same spot (within 1 cm)
    with different heights cannot both be passed through: they are listed in
    ``coincident`` (the model takes their mean), never hidden."""
    cid = G.combiner_of(graph, node_id)
    it = G.interpolation_of(graph, cid) if cid else None
    if not it:
        raise ValueError(f"{node_id!r} has no interpolation")
    spots = G.points_of(graph, it["cited"])
    xs = [[s["position"][0], s["position"][1]] for s in spots if s.get("z") is not None]
    hs = surface_at(graph, cid, xs, base_dir=base_dir)
    rows, cells = [], {}
    for s, h in zip([s for s in spots if s.get("z") is not None], hs):
        r = None if h is None else float(h) - float(s["z"])
        rows.append({"extractor": s["extractor"], "z": s["z"], "surface": h, "residual": r})
        cells.setdefault((round(s["position"][0] / 0.01), round(s["position"][1] / 0.01)), []).append(rows[-1])
    coincident = [g for g in cells.values() if len(g) > 1 and len({round(x["z"], 6) for x in g}) > 1]
    skip = {x["extractor"] for g in coincident for x in g}
    rr = [abs(x["residual"]) for x in rows if x["residual"] is not None and x["extractor"] not in skip]
    mx = max(rr) if rr else 0.0
    return {"n": len(rows), "max_abs": mx, "tolerance": tolerance, "ok": mx <= tolerance and not coincident,
            "rows": rows, "coincident": coincident}


# ── the chain that leaves EMStudio: raster DEM → contours → mesh (MICRO-PT12) ─

def export_dem(graph: Any, node_id: str, out_path: str, *, base_dir: Optional[str] = None,
               url: Optional[str] = None, author: Optional[str] = None, at: Optional[str] = None,
               software: Optional[Sequence[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """«Export the DEM (GeoTIFF)…»: the surface written as a float32 GeoTIFF
    in the combiner's CRS, the combiner's OUTPUT RESOURCE (``gis_layer``,
    raster kind dem) with the DTC step that made it: ``interpolation`` for a
    surface computed here, ``format_conversion`` for one imported.
    ``{resource_id, process_id, path, grid, warnings}``."""
    from s3dgraphy.gis.geotiff import write_geotiff  # noqa: PLC0415
    cid = G.combiner_of(graph, node_id)
    it = G.interpolation_of(graph, cid) if cid else None
    if not it:
        raise ValueError(f"{node_id!r} has no interpolation (a USV/s produced by a combiner, or the combiner)")
    grid = full_surface(graph, cid, base_dir=base_dir)
    if grid is None:
        raise ValueError(f"{node_id!r}: no surface to write (fewer than 3 cited points?)")
    crs = it.get("crs")
    rows, aff = C.grid_rows(grid)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    write_geotiff(out_path, rows, affine=aff, epsg=G._epsg(crs), nodata=NODATA)
    external = bool(it.get("external")) or it.get("method") == "external"
    params = {"method": it.get("method"), "params": it.get("params"), "crs": crs,
              "grid": {k: grid[k] for k in ("origin", "cell", "nx", "ny")},
              "cited": len(it.get("cited") or []),
              "filter": {k: (it.get("filter") or {}).get(k) for k in ("admitted", "excluded")}}
    if it.get("phi_per_m") is not None:
        params["phi_per_m"] = it["phi_per_m"]
    sw = list(software or []) or (_software() if not external
                                  else [{"name": str(it.get("tool") or "external")}] + _software())
    got = G.declare_output(
        graph, cid, out_path, url=url or os.path.basename(out_path), crs=crs,
        name=f"DEM · {it.get('name') or it.get('category') or cid}", raster_kind="dem", tier="distribution",
        derivation={"inputs": [], "dtc_kind": "format_conversion" if external else G.DTC_INTERPOLATION,
                    "technique": ("the imported raster written as GeoTIFF" if external else
                                  "regularized spline with tension" if it.get("method") == "rst"
                                  else "inverse distance weighting"),
                    "parameters": params, "software": sw, "author": author, "at": at,
                    "name": f"DEM · {it.get('name') or cid}"})
    G.set_result(graph, cid, dem=got["resource_id"])
    return {"resource_id": got["resource_id"], "process_id": got["process_id"], "path": out_path,
            "grid": {k: grid[k] for k in ("origin", "cell", "nx", "ny")}, "warnings": got["warnings"]}


def palaeo_contours(graph: Any, node_id: str, out_path: str, *, interval: float = 1.0,
                    base: float = 0.0, base_dir: Optional[str] = None, url: Optional[str] = None,
                    author: Optional[str] = None, at: Optional[str] = None) -> Dict[str, Any]:
    """«Contour lines…»: the contours of the DEM every ``interval`` metres —
    a layer DERIVED from the raster (s3Dgraphy's
    :func:`s3dgraphy.gis.landscape.add_contours`: a GeoJSON, a ``gis_layer``,
    the DTC step ``vectorization``). The DEM must have been written."""
    from s3dgraphy.gis.geotiff import read_band  # noqa: PLC0415
    from s3dgraphy.gis.landscape import add_contours  # noqa: PLC0415
    dem = G.dem_of(graph, node_id)
    if dem is None:
        raise ValueError("export the DEM first: the contours are derived from the raster")
    dn = graph.find_node_by_id(dem)
    d = dn.data if isinstance(getattr(dn, "data", None), dict) else {}
    rel = getattr(dn, "url", None) or d.get("url") or ""
    path = rel if os.path.isabs(rel) else os.path.join(base_dir or "", rel)
    band = read_band(path)
    it = G.interpolation_of(graph, G.combiner_of(graph, node_id)) or {}
    return add_contours(graph, dem, band["rows"], band["info"]["affine"], interval=float(interval), out_path=out_path,
                        crs=it.get("crs") or d.get("crs"), nodata=band.get("nodata"), base=base,
                        url=url or os.path.basename(out_path),
                        name=f"{it.get('name') or 'Paleosuperficie'} · curve {float(interval):g} m",
                        author=author, at=at)


def to_scene(graph: Any, e: float, n: float, h: float) -> List[float]:
    """A point of the graph's CRS [E, N, H] in the scene-local glTF frame
    (Y up, -Z north): the inverse of
    :func:`s3dgraphy.annotation.reading.position_in_crs`."""
    from s3dgraphy.api import _geo_anchor  # noqa: PLC0415
    a = _geo_anchor(graph)
    de, dn = e - a["shift_x"], n - a["shift_y"]
    t = math.radians(float(a.get("rotation") or 0.0))
    east = de * math.cos(t) - dn * math.sin(t)
    north = de * math.sin(t) + dn * math.cos(t)
    return [east, h - a["shift_z"], -north]


def surface_mesh(graph: Any, node_id: str, out_path: str, *, base_dir: Optional[str] = None,
                 url: Optional[str] = None, author: Optional[str] = None, at: Optional[str] = None,
                 max_cells: int = 90000) -> Dict[str, Any]:
    """The MESH of the palaeosurface — the proxy of the USV/s: the DEM's grid
    triangulated (:func:`quote_core.grid_triangles`) in the scene-local glTF
    frame, written as a .glb and made the unit's geometry through the grammar
    (:func:`s3dgraphy.paleosurface.attach_mesh`: an earlier mesh is
    replaced; DTC ``format_conversion`` from the DEM). ``{unit_id,
    resource_id, process_id, triangles, path}``."""
    from s3dgraphy.api import _geo_anchor  # noqa: PLC0415
    from s3dgraphy.geometry.gltf import _glb  # noqa: PLC0415
    cid = G.combiner_of(graph, node_id)
    it = G.interpolation_of(graph, cid) if cid else None
    if not it:
        raise ValueError(f"{node_id!r} has no interpolation")
    node = graph.find_node_by_id(node_id)
    uid = node_id if node is not None and getattr(node, "node_type", "") != "combiner" else G.unit_of(graph, cid)
    anchor = _geo_anchor(graph)
    gcrs = f"EPSG:{anchor['epsg']}" if anchor.get("epsg") else None
    if not gcrs:
        raise ValueError("the graph is not georeferenced: the mesh has no frame to be written in")
    if it.get("crs") and G._epsg(it["crs"]) != anchor["epsg"]:
        raise ValueError(f"the surface is in {it['crs']}, the graph in {gcrs}: reproject first")
    grid = C.resample(full_surface(graph, cid, base_dir=base_dir), max_cells=max_cells)
    nx, ny, c = int(grid["nx"]), int(grid["ny"]), float(grid["cell"])
    tris = C.grid_triangles(grid, lambda x, y, h: to_scene(graph, x, y, h))
    if not tris:
        raise ValueError("the surface has no cell with four heights")
    data = _glb([(4, tris)], name=str(getattr(graph.find_node_by_id(uid), "name", uid) or uid),
                extras={"palaeosurface": cid, "crs": gcrs, "frame": "scene-local (GeoPosition shift)"})
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(data)
    rel = url or (os.path.relpath(out_path, base_dir) if base_dir else os.path.basename(out_path))
    dem = G.dem_of(graph, cid)
    got = G.attach_mesh(graph, uid, rel, checksum="sha256:" + hashlib.sha256(data).hexdigest(), size_bytes=len(data),
                        inputs=[dem] if dem else [], technique="grid triangulation (two triangles per cell)",
                        parameters={"cell_m": c, "nx": nx, "ny": ny, "triangles": len(tris) // 3,
                                    "frame": "scene-local", "crs": gcrs},
                        software=_software(), author=author, at=at,
                        name=f"Mesh · {it.get('name') or cid}")
    return {**got, "triangles": len(tris) // 3, "path": out_path, "url": rel}


# ── the carta degli interri (MICRO-PT13) ─────────────────────────────────────

def thickness_grid(graph: Any, top: str, bottom: str, *, base_dir: Optional[str] = None) -> Dict[str, Any]:
    """The THICKNESS between two palaeosurfaces, top − bottom, on the grid of
    ``top``: the bottom evaluated EXACTLY at the nodes when computed here,
    bilinear on its raster when imported; no value where either has none (no
    extrapolation). ``{origin, cell, nx, ny, z, min, max, mean, cells}``."""
    tg = full_surface(graph, top, base_dir=base_dir)
    bg = full_surface(graph, bottom, base_dir=base_dir)
    if tg is None or bg is None:
        raise ValueError("both palaeosurfaces must have a surface (an interpolation or a raster)")
    nx, ny, c = int(tg["nx"]), int(tg["ny"]), float(tg["cell"])
    o = tg["origin"]
    idx, xy = [], []
    for j in range(ny):
        for i in range(nx):
            a = tg["z"][j * nx + i]
            x, y = o[0] + i * c, o[1] + j * c
            if a is None or C.sample(bg, x, y) is None:
                continue
            idx.append(j * nx + i)
            xy.append([x, y])
    hb = surface_at(graph, bottom, xy, base_dir=base_dir) if xy else []
    z: List[Optional[float]] = [None] * (nx * ny)
    for k, h in zip(idx, hb):
        if h is not None and math.isfinite(h):
            z[k] = round(tg["z"][k] - h, 3)
    vals = [v for v in z if v is not None]
    return {"origin": [float(o[0]), float(o[1])], "cell": c, "nx": nx, "ny": ny, "z": z,
            "min": min(vals) if vals else None, "max": max(vals) if vals else None,
            "mean": round(sum(vals) / len(vals), 3) if vals else None, "cells": len(vals)}


def write_burial_map(graph: Any, top: str, bottom: str, out_dir: str, *, step: float = DEFAULT_CLASS_STEP,
                     start: float = 0.0, name: Optional[str] = None, stem: Optional[str] = None,
                     base_dir: Optional[str] = None, rel_dir: str = CHAIN_FOLDER, formats: Sequence[str] = ("gpkg", "geojson"),
                     author: Optional[str] = None, at: Optional[str] = None) -> Dict[str, Any]:
    """«Carta degli interri…» (MICRO-PT13): the thickness between two
    palaeosurfaces as the OUTPUT OF A COMBINER (s3Dgraphy's
    :func:`~s3dgraphy.paleosurface.declare_burial_map`): its RASTER
    (GeoTIFF float32, raster kind ``thickness``, DTC ``map_algebra`` from the
    two DEMs) and its CLASSES every ``step`` metres as polygons (GeoPackage
    and GeoJSON, DTC ``classification``), the descriptor ``data.burial_map``.
    ``{combiner_id, raster_id, classes, grid, stats, classes_rows,
    process_ids, path, warnings}``."""
    from s3dgraphy.gis.geopackage import write_gpkg_polygons, write_polygons_geojson  # noqa: PLC0415
    from s3dgraphy.gis.geotiff import write_geotiff  # noqa: PLC0415
    tc, bc = G.combiner_of(graph, top), G.combiner_of(graph, bottom)
    ti = G.interpolation_of(graph, tc) if tc else None
    bi = G.interpolation_of(graph, bc) if bc else None
    if not ti or not bi:
        raise ValueError("top and bottom must be palaeosurfaces (a USV/s produced by an interpolation, or its combiner)")
    if tc == bc:
        raise ValueError("top and bottom are the same surface")
    if ti.get("crs") and bi.get("crs") and G._epsg(ti["crs"]) != G._epsg(bi["crs"]):
        raise ValueError(f"the two surfaces are in {ti['crs']} and {bi['crs']}: reproject first")
    grid = thickness_grid(graph, tc, bc, base_dir=base_dir)
    if not grid["cells"]:
        raise ValueError("the two surfaces do not overlap: no thickness to map")
    bm = G.declare_burial_map(graph, tc, bc, name=name)
    cid, crs, tname, bname = bm["combiner_id"], bm["crs"], bm["top_name"], bm["bottom_name"]
    label = bm["label"]
    stem = stem or f"interri_{bm['key']}"
    os.makedirs(out_dir, exist_ok=True)
    warnings: List[str] = []
    sw = _software()
    # ── the raster
    tif = os.path.join(out_dir, f"{stem}.tif")
    rows, aff = C.grid_rows(grid)
    write_geotiff(tif, rows, affine=aff, epsg=G._epsg(crs), nodata=NODATA)
    inputs = [d for d in (G.dem_of(graph, tc), G.dem_of(graph, bc)) if d]
    got = G.declare_output(
        graph, cid, tif, url=f"{rel_dir}/{stem}.tif" if rel_dir else os.path.basename(tif), crs=crs,
        name=f"Interri · {tname} – {bname}", raster_kind="thickness", tier="distribution",
        derivation={"inputs": inputs, "dtc_kind": G.DTC_MAP_ALGEBRA, "technique": "thickness: top − bottom",
                    "parameters": {"expression": "top − bottom", "top": tc, "bottom": bc, "crs": crs,
                                   "grid": {k: grid[k] for k in ("origin", "cell", "nx", "ny")},
                                   "bottom_evaluated": "bilinear on its raster" if bm["bottom_external"]
                                   else "exactly at the nodes (computed here)"},
                    "software": sw, "author": author, "at": at, "name": f"Interri · {tname} – {bname}"})
    rid = got["resource_id"]
    warnings += got["warnings"]
    pids = [got["process_id"]]
    # ── the classes, a vector layer
    rows_c = C.class_polygons(grid, step=step, start=start)
    feats = [{"polygons": r["polygons"],
              "properties": {"class": int(r["class"]), "lo_m": r["lo"], "hi_m": r["hi"], "label": r["label"],
                             "area_m2": float(r["area_m2"])}} for r in rows_c]
    fields = [("class", "INTEGER"), ("lo_m", "REAL"), ("hi_m", "REAL"), ("label", "TEXT"), ("area_m2", "REAL")]
    out_cls: Dict[str, str] = {}
    for fmt in formats:
        fn = f"{stem}_classi_{step:g}m.{fmt}"
        fp = os.path.join(out_dir, fn)
        if fmt == "gpkg":
            write_gpkg_polygons(fp, f"interri_classi_{step:g}m".replace(".", "_"), feats, epsg=G._epsg(crs), fields=fields,
                                description=label, overwrite=True)
        elif fmt == "geojson":
            write_polygons_geojson(fp, feats, crs, name=f"{label} · classi {step:g} m")
        else:
            raise ValueError(f"format {fmt!r}: gpkg · geojson")
        g2 = G.declare_output(
            graph, cid, fp, url=f"{rel_dir}/{fn}" if rel_dir else fn, crs=crs,
            name=f"Interri · classi {step:g} m ({fmt})", feature_key="class", tier="distribution",
            derivation={"inputs": [rid], "dtc_kind": "classification",
                        "technique": f"classes every {step:g} m from {start:g} m, cells merged into polygons",
                        "parameters": {"step_m": float(step), "start_m": float(start), "classes": len(rows_c),
                                       "format": fmt},
                        "software": sw, "author": author, "at": at, "name": f"Interri · classi {step:g} m ({fmt})"})
        warnings += g2["warnings"]
        pids.append(g2["process_id"])
        out_cls[fmt] = g2["resource_id"]
    stats = {k: grid[k] for k in ("min", "max", "mean", "cells")}
    desc = G.set_burial_map(graph, cid, {
        "top": tc, "bottom": bc, "top_unit": bm["top_unit"], "bottom_unit": bm["bottom_unit"],
        "crs": crs, "grid": {k: grid[k] for k in ("origin", "cell", "nx", "ny")}, "stats": stats,
        "classes": {"step": float(step), "start": float(start),
                    "rows": [{k: r[k] for k in ("class", "lo", "hi", "label", "cells", "area_m2")} for r in rows_c]},
        "ramp": list(G.BURIAL_RAMP), "software": sw,
        "result": {"raster": rid, "classes_gpkg": out_cls.get("gpkg"), "classes_geojson": out_cls.get("geojson")},
    }, author=author, at=at)
    return {"combiner_id": cid, "raster_id": rid, "classes": out_cls, "grid": desc["grid"],
            "stats": stats, "classes_rows": desc["classes"]["rows"], "process_ids": pids,
            "path": tif, "warnings": warnings}


def thickness_check(graph: Any, bottom: str, *, field: str = "ATTGEO", base_dir: Optional[str] = None,
                    tolerance: float = 0.05) -> Dict[str, Any]:
    """The CONTROL of the carta degli interri «present – not anthropic» on the
    boreholes (MICRO-PT12/PT13): at each borehole whose document kept
    ``field`` (ATTGEO), the thickness the map gives — the collar minus the
    palaeosurface ``bottom`` there, evaluated exactly — against the table:
    ``map = table`` where the bottom's reading is a PQ1 (``equal``), ``map ≥
    table`` elsewhere (``at_least``: the value is a minimum). ``status`` ok ·
    to_verify; diff = map − table."""
    cid = G.combiner_of(graph, bottom)
    it = G.interpolation_of(graph, cid) if cid else None
    if not it:
        raise ValueError(f"{bottom!r} has no interpolation")
    cited_spots = G.points_of(graph, it["cited"])
    cited_docs = {s["document"] for s in cited_spots}
    cat = it.get("category") or next((s.get("category") for s in cited_spots if s.get("category")), None)
    rows = []
    pos: Dict[str, List[float]] = {}
    code_of: Dict[str, Optional[str]] = {}
    for s in G.spot_heights(graph):
        if s["document"] and s["document"] not in pos:
            pos[s["document"]] = s["position"]
        if s["document"] and cat is not None and s.get("category") == cat:
            # the code of the bottom's reading in this borehole (a PQ1 wins)
            if code_of.get(s["document"]) != "PQ1":
                code_of[s["document"]] = s.get("code")
    from s3dgraphy import readings as R  # noqa: PLC0415
    rix = R.index(graph)
    for n in graph.nodes:
        if getattr(n, "node_type", "") != "document":
            continue
        # MICRO-PT18: the collar and the kept fields are the document's
        # properties (its head); a file before PT18 still has them in data
        head = R.head_of(graph, n.node_id, index=rix)
        d = n.data if isinstance(getattr(n, "data", None), dict) else {}
        if head is not None:
            val = head["fields"].get(field)
            collar = head["position"][2]
        else:
            val = ((d.get(G.BOREHOLE_KEY) or {}).get("fields") or {}).get(field)
            collar = d.get(G.COLLAR_KEY)
        if not isinstance(val, (int, float)) or not val or collar is None or n.node_id not in pos:
            continue
        rows.append({"document": n.node_id, "name": getattr(n, "name", None), "table": float(val),
                     "collar": float(collar), "xy": pos[n.node_id], "cited": n.node_id in cited_docs,
                     "code": code_of.get(n.node_id)})
    hs = surface_at(graph, cid, [r["xy"] for r in rows], base_dir=base_dir)
    out = []
    for r, h in zip(rows, hs):
        if h is None:
            continue
        mp = r["collar"] - h
        diff = mp - r["table"]
        bound = "equal" if (r["cited"] or r["code"] == "PQ1") else "at_least"
        ok = abs(diff) <= tolerance if bound == "equal" else diff >= -tolerance
        out.append({"document": r["document"], "name": r["name"], "table": round(r["table"], 3),
                    "map": round(mp, 3), "diff": round(diff, 3), "cited": r["cited"], "code": r["code"],
                    "bound": bound, "status": "ok" if ok else "to_verify"})
    diffs = [o["diff"] for o in out]
    eq = [o for o in out if o["bound"] == "equal"]
    al = [o for o in out if o["bound"] == "at_least"]
    cited = [o["diff"] for o in out if o["cited"]]
    return {"field": field, "bottom": G.unit_of(graph, cid), "category": cat, "n": len(out),
            "mean_diff": round(sum(diffs) / len(diffs), 4) if diffs else None,
            "max_abs": round(max(abs(v) for v in diffs), 4) if diffs else None,
            "within": sum(1 for v in diffs if abs(v) <= tolerance),
            "cited": {"n": len(cited), "max_abs": round(max(abs(v) for v in cited), 4) if cited else None,
                      "within": sum(1 for v in cited if abs(v) <= tolerance)},
            "equal": {"n": len(eq), "max_abs": round(max(abs(o["diff"]) for o in eq), 4) if eq else None,
                      "within": sum(1 for o in eq if o["status"] == "ok")},
            "at_least": {"n": len(al), "ok": sum(1 for o in al if o["status"] == "ok"),
                         "to_verify": sum(1 for o in al if o["status"] == "to_verify"),
                         "min_diff": round(min(o["diff"] for o in al), 4) if al else None},
            "tolerance": tolerance, "rows": out}


__all__ = [
    "DEFAULT_ADMITTED", "METHODS", "DEFAULT_TENSION", "NORMALIZATIONS", "DEFAULT_NORMALIZATION", "GRASS_NPMIN",
    "NODATA", "CHAIN_FOLDER", "DEFAULT_CLASS_STEP", "RESIDUAL_TOLERANCE", "TOLERANCE_KEY", "declared_tolerance",
    "SurfaceRefused",
    "write_interpolation", "calibrate_combiner", "read_raster", "import_surface", "surface_of", "full_surface",
    "surface_at", "export_dem", "palaeo_contours", "to_scene", "surface_mesh", "thickness_grid",
    "write_burial_map", "thickness_check", "residuals",
]
