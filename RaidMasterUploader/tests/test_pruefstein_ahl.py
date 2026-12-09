"""GEHIRN-LERNSTRATEGIE1 Schritt B (Auftrag 820524d5): Prüfstein AHledger – Vorhersage je Item merken, nach 24 Std. gegen den AHledger-Stundenwert prüfen,
getrennt nach Lage (mit/ohne AHledger, eigene Stundenwerte 0 / 1–5 / > 5), Speicher begrenzt, Prüfstein im Spiel bleibt getrennt."""
from __future__ import annotations

import gzip
import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gehirn  # noqa: E402
import pruefstein_ahl as pa  # noqa: E402
import test_gehirn as tg  # noqa: E402
import verlauf  # noqa: E402

H = 3600
S = 1796400000 - 1796400000 % H      # Stand einer Runde (volle Stunde)


def pfad(t):
    return verlauf.pfad(t)


class Bausteine(unittest.TestCase):
    def test_kategorie(self):
        t = (1, 500, 3, None, None, None, None, 10)
        self.assertEqual(pa.kategorie(t, False, 0), "mit_e0")
        self.assertEqual(pa.kategorie(t, False, 1), "mit_e15")
        self.assertEqual(pa.kategorie(t, False, 5), "mit_e15")
        self.assertEqual(pa.kategorie(t, False, 6), "mit_e6")
        self.assertEqual(pa.kategorie(t, True, 0), "ohne")                              # unplausibel
        self.assertEqual(pa.kategorie((1, None, 3, 400, None, None, None, 1), False, 0), "ohne")
        self.assertEqual(pa.kategorie(None, False, 3), "ohne")

    def test_runde_und_grenze(self):
        tab = {1: (1, 500, 3, None, None, None, None, 1), 2: (1, None, 3, 400, None, None, None, 1)}
        alle = {1: (612.4, 0.0, 0), 2: (380.0, 0.2, 2), 3: (90.0, 1.0, 9)}
        r = pa.runde(alle, tab, set(), gehirn.ahl_wert)
        self.assertEqual(r, {"1": [612, 500, "mit_e0", ""], "2": [380, 400, "ohne", "m"], "3": [90, None, "ohne", "z"]})   # alt bei 2 = med7 (ahl_wert)
        # PRÜFSTEIN-BAND: 4. Feld = Art bei "ohne" (z keine Zeile, m ohne minBuyout, u unplausibel)
        self.assertEqual(pa.runde({1: (612.4, 0.0, 0)}, tab, {1}, gehirn.ahl_wert)["1"][2:], ["ohne", "u"])
        alt, pa.MAX_ITEMS = pa.MAX_ITEMS, 2
        try:
            self.assertEqual(list(pa.runde(alle, tab, set(), gehirn.ahl_wert)), ["1", "2"])   # die wichtigsten zuerst (Reihenfolge von alle)
        finally:
            pa.MAX_ITEMS = alt

    def test_kennzahlen_von_hand(self):
        k = pa.kennzahlen({0: 1, 100: 1, 180: 1, 1000: 1})
        self.assertEqual(k, {"n": 4, "median": 0.14, "le5": 0.25, "le10": 0.5, "le20": 0.75, "le50": 0.75})
        self.assertEqual(pa.kennzahlen({30: 2, 70: 1})["median"], 0.03)               # ungerade: mittleres Element
        self.assertEqual(pa.kennzahlen({})["n"], 0)

    def test_staende_aus_pfaden(self):
        vf = {pfad(S): "a", pfad(S + 25 * H): "b", "verlauf/index.json": "c", "auswertung/x.json": "d"}
        self.assertEqual(pa.staende(vf, verlauf.STUNDEN), [(S, pfad(S)), (S + 25 * H, pfad(S + 25 * H))])


