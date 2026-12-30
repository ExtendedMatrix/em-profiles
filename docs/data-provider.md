# The data provider's guide

*In italiano: [data-provider.it.md](data-provider.it.md).*

You keep an excavation, a collection or a survey in a database, a spreadsheet or
a set of XML records, and you want those data to enter Extended Matrix (EM)
without typing them again. This guide takes you there: from an empty folder to
a package that your colleagues install, and that you correct yourself when a
column changes.

You need no programming. You need to know your data well, and to write down, for
each field, what it means. Two providers have already done it, and the guide
follows them: **pyArchInit**, whose tables go into the graph and come back, and
**STARC** (The Cyprus Institute), whose XML records are read and never written.

- [How it works, in one page](#how-it-works-in-one-page)
- [1. Your package](#1-your-package)
- [2. The mapping file](#2-the-mapping-file)
- [3. Write it in EMStudio](#3-write-it-in-emstudio)
- [4. Check it](#4-check-it)
- [5. Install it](#5-install-it)
- [Your package in your own repository](#your-package-in-your-own-repository)
- [6. Propose a row, ask for a word](#6-propose-a-row-ask-for-a-word)
- [7. What does not go in `node.data`](#7-what-does-not-go-in-nodedata)
- [8. There and back](#8-there-and-back)
- [9. Photographs, plans and other files](#9-photographs-plans-and-other-files)
- [Worked example: the SU sheet of pyArchInit](#worked-example-the-su-sheet-of-pyarchinit)
- [Worked example: the XML records of STARC](#worked-example-the-xml-records-of-starc)

## How it works, in one page

Between your data and the graph there is one file, the **mapping**. It says of
every column where it arrives in EM, or why it stays where it is. The program
that imports your data reads that file and nothing else: a column the file does
not name does not travel.

Three places, each with its owner:

| What | Where | Who decides |
|---|---|---|
| your mapping, your example, your help pages | your package: `profiles/<id>/` in this repository, or [a repository of yours](#your-package-in-your-own-repository) | you, its curator |
| lists of terms that others may use too | [ExtendedMatrix/vocabularies](https://github.com/ExtendedMatrix/vocabularies) | the curators of each list |
| the language: classes of node, relations, qualia | [s3Dgraphy](https://github.com/ExtendedMatrix/s3Dgraphy) | the editor of EM, Emanuel Demetrescu |

A **quale** (plural *qualia*) is a quality of a thing that EM knows by name:
its colour, its height, its texture. You choose among the qualia that exist, and
[ask](#6-propose-a-row-ask-for-a-word) when one is missing.

## 1. Your package

A package is a folder with your identity card and your files. The smallest one
that works, for a spreadsheet of units, is this:

```
my-dig/
  em-extension.toml              the envelope: id, version, who maintains it
  data/
    profile.json                 the manifest: what the package contains
    mappings/my_dig_units.json   the mapping
    examples/my-dig.em.json      a small example, made with the mapping
```

`em-extension.toml`:

```toml
schema_version = "1.0.0"
id = "my-dig"
version = "0.1.0"
name = "My dig"
tagline = "The unit sheets of my dig into EM"
maintainer = "Anna Rossi"
license = ["SPDX:CC-BY-4.0"]
em_api_min = "1.2"
type = "community-package"

[requires]
core = { em = ">=1.6,<1.7" }

[data]
version = "0.1.0"
root = "data/"
profile = "profile.json"
```

`data/profile.json`:

```json
{
  "$schema": "https://w3id.org/extendedmatrix/schemas/profile.v0.2.schema.json",
  "profile_format": "0.2",
  "iri": "https://w3id.org/extendedmatrix/profile/my-dig",
  "name": "my-dig",
  "prefix": "mydig",
  "version": "0.1.0",
  "lifecycle": "proposed",
  "scope": "project",
  "title": {"en": "The sheets of my dig", "it": "Le schede del mio scavo"},
  "languages": ["en", "it"],
  "curators": ["Anna Rossi — GitHub @your-handle"],
  "license": "CC-BY-4.0",
  "is_profile_of": [
    {"iri": "https://w3id.org/extendedmatrix/spec/em-json/", "version": "1.1"},
    {"iri": "https://w3id.org/extendedmatrix/core/", "version": "1.6"}
  ],
  "requires": {"core": {"em": ">=1.6,<1.7"}},
  "mappings": [
    {
      "id": "my-dig:my_dig_units",
      "path": "mappings/my_dig_units.json",
      "kind": "generic",
      "format": "xlsx",
      "label": {"en": "My dig · units", "it": "Il mio scavo · unità"}
    }
  ],
  "examples": ["examples/my-dig.em.json"]
}
```

`scope` is `project` for the package of a project, a partner or a program, and
`community` for the dialect of a whole discipline. pyArchInit and STARC are both
`project`. `kind` is `generic`; `pyarchinit` is only for the tables of a
pyArchInit database. Every other key is in [SPEC.md](../SPEC.md), §4 and §6.

## 2. The mapping file

**One file for each table**, or for each kind of XML file. Here is a whole one,
for a sheet called *Units* with five columns:

```json
{
  "name": "my_dig_units",
  "description": "The unit sheets of my dig (sheet Units).",
  "version": "1.6.0",
  "table_settings": {"format_type": "xlsx", "sheet_name": "Units", "start_row": 1},
  "column_mappings": {
    "unit": {"is_id": true, "node_type": "US"},
    "description": {"is_description": true},
    "colour": {
      "property_name": "color",
      "display_name": "Colour",
      "source_list": {"name": "Colours of the dig", "open": true},
      "notes": [
        {"text": "The dominant colour, chosen from our list or written.",
         "status": "certain", "author": "Anna Rossi", "date": "2026-12-29"}
      ]
    },
    "covers": {"is_relation": true}
  },
  "relations": [
    {"source_column": "unit", "target_column": "covers", "edge_type": "overlies"}
  ],
  "excluded_columns": {
    "drawer": {
      "notes": [
        {"text": "Where the paper sheet is kept: archive work, not a datum of the unit.",
         "status": "certain", "author": "Anna Rossi", "date": "2026-12-29"}
      ]
    }
  }
}
```

Read it aloud: *each row is a stratigraphic unit named by `unit`; `description`
describes it; `colour` is its colour; `covers` names the units it lies over;
`drawer` stays in the spreadsheet, and here is why.*

Four habits make a mapping that lasts.

**Every column is named.** Either it is mapped, or it is in `excluded_columns`
with the reason. A column nobody mentions is a column nobody thought about.

**Every decision carries a note, and every note a state.** The note says what the
field means to the people who fill it in, in their words. The state is one of
four:

| `status` | It means |
|---|---|
| `certain` | decided |
| `uncertain` | a reading we are not sure of |
| `to_validate` | a proposal, waiting for the person who knows |
| `missing` | EM has no place for it yet |

You can publish a mapping with open notes. It is better to say *to validate*
than to look certain.

**`source_list` says which list a value is chosen from.** It is a pointer: the
list itself lives in the vocabularies, or in your package if only you use it.
`"open": true` means that people may also write a word that is not in the list.

**A composed label is never taken apart.** You may build a readable label from
several columns (`name_compose`), as pyArchInit does with
`GT16.1.1.USM102`: site, area, sector, type and number. It serves the eye, and
keeps two units of the same number apart in a 3D scene. No program reads the
area back from the label: the area is a place in the graph, with its own node.
So map each column of the label by itself as well.

The complete list of keys is the
[mapping schema reference](https://docs.extendedmatrix.org/projects/s3dgraphy/en/v1.6/importers/mapping_schema.html).

## 3. Write it in EMStudio

You can write the file by hand, but it is easier to do it at EMStudio's mapping
desk, with a sample of your data beside it.

1. `File ▸ Import ▸ Mapping editor…`, then **New from an example…** and choose
   your spreadsheet, SQLite table or XML file. EMStudio reads the fields and
   proposes a line for each name it recognises, all *to validate*.
2. Drag a field onto its arrival, or press **Connect to…** and search by name.
   A field that should not travel: **It does not travel (exclude)**.
3. Under **Notes and doubts** write what the field means, and set its **State**.
4. **Preview** shows the first three rows as the mapping makes them.
5. **Export for the table** prints the open questions, to bring to a meeting with
   the people who know the source.
6. **Save**, and put the file in your package's `data/mappings/`.

To correct a mapping that is already in a package, open it, change it and press
**Save in the package**. The manual describes every step:
[Edit a mapping file](https://docs.extendedmatrix.org/projects/emstudio-doc/en/1.6/how-to/bring-in/edit-a-mapping-file.html).

## 4. Check it

You need Python 3.9 or later, a copy of this repository and the library:

```sh
git clone https://github.com/ExtendedMatrix/em-profiles
cd em-profiles
python3 -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Put your folder in `profiles/`. The commands below run from there
(`cd profiles`).

**The mapping.** Does every name it points at exist in the language?

```sh
python -m s3dgraphy.mappings.contract my-dig/data/mappings/*.json
```

It answers `ok`, or a sentence that names the column:

```
FAIL  my-dig/data/mappings/my_dig_units.json
   target: column 'colour': property_name 'colour_of_soil' is not a quale of em_qualia_types.json …
```

**The example.** Every package shows how it is used, with a small document made
by its own mapping. Choose a few rows you may publish and run:

```python
from pathlib import Path
from s3dgraphy.exporter.emjson_exporter import export_emjson
from s3dgraphy.mappings.authoring import apply_mapping
from s3dgraphy.mappings.registry import mapping_registry
from s3dgraphy.undeclared import undeclared_data

mapping_registry.add_mapping_directory("generic", "my-dig/data/mappings")
mapping = mapping_registry.load_mapping("my_dig_units", "generic")
result = apply_mapping(mapping, "units.xlsx", mapping_name="my_dig_units", mode="bake")
for line in result["errors"] + result["warnings"]:
    print("-", line)
graph = result["graph"]
print(result["rows"], "rows,", len(graph.nodes), "nodes,", len(graph.edges), "edges")
print("undeclared:", undeclared_data(graph))
graph.declared_profiles = [{"iri": "https://w3id.org/extendedmatrix/profile/my-dig",
                            "name": "my-dig", "prefix": "mydig", "version": "0.1.0"}]
Path("my-dig/data/examples").mkdir(exist_ok=True)
export_emjson(graph, "my-dig/data/examples/my-dig.em.json")
```

Read the warnings: they are about your data. `undeclared` must be empty
([§7](#7-what-does-not-go-in-nodedata)). Then open the example in EMStudio and
look at it: a mapping can be correct and still say the wrong thing.

**The package**, and then the whole repository as the automatic check (CI) of a
pull request does:

```sh
python -m s3dgraphy.extensions validate my-dig
cd ..
python tools/validate.py
pytest -q
```

`tools/validate.py` also asks for your line in `.github/CODEOWNERS`
([CONTRIBUTING](../CONTRIBUTING.md)): it is what makes you the reviewer of your
own folder.

## 5. Install it

A package can be used as soon as it is valid, before it is published.

**For your program**, or for a script:

```sh
python -m s3dgraphy.extensions build my-dig --output-dir dist
python -m s3dgraphy.extensions install dist/my-dig-0.1.0.zip
```

`install` takes the folder too. From then on s3Dgraphy finds the mapping by its
name, `mapping_registry.load_mapping("my_dig_units", "generic")`, and your
program does not need to know where the file is. If your program ships its own
copy of s3Dgraphy, it must be a version that knows the keys your mapping uses.

**In EMStudio**: `Settings… ▸ Extensions ▸ Install from disk…`, or from the
official repository once the package is listed. The mapping then appears in the
mapping editor and in `File ▸ Import ▸ Table with a mapping…`.

If a package cites vocabularies that are not on the computer, the installation
says *incomplete*. The import works all the same.

## Your package in your own repository

Most packages live here, in `profiles/`, and arrive with a pull request
([CONTRIBUTING](../CONTRIBUTING.md)). It is the simplest way, and the right one to
begin with. A package that grows, with its own contributors and its own pace, may live
in a repository of yours instead. There you decide everything: who writes, when a
change goes in, how the work is organised. Whoever installs the package sees no
difference, because it reaches the same index.

1. **Create a public repository on GitHub** and put the package in a folder named as
   its `id`, made exactly as those of `profiles/`:

   ```
   my-repository/
     README.md
     my-dig/
       em-extension.toml
       LICENSE
       CHANGELOG.md
       data/
   ```

   Beside that folder you may keep what you like: notes, tests, scripts. Inside it, only
   the package. The repository may also *be* the package, with `em-extension.toml` at its
   root; then it can hold nothing else but a README, a licence and a changelog.
2. **Check it** with the same validator, from the root of the repository:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate          # on Windows: .venv\Scripts\activate
   pip install -r https://raw.githubusercontent.com/ExtendedMatrix/em-profiles/main/requirements.txt
   python -m s3dgraphy.extensions validate my-dig
   ```

   The checks of the mapping and of the example are those of [§4](#4-check-it).
   `tools/validate.py` stays here: it looks at the packages of this repository.
3. **Ask for your repository to be admitted**, with an issue or a pull request in
   [em-extensions](https://github.com/ExtendedMatrix/em-extensions/blob/main/CONTRIBUTING.md#a-package-in-your-own-repository).
   You say which repository, which package, and who its curators are. The editors
   decide.
4. **Publish.** From then on, raise the version and merge into the branch you gave. Once
   an hour or so the index looks at your repository and prepares the pull request; when
   the editor merges it, the version is published.

If your package is already here, first the new repository is admitted, then a pull
request takes the folder out of `profiles/`. An id lives in one place only.

Two things to keep in mind. A published version is never used again: any change to the
files of the package, even to its README, is a new version. And do not rewrite the
history of the branch, nor delete the repository: the index is made from an exact
commit, and must be able to find it again.

## 6. Propose a row, ask for a word

**A column to add or correct** is a pull request to the repository where the package
lives (this one, for the packages in `profiles/`), on the mapping of the package:

1. change the entry, and add a note with your name, the date and the state;
2. raise the `version` of the mapping (`1.6.x`) and of the package
   (`em-extension.toml` twice, in the head and in `[data]`, and
   `profile.json`): a published version is never used again;
3. say in the package's `CHANGELOG.md` what changes for whoever imports;
4. run the checks of [§4](#4-check-it) and open the pull request. The curators of
   the package review it.

**A quale, a class or a relation that EM does not have** cannot be invented in a
mapping: the check refuses it, because no other tool could read it. Do this
instead:

1. leave the column in `excluded_columns`, with a note whose `status` is
   `missing` and whose `request` is `property` or `class`. Your data stay safe in
   your database, and the question stays beside the column;
2. open an issue in s3Dgraphy with one of its two forms,
   [for a quale](https://github.com/ExtendedMatrix/s3Dgraphy/issues/new?template=quale_request.yml) or
   [for a class or a relation](https://github.com/ExtendedMatrix/s3Dgraphy/issues/new?template=class_or_relation_request.yml).
   They ask for the definition, two or three real values, the CIDOC CRM class if you
   know it, and why the existing words do not serve. What belongs in s3Dgraphy is in
   its [CONTRIBUTING](https://github.com/ExtendedMatrix/s3Dgraphy/blob/main/CONTRIBUTING.md);
3. the editor of EM decides. When the word exists, the column moves from
   `excluded_columns` to `column_mappings`.

Seven qualia of EM were born this way on 29 December 2026, from pyArchInit's SU
sheet: among them the inclusions, the way a deposit was formed, and the face of a
wall.

**A list of terms** goes to the
[vocabularies](https://github.com/ExtendedMatrix/vocabularies/blob/main/CONTRIBUTING.md)
if others can use it. If it is yours alone it may travel in your package, as
STARC's materials do.

## 7. What does not go in `node.data`

Every node of an em.json file has a `data` field. It is tempting to copy the
whole record there, so that nothing is lost. Please do not: a key that EM does
not declare is read by no other tool, may be cleaned away by one of them, and may
not come back.

A datum has a proper place in the graph: a property, a node, a relation. If it has
none, it stays in your database, with its note.

s3Dgraphy does not refuse such keys, it says them, whenever it writes or reads an
em.json and when it exports. The words are in Italian:

```
DATI NON DICHIARATI — 1 chiavi in node.data, su 2 nodi. Dato non dichiarato: nessun
altro strumento lo legge, può essere ripulito altrove e potrebbe non tornare indietro.
  · US · drawer — 2 nodi: 1, 2
```

That is: *undeclared data, one key on two nodes; no other tool reads it, it may be
cleaned elsewhere and may not come back.* The list for a graph is
`s3dgraphy.undeclared.undeclared_data(graph)`.

## 8. There and back

A mapping always brings data **into** the graph. The way **back**, from the graph
into the table, exists today for the tables of a pyArchInit database. Spreadsheets
and XML files are only read.

There is no second list to keep: s3Dgraphy derives the way back from the same
file, reversing each rule. What follows from it:

- a column you did not map is never touched;
- a graph nobody changed writes nothing;
- when one value has changed, only its cell is written;
- a value emptied in the graph is listed, and is erased only if you ask.

So when you correct a rule you correct both directions at once. Try them on a copy
of the database, never on the original:

```python
from s3dgraphy.sync import TableIngestor

report = TableIngestor("pyarchinit_inventario_materiali_mapping").update(
    graph, "sqlite:///copy-of-my-database.sqlite", site="Scavo archeologico", dry_run=True)
print(report.rows, report.matched, report.changes)
```

`dry_run=True` answers without writing. On a graph that has just been imported,
`changes` must be empty: it is the best test a mapping can pass. (`TableIngestor`
needs `pip install sqlalchemy`. The table of the units goes back with
`GraphIngestor`.)

## 9. Photographs, plans and other files

The graph **cites** a file, it does not contain it. The bytes go into the storage
of a StratiGraph node (the *bucket* of a room), together with the card that says
where they come from: who made the file, when, with what, under which licence.
The card is a DTC record (the provenance of a digital object), in the profile
`em-bucket-dtc/1`.

One request carries both, the card first:

```
POST /v1/rooms/{room}/objects        multipart: the part `dtc`, then the part `file`
```

The licence is required. Above 64 MiB the file goes up in pieces through
`/uploads`, and the card follows. The full description, with an example of the
card, is in the node's manual:
[Depositing an object with its story](https://github.com/StratiGraph-ECCCH/stratigraph-server/blob/main/docs/REST-API.md#depositing-an-object-with-its-story).

**How to group the files.** A lot is one act of acquisition: the same day, the
same author, the same instrument, the same kind of capture. A photogrammetric
campaign is one lot. Photographs and drawings made by hand are two, even on the
same morning, and the node refuses to mix them.

**How to tie them to the graph.**

| You have | It becomes | Tied with |
|---|---|---|
| the photograph or the plan of a layer or a find | a document of that unit | `has_documentation` |
| a file linked to a unit, a bag of finds, a topographic unit or a document | a resource | `has_linked_resource` |
| a document about a structure (a functional unit) | a document | `is_referred_to_by` |

If your database does not record the author, the date and the licence of a photograph
(in the sample database of pyArchInit all three are empty), nobody can work them
out later: whoever deposits the files must state them.

## Worked example: the SU sheet of pyArchInit

**The package**: [`profiles/pyarchinit/`](../profiles/pyarchinit/), data only. One
mapping for each table, fourteen in all; the first is
[`pyarchinit_us_mapping.json`](../profiles/pyarchinit/data/mappings/pyarchinit_us_mapping.json),
for the table `us_table`. Each column opens with the description of the field
written by Enzo Cocca, who develops pyArchInit: that sentence is what let the
others decide.

Unit 1 of the sample database, column by column:

| Column | In the sheet | In the graph |
|---|---|---|
| `us`, `unita_tipo` | 1, US | a stratigraphic unit |
| `descrizione` | Strato di terra bruna, compatta… | its description |
| `d_stratigrafica` | Strato di macerie | the property `definition` |
| `interpretazione` | Livellamento del piano di calpestio. | the description of that definition |
| `colore` | Arancione | the property `color`, from list 201.201 |
| `altezza_min`, `altezza_max` | 0.18, 0.42 | **one** property `height`, with its limits |
| `inclusi` | Ghiaia; Frammenti di laterizio | two properties `inclusions` |
| `campioni` | CS-001 | a sample, taken from the unit |
| `quad_par` | Q1 | a place, the square of the grid |
| `rapporti` | Copre 2, Copre 8 | two relations `overlies` |
| `datazione` | Età contemporanea | nothing: the epoch already says it |

Three things to learn from it.

*Two columns can be one datum.* The minimum and the maximum are the limits of a
single height, and the mapping says so with `range_limit`.

*The same column can mean two things.* On a layer `quad_par` is a square of the
grid; on a wall it is the face of the masonry. The key `by_unit_kind` keeps the
two apart.

*A word is not a code.* `campioni` should hold the codes of the samples, but one
sheet says «Carboni» (charcoal). That is a material, not a sample. The import
invents nothing: it leaves the word in its cell and says so.

**The other tables** (finds, samples, structures, documents, staff…) are not units:
a row is a find, a person, an expense. Their mappings say `"reader": "records"` and
tie each row to its unit with `row_link`. Import `us_table` first and the others
into the same graph, so that each find meets its layer.

**What stays out**, on purpose: tax codes, bank details, pay, sickness. Ask yourself
the same question about the people in your own data.

## Worked example: the XML records of STARC

**The package**: [`profiles/starc/`](../profiles/starc/), nine mappings for nine
kinds of XML file, curated with The Cyprus Institute. The case is an icon of the
Nativity, with its examinations, its restorations and the institutions that keep
it. Look at
[`derynia_object.json`](../profiles/starc/data/mappings/derynia_object.json).

**An XML file holds several kinds of record.** This one has three: the object, its
decorations, its markings. The mapping is therefore a package of `records`, each
with its `record_path`, and `record_links` says how they are tied.

| In the XML | In the graph |
|---|---|
| `MainObjectName` | the icon itself, a tangible heritage entity (`hdto:HC3`) |
| `IdentificationNumber` | the **key** of the record (`is_key`): the other files cite the icon by it |
| `OtherNumber/Code` | an identifier (`crm:E42`), tied with `crm:P1` |
| `ObjectDimensions/Dimensions` | one property for each measure, with its unit |
| `ObjectExaminations/ObjectExamination` | one node for each examination (`repeated`), found by its key |

Three things to learn from it.

*Not everything is a stratigraphic unit.* Where EM has a type of its own, use it.
Where it has none, name the class of CIDOC CRM: the node carries that class and is
drawn with the glyph of its family.

*Files meet by key.* The same institution is written in two ways in two files. A
stable identifier joins them; a name would have made two of it.

*A mapping may state what the source leaves unsaid*, with `constant`, as long as it
says so. Here the short name of the icon, «Nativity», is stated by the mapping and
marked *to validate*, until the partner confirms it.

**Why STARC also carries code.** The nine mappings are data and work by themselves.
The small plugin beside them only adds convenience: it recognises which of the nine
an XML file is, and imports it in one gesture. Begin without code. If you find you
need it, read
[em-extensions, CONTRIBUTING](https://github.com/ExtendedMatrix/em-extensions/blob/main/CONTRIBUTING.md).
