# pyArchInit

*Version 0.2.0, 29 December 2026 · US mapping 1.6.12, other tables 1.6.13.*

The package says how the SU sheet of pyArchInit (the table `us_table`) becomes an
Extended Matrix graph, and how the graph goes back into the sheet. Since version
0.2.0 it does the same for thirteen more tables, with one mapping file each.

## What the file holds

- `column_mappings`: the columns that have a place in the graph, with the rule that
  says it (a node, a property, a place, a group).
- `excluded_columns`: the columns that stay in the database, each with the reason.
- `notes`: on every column the description of the field by Enzo Cocca and the state
  of the decision (certain, uncertain, to validate, missing).
- `source_list`: the thesaurus list the entry is chosen from. The lists are the SKOS
  modules `pyarchinit-us` of the EM vocabularies; here there is only the pointer.

## The other tables

| Table | What it holds | Mapping |
|---|---|---|
| `site_table` | sites | `pyarchinit_site_mapping` |
| `periodizzazione_table` | periods and phases | `pyarchinit_periodizzazione_mapping` |
| `struttura_table` | structures | `pyarchinit_struttura_mapping` |
| `inventario_materiali_table` | finds | `pyarchinit_inventario_materiali_mapping` |
| `campioni_table` | samples | `pyarchinit_campioni_mapping` |
| `tma_materiali_archeologici` | bags (TMA) | `pyarchinit_tma_mapping` |
| `tma_materiali_ripetibili` | counts of the bags (TMA) | `pyarchinit_tma_ripetibili_mapping` |
| `documentazione_table` | documents | `pyarchinit_documentazione_mapping` |
| `ut_table` | topographic units | `pyarchinit_ut_mapping` |
| `personale_table` | staff | `pyarchinit_personale_mapping` |
| `presenze_table` | attendance | `pyarchinit_presenze_mapping` |
| `attrezzature_table` | equipment | `pyarchinit_attrezzature_mapping` |
| `budget_table` | expenses | `pyarchinit_budget_mapping` |

Here a row is not a stratigraphic unit: it is a find, a sample, a document, a
person. Import `us_table` first, then the others **into the same graph**, so that a
find meets its unit. The order of the table above is a good one. A unit that is not
there is counted and said, never invented.

It needs a version of s3Dgraphy later than 1.6.0.dev251: an older one does not know
these mappings and would read every row as a stratigraphic unit.

Of the staff only the name enters the graph. Tax code, bank details, addresses, date
of birth, pay, leave and sickness stay in the database.

The folder `drafts/` holds five **drafts**, not decided and not offered for import:
pottery, stone elements, fauna, burials, individuals.

## There and back

The way back has no list of its own: s3Dgraphy derives it from this file, reversing
each rule. Written apart are the identity of the row (`node_uuid`, site, area,
number, type), the `rapporti` and the epochs. A column the file does not map is
never touched.

## Where it opens

- **In EMStudio**: *Tools ▸ Extensions* installs the package; the mapping appears in
  the mapper and in the import window.
- **From the command line**: `python -m s3dgraphy.extensions install <package>`.

## The example

`examples/scavo-archeologico.em.json`: eight units of the «Scavo archeologico» of
pyArchInit's sample database, imported with this mapping.
