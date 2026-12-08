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
| tension spline, DEM, contours, carta degli interri | the package's **plugin** (MICRO-PT17) | computations outside the closed set of SPEC §5.4 |

## Importing

In EMStudio: *File ▸ Import ▸ Table with a mapping*, «Spot heights». Choose the table
(xlsx, csv, ods, dbf, a point shp) and a mapping; the editor shows the groups of
columns, the table **category → epoch** (confirmed or changed: no epoch is guessed),
the preview of the first rows and, after the import, the report.
