# Spot heights — from cores, maps and testimonies

A **spot height** is a reading: a height with its relation to the interface (the PQ
code of the vocabulary *em-spot-height-type*), read in a document — a core, a
historical map, a testimony («–3.50 from the floor of the new building»), an
excavation height. In the graph it is an **extractor** with the values read, its
**region** in the world when the row has a position, and a **USD** with the top and
bottom heights in the **epoch** of its category.

## What this package carries

| | |
|---|---|
| `vocab/categorie-metro-c.ttl` | the categories of the Metro C coring tables (MOD, AL_M, TA, GEO, ST_I, S_A1…) |
| `colors/pq.emc`, `colors/categorie.emc` | the colours of the PQ codes and of the categories, by concept |
| `mappings/punti_quota_sondaggi.json` | the mapping of the Amba Aradam table (one hole per row, repeated groups of columns) |
| `mappings/punti_quota_testimonianze.json` | the mapping of the Celio spot heights (one source per row, the chronology as category) |

## Where what lives

| what | where | why |
|---|---|---|
| extractor, region, heights, the time it refers to, campaign; the generic mapped import; circles or extruded | the **core** (s3Dgraphy, EMStudio) | it is grammar: it holds for every community |
| the vocabulary of PQ types | **ExtendedMatrix/vocabularies** (`em-spot-height-type`) | it serves several communities: the package cites it, does not copy it |
| the Metro C categories, the colours, the example mappings | **this package** | they are a community's: another brings its own without touching the core |
| definitions (extractor with `spot_height`, combiner with `interpolation`, USV/s, property `palaeosurface`), connections, graph queries (an epoch's palaeosurface, cores, campaigns, anomalies), declarative visual rules (ramps, render modes), structural validation (`paleosurface.check`), the pointer to the PQ vocabulary, RDF; the results are **resources** (DEM, contours, mesh, carta degli interri: gis_layer or proxy with their DTC) | the **core**, `s3dgraphy.paleosurface` | it is the language: whoever reads a graph must understand it without the plugin |
| the algorithm and everything that produces or reads numbers on grids: regularised spline with tension, IDW, cross-validation, tension calibration, grids and resampling, reading/writing rasters, contours and classes, the mesh's triangulation, thickness between two surfaces | the package's **plugin**: `code/quote_core` (a pure library: numpy only, no s3dgraphy, importable alone like `geofisica_core`) | it is computation: it changes with the method, not with the language |
| reading the Metro C tables (categories, columns, proposed epochs) and writing into the graph what the computation produces | the package's **plugin**: `code/quote` (adapters: `quote.boreholes`, `quote.paleo`, the commands `quote.*`) | it binds the computation to the grammar, through the core's writers |
| the scene (grids reduced for drawing, vertex colours, the view of the carta degli interri) | **EMStudio** (the bridge) | it is one tool's need |

## The plugin (MICRO-PT17)

The package's code (`code/`, GPL-3.0-or-later) has two layers:

- **`quote_core`** — the pure library: interpolation (RST with tension, GRASS normalisation, IDW), cross-validation, tension calibration, grids, ASCII rasters, classes, triangles. numpy only; it imports and is tested without s3Dgraphy.
- **`quote`** — the adapters: they read and write the graph with the core's grammar (`s3dgraphy.paleosurface.declare_interpolation`, `declare_output`, `attach_mesh`, `declare_burial_map`…) and declare the commands `quote.interpolate`, `quote.calibrate`, `quote.dem`, `quote.contours`, `quote.mesh`, `quote.burial`, `quote.attgeo`.

EMStudio uses it from the bridge: the installed package (or the plugins' development folder). Without the plugin the palaeosurface is **read** — the surfaces, maps, DTC already in the graph — but not **computed**: the computing routes answer 501 and say so in English and Italian.

## Importing

In EMStudio: *File ▸ Import ▸ Table with a mapping*, «Spot heights». Choose the table
(xlsx, csv, ods, dbf, a point shp) and a mapping; the editor shows the groups of
columns, the table **category → epoch** (confirmed or changed: no epoch is guessed),
the preview of the first rows and, after the import, the report.
