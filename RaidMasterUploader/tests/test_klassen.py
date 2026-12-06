"""ITEM-KLASSE: fcGroups aus AHSentinel.lua strikt lesen (zentral/klassen.py) – mit Gegenproben."""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
import klassen  # noqa: E402


def sv(block: str) -> str:
    return 'AHSentinelDB = {\n\t["version"] = 3,\n' + block + '\t["andere"] = {\n\t\t["x"] = "y",\n\t},\n}\n'


GUT = ('\t["fcGroups"] = {\n\t\t["n"] = 4,\n\t\t["s"] = {\n\t\t\t["metal"] = "2770,2771",\n\t\t\t["herb"] = "765",\n\t\t\t["gear3"] = "19019",\n'
       '\t\t},\n\t\t["t"] = 1796500000,\n\t\t["v"] = 1,\n\t},\n')


class Lesen(unittest.TestCase):
    def test_gueltig(self):
        self.assertEqual(klassen.lies(sv(GUT)), (1796500000, {2770: "metal", 2771: "metal", 765: "herb", 19019: "gear3"}))

    def test_ohne_block(self):
        self.assertIsNone(klassen.lies(sv("")))

    def test_falsche_fassung(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('["v"] = 1', '["v"] = 2'))))

    def test_fremde_klasse_ganz_verworfen(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('["herb"]', '["Kraut"]'))))

    def test_kaputte_ids(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('"765"', '"765,abc"'))))
        self.assertIsNone(klassen.lies(sv(GUT.replace('"765"', '"765,"'))))

    def test_anzahl_falsch(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('["n"] = 4', '["n"] = 5'))))

    def test_abgeschnitten(self):
        text = sv(GUT)
        self.assertIsNone(klassen.lies(text[:text.index('["herb"]')]))

    def test_ohne_t(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('\t\t["t"] = 1796500000,\n', ''))))

    def test_leere_gruppe_ok(self):
        g = GUT.replace('["n"] = 4', '["n"] = 3').replace('"765"', '""')
        self.assertEqual(klassen.lies(sv(g))[1], {2770: "metal", 2771: "metal", 19019: "gear3"})


class Vereinigen(unittest.TestCase):
    def test_neuestes_t_gewinnt_und_widerspruch_gezaehlt(self):
        out, w = klassen.vereinige([(100, {1: "herb", 3: "de"}), (200, {1: "metal", 2: "herb"}), (300, {2: "herb"}), (50, {1: "cloth"})])
        self.assertEqual((out, w), ({1: "metal", 2: "herb", 3: "de"}, 1))   # 1: herb/metal/cloth = 1 Item mit Widerspruch


if __name__ == "__main__":
    unittest.main()


class Messen(unittest.TestCase):
    """hist_train.klassen_messen: nur messen; Klasse genutzt nur mit Mindestfällen UND besser in Median und Mittel."""

    def faelle(self, n=9000):
        import random
        rnd = random.Random(7)
        out = []
        for k in range(n):
            iid = 1000 + k % 300                                        # 300 Items; ID < 1100 = Klasse metal, sonst herb
            mb, m24, m7 = 1000.0, 1200.0 + rnd.uniform(-5, 5), 800.0 + rnd.uniform(-5, 5)
            ziel = m24 if iid < 1100 else m7                            # metal folgt m24, herb folgt m7
            out.append((k, iid, mb, m24, m7, 20, ziel * (1 + rnd.uniform(-0.002, 0.002)), None, None, None))
        return out

    def test_klasse_mit_eigenem_verhalten_wird_genutzt(self):
        import hist_train
        f = self.faelle()
        m3 = hist_train.trainieren3(f)
        kl = {i: ("metal" if i < 1100 else "herb") for i in range(1000, 1300)}
        r = hist_train.klassen_messen(f, m3, kl)
        self.assertTrue(r["gemessen"])
        self.assertEqual((r["klassen"], r["items_mit_klasse"]), (2, 300))
        z = r["je_klasse"]["metal"]
        cut = (2 * len(f)) // 3                                           # zeitliche Teilung wie trainieren3: Prüfen nur das jüngste Drittel
        self.assertEqual((z["lern"], z["pruef"]), (sum(1 for x in f[:cut] if x[1] < 1100), sum(1 for x in f[cut:] if x[1] < 1100)))
        self.assertGreaterEqual(z["lern"], hist_train.GRUPPE_LERN)
        self.assertGreaterEqual(z["pruef"], hist_train.GRUPPE_PRUEF)
        self.assertEqual(z["w"], [0.0, 1.0, 0.0])                       # metal lernt m24
        self.assertTrue(z["genutzt"])
        self.assertLess(z["pruef_w"]["median"], z["pruef_bisher"]["median"])

    def test_ohne_klassen_nichts_gemessen(self):
        import hist_train
        f = self.faelle(3000)
        r = hist_train.klassen_messen(f, hist_train.trainieren3(f), {})
        self.assertEqual(r, {"klassen": 0, "items_mit_klasse": 0, "gemessen": False})

    def test_unter_mindestfaellen_nicht_genutzt(self):
        import hist_train
        f = self.faelle()
        m3 = hist_train.trainieren3(f)
        r = hist_train.klassen_messen(f, m3, {1000: "de"})                # nur 1 Item -> 30 Fälle
        z = r["je_klasse"]["de"]
        self.assertFalse(z["genutzt"])
        self.assertIn("zu wenige Fälle", z["grund"])

    def test_klasse_ohne_vorteil_nicht_genutzt(self):
        import hist_train
        f = [x for x in self.faelle() if x[1] >= 1100]                    # nur herb (folgt m7 wie das allgemeine Modell)
        m3 = hist_train.trainieren3(f)
        r = hist_train.klassen_messen(f, m3, {i: "herb" for i in range(1100, 1300)})
        self.assertFalse(r["je_klasse"]["herb"]["genutzt"])
