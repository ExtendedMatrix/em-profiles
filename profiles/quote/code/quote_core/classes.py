# -*- coding: utf-8 -*-
"""quote_core.classes — the CLASSES of a thickness grid as polygons (the
vector layer of the carta degli interri), GPL-3.0-or-later.

Moved from ``s3dgraphy.paleosurface`` (MICRO-PT13) by MICRO-PT17, line for
line. Pure Python: no numpy, no s3dgraphy.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Sequence, Tuple

from .surface import _point_in_ring

#: the default step of the classes, metres (em_color_ramps sequential.burial has 5 colours)
DEFAULT_CLASS_STEP = 5.0


def class_breaks(vmin: float, vmax: float, step: float = DEFAULT_CLASS_STEP, start: float = 0.0) -> List[Dict[str, Any]]:
    """The CLASSES of a thickness, every ``step`` metres from ``start``
    (0–5, 5–10, 10–15 m…), as many as the values need; a negative thickness
    (the top under the bottom: an anomaly to verify) is its own class «< start».
    ``[{class, lo, hi, label}]`` (lo included, hi excluded; class −1 = below)."""
    if not (step and step > 0):
        raise ValueError("the step of the classes must be a positive number of metres")
    out: List[Dict[str, Any]] = []
    if vmin is not None and vmin < start:
        out.append({"class": -1, "lo": None, "hi": float(start), "label": f"< {start:g} m"})
    top = max(vmax if vmax is not None else start, start)
    k = 0
    while True:
        lo = start + k * step
        hi = lo + step
        out.append({"class": k, "lo": round(lo, 6), "hi": round(hi, 6), "label": f"{lo:g}–{hi:g} m"})
        if hi > top:
            break
        k += 1
    return out


def _class_of(v: float, step: float, start: float) -> int:
    return -1 if v < start else int(math.floor((v - start) / step))


def _ring_area(ring: Sequence[Sequence[float]]) -> float:
    a = 0.0
    for i in range(len(ring)):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[(i + 1) % len(ring)][0], ring[(i + 1) % len(ring)][1]
        a += x1 * y2 - x2 * y1
    return a / 2.0


def _cell_rings(cells: Iterable[Tuple[int, int]]) -> List[List[Tuple[int, int]]]:
    """The boundary of a set of grid cells as closed rings of CORNER indices
    (corner (i, j) = the south-west corner of cell (i, j)): every cell gives its
    four edges counter-clockwise, the shared ones cancel, the rest chain — at a
    corner where two loops touch the walk turns LEFT first (it hugs the inside),
    so a ring never crosses itself. Collinear corners are dropped. Outer rings
    come counter-clockwise, holes clockwise."""
    cs = set(cells)
    edges: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
    n_edges = 0
    for (i, j) in cs:
        for a, b, nb in (((i, j), (i + 1, j), (i, j - 1)), ((i + 1, j), (i + 1, j + 1), (i + 1, j)),
                         ((i + 1, j + 1), (i, j + 1), (i, j + 1)), ((i, j + 1), (i, j), (i - 1, j))):
            if nb in cs:
                continue
            edges.setdefault(a, []).append(b)
            n_edges += 1
    rings = []

    def turn_rank(din, dout):
        # left = 0, straight = 1, right = 2 (back = 3)
        cross = din[0] * dout[1] - din[1] * dout[0]
        dot = din[0] * dout[0] + din[1] * dout[1]
        return 0 if cross > 0 else 1 if dot > 0 else 2 if cross < 0 else 3
    while edges:
        start = next(iter(edges))
        ring = [start]
        cur = start
        prev_dir = None
        while True:
            outs = edges.get(cur)
            if not outs:
                break
            if prev_dir is None or len(outs) == 1:
                nxt = outs[0]
            else:
                nxt = min(outs, key=lambda q: turn_rank(prev_dir, (q[0] - cur[0], q[1] - cur[1])))
            outs.remove(nxt)
            if not outs:
                del edges[cur]
            prev_dir = (nxt[0] - cur[0], nxt[1] - cur[1])
            cur = nxt
            if cur == start:
                break
            ring.append(cur)
        # drop the collinear corners
        simp = []
        m = len(ring)
        for k in range(m):
            a, b, c2 = ring[k - 1], ring[k], ring[(k + 1) % m]
            if (b[0] - a[0]) * (c2[1] - b[1]) - (b[1] - a[1]) * (c2[0] - b[0]) != 0:
                simp.append(b)
        if len(simp) >= 3:
            rings.append(simp)
    return rings


def class_polygons(grid: Dict[str, Any], *, step: float = DEFAULT_CLASS_STEP, start: float = 0.0) -> List[Dict[str, Any]]:
    """The PARTITION IN CLASSES of a thickness grid as POLYGONS, one
    multipolygon per class (the vector layer of the carta degli interri, «lo
    facevo spesso, si vede nelle tavole del libro»): each grid node is a cell
    of ``cell`` metres centred on it, the cells of a class merged, holes kept.
    ``[{class, lo, hi, label, cells, area_m2, polygons: [[outer, hole…]]}]``
    in the grid's coordinates."""
    nx, ny, c = int(grid["nx"]), int(grid["ny"]), float(grid["cell"])
    ox, oy = float(grid["origin"][0]) - c / 2, float(grid["origin"][1]) - c / 2
    vals = [v for v in grid["z"] if v is not None]
    if not vals:
        return []
    breaks = {b["class"]: b for b in class_breaks(min(vals), max(vals), step, start)}
    by: Dict[int, List[Tuple[int, int]]] = {}
    for j in range(ny):
        for i in range(nx):
            v = grid["z"][j * nx + i]
            if v is None:
                continue
            by.setdefault(_class_of(v, step, start), []).append((i, j))
    out = []
    for k in sorted(by):
        rings = [[(ox + a * c, oy + b * c) for a, b in r] for r in _cell_rings(by[k])]
        outers = [r for r in rings if _ring_area(r) > 0]
        holes = [r for r in rings if _ring_area(r) < 0]
        polys = [[r] for r in sorted(outers, key=_ring_area)]
        for h in holes:
            # a point just inside the class next to the hole's first edge
            (x1, y1), (x2, y2) = h[0], h[1]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            dx, dy = x2 - x1, y2 - y1
            ln = math.hypot(dx, dy) or 1.0
            px, py = mx - dy / ln * c * 0.25, my + dx / ln * c * 0.25
            home = next((pp for pp in polys if _point_in_ring(px, py, pp[0])), None)
            if home is not None:
                home.append(h)
        b = breaks.get(k) or {"class": k, "lo": start + k * step, "hi": start + (k + 1) * step,
                              "label": f"{start + k * step:g}–{start + (k + 1) * step:g} m"}
        out.append({**b, "cells": len(by[k]), "area_m2": round(len(by[k]) * c * c, 1),
                    "polygons": [[[list(p) for p in ring] for ring in pp] for pp in polys]})
    return out


__all__ = ["DEFAULT_CLASS_STEP", "class_breaks", "class_polygons"]
