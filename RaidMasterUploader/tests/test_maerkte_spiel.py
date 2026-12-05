"""MARKT-ALLE S2d (Uploader 2.3.42): weitere Märkte der eigenen Figuren aus dem Zweig "maerkte" nach <AddOns>/AHSentinel_Fremd/Maerkte.lua.
Fremd.lua bleibt format = 1 (AHS bis 0.65.579 liest nur das); Maerkte.lua ergänzt maerkte_format = 2 und maerkte = { [kennung] = {...} }."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0, AHledger  # noqa: E402
from test_markt_kennung import sv  # noqa: E402

RP = "forever.rp.alliance.eu"
NO = "forever.normal.horde.us"
LUA = shutil.which("lua5.1") or shutil.which("lua")


def tabelle(markt: str, stand: int, n: int = 3, basis: int = 100) -> bytes:
    rows = "".join(f"{i}:{basis + i}:{basis - 10 + i}:5:{basis - 5}:{basis + 1}:{basis - 20}:{basis + 20}:35\n" for i in range(1, n + 1))
    return f"AHL1|{markt.replace('.', '/')}|{stand}|{n}\n{rows}".encode("ascii")


class Text(unittest.TestCase):
    def test_parse_table_fremder_markt_nur_mit_kennung(self):
        body = tabelle(RP, T0)
        with self.assertRaises(ValueError):
            fremd.parse_table(body, T0)                                               # Vorgabe = unser Markt -> abgelehnt wie bisher
        stand, items = fremd.parse_table(body, T0, "forever/rp/alliance/eu")
        self.assertEqual((stand, items[1]), (T0, (101, 91, 5, 95, 101, 80, 120, 35)))   # (median, minBuyout, menge, med7, med30, tief30, hoch30, absatz×10)

    def test_lua_zusammen_mit_fremd_lua(self):
        if not LUA:
            self.skipTest("kein lua")
        _s, rp = fremd.parse_table(tabelle(RP, T0 - 3600), T0, "forever/rp/alliance/eu")
        _s, no = fremd.parse_table(tabelle(NO, T0 - 49 * 3600, n=2, basis=500), T0, "forever/normal/horde/us")
        text = fremd.maerkte_lua_text({RP: (T0 - 3600, T0 - 600, rp), NO: (T0 - 49 * 3600, T0 - 49 * 3600, no)}, T0)
        own = fremd.lua_text(T0 - 1800, T0 - 1700, {7: (100, 90, 5, 95, 99, 80, 120, 30)})
        prog = own + text + """
