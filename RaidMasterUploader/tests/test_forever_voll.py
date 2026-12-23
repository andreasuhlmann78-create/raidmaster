"""FOREVER-VOLL1: zweites Netz gegen unvollständige Blizzard-Stände (das erste ist forever.py je Art im Job-Repo).
Ein Blizzard-Stand mit weniger als 85 % der Items des Medians der Blizzard-Stände der 24 Std. davor (ab 6 Vergleichen) wird nicht abgelegt –
unser Markt (verlauf.py), weitere Märkte (verlauf_maerkte.py), Nachtrag (einspielen.py). Gegenproben je Regel."""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import einspielen  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte as vm  # noqa: E402
import test_forever_maerkte as tfm  # noqa: E402
import test_verlauf_forever as tvf  # noqa: E402

H = 3600


def rows(n, von=1000):
    return [f"{i}:30:25:5:::::" for i in range(von, von + n)]


class Funktion(unittest.TestCase):
    def test_grenzen(self):
        self.assertIsNone(verlauf.unvollstaendig(1, [100] * 5))                     # zu wenig Vergleich
        self.assertIsNone(verlauf.unvollstaendig(85, [100] * 6))                    # genau 85 %
        self.assertEqual(verlauf.unvollstaendig(84, [100] * 6), "84 Items < 85 % von 100")
        self.assertIsNone(verlauf.unvollstaendig(85, [90, 100, 100, 110, 100, 100, 20]))   # Median robust gegen einen kleinen Ausreisser
        self.assertEqual(verlauf.unvollstaendig(19, [100, 100, 100, 100, 100, 102]), "19 Items < 85 % von 100")


class Vergleich(unittest.TestCase):
    def test_nur_blizzard_staende_der_24_stunden_davor(self):
        t = 1797897600
        idx = {"staende": [[t - 90000, 100, 1, "forever"], [t - 3600, 101, 1, "forever"], [t - 1800, 300, 1], [t - 900, 102, 1, "nachgetragen-forever"],
                           [t - 600, 400, 1, verlauf.HISTORIE_VON], [t, 103, 1, "forever"]]}
        self.assertEqual(vm.blizzard_zahlen(idx, t), [101, 102])
        v = verlauf.Verlauf(None)
        unser = {"staende": [[t - 90000, "forever", 0, 100], [t - 3600, "forever", 0, 101], [t - 1800, "zentral", 0, 300],
                             [t - 900, "nachgetragen-forever", 0, 102], [t - 600, verlauf.HISTORIE_VON, 0, 400], [t, "forever", 0, 103]]}
        v._index = lambda: (None, {}, unser)
        self.assertEqual(v._blizzard_zahlen(t), [101, 102])


