"""Entscheid Nutzer 07.12. 08:19 ("alle Daten von allen Items"): Prüfstein im Spiel über ALLE Items mit eigenem Scan, je Lage (mit_e0/mit_e15/mit_e6/ohne)
und gesamt; der bisherige Prüfstein (≤ 5 Stundenwerte: k/h-Wahl, an/aus, 3b/3c) bleibt unverändert."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fremd  # noqa: E402
import gehirn  # noqa: E402
import test_gehirn as tg  # noqa: E402

H = 3600
T = tg.T0 - tg.T0 % H


class Bausteine(unittest.TestCase):
    def test_runde_alle_items(self):
        hist = {1: [(T - k * H, 100, 5) for k in range(6)], 2: [(T - k * H, 100, 5) for k in range(3)]}
        _s, tab = fremd.parse_table(tg.tabelle({1: (1, 120, 1, 1, 1, 1), 2: (150, 150, 1, 150, 150, 1)}, T), T + 60)
        self.assertEqual(sorted(gehirn.runde(hist, tab, T, set())), ["2"])                     # wie bisher
        r = gehirn.runde(hist, tab, T, set(), alle_items=True)
        self.assertEqual(sorted(r), ["1", "2"])
        self.assertEqual(r["1"][2], 6)

    def test_lage(self):
        tab = [1, 500, 3, None, None, None, None, 10, 0]
        self.assertEqual(gehirn.lage([None, None, 0, None, 500, tab, 1, 1]), "mit_e0")
        self.assertEqual(gehirn.lage([None, 1, 5, 0, 500, tab, 1, 1]), "mit_e15")
        self.assertEqual(gehirn.lage([None, 1, 6, 0, 500, tab, 1, 1]), "mit_e6")
        self.assertEqual(gehirn.lage([None, 1, 3, 0, 400, tab[:8] + [1], 1, 1]), "ohne")       # unplausibel
        self.assertEqual(gehirn.lage([None, 1, 3, 0, 400, [1, None, 3, 400, None, None, None, 1, 0], 1, 1]), "ohne")   # kein minBuyout
        self.assertEqual(gehirn.lage([None, 1, 3, 0, 400]), "mit_e15")                         # alte Zeile (5 Werte): ahl da
        self.assertEqual(gehirn.lage([None, 1, 0, 0, None]), "ohne")

    def test_alle_je_lage_von_hand(self):
        f = lambda v, z: (None, None, 0, None, v, z, v, False, False, v, False)                 # Vorhersage = 5. Wert, Ziel = 6.
        faelle = [("mit_e0", f(110, 100)), ("mit_e0", f(150, 100)), ("mit_e6", f(100, 100)), ("ohne", f(300, 100)), ("ohne", f(None, 100))]
        a = gehirn.alle_je_lage(faelle, lambda x: x[4])
        self.assertEqual(a["mit_e0"], {"n": 2, "median": 0.3, "mittel": 0.3, "le10": 0.5, "le20": 0.5})       # 10 % und 50 %
        self.assertEqual(a["mit_e6"]["median"], 0.0)
        self.assertEqual(a["ohne"], {"n": 1, "median": 1.0, "mittel": 1.0, "le10": 0.0, "le20": 0.0})          # 200 % gekappt; ohne Vorhersage zählt nicht
        self.assertEqual(a["mit_e15"]["n"], 0)
        self.assertEqual(a["gesamt"], {"n": 4, "median": 0.3, "mittel": 0.4, "le10": 0.5, "le20": 0.5})


class Messen(unittest.TestCase):
    def test_bisheriger_pruefstein_unveraendert(self):
        s = T - 30 * H
        tab = lambda mb: [mb, mb, 3, mb, mb, None, None, 10, 0]
        runde = {"1": [100.0, 100.0, 3, 0, 150, tab(150), 150, 150],                          # ≤ 5: alt da
                 "2": [None, 90.0, 1, 3600, 150, tab(150), 150, 150],                         # ≤ 5: ohne alt
                 "3": [120.0, 100.0, 9, 0, 150, tab(150), 150, 150],                          # > 5: NEU dabei
                 "4": [None, 90.0, 2, 3600, None, None, None, None]}                          # ohne AHledger (nur eigener Wert)
        hist = {i: [(s + 25 * H, 140, 1)] for i in (1, 2, 3, 4)}
        alt = gehirn.messen({"runden": {str(s): {k: v for k, v in runde.items() if k != "3"}}}, hist, T)
        neu = gehirn.messen({"runden": {str(s): runde}}, hist, T)
        a = dict(neu)
        self.assertEqual(a.pop("alle")["mit_e6"]["n"], 1)
        self.assertEqual(alt.pop("alle")["mit_e6"]["n"], 0)
        self.assertEqual(a, alt)                                                               # alles Bisherige gleich
        self.assertEqual(neu["alle"]["gesamt"]["n"], 4)
        self.assertEqual((neu["alle"]["mit_e15"]["n"], neu["alle"]["ohne"]["n"]), (2, 1))


class ImJob(unittest.TestCase):
    setUp, tearDown, lage, zweig, lauf = tg.ImJob.setUp, tg.ImJob.tearDown, tg.ImJob.lage, tg.ImJob.zweig, tg.ImJob.lauf

    def test_alle_items_im_journal_und_zeile(self):
        ids = range(1, 11)
        hist1 = {i: [(T - k * H, 100) for k in range(8)] for i in ids}                         # 8 Stundenwerte = dicht (früher nie geprüft)
        self.lage(hist1, {i: (150, 150, 1, 150, 150, 10) for i in ids}, T)
        self.assertEqual(self.lauf(T + 60), "gerechnet")
        import gzip
        j = json.loads(gzip.decompress(self.zweig()[gehirn.runden_pfad(T)]))           # GEHIRN-SPEICHER1: eine Datei je Runde
        self.assertEqual(len(j), 10)
        hist2 = {i: hist1[i] + [(T + 30 * H, 120)] for i in ids}
        self.lage(hist2, {i: (150, 150, 1, 150, 150, 10) for i in ids}, T + 30 * H)
        self.assertEqual(self.lauf(T + 30 * H + 60), "gerechnet")
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual(meta["pruefung"]["faelle"], 0)                                         # bisheriger Prüfstein: keine dünnen Items
        self.assertEqual(meta["pruefung"]["alle"]["mit_e6"]["n"], 10)
        z = [x for x in self.out if x.startswith("Prüfstein im Spiel (alle Items")]
        self.assertEqual(len(z), 1)
        self.assertIn("10 Fälle", z[0])


if __name__ == "__main__":
    unittest.main()
