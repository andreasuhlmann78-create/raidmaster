"""GEHIRN-LERNSTRATEGIE1 A (feste Prüfmenge, alle Items, je Lage, getrennter Wahl-Teil), E (Übernahme-Regel mit Rückweg), F (Allianz nur gemessen),
Gehirn: Einstellung im Betrieb inkl. Gewichte je Lage nach Dichte."""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gehirn  # noqa: E402
import hist_fest as hf  # noqa: E402
import hist_train as ht  # noqa: E402

H = 3600
PM = {"version": 7, "von": 1_000_000, "bis": 1_000_000 + 48 * H}


def f(t, iid, mb=1000, m24=1000, m7=1000, z=1000, d=12, menge=10):
    return (t, iid, mb, m24, m7, menge, z, None, None, None, d)


def kz(med, n=1000, lagen=None, klassen=None):
    lg = {k: {"n": 0, "median": None} for k in ("dicht", "mittel", "duenn")}
    lg.update(lagen or {})
    return {"gesamt": {"n": n, "median": med}, "lage": lg, "klasse": klassen or {}}


class Teile(unittest.TestCase):
    def test_fenster_puffer_wahl(self):
        v, b = PM["von"], PM["bis"]
        fs = [f(v, 1), f(b - 1, 2), f(b - 1, 3, z=None),                       # Prüf (ohne Ziel zählt nicht)
              f(v - 25 * H - 1, 4), f(v - 25 * H, 6),                          # Ziel + 1 Std. vor von -> Lern; genau 25 Std. -> weder noch
              f(b + H + 1, 7), f(b + H, 8),                                    # nach bis + 1 Std. -> Lern; genau -> weder noch
              f(v - 30 * H, 10)]                                               # Id % 5 == 0 -> Wahl
        lern, wahl, pruef = hf.teile(fs, PM)
        self.assertEqual(([x[1] for x in lern], [x[1] for x in wahl], [x[1] for x in pruef]), ([4, 7], [10], [1, 2]))

    def test_lage(self):
        self.assertEqual([hf.lage(f(0, 1, d=d)) for d in (1, 3, 4, 11, 12, 99)], ["duenn", "duenn", "mittel", "mittel", "dicht", "dicht"])
        self.assertEqual(hf.lage((0, 1, 1, 1, 1, 1, 1, None, None, None)), "dicht")   # alter Fall ohne Dichte = dicht (≥ 12 war Pflicht)


class RegelE(unittest.TestCase):
    def test_grenzen(self):
        self.assertTrue(hf.regel_e(kz(0.098), kz(0.100))[0])                          # genau 0,2 Punkte
        self.assertFalse(hf.regel_e(kz(0.0981), kz(0.100))[0])
        b = kz(0.100, klassen={"Waffe": {"n": 500, "median": 0.10}, "Stoff": {"n": 499, "median": 0.10}})
        ok = kz(0.090, klassen={"Waffe": {"n": 500, "median": 0.105}, "Stoff": {"n": 499, "median": 0.50}})
        self.assertTrue(hf.regel_e(ok, b)[0])                                          # +0,5 genau erlaubt; n 499 zählt nicht
        schlecht = kz(0.090, klassen={"Waffe": {"n": 500, "median": 0.1051}})
        r = hf.regel_e(schlecht, b)
        self.assertFalse(r[0])
        self.assertIn("Waffe 10.51 gegen 10.00 %", r[1])

    def test_lage_schlechter_blockt(self):
        b = kz(0.100, lagen={"mittel": {"n": 1108, "median": 0.2927}})
        k = kz(0.090, lagen={"mittel": {"n": 1108, "median": 0.3333}})
        r = hf.regel_e(k, b)
        self.assertEqual(r, (False, "Warengruppe/Lage > 0,5 Punkte schlechter: Lage mittel 33.33 gegen 29.27 %"))


