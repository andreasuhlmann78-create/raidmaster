"""Eigene Preistabelle für Forever: Tabelle (Zweig "forever" im privaten Daten-Repo) wird beim Schreiben von Fremd.lua eingemischt.

Nachbau: FakeGitHub (test_daten) mit Zweig "ahledger" (Zentral-Tabelle, von = zentral) und Zweig "forever" (forever.txt + forever.json wie
forever/teilen.py im Job-Repo). Belegt: Mischung je Feld, Rückfall auf Zentral (5 Fälle), Umschalter, nahtloser Wechsel, Format für AHSentinel
(lua5.1 + der echte Leser F:Get aus AHSentinel/Fremd.lua, wenn das AHS-Repo daneben liegt), Zweig "ahledger" bleibt rein.
"""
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

T0 = 1797847456
LUA = shutil.which("lua5.1") or shutil.which("lua")
AHS = os.environ.get("AHS_REPO", "/home/claude/ahanalyzerpro")

# Zentral: 3 Items. Forever: 2589 (alle Werte anders), 2592 (Median leer -> Zentral bleibt), 7777 (nur Forever). 4000 nur Zentral.
ZENTRAL_ROWS = ["2589:30:28:100:29:31:20:40:3060", "2592:250:206:30:240:260:200:300:50", "4000:9:8:7:6:5:4:3:2"]
FOREVER_ROWS = ["2589:33:27:120:34:35:21:41:999", "2592::205:31::::::", "7777:70:60:5:::::"]


def zentral_table(stand):
    return ("\n".join([f"AHL1|forever/pvp/horde/eu|{stand}|{len(ZENTRAL_ROWS)}"] + ZENTRAL_ROWS) + "\n").encode()


def forever_text(stand, rows=None, markt="forever/pvp/horde/eu"):
    rows = FOREVER_ROWS if rows is None else rows
    return ("\n".join(["# Kommentarzeile | Stand x | Haus 113", f"GSF1|{markt}|{stand}|{len(rows)}"] + rows) + "\n").encode()


