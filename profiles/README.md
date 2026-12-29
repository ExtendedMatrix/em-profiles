# Community packages

One folder per package, `profiles/<id>/`, named as the package id, with its
curators in `.github/CODEOWNERS`. See [CONTRIBUTING.md](../CONTRIBUTING.md)
and [SPEC.md](../SPEC.md).

- [`geofisica/`](geofisica/) — geophysical slices, sections and volumes
  (GPR, ERT, magnetometry) as documents, and the anomalies read on them as
  USD units with their extractor. A mixed package (data + code), 0.1.1,
  `proposed`, `scope: community`; built row by row (the geophysics plan, 19 November 2026).
- [`pyarchinit/`](pyarchinit/) — the tables of pyArchInit into EM and back: the
  SU sheets (`us_table`) and thirteen more, one import mapping each, with the
  description of every field by Enzo Cocca. A data-only package, 0.2.0,
  `proposed`, `scope: project` (MICRO-PYA1 and PYA2, 29 December 2026). It is a
  worked example of [the data provider's guide](../docs/data-provider.md).
- [`quote/`](quote/) — spot heights from cores, historical maps and
  testimonies: the vocabulary of the categories of the Metro C coring tables,
  the colours of the PQ codes and of the categories, two example import
  mappings (`mappings/`, read by s3Dgraphy's generic spot-height import). A
  community package, 0.1.2, `proposed`, `scope: community` (MICRO-PT16,
  8 December 2026); its plugin (tension spline, DEM, contours, carta degli
  interri) came with MICRO-PT17.
- [`starc/`](starc/) — the XML records of The Cyprus Institute (STARC CS03
  and the Derynia use case) into EM, mapped on CIDOC: the package of a
  project and its partners, 0.4.6, `scope: project` (MICRO-PT89). Tools list
  it apart from «Other communities».

Every `profile.json` says its `scope` (MICRO-PT89, E.D. 20 December 2026):
`community` for the dialect of a scientific community (its qualia,
vocabularies, extractor and document types), `project` for the package of a
project or partner that maps its records into EM.

The statuary pilot, with its curators and its data, will follow; the
invented archives in [`examples/`](../examples/) show the form.