class Lauf(unittest.TestCase):
    def faelle(self, z_lern=1100, z_pruef=1100):
        """Lern/Wahl: Wahrheit = m7 (1100), Prüf ebenso -> Kandidat w (0,0,1) bzw. m7-lastig gewinnt klar gegen Start (0,1/0,9/0)."""
        out = []
        for k in range(3000):
            t = PM["von"] - 40 * H - (k % 500) * 60
            out.append(f(t, k + 1, mb=1000, m24=1000, m7=1100, z=z_lern))
        for k in range(600):
            out.append(f(PM["von"] + k * 60, k + 1, mb=1000, m24=1000, m7=1100, z=z_pruef))
        return out

    def test_uebernimmt_und_merkt_zuletzt_gut(self):
        r = hf.lauf(self.faelle(), None, pm=PM)
        self.assertTrue(r["uebernommen"])
        self.assertEqual(r["betrieb"]["w"][2], 1.0)
        self.assertEqual(r["zuletzt_gut"]["von"], "Startwerte 3b")
        self.assertEqual(r["mess_kandidat"]["gesamt"]["median"], 0.0)
        self.assertEqual(r["mess_start"]["gesamt"]["median"], round(100 / 1100, 4))
        r2 = hf.lauf(self.faelle(), r, pm=PM)                                           # gleich gut -> bleibt (nicht 0,2 besser)
        self.assertFalse(r2["uebernommen"])
        self.assertEqual(r2["betrieb"], r["betrieb"])

    def test_rueckweg(self):
        schlecht = {"version": 7, "betrieb": {"w": [1.0, 0.0, 0.0], "gruppen": {}, "von": "x"}, "zuletzt_gut": {"w": [0.0, 0.0, 1.0], "gruppen": {}, "von": "y"}}
        r = hf.lauf(self.faelle(), schlecht, pm=PM)
        self.assertTrue(r["rueckweg"])
        self.assertEqual(r["betrieb"]["von"], "y")
        self.assertIn("Rückweg zur zuletzt guten Einstellung", hf.zeile(r))

    def test_neue_version_beginnt_bei_start(self):
        alt = {"version": 6, "betrieb": {"w": [1.0, 0.0, 0.0], "gruppen": {}, "von": "x"}}
        r = hf.lauf(self.faelle(), alt, pm=PM)
        self.assertEqual(r["mess_betrieb"], r["mess_start"])

    def test_allianz_nur_gemessen(self):
        al = [f(PM["von"] - 40 * H, 9000 + k, z=1000) for k in range(5000)] + [f(PM["von"] + H, 9999, z=1000)]
        r = hf.lauf(self.faelle(), None, allianz=al, pm=PM)
        r0 = hf.lauf(self.faelle(), None, pm=PM)
        self.assertEqual(r["allianz"]["lernfaelle"], 5000)                              # Fälle im/nach dem Fenster nie
        self.assertEqual(r["betrieb"], r0["betrieb"])                                   # übernimmt nie selbst

    def test_lagen_im_zweifel_startwerte(self):
        fs = self.faelle() + [f(PM["von"] - 40 * H, 50_000 + k, d=5) for k in range(10)]
        r = hf.lauf(fs, None, pm=PM)
        self.assertEqual(r["kandidat"]["lagen"], {"mittel": list(ht.W_START), "duenn": list(ht.W_START)})   # < 500 Wahl-Fälle

    def test_leer(self):
        r = hf.lauf([], None, pm=PM)
        self.assertEqual((r["uebernommen"], r["betrieb"]["von"]), (False, "Startwerte 3b"))


class Gehirn(unittest.TestCase):
    def test_lagen_nach_dichte(self):
        par = dict(gehirn.B3_START, w=[0.0, 0.0, 1.0], gruppen={}, m7={5: 3000}, lagen={"mittel": [1.0, 0.0, 0.0], "duenn": [0.0, 1.0, 0.0]},
                   klemme=None)
        t = (1, 1000, 10, None, None, None, None, 1)
        self.assertEqual(gehirn.ahl_3b(t, set(), 5, 2000, dict(par, dichte={5: 12})), 3000)   # dicht: allgemein (m7)
        self.assertEqual(gehirn.ahl_3b(t, set(), 5, 2000, dict(par, dichte={5: 11})), 1000)   # mittel: minBuyout
        self.assertEqual(gehirn.ahl_3b(t, set(), 5, 2000, dict(par, dichte={5: 3})), 2000)    # dünn: 24-Std.-Median
        self.assertEqual(gehirn.ahl_3b(t, set(), 5, 2000, par), 3000)                          # Dichte unbekannt: allgemein
        self.assertNotIn("dichte", gehirn.b3_kurz(dict(par, dichte={5: 3})))


if __name__ == "__main__":
    unittest.main()
