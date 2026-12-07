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
        self.assertEqual(r["kandidat"]["lagen"], {"mittel": [1.0, 0.0, 0.0], "duenn": list(ht.W_START)})   # < 500 Wahl-Fälle: belegte Vorgabe

    def test_lage_nur_minbuyout_als_kandidat(self):
        """Wahl-Teil ≥ 500: bei mittel ist minBuyout die Wahrheit -> der Kandidat (1/0/0) gewinnt auf dem Wahl-Teil."""
        mittel = [f(PM["von"] - 40 * H, 5 * k, mb=1000, m24=1500, m7=1600, z=1000, d=6) for k in range(600)]       # Id % 5 == 0 -> Wahl
        r = hf.lauf(self.faelle() + mittel, None, pm=PM)
        self.assertEqual(r["kandidat"]["lagen"]["mittel"], [1.0, 0.0, 0.0])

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


class Schwachstellen(unittest.TestCase):
    def test_tabelle_sortiert_min_n_und_eigene_w(self):
        par = {"w": [0.0, 0.0, 1.0], "gruppen": {}}
        pruef = ([f(PM["von"], 1, mb=1000, m7=1000, z=1000) for _ in range(250)]                 # Zelle 1s-1g|dicht: 0 %
                 + [f(PM["von"], 2, mb=150_000, m7=180_000, z=150_000) for _ in range(250)]         # >10g|dicht: 20 %
                 + [f(PM["von"], 3, mb=50, m7=60, z=50, d=5) for _ in range(199)])               # <1s|mittel: zu klein (199)
        lern = [f(0, 6, mb=150_000, m24=180_000, m7=180_000, z=150_000) for _ in range(1000)]       # dort ist minBuyout richtig
        wahl = [f(0, 5, mb=150_000, m24=180_000, m7=180_000, z=150_000) for _ in range(200)]
        z = hf.schwachstellen(lern, wahl, pruef, par, {1: "Stoff", 2: "Waffe"})
        self.assertEqual([x["zelle"] for x in z], [["Waffe", ">10g", "dicht"], ["Stoff", "1s-1g", "dicht"]])
        self.assertEqual((z[0]["n"], z[0]["median"], z[0]["le10"]), (250, 0.2, 0.0))
        self.assertEqual(z[0]["eigene_w"], None)                                                  # Zelle mit Klasse "Waffe": Lern/Wahl ohne Klasse
        z2 = hf.schwachstellen(lern, wahl, pruef, par, None)
        self.assertEqual(z2[0]["zelle"], ["–", ">10g", "dicht"])
        self.assertEqual((z2[0]["eigene_w"], z2[0]["eigene_median"]), ([1.0, 0.0, 0.0], 0.0))     # eigene w auf dem Wahl-Teil besser -> gemessen
        self.assertEqual(z2[1]["grund"], "zu wenige Fälle (Lern 0 < 1000 oder Wahl 0 < 200)")
        lern2 = lern + [f(0, 7, mb=1000, m24=900, m7=1000, z=1000) for _ in range(1000)]           # 1s-1g: Betrieb (m7) schon exakt
        wahl2 = wahl + [f(0, 10, mb=1000, m24=900, m7=1000, z=1000) for _ in range(200)]
        z3 = hf.schwachstellen(lern2, wahl2, pruef, par, None)
        self.assertEqual((z3[1]["eigene_w"], z3[1]["grund"]), (None, "eigene Gewichte auf dem Wahl-Teil nicht besser"))
        self.assertIn("–|>10g|dicht: 250, 20.0 / ", hf.schwach_zeile(z2))
        self.assertEqual(hf.schwach_zeile([]), "Training Schwachstellen: keine Zelle mit genug Fällen.")

    def test_top_10(self):
        par = {"w": [0.0, 0.0, 1.0], "gruppen": {}}
        pruef = [f(PM["von"], k, mb=1000 * (k + 1), m7=1000 * (k + 1), z=1000 * (k + 1)) for k in range(5) for _ in range(200)]
        kl = {k: f"K{k:02d}" for k in range(5)}
        self.assertEqual(len(hf.schwachstellen([], [], pruef, par, kl, top=3)), 3)


