# pyarchinit — changes

## 0.3.0 — 29 December 2026 · the lists become concepts, 1.6.14

The six answers of E.D. (MICRO-PYA5). All the mappings of the package, drafts
included, have the same number, 1.6.14.

- **Curator**: Enzo Cocca (`@enzococca`), confirmed, with CNR-ISPC. He reviews what
  touches this folder (`.github/CODEOWNERS`).
- **The older fields** `organici` and `inorganici` are read when
  `componenti_organici` / `componenti_inorganici` are empty, to the same qualia.
  The way back writes the new field; the old one is never touched.
- **The lists are concepts**: `source_list.scheme` names the SKOS scheme of each
  list that has one in the tag `pyarchinit-5.33.5` of the vocabularies. With the
  vocabulary installed, a word of the list becomes a concept.
- **Eight vocabularies are pointed to, not carried** (tier C: address, digest,
  licence GPL-2.0-or-later). They are downloaded on this computer on request.
- Grammar of the mappings 1.11. The columns and their destinations do not change.
- **Needs** a version of s3Dgraphy with the grammar 1.11 (after 1.6.0.dev251).

## 0.2.0 — 29 December 2026 · the other tables, 1.6.13

Thirteen mappings beside the one of the units (MICRO-PYA2, decisions of E.D., 29
December 2026). Every column has Enzo Cocca's description, the thesaurus list it is
chosen from, and the state of the decision.

- `campioni_table` → SampleNode; `inventario_materiali_table` → SpecialFindUnit;
  `tma_materiali_archeologici` → FindsBagNode, with its counts from
  `tma_materiali_ripetibili`; `documentazione_table` → DocumentNode;
  `struttura_table` → FunctionalUnitNodeGroup; `ut_table` → TopographicUnitNode;
  `site_table` → the place of the site; `periodizzazione_table` → EpochNode.
- The management of the site hangs off the study, with CIDOC classes:
  `personale_table` E21, `presenze_table` E7, `attrezzature_table` E22,
  `budget_table` E96. Personal and financial data of the people stay in the
  database; so does the planned amount, which has no class in CIDOC.
- `drafts/`: pottery, stone elements, fauna, burials, individuals. Not decided, not
  declared in `profile.json`, not offered for import.
- The help says how to correct a mapping and propose it, and points to the data
  provider's guide (`docs/data-provider.md`).
- **Needs** a version of s3Dgraphy with `table_settings.reader` (after
  1.6.0.dev251). An older one would read the rows of these tables as units.

## 0.1.0 — 29 December 2026 · US mapping 1.6.12

First version of the package (MICRO-PYA1). The mapping of `us_table` moves here
from s3Dgraphy (`src/s3dgraphy/mappings/pyarchinit/`, where its history stays in
git): this is the only file edited by hand, s3Dgraphy keeps a copy generated
from it at the old path for the time of the transition.

**Numbering.** The versions of the mappings follow the s3Dgraphy series, 1.6.x.
The file numbered **1.7.0** (22 December 2026) was a jump in the numbering: it
is the **1.6.11** and nothing else (`version_equivalences` in the file says it).
The new version is **1.6.12**, newer than 1.7.0.

**What changes in 1.6.12** (E.D., 29 December 2026):

- `descrizione` is the description of the unit; `d_stratigrafica` is its
  definition (PropertyNode `definition`); `interpretazione` is the description of
  that definition. Until 1.6.11 `d_stratigrafica` was the description.
- `altezza_min` / `altezza_max` and `profondita_min` / `profondita_max` are the
  limits of one height and one depth.
- `campioni` reads codes only; the name of a material makes no sample and is said
  in a warning. `inclusi` are terms of the quale `inclusions`.
- `quad_par` is the face of the wall on a masonry unit (quale `wall_face`), the
  square of the grid on every other unit.
- `attivita` is a group (ActivityNodeGroup), `struttura` the work the unit is part
  of (FunctionalUnitNodeGroup).
- `componenti_organici`, `componenti_inorganici`, `modo_formazione`,
  `criteri_distinzione`, `osservazioni` have a quale of their own.
- `datazione` stays out: the date is said with the epochs.
