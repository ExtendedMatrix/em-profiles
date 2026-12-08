# -*- coding: utf-8 -*-
"""quote_core.surface — the numbers of a palaeosurface (GPL-3.0-or-later).

Moved here from ``s3dgraphy.paleosurface`` (MICRO-PT9, PT12, PT13) by
MICRO-PT17 (E.D., 8 Dec 2026: «s3Dgraphy … interagire con i dati e fornire
il knowledge graph … Tutto il resto non deve stare lì»). The code is the same
line for line: the same points give the same grid, the same cross-validation,
the same calibration curve (the Amba Aradam bench before / after, report
PT17).

* the regularized spline with tension (Mitasova & Mitas 1993, what GRASS
  ``v.surf.rst`` solves): :func:`rst_basis`, :func:`dnorm`, :func:`phi_of`,
  the fitted model :class:`Model` (``_Model``);
* IDW;
* the grid: :func:`grid_spec`, :func:`interpolate` (by polygon too),
  :func:`sample` (bilinear), :func:`resample`, :func:`grid_rows`;
* the checks: :func:`cross_validate` (k folds, seeded), :func:`check_limits`
  (PQ2 / PQ3 against the surface), :func:`calibrate_tension` (the error /
  tension curve on a reference, golden section);
* the carta degli interri as a render: :func:`fill_map`;
* the rasters computed elsewhere: :func:`read_ascii_grid`,
  :func:`raster_from_band` (a GeoTIFF band read by the host).

Pure Python + numpy: **no s3dgraphy, no bpy**. A spot height here is a plain
dict (``position``, ``z``, ``relation``…, as ``s3dgraphy.paleosurface.
spot_heights`` gives it): this module never reads a graph.
"""
from __future__ import annotations

import math
import os
import random
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

EULER = 0.5772156649015329

METHODS = ("rst", "idw")
#: the default tension of the RST: 1800, the value E.D. used in 2011 with
#: v.surf.rst on Amba Aradam (E.D. 8 Dec 2026), normalised AS GRASS DOES
#: (:data:`DEFAULT_NORMALIZATION`). MICRO-PT9 had 200 in the «scale» form.
DEFAULT_TENSION = 1800.0
#: HOW the tension becomes a length (MICRO-PT12, checked on GRASS's source,
#: vector/v.surf.rst/main.c and lib/rst/interp_float):
#:   ``grass`` — v.surf.rst's default: the coordinates are divided by
#:   dnorm = sqrt(Δx · Δy · npmin / N) (the data's box, npmin 300, N points)
#:   and the tension is used as it is, so it acts as φ = tension / dnorm per
#:   metre;
#:   ``scale`` — v.surf.rst ``-t`` («scale dependent tension»: tension ·
#:   dnorm / 1000 on the normalised data, dnorm cancels): φ = tension / 1000
#:   per metre. What MICRO-PT9 wrote: a combiner with no ``normalization``
#:   is read as ``scale``, so its surface does not move.
NORMALIZATIONS = ("grass", "scale")
DEFAULT_NORMALIZATION = "grass"
#: v.surf.rst's npmin default (the points of a segment), part of dnorm
GRASS_NPMIN = 300
#: the value written where a grid has no height (GeoTIFF nodata)
NODATA = -9999.0


# ── numbers: the interpolation ───────────────────────────────────────────────

def _np():
    try:
        import numpy as np  # noqa: PLC0415
    except ImportError as exc:  # pragma: no cover - the venv has numpy
        raise RuntimeError("the interpolation needs numpy: pip install 's3dgraphy[geo]'") from exc
    return np


def _e1(x):
    """The exponential integral E1 for x > 0 (numpy array): the series below
    1, the continued fraction above (Numerical Recipes, expint n = 1)."""
    np = _np()
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    small = x <= 1.0
    if small.any():
        xs = x[small]
        s = np.zeros_like(xs)
        term = np.ones_like(xs)
        for k in range(1, 40):
            term = term * (-xs) / k
            s = s + term / k
        out[small] = -EULER - np.log(xs) - s
    big = (~small) & (x < 700)
    if big.any():
        xl = x[big]
        b = xl + 1.0
        c = np.full_like(xl, 1e300)
        d = 1.0 / b
        h = d.copy()
        for i in range(1, 80):
            a = -float(i * i)
            b = b + 2.0
            d = 1.0 / (a * d + b)
            c = b + a / c
            h = h * (c * d)
        out[big] = h * np.exp(-xl)
    return out


