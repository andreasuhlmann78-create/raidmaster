"""GEHIRN-PLUS Stufe 1 (zentral/gehirn.py): Prior aus eigenen Scans + AKTUELLER AHledger-Tabelle, Prüfstein alt/neu, Param.lua, Lernquellen-Auflage."""
from __future__ import annotations

import gzip
import json
import os
import shutil
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import eigen  # noqa: E402
import fremd  # noqa: E402
import gehirn  # noqa: E402
import verlauf  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402


def sv(hist: dict[int, list[tuple]], crlf=True) -> bytes:
    """AHSentinel.lua wie im Spiel geschrieben (ohne Einrückung, CRLF): data[id].history = {{q, t, p[, u]}, …} + ein Feld danach."""
    z = ["AHSentinelDB = {", '["markets"] = {', "},", '["data"] = {']
    for iid, rows in hist.items():
        z += [f"[{iid}] = {{", '["history"] = {']
        for r in rows:
            t, p = r[0], r[1]
            z += ["{", '["q"] = 5,', f'["t"] = {t},', f'["p"] = {p},'] + (['["u"] = true,'] if len(r) > 2 and r[2] else []) + ["},"]
        z += ["},", '["name"] = "Testding",', "},"]
    z += ["},", "}"]
    return ("\r\n" if crlf else "\n").join(z).encode()


def tabelle(rows: dict[int, tuple], stand=T0) -> bytes:
    """rows: {id: (median, minBuyout, menge, med7, med30, absatz×10)} -> AHledger-Text (Felder nach Position)."""
    z = [f"AHL1|forever/pvp/horde/eu|{stand}|{len(rows)}"]
    for i, (med, mb, m, m7, m30, ax) in rows.items():
        z.append(f"{i}:{med}:{mb}:{m}:{m7 if m7 is not None else ''}:{m30 if m30 is not None else ''}:1:1:{ax}")
    return ("\n".join(z) + "\n").encode()


