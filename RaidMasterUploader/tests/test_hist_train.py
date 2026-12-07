"""GEHIRN-HIST-TRAIN1 (Auflagen Supervisor 05.12. 21:55): Fall nie mit Daten > t; Quellen nie gemischt; Tor je Quelle; Gruppe unter Mindestfällen ->
allgemein; Stabilität (Wechsel); Gehirn nutzt Modell 3 nur geprüft."""
from __future__ import annotations

import gzip
import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import gehirn  # noqa: E402
import hist_train  # noqa: E402
import training  # noqa: E402
import verlauf  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402

H = 3600
T = T0 - T0 % H


def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(t))


def reihe(werte, start=T, menge=60):
    return [(start + k * H, v, menge) for k, v in enumerate(werte)]


def fall(t, mb, m24, m7, z, menge=60, iid=1):
    """Fall-Tupel wie faelle_aus_reihe: (t, iid, mb, m24, m7, menge, z24, z48, z72, rausch)."""
    return (t, iid, mb, m24, m7, menge, z, None, None, None)


class FaelleAusReihe(unittest.TestCase):
    def test_nie_daten_nach_t(self):
        werte = [1000] * 40 + [99999] * 30                                              # ab Stunde 40 ein riesiger Sprung
        fs = {f[0]: f for f in hist_train.faelle_aus_reihe(7, reihe(werte))}
        f = fs[T + 39 * H]                                                             # letzter Punkt VOR dem Sprung
        self.assertEqual((f[2], f[3], f[4]), (1000, 1000, 1000))                       # m24/m7 nur ≤ t – der Sprung (> t) ist nicht drin
        self.assertEqual(f[6], 99999)                                                  # Ziel +24 Std. darf (und muss) danach liegen
        self.assertEqual(min(fs), T + 24 * H)                                          # Fenster gefüllt erst ab 24 Std.
        self.assertEqual(max(fs), T + 46 * H)                                          # Ziel T+70h -> letzter Punkt T+69h liegt ± 1 Std. daneben

    def test_m7_und_rauschboden(self):
        werte = list(range(100, 100 + 200))                                            # 200 Stunden steigend
        fs = {f[0]: f for f in hist_train.faelle_aus_reihe(7, reihe(werte))}
        f = fs[T + 175 * H]
        self.assertEqual(f[4], gehirn._median(list(range(100 + 8, 100 + 176))))        # (t − 7 Tage, t] = Stunden 8…175 (168 Werte)
        self.assertEqual(f[3], gehirn._median(list(range(100 + 152, 100 + 176))))      # (t − 24 Std., t] = Stunden 152…175
        g = fs[T + 100 * H]
        self.assertEqual(g[9], gehirn._median([100 + 122, 100 + 123, 100 + 125, 100 + 126]))   # Nachbarn ± 2 Std. des Ziels, ohne Ziel (124)

    def test_antwort_lesen(self):
        obj = {"series": [{"t": iso(T + H), "min": 5, "quantity": 2}, {"t": iso(T), "min": 4, "quantity": None}, {"t": iso(T + 2 * H), "min": None}]}
        self.assertEqual(hist_train.reihe_aus_antwort(obj), [(T, 4, None), (T + H, 5, 2)])