class RegelEGruppen(unittest.TestCase):
    """AUFTRAG REGEL-E-GRUPPEN: kleine Warengruppen behalten Startwerte; grosse nehmen Startwerte/nur minBuyout nur, wenn ausserhalb der festen Menge besser."""

    def setUp(self):
        self.alt = hf.KLASSE_KLEIN
        hf.KLASSE_KLEIN = 300

    def tearDown(self):
        hf.KLASSE_KLEIN = self.alt

    def test_klein_gross_besser_schlechter(self):
        lern = ([f(0, k, mb=1000, m24=1000, m7=1100, z=1100) for k in range(1, 2000)]          # allgemein: m7 ist die Wahrheit -> Kandidat m7-lastig
                + [f(0, 9001, mb=1000, m24=1000, m7=1100, z=1000) for _ in range(299)]       # "klein": 299 Fälle -> Startwerte
                + [f(0, 9002, mb=1000, m24=1200, m7=1300, z=1000) for _ in range(400)]       # "mb": minBuyout ist die Wahrheit -> nur minBuyout
                + [f(0, 9003, mb=1000, m24=1000, m7=1100, z=1100) for _ in range(400)])      # "gut": Kandidat schon richtig -> nichts
        kl = {9001: "klein", 9002: "mb", 9003: "gut"}
        k = hf.kandidat(lern, [], kl)
        self.assertEqual(k["klassen"], {"klein": list(ht.W_START), "mb": [1.0, 0.0, 0.0]})

    def test_kleine_gruppe_behaelt_startwerte_auch_wenn_minbuyout_besser_aussieht(self):
        """AUFLAGE 4336e829: auf den wenigen Fällen der kleinen Gruppe ist "nur minBuyout" klar besser – trotzdem Startwerte (kein belegter Vorteil)."""
        lern = ([f(0, k, mb=1000, m24=1000, m7=1100, z=1100) for k in range(1, 2000)]
                + [f(0, 9001, mb=1000, m24=1200, m7=1300, z=1000) for _ in range(299)])      # klein (299 < 300): minBuyout wäre exakt
        k = hf.kandidat(lern, [], {9001: "klein"})
        self.assertEqual(k["klassen"], {"klein": list(ht.W_START)})
        lern_gross = lern + [f(0, 9001, mb=1000, m24=1200, m7=1300, z=1000)]               # 300 Fälle = nicht mehr klein -> nur minBuyout gewählt
        self.assertEqual(hf.kandidat(lern_gross, [], {9001: "klein"})["klassen"], {"klein": [1.0, 0.0, 0.0]})

    def test_vorrang_lage_vor_klasse_vor_gruppe(self):
        par = {"w": [0.0, 0.0, 1.0], "gruppen": {ht.gruppe(1000, 10): [0.0, 1.0, 0.0]}, "lagen": {"mittel": [1.0, 0.0, 0.0]},
               "klassen": {"X": [0.5, 0.5, 0.0]}}
        kl = {1: "X"}
        self.assertEqual(hf.param_vorhersage(f(0, 1, mb=1000, m24=2000, m7=3000, d=12), par, kl), 1500)    # Klasse
        self.assertEqual(hf.param_vorhersage(f(0, 1, mb=1000, m24=2000, m7=3000, d=5), par, kl), 1000)     # Lage geht vor
        self.assertEqual(hf.param_vorhersage(f(0, 2, mb=1000, m24=2000, m7=3000, d=12), par, kl), 2000)    # ohne Klasse: Gruppe
        self.assertEqual(hf.param_vorhersage(f(0, 1, mb=1000, m24=2000, m7=3000, d=12), par), 2000)        # ohne kl: Gruppe

    def test_e_greift_nicht_mehr_wegen_kleiner_gruppe(self):
        """Vorher: Kandidat schlechter in Warengruppe "de" -> Betrieb bleibt. Mit Startwerten für die kleine Gruppe -> übernommen."""
        lern = [f(PM["von"] - 40 * H - (k % 500) * 60, k + 1, m7=1100, z=1100) for k in range(3000)]
        de = [f(PM["von"] - 40 * H, 5001 + k, m24=1000, m7=1300, z=1000) for k in range(50)]     # klein, dort ist Start (m24) richtig
        pruef = ([f(PM["von"] + k * 60, k + 1, m7=1100, z=1100) for k in range(600)]
                 + [f(PM["von"] + k * 60, 5001 + k % 50, m24=1000, m7=1300, z=1000) for k in range(600)])
        kl = {5001 + k: "de" for k in range(50)}
        r = hf.lauf(lern + de + pruef, None, kl, pm=PM)
        self.assertTrue(r["uebernommen"], r["grund"])
        self.assertEqual(r["kandidat"]["klassen"]["de"], list(ht.W_START))
        self.assertIn("Warengruppen eigen: de [0.1, 0.9, 0.0]", hf.zeile(r))