class Messen(unittest.TestCase):
    def aj(self):
        a = pa.leer()
        a["runden"][str(S)] = {"1": [1100, 1000, "mit_e0"], "2": [600, None, "ohne"], "3": [3000, 3000, "mit_e6"], "4": [50, 40, "mit_e15"]}
        return a

    def test_naechster_stand_und_fehler(self):
        a = self.aj()
        st = [(S + 24 * H - 40 * 60, "x"), (S + 24 * H + 20 * 60, "y"), (S + 26 * H, "z")]
        tabs = {"x": {}, "y": {1: (1000,), 2: (500,), 3: (1000,)}, "z": {}}        # 4 ohne Zielpreis
        self.assertEqual(pa.messen(a, st, tabs.get, S + 24 * H + pa.TOL - 1), [])    # vor ziel + 90 Min.: warten
        self.assertEqual(pa.messen(a, st, tabs.get, S + 24 * H + pa.TOL), [str(S)])
        g = a["gemessen"][str(S)]
        self.assertEqual((g["ziel_stand"], g["ohne_ziel_preis"]), (S + 24 * H + 20 * 60, 1))   # 20 Min. näher als 40 Min.
        self.assertEqual(g["h"]["mit_e0"], {"neu": {"100": 1}, "alt": {"0": 1}})       # 1100 vs 1000 -> 10 %; alt 1000 -> 0
        self.assertEqual(g["h"]["ohne"], {"neu": {"200": 1}, "alt": {}})               # 600 vs 500 -> 20 %, ohne alt
        self.assertEqual(g["h"]["mit_e6"], {"neu": {"1000": 1}, "alt": {"1000": 1}})   # 3000 vs 1000 -> 200 %, gekappt auf 100 %
        self.assertEqual(a["runden"], {})
        e = pa.auswerten(a)
        self.assertEqual(e["alle"]["neu"], {"n": 3, "median": 0.2, "le5": 0.0, "le10": 0.3333, "le20": 0.6667, "le50": 0.6667})
        self.assertEqual(e["alle"]["alt"]["n"], 2)
        self.assertEqual(e["mit_e15"]["neu"]["n"], 0)

    def test_ohne_stand_bleibt_offen_dann_weg(self):
        a = self.aj()
        st = [(S + 22 * H, "x")]
        pa.messen(a, st, lambda p: {}, S + pa.OFFEN_BIS)
        self.assertIn(str(S), a["runden"])                                             # genau bis OFFEN_BIS offen
        pa.messen(a, st, lambda p: {}, S + pa.OFFEN_BIS + 1)
        self.assertEqual((a["runden"], a["ohne_ziel_stand"]), ({}, 1))

    def test_nur_7_tage_behalten_und_je_tag(self):
        a = pa.leer()
        for k in range(10):
            a["gemessen"][str(S - k * 86400)] = {"ziel_stand": 0, "ohne_ziel_preis": 0,
                                                  "h": {x: {"neu": {"100": 1} if x == "mit_e0" else {}, "alt": {}} for x in pa.KATEGORIEN}}
        pa.messen(a, [], lambda p: {}, S)
        self.assertEqual(len(a["gemessen"]), 8)                                        # S − 7 Tage genau bleibt, älter weg
        t = pa.je_tag(a)
        self.assertEqual(len(t), 8)
        self.assertEqual(t[time.strftime("%Y-%m-%d", time.gmtime(S))], {"n": 1, "neu_median": 0.1, "alt_median": None, "neu_le10": 1.0,
                                                                        "neu_le20": 1.0})

    def test_zeile(self):
        a = self.aj()
        pa.messen(a, [(S + 24 * H, "y")], {"y": {1: (1000,), 2: (500,), 3: (1000,)}}.get, S + 26 * H)
        z = pa.zeile(pa.auswerten(a), 0, 0)
        self.assertTrue(z.startswith("Prüfstein AHledger (7 Tage, 1 Runden gemessen, 0 offen, 0 ohne Ziel-Stand): alle 3 Fälle, MdAPE alt 50.0 / neu 20.0 %"))
        self.assertIn("mit_e0 1: neu 10.0 %; mit_e15 0: neu – %; mit_e6 1: neu 100.0 %; ohne 1: neu 20.0 %.", z)


