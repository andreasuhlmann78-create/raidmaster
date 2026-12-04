"""UP-AUSWERTUNG1 Teil 2: eigene Scans gegen AHledger (zentral/eigen.py) – b1, Plausibilität, Grenzen, keine Namen."""
from __future__ import annotations

import gzip
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aktivitaet  # noqa: E402
import daten  # noqa: E402
import eigen  # noqa: E402
import verlauf  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd import sv_text  # noqa: E402
from test_fremd_teil import T0  # noqa: E402


def tab(d):
    """{id: (median, minBuyout, menge, med7, absatzx10)} -> 8 Werte nach Position wie fremd.parse_table."""
    return {i: (med, mb, m, med7, 0, 0, 0, ax) for i, (med, mb, m, med7, ax) in d.items()}


class Rechnung(unittest.TestCase):
    def test_b1_von_hand(self):
        rows = {1: (100, 110, 10, 50), 2: (200, 210, 5, 10), 3: (50, 55, 1, 0), 4: (10, 11, 2, 0), 5: (None, 20, 1, 0), 6: (99, 99, 1, 0)}
        own = (T0, {1: 105, 2: 260, 3: 200, 4: 10, 5: 30, 6: 99, 7: 5}, {1: 20, 2: 5}, {6})
        z = eigen.b1(T0, own, T0 + 600, rows, unpl={4})
        # Paare: 1: 105/100 = 1,05; 2: 260/200 = 1,3; 3: 200/50 = 4,0; 4 unplausibel; 5 ohne minBuyout; 6 unbestätigt; 7 nicht bei AHledger
        self.assertEqual((z["gemeinsam"], z["ausgelassen_u"], z["ausgelassen_unplausibel"], z["abstand_min"]), (3, 1, 1, 10))
        # sortiert 1,05 / 1,3 / 4,0 -> Median (nächster Rang ceil(1,5) = 2) 1,3; ±10 %: 1 von 3; ±25 %: 1 von 3; Faktor > 2: 1 von 3
        self.assertEqual(z["alle"], {"n": 3, "median_verh": 1.3, "anteil_10": 0.3333, "anteil_25": 0.3333, "anteil_faktor2": 0.3333})
        # Menge: 1: 20/10 = 2,0; 2: 5/5 = 1,0 -> Median Rang 1 = 1,0
        self.assertEqual(z["mengen_verh_median"], 1.0)
        self.assertEqual(z["groesste"][0], [3, 4.0])
        self.assertTrue(z["plausibel_geprueft"])

    def test_top300_nach_umsatz(self):
        rows = {i: (100, i, 1, 10) for i in range(1, 401)}                    # minBuyout 100, median = ID -> Umsatz steigt mit der ID
        price = {i: (300 if i > 100 else 100) for i in range(1, 401)}            # Top 300 (IDs 101–400) alle Faktor 3
        z = eigen.b1(T0, (T0, price, {}, set()), T0, rows, None)
        self.assertEqual(z["top300"]["n"], 300)
        self.assertEqual(z["top300"]["anteil_faktor2"], 1.0)
        self.assertEqual(z["alle"]["anteil_faktor2"], 0.75)
        self.assertFalse(z["plausibel_geprueft"])

    def test_gegenprobe_median_statt_minbuyout_faellt_auf(self):
        rows = {1: (100, 200, 1, 0)}                                            # minBuyout 100, median 200
        z = eigen.b1(T0, (T0, {1: 100}, {}, set()), T0, rows, set())
        self.assertEqual(z["alle"]["median_verh"], 1.0)                         # wer median nähme, bekäme 0,5

    def test_unplausibel_regel(self):
        items = tab({1: (100, 1100, 1, 100, 0), 2: (100, 9, 1, 100, 0), 3: (100, 1000, 1, 100, 0), 4: (100, 10, 1, 100, 0),
                     5: (100, 50, 1, None, 0), 6: (100, 13758, 1, 0, 0)})
        self.assertEqual(aktivitaet.unplausibel(items), [1, 2])                # 11 > 10, 0,09 < 0,1; genau 10 / 0,1 nicht; ohne med7 nie


