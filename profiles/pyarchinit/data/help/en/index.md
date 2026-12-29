# pyArchInit

*Version 0.1.0, 29 December 2026 · US mapping 1.6.12.*

The package says how the SU sheet of pyArchInit (the table `us_table`) becomes an
Extended Matrix graph, and how the graph goes back into the sheet. It has one
working file, `mappings/pyarchinit_us_mapping.json`.

## What the file holds

- `column_mappings`: the columns that have a place in the graph, with the rule that
  says it (a node, a property, a place, a group).
- `excluded_columns`: the columns that stay in the database, each with the reason.
- `notes`: on every column the description of the field by Enzo Cocca and the state
  of the decision (certain, uncertain, to validate, missing).
- `source_list`: the thesaurus list the entry is chosen from. The lists are the SKOS
  modules `pyarchinit-us` of the EM vocabularies; here there is only the pointer.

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
