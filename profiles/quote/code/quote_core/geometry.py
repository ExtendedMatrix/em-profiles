# -*- coding: utf-8 -*-
"""quote_core.geometry — small plane geometry of the profile «quote»
(GPL-3.0-or-later): the CENTROID of a polygon (the buffers around the holes
of the Metro C tables: where the borehole is, MICRO-PT16 asked it of the
plugin) and the TRIANGLES of a grid (the mesh of a palaeosurface).

Moved from ``s3dgraphy.paleosurface`` (MICRO-PT9, PT12) by MICRO-PT17. Pure
Python: no numpy, no s3dgraphy.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple


def centroid(coords: Any) -> Optional[Tuple[float, float]]:
    if not coords:
        return None
    if isinstance(coords[0], (int, float)):
        return float(coords[0]), float(coords[1])
    ring = coords
    while ring and isinstance(ring[0], list) and ring[0] and isinstance(ring[0][0], list):
        ring = ring[0]
    if not ring:
        return None
    a = cx = cy = 0.0
    n = len(ring)
    ox, oy = float(ring[0][0]), float(ring[0][1])  # a local origin: 2.3e6 m squared loses the centroid
    for i in range(n):
        x0, y0 = ring[i][0] - ox, ring[i][1] - oy
        x1, y1 = ring[(i + 1) % n][0] - ox, ring[(i + 1) % n][1] - oy
        cr = x0 * y1 - x1 * y0
        a += cr
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    if abs(a) < 1e-12:
        return sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n
    return ox + cx / (3 * a), oy + cy / (3 * a)


def grid_triangles(grid: Dict[str, Any], vertex: Callable[[float, float, float], Sequence[float]]) -> List[Sequence[float]]:
    """The grid triangulated, two triangles per cell with four heights (none
    across a hole), counter-clockwise seen from above in a frame with Y up and
    -Z north (glTF): ``vertex(x, y, h)`` carries a node into that frame. A flat
    list of vertices, three per triangle."""
    nx, ny, c = int(grid["nx"]), int(grid["ny"]), float(grid["cell"])
    z = grid["z"]
    o = grid["origin"]

    def v(i, j):
        h = z[j * nx + i]
        return None if h is None else vertex(o[0] + i * c, o[1] + j * c, h)
    tris: List[Sequence[float]] = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, cc, d = v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)
            if None in (a, b, cc, d):
                continue
            # counter-clockwise seen from above (+Y): a b c, a c d in -Z north
            tris += [a, cc, b, a, d, cc]
    return tris


_centroid = centroid

__all__ = ["centroid", "grid_triangles"]