def rst_basis(r, phi: float):
    """The radial basis of the regularized spline with tension in 2D
    (Mitasova & Mitas 1993 — what GRASS ``v.surf.rst`` solves):
    R(r) = −[E1(ρ) + ln ρ + C_E], ρ = (φ r / 2)², R(0) = 0."""
    np = _np()
    r = np.asarray(r, dtype=float)
    rho = (phi * r / 2.0) ** 2
    out = np.zeros_like(rho)
    pos = rho > 1e-300
    out[pos] = -(_e1(rho[pos]) + np.log(rho[pos]) + EULER)
    return out


def dnorm(points: Sequence[Sequence[float]], npmin: int = GRASS_NPMIN) -> float:
    """v.surf.rst's normalisation length: sqrt(Δx · Δy · npmin / N) on the
    points' box (main.c: ``dnorm = sqrt((deltx * delty * KMIN) / NPOINT)``,
    KMIN = npmin). A box with no area (points on a line) falls back on the
    larger side squared."""
    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]
    dx, dy = (max(xs) - min(xs)) if xs else 0.0, (max(ys) - min(ys)) if ys else 0.0
    area = dx * dy if dx > 0 and dy > 0 else max(dx, dy, 1.0) ** 2
    return math.sqrt(area * float(npmin) / max(len(points), 1))


def _phi(tension: float, normalization: str = "scale", points: Optional[Sequence[Sequence[float]]] = None,
         npmin: int = GRASS_NPMIN) -> float:
    """φ, the tension per metre the basis uses (ρ = (φ r / 2)²):
    ``tension / dnorm`` (``grass``) or ``tension / 1000`` (``scale``, -t)."""
    t = max(float(tension), 1e-9)
    if normalization == "grass":
        if not points:
            raise ValueError("the grass normalisation needs the points (dnorm)")
        return t / dnorm(points, npmin)
    if normalization != "scale":
        raise ValueError(f"normalization {normalization!r}: one of {', '.join(NORMALIZATIONS)}")
    return t / 1000.0


def phi_of(params: Dict[str, Any], points: Sequence[Sequence[float]]) -> float:
    """The φ of a combiner's parameters on its points (``normalization``
    absent = ``scale``, the form MICRO-PT9 wrote)."""
    return _phi(params.get("tension", DEFAULT_TENSION), params.get("normalization") or "scale",
                _dedupe(points), int(params.get("npmin", GRASS_NPMIN)))


def _dedupe(points: Sequence[Sequence[float]], tol: float = 0.01) -> List[Tuple[float, float, float]]:
    """Points on the same spot (within ``tol`` m) become one, their mean."""
    cells: Dict[Tuple[int, int], List[Tuple[float, float, float]]] = {}
    for p in points:
        k = (round(p[0] / tol), round(p[1] / tol))
        cells.setdefault(k, []).append((float(p[0]), float(p[1]), float(p[2])))
    return [(sum(q[0] for q in v) / len(v), sum(q[1] for q in v) / len(v), sum(q[2] for q in v) / len(v))
            for v in cells.values()]


