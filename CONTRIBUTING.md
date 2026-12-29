# Contributing

Thank you for wanting to bring your community's way of recording to Extended
Matrix. This page says what a community package must carry and how it is
reviewed. When something is not covered, open an issue and ask.

**You have data in a database, a spreadsheet or XML records?** Read
[The data provider's guide](docs/data-provider.md) (in Italian:
[La guida di chi porta i dati](docs/data-provider.it.md)): your package, the
mapping file, how to check it, install it and correct it, with pyArchInit and
STARC as worked examples.

**Not sure this is the right repository?** Vocabularies and code have their own:
[Contributing to Extended Matrix](https://docs.extendedmatrix.org/en/1.6/onboarding.html) shows the
three ways.

**New to packages?** The EMStudio manual has a step-by-step guide, from an
empty folder to a published package, with data only or with Python:
[Extending EMStudio](https://docs.extendedmatrix.org/projects/emstudio-doc/en/1.6/extending/index.html)
(in Italian: [Estendere EMStudio](https://docs.extendedmatrix.org/projects/emstudio-doc/it/1.6/extending/index.html)).

## How a package arrives

1. **Open an issue.** Say who the community is, what it records, and why the
   EM core and the existing packages are not enough — checked, not assumed:
   a vocabulary that already lives in
   [ExtendedMatrix/vocabularies](https://github.com/ExtendedMatrix/vocabularies),
   the Getty AAT, PeriodO or a national thesaurus is cited, not restated.
2. **Send a pull request** that adds `profiles/<id>/`:
   - the folder named as the package's `id` (= the profile's `name`);
   - `em-extension.toml` and `profile.json` (SPEC.md §4, §6), with your
     prefix — two packages never share one;
   - your own vocabularies in `vocab/`, carried in `[[data.vocabularies]]`
     with licence, tier and digest (`python -m s3dgraphy.extensions build`
     writes them);
   - at least one example document in `examples/` that uses the package;
   - labels in every language you declare in `languages`;
   - a line in `.github/CODEOWNERS`: `/profiles/<id>/ @you @your-co-curator`.
3. **The CI validates it** (`tools/validate.py`, `pytest`): the one validator
   of the EM tools, plus the place of the package in this repository.
4. **The editor reviews the first version** of every package, to keep the
   language one: a type the core should have becomes a proposal for the core,
   not a type of a package. From then on the package's curators review it.

## Changing a package that is here

Correcting a mapping, a label or a help page needs no issue: send a pull request
on `profiles/<id>/`, with the version raised (below) and a line in the package's
`CHANGELOG.md`, if it has one. The curators of the package review it. A quale, a
class or a relation that the language lacks is asked of
[s3Dgraphy](https://github.com/ExtendedMatrix/s3Dgraphy/issues), and the editor
decides: see [the guide, §6](docs/data-provider.md#6-propose-a-row-ask-for-a-word).

## Versions

Semantic versioning (SPEC.md §7): patch for labels and styles, minor for new
terms, major when a meaning changes. **A version is never reused**: a change
is a new version. A package stays at `0.x` while it is `proposed`.

## What does not belong here

- **Code without data** (a plugin alone) is listed in
  [ExtendedMatrix/em-extensions](https://github.com/ExtendedMatrix/em-extensions).
  Code that serves a package may travel in the same archive, as its `[code]`
  section (SPEC.md §6.4); it is reviewed with the package and installed with
  its own question of trust. **Good practice** (encouraged, not required): code that makes
  files from other files — a PNG from a slice, a cache, a baked drape, an
  export — writes the stamp of each beside it with `ctx.stamp` (SPEC.md §6.7);
  the validator only advises the code that writes files and stamps none.
- **Node and edge types of your own**: suspended in EM 1.6 (SPEC.md §5.11).
  A `stable` package that declares them is refused.
- **Vocabularies you may not redistribute** (tier C): the package carries a
  pointer, never the file (SPEC.md §6.3).