class ImGehirn(unittest.TestCase):
    setUp, tearDown, lage, zweig, lauf = tg.ImJob.setUp, tg.ImJob.tearDown, tg.ImJob.lage, tg.ImJob.zweig, tg.ImJob.lauf

    def test_vorhersage_merken_und_nach_24_std_pruefen(self):
        t = tg.T0 - tg.T0 % H
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: t + H)
        import fremd
        _s, items = fremd.parse_table(tg.tabelle({7: (1, 3000, 9, 1500, 1500, 10), 8: (1, 3000, 1, 1500, 1500, 50)}, t - 2 * H), t)
        vl.ablegen(t - 2 * H, items, "zentral")
        # wie test_param_im_betrieb_mit_3b: Vorhersage 7 = 1900 (mit_e0), 8 = 1511 (mit_e15); alt = minBuyout 1000 für beide
        self.lage({8: [(t - H, 500)]}, {7: (1, 1000, 9, 1500, 1500, 10), 8: (1, 1000, 1, 1500, 1500, 50)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        aj = json.loads(gzip.decompress(self.zweig()[pa.DATEI]))
        self.assertEqual(aj["runden"][str(t)], {"7": [1900, 1000, "mit_e0", ""], "8": [1511, 1000, "mit_e15", ""]})
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual((meta["pruefstein_ahl"]["offen"], meta["pruefstein_ahl"]["gesamt"]["runden"]), (1, 0))
        # 24 Std. später: AHledger minBuyout 7 = 2000, 8 = 1000
        self.lage({8: [(t - H, 500)]}, {7: (1, 2000, 9, 1500, 1500, 10), 8: (1, 1000, 1, 1500, 1500, 50)}, t + 24 * H)
        self.assertEqual(self.lauf(t + 24 * H + pa.TOL), "gerechnet")
        aj = json.loads(gzip.decompress(self.zweig()[pa.DATEI]))
        g = aj["gemessen"][str(t)]
        self.assertEqual(g["h"]["mit_e0"], {"neu": {"50": 1}, "alt": {"500": 1}})      # |1900−2000|/2000 = 5 %; |1000−2000|/2000 = 50 %
        self.assertEqual(g["h"]["mit_e15"], {"neu": {"511": 1}, "alt": {"0": 1}})      # |1511−1000|/1000 = 51,1 %; alt 0
        meta = json.loads(self.zweig()[gehirn.META])
        e = meta["pruefstein_ahl"]["gesamt"]["alle"]
        self.assertEqual((e["neu"]["median"], e["alt"]["median"]), (0.2805, 0.25))    # (5 + 51,1)/2 und (50 + 0)/2
        self.assertEqual(list(aj["runden"]), [str(t + 24 * H)])                         # neue Runde gemerkt
        z = [x for x in self.out if x.startswith("Prüfstein AHledger")]
        self.assertTrue(z and "alle 2 Fälle, MdAPE alt 25.0 / neu 28.1 %" in z[-1])
        self.assertTrue(self.out[-2].startswith("Prüfstein AHledger"))
        self.assertIn("Prüfstein 0 gereifte Fälle", self.out[-3])                       # Prüfstein im Spiel bleibt getrennt
        # PRÜFSTEIN-BAND (nur Messung): Preisband nach alt (1000c -> 1s-1g), 1-%-Stufen, ±10 % verloren/gewonnen
        self.assertEqual(g["hb"], {"mit_e0": {"1s-1g": {"neu": {"50": 1}, "alt": {"500": 1}}}, "mit_e15": {"1s-1g": {"neu": {"520": 1}, "alt": {"0": 1}}}})
        self.assertEqual(g["pm10"], {"mit_e0": {"1s-1g": {"verloren": 0, "gewonnen": 1}}, "mit_e15": {"1s-1g": {"verloren": 1, "gewonnen": 0}}})
        jb = meta["pruefstein_ahl"]["je_band"]
        self.assertEqual(jb["lagen"]["mit_e15"]["1s-1g"], {"n": 1, "neu_median": 0.52, "alt_median": 0.0, "neu_le10": 0.0, "alt_le10": 1.0,
                                                           "verloren": 1, "gewonnen": 0})
        self.assertEqual(self.out[-1], "Prüfstein je Preisband (1 Runden, nur Messung): mit_e6 neu/alt – | ohne: –.")

    def test_fehler_stoppt_gehirn_nie(self):
        t = tg.T0 - tg.T0 % H
        alt = pa.runde
        pa.runde = lambda *a: 1 / 0
        try:
            self.lage({8: [(t - H, 500)]}, {7: (1, 1000, 9, 1500, 1500, 10)}, t)
            self.assertEqual(self.lauf(t + 60), "gerechnet")
        finally:
            pa.runde = alt
        self.assertIn("Prüfstein AHledger: Fehler (ZeroDivisionError", "\n".join(self.out))
        self.assertIn(gehirn.PARAM, self.zweig())


if __name__ == "__main__":
    unittest.main()


class Band(unittest.TestCase):
    """PRÜFSTEIN-BAND (freigegeben 09.12. 14:10): Häufigkeiten je Lage × Preisband, ±10 % verloren/gewonnen, "ohne" je Art – nur Messung."""

    def test_stufe_und_band(self):
        self.assertEqual([pa._stufe10(x) for x in (0, 1, 100, 101, 109, 110, 1000)], [0, 10, 100, 110, 110, 110, 1000])
        self.assertEqual([pa.band(w) for w in (99, 100, 9999, 10_000, 99_999, 100_000)], ["<1s", "1s-1g", "1s-1g", "1g-10g", "1g-10g", ">10g"])
        self.assertEqual((pa.art_ohne(None, False), pa.art_ohne((1, 0, 3), False), pa.art_ohne((1, 50, 3), True), pa.art_ohne((1, 50, 3), False)),
                         ("z", "m", "u", ""))

    def test_messen_mit_alten_und_neuen_runden(self):
        z = {1: (1000,), 2: (1000,), 3: (20000,), 4: (5000,), 5: (5000,), 6: (500,), 7: (12000,), 8: (2000,)}
        aj = pa.leer()
        aj["runden"]["1000"] = {"1": [1050, 1000, "mit_e6", ""], "2": [1200, 1000, "mit_e6", ""], "3": [20000, 25000, "mit_e6", ""],
                                "7": [9000, 12000, "mit_e6", ""],      # neu 1s-1g, alt 1g-10g -> Band nach alt; verloren
                                "8": [2300, 2200, "mit_e6", ""],       # alt genau 10 % daneben (100 Promille) zählt als "in ±10 %"; neu 15 % -> verloren
                                "4": [4000, None, "ohne", "z"], "5": [2000, 5000, "ohne", "u"], "6": [400, None, "ohne"]}   # 6: alte Runde ohne Art
        st = [(1000 + pa.ZIEL, "p")]
        self.assertEqual(pa.messen(aj, st, lambda p: z, 1000 + pa.ZIEL + pa.TOL), ["1000"])
        g = aj["gemessen"]["1000"]
        self.assertEqual(g["pm10"]["mit_e6"], {"1s-1g": {"verloren": 2, "gewonnen": 0}, "1g-10g": {"verloren": 1, "gewonnen": 1}})
        self.assertEqual(g["hb"]["mit_e6"]["1g-10g"], {"neu": {"0": 1, "250": 1}, "alt": {"250": 1, "0": 1}})
        self.assertEqual(g["oa"], {"z": {"200": 1}, "u": {"600": 1}, "?": {"200": 1}})
        jb = pa.je_band(aj)
        self.assertEqual(jb["runden"], 1)
        self.assertEqual(jb["lagen"]["mit_e6"]["1s-1g"]["n"], 3)
        self.assertEqual(jb["ohne_art"]["u"], {"n": 1, "neu_median": 0.6, "neu_le10": 0.0})
        self.assertEqual(jb["lagen"]["ohne"], {"1s-1g": {"n": 3, "neu_median": 0.2, "alt_median": 0.0, "neu_le10": 0.0, "alt_le10": 1.0,
                                                         "verloren": 1, "gewonnen": 0}})               # Band nach alt (5000) bzw. neu (4000, 400); 5: alt genau
        t = pa.zeile_band(jb)
        self.assertIn("1s-1g 3: 15/0 %, ±10 % −2/+0", t)
        self.assertIn("keine Zeile 1: 20 %; unplausibel 1: 60 %; alt 1: 20 %", t)
        # gemessene Runden ohne die neuen Felder (vor der Erweiterung) zählen nicht und stören nicht
        aj["gemessen"]["900"] = {"ziel_stand": 1, "ohne_ziel_preis": 0, "h": {k: {"neu": {}, "alt": {}} for k in pa.KATEGORIEN}}
        self.assertEqual(pa.je_band(aj)["runden"], 1)
        self.assertEqual(pa.auswerten(aj)["runden"], 2)