class UnserMarkt(tvf.Basis):
    def reihe(self, n=6, items=100):
        for j in range(n):
            self.forever(tvf.H0 + j * H + 120, text=tvf.ftext(tvf.H0 + j * H + 120, rows(items)))
            self.lauf(tvf.H0 + j * H + 16 * 60 + 30)
        return tvf.H0 + (n - 1) * H + 120

    def test_unvollstaendiger_forever_stand_nicht_abgelegt(self):
        letzt = self.reihe()
        neu = letzt + H
        self.forever(neu, text=tvf.ftext(neu, rows(19)))                            # 19 % – wie 113 am 21.12. 15:02
        self.lauf(neu + 16 * 60)
        st = self.staende()
        self.assertNotIn((neu, "forever"), st)
        self.assertIn("unvollständig (19 Items < 85 % von 100) – nicht abgelegt, Zentral wie bisher", "\n".join(self.out))
        self.assertEqual(self.wartend(), [])                                        # Zentral wartet nicht auf einen verworfenen Forever-Stand
        self.assertTrue(any(s // H == neu // H and v != "forever" for s, v in st), st)   # Zentral füllt die Stunde

    def test_genau_85_prozent_abgelegt(self):
        letzt = self.reihe()
        self.forever(letzt + H, text=tvf.ftext(letzt + H, rows(85)))
        self.lauf(letzt + H + 16 * 60)
        self.assertIn((letzt + H, "forever"), self.staende())

    def test_zu_wenig_vergleich_abgelegt(self):
        letzt = self.reihe(n=5)
        self.forever(letzt + H, text=tvf.ftext(letzt + H, rows(19)))
        self.lauf(letzt + H + 16 * 60)
        self.assertIn((letzt + H, "forever"), self.staende())


class WeitereMaerkte(tfm.Basis):
    def test_unvollstaendig_nicht_abgelegt_ahledger_bleibt(self):
        for j in range(6):
            t = tfm.H0 + j * H + 120
            self.forever({tfm.NH: t}, texte={tfm.NH: tfm.gsf(tfm.NH, t, rows(100))})
            self.sichern(t + 14 * 60)
        neu = tfm.H0 + 6 * H + 120
        self.forever({tfm.NH: neu}, texte={tfm.NH: tfm.gsf(tfm.NH, neu, rows(19))})
        self.zentral({tfm.NH: neu + 180})
        self.sichern(neu + 14 * 60)
        self.assertNotIn((neu, "forever"), self.staende())
        self.assertIn((neu + 180, "ahledger"), self.staende())                      # AHledger sofort, wartet nicht
        self.assertEqual(self.wartend(), [])
        self.assertIn(f"{tfm.NH}: Stand", "\n".join(self.out))
        self.assertIn("unvollständig (19 Items < 85 % von 100) – nicht abgelegt.", "\n".join(self.out))

    def test_nachtragen_ueberspringt_unvollstaendige(self):
        staende = [(tfm.H0 + j * H, {i: (30, 25, 5, None, None, None, None, None) for i in range(1000, 1000 + (19 if j == 3 else 100))})
                   for j in range(8)]
        r = vm.VerlaufMaerkte(self.api, log=self.out.append).nachtragen(tfm.NH, staende)
        self.assertEqual((r["gesichert"], r["unvollstaendig"], r["vorhanden"]), (7, 1, 0))
        self.assertNotIn(tfm.H0 + 3 * H, [s for s, _ in self.staende()])
        self.assertIn("Rohstand 22.12. 03:00 UTC unvollständig", "\n".join(self.out))


class Einspielen(tfm.Basis):
    def test_unser_markt_unvollstaendiger_rohstand(self):
        d = {}
        for j in range(8):
            t = tfm.H0 + j * H + 120
            d[f"forever-{t}.txt"] = tvf.ftext(t, rows(19 if j == 5 else 100))
        self.zweig(einspielen.IMPORT, d)
        self.clock[0] = float(tfm.H0 + 12 * H)
        self.assertEqual(einspielen.run(env={}, clock=lambda: self.clock[0], log=self.out.append, api=self.api), "fertig")
        log = "\n".join(self.out)
        self.assertIn(f"forever-{tfm.H0 + 5 * H + 120}.txt unvollständig (19 Items < 85 % von 100) – nicht abgelegt.", log)
        self.assertIn("abgelegt 7, schon vorhanden 0, unvollständig 1, Fehler 0", log)

    def test_vergleich_ohne_den_stand_selbst(self):
        d = {f"forever-{tfm.H0 + j * H + 120}.txt": tvf.ftext(tfm.H0 + j * H + 120, rows(19 if j == 5 else 100)) for j in range(6)}
        self.zweig(einspielen.IMPORT, d)                                           # nur 5 andere Rohstände -> keine Prüfung
        self.clock[0] = float(tfm.H0 + 12 * H)
        self.assertEqual(einspielen.run(env={}, clock=lambda: self.clock[0], log=self.out.append, api=self.api), "fertig")
        self.assertIn("abgelegt 6, schon vorhanden 0, unvollständig 0, Fehler 0", "\n".join(self.out))


if __name__ == "__main__":
    unittest.main()