class Basis(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.tmp = tempfile.mkdtemp()
        self.adir = os.path.join(self.tmp, "AddOns")
        os.makedirs(self.adir)
        self.clock = [float(T0 + 600)]
        self.zentral(T0 - 2000)
        self.st = {}
        self.f = self.neu()

    def neu(self):
        sh = fremd.Shared(self.api, fremd.machine_id("PC"), sleep=lambda s: None)
        f = fremd.Fremd({"fremdpreise": True}, self.st, lambda: None, [].append, "2.3.50", self.adir, None,
                        get=lambda u, h: (_ for _ in ()).throw(AssertionError("kein AHledger-Abruf erwartet")),
                        clock=lambda: self.clock[0], shared=sh)
        f.logs = []
        f.log = f.logs.append
        return f

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def zweig(self, name, files: dict):
        tree = self.api.make_tree({k: self.api.blob(v) for k, v in files.items()})
        c = self.api.commit("x", tree)
        if self.api.head(name):
            self.api.set_ref(name, c)
        else:
            self.api.create_ref(name, c)

    def zentral(self, stand):
        meta = {"format": 1, "markt": fremd.MARKT, "stand": stand, "geholt": int(self.clock[0]) - 60, "abruf": int(self.clock[0]) - 60,
                "von": fremd.ZENTRAL, "etag": '"e"', "nennung": fremd.NENNUNG}
        self.zweig(fremd.SHARE_BRANCH, {fremd.SHARE_TABLE: zentral_table(stand), fremd.SHARE_META: json.dumps(meta).encode()})

    def forever(self, stand=T0 - 1000, aktiv=True, tage=3, absatz=None, text=None, meta_stand=None, markt="forever/pvp/horde/eu"):
        meta = {"format": 1, "markt": markt, "haus": 113, "stand": stand if meta_stand is None else meta_stand, "items": 3,
                "tage": tage, "aktiv": aktiv, "markt_art": "median_stueck", "fehler_folge": 0}
        if absatz is not None:
            meta["absatz"] = absatz
        self.zweig(fremd.FOREVER_ZWEIG, {fremd.FOREVER_TXT: text if text is not None else forever_text(stand),
                                          fremd.FOREVER_META: json.dumps(meta).encode()})

    def lua_text(self):
        with open(os.path.join(self.adir, fremd.ADDON, fremd.LUA), encoding="utf-8") as fh:
            return fh.read()

    def lua_items(self):
        """{iid: [Werte als Text]} – mit lua5.1 geladen (echtes Lua), sonst übersprungen."""
        if not LUA:
            self.skipTest("lua fehlt")
        p = os.path.join(self.adir, fremd.ADDON, fremd.LUA)
        code = (f"dofile([[{p}]]); local d = AHSentinelFremdDB; local o = {{}}; "
                "for id, e in pairs(d.items) do local t = {} for i = 1, #d.felder do t[#t + 1] = tostring(e[i]) end "
                "o[#o + 1] = id .. '=' .. table.concat(t, ',') end table.sort(o); print(table.concat(o, ';')); "
                "print(table.concat(d.felder, ','), tostring(d.stand), tostring(d.herkunft and d.herkunft.forever))")
        r = subprocess.run([LUA, "-e", code], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        zeilen = r.stdout.strip().split("\n")
        items = {int(x.split("=")[0]): x.split("=")[1].split(",") for x in zeilen[0].split(";")}
        return items, zeilen[1].split("\t")


class ZentralFelder(unittest.TestCase):
    """UP-HERKUNFT1: zentral_felder zählt nur Items mit Bits ≠ 0 und mindestens einem gefüllten Feld ohne Bit."""
    def test_zaehlung(self):
        voll = (1, 2, 3, 4, 5, 6, 7, 8)
        self.assertEqual(fremd.zentral_felder({1: voll}, {1: 255}), 0)                       # alles aus Forever
        self.assertEqual(fremd.zentral_felder({1: voll}, {1: 255 - 32}), 1)                  # med30 aus Zentral
        self.assertEqual(fremd.zentral_felder({1: (1, 2, 3, None, None, None, None, None)}, {1: 7}), 0)   # Rest leer -> zählt nicht
        self.assertEqual(fremd.zentral_felder({1: voll}, {1: 0}), 0)                         # ganz Zentral -> zählt bei "zentral", nicht hier
        self.assertEqual(fremd.zentral_felder({1: (1, 2, 3, None, None, None, None, 9)}, {1: 7}), 1)      # nur Absatz aus Zentral
        self.assertEqual(fremd.zentral_felder({}, {5: 7}), 0)                                # Item fehlt -> kein Fehler


class Mischen(Basis):
    def test_felder_je_quelle_und_bits(self):
        self.forever()
        self.assertEqual(self.f.tick(), "geteilt")
        items, (felder, stand, n_forever) = self.lua_items()
        self.assertEqual(felder, "minBuyout,median,menge,absatzTag,med7,med30,tief30,hoch30,herkunft")
        # 2589: min/median/menge aus Forever (27/33/120); med7.. und Absatz aus Zentral (3 Tage < 7, absatz nicht freigegeben)
        self.assertEqual(items[2589], ["27", "33", "120", "306", "29", "31", "20", "40", "7"])
        # 2592: Forever-Median leer -> Zentral 250 bleibt; min/menge aus Forever -> Bits 1+4
        self.assertEqual(items[2592], ["205", "250", "31", "5", "240", "260", "200", "300", "5"])
        self.assertEqual(items[7777], ["60", "70", "5", "nil", "nil", "nil", "nil", "nil", "7"])     # nur Forever: kommt dazu
        self.assertEqual(items[4000], ["8", "9", "7", "0.2", "6", "5", "4", "3", "0"])            # nur Zentral: unverändert, Bits 0
        self.assertEqual(stand, str(T0 - 1000))                                                   # neuerer der beiden Stände
        self.assertEqual(n_forever, "3")
        self.assertIn('nennung = "Market data",', self.lua_text())                 # neutral, ohne Quelle
        for name in ("AHledger", "ahledger"):                         # gemischte Datei: keine Quelle genannt
            self.assertNotIn(name, self.lua_text())
        self.assertEqual(self.st["fremd"]["forever_status"], "gemischt")
        # UP-HERKUNFT1: 2589 (med7.. und Absatz aus Zentral) und 2592 (Median usw. aus Zentral) zählen, 7777 (nur Forever, Rest leer) nicht
        self.assertTrue(any("3 Items daraus (davon 2 mit einzelnen Werten wie 30-Tage-Werten/Absatz aus der Zentral-Tabelle), "
                            "1 ganz aus der Zentral-Tabelle." in x for x in self.f.logs), self.f.logs)
        self.assertIn("forever = 3, zentral = 1, zentral_felder = 2 }", self.lua_text())
        self.assertTrue(any("Fremdpreise: zentrale Tabelle (Stand" in x and ") geladen (Rückfall und fehlende Werte) – 3 Items" in x
                            for x in self.f.logs), self.f.logs)
        self.assertFalse(any(") übernommen" in x for x in self.f.logs), self.f.logs)

    def test_tage_und_absatz_schalten_felder_frei(self):
        self.forever(tage=30, absatz=True)
        self.f.tick()
        items, _ = self.lua_items()
        self.assertEqual(items[2589], ["27", "33", "120", "99.9", "34", "35", "21", "41", "255"])
        self.assertIn("zentral_felder = 1 }", self.lua_text())        # alle Felder frei: nur noch 2592 (Forever-Felder leer) mit Zentral-Werten
        self.forever(tage=7, absatz=False)
        self.clock[0] += fremd.FOREVER_PRUEF + 700
        self.assertEqual(self.f.forever_tick(self.clock[0]), "geschrieben")
        items, _ = self.lua_items()
        self.assertEqual(items[2589], ["27", "33", "120", "306", "34", "31", "20", "40", "23"])

    def test_zweig_ahledger_bleibt_rein(self):
        self.forever()
        self.f.tick()
        meta, tsha = fremd.Shared(self.api, "x").read()
        self.assertEqual(self.api.blob_text(tsha), zentral_table(T0 - 2000))
        self.assertEqual(sorted(e["path"] for e in self.api.tree(self.api.head(fremd.SHARE_BRANCH))), [fremd.SHARE_TABLE, fremd.SHARE_META])


class Rueckfall(Basis):
    def nur_zentral(self, grund):
        items, (felder, stand, _n) = self.lua_items()
        self.assertEqual(felder, "minBuyout,median,menge,absatzTag,med7,med30,tief30,hoch30")    # Datei wie bis 2.3.49
        self.assertEqual(sorted(items), [2589, 2592, 4000])
        self.assertEqual(items[2589][:3], ["28", "30", "100"])
        self.assertNotIn("herkunft", self.lua_text())
        self.assertIn(f'nennung = "{fremd.NENNUNG}",', self.lua_text())          # reine Zentral-Datei wie bis 2.3.49
        self.assertIn('quelle = "AHledger",', self.lua_text())
        self.assertEqual(stand, str(T0 - 2000))
        self.assertIn(grund, self.st["fremd"]["forever_status"])

    def test_zweig_fehlt(self):
        self.f.tick()
        self.nur_zentral("keine Forever-Tabelle")

    def test_stand_aelter_als_2_5_std(self):
        self.forever(stand=int(self.clock[0]) - fremd.FOREVER_MAX - 1)
        self.f.tick()
        self.nur_zentral("älter als 2,5 Std.")

    def test_zu_alt_zeile_hoechstens_1x_je_stunde(self):
        def anzahl():
            return sum(1 for x in self.f.logs if x.startswith("Eigene Preistabelle zu alt (Stand "))

        def neu_schreiben(t):                                          # neuer, aber weiter zu alter Forever-Stand -> Fremd.lua wird neu geschrieben
            self.clock[0] = t
            self.forever(stand=int(t) - fremd.FOREVER_MAX - 1)
            self.st["fremd"]["forever_naechster"] = 0
            self.assertEqual(self.f.forever_tick(t), "geschrieben")

        t0 = self.clock[0]
        self.forever(stand=int(t0) - fremd.FOREVER_MAX - 1)
        self.f.tick()
        self.assertEqual(anzahl(), 1, self.f.logs)
        self.assertTrue(next(x for x in self.f.logs if x.startswith("Eigene Preistabelle zu alt")).endswith(") – Zentral-Tabelle als Rückfall."))
        for d in (600, 1800, 3599):
            neu_schreiben(t0 + d)
        self.assertEqual(anzahl(), 1)                                   # 3× neu geschrieben innerhalb 1 Std.: keine weitere Zeile
        neu_schreiben(t0 + 3600)
        self.assertEqual(anzahl(), 2)                                   # nach 1 Std. wieder
        self.assertEqual(self.st["fremd"]["forever_status"], "Forever-Stand älter als 2,5 Std.")    # Logik unverändert
        self.assertNotIn("herkunft", self.lua_text())

    def test_andere_rueckfall_gruende_ohne_zu_alt_zeile(self):
        self.forever(aktiv=False)
        self.f.tick()
        self.assertFalse(any(x.startswith("Eigene Preistabelle zu alt") for x in self.f.logs))

    def test_gemessener_verzug_bleibt_eigene_tabelle(self):
        # UP-HERKUNFT1 (b): vor dem nächsten Stand ist der vorige ~126,5 Min. alt -> weiter eigene Tabelle (mit 2 Std. war das Rückfall)
        self.forever(stand=int(self.clock[0]) - int(126.5 * 60))
        self.f.tick()
        self.assertEqual(self.st["fremd"]["forever_status"], "gemischt")
        self.assertIn("herkunft", self.lua_text())

    def test_151_min_rueckfall(self):
        self.forever(stand=int(self.clock[0]) - 151 * 60)               # ein Stand ausgefallen -> Rückfall wie bisher
        self.f.tick()
        self.nur_zentral("älter als 2,5 Std.")

    def test_genau_2_5_std_gilt_noch(self):
        self.forever(stand=int(self.clock[0]) - fremd.FOREVER_MAX)
        self.f.tick()
        self.assertEqual(self.st["fremd"]["forever_status"], "gemischt")

    def test_umschalter_aus(self):
        self.forever(aktiv=False)
        self.f.tick()
        self.nur_zentral("Umschalter")

    def test_kaputte_tabelle(self):
        for text in (forever_text(T0 - 1000, rows=["2589:33:27"]), b"GSF1|forever/pvp/horde/eu|1|1\n1:1:1:1:::::\n",
                     forever_text(T0 - 1000)[:-30]):
            with self.subTest(text=text[:40]):
                self.setUp()
                self.forever(text=text)
                self.f.tick()
                self.nur_zentral("keine Forever-Tabelle")
                self.tearDown()

    def test_vermerk_stand_passt_nicht(self):
        self.forever(meta_stand=T0 - 999)
        self.f.tick()
        self.nur_zentral("keine Forever-Tabelle")

    def test_anderer_markt(self):
        self.forever(text=forever_text(T0 - 1000, markt="forever/pvp/alliance/eu"), markt="forever/pvp/alliance/eu")
        self.f.tick()
        self.nur_zentral("keine Forever-Tabelle")

    def test_vermerk_anderer_markt(self):
        self.forever(markt="forever/pvp/alliance/eu")                     # Tabelle richtig, Vermerk nennt anderen Markt
        self.f.tick()
        self.nur_zentral("anderer Markt")

    def test_grenze_ist_2_5_std(self):
        self.assertEqual(fremd.FOREVER_MAX, 9000)                         # 2,5 Std.

    def test_vermerk_kaputt(self):
        self.zweig(fremd.FOREVER_ZWEIG, {fremd.FOREVER_TXT: forever_text(T0 - 1000), fremd.FOREVER_META: b"{kaputt"})
        self.f.tick()
        self.nur_zentral("keine Forever-Tabelle")

    def test_daten_repo_fehler_beim_lesen(self):
        self.forever()
        alt = self.f._forever_lesen
        self.f._forever_lesen = lambda now: (_ for _ in ()).throw(OSError("weg"))
        self.f.tick()
        self.f._forever_lesen = alt
        self.nur_zentral("nicht lesbar")


class Nahtlos(Basis):
    def test_neuer_forever_stand_ohne_neue_zentral(self):
        self.forever(stand=T0 - 1000)
        self.assertEqual(self.f.tick(), "geteilt")
        self.assertEqual(self.lua_items()[1][1], str(T0 - 1000))
        self.clock[0] += 120
        self.assertEqual(self.f.forever_tick(self.clock[0]), None)                    # noch nicht wieder dran
        self.forever(stand=T0 + 500, text=forever_text(T0 + 500, rows=["2589:44:43:1:::::"]))
        self.clock[0] += fremd.FOREVER_PRUEF + 700
        self.assertEqual(self.f.forever_tick(self.clock[0]), "geschrieben")
        items, (_f, stand, _n) = self.lua_items()
        self.assertEqual(stand, str(T0 + 500))
        self.assertEqual(items[2589][:3], ["43", "44", "1"])
        self.assertEqual(items[2592][:3], ["206", "250", "30"])                         # nicht mehr in Forever -> Zentral
        self.clock[0] += fremd.FOREVER_PRUEF + 700
        self.assertEqual(self.f.forever_tick(self.clock[0]), "gleich")

    def test_veraltet_wird_ohne_neue_daten_zurueckgenommen(self):
        self.forever(stand=T0 - 1000)
        self.f.tick()
        self.clock[0] = T0 - 1000 + fremd.FOREVER_MAX + 1 + fremd.FOREVER_PRUEF
        self.assertEqual(self.f.forever_tick(self.clock[0]), "geschrieben")
        self.assertNotIn("herkunft", self.lua_text())

    def test_umschalter_aus_und_wieder_an_ohne_neue_version(self):
        self.forever()
        self.f.tick()
        self.forever(aktiv=False)
        self.clock[0] += fremd.FOREVER_PRUEF + 700
        self.assertEqual(self.f.forever_tick(self.clock[0]), "geschrieben")
        self.assertNotIn("herkunft", self.lua_text())
        self.forever(aktiv=True)
        self.clock[0] += fremd.FOREVER_PRUEF + 700
        self.assertEqual(self.f.forever_tick(self.clock[0]), "geschrieben")
        self.assertIn("herkunft", self.lua_text())

    def test_ohne_daten_repo_wie_bisher(self):
        f = fremd.Fremd({"fremdpreise": True}, {}, lambda: None, [].append, "2.3.50", self.adir, None, get=None, shared=None)
        self.assertIsNone(f.forever_tick(self.clock[0]))


class AHSLeser(Basis):
    """Echter Leser: AHSentinel/Fremd.lua (F:DB, F:Cols, F:Get) mit kleinen Stubs in lua5.1 – nur lesen, AHS wird nicht geändert."""

    def test_ahs_get_liest_gemischte_datei(self):
        quelle = os.path.join(AHS, "Fremd.lua")
        if not (LUA and os.path.isfile(quelle)):
            self.skipTest("lua oder AHS-Repo fehlt")
        self.forever()
        self.f.tick()
        p = os.path.join(self.adir, fremd.ADDON, fremd.LUA)
        stub = (
            "local A = { MARKET_ALL = 'Alle', SafeString = string } AHAnalyzerPro = A "
            "function A:Global(n) return _G[n] end function A:IsForever() return true end function A:PlayerFaction() return 'Horde' end "
            "function A:MarketKey() return 'Alle|Horde' end function A:On() end A.L = setmetatable({}, { __index = function(_, k) return k end }) "
            "A.Fremd = nil local mods = {} "
            "setmetatable(A, { __index = function(t, k) return nil end }) "
            "time = function() return %d end "
            "local chunk = assert(loadfile([[%s]])) chunk('AHSentinel', A) "
            "dofile([[%s]]) "
            "local F = A.Fremd assert(F, 'Fremd fehlt') "
            "local function show(id) local r = F:Get(id) if not r then return 'nil' end "
            "return table.concat({ tostring(r.minBuyout), tostring(r.median), tostring(r.menge), tostring(r.absatzTag), tostring(r.med7), "
            "tostring(r.herkunft) }, ',') end "
            "print(show(2589)) print(show(2592)) print(show(7777)) print(show(4000)) print(F:DB().nennung)"
        ) % (int(self.clock[0]), quelle, p)
        r = subprocess.run([LUA, "-e", stub], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        z = r.stdout.strip().split("\n")
        self.assertEqual(z[0], "27,33,120,306,29,nil")              # herkunft wird vom AHS-Leser ignoriert (unbekanntes Feld)
        self.assertEqual(z[1], "205,250,31,5,240,nil")
        self.assertEqual(z[2], "60,70,5,nil,nil,nil")
        self.assertEqual(z[3], "8,9,7,0.2,6,nil")
        self.assertEqual(z[4], "Market data")


class Reine(unittest.TestCase):
    def test_mischen_ohne_forever_gibt_zentral_zurueck(self):
        z = {1: (1, 1, 1, None, None, None, None, None)}
        self.assertIs(fremd.forever_mischen(z, None, {}, T0)[0], z)
        self.assertIs(fremd.forever_mischen(z, {}, {"aktiv": True}, T0)[0], z)

    def test_forever_parse_prueft_wie_parse_table(self):
        stand, items = fremd.forever_parse(forever_text(T0 - 10), T0)
        self.assertEqual((stand, sorted(items)), (T0 - 10, [2589, 2592, 7777]))
        for kaputt in (forever_text(T0 - 10)[1:], forever_text(T0 - 10).replace(b"GSF1", b"AHL1"), forever_text(T0 + 10 ** 6)):
            with self.assertRaises(ValueError):
                fremd.forever_parse(kaputt, T0)


if __name__ == "__main__":
    unittest.main()