class _Model:
    """A fitted interpolator: ``predict(xs, ys)``."""

    def __init__(self, points: Sequence[Sequence[float]], method: str, params: Dict[str, Any]):
        np = _np()
        if method not in METHODS:
            raise ValueError(f"method {method!r}: one of {', '.join(METHODS)}")
        pts = _dedupe(points)
        if not pts:
            raise ValueError("no point to interpolate")
        self.method = method
        self.params = params
        self.P = np.array(pts, dtype=float)
        # a local origin: the numbers stay small (Gauss-Boaga is 2.3e6 m)
        self.o = self.P[:, :2].mean(axis=0)
        self.xy = self.P[:, :2] - self.o
        self.z = self.P[:, 2]
        if method == "rst":
            n = len(pts)
            # «_phi» fixed by the cross-validation: every fold keeps the φ of
            # the whole set (dnorm is the data's, not the fold's)
            phi = float(params["_phi"]) if params.get("_phi") else phi_of(params, pts)
            self.phi = phi
            if n == 1:
                self.lam = np.zeros(1)
                self.a0 = float(self.z[0])
                return
            d = np.sqrt(((self.xy[:, None, :] - self.xy[None, :, :]) ** 2).sum(-1))
            A = np.zeros((n + 1, n + 1))
            A[:n, :n] = rst_basis(d, phi) + np.eye(n) * float(params.get("smooth", 0.0))
            A[:n, n] = 1.0
            A[n, :n] = 1.0
            rhs = np.concatenate([self.z, [0.0]])
            try:
                sol = np.linalg.solve(A, rhs)
            except np.linalg.LinAlgError:
                sol = np.linalg.lstsq(A, rhs, rcond=None)[0]
            self.lam = sol[:n]
            self.a0 = float(sol[n])

    def predict(self, xs, ys, chunk: int = 4096):
        np = _np()
        X = np.column_stack([np.asarray(xs, dtype=float) - self.o[0], np.asarray(ys, dtype=float) - self.o[1]])
        out = np.empty(len(X))
        with np.errstate(all="ignore"):  # Accelerate's matmul warns on finite data (numpy 2.0, macOS)
            self._fill(out, X, chunk)
        return out

    def _fill(self, out, X, chunk):
        np = _np()
        for i in range(0, len(X), chunk):
            q = X[i:i + chunk]
            d = np.sqrt(((q[:, None, :] - self.xy[None, :, :]) ** 2).sum(-1))
            if self.method == "rst":
                out[i:i + chunk] = self.a0 + rst_basis(d, self.phi) @ self.lam
            else:
                p = float(self.params.get("power", 2.0))
                exact = d < 1e-9
                w = 1.0 / np.maximum(d, 1e-9) ** p
                v = (w @ self.z) / w.sum(axis=1)
                hit = exact.any(axis=1)
                if hit.any():
                    v[hit] = self.z[exact[hit].argmax(axis=1)]
                out[i:i + chunk] = v


#: how far a surface may miss a point it was given and still pass on it (m): the
#: heights are written to the millimetre (MICRO-PT21, E.D. 8 Dec 2026: «niente
#: superficie che non rispetta i punti»)
RESIDUAL_TOLERANCE = 1e-3


def residuals_on_points(points: Sequence[Sequence[float]], method: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """THE SURFACE ON ITS OWN POINTS (MICRO-PT21): the model fitted on
    ``points`` evaluated at each of them, minus its height. ``{residuals
    [float | None], max_abs, worst (index | None), coincident [index]}`` —
    the points that share a spot (within 1 cm) with a DIFFERENT height cannot
    both be passed through (the model takes their mean): they are listed in
    ``coincident`` and left out of ``max_abs``."""
    np = _np()
    if not points:
        return {"residuals": [], "max_abs": 0.0, "worst": None, "coincident": []}
    m = _Model(points, method, params)
    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]
    h = m.predict(np.array(xs), np.array(ys))
    cells: Dict[Tuple[int, int], List[int]] = {}
    for i, p in enumerate(points):
        cells.setdefault((round(p[0] / 0.01), round(p[1] / 0.01)), []).append(i)
    coincident = sorted(i for v in cells.values() if len(v) > 1 and len({round(float(points[j][2]), 6) for j in v}) > 1
                        for i in v)
    res: List[Optional[float]] = []
    worst, mx = None, 0.0
    for i, p in enumerate(points):
        r = float(h[i]) - float(p[2]) if math.isfinite(float(h[i])) else float("inf")
        res.append(r if math.isfinite(r) else None)
        if i in coincident:
            continue
        a = abs(r)
        if worst is None or a > mx:
            worst, mx = i, a
    return {"residuals": res, "max_abs": mx, "worst": worst, "coincident": coincident}