class Lernen(unittest.TestCase):
    def faelle(self, wahr, n=3000, menge=60, mb=lambda i: 1000 + (i % 5) * 100, m24=1500, m7=lambda i: 2000 + (i % 3) * 10):
        out = []
        for i in range(n):
            b, w7 = mb(i), m7(i)
            z = {"min": b, "m24": m24, "m7": w7}[wahr]
            out.append(fall(T + i * 60, b, m24, w7, z, menge))
        return out

    def test_lernt_m7_und_tor(self):
        e = hist_train.trainieren3(self.faelle("m7"))
        self.assertEqual(e["w"], [0.0, 0.0, 1.0])
        self.assertTrue(e["besser"])
        self.assertEqual(e["pruef_w"]["median"], 0.0)
        self.assertEqual(e["pruef_w"]["le5"], 1.0)

    def test_tor_nicht_besser(self):
        # Wahrheit = genau die Startformel 0,1·min + 0,9·m24 -> gelernt kann höchstens gleich gut sein -> NICHT "besser" (strenges Tor)
        fs = [fall(T + i * 60, 1000 + (i % 5) * 100, 1500, 1500, 0.1 * (1000 + (i % 5) * 100) + 0.9 * 1500) for i in range(3000)]
        e = hist_train.trainieren3(fs)
        self.assertEqual((e["pruef_start"]["median"], e["pruef_w"]["median"]), (0.0, 0.0))
        self.assertFalse(e["besser"])

    def test_gruppe_unter_mindestfaellen_allgemein(self):
        fs = self.faelle("m7", n=3000) + [fall(T + 10**6 + i, 50_000, 60_000, 70_000, 50_000, 2) for i in range(300)]   # 1g–10g|duenn: nur 300
        fs.sort()
        e = hist_train.trainieren3(fs)
        g = e["gruppen"]["1g-10g|duenn"]
        self.assertFalse(g["genutzt"])
        self.assertIn("zu wenige Fälle", g["grund"])
        self.assertNotIn("w", g)

    def test_gruppe_eigene_gewichte_nur_wenn_besser(self):
        a = [fall(T + i * 60, 1000 + (i % 5) * 100, 1500, 2000, 2000, 60) for i in range(3000)]           # 1s-1g|dicht: Wahrheit m7
        b = [fall(T + i * 60 + 30, 1000 + (i % 5) * 100, 1500, 2000, 1000 + (i % 5) * 100, 10) for i in range(3000)]   # 1s-1g|mittel: Wahrheit min
        e = hist_train.trainieren3(sorted(a + b))
        self.assertTrue(e["gruppen"]["1s-1g|dicht"]["genutzt"] or e["gruppen"]["1s-1g|mittel"]["genutzt"])
        self.assertEqual(e["gruppen"]["1s-1g|mittel"]["w"], [1.0, 0.0, 0.0])
        self.assertEqual(e["gruppen"]["1s-1g|dicht"]["w"], [0.0, 0.0, 1.0])

    def test_wechsel(self):
        alt = {"w": [0.1, 0.9, 0.0], "gruppen": {"x": {"w": [1, 0, 0], "genutzt": True}, "y": {"genutzt": False}}}
        neu = {"w": [0.1, 0.9, 0.0], "gruppen": {"x": {"w": [0, 0, 1], "genutzt": True}, "y": {"w": [1, 0, 0], "genutzt": True}}}
        self.assertEqual(hist_train.wechsel(alt, neu), ["x [1, 0, 0] -> [0, 0, 1]", "y allgemein -> [1, 0, 0]"])
        self.assertEqual(hist_train.wechsel(None, neu), [])


class QuellenUndTor(unittest.TestCase):
    """Quellen nie gemischt: gelernt auf der Geschichte, geprüft auf dem Verlauf mit dessen Merkmalen und Zielen; Verlauf entscheidet."""

    def verlauf_faelle(self, wahr_min: bool, n=3000):
        out = []
        for i in range(n):
            mb = 1000 + (i % 5) * 100
            out.append({"t": T + i * 60, "mb": mb, "m24": 1500, "m7": 2000, "menge": 60, "z": {24: mb if wahr_min else 2000}})
        return out

    def test_verlauf_widerspricht(self):
        w = (0.0, 0.0, 1.0)
        v = hist_train.pruef_verlauf(self.verlauf_faelle(wahr_min=True), w, {})
        self.assertTrue(v["zaehlt"])
        self.assertFalse(v["besser"])                                                  # im Verlauf ist min die Wahrheit -> m7-Modell schlechter
        v = hist_train.pruef_verlauf(self.verlauf_faelle(wahr_min=False), w, {})
        self.assertTrue(v["besser"])

    def test_verlauf_zu_wenige_zaehlt_nicht(self):
        v = hist_train.pruef_verlauf(self.verlauf_faelle(True, n=900), (0.0, 0.0, 1.0), {})
        self.assertEqual((v["zaehlt"], v["besser"]), (False, None))