class GehirnKlassen(unittest.TestCase):
    def test_ahl_3b_klasse(self):
        par = dict(gehirn.B3_START, w=[0.0, 0.0, 1.0], gruppen={}, m7={5: 3000, 6: 3000}, klassen={"de": [0.0, 1.0, 0.0]}, klasse_je_item={5: "de"},
                   klemme=None)
        t = (1, 1000, 10, None, None, None, None, 1)
        self.assertEqual(gehirn.ahl_3b(t, set(), 5, 2000, par), 2000)                    # Warengruppe de: 24-Std.-Median
        self.assertEqual(gehirn.ahl_3b(t, set(), 6, 2000, par), 3000)                    # andere: allgemein
        self.assertEqual(gehirn.ahl_3b(t, set(), 5, 2000, dict(par, lagen={"mittel": [1.0, 0.0, 0.0]}, dichte={5: 5})), 1000)   # Lage vor Klasse
        self.assertNotIn("klasse_je_item", gehirn.b3_kurz(par))

    def test_training_werte_liest_klassen(self):
        import json
        import daten
        from test_daten import TOKEN, FakeGitHub
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        self.addCleanup(setattr, daten.urllib.request, "urlopen", orig)
        api = daten.GitHubAPI(gh.repo, TOKEN)
        gh.refs["main"] = "0" * 40
        d = {"format": 1, "gerechnet": 1000, "uebernommen": False,
             "modell3": {"uebernommen": True, "m7": {"5": 3000}, "betrieb": {"w": [0.1, 0.0, 0.9], "gruppen": {}, "lagen": {}, "klassen": {"de": [0.1, 0.9, 0.0]}},
                         "klasse_je_item": {"5": "de", "7": "andere"}}}
        gh.refs[gehirn.TRAINING_ZWEIG] = api.commit("t", api.make_tree({gehirn.TRAINING_DATEI: api.blob(json.dumps(d).encode())}))
        par, von = gehirn.training_werte(api, 1000 + 60)
        self.assertEqual((par["klassen"], par["klasse_je_item"]), ({"de": [0.1, 0.9, 0.0]}, {5: "de"}))
        d["modell3"]["betrieb"]["klassen"] = {"de": [0.5, 0.9, 0.0]}                         # Summe ≠ 1 -> ungültig, ohne Modell 3
        gh.refs[gehirn.TRAINING_ZWEIG] = api.commit("t", api.make_tree({gehirn.TRAINING_DATEI: api.blob(json.dumps(d).encode())}))
        par, von = gehirn.training_werte(api, 1000 + 60, log=lambda *_: None)
        self.assertNotIn("w", par)
