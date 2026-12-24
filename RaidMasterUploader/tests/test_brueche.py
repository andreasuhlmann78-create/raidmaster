"""GEHIRN-KRAEUTER1 B/C: Strukturbrüche im Training (zentral/brueche.py, hist_fest) und Meldung neuer Brüche. Gegenproben je Regel."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
import brueche as br  # noqa: E402
import hist_fest  # noqa: E402
import hist_train as ht  # noqa: E402

H, D = 3600, 86400
B = 1797555840                                                        # 18.12.2026 01:04 UTC


def fall(t, iid, mb, m24, m7, z, menge=10, dichte=24):
    return (t, iid, mb, m24, m7, menge, z, None, None, None, dichte)


class Datei(unittest.TestCase):
    def test_echte_liste(self):
        b = br.laden()
        self.assertEqual([(x["ab"], x["klasse"], len(x["items"]), len(x["ausgenommen"])) for x in b],
                         [(B, "herb", 35, 5), (1797026760, "herb", 17, 0)])
        self.assertEqual(b[0]["ausgenommen"], {8153, 248821, 248823, 249274, 268415})
        self.assertFalse(b[0]["items"] & b[0]["ausgenommen"])
        with open(br.DATEI, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("Kaivax", text)                                           # keine Namen, nur öffentliche Hotfix-Angaben

    def test_fehlend_und_ungueltig(self):
        self.assertEqual(br.laden("/nicht/da.json"), [])
        out = []
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"brueche": [{"ab": "2026-12-18T01:04:00Z", "klasse": "herb", "items": [1, 2], "ausgenommen": {"2": "x"}}]}, f)
        try:
            self.assertEqual(br.laden(f.name, log=out.append), [])
        finally:
            os.unlink(f.name)
        self.assertIn("Strukturbrüche ungültig", out[0])

    def test_fenster_und_ab(self):
        b = [{"ab": B, "klasse": "herb", "items": {1}, "ausgenommen": set()}, {"ab": B - 7 * D, "klasse": "herb", "items": {1, 2}, "ausgenommen": set()}]
        self.assertTrue(br.im_fenster(fall(B, 1, 1, 1, 1, 1), b))
        self.assertTrue(br.im_fenster(fall(B + 7 * D - 1, 1, 1, 1, 1, 1), b))
        self.assertFalse(br.im_fenster(fall(B + 7 * D, 1, 1, 1, 1, 1), b))
        self.assertFalse(br.im_fenster(fall(B, 3, 1, 1, 1, 1), b))                   # anderes Item
        self.assertTrue(br.im_fenster(fall(B - 1, 2, 1, 1, 1, 1), b))               # zweiter Bruch
        self.assertEqual(br.klassen_ab(b), {"herb": {1: B + D, 2: B - 6 * D}})       # je Item der späteste Bruch + 24 Std.


class Training(unittest.TestCase):
    """Feste Menge V1 + Lern-Fälle; herb-Item 785 bricht am B (Preis halbiert)."""
    def setUp(self):
        self.alt = hist_fest.KLASSE_KLEIN
        hist_fest.KLASSE_KLEIN = 50
        pm = hist_fest.PRUEFMENGE
        self.faelle = []
        for h in range(0, 60 * 24, 3):                                               # Prüfmenge + davor: alles stabil
            t = pm["von"] - 10 * D + h * H
            for iid in (785, 2449):
                self.faelle.append(fall(t, iid, 1000, 1000, 1000, 1000))
            for iid in (2589, 2590):
                self.faelle.append(fall(t, iid, 900, 1000, 1100, 1000))       # andere Items: der 24-Std.-Median trifft
        for h in range(0, 8 * 24):                                                    # nach dem Bruch: herb halbiert, m24 folgt nach 24 Std.
            t = B + h * H
            m24 = 1000 if h < 24 else 500
            self.faelle.append(fall(t, 785, 500, m24, 1000, 500))
            self.faelle.append(fall(t, 2449, 500, m24, 1000, 500))          # 2449 % 5 != 0 -> Lern-Teil (785 liegt im Wahl-Teil)
            for iid in (2589, 2590, 2591, 2592, 2593, 2594, 2596, 2597):           # andere Items: wie im echten Markt die grosse Mehrheit
                self.faelle.append(fall(t, iid, 900, 1000, 1100, 1000))
        self.kl = {785: "herb", 2449: "herb", 2589: "misc", 2590: "misc"}
        self.b = [{"ab": B, "klasse": "herb", "items": {785, 2449}, "ausgenommen": set()}]

    def tearDown(self):
        hist_fest.KLASSE_KLEIN = self.alt

    def test_fenster_nicht_gelernt_und_gezaehlt(self):
        ohne = hist_fest.lauf(self.faelle, None, self.kl, brueche=[])
        mit = hist_fest.lauf(self.faelle, None, self.kl, brueche=self.b)
        im = sum(1 for f in self.faelle if f[1] in (785, 2449) and B <= f[0] < B + 7 * D)
        self.assertEqual(mit["bruch"], {"brueche": 1, "ausgelassen": im})
        self.assertEqual(ohne["bruch"], {"brueche": 0, "ausgelassen": 0})
        self.assertEqual(ohne["lern"] + ohne["wahl"] - mit["lern"] - mit["wahl"], im)
        self.assertIn("Strukturbrüche 1 (Fälle im Bruch-Fenster nicht gelernt: ", hist_fest.zeile(mit))
        self.assertNotIn("Strukturbrüche", hist_fest.zeile(ohne))

    def test_andere_klassen_unveraendert(self):
        # Die allgemeinen Gewichte lernen ohne die Bruch-Fenster-Fälle. Bei echter Verteilung (24.12.: 2 319 von 3 378 071 Lernfällen) bleiben sie gleich;
        # hier ebenso, weil die anderen Items die grosse Mehrheit sind.
        ohne = hist_fest.lauf(self.faelle, None, self.kl, brueche=[])["kandidat"]
        mit = hist_fest.lauf(self.faelle, None, self.kl, brueche=self.b)["kandidat"]
        self.assertEqual((mit["w"], mit["gruppen"], mit["lagen"], mit["klassen"].get("misc")), (ohne["w"], ohne["gruppen"], ohne["lagen"], ohne["klassen"].get("misc")))

    def test_warengruppe_nur_ab_bruch_plus_24h(self):
        seen = []
        orig = ht.waehle

        def spion(fs):
            seen.append(fs)
            return orig(fs)
        ht.waehle = spion
        try:
            hist_fest.kandidat([f for f in self.faelle if f[6]], [], self.kl, self.b)
        finally:
            ht.waehle = orig
        herb = [fs for fs in seen if fs and all(f[1] in (785, 2449) for f in fs)]
        self.assertEqual(len(herb), 1)                                             # gelernte Option nur für die betroffene Warengruppe
        self.assertTrue(all(f[0] >= B + D or f[0] < B - 30 * D for f in herb[0]) and min(f[0] for f in herb[0] if f[0] >= B) == B + D)
        self.assertFalse(any(B <= f[0] < B + D for f in herb[0]))
        seen.clear()
        ht.waehle = spion
        try:
            hist_fest.kandidat([f for f in self.faelle if f[6]], [], self.kl, [])     # ohne Bruch: keine gelernte Option je Warengruppe
        finally:
            ht.waehle = orig
        self.assertFalse([fs for fs in seen if fs and all(f[1] in (785, 2449) for f in fs)])

    def test_ohne_angabe_aus_der_datei(self):
        orig = br.laden
        br.laden = lambda *a, **k: self.b
        try:
            self.assertEqual(hist_fest.lauf(self.faelle, None, self.kl)["bruch"]["brueche"], 1)
        finally:
            br.laden = orig


class Erkennen(unittest.TestCase):
    def faelle(self, faktor, items, klasse="herb"):
        t0 = B - 10 * D
        out, kl = [], {}
        for i in range(items):
            kl[100 + i] = klasse
            for h in range(0, 10 * 24, 6):
                t = t0 + h * H
                mb = 1000 if t < B - 3 * D else int(1000 * faktor)
                out.append(fall(t, 100 + i, mb, mb, mb, mb))
        return out, kl

    def test_meldet_runter_und_hoch(self):
        f, kl = self.faelle(0.5, 5)
        self.assertEqual(br.erkennen(f, kl, B), [{"klasse": "herb", "richtung": "runter", "items": 5, "von": 5, "stufe_median": 0.5}])
        f, kl = self.faelle(1.5, 6, "misc")
        self.assertEqual(br.erkennen(f, kl, B)[0]["richtung"], "hoch")

    def test_keine_meldung(self):
        for faktor, items in ((0.5, 4), (0.75, 6), (1.35, 6), (1.0, 8)):            # zu wenige Items, Stufe innerhalb 0,7–1,4
            f, kl = self.faelle(faktor, items)
            self.assertEqual(br.erkennen(f, kl, B), [], (faktor, items))
        f, kl = self.faelle(0.5, 5)
        f2, kl2 = self.faelle(1.0, 5, "misc")
        kl.update({i + 50: c for i, c in kl2.items()})
        f += [(x[0], x[1] + 50) + x[2:] for x in f2]
        self.assertEqual([m["klasse"] for m in br.erkennen(f, kl, B)], ["herb"])   # nur die Gruppe mit Bruch

    def test_nur_7_tage_davor(self):
        f, kl = self.faelle(1.0, 5)
        f += [fall(B - 30 * D + h * H, 100 + i, 5000, 1, 1, 1) for i in range(5) for h in range(200)]   # alt und teuer: zählt nie
        self.assertEqual(br.erkennen(f, kl, B), [])

    def test_anteil_grenze(self):
        f, kl = self.faelle(0.5, 3)
        g, kl2 = self.faelle(1.0, 2)
        kl.update({i + 10: c for i, c in kl2.items()})
        f += [(x[0], x[1] + 10) + x[2:] for x in g]
        self.assertEqual(br.erkennen(f, kl, B)[0]["items"], 3)                     # 3 von 5 = 60 % -> Meldung
        g, kl3 = self.faelle(1.0, 1)
        kl.update({i + 20: c for i, c in kl3.items()})
        f += [(x[0], x[1] + 20) + x[2:] for x in g]
        self.assertEqual(br.erkennen(f, kl, B), [])                                # 3 von 6 = 50 % -> keine


class ImTraining(unittest.TestCase):
    def test_meldung_im_training(self):
        import test_hist_train as tht
        import training
        t = ImTrainingHilfe()
        tht.ImJob.setUp(t)
        try:
            tht.ImJob.historie(t, lambda k: 900 + (k % 3) * 100)
            tht.ImJob.verlauf(t)
            orig_k, orig_e = training.Training._klassen, br.erkennen
            training.Training._klassen = lambda self: {1: "herb"}
            br.erkennen = lambda f, kl, jetzt: [{"klasse": "herb", "richtung": "runter", "items": 9, "von": 10, "stufe_median": 0.5}]
            try:
                training.Training(t.api, clock=lambda: float(tht.T + 600), log=t.logs.append).lauf()
            finally:
                training.Training._klassen, br.erkennen = orig_k, orig_e
            c = t.gh.commits[t.gh.refs[training.ZWEIG]]
            m3 = json.loads(t.gh.blobs[t.gh.trees[c["tree"]][training.DATEI]])["modell3"]
            self.assertEqual(m3["bruch_erkennung"], [{"klasse": "herb", "richtung": "runter", "items": 9, "von": 10, "stufe_median": 0.5}])
            self.assertTrue(any("Training Bruch-Erkennung (nur Meldung" in z and "herb runter 9/10 Items, Stufe-Median 0.5" in z for z in t.logs))
        finally:
            tht.ImJob.tearDown(t)


class ImTrainingHilfe(unittest.TestCase):
    def runTest(self):
        pass


if __name__ == "__main__":
    unittest.main()