class Rechnung(unittest.TestCase):
    def test_lies_history_crlf_und_unbestaetigt(self):
        h = gehirn.lies_history(sv({7: [(T0 + 2, 120), (T0, 100), (T0 + 1, 999, True), (T0 + 3, 0)], 8: []}))
        self.assertEqual(h, {7: [(T0, 100), (T0 + 2, 120)]})                     # sortiert, ohne u, ohne p ≤ 0, leere history weg
        self.assertEqual(gehirn.lies_history(sv({7: [(T0, 100)]}, crlf=False)), {7: [(T0, 100)]})

    def test_prior_von_hand(self):
        # eigene 100,110,120,130 -> Median 115, n = 4; AHledger 200; k = 4 -> w = 0,5 -> 157,5
        self.assertEqual(gehirn.prior([100, 110, 120, 130], 200, 4), (157.5, 0.5))
        self.assertEqual(gehirn.prior([], 200, 4), (200.0, 0.0))                 # nur AHledger
        self.assertEqual(gehirn.prior([100, 110], None, 4), (105.0, 1.0))        # nur eigen
        self.assertEqual(gehirn.prior([], None, 4), (None, 0.0))
        self.assertEqual(gehirn.prior(list(range(1, 31)), 0 or None, 4)[0], gehirn._median(list(range(21, 31))))   # nur die letzten 10

    def test_ahl_merkmal_nach_position_und_plausibel(self):
        _s, t = fremd.parse_table(tabelle({1: (500, 400, 3, 300, 250, 10), 2: (500, 400, 3, None, 250, 10), 3: (5, 4000, 1, 50, 50, 0)}), T0 + 60)
        self.assertEqual(gehirn.ahl_wert(t[1], set(), 1), 300)                   # med7 = Feld 5 (nicht median 500, nicht minBuyout 400)
        self.assertEqual(gehirn.ahl_wert(t[2], set(), 2), 250)                   # ohne med7 -> med30
        self.assertIsNone(gehirn.ahl_wert(t[3], {3}, 3))                         # unplausibel -> kein AHledger-Anteil

    def test_pruefstein_gleiche_faelle_und_entscheid(self):
        # 300 Items: eigene Preise 100 (alt sagt 100), Ziel 150, AHledger med7 150 -> neu näher am Ziel
        hist = {i: [(T0 - 3600 * k, 100) for k in range(5, 0, -1)] + [(T0, 150)] for i in range(1, 301)}
        _s, t = fremd.parse_table(tabelle({i: (150, 150, 1, 150, 150, 10) for i in range(1, 301)}), T0 + 60)
        p = gehirn.pruefstein(hist, t, T0, set())
        self.assertEqual(p["faelle"], 300)
        self.assertEqual((p["alt_median"], p["alt_mittel"]), (0.3333, 0.3333))  # |100 − 150| / 150
        self.assertEqual(p["k"], 20)                                             # mehr AHledger-Gewicht = besser
        # k = 20, n = 5 -> w = 0,2 -> 0,2 × 100 + 0,8 × 150 = 140 -> |140 − 150| / 150 = 0,0667
        self.assertEqual(p["neu_median"], 0.0667)
        self.assertEqual(gehirn.entscheid(p), (True, "neu messbar besser"))

    def test_pruefstein_neu_schlechter_aus(self):
        hist = {i: [(T0 - 3600 * k, 100) for k in range(5, 0, -1)] + [(T0, 100)] for i in range(1, 301)}
        _s, t = fremd.parse_table(tabelle({i: (300, 300, 1, 300, 300, 10) for i in range(1, 301)}), T0 + 60)
        p = gehirn.pruefstein(hist, t, T0, set())
        an, grund = gehirn.entscheid(p)
        self.assertFalse(an)
        self.assertIn("nicht messbar besser", grund)

    def test_pruefstein_zeitgrenze_und_mindestfaelle(self):
        hist = {i: [(T0 - 3600 * k, 100) for k in range(5, 0, -1)] + [(T0 - gehirn.PRUEF_ABSTAND - 1, 150)] for i in range(1, 301)}
        _s, t = fremd.parse_table(tabelle({i: (150, 150, 1, 150, 150, 10) for i in range(1, 301)}), T0 + 60)
        p = gehirn.pruefstein(hist, t, T0, set())
        self.assertEqual(p, {"faelle": 0})                                      # Scan zu weit von der Tabelle -> kein gültiger Fall
        self.assertFalse(gehirn.entscheid(p)[0])
        p2 = gehirn.pruefstein({i: hist[i][:-1] + [(T0, 150)] for i in range(1, 100)}, t, T0, set())
        self.assertEqual(p2["faelle"], 99)
        self.assertIn("zu wenige Fälle (99 < 200)", gehirn.entscheid(p2)[1])

    def test_param_lua_ist_gueltiges_lua(self):
        lua = shutil.which("lua5.1") or shutil.which("lua")
        if not lua:
            self.skipTest("kein lua")
        text = gehirn.param_lua(T0, {7: (157.5, 0.5, 4), 8: (200.0, 0.0, 0)}, False, "zu wenige Fälle (0 < 200)",
                                {"faelle": 0, "k": 0.25})
        prog = text + '\nassert(AHSentinelParamDB.format == 1 and AHSentinelParamDB.items[7][1] == 158 and AHSentinelParamDB.items[7][4] == "m" and AHSentinelParamDB.felder[1] == "prior" and AHSentinelParamDB.an == false)' \
                      f'\nassert(AHSentinelParamDB.gueltig_bis == {T0 + 86400} and AHSentinelParamDB.k == 0.25)\nprint("ok")'
        r = subprocess.run([lua, "-"], input=prog.encode(), capture_output=True)
        self.assertEqual(r.stdout.strip(), b"ok", r.stderr)


