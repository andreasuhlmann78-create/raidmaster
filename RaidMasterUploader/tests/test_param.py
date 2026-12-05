"""GEHIRN-PLUS Stufe 2 (Uploader 2.3.39): Param.lua der Cloud geprüft nach <AddOns>/AHSentinel_Fremd/ legen (+ .toc), höchstens 1× je Stunde."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
import gehirn  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0, AHledger  # noqa: E402


def param(stand=T0, an=True, items=None) -> bytes:
    items = items if items is not None else {7: (157.5, 0.5, 4), 8: (200.0, 0.0, 0)}
    return gehirn.param_lua(stand, items, an, "neu messbar besser" if an else "zu wenige Fälle", {"faelle": 300, "k": 1}).encode()


class Pruefen(unittest.TestCase):
    def test_gueltig(self):
        self.assertEqual(fremd.param_pruefen(param(), T0 + 60), {"stand": T0, "gueltig_bis": T0 + 86400, "an": True, "items": 2})

    def test_ungueltig(self):
        gut = param().decode()
        faelle = {
            "abgelaufen": (param(), T0 + 86400),
            "fremder Markt": (gut.replace(fremd.MARKT, "forever.pvp.horde.us").encode(), T0),
            "abgeschnitten": (gut[: len(gut) // 2].encode(), T0),
            "zu gross": (gut.encode() + b"-" * fremd.PARAM_MAX, T0),
            "Format nicht 1": (gut.replace("\tformat = 1,", "\tformat = 2,").encode(), T0),
            "Tabelle fehlt": (b"x = 1\n}", T0),
            "Zeiten ungültig": (param(stand=T0 + 3 * 86400), T0),
        }
        for grund, (data, now) in faelle.items():
            with self.assertRaises(ValueError, msg=grund) as cm:
                fremd.param_pruefen(data, now)
            self.assertIn(grund.split()[0], str(cm.exception), grund)

    def test_param_cloud_hat_markt_und_status(self):
        text = param().decode()
        self.assertIn(f'\tmarkt = "{fremd.MARKT}",', text)
        self.assertIn('[7] = { 158, 0.50, 4, "m" }', text)
        self.assertIn('[8] = { 200, 0.00, 0, "a" }', text)
        self.assertIn('felder = { "prior", "w", "n", "status" }', text)


class ImUploader(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.tmp = tempfile.mkdtemp()
        self.addons = os.path.join(self.tmp, "AddOns")
        os.makedirs(self.addons)
        self.clock = [float(T0 + 60)]
        self.logs = []
        self.net = AHledger(self.clock)
        self.f = fremd.Fremd({"fremdpreise": True}, {}, lambda: None, self.logs.append, "2.3.39", self.addons, None, get=self.net,
                             clock=lambda: self.clock[0], shared=fremd.Shared(self.api, fremd.machine_id("PC"), sleep=lambda s: None))
        self.f.log = self.logs.append

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def cloud(self, data: bytes):
        tree = self.api.make_tree({fremd.PARAM_PFAD: self.api.blob(data), "verlauf/index.json": self.api.blob(b"{}")})
        self.gh.refs[fremd.PARAM_ZWEIG] = self.api.commit("Gehirn", tree)

    def datei(self, name):
        with open(os.path.join(self.addons, fremd.ADDON, name), "rb") as f:
            return f.read()

    def test_legt_ins_spiel_und_toc(self):
        self.cloud(param())
        self.assertEqual(self.f.param_tick(self.clock[0]), "geschrieben")
        self.assertEqual(self.datei("Param.lua"), param())
        self.assertTrue(self.datei(fremd.ADDON + ".toc").endswith(b"Fremd.lua\nParam.lua\n"))
        self.assertIn("Gehirn-Parameter: für AHSentinel bereit", "\n".join(self.logs))
        self.assertIsNone(self.f.param_tick(self.clock[0] + 60))                  # höchstens 1× je Stunde
        self.clock[0] += fremd.PARAM_PRUEF + 3600
        self.assertEqual(self.f.param_tick(self.clock[0]), "gleich")              # gleiche Datei -> nichts geschrieben
        self.cloud(param(stand=T0 + 3600, an=False))
        self.clock[0] += fremd.PARAM_PRUEF + 3600
        self.assertEqual(self.f.param_tick(self.clock[0]), "geschrieben")
        self.assertIn(b"\tan = false,", self.datei("Param.lua"))

    def test_fremd_lua_schreiben_behaelt_param_in_der_toc(self):
        self.cloud(param())
        self.f.param_tick(self.clock[0])
        fremd.write_addon(self.addons, fremd.lua_text(T0, T0, {1: (1, 1, 1, 1, 1, 1, 1, 10)}))
        self.assertTrue(self.datei(fremd.ADDON + ".toc").endswith(b"Fremd.lua\nParam.lua\n"))
        neu = tempfile.mkdtemp(dir=self.tmp)
        fremd.write_addon(neu, fremd.lua_text(T0, T0, {}))                          # ohne Param.lua: .toc ohne Param.lua
        with open(os.path.join(neu, fremd.ADDON, fremd.ADDON + ".toc"), "rb") as f:
            self.assertTrue(f.read().endswith(b"Fremd.lua\n"))

    def test_ungueltig_nicht_ins_spiel(self):
        self.cloud(param().replace(fremd.MARKT.encode(), b"forever.rp.alliance.us"))
        self.assertEqual(self.f.param_tick(self.clock[0]), "ungueltig")
        self.assertFalse(os.path.exists(os.path.join(self.addons, fremd.ADDON, "Param.lua")))
        self.assertIn("Gehirn-Parameter: Datei der Cloud ungültig (fremder Markt)", "\n".join(self.logs))

    def test_ohne_daten_repo_oder_zweig_nichts(self):
        self.assertIsNone(self.f.param_tick(self.clock[0]))                       # Zweig fehlt
        f2 = fremd.Fremd({"fremdpreise": True}, {}, lambda: None, [].append, "2.3.39", self.addons, None, get=self.net,
                         clock=lambda: self.clock[0], shared=None)
        self.assertIsNone(f2.param_tick(self.clock[0]))                           # Spieler ohne Gilden-Daten-Repo

    def test_fehler_stoert_preisabruf_nicht(self):
        orig = fremd.Fremd.param_tick
        fremd.Fremd.param_tick = lambda self, now: (_ for _ in ()).throw(OSError("weg"))
        try:
            r = self.f.tick()
        finally:
            fremd.Fremd.param_tick = orig
        self.assertIsNotNone(r)                                                     # Preis-Schritt lief trotzdem
        self.assertIn("Gehirn-Parameter: nicht lesbar", "\n".join(self.logs))
        self.assertEqual(len(self.net.calls), 1)                                   # genau ein AHledger-Abruf wie ohne Param

    def test_lua_laedt_beide_dateien_wie_die_toc(self):
        lua = shutil.which("lua5.1") or shutil.which("lua")
        if not lua:
            self.skipTest("kein lua")
        self.cloud(param())
        self.f.param_tick(self.clock[0])
        fremd.write_addon(self.addons, fremd.lua_text(T0, T0, {7: (100, 90, 5, 95, 99, 80, 120, 30)}))
        ordner = os.path.join(self.addons, fremd.ADDON)
        dateien = [z for z in self.datei(fremd.ADDON + ".toc").decode().split("\n") if z and not z.startswith("##")]
        prog = "".join(f'dofile([[{os.path.join(ordner, d)}]])\n' for d in dateien) + \
            'assert(AHSentinelFremdDB.items[7][1] == 90 and AHSentinelParamDB.items[7][1] == 158 and AHSentinelParamDB.items[7][4] == "m")\nprint("ok")'
        r = subprocess.run([lua, "-"], input=prog.encode(), capture_output=True)
        self.assertEqual(r.stdout.strip(), b"ok", r.stderr)


if __name__ == "__main__":
    unittest.main()
