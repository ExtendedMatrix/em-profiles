# STARC · The Cyprus Institute

*For Valentina Vassallo and Sorin Hermon (The Cyprus Institute). Version 0.2.0, 19 December 2026.*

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
  that node. The icon is **two nodes**: the heritage entity (HC1, E70) and the
  **physical object** (SF, E19), linked by *identified with*; the material
  links (materials, condition, location, measures) and the qualia (inventory
  number, period attribution, school) are on the object. The icon's **strata**
  (lower and upper preparation, original paint, inpaint) are **US** of the
  object with their relations (*overlies*); the **decorations** (gilding) stay
  **UL** (E25). Everything else becomes a **CIDOC entity** of its own class
  (E55 Type, E57 Material, E3 Condition State, E74 Group, E11 Modification, S4
  Observation…), drawn with the glyph of its CIDOC family.
- **Measures with their unit**: 34 × 23 × 6 cm arrive as three properties
  (length, width, thickness), each with its unit.
- **Files meet by key**: the same record in different files is recognised by
  its `IdentificationNumber` (written as its *alternative label*) before its
  name.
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
2. **Identifiers across files.** Where a file cites another by `sps_id`, the
   records now meet by that key; where a citation carries no key, they still
   meet by **name** (each such column says so in its note). A stable
   identifier per record, written the same way wherever it is cited, would
   close the rest.
3. **Empty rows.** A decoration with no position and an inscription marked
   *Illegible* have no name to be identified by and are skipped (the importer
   says so).
4. **Your review.** Every note marked *to validate* or *uncertain* is a
   question for you; the mapper desk lists them.

Curators of the package: Emanuel Demetrescu (CNR-ISPC), Valentina Vassallo and
Sorin Hermon (The Cyprus Institute). The data in this
package are CC BY 4.0, the code GPL-3.0-or-later.