class ImJob(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.out = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def main(self, scans: dict):
        files = {p: gzip.compress(sv_text(*a).encode() if isinstance(a, tuple) else a) for p, a in scans.items()}
        files["stand.json"] = b"{}"
        tree = self.api.make_tree({p: self.api.blob(b) for p, b in files.items()})
        self.gh.refs["main"] = self.api.commit("Daten", tree)

    def doc(self):
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        return json.loads(self.gh.blobs[self.gh.trees[c["tree"]][eigen.DATEI]])

    def test_ablauf_grenzen_und_keine_namen(self):
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: T0 + 86400)
        vl.ablegen(T0, tab({1: (100, 100, 5, 100, 10), 2: (50, 5000, 1, 50, 0)}), "zentral")          # 2: 5000/50 = 100 -> unplausibel
        self.main({"aktuell/RECHNER-A/forever/konto-a/AHSentinel.lua.gz": ({1: 110, 2: 50}, {1: 5}, T0 + 300),
                   "aktuell/RECHNER-B/forever/konto-b/AHSentinel.lua.gz": ({1: 90}, {1: 5}, T0 + 3 * 3600),  # > 2 Std. weg
                   "aktuell/RECHNER-C/forever/konto-c/AHSentinel.lua.gz": ({1: 90}, {1: 5}, T0 - 600),
                   "aktuell/RECHNER-A/anniversary/konto-a/AHSentinel.lua.gz": ({1: 1}, {1: 1}, T0),          # andere Welt: nie gelesen
                   "aktuell/RECHNER-A/forever/konto-a/RaidMaster.lua.gz": b"x"})
        self.assertEqual(eigen.Eigen(self.api, log=self.out.append).lauf(), "gerechnet")
        d = self.doc()
        self.assertEqual(len(d["gesehen"]), 2)                                  # höchstens 2 je Lauf
        self.assertEqual(eigen.Eigen(self.api, log=self.out.append).lauf(), "gerechnet")
        self.assertEqual(eigen.Eigen(self.api, log=self.out.append).lauf(), "nichts")
        d = self.doc()
        self.assertEqual(len(d["gesehen"]), 3)
        z = {x["scan"]: x for x in d["zeilen"]}
        self.assertEqual(z[T0 + 300]["alle"]["median_verh"], 1.1)
        self.assertEqual(z[T0 + 300]["ausgelassen_unplausibel"], 1)
        self.assertEqual(z[T0 + 300]["abstand_min"], -5)
        self.assertEqual(z[T0 - 600]["abstand_min"], 10)
        self.assertIsNone(z[T0 + 3 * 3600]["stand"])
        text = json.dumps(d) + "\n".join(self.out)
        for name in ("RECHNER", "konto"):
            self.assertNotIn(name, text)
        self.assertIn("noch 1 ungelesen", "\n".join(self.out))

    def test_gleiche_scanzeit_zaehlt_einmal_und_veraltete_pruefwerte_fallen_weg(self):
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: T0 + 86400)
        vl.ablegen(T0, tab({1: (100, 100, 5, 100, 10)}), "zentral")
        self.main({"aktuell/A/forever/k1/AHSentinel.lua.gz": ({1: 110}, {1: 5}, T0), "aktuell/B/forever/k2/AHSentinel.lua.gz": ({1: 110}, {1: 6}, T0)})
        eigen.Eigen(self.api, log=self.out.append).lauf()
        self.assertEqual(len(self.doc()["zeilen"]), 1)
        self.main({"aktuell/A/forever/k1/AHSentinel.lua.gz": ({1: 120}, {1: 5}, T0 + 60)})
        eigen.Eigen(self.api, log=self.out.append).lauf()
        d = self.doc()
        self.assertEqual(len(d["gesehen"]), 1)
        self.assertEqual(len(d["zeilen"]), 2)

    def test_unvollstaendiger_stand_nie_verglichen(self):
        self.gh.refs["main"] = "0" * 40                                         # Daten-Repo nicht leer (sonst 409 wie bei GitHub)
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: T0 + 86400)
        voll = {i: (100, 100, 5, 100, 10) for i in range(1, 101)}
        vl.ablegen(T0 - 3600, tab(voll), "zentral")                           # vollständig, 60 Min. vor dem Scan
        vl.ablegen(T0, tab({i: voll[i] for i in range(1, 51)}), "zentral")    # 50 % -> unvollständig, genau zur Scan-Zeit
        self.main({"aktuell/A/forever/k1/AHSentinel.lua.gz": ({1: 110}, {1: 5}, T0)})
        eigen.Eigen(self.api, log=self.out.append).lauf()
        z = self.doc()["zeilen"][0]
        self.assertEqual((z["stand"], z["abstand_min"]), (T0 - 3600, -60))   # nicht der nähere Teil-Stand

    def test_nur_unvollstaendiger_stand_in_der_naehe(self):
        self.gh.refs["main"] = "0" * 40                                         # Daten-Repo nicht leer (sonst 409 wie bei GitHub)
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: T0 + 86400)
        voll = {i: (100, 100, 5, 100, 10) for i in range(1, 101)}
        vl.ablegen(T0 - 5 * 3600, tab(voll), "zentral")
        vl.ablegen(T0, tab({i: voll[i] for i in range(1, 51)}), "zentral")
        self.main({"aktuell/A/forever/k1/AHSentinel.lua.gz": ({1: 110}, {1: 5}, T0)})
        eigen.Eigen(self.api, log=self.out.append).lauf()
        self.assertIsNone(self.doc()["zeilen"][0]["stand"])                    # lieber keine Zeile als gegen einen Teil-Stand

    def test_ohne_verlauf_nichts(self):
        self.main({"aktuell/A/forever/k1/AHSentinel.lua.gz": ({1: 110}, {1: 5}, T0)})
        self.assertEqual(eigen.Eigen(self.api, log=self.out.append).lauf(), "kein_verlauf")
        self.assertNotIn(verlauf.BRANCH, self.gh.refs)

    def test_fehler_stoppt_abruf_nicht(self):
        import zentral
        from test_verlauf import Werte
        net = Werte([float(T0)])
        self.gh.refs["main"] = "0" * 40                                         # wie in test_verlauf (Daten-Repo hat main)
        orig = eigen.Eigen.lauf
        eigen.Eigen.lauf = lambda self: (_ for _ in ()).throw(RuntimeError("kaputt"))
        try:
            info = {}
            r = zentral.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, get=net, sleep=lambda s: None,
                            clock=lambda: float(T0), log=self.out.append, info=info)
        finally:
            eigen.Eigen.lauf = orig
        self.assertEqual(r, "ok")
        self.assertEqual(info["eigen"], "fehler")
        self.assertIn(verlauf.BRANCH, self.gh.refs)                             # Verlauf trotzdem gesichert
        self.assertIn("Eigene Scans: Fehler (RuntimeError: kaputt)", "\n".join(self.out))


if __name__ == "__main__":
    unittest.main()