def min_passing_tension(points: Sequence[Sequence[float]], params: Dict[str, Any], *,
                        tolerance: float = RESIDUAL_TOLERANCE, factor: float = 1.25,
                        steps: int = 60) -> Optional[float]:
    """The SMALLEST TENSION, going up from ``params['tension']`` by ``factor``,
    whose RST with these parameters passes on every point within
    ``tolerance`` (two significant figures, rounded up, checked again). None
    when none passes within ``steps`` steps. A higher tension makes the dense
    system better conditioned (MICRO-PT19 §5)."""
    t = float(params.get("tension", DEFAULT_TENSION))
    for _ in range(steps):
        t *= factor
        q = dict(params, tension=t)
        if residuals_on_points(points, "rst", q)["max_abs"] <= tolerance:
            e = 10 ** (math.floor(math.log10(t)) - 1)
            nice = math.ceil(t / e) * e
            for cand in (nice, t):
                if residuals_on_points(points, "rst", dict(params, tension=cand))["max_abs"] <= tolerance:
                    return float(round(cand, 6))
    return None


def _point_in_ring(x: float, y: float, ring: Sequence[Sequence[float]]) -> bool:
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-300) + xi:
            inside = not inside
        j = i
    return inside


def _in_polygon(x: float, y: float, poly: Sequence[Sequence[Sequence[float]]]) -> bool:
    """``poly`` = [outer ring, holes…]."""
    if not poly or not _point_in_ring(x, y, poly[0]):
        return False
    return not any(_point_in_ring(x, y, h) for h in poly[1:])


def grid_spec(points: Sequence[Sequence[float]], *, cell: Optional[float] = None,
              pad: Optional[float] = None, bbox: Optional[Sequence[float]] = None,
              max_cells: int = 90000) -> Dict[str, Any]:
    """The grid the surface is computed on: the points' box (or ``bbox``)
    widened by ``pad`` (default: 5 % of the larger side, at least one cell),
    ``cell`` (default: the larger side / 150), coarsened until the grid has at
    most ``max_cells`` nodes."""
    if bbox is None:
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        bbox = (min(xs), min(ys), max(xs), max(ys))
    x0, y0, x1, y1 = [float(v) for v in bbox]
    side = max(x1 - x0, y1 - y0, 1.0)
    c = float(cell) if cell else side / 150.0
    p = float(pad) if pad is not None else max(side * 0.05, c)
    x0, y0, x1, y1 = x0 - p, y0 - p, x1 + p, y1 + p
    while True:
        nx = int(math.floor((x1 - x0) / c)) + 1
        ny = int(math.floor((y1 - y0) / c)) + 1
        if nx * ny <= max_cells:
            break
        c *= 1.25
    return {"origin": [x0, y0], "cell": c, "nx": nx, "ny": ny}


def interpolate(points: Sequence[Sequence[float]], *, method: str = "rst",
                params: Optional[Dict[str, Any]] = None, grid: Optional[Dict[str, Any]] = None,
                polygons: Optional[Sequence[Dict[str, Any]]] = None, crs: Optional[str] = None,
                **grid_kw: Any) -> Dict[str, Any]:
    """The surface through ``points`` ([[x, y, z]]) on a regular grid.

    ``method`` ``rst`` (regularized spline with tension, params ``tension``,
    ``smooth`` — smooth 0 = the surface PASSES on the points) or ``idw``
    (``power``). ``polygons`` ([{id, rings}]) splits the area: one model per
    polygon with only its points, nothing outside every polygon (the
    elevation models SEPARATED by polygon of Demetrescu & Fontana 2011).

    ``{origin, cell, nx, ny, z (row-major from the south-west, None outside),
    method, params, crs, n, polygons: [{id, n}], outside}``."""
    np = _np()
    params = dict(params or {})
    if method == "rst":
        params.setdefault("tension", DEFAULT_TENSION)
        params.setdefault("smooth", 0.0)
        params.setdefault("normalization", DEFAULT_NORMALIZATION)
    else:
        params.setdefault("power", 2.0)
    g = dict(grid) if grid else grid_spec(points, **grid_kw)
    nx, ny, c = int(g["nx"]), int(g["ny"]), float(g["cell"])
    gx = g["origin"][0] + np.arange(nx) * c
    gy = g["origin"][1] + np.arange(ny) * c
    XX, YY = np.meshgrid(gx, gy)
    xs, ys = XX.ravel(), YY.ravel()
    z = np.full(len(xs), np.nan)
    per_poly, outside = [], []
    if polygons:
        assigned = set()
        for poly in polygons:
            rings = poly.get("rings") or []
            mine = [p for i, p in enumerate(points) if _in_polygon(p[0], p[1], rings)]
            for i, p in enumerate(points):
                if _in_polygon(p[0], p[1], rings):
                    assigned.add(i)
            per_poly.append({"id": poly.get("id"), "n": len(mine)})
            if not mine:
                continue
            m = _Model(mine, method, params)
            inside = np.array([_in_polygon(x, y, rings) for x, y in zip(xs, ys)])
            if inside.any():
                z[inside] = m.predict(xs[inside], ys[inside])
        outside = [i for i in range(len(points)) if i not in assigned]
    else:
        m = _Model(points, method, params)
        z = m.predict(xs, ys)
    zl = [None if not math.isfinite(v) else round(float(v), 4) for v in z]
    # STABILITY: how far the surface goes beyond the heights it was given; more
    # than the data's own range = the system was ill-conditioned (a tension
    # too low with smoothing 0, two holes a metre apart with metres between)
    zs_ = [p[2] for p in points]
    lo, hi = min(zs_), max(zs_)
    gv = [v for v in zl if v is not None]
    over = max(0.0, (max(gv) - hi) if gv else 0.0, (lo - min(gv)) if gv else 0.0)
    return {"origin": [float(g["origin"][0]), float(g["origin"][1])], "cell": c, "nx": nx, "ny": ny, "z": zl,
            "method": method, "params": params, "crs": crs, "n": len(_dedupe(points)),
            "polygons": per_poly, "outside": outside, "overshoot_m": round(over, 3),
            "unstable": over > max(hi - lo, 1.0)}


