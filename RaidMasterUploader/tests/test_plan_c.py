"""PLAN-C1 (Entscheid Nutzer 19.12. 11:53): rollende Prüfmenge, "m7-Mischung nur bei Sprung" je Band, Schutz bleibt bis beide Mengen besser, Gehirn liest "frei".
Testdaten erfunden (Fälle wie hist_train.faelle_aus_reihe: t, iid, mb, m24, m7, menge, z24, z48, z72, rausch, dichte)."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gehirn  # noqa: E402
import hist_fest as hf  # noqa: E402
import plan_c as pc  # noqa: E402

H = 3600
JETZT = 1797840000
PM = {"version": 9, "von": JETZT - 20 * 86400, "bis": JETZT - 19 * 86400}
ORIG = {"w": [0.2, 0.0, 0.8], "gruppen": {}, "lagen": {}, "klassen": {}}


def fall(t, iid, mb=50000, m7=None, z=None, menge=60, dichte=12):
    return (t, iid, mb, mb, m7, menge, z, None, None, 1.0, dichte)


def reihe(t0, n, sprung_hilft=True, iid0=1):
    """Hälfte Sprung (m7 40 % höher, Preis geht wirklich dorthin, wenn sprung_hilft), Hälfte ruhig (m7 2 % höher, Preis bleibt)."""
    out = []
    for k in range(n):
        iid = iid0 + k
        if k % 2 == 0:
            out.append(fall(t0 + (k % 20) * H, iid, m7=70000, z=70000 if sprung_hilft else 50000))
        else:
            out.append(fall(t0 + (k % 20) * H, iid, m7=51000, z=50000))
    return out


class Mengen(unittest.TestCase):
    def test_fenster_gereift_zwei_tage(self):
        von, bis = pc.fenster(JETZT)
        self.assertEqual((bis, bis - von), (JETZT - 25 * H, 48 * H))

    def test_rollend_nie_gelernt(self):
        rv, rb = pc.fenster(JETZT)
        fs = [fall(rv + H, 5, z=1), fall(rv - 2 * H, 10, z=1), fall(rv - 30 * H, 15, z=1), fall(PM["von"] + H, 20, z=1), fall(PM["von"] - 30 * H, 25, z=1),
              fall(rv + H, 30, z=None)]
        lern, wahl, v1, ro = pc.teile(fs, PM, (rv, rb))
        self.assertEqual([f[1] for f in ro], [5])                                       # ungereift (z None) nicht geprüft
        self.assertEqual([f[1] for f in v1], [20])
        self.assertEqual(sorted(f[1] for f in lern + wahl), [15, 25])                   # 10 reicht mit Ziel ins Fenster -> nie gelernt
        l2, w2, p2 = hf.teile(fs, PM, (rv, rb))                                         # dieselbe Regel in der festen Menge (Betriebs-Kandidat)
        self.assertEqual(sorted(f[1] for f in l2 + w2), [15, 25])
        l3, w3, _ = hf.teile(fs, PM)                                                    # ohne rf wie bisher
        self.assertIn(5, [f[1] for f in l3 + w3])


class Regel(unittest.TestCase):
    def test_nur_bei_sprung_gelernt(self):
        schutz = pc.geschuetzt(ORIG)
        self.assertEqual(schutz["w"], [1.0, 0.0, 0.0])
        sprung, ruhig = fall(0, 1, m7=70000), fall(0, 2, m7=51000)
        self.assertEqual(pc.vorhersage(sprung, schutz, ORIG, 0.2), 0.2 * 50000 + 0.8 * 70000)
        self.assertEqual(pc.vorhersage(ruhig, schutz, ORIG, 0.2), 50000)
        self.assertEqual(pc.vorhersage(sprung, schutz, ORIG, None), 50000)              # ohne g: heute
        self.assertEqual(pc.vorhersage(fall(0, 3, m7=None), schutz, ORIG, 0.2), 50000)   # ohne m7: heute


class Lauf(unittest.TestCase):
    def daten(self, hilft_v1=True, hilft_ro=True):
        rv, _rb = pc.fenster(JETZT)
        return (reihe(PM["von"] - 10 * 86400, 2000, True, 1) + reihe(PM["von"] + H, 600, hilft_v1, 10000) + reihe(rv + H, 600, hilft_ro, 20000))

    def test_besser_auf_beiden_frei(self):
        r = pc.lauf(self.daten(), ORIG, None, JETZT, PM)
        z = r["baender"]["1g-10g"]
        self.assertIsNotNone(z["g"])
        self.assertLess(z["g"], 0.4)                                                    # Sprung 40 % erkannt, ruhig 2 % nicht
        self.assertTrue(z["v1"]["besser"] and z["rollend"]["besser"])
        self.assertEqual(r["frei"], {"1g-10g": z["g"]})
        self.assertEqual((r["rollend"]["n"], r["v1_n"]), (600, 600))
        self.assertIsNotNone(r["luecke"])
        self.assertIn("FREI", pc.zeile(r))

    def test_nur_eine_menge_besser_bleibt_geschuetzt(self):
        r = pc.lauf(self.daten(hilft_ro=False), ORIG, None, JETZT, PM)
        z = r["baender"]["1g-10g"]
        self.assertTrue(z["v1"]["besser"])
        self.assertFalse(z["rollend"]["besser"])
        self.assertEqual(r["frei"], {})
        self.assertIn("nichts frei, Schutz bleibt", pc.zeile(r))

    def test_guete_im_ergebnis_und_protokoll(self):
        # GEHIRN-DRIFT2: bei "frei" beide Kriterien im Ergebnis; Kandidat kauft die Sprünge (+16 500 Kupfer je Fall), heute keine Käufe
        r = pc.lauf(self.daten(), ORIG, None, JETZT, PM)
        z = r["baender"]["1g-10g"]
        self.assertTrue(z["regel_e"] and z["guete"]["ok"] and z["frei"])
        self.assertEqual(z["guete"]["heute"]["kaeufe"], 0)
        self.assertEqual(z["guete"]["kandidat"]["kaeufe"], 300)
        self.assertEqual(z["guete"]["kandidat"]["saldo"], 300 * 16500)
        self.assertIn("Güte rollend Saldo ohne Ausreisser", pc.zeile(r))

    def daten_verlust(self, anteil_schlecht):
        """Rollend: Sprünge teils echt (Preis geht auf m7), teils Falle (Preis fällt auf 40 000) – Fehler-Median besser, Käufe aber im Verlust."""
        rv, _rb = pc.fenster(JETZT)
        ro = []
        for k in range(600):
            iid = 20000 + k
            if k % 2:
                ro.append(fall(rv + H + (k % 20) * H, iid, m7=51000, z=50000))
            else:
                schlecht = (k // 2) % 10 < anteil_schlecht
                ro.append(fall(rv + H + (k % 20) * H, iid, m7=70000, z=40000 if schlecht else 70000))
        return reihe(PM["von"] - 10 * 86400, 2000, True, 1) + reihe(PM["von"] + H, 600, True, 10000) + ro

    def test_regel_e_ja_guete_nein_bleibt_geschuetzt(self):
        r = pc.lauf(self.daten_verlust(6), ORIG, None, JETZT, PM)              # 60 % Fallen: 120×16 500 − 180×12 000 < 0
        z = r["baender"]["1g-10g"]
        self.assertTrue(z["v1"]["besser"] and z["rollend"]["besser"])            # Vorhersage-Fehler besser auf beiden Mengen
        self.assertTrue(z["regel_e"])
        self.assertFalse(z["guete"]["ok"])
        self.assertEqual(z["guete"]["kandidat"]["saldo"], 120 * 16500 - 180 * 12000)
        self.assertEqual(z["guete"]["heute"]["saldo"], 0)
        self.assertFalse(z["frei"])
        self.assertEqual(r["frei"], {})
        self.assertIn("(Regel E ja, Güte nein)", pc.zeile(r))
        self.assertIn("nichts frei, Schutz bleibt", pc.zeile(r))

    def test_guete_genau_gleich_gilt_als_nicht_schlechter(self):
        heute = {"saldo_ohne_ausreisser": 5, "kaeufe": 0}
        import guete as gu
        alt = gu.kauf_kennzahlen
        try:
            gu.kauf_kennzahlen = lambda fs, fn, h=24: dict(heute)
            self.assertTrue(pc.guete_band([], {}, {}, 0.2, None)["ok"])
            self.assertFalse(pc.guete_band([], {}, {}, None, None)["ok"])                 # ohne g nie frei
        finally:
            gu.kauf_kennzahlen = alt

    def test_wenig_fallen_bleibt_frei(self):
        r = pc.lauf(self.daten_verlust(2), ORIG, None, JETZT, PM)              # 20 % Fallen: Saldo positiv -> frei
        self.assertTrue(r["baender"]["1g-10g"]["guete"]["ok"])
        self.assertIn("1g-10g", r["frei"])

    def test_ohne_m7_gewicht_nichts_zu_gewinnen(self):
        r = pc.lauf(self.daten(), {"w": [0.1, 0.9, 0.0], "gruppen": {}}, None, JETZT, PM)
        self.assertEqual(r["frei"], {})

    def test_zu_wenige_kein_g(self):
        r = pc.lauf(self.daten()[:100], ORIG, None, JETZT, PM)
        self.assertIsNone(r["baender"]["1g-10g"]["g"])
        self.assertEqual(r["frei"], {})

    def test_ahl_pruefstein_mitgefuehrt(self):
        gj = {"pruefstein_ahl": {"je_band": {"lagen": {"mit_e6": {"1g-10g": {"n": 5, "alt_median": 0.11, "neu_median": 0.12, "x": 1}}}}}}
        r = pc.lauf(self.daten(), ORIG, None, JETZT, PM, ahl=pc.ahl_je_band(gj))
        self.assertEqual(r["baender"]["1g-10g"]["ahl_pruefstein"], {"mit_e6": {"n": 5, "alt_median": 0.11, "neu_median": 0.12}})
        self.assertEqual(pc.ahl_je_band(None), {})


class ImGehirn(unittest.TestCase):
    def werte(self, plan, uebernommen=True):
        import daten
        from test_daten import TOKEN, FakeGitHub
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        try:
            api = daten.GitHubAPI(gh.repo, TOKEN)
            gh.refs["main"] = api.commit("m", api.make_tree({"x": api.blob(b"x")}))
            b = {"w": [0.2, 0.0, 0.8], "gruppen": {"1g-10g|dicht": [0.3, 0.0, 0.7]}, "lagen": {}, "klassen": {}, "von": "Training Version 1"}
            m3 = {"uebernommen": uebernommen, "w": [0.2, 0.0, 0.8], "gruppen": {}, "betrieb": b, "m7": {"7": 70000}, "m7_stand": JETZT, "plan_c": plan}
            d = {"format": 1, "gerechnet": JETZT, "uebernommen": False, "modell3": m3}
            gh.refs[gehirn.TRAINING_ZWEIG] = api.commit("T", api.make_tree({gehirn.TRAINING_DATEI: api.blob(json.dumps(d).encode())}))
            logs = []
            par, von = gehirn.training_werte(api, JETZT + 60, logs.append)
            return par, von, logs
        finally:
            daten.urllib.request.urlopen = orig

    def test_frei_nur_im_band_und_nur_bei_sprung(self):
        par, von, logs = self.werte({"frei": {"1g-10g": 0.2, "xx": 0.3, "<1s": 5}})
        self.assertEqual(par["sprung"], {"1g-10g": 0.2})                               # ungültige Bänder/g weg
        self.assertEqual(par["gruppen"]["1g-10g|dicht"], [1.0, 0.0, 0.0])               # Schutz bleibt in par
        self.assertEqual(par["sprung_w"]["gruppen"]["1g-10g|dicht"], [0.3, 0.0, 0.7])   # ungeschützt nur für den Sprung
        self.assertTrue(any("PLAN-C1 – Mischung bei Sprung FREI" in z for z in logs))
        self.assertIn("Sprung frei (1)", von)
        t = (0, 50000, 60, 0, 0, 1, 10 ** 9, 0)                                         # mb 50000, Menge 60, keine Klemme (tief 1, hoch gross)
        par["klemme"] = None
        par["m7"] = {7: 70000, 8: 51000}
        self.assertEqual(gehirn.ahl_3b(t, set(), 7, 50000, par), round(0.3 * 50000 + 0.7 * 70000))   # Sprung 40 % > 20 %
        self.assertEqual(gehirn.ahl_3b(t, set(), 8, 50000, par), 50000)                 # ruhig: Schutz
        par2 = dict(par, sprung={})
        self.assertEqual(gehirn.ahl_3b(t, set(), 7, 50000, par2), 50000)                # nicht frei: Schutz

    def test_ohne_uebernahme_oder_frei_wie_bisher(self):
        par, _v, logs = self.werte({"frei": {}})
        self.assertNotIn("sprung", par)
        par, _v, _l = self.werte({"frei": {"1g-10g": 0.2}}, uebernommen=False)
        self.assertNotIn("sprung", par)


if __name__ == "__main__":
    unittest.main()
