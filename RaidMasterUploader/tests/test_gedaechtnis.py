"""GEHIRN-GEDAECHTNIS1 (Nutzer 17.12.2026 04:53): Das Gehirn-Journal wird nur ergänzt. Einzige Kürzung: Runden älter als JOURNAL_HALTE (14 Tage),
mit Zahl im Protokoll. Unlesbares Journal oder Verlust ohne Regel -> nichts schreiben, Lauf rot. Gesicherte Runden (Zweig GEDAECHTNIS_ZWEIG) werden einmal
je Stand zurückgeholt (ohne Doppelte, Schlüssel = Rundenzeit)."""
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
import gehirn  # noqa: E402
import verlauf  # noqa: E402
import zentral  # noqa: E402
import test_gehirn  # noqa: E402  (Hilfen; Klassen nicht importieren, sonst sammelt pytest deren Tests doppelt)
from test_fremd_teil import T0  # noqa: E402

H = 3600
TAG = 24 * H
IDS = range(1, 31)


class Gedaechtnis(unittest.TestCase):
    setUp, tearDown, lage, zweig, lauf = (test_gehirn.ImJob.setUp, test_gehirn.ImJob.tearDown, test_gehirn.ImJob.lage, test_gehirn.ImJob.zweig,
                                          test_gehirn.ImJob.lauf)

    def schritt(self, t):
        self.lage({i: [(t - k * H, 100) for k in range(3)] for i in IDS}, {i: (150, 150, 1, 150, 150, 10) for i in IDS}, t)
        return self.lauf(t + 60)

    def runden(self):
        return json.loads(self.zweig()[gehirn.META])["journal_runden"]

    def test_runden_bleiben_laenger_als_84_std(self):
        t = T0 - T0 % H
        for k in range(5):                                                   # alle 30 Std. eine Runde, zuletzt 120 Std. nach der ersten
            self.assertEqual(self.schritt(t + k * 30 * H), "gerechnet")
        self.assertEqual(self.runden(), [t + k * 30 * H for k in range(5)])  # bisher: Runde t nach 84 Std. weg
        self.assertIn("Gehirn: Journal 5 Runde(n) (vorher 4, aus Sicherung +0, nach Regel > 14 Tage −0).", self.out)

    def test_kuerzung_nur_nach_regel(self):
        t = T0 - T0 % H
        self.schritt(t)
        self.schritt(t + 30 * H)
        self.assertEqual(self.schritt(t + 14 * TAG + 2 * H), "gerechnet")     # Runde t ist älter als 14 Tage, t + 30 Std. nicht
        self.assertEqual(self.runden(), [t + 30 * H, t + 14 * TAG + 2 * H])
        self.assertIn("Gehirn: Journal 2 Runde(n) (vorher 2, aus Sicherung +0, nach Regel > 14 Tage −1).", self.out)

    def test_unlesbar_rot_und_nichts_geschrieben(self):
        t = T0 - T0 % H
        self.schritt(t)
        files = {p: self.api.blob(b) for p, b in self.zweig().items()}
        files[gehirn.JOURNAL] = self.api.blob(b"kaputt")
        self.gh.refs[verlauf.BRANCH] = self.api.commit("x", self.api.make_tree(files))
        self.lage({i: [(t + 30 * H, 100)] for i in IDS}, {i: (150, 150, 1, 150, 150, 10) for i in IDS}, t + 30 * H)
        nach_lage = self.gh.refs[verlauf.BRANCH]
        self.assertEqual(self.lauf(t + 30 * H + 60), "journal_unlesbar")
        self.assertEqual(self.gh.refs[verlauf.BRANCH], nach_lage)             # Gehirn schreibt nichts (Verlauf-Stand der Lage bleibt)
        self.assertEqual(self.zweig()[gehirn.JOURNAL], b"kaputt")             # altes Journal unangetastet
        self.assertEqual(zentral.ausgang("ok", {"gehirn": "journal_unlesbar"})[0], 1)
        self.assertEqual(zentral.ausgang("ok", {"gehirn": "journal_verlust"})[0], 1)

    def test_sicherung_einmal_zurueckholen_ohne_doppelte(self):
        t = T0 - T0 % H
        self.schritt(t)
        eigene = json.loads(gzip.decompress(self.zweig()[gehirn.JOURNAL]))["runden"][str(t)]
        alt1, alt2, zu_alt = t - 3 * TAG, t - 2 * TAG, t - 20 * TAG
        sicherung = {"format": 1, "runden": {str(alt1): {"1": [100, 100, 3, 0, 150]}, str(alt2): {"2": [100, 100, 3, 0, 150]},
                                             str(zu_alt): {"3": [1, 1, 3, 0, 1]}, str(t): {"9": [1, 1, 1, 1, 1]}}}
        blob = self.api.blob(gzip.compress(json.dumps(sicherung).encode(), mtime=0))
        self.gh.refs[gehirn.GEDAECHTNIS_ZWEIG] = self.api.commit("Sicherung", self.api.make_tree({gehirn.JOURNAL: blob}))
        self.assertEqual(self.schritt(t + 7 * H), "gerechnet")
        self.assertEqual(self.runden(), [alt1, alt2, t, t + 7 * H])          # 20 Tage alt: nach Regel nicht übernommen
        j = json.loads(gzip.decompress(self.zweig()[gehirn.JOURNAL]))["runden"]
        self.assertEqual(j[str(t)], eigene)                                   # vorhandene Runde nicht überschrieben
        self.assertIn("aus Sicherung +2", "\n".join(self.out))
        self.assertEqual(json.loads(self.zweig()[gehirn.META])["gedaechtnis"], self.gh.refs[gehirn.GEDAECHTNIS_ZWEIG])
        self.out.clear()
        gelesen, orig = [], self.api.blob_text
        self.api.blob_text = lambda sha: (gelesen.append(sha), orig(sha))[1]
        self.assertEqual(self.schritt(t + 14 * H), "gerechnet")              # gleicher Sicherungsstand -> nicht noch einmal gelesen
        self.api.blob_text = orig
        self.assertNotIn(blob, gelesen)
        self.assertIn("aus Sicherung +0", "\n".join(self.out))
        self.assertEqual(self.runden(), [alt1, alt2, t, t + 7 * H, t + 14 * H])

    def test_verlust_ohne_regel_rot(self):
        t = T0 - T0 % H
        self.schritt(t)
        weg = []

        class Verlierer(dict):                                                # Nachbau eines Fehlers: eine Runde fällt still weg
            def __setitem__(s, k, v):
                for x in list(s):
                    weg.append(x)
                    dict.__delitem__(s, x)
                dict.__setitem__(s, k, v)
        alt_loads = gehirn.json.loads

        def loads(b, *a, **k):
            d = alt_loads(b, *a, **k)
            if isinstance(d, dict) and "runden" in d:
                d["runden"] = Verlierer(d["runden"])
            return d
        gehirn.json.loads = loads
        try:
            self.lage({i: [(t + 30 * H, 100)] for i in IDS}, {i: (150, 150, 1, 150, 150, 10) for i in IDS}, t + 30 * H)
            stand_vorher = self.gh.refs[verlauf.BRANCH]
            self.assertEqual(self.lauf(t + 30 * H + 60), "journal_verlust")
            self.assertEqual(self.gh.refs[verlauf.BRANCH], stand_vorher)
            self.assertEqual(weg, [str(t)])
        finally:
            gehirn.json.loads = alt_loads


if __name__ == "__main__":
    unittest.main()
