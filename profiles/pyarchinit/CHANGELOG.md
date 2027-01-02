# pyarchinit — changes

## 0.8.0 — 2 January 2027 · the components of a wall, 1.6.18

E.D.'s decisions on the sheet of the walls (his answer on PR 2, MICRO-PYA12/13).

- **Bricks, stone and binder** are three components of the wall: `serCOMP`, `is_part_of`,
  told apart by their definition. Fifteen columns that stayed in the database now travel,
  and `spessore_usm`, which was on the wall, is the thickness of the binder.
- **`altezza_max` is the thickness** of the unit, as its label says.
  **`altezza_min`** is its lower limit (proposal, to validate): one value with its limits.
- **`lunghezza_usm` and `altezza_usm`** are the length and the height of a wall, read on a
  USM only.
- **`soprintendenza`** carried out the excavation: a group, `P14` from the act.
- **Changed for whoever imports**: a graph imported with an earlier version has the value of
  `altezza_max` in the quale `height`. Import `us_table` again into a new graph.
- **Needs** s3Dgraphy 1.6.0.dev256 or later (mapping grammar 1.13).

## 0.7.0 — 30 December 2026 · five proposals confirmed, 1.6.17

The answers of Enzo Cocca to the proposals 4–8 of issue 1, each a note on its column.

- **The rim, the fauna, the bags (TMA)**: confirmed. The diameters of the pottery table are
  in centimetres: `diametro_rim` now says its unit.
- **The grave** is a part of its structure, not the structure: one can hold several.
- **New in the draft of the graves**: `nr_individuo` links the grave to the remains of the
  individual. Before, both hung from the structure only, and with six graves in one
  structure nobody could tell who lies where. Import `individui_table` first.
- **The individuals**: two nodes, confirmed. «Completo» keeps the word of the sheet: no
  percentage is made up.
- **The counts of the pottery**: `ware` is the class, the grade is in `fabric`; the mapping
  reads both, and «Grezza» takes its concept from the TMA list 10.11. Material and part
  confirmed.
- **Waiting for a quale**: the age at death with its limits, the form and the weight of the
  pieces counted in a bag. These columns stay in the database.

## 0.6.0 — 29 December 2026 · the curator's answers, 1.6.16

The answers of Enzo Cocca to the three questions of 0.4.0, each a note on its column.

- **The type of a find** comes from `tipo` (list 10.12), no longer from
  `criterio_schedatura`, which stays in the database.
- **The code of a sample**: «CS-001» in the SU and «1» in `campioni_table` are how the
  example database was filled in, not a convention of pyArchInit. No rule joins them.
- **A row of the pottery table** can be both a sherd and a group: the draft goes on reading
  it as a group with its count, the form that holds both.
- **Changed for whoever imports**: a graph of finds imported with an earlier version has
  `criterio_schedatura` in the quale `type`. Import that table again into a new graph.

## 0.5.0 — 29 December 2026 · the lists are inside

E.D.'s decision (MICRO-PYA8): the GPL is a licence that lets a vocabulary travel.

- **The eight SKOS modules** of pyArchInit's thesaurus are in `data/vocab/`, from the tag
  `pyarchinit-5.33.5` of ExtendedMatrix/vocabularies, unmodified, with their digest, their
  licence (GPL-2.0-or-later, the text beside them) and their attribution: tier B. They are
  installed with the package, and nothing is downloaded any more.
- `[requires].vocabularies` is empty: what the mappings cite, the package carries.
- The mappings do not change (1.6.15): checked against nodes 1.6.109, connections 1.6.95.
- **Needs** a version of s3Dgraphy after 1.6.0.dev252: an older one refuses the GPL in
  tier B.

## 0.4.0 — 29 December 2026 · what, which part, how many; 1.6.15

The answers of E.D. on the tables (MICRO-PYA6). They are **proposals** for the curator,
Enzo Cocca: each is written on its column with the state «to_validate», and he confirms
or changes it with a pull request. The questions left to him have the state «uncertain».

- **The rim**: `diametro_orlo` is the new quale `rim_diameter`, no longer the diameter of
  the find. «Diametro» in `misurazioni` is the diameter of the find.
- **The counts of the bags** (`tma_materiali_ripetibili`): category, class, part and number
  are apart. Ceramica, Vetro and Metallo are keys of `em-find-class`; rim, base, body and
  handle of `em-find-part`; the class (`macl`), which stayed in the database, is now the
  concept of list 10.11, or of 3.2 for a word that is only there («Ceramica comune»).
- **Questions**, on the columns: the type of a find (`criterio_schedatura` or `tipo`), the
  code of a sample («CS-001» and «1»), a row of the pottery table (a sherd or a group).
- **Drafts**: the faunal remains of a unit are a set (FindsBagNode) with its count; the
  burial is the grave (E25) and its event (E7); an individual is two nodes, the remains
  (E20) and the person (E21); the pottery is a group with its count. Three new files,
  `pottery_conteggi`, `fauna_conteggi`, `individui_persone`.
- **Changed for whoever imports**: a graph imported with 0.3.0 has the old diameter and
  the counts in words. Import those tables again into a new graph.
- **Needs** a version of s3Dgraphy with the quale `rim_diameter` (qualia 1.6.41, after
  1.6.0.dev251).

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
