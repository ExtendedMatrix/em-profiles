# pyarchinit — changes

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