class ImJob(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.logs: list[str] = []
        self.lern_schritt = training.LERN_SCHRITT
        training.LERN_SCHRITT = 1                                                       # kleine Testdaten: nicht ausdünnen (eigener Test: test_train_speicher)

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        training.LERN_SCHRITT = self.lern_schritt

    def historie(self, wert):
        """30 Items × 170 Stunden; min springt im 3-Std.-Takt, m7 bleibt stabil – Wahrheit nach wert()."""
        block = {}
        for iid in range(1, 31):
            ser = [{"t": iso(T - 170 * H + k * H), "min": wert(k), "quantity": 60} for k in range(170)]
            block[str(iid)] = {"7d": {"series": ser, "range": "7d"}}
        e = {"index.json": self.api.blob(b"{}"), "h/0000.json.gz": self.api.blob(gzip.compress(json.dumps(block).encode()))}
        self.gh.refs[hist_train.ZWEIG_HIST] = self.api.commit("H", self.api.make_tree(e))

    def verlauf(self, stunden=60):
        e = {}
        for k in range(stunden):
            items = {i: (1000, 900 + (k % 3) * 100, 60, 1000, 1000, 500, 2000, 10) for i in range(1, 31)}
            e[verlauf.pfad(T - stunden * H + k * H)] = self.api.blob(verlauf.stunden_datei(T - stunden * H + k * H, items, "zentral"))
        self.gh.refs[verlauf.BRANCH] = self.api.commit("V", self.api.make_tree(e))

    def test_lauf_mit_geschichte(self):
        self.historie(lambda k: 900 + (k % 3) * 100)                                   # Wahrheit = min (gleicher Takt in 24 Std.)
        self.verlauf()
        r = training.Training(self.api, clock=lambda: float(T + 600), log=self.logs.append).lauf()
        c = self.gh.commits[self.gh.refs[training.ZWEIG]]
        d = json.loads(self.gh.blobs[self.gh.trees[c["tree"]][training.DATEI]])
        m3 = d["modell3"]
        self.assertEqual((m3["items"], m3["bloecke"]), (30, 1))
        self.assertEqual(m3["w"], [1.0, 0.0, 0.0])
        self.assertTrue(m3["besser"])
        self.assertFalse(m3["verlauf"]["zaehlt"])                                      # Verlauf hier < 1000 Prüffälle
        self.assertTrue(m3["uebernommen"])
        self.assertEqual(len(m3["m7"]), 30)
        self.assertEqual(r, "uebernommen")
        self.assertIn("Training Geschichte: 30 Items", "\n".join(self.logs))
        par, von = gehirn.training_werte(self.api, T + 700, self.logs.append)
        self.assertEqual((par["w"], len(par["m7"]), par["m7"][1]), ([1.0, 0.0, 0.0], 30, 1000))
        self.assertIn("Modell 3", von)
        self.assertIn("(feste Menge)", von)                                             # LERNSTRATEGIE E: Einstellung im Betrieb aus der festen Menge
        self.assertEqual(par["w"], m3["betrieb"]["w"])
        self.assertNotIn("m7", gehirn.b3_kurz(par))
        self.assertEqual(gehirn.b3_kurz(par)["m7_items"], 30)

    def test_verlauf_entscheidet(self):
        """Geschichte: Wahrheit = 7-Tage-Mitte (Spitze alle 5 Std., Ziel +24 Std. in anderer Phase) -> Modell 3 lernt m7, dort besser.
        Verlauf (genug Fälle): Wahrheit = minBuyout (3-Std.-Takt, +24 Std. gleiche Phase) -> Modell 3 dort schlechter -> NICHT übernommen."""
        self.historie(lambda k: 5000 if k % 5 == 4 else 1000 + (k * 37) % 50)          # leichtes Rauschen: Medianfehler nicht 0
        e = {}
        for k in range(130):
            items = {i: (1000, 900 + (k % 3) * 100, 60, 1000, 1000, 500, 2000, 10) for i in range(1, 201)}
            e[verlauf.pfad(T - 130 * H + k * H)] = self.api.blob(verlauf.stunden_datei(T - 130 * H + k * H, items, "zentral"))
        self.gh.refs[verlauf.BRANCH] = self.api.commit("V", self.api.make_tree(e))
        training.Training(self.api, clock=lambda: float(T + 600), log=self.logs.append).lauf()
        c = self.gh.commits[self.gh.refs[training.ZWEIG]]
        m3 = json.loads(self.gh.blobs[self.gh.trees[c["tree"]][training.DATEI]])["modell3"]
        self.assertTrue(m3["besser"])                                                  # auf der Geschichte besser …
        self.assertTrue(m3["verlauf"]["zaehlt"])
        self.assertFalse(m3["verlauf"]["besser"])                                      # … im Verlauf nicht
        self.assertFalse(m3["uebernommen"])                                            # Verlauf entscheidet
        self.assertIn("Verlauf NICHT besser -> Betrieb bleibt", m3["grund"])          # seit LERNSTRATEGIE E: Veto des Verlaufs auf die feste Menge
        self.assertEqual(m3["betrieb"]["von"], "Startwerte 3b")
        self.assertNotIn("m7", m3)
        par, _von = gehirn.training_werte(self.api, T + 700, self.logs.append)
        self.assertNotIn("w", par)

    def test_ohne_geschichte(self):
        self.verlauf()
        training.Training(self.api, clock=lambda: float(T + 600), log=self.logs.append).lauf()
        c = self.gh.commits[self.gh.refs[training.ZWEIG]]
        m3 = json.loads(self.gh.blobs[self.gh.trees[c["tree"]][training.DATEI]])["modell3"]
        self.assertEqual((m3["items"], m3["uebernommen"]), (0, False))
        self.assertNotIn("m7", m3)


class ImGehirn(unittest.TestCase):
    def test_ahl_3b_mit_modell3_und_gruppe(self):
        par = dict(gehirn.B3_START, w=[0.0, 0.0, 1.0], gruppen={"1s-1g|duenn": [1.0, 0.0, 0.0]}, m7={7: 3000})
        t = (0, 1000, 60, 0, 0, None, None, 0)                                         # 1s-1g|dicht -> allgemein: m7 = 3000
        self.assertEqual(gehirn.ahl_3b(t, set(), 7, 2000, par), 3000)
        t = (0, 1000, 2, 0, 0, None, None, 0)                                          # 1s-1g|duenn -> eigene Gruppe: nur min
        self.assertEqual(gehirn.ahl_3b(t, set(), 7, 2000, par), 1000)
        self.assertEqual(gehirn.ahl_3b((0, 1000, 60, 0, 0, None, None, 0), set(), 8, 2000, par), 2000)   # ohne m7: m24 statt m7
        self.assertEqual(gehirn.ahl_3b((0, 50, 60, 0, 0, None, None, 0), set(), 7, 2000, par), 50)       # unter 1s: nur min
        t = (0, 1000, 60, 0, 0, 1000, 2000, 0)
        self.assertEqual(gehirn.ahl_3b(t, set(), 7, 2000, par), 2500)                  # Klemme hoch30 × 1,25 gilt weiter

    def test_training_werte_modell3_ungueltig(self):
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        try:
            api = daten.GitHubAPI(gh.repo, TOKEN)
            gh.refs["main"] = "0" * 40
            logs = []
            for w in ([0.5, 0.6, 0.0], [1.0, 0.0], [-0.1, 1.1, 0.0]):
                d = {"format": 1, "gerechnet": T, "uebernommen": False, "modell3": {"uebernommen": True, "w": w, "gruppen": {}, "m7": {"1": 5}}}
                gh.refs[training.ZWEIG] = api.commit("T", api.make_tree({training.DATEI: api.blob(json.dumps(d).encode())}))
                par, von = gehirn.training_werte(api, T + 60, logs.append)
                self.assertNotIn("w", par, w)
                self.assertTrue(von.startswith("Startwerte"), von)
            self.assertIn("Gehirn: Modell-3-Werte ungültig – ohne Modell 3.", logs)
        finally:
            daten.urllib.request.urlopen = orig


if __name__ == "__main__":
    unittest.main()
