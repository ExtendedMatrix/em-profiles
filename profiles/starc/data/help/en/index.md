# STARC · The Cyprus Institute

*For Valentina Vassallo and Sorin Hermon (The Cyprus Institute). Version 0.4.6, 29 December 2026.*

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
- **CIDOC first, as ECHOES D7.1 Fig. 11 draws it.** Elements that Extended
  Matrix has a node type for become that node. The icon is **one node**, an
  **HC3 Tangible Heritage Entity** (⊂ HC1 and E18): its identifiers (E42 A.296,
  E42 ΓΦ-93 with its type, E41 «Nativity») by P1, its keeper (E74) by P50, its
  conditions (E3) by P44, its image (E36) by P138, its production (E12
  «Painting of the Icon of Nativity», with its date, place and makers) by P108,
  the HC4 it carries by HP5, its 3D model (HC8) by HP21 and its digital twin
  (HC2) by HP1. The icon's **strata** (lower and upper preparation, original
  paint, inpaint) are **US**, parts of the HC3, with their relations
  (*overlies*). Since 0.4.0 the **gilding** is a US too, and the mapping
  proposes the whole **stratigraphy of the icon** (to discuss with you): the
  wooden support, the canvas, the red bole and the losses of the original
  paint are stated by the mapping, the two epochs (the painting, 1500–1699;
  the recent restoration, 1900–1999) carry their dates, and the documents of
  the analyses (cross-section, MA-XRF maps, FTIR, IRR) document the strata
  they show. Since 0.4.1 each layer carries the term of its position as its
  definition, and the bole the water-gilding technique: the **pictorial**
  layers (the preparations, the bole, the gilding, the original paint, the
  inpaint) are drawn with a brush in the corner of their box, the support and
  the canvas stay plain US. Since 0.4.2 what says so is EM's **nature of the
  layer** (the quale `layer_nature`, «pictorial»), which the mapping writes
  beside the STARC terms: the terms stay yours, the drawing rule reads only the
  EM term. Since 0.4.3 the support and the canvas have their nature too,
  «support» (the body the painting is laid on, not a layer of it). 0.4.4
  stamps the nine mappings with s3Dgraphy's grammar 1.8, their contents
  unchanged. 0.4.5 says the package is a **project's** (`scope: project`), not
  a community's dialect, and stamps the nine mappings with the node datamodel
  1.6.83, their contents unchanged. 0.4.6 brings the version numbers of the
  nine mappings back to the s3Dgraphy series (1.6.0; they were 0.3.0 and
  0.4.2), their contents unchanged. What your
  data say is *certain*; the rest is *to validate*. The
  narrative the HC4 has (the DLN Narrative «The orthodox story of Nativity»,
  HP2) and its narration («Theological Narration of Nativity», HP4) are
  stated as in Fig. 11, *to validate*. Everything else
  becomes a **CIDOC entity** of its own class, drawn with the glyph of its CIDOC
  family. Where the records are silent (the E12, the HC4, the HC8, the HC2, the
  appellation «Nativity», the type «other») the mapping states the value, as
  the figure does, and marks it *to validate*.
- **Measures with their unit**: 34 × 23 × 6 cm arrive as three properties
  (length, width, thickness), each with its unit; in RDF each is an E54
  Dimension with its type (P2), its value (P90) and its unit (P91).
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
