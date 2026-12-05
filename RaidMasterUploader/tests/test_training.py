"""GEHIRN-VERLAUF1: tägliches Training auf dem AHledger-Verlauf (zentral/training.py) und Übernahme im Gehirn (gehirn.training_werte)."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import gehirn  # noqa: E402
import training  # noqa: E402
import verlauf  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402

H = 3600
T = T0 - T0 % H


def zeile(mb, menge=5, tief=None, hoch=None):
    """Positionen wie lies_stunde(voll=True): minBuyout, median, menge, absatzx10, med7, med30, tief30, hoch30."""
    return (mb, mb, menge, 10, None, None, tief, hoch)


def fall(t, mb, m24, z, tief=None, hoch=None, **kw):
    f = {"t": t, "mb": mb, "m24": m24, "tief": tief, "hoch": hoch, "z": {24: z}, "menge": kw.get("menge", 5)}
    f.update({k: v for k, v in kw.items() if k != "menge"})
    return f


class Sammeln(unittest.TestCase):
    def test_fenster_ziel_und_band(self):
        sm = training.Sammler(1)
        for k in range(61):                                                            # stündlich T … T+60h, minBuyout 100 + k
            band = (150, 250) if k == 30 else (None, None)
            sm.add(T + k * H, {7: zeile(100 + k, tief=band[0], hoch=band[1]), 8: zeile(None)})
        faelle = {x["t"]: x for x in sm.fertig()}
        f = faelle[T + 30 * H]
        # Fenster (T+6h, T+30h] = k 7…30 -> 24 Werte 107…130, Median 118,5 -> gerundet wie gehirn; Ziel = Stand T+54h = 154
        self.assertEqual((f["mb"], f["m24"], f["z"][24], f["tief"], f["hoch"]), (130, round(gehirn._median(list(range(107, 131)))), 154, 150, 250))
        self.assertEqual(min(faelle), T + 24 * H)                                      # erster Fall erst, wenn das Fenster voll ist (Auflage)
        self.assertEqual(max(faelle), T + 37 * H)                                      # Ziel T+61h -> Stand T+60h liegt ± 1 Std. daneben: zählt
        self.assertEqual(sm.ohne_fenster, 24)                                           # T … T+23h fielen nur wegen des Fensters weg
        self.assertNotIn(8, sm.reihen)                                                 # ohne minBuyout keine Reihe

    def test_auflage_erster_tag_und_12_werte(self):
        for n_fenster, zaehlt in ((11, False), (12, True)):
            sm = training.Sammler(1)
            ks = [0] + list(range(25 - n_fenster, 25)) + [48]                          # Stand T, dann n Werte bis T+24h, Ziel T+48h
            for k in ks:
                sm.add(T + k * H, {7: zeile(1000)})
            ts = [x["t"] for x in sm.fertig()]
            self.assertEqual(T + 24 * H in ts, zaehlt, n_fenster)
        sm = training.Sammler(1)                                                       # Item erst seit T+1h: bei T+24h ist der erste Stand zu jung
        for k in range(1, 49):
            sm.add(T + k * H, {7: zeile(1000)})
        self.assertNotIn(T + 24 * H, [x["t"] for x in sm.fertig()])
        self.assertIn(T + 25 * H, [x["t"] for x in sm.fertig()])

    def test_m24_nur_davor(self):
        sm = training.Sammler(1)
        for k, mb in ((-24, 1), (-23, 100), (0, 300), (1, 5000)):
            sm.add(T + k * H, {7: zeile(mb)})
        self.assertEqual(sm.m24(7, T), 200)                                            # 100 und 300; −24 Std. nicht, +1 Std. nie

    def test_stichprobe_fest(self):
        a, b = training.Sammler(4), training.Sammler(4)
        for s in (a, b):
            for k in range(10):
                s.add(T + k * H, {i: zeile(100) for i in range(1, 101)})
        self.assertEqual(a.faelle, b.faelle)                                           # gleiche Daten -> gleiche Stichprobe
        self.assertTrue(150 <= len(a.faelle) <= 350)                                   # ~ 1000 / 4


class Rechnen(unittest.TestCase):
    def test_vorhersage(self):
        f = fall(T, 1000, 2000, 1, tief=1000, hoch=1200)
        self.assertEqual(training.vorhersage(f, 0.1, True, None), 1900)
        self.assertEqual(training.vorhersage(f, 0.1, True, (0.75, 1.25)), 1500)          # hoch30 × 1,25
        self.assertEqual(training.vorhersage(fall(T, 99, 2000, 1), 0.1, True, None), 99)  # unter 1s
        self.assertEqual(training.vorhersage(fall(T, 99, 2000, 1), 0.1, False, None), 1809.9)
        # gleiche Rechnung wie das Gehirn (gleiche Werte -> gleicher AHledger-Teil)
        self.assertEqual(round(training.vorhersage(f, 0.1, True, (0.75, 1.25))),
                         gehirn.ahl_3b((0, 1000, 5, 0, 0, 1000, 1200, 0), set(), 1, 2000, {"a": 0.1, "unter": True, "klemme": [0.75, 1.25]}))

    def test_wahrheit_ist_der_median_dann_a_0(self):
        fs = [fall(T + i * 60, 1000 + (i % 7) * 100, 1500, 1500) for i in range(3000)]
        e = training.trainieren(fs)
        self.assertEqual((e["lern"], e["pruef"]), (2000, 1000))
        self.assertEqual(e["gelernt"]["a"], 0.0)
        self.assertEqual(e["pruef_gelernt"]["median"], 0.0)
        self.assertTrue(e["uebernommen"])
        self.assertTrue(e["grund"].startswith("gelernt besser auf dem Prüf-Drittel"))
        self.assertLess(e["lern_bis"], e["pruef_ab"])                                  # zeitlich geteilt

    def test_wahrheit_ist_minbuyout_dann_a_1(self):
        fs = [fall(T + i * 60, 1000 + (i % 7) * 100, 1500, 1000 + (i % 7) * 100) for i in range(3000)]
        e = training.trainieren(fs)
        self.assertEqual(e["gelernt"]["a"], 1.0)
        self.assertTrue(e["uebernommen"])

    def test_nicht_besser_startwerte_bleiben(self):
        fs = [fall(T + i * 60, 1000, 1000, 1000) for i in range(3000)]                  # alles gleich gut
        e = training.trainieren(fs)
        self.assertFalse(e["uebernommen"])
        self.assertTrue(e["grund"].startswith("Startwerte bleiben"))

    def test_zu_wenige_faelle(self):
        e = training.trainieren([fall(T + i, 1000, 1000, 1000) for i in range(1500)])   # Prüf 500 < 1000
        self.assertEqual((e["uebernommen"], e["grund"]), (False, "zu wenige Fälle (Prüf 500 < 1000)"))

    def test_lernt_nie_vom_pruef_teil(self):
        # Lern-Teil: Wahrheit = Median; Prüf-Teil: Wahrheit = minBuyout -> gewählt wird a = 0 (aus dem Lern-Teil), Prüf-Zahlen zeigen das ehrlich
        fs = [fall(T + i * 60, 1000, 2000, 2000 if i < 2000 else 1000) for i in range(3000)]
        e = training.trainieren(fs)
        self.assertEqual(e["gelernt"]["a"], 0.0)
        self.assertFalse(e["uebernommen"])                                             # auf Prüf schlechter als Start -> nicht übernommen

    def test_aufkauf_nur_gemessen(self):
        fs = []
        for i in range(3000):
            sprung = i % 10 == 0
            fs.append(fall(T + i * 60, 1300 if sprung else 1000, 1000, 1000, menge=30 if sprung else 100, mb_vor=1000, menge_vor=100))
        e = training.trainieren(fs)
        a3 = e["aufkauf_3c"]
        self.assertEqual(a3["hinweis"], "nur gemessen, nicht in Betrieb")
        self.assertEqual(a3["pruef_faelle"], 100)
        self.assertEqual(a3["mit"]["median"], 0.0)                                     # nach Aufkauf: Median trifft


class ImJob(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40                                                 # Daten-Repo nicht leer (sonst 409 wie bei GitHub)
        self.logs: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def verlauf(self, stunden: int, wahr_median=True):
        """Stündliche Stände; Items 1..200. Preis springt im 3-Std.-Takt; der 24-Std.-Median bleibt 1000."""
        e = {}
        for k in range(stunden):
            items = {i: (1000, 900 + (k % 3) * 100, 5, 1000, 1000, 500, 2000, 10) for i in range(1, 201)}
            e[verlauf.pfad(T + k * H)] = self.api.blob(verlauf.stunden_datei(T + k * H, items, "zentral"))
        self.gh.refs[verlauf.BRANCH] = self.api.commit("Verlauf", self.api.make_tree(e))

    def test_lauf_schreibt_eigenen_zweig_und_gehirn_liest(self):
        self.verlauf(120)
        vorher = self.gh.refs[verlauf.BRANCH]
        r = training.Training(self.api, clock=lambda: float(T + 128 * H), log=self.logs.append).lauf()
        self.assertEqual(self.gh.refs[verlauf.BRANCH], vorher)                          # Verlauf nie beschrieben
        c = self.gh.commits[self.gh.refs[training.ZWEIG]]
        d = json.loads(self.gh.blobs[self.gh.trees[c["tree"]][training.DATEI]])
        self.assertEqual((d["staende"], d["staende_9_felder"], d["items"], d["stichprobe_k"]), (120, 120, 200, 3))
        self.assertGreater(d["ohne_volles_fenster"], 0)                                 # erster Tag fällt weg (Auflage)
        self.assertEqual(d["faelle"], d["lern"] + d["pruef"])
        self.assertIn(d["markt"], "forever.pvp.horde.eu")
        self.assertIn("Training: 120 Stände (120 mit 9 Feldern)", "\n".join(self.logs))
        # Preis im 3-Std.-Takt 900/1000/1100 -> 24 Std. später derselbe Wert wie jetzt: Wahrheit = minBuyout -> a = 1,0 gelernt und übernommen
        self.assertEqual((r, d["uebernommen"], d["gelernt"]), ("uebernommen", True, {"a": 1.0, "unter": True, "klemme": [0.75, 1.25]}))
        self.assertEqual(d["pruef_gelernt"]["median"], 0.0)
        self.assertGreater(d["pruef_start"]["mittel"], 0.0)
        werte, von = gehirn.training_werte(self.api, T + 129 * H, self.logs.append)
        self.assertEqual(werte, d["gelernt"])
        self.assertTrue(von.startswith("Training "))

    def test_training_werte_regeln(self):
        def setze(d):
            self.gh.refs[training.ZWEIG] = self.api.commit("T", self.api.make_tree({training.DATEI: self.api.blob(json.dumps(d).encode())}))
        self.assertEqual(gehirn.training_werte(self.api, T), (gehirn.B3_START, "Startwerte (noch kein Training)"))
        gut = {"format": 1, "uebernommen": True, "gerechnet": T, "gelernt": {"a": 0.3, "unter": False, "klemme": [0.9, 1.1]}}
        setze(gut)
        self.assertEqual(gehirn.training_werte(self.api, T + H)[0], {"a": 0.3, "unter": False, "klemme": [0.9, 1.1]})
        self.assertEqual(gehirn.training_werte(self.api, T + 3 * 86400 + 1)[1], "Startwerte (Training älter als 3 Tage)")
        setze(dict(gut, uebernommen=False, grund="Startwerte bleiben (x)"))
        self.assertEqual(gehirn.training_werte(self.api, T + H), (gehirn.B3_START, "Startwerte (Training: Startwerte bleiben (x))"))
        for falsch in ({"a": 1.5, "unter": True, "klemme": None}, {"a": 0.5, "unter": 1, "klemme": None}, {"a": 0.5, "unter": True, "klemme": [1.2, 1.5]},
                       {"a": 0.5, "unter": True, "klemme": [0.5, 9]}):
            setze(dict(gut, gelernt=falsch))
            self.assertEqual(gehirn.training_werte(self.api, T + H, self.logs.append)[1], "Startwerte (Training-Werte ungültig)", falsch)
        setze(dict(gut, gelernt={"a": 0.0, "unter": True, "klemme": None}))
        self.assertEqual(gehirn.training_werte(self.api, T + H)[0], {"a": 0.0, "unter": True, "klemme": None})

    def test_ohne_verlauf_nichts(self):
        self.assertEqual(training.Training(self.api, clock=lambda: float(T), log=self.logs.append).lauf(), "nichts")
        self.assertNotIn(training.ZWEIG, self.gh.refs)


if __name__ == "__main__":
    unittest.main()
