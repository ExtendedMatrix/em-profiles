# -*- coding: utf-8 -*-
"""quote_core — the computing core of the profile «quote» (GPL-3.0-or-later).

THE ONE SOURCE of the numbers of a palaeosurface (MICRO-PT17, E.D. 8 Dec
2026): the spline with tension and IDW, the grid, the cross-validation, the
check of the limits, the calibration of the tension, the classes of a
thickness, the centroid of a buffer, the triangles of a mesh. It came out of
``s3dgraphy.paleosurface`` (MICRO-PT9, PT12, PT13), line for line.

Pure Python + numpy, like ``geofisica_core``: **no s3dgraphy, no bpy**, so it
runs in EMStudio's bridge, in Blender, on a server, in a test. What reads and
writes the graph is s3Dgraphy's grammar (``s3dgraphy.paleosurface``); what
ties the two is the plugin beside this folder (``quote``).

* :mod:`.surface` — ``rst_basis``, ``dnorm``, ``phi_of``, ``Model``,
  ``grid_spec``, ``interpolate``, ``sample``, ``predict``, ``cross_validate``,
  ``calibrate_tension``, ``check_limits``, ``fill_map``, ``read_ascii_grid``,
  ``raster_from_band``, ``resample``, ``grid_rows``;
* :mod:`.classes` — ``class_breaks``, ``class_polygons``;
* :mod:`.geometry` — ``centroid``, ``grid_triangles``.
"""
from __future__ import annotations

__version__ = "0.1.0"

from .classes import DEFAULT_CLASS_STEP, class_breaks, class_polygons
from .geometry import centroid, grid_triangles
from .surface import (CALIBRATION_TENSIONS, DEFAULT_NORMALIZATION, DEFAULT_TENSION, EULER, GRASS_NPMIN,
                      METHODS, NODATA, NORMALIZATIONS, RESIDUAL_TOLERANCE, Model, calibrate_tension, check_limits,
                      cross_validate, dnorm, fill_map, grid_rows, grid_spec, interpolate, min_passing_tension,
                      phi_of, predict, raster_from_band, read_ascii_grid, resample, residuals_on_points,
                      rst_basis, sample)

__all__ = [
    "__version__", "CALIBRATION_TENSIONS", "DEFAULT_CLASS_STEP", "DEFAULT_NORMALIZATION", "DEFAULT_TENSION",
    "EULER", "GRASS_NPMIN", "METHODS", "NODATA", "NORMALIZATIONS", "Model", "calibrate_tension", "centroid",
    "check_limits", "class_breaks", "class_polygons", "cross_validate", "dnorm", "fill_map", "grid_rows",
    "grid_spec", "grid_triangles", "interpolate", "phi_of", "predict", "raster_from_band", "read_ascii_grid",
    "resample", "rst_basis", "sample", "RESIDUAL_TOLERANCE", "residuals_on_points", "min_passing_tension",
]
