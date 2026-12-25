"""GEHIRN-KRAEUTER1 A: hist_train.treffer_betrieb misst mit GENAU den Gewichten des Betriebs (gehirn.modell3_par + gehirn.w_waehlen).
Gegenproben: Schutz, Warengruppe, Lage, Startwerte, Gleichheit mit gehirn.ahl_3b."""
from __future__ import annotations

import os
import random
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
import gehirn  # noqa: E402
import hist_train  # noqa: E402

HERB, ANDER = 785, 2589


def fall(t, iid, mb, m24, m7, menge, z, dichte):
    return (t, iid, mb, m24, m7, menge, z, None, None, None, dichte)


def m3(**k):
    d = {"uebernommen": True, "m7": {"1": 1}, "m7_stand": 1, "w": [0.2, 0.0, 0.8],
         "betrieb": {"w": [0.2, 0.0, 0.8], "gruppen": {}, "lagen": {"duenn": [0.4, 0.6, 0.0]}, "klassen": {"herb": [0.1, 0.9, 0.0]}},
         "klasse_je_item": {str(HERB): "herb"}}
    d.update(k)
    return d


class Betrieb(unittest.TestCase):
    def setUp(self):
        # 10 Fälle Lernen (ohne Bedeutung), 5 Prüfen (letztes Drittel): herb dicht, anderes Item dicht, anderes Item dünn
        self.f = [fall(i, ANDER, 1000, 1000, 1000, 10, 1000, 24) for i in range(10)] + [
            fall(10, HERB, 1000, 2000, 4000, 10, 1900, 24),     # herb: 0,1·1000 + 0,9·2000 = 1900 -> Treffer
            fall(11, ANDER, 1000, 2000, 4000, 10, 1000, 24),    # allgemein [0,2;0;0,8] mit m7 -> Schutz [1;0;0] = 1000 -> Treffer
            fall(12, ANDER, 1000, 2000, 4000, 10, 1600, 2),     # Lage dünn [0,4;0,6;0] = 1600 -> Treffer
            fall(13, HERB, 1000, 2000, 4000, 10, 1600, 2),      # Lage vor Warengruppe: 1600 (herb wäre 1900) -> Treffer
            fall(14, ANDER, 50, 2000, 4000, 10, 50, 24)]        # unter 1 Silber nur minBuyout -> Treffer
        self.kl = {HERB: "herb", ANDER: "misc"}

    def test_gewichte_wie_betrieb(self):
        r = hist_train.treffer_betrieb(self.f, m3(), self.kl)
        self.assertEqual(r["gesamt"], {"n": 5, "5": 1.0, "10": 1.0, "20": 1.0, "50": 1.0})
        self.assertEqual((r["je_klasse"]["herb"]["n"], r["je_klasse"]["misc"]["n"]), (2, 3))
        self.assertEqual((r["modell3"], r["klassen_im_betrieb"]), (True, ["herb"]))
        # Gegenprobe: ohne Schutz würde das allgemeine w mit 80 % m7 genommen (0,2·1000 + 0,8·4000 = 3400 -> kein Treffer)
        alt = gehirn.SCHUTZ_M7
        gehirn.SCHUTZ_M7 = False
        try:
            self.assertEqual(hist_train.treffer_betrieb(self.f, m3(), self.kl)["je_klasse"]["misc"]["10"], round(2 / 3, 4))
        finally:
            gehirn.SCHUTZ_M7 = alt

    def test_ohne_warengruppe_und_ohne_lage(self):
        d = m3(klasse_je_item={})
        self.assertEqual(hist_train.treffer_betrieb(self.f, d, self.kl)["je_klasse"]["herb"]["10"], 0.5)   # herb dicht -> Schutz [1;0;0] = 1000
        d = m3()
        d["betrieb"]["lagen"] = {}
        self.assertEqual(hist_train.treffer_betrieb(self.f, d, self.kl)["gesamt"]["10"], 0.6)         # ohne Lage: 2 dünne Fälle daneben

    def test_nicht_uebernommen_startwerte(self):
        r = hist_train.treffer_betrieb(self.f, m3(uebernommen=False), self.kl)
        self.assertFalse(r["modell3"])
        self.assertEqual(r["je_klasse"]["misc"]["n"], 3)
        self.assertEqual(r["je_klasse"]["misc"]["10"], round(1 / 3, 4))        # Start 0,1·1000 + 0,9·2000 = 1900: nur der Fall unter 1 Silber trifft

    def test_gleich_wie_gehirn_ahl_3b(self):
        random.seed(5)
        par = dict(gehirn.B3_START)
        gehirn.modell3_par(m3(), par, [], "", log=lambda x: None)
        par["klemme"] = None
        for _ in range(3000):
            iid = random.choice([HERB, ANDER])
            mb, m24, m7 = random.randint(50, 900000), random.randint(50, 900000), random.choice([None, random.randint(50, 900000)])
            menge, dichte = random.choice([None, 1, 5, 80]), random.choice([None, 1, 3, 4, 11, 12, 24])
            f = fall(100, iid, mb, m24, m7, menge, 1, dichte)
            par["m7"], par["dichte"] = ({iid: m7} if m7 else {}), ({iid: dichte} if dichte is not None else {})
            soll = gehirn.ahl_3b((None, mb, menge, None, None, None, None, None), set(), iid, m24, par)
            w = gehirn.w_waehlen(par, iid, mb, menge, dichte, m7)
            ist = mb if mb < gehirn.B3_UNTER else w[0] * mb + w[1] * m24 + w[2] * (m7 if m7 else m24)
            self.assertEqual(int(round(ist)), soll, f)

    def test_zeile_zeigt_betrieb(self):
        t = hist_train.treffer(self.f, m3(), self.kl)
        t["betrieb"] = hist_train.treffer_betrieb(self.f, m3(), self.kl)
        z = hist_train.treffer_zeile(t)
        self.assertIn(" -> Betrieb 100.0/100.0/100.0/100.0 %", z)
        self.assertIn("(±10 %, alt -> gelernt -> Betrieb): herb 2: ", z)
        self.assertIn(" -> 100.0 %", z)
        del t["betrieb"]
        self.assertNotIn("Betrieb", hist_train.treffer_zeile(t))               # ältere Ergebnisse ohne Betrieb: Zeile wie bisher


