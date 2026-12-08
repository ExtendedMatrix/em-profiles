"""quote — the plugin of the profile «quote» (GPL-3.0-or-later).

0.1.0, MICRO-PT17 (E.D., 8 Dec 2026). The palaeosurfaces COMPUTED: what
s3Dgraphy computed in MICRO-PT9, PT12 and PT13 came here, so that s3Dgraphy
keeps the grammar (reading, writing, querying, validating the spot heights
and the palaeosurfaces, and reading what was computed) and only RECOMPUTING
needs this plugin.

Two layers, as ``geofisica``:

* ``quote_core`` (beside this folder) — the NUMBERS, pure Python + numpy, no
  s3dgraphy: spline with tension, IDW, grid, cross-validation, calibration,
  limits, classes, centroid, triangles;
* ``quote`` (this package) — the ADAPTERS that read and write the graph
  through ``s3dgraphy.paleosurface``: :mod:`.paleo` (interpolation, DEM,
  contours, mesh, carta degli interri, calibration, ATTGEO),
  :mod:`.boreholes` (the Metro C tables), :mod:`.commands` (the commands
  below, for any host of the ``em`` API: EMStudio, Blender, a server).

Importable alone as a library (``from quote import paleo``) by whoever
installs the profile with its code; EMStudio's bridge uses it so (its routes
``/graph/paleo-*``) and, through the commands, any host does.
"""

__version__ = "0.1.0"

_ctx = None


def _agent():
    """This plugin as the first software line of what it computes."""
    if _ctx is None:
        return {"name": "quote", "version": __version__}
    return {"name": "quote", "id": _ctx.id, "version": str(_ctx.version)}


def _cmd(name):
    def run(slots):
        from . import commands
        return getattr(commands, name)(slots)
    return run


def setup(ctx):
    global _ctx
    _ctx = ctx
    for cid, fn in (("quote.interpolate", "interpolate"), ("quote.calibrate", "calibrate"),
                    ("quote.dem", "dem"), ("quote.contours", "contours"), ("quote.mesh", "mesh"),
                    ("quote.burial", "burial"), ("quote.attgeo", "attgeo")):
        ctx.command(cid, _cmd(fn))
    ctx.expose("paleo", _paleo)


def _paleo():
    """The library itself, for the console: ``em.ext.quote.paleo().surface_of(…)``."""
    from . import paleo
    return paleo


def teardown(ctx):
    global _ctx
    _ctx = None


plugin = type("Plugin", (), {"setup": staticmethod(setup), "teardown": staticmethod(teardown)})
