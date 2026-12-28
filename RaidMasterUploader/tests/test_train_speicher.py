"""BEFUND TRAIN-SPEICHER (Supervisor 07.12. 12:51/13:24): Speicher-Spitze je Teil messen, Spitze senken (Allianz nicht mehr im Training, ausserhalb der
festen Menge jede 2. Stunde beim Lesen), sauber abbrechen statt "Killed" (Grenze = 50 % des freien Speichers, MemoryError -> Meldung, nichts gespeichert)."""
from __future__ import annotations

import os
import subprocess
import sys
import textwrap
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hist_fest  # noqa: E402
import hist_train  # noqa: E402
import test_hist_train as tht  # noqa: E402
import training  # noqa: E402
from test_hist_train import TOKEN  # noqa: E402

H = 3600


class Ausduennen(unittest.TestCase):
    setUp, tearDown, historie, verlauf = tht.ImJob.setUp, tht.ImJob.tearDown, tht.ImJob.historie, tht.ImJob.verlauf

    def faelle(self, schritt):
        gesehen = []
        orig = hist_fest.lauf
        hist_fest.lauf = lambda faelle, *a, **k: gesehen.append(list(faelle)) or orig(faelle, *a, **k)
        training.LERN_SCHRITT = schritt
        try:
            training.Training(self.api, clock=lambda: float(tht.T + 600), log=self.logs.append).lauf()
        finally:
            hist_fest.lauf = orig
        return gesehen[0]

    def test_feste_menge_voll_sonst_jede_zweite_stunde(self):
        self.historie(lambda k: 900 + (k % 3) * 100)
        self.verlauf()
        alle = self.faelle(1)
        duenn = self.faelle(2)
        von, bis = hist_fest.PRUEFMENGE["von"], hist_fest.PRUEFMENGE["bis"]
        ab = int(tht.T + 600) - training.LERN_TAGE * 86400
        import plan_c
        r_von, r_bis = plan_c.fenster(tht.T + 600)                                      # PLAN-C1 (a): rollende Menge vollständig wie V1
        erwartet = [f for f in alle if von <= f[0] < bis or r_von <= f[0] < r_bis or (f[0] >= ab and (f[0] // H) % 2 == 0)]
        self.assertEqual(duenn, erwartet)
        self.assertEqual(len([f for f in duenn if von <= f[0] < bis]), len([f for f in alle if von <= f[0] < bis]))   # feste Menge vollständig
        self.assertLess(len(duenn), len(alle))

    def test_allianz_nicht_mehr_gelesen(self):
        self.historie(lambda k: 900 + (k % 3) * 100)
        self.verlauf()
        zweige = []
        orig = hist_train.lies_historie
        hist_train.lies_historie = lambda api, log=print, min_werte=None, zweig=None, behalten=None: (
            zweige.append(zweig) or orig(api, log, min_werte, zweig, behalten))
        try:
            training.Training(self.api, clock=lambda: float(tht.T + 600), log=self.logs.append).lauf()
        finally:
            hist_train.lies_historie = orig
        self.assertEqual(zweige, [None])                                                # nur die Horde-Geschichte
        self.assertTrue(self.logs[-1].startswith("Training Speicher-Spitze (MB, bis Ende des Teils)"))


class LernTage(unittest.TestCase):
    setUp, tearDown, historie, verlauf = tht.ImJob.setUp, tht.ImJob.tearDown, tht.ImJob.historie, tht.ImJob.verlauf
    faelle = Ausduennen.faelle

    def test_nur_letzte_lern_tage_ausser_fester_menge(self):
        self.historie(lambda k: 900 + (k % 3) * 100)
        self.verlauf()
        alt = training.LERN_TAGE
        training.LERN_TAGE = 3
        try:
            f = self.faelle(1)
        finally:
            training.LERN_TAGE = alt
        ab = int(tht.T + 600) - 3 * 86400
        von, bis = hist_fest.PRUEFMENGE["von"], hist_fest.PRUEFMENGE["bis"]
        self.assertTrue(f)
        self.assertTrue(all(x[0] >= ab or von <= x[0] < bis for x in f))
        self.assertTrue(any(x[0] < ab for x in f) or von >= ab)                          # die feste Menge bleibt auch wenn älter


class Grenze(unittest.TestCase):
    def test_grenze_50_prozent_des_freien(self):
        gesetzt = []
        import resource
        orig = training._kb, resource.setrlimit, training.CGROUP
        training._kb = lambda datei, feld: {"MemAvailable": 2_000_000, "VmSize": 100_000, "VmRSS": 50_000}[feld]   # kB
        resource.setrlimit = lambda art, werte: gesetzt.append((art, werte[0]))
        training.CGROUP = lambda: None                                                 # ohne Grenze der Steuergruppe (wie bisher)
        logs = []
        try:
            self.assertEqual(training.speicher_grenze({}, logs.append), 976)              # 1'000'000 kB
            self.assertEqual(gesetzt[-1], (resource.RLIMIT_AS, (100_000 + 1_000_000) * 1024))
            self.assertEqual(training.speicher_grenze({"TRAIN_SPEICHER_MB": "300"}, logs.append), 300)
            self.assertEqual(gesetzt[-1][1], (100_000 + 300 * 1024) * 1024)
        finally:
            training._kb, resource.setrlimit, training.CGROUP = orig
        self.assertIn("Grenze Steuergruppe keine, Grenze für dieses Training 976 MB (50 % des freien)", logs[0])

    def test_ohne_proc_keine_grenze(self):
        orig = training._kb
        training._kb = lambda datei, feld: None
        try:
            self.assertIsNone(training.speicher_grenze({}, print))
        finally:
            training._kb = orig

    def test_grenze_wirkt_wirklich(self):
        """In einem eigenen Prozess: Grenze 200 MB, dann 600 MB anfordern -> MemoryError statt "Killed"."""
        code = textwrap.dedent(f"""
            import sys; sys.path[:0] = [{HERE!r}, {os.path.join(HERE, 'zentral')!r}]
            import training
            training.speicher_grenze({{"TRAIN_SPEICHER_MB": "200"}}, lambda *_: None)
            try:
                x = bytearray(600 * 1024 * 1024)
                print("KEIN FEHLER")
            except MemoryError:
                print("MemoryError")
        """)
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.strip(), "MemoryError")


class SauberAbbrechen(unittest.TestCase):
    setUp, tearDown, historie, verlauf = tht.ImJob.setUp, tht.ImJob.tearDown, tht.ImJob.historie, tht.ImJob.verlauf

    def test_memoryerror_meldung_nichts_gespeichert(self):
        self.historie(lambda k: 900 + (k % 3) * 100)
        self.verlauf()
        vorher = self.gh.refs.get(training.ZWEIG)
        orig = hist_fest.lauf

        def voll(*a, **k):
            raise MemoryError()
        hist_fest.lauf = voll
        try:
            r = training.run({"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, clock=lambda: float(tht.T + 600), log=self.logs.append,
                             grenze_setzen=False)
        finally:
            hist_fest.lauf = orig
        self.assertEqual(r, "speicher")
        self.assertEqual(self.gh.refs.get(training.ZWEIG), vorher)                        # nichts gespeichert
        self.assertIn("Training ABGEBROCHEN: Speicher knapp", self.logs[-1])
        self.assertIn("der Betrieb bleibt beim letzten Training", self.logs[-1])


if __name__ == "__main__":
    unittest.main()
