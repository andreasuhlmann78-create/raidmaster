"""MESSAUFTRAG TRAIN-TREFFER (Supervisor 07.12. 07:02): Anteil der Vorhersagen auf dem Prüf-Drittel innerhalb ±5/10/20/50 % des echten Preises (+24 Std.),
alt (Startwerte 3b) gegen gelernt (Modell 3, Gruppen-w wie im Gehirn), gesamt, je Warengruppe (fcGroups) und für Items mit < 10 Preisen.
Beispiel von Hand nachgerechnet (Startwerte 3b: 0,1 × minBuyout + 0,9 × Median 24 Std.)."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hist_train  # noqa: E402
import test_hist_train as tht  # noqa: E402
import training  # noqa: E402


def fall(t, iid, mb, m24, m7, z):
    return (t, iid, mb, m24, m7, 10, z, None, None, None)


# 10 Fälle -> Lern-Teil 6, Prüf-Teil 4 (der letzte ohne Ziel zählt nicht)
LERN = [fall(k, 9, 1000, 1000, 1000, 1000) for k in range(6)]
A = fall(10, 1, 1000, 1000, 1100, 1000)    # alt 100+900 = 1000 -> 0 %     | gelernt m7 1100 -> 10 % (Grenze zählt)
B = fall(11, 2, 1000, 800, 1000, 1000)     # alt 100+720 = 820  -> 18 %    | gelernt 1000 -> 0 %
C = fall(12, 3, 2000, 2000, 3000, 1000)    # alt 2000 -> 100 % (gedeckelt) | gelernt 3000 -> 100 % (gedeckelt)
D = fall(13, 4, 1000, 1000, 1000, None)    # ohne Ziel: zählt nicht
FAELLE = LERN + [A, B, C, D]
M3 = {"w": [0.0, 0.0, 1.0], "gruppen": {}}


class Treffer(unittest.TestCase):
    def test_gesamt_von_hand(self):
        t = hist_train.treffer(FAELLE, M3)
        # alt: 0, 0,18, 1,0   -> ≤5 1/3, ≤10 1/3, ≤20 2/3, ≤50 2/3
        self.assertEqual(t["gesamt"]["alt"], {"n": 3, "5": 0.3333, "10": 0.3333, "20": 0.6667, "50": 0.6667})
        # gelernt: 0,10, 0, 1,0 -> ≤5 1/3, ≤10 2/3, ≤20 2/3, ≤50 2/3
        self.assertEqual(t["gesamt"]["gelernt"], {"n": 3, "5": 0.3333, "10": 0.6667, "20": 0.6667, "50": 0.6667})
        self.assertNotIn("wenig_preise", t)
        self.assertNotIn("je_klasse", t)

    def test_wenig_preise_und_warengruppe(self):
        kl = {1: "Waffe", 2: "Waffe", 3: "Stoff"}
        preise = {1: 5, 2: 10, 3: 9}                                                      # 2 hat genau 10 -> NICHT "< 10"
        t = hist_train.treffer(FAELLE, M3, kl, preise)
        self.assertEqual(t["wenig_preise"]["alt"], {"n": 2, "5": 0.5, "10": 0.5, "20": 0.5, "50": 0.5})         # A 0, C 1,0
        self.assertEqual(t["wenig_preise"]["gelernt"], {"n": 2, "5": 0.0, "10": 0.5, "20": 0.5, "50": 0.5})     # A 0,10, C 1,0
        self.assertEqual(list(t["je_klasse"]), ["Stoff", "Waffe"])
        self.assertEqual(t["je_klasse"]["Waffe"]["alt"], {"n": 2, "5": 0.5, "10": 0.5, "20": 1.0, "50": 1.0})   # A 0, B 0,18
        self.assertEqual(t["je_klasse"]["Waffe"]["gelernt"], {"n": 2, "5": 0.5, "10": 1.0, "20": 1.0, "50": 1.0})
        self.assertEqual(t["je_klasse"]["Stoff"]["gelernt"]["n"], 1)

    def test_gruppen_w_wie_im_gehirn(self):
        g = hist_train.gruppe(1000, 10)
        m3 = {"w": [0.0, 0.0, 1.0], "gruppen": {g: {"genutzt": True, "w": [1.0, 0.0, 0.0]}, "x": {"genutzt": False, "w": [0.0, 1.0, 0.0]}}}
        t = hist_train.treffer(FAELLE, m3)
        # A, B (mb 1000, Gruppe genutzt -> nur minBuyout 1000): 0, 0; C (mb 2000, dieselbe Gruppe) 2000 -> 1,0
        self.assertEqual(t["gesamt"]["gelernt"], {"n": 3, "5": 0.6667, "10": 0.6667, "20": 0.6667, "50": 0.6667})

    def test_ohne_modell(self):
        self.assertEqual(hist_train.treffer(FAELLE, {"grund": "zu wenige Fälle"}), {"gemessen": False, "grund": "zu wenige Fälle"})
        self.assertEqual(hist_train.treffer_zeile({"gemessen": False, "grund": "x"}), "Training Treffer: nicht gemessen (x).")

    def test_zeile(self):
        z = hist_train.treffer_zeile(hist_train.treffer(FAELLE, M3, {1: "Waffe", 2: "Waffe", 3: "Stoff"}, {1: 5, 2: 10, 3: 9}))
        self.assertEqual(z, "Training Treffer (Prüf-Drittel, Anteil innerhalb ±5/±10/±20/±50 % des Preises +24 Std.): alle 3 Fälle "
                            "alt 33.3/33.3/66.7/66.7 % -> gelernt 33.3/66.7/66.7/66.7 %; Items mit < 10 Preisen 2 Fälle alt 50.0/50.0/50.0/50.0 % -> gelernt "
                            "0.0/50.0/50.0/50.0 %; je Warengruppe (±10 %, alt -> gelernt): Stoff 1: 0.0 -> 0.0 %, Waffe 2: 50.0 -> 100.0 %.")
        z2 = hist_train.treffer_zeile(hist_train.treffer(FAELLE, M3))
        self.assertTrue(z2.endswith("; je Warengruppe: keine Klassen (fcGroups fehlt)."))
        leer = hist_train.treffer_zeile(hist_train.treffer(FAELLE, M3, None, {}))
        self.assertIn("Items mit < 10 Preisen 3 Fälle", leer)                             # unbekannte Zahl gilt als 0 Preise

    def test_leere_gruppe(self):
        self.assertEqual(hist_train.anteile([]), {"n": 0, "5": None, "10": None, "20": None, "50": None})


class ImTraining(unittest.TestCase):
    setUp, tearDown = tht.ImJob.setUp, tht.ImJob.tearDown
    historie, verlauf = tht.ImJob.historie, tht.ImJob.verlauf

    def test_zeile_und_ergebnis(self):
        self.historie(lambda k: 900 + (k % 3) * 100)
        self.verlauf()
        training.Training(self.api, clock=lambda: float(tht.T + 600), log=self.logs.append).lauf()
        c = self.gh.commits[self.gh.refs[training.ZWEIG]]
        m3 = json.loads(self.gh.blobs[self.gh.trees[c["tree"]][training.DATEI]])["modell3"]
        self.assertNotIn("preise_je_item", m3)                                            # nur Messung, nicht im Ergebnis
        t = m3["treffer"]
        self.assertTrue(t["gemessen"])
        f, info = hist_train.lies_historie(self.api, log=lambda *_: None)
        self.assertEqual(m3["guete"], json.loads(json.dumps(hist_train.guete_messen(f, m3, {}))))   # GEHIRN-GUETE2 (1) unabhängig neu gerechnet
        self.assertTrue(any(z.startswith("Training Güte (Prüf-Drittel") for z in self.logs))
        b = t.pop("betrieb")                                                               # GEHIRN-KRAEUTER1 A: Treffer mit den Gewichten des Betriebs
        self.assertEqual(t, json.loads(json.dumps(hist_train.treffer(f, m3, {}, info["preise_je_item"]))))   # unabhängig neu gerechnet
        self.assertEqual(b, json.loads(json.dumps(hist_train.treffer_betrieb(f, m3, {}))))
        self.assertEqual(b["gesamt"]["n"], m3["pruef"])
        t["betrieb"] = b
        for teil in ("alt", "gelernt"):
            a = t["gesamt"][teil]
            self.assertTrue(0 <= a["5"] <= a["10"] <= a["20"] <= a["50"] <= 1)
        self.assertGreater(t["gesamt"]["gelernt"]["5"], t["gesamt"]["alt"]["5"])         # Modell 3 hier klar besser (übernommen)
        self.assertEqual(t["wenig_preise"]["alt"]["n"], 0)                                 # 170 Preise je Item
        self.assertEqual(t["gesamt"]["alt"]["n"], m3["pruef"])
        self.assertIn(hist_train.treffer_zeile(t), self.logs)
        self.assertTrue(self.logs[-4].startswith("Training feste Menge V1"))             # feste Menge (LERNSTRATEGIE A/E)
        self.assertTrue(self.logs[-3].startswith("Training Schwachstellen"))             # dann D
        self.assertTrue(self.logs[-2].startswith("Training Laufzeit (s): Verlauf-Training "))   # HINWEIS TRAIN-LAUFZEIT
        self.assertTrue(self.logs[-1].startswith("Training Speicher-Spitze (MB, bis Ende des Teils): Verlauf-Training "))   # TRAIN-SPEICHER (1)
        self.assertEqual(set(m3["speicher_mb"]), set(m3["laufzeit_s"]))
        for teil in ("laden_geschichte", "modell3", "verlauf_tor", "klassen", "treffer", "feste_menge", "plan_c", "rest",
                     "darin feste Menge: teilen", "kandidat_wahl", "messen", "regel_e", "schwachstellen", "gesamt"):
            self.assertIn(teil, self.logs[-2])
        self.assertEqual(set(m3["laufzeit_s"]), {"laden_geschichte", "modell3", "verlauf_tor", "klassen", "treffer", "feste_menge", "plan_c", "rest"})


if __name__ == "__main__":
    unittest.main()
