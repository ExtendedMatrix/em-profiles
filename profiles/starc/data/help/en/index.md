# STARC · The Cyprus Institute

*For Valentina Vassallo and Sorin Hermon (The Cyprus Institute). Version 0.1.0, 18 December 2026.*

This package brings the XML records of The Cyprus Institute into an Extended
Matrix graph: the **STARC** records (case study CS03) and the eight files of
the **Derynia** use case (the icon, its examinations, conservation, restoration
works, devices, locations, organizations and valuation). The XML is only read:
nothing is written back to it.

## What it does

- **Nine import mappings**, one per kind of file: `starc_cs03`,
  `derynia_object`, `derynia_examinations`, `derynia_conservation`,
  `derynia_restoration`, `derynia_devices`, `derynia_locations`,
  `derynia_organizations`, `derynia_valuation`. Each mapping says, for every
  XML element, where it goes in the graph (a node, a property, a linked CIDOC
  entity) **or why it does not go anywhere yet**.
- **One gesture to import.** In EMStudio, *Bring in…* (or the package's panel
  *Cyprus Institute XML*) recognises which mapping a file is, by the records it
  contains, and imports it into the open graph as a single act (one undo).
- **CIDOC first.** Elements that Extended Matrix has a node type for become
  that node (the icon a heritage entity, a decoration a *working unit* — UL,
  the traces of a human working on a surface, CIDOC E25; a device, a valuation,
  a heritage declaration). Everything else becomes a **CIDOC entity** of its
  own class (E55 Type, E57 Material, E3 Condition State, E74 Group, E54
  Dimension, E11 Modification, S4 Observation…), drawn in the graph with the
  glyph of its CIDOC family.
- **Three small vocabularies** (SKOS): *materials*, *condition states*,
  *types*. The records cite CyI's controlled lists by file and id
  (`sps_vocabulary="Materials.xml" sps_id="4"`), but the lists were not in the
  folder we received; these vocabularies hold the terms the records actually
  use, with the list and id they cite as notation, so that each material or
  condition imported carries its concept.
- **Notes in the file.** Every element carries a note with a state —
  *certain*, *uncertain*, *to validate*, *missing* — and the elements left out
  carry the reason. Open the mapping in EMStudio's mapper desk (*Import
  mapping… ▸ from file*) to read them, filter the open ones, and answer.

## How to install it

EMStudio ▸ Settings ▸ Extensions ▸ Repositories: add the repository that
publishes the package (the official index, or a local `file://` folder while
testing), then *Install* «STARC · The Cyprus Institute» (data and code).

## What remains to do

1. **CyI's controlled lists.** Send us `ObjectKind.xml`, `Materials.xml`,
   `GeneralCondition.xml`, `DecorationPosition.xml` and the other
   `sps_vocabulary` files, with their licence: the provisional vocabularies are
   then replaced by yours, and the terms get your URIs.
2. **Identifiers across files.** Object1.xml cites the other files by
   `sps_id`; an import reads one XML at a time, so for now the files meet by
   **name**. Names that differ (a typo such as *Bishopcry*, a short title
   against a long one, a reference written as a sentence) leave two nodes
   where there is one thing. A stable identifier written the same way in every
   file would solve it.
3. **The icon as a physical object.** In Extended Matrix a heritage entity is
   CIDOC E70 (a thing), not E18/E19 (a physical thing): so *consists of*,
   *has condition*, *has current location*, *is found on* cannot yet be said
   of the icon and are kept as generic links (23 in the Derynia graph), each
   with its note. This is a decision for the Extended Matrix data model.
4. **Measures.** Dimensions arrive as E54 entities with their name; value and
   unit (e.g. 34 × 23 × 6 cm) do not travel yet.
5. **Empty rows.** A decoration with no position and an inscription marked
   *Illegible* have no name to be identified by and are skipped (the importer
   says so).
6. **Your review.** Every note marked *to validate* or *uncertain* is a
   question for you; the mapper desk lists them.

Curator of the package: Emanuel Demetrescu (CNR-ISPC). The data in this
package are CC BY 4.0, the code GPL-3.0-or-later.