local db = AHSentinelFremdDB
assert(db.format == 1 and db.markt == "forever.pvp.horde.eu" and db.items[7][1] == 90)            -- Format 1 unverändert (alte AHS)
assert(db.maerkte_format == 2)
local r = db.maerkte["forever.rp.alliance.eu"]
assert(r.quelle == "AHledger" and r.stand == %d and r.geholt == %d and r.veraltet == nil)
assert(r.felder[1] == "minBuyout" and r.felder[4] == "absatzTag" and #r.felder == 8)
assert(r.items[1][1] == 91 and r.items[1][2] == 101 and r.items[1][3] == 5 and r.items[1][4] == 3.5 and r.items[1][8] == 120)
assert(db.maerkte["forever.normal.horde.us"].veraltet == true)                                     -- > 48 Std.
local u = db.maerkte["forever.pvp.horde.eu"]
assert(u.items == db.items and u.stand == db.stand and u.geholt == db.geholt and u.felder == db.felder)   -- Verweis, keine Kopie
local n = 0; for _ in pairs(db.maerkte) do n = n + 1 end; assert(n == 3)
print("ok")""" % (T0 - 3600, T0 - 600)
        r = subprocess.run([LUA, "-"], input=prog.encode(), capture_output=True)
        self.assertEqual(r.stdout.strip(), b"ok", r.stderr)

    def test_ohne_fremd_lua_kein_fehler(self):
        if not LUA:
            self.skipTest("kein lua")
        prog = fremd.maerkte_lua_text({}, T0) + 'assert(next(AHSentinelFremdDB.maerkte) == nil and AHSentinelFremdDB.format == nil)\nprint("ok")'
        r = subprocess.run([LUA, "-"], input=prog.encode(), capture_output=True)
        self.assertEqual(r.stdout.strip(), b"ok", r.stderr)

    def test_eigene_maerkte(self):
        d = tempfile.mkdtemp()
        try:
            self.assertEqual(fremd.eigene_maerkte(d), [])                                 # keine AHSentinel.lua
            with open(os.path.join(d, "AHSentinel.lua"), "wb") as f:
                f.write(sv({"A-R": fremd.MARKT, "B-R": RP, "C-R": NO, "D-R": "era.?.horde.eu.firemaw", "E-R": "forever.?.horde.eu"}))
            self.assertEqual(fremd.eigene_maerkte(d), [NO, RP])                            # nur Forever, ohne "?", ohne unseren
            self.assertEqual(fremd.eigene_maerkte(None), [])
        finally:
            shutil.rmtree(d)


class ImUploader(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.tmp = tempfile.mkdtemp()
        self.addons = os.path.join(self.tmp, "AddOns")
        self.svd = os.path.join(self.tmp, "SV")
        os.makedirs(self.addons)
        os.makedirs(self.svd)
        self.figuren({"Figur-Realm": fremd.MARKT, "Zweit-Realm": RP})
        self.clock = [float(T0 + 60)]
        self.logs: list[str] = []
        self.net = AHledger(self.clock)
        self.f = fremd.Fremd({"fremdpreise": True}, {}, lambda: None, self.logs.append, "2.3.42", self.addons, self.svd, get=self.net,
                             clock=lambda: self.clock[0], shared=fremd.Shared(self.api, fremd.machine_id("PC"), sleep=lambda s: None))
        self.f.log = self.logs.append

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def figuren(self, m):
        with open(os.path.join(self.svd, "AHSentinel.lua"), "wb") as f:
            f.write(sv(m))

    def zweig(self, tabellen: dict, meta: dict):
        e = {f"{k}.txt": self.api.blob(b) for k, b in tabellen.items()}
        e[fremd.MAERKTE_META] = self.api.blob(json.dumps({"format": 1, "maerkte": meta}).encode())
        self.gh.refs[fremd.MAERKTE_ZWEIG] = self.api.commit("Märkte", self.api.make_tree(e))

    def datei(self, name):
        with open(os.path.join(self.addons, fremd.ADDON, name), "rb") as f:
            return f.read()

    def weiter(self, sek):
        self.clock[0] += sek

    def test_ablauf(self):
        self.zweig({RP: tabelle(RP, T0 - 600)}, {RP: {"stand": T0 - 600, "geholt": T0 - 300}})
        self.assertEqual(self.f.maerkte_tick(self.clock[0]), "geschrieben")
        text = self.datei(fremd.MAERKTE_LUA).decode()
        self.assertIn(f'["{RP}"] = {{', text)
        self.assertIn(f"stand = {T0 - 600},", text)
        self.assertIn(f"geholt = {T0 - 300},", text)
        self.assertNotIn("veraltet", text.split("db.maerkte = {")[1].split("\nif ")[0])
        self.assertTrue(self.datei(fremd.ADDON + ".toc").endswith(b"Fremd.lua\nMaerkte.lua\n"))
        self.assertIn(f"Weitere Märkte: {RP} (3 Items) für AHSentinel bereit.", self.logs)
        self.assertIsNone(self.f.maerkte_tick(self.clock[0] + 60))                         # höchstens 1× je Stunde
        self.weiter(fremd.MAERKTE_PRUEF + 3600)
        self.assertEqual(self.f.maerkte_tick(self.clock[0]), "gleich")
        self.zweig({RP: tabelle(RP, int(self.clock[0]) - 60, n=4)}, {RP: {"stand": int(self.clock[0]) - 60, "geholt": int(self.clock[0])}})
        self.weiter(fremd.MAERKTE_PRUEF + 3600)
        self.assertEqual(self.f.maerkte_tick(self.clock[0]), "geschrieben")
        self.assertIn("[4] = {", self.datei(fremd.MAERKTE_LUA).decode())

    def test_veraltet_nach_48_std_neu_geschrieben(self):
        self.zweig({RP: tabelle(RP, T0 - 600)}, {RP: {"stand": T0 - 600, "geholt": T0 - 300}})
        self.f.maerkte_tick(self.clock[0])
        self.clock[0] = T0 - 600 + fremd.VERALTET + 1
        self.assertEqual(self.f.maerkte_tick(self.clock[0]), "geschrieben")                  # gleiche Tabelle, aber jetzt veraltet
        self.assertIn("\t\tveraltet = true,", self.datei(fremd.MAERKTE_LUA).decode())
        self.assertIn(f"Weitere Märkte: {RP} (3 Items, veraltet) für AHSentinel bereit.", self.logs)

    def test_markt_ohne_tabelle_und_ungueltige(self):
        self.figuren({"A-R": RP, "B-R": NO})
        self.zweig({NO: tabelle(RP, T0)}, {NO: {"stand": T0, "geholt": T0}})                  # Datei für NO trägt den Kopf von RP
        self.assertEqual(self.f.maerkte_tick(self.clock[0]), "keine")
        self.assertIn(f"Weitere Märkte: Tabelle {NO} verworfen (anderer Markt (forever/rp/alliance/eu)).", self.logs)
        self.assertIn(f"Weitere Märkte: keine Tabelle; noch ohne Tabelle: {NO}, {RP}.", self.logs)
        self.assertIn("db.maerkte = {\n}", self.datei(fremd.MAERKTE_LUA).decode())

    def test_ohne_weiteren_markt_nichts(self):
        self.figuren({"A-R": fremd.MARKT})
        self.zweig({RP: tabelle(RP, T0)}, {RP: {"stand": T0, "geholt": T0}})
        self.assertIsNone(self.f.maerkte_tick(self.clock[0]))
        self.assertFalse(os.path.exists(os.path.join(self.addons, fremd.ADDON, fremd.MAERKTE_LUA)))
        n = len(self.gh.calls)
        self.weiter(fremd.MAERKTE_PRUEF + 3600)
        self.f.maerkte_tick(self.clock[0])
        self.assertEqual(len(self.gh.calls), n)                                              # nicht einmal ein Daten-Repo-Abruf

    def test_ohne_daten_repo_nichts(self):
        f2 = fremd.Fremd({"fremdpreise": True}, {}, lambda: None, [].append, "2.3.42", self.addons, self.svd, get=self.net,
                         clock=lambda: self.clock[0], shared=None)
        self.assertIsNone(f2.maerkte_tick(self.clock[0]))

    def test_toc_reihenfolge_mit_param_und_fremd(self):
        self.zweig({RP: tabelle(RP, T0)}, {RP: {"stand": T0, "geholt": T0}})
        self.f.maerkte_tick(self.clock[0])
        fremd.write_param(self.addons, b"AHSentinelParamDB = {}\n")
        self.assertTrue(self.datei(fremd.ADDON + ".toc").endswith(b"Fremd.lua\nParam.lua\nMaerkte.lua\n"))
        fremd.write_addon(self.addons, fremd.lua_text(T0, T0, {}))
        self.assertTrue(self.datei(fremd.ADDON + ".toc").endswith(b"Fremd.lua\nParam.lua\nMaerkte.lua\n"))  # Fremd.lua neu: .toc behält beide

    def test_fehler_stoert_preisabruf_nicht(self):
        orig = fremd.Fremd.maerkte_tick
        fremd.Fremd.maerkte_tick = lambda self, now: (_ for _ in ()).throw(OSError("weg"))
        try:
            r = self.f.tick()
        finally:
            fremd.Fremd.maerkte_tick = orig
        self.assertIsNotNone(r)
        self.assertIn("Weitere Märkte: nicht lesbar", "\n".join(self.logs))
        self.assertEqual(len(self.net.calls), 1)                                             # genau ein AHledger-Abruf wie ohne

    def test_keine_namen_im_protokoll_und_in_der_datei(self):
        self.zweig({RP: tabelle(RP, T0)}, {RP: {"stand": T0, "geholt": T0}})
        self.f.maerkte_tick(self.clock[0])
        text = "\n".join(self.logs) + self.datei(fremd.MAERKTE_LUA).decode() + json.dumps(self.f.s)
        for name in ("Figur", "Zweit", "Realm"):
            self.assertNotIn(name, text)


if __name__ == "__main__":
    unittest.main()
