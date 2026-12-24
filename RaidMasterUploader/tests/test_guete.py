"""GEHIRN-GUETE1: Messfunktionen (zentral/guete.py) – von Hand nachgerechnet, Teilmengen summieren sich zum Gesamt. Gegenproben."""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
import guete  # noqa: E402


def fall(mb, z24, z48=None, dichte=24, iid=1):
    return (0, iid, mb, mb, mb, 10, z24, z48, None, None, dichte)


class Masse(unittest.TestCase):
    def test_von_hand(self):
        m = guete.fehler_masse([(110, 100), (80, 100), (100, 100), (130, 100), (5, 0), (5, None)])
        self.assertEqual(m, {"n": 4, "median_abs": 0.15, "le10": 0.5, "le20": 0.75, "zu_hoch": 0.5, "zu_tief": 0.25})
        self.assertEqual(guete.fehler_masse([])["n"], 0)

    def test_grenze_genau_10_prozent(self):
        self.assertEqual(guete.fehler_masse([(110, 100), (90, 100)])["le10"], 1.0)

    def test_lage(self):
        self.assertEqual([guete.lage(fall(1, 1, dichte=d)) for d in (12, 11, 4, 3, 1, None)], ["dicht", "mittel", "mittel", "duenn", "duenn", "duenn"])


class Entscheid(unittest.TestCase):
    def test_regel(self):
        # 0,95 × V ≥ 1,15 × K  ->  V ≥ 121,05 bei K = 100
        self.assertFalse(guete.entscheid(100, 121))
        self.assertTrue(guete.entscheid(100, 121.06))
        self.assertFalse(guete.entscheid(0, 1000))
        self.assertFalse(guete.entscheid(100, None))

    def test_guete_von_hand(self):
        fs = [fall(100, 200),    # Vorhersage 200 -> Kauf; echt 200 -> lohnt: richtig gekauft, Gewinn 0,95·200 − 100 = 90
              fall(100, 105),    # Vorhersage 200 -> Kauf; echt 105 -> Fehlkauf, Netto −0,25 -> Verlust 0 (gerundet)
              fall(100, 50),     # Vorhersage 200 -> Kauf; echt 50 -> Fehlkauf, Verlust 100 − 47,5 = 52,5 -> 52 (Banker-Rundung: 52)
              fall(100, 200),    # Vorhersage 100 -> kein Kauf; echt lohnt -> verpasst 90
              fall(100, 100),    # Vorhersage 100 -> kein Kauf; echt lohnt nicht -> richtig gelassen
              fall(100, None)]   # ohne Ziel -> nicht gezählt
        v = {0: 200, 1: 200, 2: 200, 3: 100, 4: 100, 5: 100}
        idx = {id(f): i for i, f in enumerate(fs)}
        k = guete.entscheid_guete(fs, lambda f: v[idx[id(f)]])
        self.assertEqual((k["n"], k["kauf"], k["richtig_gekauft"], k["fehlkauf"], k["verpasst"], k["richtig_gelassen"]), (5, 3, 1, 2, 1, 1))
        self.assertEqual((k["gewinn"], k["verlust"], k["verpasster_gewinn"], k["saldo"]), (90, 52, 90, 38))
        self.assertEqual((k["treffer_entscheid"], k["praezision_kauf"]), (0.4, round(1 / 3, 4)))

    def test_gewinn_unter_15_prozent_ist_fehlkauf(self):
        k = guete.entscheid_guete([fall(100, 110)], lambda f: 200)               # Netto 104,5 − 100 = 4,5 > 0, aber unter 15 %
        self.assertEqual((k["fehlkauf"], k["richtig_gekauft"], k["gewinn"], k["verlust"]), (1, 0, 4, 0))
        k = guete.entscheid_guete([fall(100, 110)], lambda f: 100)
        self.assertEqual((k["verpasst"], k["richtig_gelassen"]), (0, 1))

    def test_48_stunden(self):
        k = guete.entscheid_guete([fall(100, 50, 200)], lambda f: 300, h=48)
        self.assertEqual((k["richtig_gekauft"], k["gewinn"]), (1, 90))

    def test_teilmengen_summieren(self):
        fs = [fall(100 + i, 90 + 3 * i, dichte=i % 15, iid=i % 4) for i in range(60)]
        g = guete.entscheid_guete(fs, lambda f: f[2] * 1.3)
        teile = guete.je_gruppe(fs, guete.lage)
        summe = {}
        for t in teile.values():
            for k, v in guete.entscheid_guete(t, lambda f: f[2] * 1.3).items():
                if isinstance(v, int):
                    summe[k] = summe.get(k, 0) + v
        self.assertEqual({k: v for k, v in g.items() if isinstance(v, int)}, summe)
        self.assertEqual(sum(guete.fehler_masse([(f[2], f[6]) for f in t])["n"] for t in teile.values()), guete.fehler_masse([(f[2], f[6]) for f in fs])["n"])


if __name__ == "__main__":
    unittest.main()
