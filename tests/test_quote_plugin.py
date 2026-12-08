"""The plugin of the profile «quote» (MICRO-PT17, E.D. 8 Dec 2026).

What is defended:

* ``quote_core`` is a library importable ALONE — no s3dgraphy, no bpy — as
  ``geofisica_core`` (Blender or a server recompute by installing the
  profile);
* the plugin loads from the development folder and its commands run
  through ``em.plugins.invoke`` on a ScriptHost, each one act: interpolate a
  category, the DEM, the contours, the mesh, the carta degli interri, the
  control on the boreholes; what they write is read back by s3Dgraphy's
  grammar alone (``s3dgraphy.paleosurface``);
* the manifest declares the code (mixed package) and its commands.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("numpy")
pytest.importorskip("s3dgraphy.em.plugins")

PKG = Path(__file__).resolve().parents[1] / "profiles"
CODE = PKG / "quote" / "code"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))

AUTHOR = "https://orcid.org/0000-0002-0000-0001"
AT = "2026-12-08T12:00:00Z"
CRS = "EPSG:3004"


def test_the_core_imports_without_s3dgraphy():
    code = (f"import sys; sys.modules['s3dgraphy'] = None; sys.modules['bpy'] = None; "
            f"sys.path.insert(0, {str(CODE)!r}); import quote_core as Q; "
            f"p = [[0,0,1],[10,0,2],[0,10,3],[10,10,4]]; s = Q.interpolate(p); "
            f"print(s['nx'], round(Q.predict(p, 'rst', {{}}, [[0, 0]])[0], 6))")
    run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120)
    assert run.returncode == 0, run.stderr
    nx, z = run.stdout.split()
    assert int(nx) > 1 and float(z) == 1.0          # smooth 0: the surface passes on the points


def test_the_manifest_declares_the_code_and_its_commands():
    try:
        import tomllib
    except ImportError:              # Python 3.10: the library reads TOML with tomli
        tomllib = pytest.importorskip("tomli")
    env = tomllib.loads((PKG / "quote" / "em-extension.toml").read_text(encoding="utf-8"))
    assert env["type"] == "mixed" and env["code"]["entry"] == "quote:plugin"
    assert set(env["code"]["hosts"]) >= {"emstudio", "blender", "server"}
    ids = {c["id"] for c in env["code"]["commands"]}
    assert ids == {"quote.interpolate", "quote.calibrate", "quote.dem", "quote.contours", "quote.mesh",
                   "quote.burial", "quote.attgeo"}
    init = (CODE / "quote" / "__init__.py").read_text(encoding="utf-8")
    assert f'__version__ = "{env["code"]["version"]}"' in init and "\nplugin = " in init


def _bench():
    """Two surfaces of a small site: the present ground (ATT) and the
    geological (GEO), five boreholes, a georeference in EPSG:3004."""
    from s3dgraphy.graph import Graph
    from s3dgraphy.nodes.epoch_node import EpochNode
    from quote import boreholes as B
    g = Graph(graph_id="quote")
    g.add_node(EpochNode("EP.GEO", "Non antropico", -100000, -1000))
    g.add_node(EpochNode("EP.MOD", "Moderno", 1800, 2026))
    rows = [{"NOME": f"S{i}", "_x": 1000.0 + 40 * (i % 3), "_y": 2000.0 + 40 * (i // 3), "BOCC": 30.0 + 0.3 * i,
             "GEO": 18.0 + 0.4 * i - 0.1 * (i % 2), "N_GEO": "PQ1", "ATTGEO": 12.0}
            for i in range(9)]
    B.import_boreholes(g, rows, {"name": "NOME", "collar": "BOCC", "keep": ["ATTGEO"],
                                 "categories": [{"key": "GEO", "max": "GEO", "type_max": "N_GEO", "epoch": "EP.GEO"}],
                                 "present": True, "present_epoch": "EP.MOD"}, crs=CRS, table="t.shp")
    geo = next(n for n in g.nodes if n.node_type == "geo_position")
    geo.data.update({"epsg": 3004, "shift_x": 1040.0, "shift_y": 2040.0, "shift_z": 0.0})
    return g


@pytest.fixture
def session(tmp_path, monkeypatch):
    for var, sub in (("S3DGRAPHY_EXTENSIONS_DIR", "extensions"), ("S3DGRAPHY_PROFILES_DIR", "profiles"),
                     ("S3DGRAPHY_PLUGINS_DIR", "plugins"), ("S3DGRAPHY_PLUGINS_DATA_DIR", "plugins-data"),
                     ("S3DGRAPHY_AUTHORITIES_DIR", "authorities")):
        monkeypatch.setenv(var, str(tmp_path / "machine" / sub))
    monkeypatch.setenv("S3DGRAPHY_PLUGINS_DEV_DIR", str(PKG))
    from s3dgraphy.em import host as H
    from s3dgraphy.em import plugins as PL
    PL.reset()
    # the library imported by other tests (test_quote_pt*: «from quote import
    # paleo») would shadow the plugin's own module: the loader refuses that
    for k in [k for k in sys.modules if k == "quote" or k.startswith("quote.")]:
        monkeypatch.delitem(sys.modules, k)
    got = [p for p in PL.sync("emstudio", dev=True) if p.id == "quote"]
    assert got and got[0].state == "loaded", got and got[0].problems
    host = H.ScriptHost(_bench(), author=AUTHOR)
    previous = H.install(host)

    def run(command, **slots):
        res = PL.invoke("quote", command, slots, author=AUTHOR)
        assert res.ok, res.message + json.dumps(res.data.get("messages"), ensure_ascii=False)
        return res.data["value"]
    run.host = host
    try:
        yield run
    finally:
        PL.reset()
        H.uninstall()
        if previous is not None and not isinstance(previous, H.ScriptHost):
            H.install(previous)


def test_the_commands_compute_and_the_grammar_reads(tmp_path, session):
    from s3dgraphy import paleosurface as G
    folder = tmp_path / "site"
    folder.mkdir()
    geo = session("quote.interpolate", category="GEO", epoch="EP.GEO", name="Tetto del geologico")
    att = session("quote.interpolate", category="ATT", epoch="EP.MOD", name="Piano attuale")
    assert geo["cited"] == 9 and geo["cross_validation"]["rmse"] is not None
    g = session.host.graph()
    it = G.interpolation_of(g, geo["combiner_id"])          # read by the grammar alone
    assert it["software"][0]["name"] == "quote" and it["params_origin"]["tension"]["origin"] == "default"
    dem = session("quote.dem", unit=geo["unit_id"], folder=str(folder), at=AT)
    assert (folder / dem["url"]).is_file() and G.dem_of(session.host.graph(), geo["unit_id"]) == dem["resource_id"]
    c = session("quote.contours", unit=geo["unit_id"], folder=str(folder), interval=0.5, at=AT)
    assert c["lines"] >= 1 and (folder / c["url"]).is_file()
    m = session("quote.mesh", unit=geo["unit_id"], folder=str(folder), at=AT)
    assert m["triangles"] > 0 and (folder / m["url"]).is_file()
    res = session.host.graph().find_node_by_id(m["resource_id"])
    assert res.data[G.MESH_MARK] == geo["unit_id"]
    b = session("quote.burial", top=att["unit_id"], bottom=geo["unit_id"], folder=str(folder), step=5, at=AT)
    assert b["stats"]["cells"] > 0 and b["classes"]
    maps = G.burial_maps(session.host.graph())
    assert maps and maps[0]["combiner"] == b["combiner_id"]
    chk = session("quote.attgeo", unit=geo["unit_id"])
    assert chk["n"] == 9 and chk["equal"]["n"] == 9
    assert [p for p in G.check(session.host.graph()) if p["level"] == "error"] == []


def test_a_command_refuses_in_two_languages(session):
    from s3dgraphy.em import plugins as PL
    res = PL.invoke("quote", "quote.interpolate", {"category": "NONE"}, author=AUTHOR)
    assert not res.ok
    msgs = res.data.get("messages") or {}
    assert "punto quota" in msgs.get("it", "") and "spot height" in msgs.get("en", "")