class ImJob(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.out = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def aufbau(self, hist, rows, stand=T0, scan_t=T0):
        sh = fremd.Shared(self.api, "zentral", sleep=lambda s: None)
        sh.write({"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": stand, "geholt": stand}, table=tabelle(rows, stand))
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: stand + 60)
        vl.sichern()
        blob = gzip.compress(sv(hist))
        tree = self.api.make_tree({"aktuell/R/forever/K/AHSentinel.lua.gz": self.api.blob(blob)})
        self.gh.refs["main"] = self.api.commit("Daten", tree)
        sha = self.api.blob(blob)
        vfiles = {e["path"]: e["sha"] for e in self.api.tree(self.api.head(verlauf.BRANCH))}
        vfiles[eigen.DATEI] = self.api.blob(json.dumps({"format": 1, "gesehen": {sha: scan_t}, "zeilen": []}).encode())
        self.gh.refs[verlauf.BRANCH] = self.api.commit("x", self.api.make_tree(vfiles))
        return sha

    def zweig(self):
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        return {p: self.gh.blobs[s] for p, s in self.gh.trees[c["tree"]].items()}

    def test_ablauf_nur_einmal_je_scan_und_stand(self):
        hist = {i: [(T0 - 3600 * k, 100) for k in range(5, 0, -1)] + [(T0, 150)] for i in range(1, 301)}
        rows = {i: (150, 150, 1, 150, 150, 10) for i in range(1, 301)}
        self.aufbau(hist, rows)
        g = gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: T0 + 60)
        self.assertEqual(g.lauf(), "gerechnet")
        files = self.zweig()
        meta = json.loads(files[gehirn.META])
        self.assertTrue(meta["an"])
        self.assertEqual((meta["items"], meta["pruefung"]["faelle"]), (300, 300))
        self.assertIn(b"AHSentinelParamDB = {", files[gehirn.PARAM])
        self.assertIn(b'nennung = "Prices from AHledger (ahledger.com)"', files[gehirn.PARAM])
        self.assertEqual(g.lauf(), "nichts")                                       # gleicher Scan + Stand -> nichts neu
        self.assertIn("Gehirn: Parameter für 300 Items", "\n".join(self.out))

    def test_liest_nie_den_verlauf(self):
        hist = {i: [(T0 - 3600, 100), (T0, 110)] for i in range(1, 5)}
        self.aufbau(hist, {i: (150, 150, 1, 150, 150, 10) for i in range(1, 5)})
        vfiles = self.zweig()
        stunden = {self.api.blob(v) for p, v in vfiles.items() if p.startswith("verlauf/") and p.endswith(".csv.gz")}
        self.assertTrue(stunden)
        vorher = len(self.gh.calls)
        gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: T0 + 60).lauf()
        gelesen = {u.rsplit("/", 1)[1] for m, u, _h in self.gh.calls[vorher:] if m == "GET" and "/git/blobs/" in u}
        self.assertFalse(gelesen & stunden)                                       # Auflage 20:12: kein Lernen aus dem Verlauf

    def test_grenzen_items_und_bytes(self):
        hist = {i: [(T0, 100 + i)] for i in range(1, 4001)}
        self.aufbau(hist, {i: (150, 150, 1, 150, 150, i) for i in range(1, 4001)})
        gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: T0 + 60).lauf()
        files = self.zweig()
        meta = json.loads(files[gehirn.META])
        self.assertLessEqual(meta["items"], gehirn.MAX_ITEMS)
        self.assertLessEqual(len(files[gehirn.PARAM]), gehirn.MAX_BYTES)
        self.assertIn(b"[4000] = {", files[gehirn.PARAM])                       # wichtigstes Item (grösster Umsatz) bleibt
        self.assertNotIn(b"[1] = {", files[gehirn.PARAM])

    def test_sprung1_gleiche_lage_gleiches_ergebnis(self):
        hist = {i: [(T0 - 3600 * k, 100) for k in range(5, 0, -1)] + [(T0, 150)] for i in range(1, 301)}
        rows = {i: (150, 150, 1, 150, 150, 10) for i in range(1, 301)}
        self.aufbau(hist, rows)
        g = gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: T0 + 60)
        g.lauf()
        erst = self.zweig()[gehirn.PARAM]
        # eigen.py liest inzwischen andere Scans / gesehen ändert sich -> darf das Gehirn NICHT beeinflussen
        vfiles = {e["path"]: e["sha"] for e in self.api.tree(self.api.head(verlauf.BRANCH))}
        vfiles[eigen.DATEI] = self.api.blob(b'{"format":1,"gesehen":{},"zeilen":[]}')
        vfiles.pop(gehirn.META)
        self.gh.refs[verlauf.BRANCH] = self.api.commit("x", self.api.make_tree(vfiles))
        self.assertEqual(g.lauf(), "gerechnet")                                   # ohne Meta neu gerechnet …
        self.assertEqual(self.zweig()[gehirn.PARAM], erst)                         # … mit genau gleichem Ergebnis
        self.assertEqual(g.lauf(), "nichts")

    def test_sprung1_alle_aktuellen_scans_laut_stand_vereinigt(self):
        a = gzip.compress(sv({i: [(T0 - 7200, 100), (T0 - 3600, 100)] for i in range(1, 301)}))
        b = gzip.compress(sv({i: [(T0 - 5400, 100), (T0 - 1800, 100), (T0, 150)] for i in range(1, 301)}))
        alt = gzip.compress(sv({999: [(T0 - 99 * 86400, 1)]}))
        sh = fremd.Shared(self.api, "zentral", sleep=lambda s: None)
        sh.write({"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": T0, "geholt": T0},
                 table=tabelle({i: (150, 150, 1, 150, 150, 10) for i in range(1, 301)}))
        verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: T0 + 60).sichern()
        sa, sb, salt = self.api.blob(a), self.api.blob(b), self.api.blob(alt)
        stand = {"R1": {"zeit": T0, "dateien": {"forever/K1/AHSentinel.lua.gz": {"sha": sa}, "anniversary/K1/AHSentinel.lua.gz": {"sha": salt}}},
                 "R2": {"zeit": T0 + 5, "dateien": {"forever/K2/AHSentinel.lua.gz": {"sha": sb}}}}
        tree = self.api.make_tree({"aktuell/R1/forever/K1/AHSentinel.lua.gz": sa, "aktuell/R2/forever/K2/AHSentinel.lua.gz": sb,
                                   "aktuell/R9/forever/K9/AHSentinel.lua.gz": salt,            # liegt noch im Baum, aber nicht mehr geliefert
                                   "stand.json": self.api.blob(json.dumps(stand).encode())})
        self.gh.refs["main"] = self.api.commit("Daten", tree)
        self.assertEqual(gehirn.aktuelle_scans(self.api, {e["path"]: e["sha"] for e in self.api.tree(self.gh.refs["main"])}), sorted([sa, sb]))
        gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: T0 + 60).lauf()
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual((meta["scans"], meta["pruefung"]["faelle"]), (2, 300))   # 5 Preise vereinigt (2 + 3), letzter bei T0
        self.assertNotIn(b"[999] = {", self.zweig()[gehirn.PARAM])

    def test_sprung1_3000_items_passen(self):
        hist = {i: [(T0, 1_000_000 + i)] * 1 for i in range(1, 3201)}
        self.aufbau(hist, {i: (9_999_999, 9_999_999, 1, 9_999_999, 9_999_999, i) for i in range(1, 3201)})
        gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: T0 + 60).lauf()
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual(meta["items"], gehirn.MAX_ITEMS)                         # vorher 2'323 wegen der Bytegrenze
        self.assertLessEqual(meta["bytes"], gehirn.MAX_BYTES)

    def test_kein_name_in_der_ausgabe(self):
        hist = {i: [(T0 - 3600, 100), (T0, 110)] for i in range(1, 5)}
        self.aufbau(hist, {i: (150, 150, 1, 150, 150, 10) for i in range(1, 5)})
        gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: T0 + 60).lauf()
        files = self.zweig()
        text = (files[gehirn.PARAM] + files[gehirn.META]).decode() + "\n".join(self.out)
        for name in ("Testding", "aktuell/R", "/K/"):
            self.assertNotIn(name, text)

    def test_ohne_scan_nichts(self):
        sh = fremd.Shared(self.api, "zentral", sleep=lambda s: None)
        sh.write({"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": T0, "geholt": T0}, table=tabelle({1: (1, 1, 1, 1, 1, 1)}))
        verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: T0 + 60).sichern()
        self.gh.refs["main"] = self.api.commit("Daten", self.api.make_tree({"stand.json": self.api.blob(b"{}")}))   # main ohne Scans
        self.assertEqual(gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: T0 + 60).lauf(), "kein_scan")


if __name__ == "__main__":
    unittest.main()
