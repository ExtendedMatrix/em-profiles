"""starc — the plugin of the «starc» package (The Cyprus Institute), GPL-3.0-or-later.

0.1.0 (MICRO-PT67, 18 Dec 2026); 0.2.0 (MICRO-PT72, 19 Dec 2026: the icon as a
physical object beside the heritage entity, strata as US, measures, records
linked across files by key, mapping grammar 1.4); 0.3.0 (MICRO-PT75, 19 Dec 2026:
the icon as ECHOES D7.1 Fig. 11 draws it — one HC3, its E12 production, HC4,
HC8, HC2, identifiers E42/E41, mapping grammar 1.5); 0.4.0 (MICRO-PT77, 19 Dec
2026: the DLN narrative and narration of Fig. 11, the stratigraphy of the icon
proposed — support, canvas, bole, gilding as US, losses, two dated epochs, the
documents of the analyses — mapping grammar 1.6); 0.4.1 (MICRO-PT79, 19 Dec 2026: the layers of the icon carry
the term of their position as definition, the bole its water-gilding technique — the
pictorial units of Derynia, the brush of visual rules 1.6.73); 0.4.2 (MICRO-PT81, E.D. 19 Dec 2026: the
pictorial layers carry the EM quale layer_nature «pictorial» — the core rule reads only the
EM term, the STARC terms stay here, aligned to it); 0.4.3 (MICRO-PT82, E.D. 19 Dec 2026: the wooden
support and the canvas carry layer_nature «support», the seventh EM term); 0.4.4 (MICRO-PT85, E.D. 19 Dec 2026: the nine mappings stamped with s3Dgraphy's mapping grammar 1.8, contents unchanged); 0.4.5 (MICRO-PT89, E.D. 20 Dec 2026: the profile says scope «project» — the package of a project and its partners, not a community's dialect — and the nine mappings are stamped with the node datamodel 1.6.83, their contents unchanged). The package's weight is in its DATA: the
import mappings of STARC CS03 and of the eight XMLs of the Derynia use case,
standardised on CIDOC (s3Dgraphy's mapping grammar 1.3: packages of records,
linked entities, repeated siblings, notes), and the vocabularies of the terms
those records use. This code is the small GUI and the operators around them:

* ``starc.read`` — the reader of «Porta dentro…» (``door.reader@2``): it CLAIMS
  ``.xml`` (offered as «Leggi come: XML del Cyprus Institute», never taken from
  the host's own readers), recognises which mapping of the package the file is
  and imports it into the open graph, one act;
* ``starc.import`` — the same, with the mapping chosen (the panel's button);
* ``starc.recognise`` — read only: which mapping fits the file, and why (the
  panel's value);
* ``starc.mappings`` — read only: the mappings the package carries.

The import is s3Dgraphy's (``api.mapping_apply``), never rewritten here: the
reader of an XML is the core's, the mapping is data.
"""

__version__ = "0.4.5"

_ctx = None


def _package_root():
    """The data root of the installed package (``ctx.package``), or None."""
    view = getattr(_ctx, "package", None)
    prof = getattr(view, "profile", None) if view else None
    return getattr(prof, "root", None) if prof is not None else None


def _read(slots):
    from . import importer
    return importer.read(slots, root=_package_root())


def _import(slots):
    from . import importer
    return importer.command(slots, root=_package_root())


def _recognise(slots):
    from . import importer
    return importer.describe(slots, root=_package_root())


def _mappings(slots):
    from . import importer
    return importer.listing(root=_package_root())


def setup(ctx):
    global _ctx
    _ctx = ctx
    ctx.command("starc.read", _read)
    ctx.command("starc.import", _import)
    ctx.command("starc.recognise", _recognise)
    ctx.command("starc.mappings", _mappings)


def teardown(ctx):
    global _ctx
    _ctx = None


plugin = type("Plugin", (), {"setup": staticmethod(setup), "teardown": staticmethod(teardown)})