def sample(grid: Dict[str, Any], x: float, y: float) -> Optional[float]:
    """The grid's height at (x, y), bilinear; None outside or on no data."""
    c = float(grid["cell"])
    fx = (x - grid["origin"][0]) / c
    fy = (y - grid["origin"][1]) / c
    nx, ny = int(grid["nx"]), int(grid["ny"])
    if fx < 0 or fy < 0 or fx > nx - 1 or fy > ny - 1:
        return None
    i0, j0 = min(int(fx), nx - 2) if nx > 1 else 0, min(int(fy), ny - 2) if ny > 1 else 0
    tx, ty = fx - i0, fy - j0
    z = grid["z"]

    def at(i, j):
        return z[j * nx + i] if 0 <= i < nx and 0 <= j < ny else None
    q = [at(i0, j0), at(i0 + 1, j0), at(i0, j0 + 1), at(i0 + 1, j0 + 1)]
    if any(v is None for v in q):
        near = at(int(round(fx)), int(round(fy)))
        return near
    return (q[0] * (1 - tx) * (1 - ty) + q[1] * tx * (1 - ty) + q[2] * (1 - tx) * ty + q[3] * tx * ty)


def cross_validate(points: Sequence[Sequence[float]], *, method: str = "rst",
                   params: Optional[Dict[str, Any]] = None, k: int = 5, seed: int = 1) -> Dict[str, Any]:
    """The CROSS-VALIDATION of Demetrescu & Fontana 2011 (p. 215): interpolate
    a subset chosen at random and verify that the points left out are coherent
    with it. ``k`` folds (every point left out once), the order shuffled with
    ``seed`` — the same answer every time. ``{k, n, rmse, mae, max_abs, bias,
    residuals: [{i, x, y, z, predicted, residual}]}``; residual = predicted −
    measured."""
    pts = _dedupe(points)
    n = len(pts)
    if n < 3:
        return {"k": 0, "n": n, "rmse": None, "mae": None, "max_abs": None, "bias": None, "residuals": []}
    k = max(2, min(int(k), n))
    params = dict(params or {})
    if method == "rst":
        params.setdefault("tension", DEFAULT_TENSION)
        params.setdefault("smooth", 0.0)
        params.setdefault("normalization", DEFAULT_NORMALIZATION)
        params["_phi"] = phi_of(params, pts)
    order = list(range(n))
    random.Random(seed).shuffle(order)
    res = []
    for f in range(k):
        test = order[f::k]
        train = [pts[i] for i in order if i not in set(test)]
        m = _Model(train, method, params)
        pred = m.predict([pts[i][0] for i in test], [pts[i][1] for i in test])
        for i, pv in zip(test, pred):
            res.append({"i": i, "x": pts[i][0], "y": pts[i][1], "z": pts[i][2],
                        "predicted": round(float(pv), 4), "residual": round(float(pv) - pts[i][2], 4)})
    rs = [r["residual"] for r in res]
    return {"k": k, "n": n, "seed": seed,
            "rmse": round(math.sqrt(sum(r * r for r in rs) / len(rs)), 4),
            "mae": round(sum(abs(r) for r in rs) / len(rs), 4),
            "max_abs": round(max(abs(r) for r in rs), 4),
            "bias": round(sum(rs) / len(rs), 4), "residuals": sorted(res, key=lambda r: r["i"])}