class Guete(Betrieb):
    def test_guete_messen(self):
        g = hist_train.guete_messen(self.f, m3(), self.kl)
        self.assertEqual((g["gemessen"], g["pruef"], sorted(g)), (True, 5, ["gemessen", "gesamt", "klasse", "lage", "pruef", "regel"]))
        a = g["gesamt"]["alle"]
        self.assertEqual(sorted(a), ["betrieb", "gelernt", "m7", "preis_bleibt"])
        self.assertEqual(a["betrieb"]["fehler"]["le10"], hist_train.treffer_betrieb(self.f, m3(), self.kl)["gesamt"]["10"])   # gleiche Vorhersage
        self.assertEqual(a["preis_bleibt"]["e24"]["kaeufe"], 0)
        self.assertEqual(sum(z["betrieb"]["fehler"]["n"] for z in g["klasse"].values()), a["betrieb"]["fehler"]["n"])
        self.assertEqual(sorted(g["lage"]), ["dicht", "duenn"])
        z = hist_train.guete_zeilen(g)
        self.assertTrue(z[0].startswith("Training Güte (Prüf-Drittel 5 Fälle; Kauf wenn 0,95 × Vorhersage ≥ 1,15 × minBuyout"))
        self.assertIn("betrieb: Median-Fehler 0.0 %", z[0])
        self.assertIn("| preis_bleibt: ", z[0])
        self.assertTrue(z[1].startswith("Training Güte je Warengruppe") and "herb " in z[1] and "misc " in z[1])
        self.assertEqual(len(hist_train.guete_zeilen({k: v for k, v in g.items() if k != "klasse"})), 1)

    def test_m7_grundlinie_und_gelernt(self):
        f = [fall(i, ANDER, 1000, 1000, 1000, 10, 1000, 24) for i in range(6)] + [fall(20 + i, ANDER, 1000, 2000, 1300, 10, 1300, 24) for i in range(3)]
        g = hist_train.guete_messen(f, m3(), self.kl)["gesamt"]["alle"]
        self.assertEqual(g["m7"]["fehler"]["median_abs"], 0.0)                     # Vorhersage = m7 = 1300 = Ziel
        self.assertEqual(g["m7"]["e24"]["kaeufe"], 3)                              # 0,95 × 1300 = 1235 ≥ 1150
        self.assertEqual(g["gelernt"]["fehler"]["median_abs"], round(abs(0.2 * 1000 + 0.8 * 1300 - 1300) / 1300, 4))


if __name__ == "__main__":
    unittest.main()
