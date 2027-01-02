# pyArchInit

*Version 0.8.0, 2 January 2027 · all the mappings 1.6.18.*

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
  modules `pyarchinit-*` of the EM vocabularies, and they are inside the package.

## Three rules to know

- **Interpretation without definition.** `d_stratigrafica` is the definition of the
  unit, `interpretazione` its description. When the definition is missing, the text of
  the interpretation is read as the definition: it is not lost.
- **The older fields of the components.** `organici` and `inorganici` are read only
  when `componenti_organici` and `componenti_inorganici` are empty. The way back writes
  the new fields; the old ones stay as they are.
- **The structure.** `struttura` is a functional unit the SU is part of, not a place.
  The optional grouping of the sync follows the same rule. An older graph, with the
  structure as a place, is still read.

## The entries of the lists

An entry of the list becomes a concept, with its address
and its translations. An entry outside the list stays text, as it is written:
«Antropico» does not become «Antropica». A withdrawn concept leads to the one that
replaces it.

The eight vocabularies are installed with the package, and nothing is downloaded. They
are the thesaurus of pyArchInit, by Enzo Cocca and the contributors, under the
GPL-2.0-or-later: you may pass them on with the same licence and the same attribution
(`vocab/GPL-2.0.txt`). If you remove them the import works all the same, and the entries
stay text.

On the way back you can state the language of the destination database: if the concept
has a label in that language, it is the one written; otherwise the original entry stays.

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

It needs s3Dgraphy 1.6.0.dev256 or later, with the mapping grammar 1.13: an older one does
not know the components of a wall.

Of the staff only the name enters the graph. Tax code, bank details, addresses, date
of birth, pay, leave and sickness stay in the database.

## The counts of the bags

Each row of `tma_materiali_ripetibili` says three separate things: **what** (the category,
and inside it the class), **which part** (rim, base, body, handle) and **how many**. So one
can ask how many rims of cooking ware there are, and add across bags and excavations.
Category and part become keys of the EM vocabularies where these have the word; the class
becomes the concept of pyArchInit's own list. A class that is in no list stays in the
database, and the import says it.

## Proposals and open questions

A note «to validate» signed by Emanuel Demetrescu is a **proposal**: Enzo Cocca, who keeps
these mappings, confirms it or changes it with a pull request. A note «uncertain» that
begins «question for E. Cocca» waits for an answer, until a note «Answer of the curator»
stands beside it. Three are answered: the type of a find comes from `tipo`; «CS-001» and «1»
are how the example database was filled in, not a rule; a row of the pottery table can be a
sherd or a group.

Since 0.7.0 five proposals are confirmed: the diameter of the rim, the fauna, the graves, the
individuals, the bags (TMA). A grave is a part of its structure, and holds the remains of the
individual its sheet names.

Since 0.8.0 the bricks, the stone and the binder of a wall are three **components** of it
(`serCOMP`, `is_part_of`), each with its qualia. They are born only when the row is a USM and
has a value in that group of columns; they do not count as units, and on the way back their
values return to the columns of the wall.

The folder `drafts/` holds the **drafts** of five tables, not decided and not offered for
import: pottery, stone elements, fauna, burials, individuals. Pottery, fauna and
individuals have two files each, because a row makes two nodes: a group and its count, or
the human remains and the person.

## There and back

The way back has no list of its own: s3Dgraphy derives it from this file, reversing
each rule. Written apart are the identity of the row (`node_uuid`, site, area,
number, type), the `rapporti` and the epochs. A column the file does not map is
never touched.

## Where it opens

- **In EMStudio**: *Settings… ▸ Extensions* installs the package; the mapping appears in
  the mapper and in the import window.
- **From the command line**: `python -m s3dgraphy.extensions install <package>`.

## Correcting a mapping

You know the field, and the mapping reads it wrongly, or leaves it out? The file is
the only thing to change.

1. Open it in EMStudio (*File ▸ Import ▸ Mapping editor…*) with a table of yours
   beside it, or in a text editor.
2. Correct the entry and add a note: your name, the date, the state.
3. Check it: `python -m s3dgraphy.mappings.contract <file>`.
4. Send a pull request to
   [em-profiles](https://github.com/ExtendedMatrix/em-profiles), folder
   `profiles/pyarchinit/`, with the version raised.

The way back follows by itself, because it reads the same file. If the graph has no
word for your datum, leave the column in `excluded_columns` with a note marked
`missing`, and ask s3Dgraphy for the word. Do not write the datum in `node.data`:
no other tool reads it there.

Photographs and plans do not travel in the graph: their files go into the storage of
a StratiGraph node, each with its author, its date and its licence, and the graph
cites them. In pyArchInit's sample database those three are empty: whoever deposits
the files states them.

Every step, with the SU sheet as the example:
[The data provider's guide](https://github.com/ExtendedMatrix/em-profiles/blob/main/docs/data-provider.md).

## The example

`examples/scavo-archeologico.em.json`: eight units of the «Scavo archeologico» of
pyArchInit's sample database, imported with this mapping.