#: the tensions tried by :func:`calibrate_tension` before the refinement
CALIBRATION_TENSIONS = (100.0, 150.0, 200.0, 250.0, 300.0, 400.0, 500.0, 700.0, 900.0, 1000.0,
                        1200.0, 1500.0, 1800.0, 2500.0, 4000.0)



def _errors(d) -> Dict[str, Any]:
    np = _np()
    d = d[np.isfinite(d)]
    if not len(d):
        return {"n": 0, "rmse": None, "mae": None, "bias": None, "p50": None, "p95": None, "max": None}
    a = np.sort(np.abs(d))
    return {"n": int(len(d)), "rmse": round(float(np.sqrt((d * d).mean())), 4), "mae": round(float(a.mean()), 4),
            "bias": round(float(d.mean()), 4), "p50": round(float(a[len(a) // 2]), 4),
            "p95": round(float(a[min(len(a) - 1, int(0.95 * len(a)))]), 4), "max": round(float(a[-1]), 4)}


def calibrate_tension(points: Sequence[Sequence[float]], reference: Sequence[Sequence[float]], *,
                      tensions: Optional[Sequence[float]] = None, normalization: str = DEFAULT_NORMALIZATION,
                      npmin: int = GRASS_NPMIN, smooth: float = 0.0, refine: bool = True, tol: float = 1.0,
                      metric: str = "rmse", reference_name: Optional[str] = None) -> Dict[str, Any]:
    """THE TENSION CALIBRATED on a reference surface (MICRO-PT13): the RST
    through ``points`` with ``smooth`` (0 = the surface PASSES EXACTLY on the
    points, v.surf.rst ``smooth=0``; GRASS's default is 0.1) evaluated at the
    ``reference`` vertices [[x, y, z]] (the contours of 2011: E.D.'s product
    of v.surf.rst), for every tension in ``tensions``; the one that minimises
    ``metric`` (rmse · mae · p50) is refined by golden section to ``tol``.
    ``{metric, normalization, smooth, npmin, dnorm_m, reference: {n, name},
    curve: [{tension, phi_per_m, rmse, mae, bias, p50, p95, max, n,
    refine?}], best}`` — the curve sorted by tension (the ERROR/TENSION
    curve the DTC card draws)."""
    np = _np()
    pts = _dedupe(points)
    if len(pts) < 3:
        raise ValueError("at least 3 points are needed to calibrate")
    R = np.asarray([[float(q[0]), float(q[1]), float(q[2])] for q in reference], dtype=float)
    if not len(R):
        raise ValueError("no reference vertex")
    if metric not in ("rmse", "mae", "p50"):
        raise ValueError("metric: rmse · mae · p50")
    seen: Dict[float, Dict[str, Any]] = {}

    def score(t: float, refined: bool = False) -> Dict[str, Any]:
        t = round(float(t), 3)
        if t not in seen:
            m = _Model(pts, "rst", {"tension": t, "normalization": normalization, "npmin": npmin, "smooth": smooth})
            row = {"tension": t, "phi_per_m": round(float(m.phi), 6),
                   **_errors(m.predict(R[:, 0], R[:, 1]) - R[:, 2])}
            if refined:
                row["refine"] = True
            seen[t] = row
        return seen[t]

    def val(r):
        v = r.get(metric)
        return float("inf") if v is None else v
    grid = sorted({float(t) for t in (tensions or CALIBRATION_TENSIONS) if t > 0})
    for t in grid:
        score(t)
    best = min(seen.values(), key=val)
    if refine and len(grid) >= 2:
        i = grid.index(best["tension"]) if best["tension"] in grid else 0
        a, b = grid[max(0, i - 1)], grid[min(len(grid) - 1, i + 1)]
        g = (math.sqrt(5) - 1) / 2
        c, d = b - g * (b - a), a + g * (b - a)
        for _ in range(40):
            if b - a <= tol:
                break
            if val(score(c, True)) < val(score(d, True)):
                b, d = d, c
                c = b - g * (b - a)
            else:
                a, c = c, d
                d = a + g * (b - a)
        best = min(seen.values(), key=val)
    return {"metric": metric, "normalization": normalization, "smooth": smooth, "npmin": npmin,
            "dnorm_m": round(dnorm(pts, npmin), 3), "reference": {"n": int(len(R)), "name": reference_name},
            "curve": [seen[k] for k in sorted(seen)], "best": dict(best)}


def check_limits(grid: Dict[str, Any], spots: Iterable[Dict[str, Any]], *, tolerance: float = 0.05) -> List[Dict[str, Any]]:
    """The LIMITS verified after (Demetrescu & Fontana 2011): a PQ2 says the
    original interface was HIGHER (> its height), a PQ3 that it is LOWER (<):
    a surface that breaks the limit by more than ``tolerance`` m is «to verify
    with the sounding», with the gap in metres. ``[{extractor, name, code,
    relation, z, surface, gap, status}]`` — status ``ok`` · ``to_verify`` ·
    ``outside`` (no surface there)."""
    out = []
    for s in spots:
        if s.get("relation") not in ("lower_bound", "upper_bound") or s.get("z") is None:
            continue
        zs = sample(grid, s["position"][0], s["position"][1])
        row = {"extractor": s["extractor"], "name": s.get("name"), "code": s.get("code"),
               "relation": s["relation"], "z": s["z"], "surface": None if zs is None else round(zs, 3),
               "gap": None, "status": "outside"}
        if zs is not None:
            gap = (s["z"] - zs) if s["relation"] == "lower_bound" else (zs - s["z"])
            row["gap"] = round(gap, 3)
            row["status"] = "to_verify" if gap > tolerance else "ok"
        out.append(row)
    return out


def fill_map(top: Dict[str, Any], bottom: Dict[str, Any]) -> Dict[str, Any]:
    """The CARTA DEGLI INTERRI (Demetrescu & Fontana 2011): the thickness
    between two palaeosurfaces, ``top − bottom``, on the grid of ``top``
    (``bottom`` sampled). A render mode (``render_modes.fill_map``), not a
    datum. ``{origin, cell, nx, ny, z, min, max}``."""
    nx, ny, c = int(top["nx"]), int(top["ny"]), float(top["cell"])
    z = []
    for j in range(ny):
        for i in range(nx):
            a = top["z"][j * nx + i]
            b = sample(bottom, top["origin"][0] + i * c, top["origin"][1] + j * c)
            z.append(None if a is None or b is None else round(a - b, 3))
    vals = [v for v in z if v is not None]
    return {"origin": list(top["origin"]), "cell": c, "nx": nx, "ny": ny, "z": z,
            "min": min(vals) if vals else None, "max": max(vals) if vals else None}


# ── rasters computed elsewhere ───────────────────────────────────────────────

def read_ascii_grid(path: str) -> Dict[str, Any]:
    """An ESRI ASCII grid (``.asc``, what GRASS ``r.out.ascii`` and QGIS
    write) as a grid of this module. A file with the header and no values (the
    ``surf_geo.asc`` of the Amba Aradam bench) is REFUSED, not read as flat."""
    head: Dict[str, float] = {}
    vals: List[str] = []
    with open(path, "r", encoding="ascii", errors="replace") as fh:
        for line in fh:
            parts = line.split()
            if not parts:
                continue
            key = parts[0].lower()
            if key in ("ncols", "nrows", "xllcorner", "yllcorner", "xllcenter", "yllcenter", "cellsize",
                       "nodata_value", "dx", "dy") and len(parts) == 2 and not vals:
                head[key] = float(parts[1])
            else:
                vals.extend(parts)
    nx, ny = int(head.get("ncols", 0)), int(head.get("nrows", 0))
    c = head.get("cellsize") or head.get("dx")
    if not nx or not ny or not c:
        raise ValueError(f"{os.path.basename(path)}: not an ESRI ASCII grid (ncols / nrows / cellsize missing)")
    if len(vals) < nx * ny:
        raise ValueError(f"{os.path.basename(path)}: the header announces {nx}×{ny} cells and the file holds "
                         f"{len(vals)} values — no surface to read")
    nodata = head.get("nodata_value")
    if "xllcenter" in head:
        x0, y0 = head["xllcenter"], head["yllcenter"]
    else:
        x0, y0 = head.get("xllcorner", 0.0) + c / 2, head.get("yllcorner", 0.0) + c / 2
    z: List[Optional[float]] = [None] * (nx * ny)
    for r in range(ny):  # the file runs from the NORTH row
        j = ny - 1 - r
        for i in range(nx):
            v = float(vals[r * nx + i])
            z[j * nx + i] = None if (nodata is not None and v == nodata) else v
    return {"origin": [x0, y0], "cell": float(c), "nx": nx, "ny": ny, "z": z}



def raster_from_band(rows: Sequence[Sequence[Optional[float]]], affine: Sequence[float],
                     nodata: Optional[float] = None) -> Dict[str, Any]:
    """A raster band (rows from the NORTH, the affine ``[x0, a, 0, y0, 0, e]``
    of the pixel corners, as a GeoTIFF reader gives it) as a grid of this
    module (row-major from the south-west, the nodes at the cell centres)."""
    aff = affine
    ny, nx = len(rows), len(rows[0]) if rows else 0
    c = float(aff[1])
    x0 = float(aff[0]) + c / 2
    ytop = float(aff[3])
    dy = abs(float(aff[5]))
    y0 = ytop - dy * (ny - 1) - dy / 2
    nod = nodata
    z: List[Optional[float]] = [None] * (nx * ny)
    for r in range(ny):
        j = ny - 1 - r
        for i in range(nx):
            v = rows[r][i]
            z[j * nx + i] = None if v is None or (nod is not None and v == nod) or not math.isfinite(v) else float(v)
    return {"origin": [x0, y0], "cell": c, "nx": nx, "ny": ny, "z": z}



def resample(grid: Dict[str, Any], *, max_cells: int = 90000) -> Dict[str, Any]:
    """A grid made coarser (every k-th node) until it has at most
    ``max_cells`` nodes: what the Space draws of a 0.4 m raster."""
    nx, ny = int(grid["nx"]), int(grid["ny"])
    k = 1
    while (nx // k + 1) * (ny // k + 1) > max_cells:
        k += 1
    if k == 1:
        return grid
    xs = list(range(0, nx, k))
    ys = list(range(0, ny, k))
    z = [grid["z"][j * nx + i] for j in ys for i in xs]
    return {**grid, "cell": float(grid["cell"]) * k, "nx": len(xs), "ny": len(ys), "z": z, "step": k}



def grid_rows(grid: Dict[str, Any], nodata: float = NODATA) -> Tuple[List[List[float]], List[float]]:
    """A grid of this module as GeoTIFF rows (from the NORTH) and its affine
    ``[x0, a, 0, y0, 0, e]`` (pixel corners, north-up)."""
    nx, ny, c = int(grid["nx"]), int(grid["ny"]), float(grid["cell"])
    z = grid["z"]
    rows = []
    for r in range(ny):
        j = ny - 1 - r
        rows.append([nodata if z[j * nx + i] is None else float(z[j * nx + i]) for i in range(nx)])
    x0 = float(grid["origin"][0]) - c / 2
    ytop = float(grid["origin"][1]) + (ny - 1) * c + c / 2
    return rows, [x0, c, 0.0, ytop, 0.0, -c]



def predict(points: Sequence[Sequence[float]], method: str, params: Dict[str, Any],
            xy: Sequence[Sequence[float]]) -> List[float]:
    """The surface through ``points`` evaluated EXACTLY at ``xy`` [[x, y]]
    (the model, not the grid): what ``surface_at`` gives for a surface
    computed here."""
    m = _Model(points, method or "rst", dict(params or {}))
    return [float(v) for v in m.predict([p[0] for p in xy], [p[1] for p in xy])]


Model = _Model
