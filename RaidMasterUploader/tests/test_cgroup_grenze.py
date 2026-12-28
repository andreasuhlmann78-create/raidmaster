"""CGROUP-GRENZE1 (Supervisor 28.12.2026, aus RUNNER-ABBRUCH1): Grenze der eigenen Steuergruppe (v1/v2, Eltern, "max", fehlende Dateien) und Budget
min(Anteil × frei, Grenze − RSS − Reserve) in Training und Gehirn. Künstliche cgroup-Bäume in einem Temp-Ordner."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
import speicher  # noqa: E402
import training  # noqa: E402
import zentral  # noqa: E402

MB = 2**20


class Baum(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.w = os.path.join(self.tmp.name, "cg")
        self.proc = os.path.join(self.tmp.name, "proc_cgroup")

    def tearDown(self):
        self.tmp.cleanup()

    def datei(self, rel, inhalt):
        p = os.path.join(self.w, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="ascii") as f:
            f.write(inhalt)

    def proc_zeilen(self, *z):
        with open(self.proc, "w", encoding="utf-8") as f:
            f.write("\n".join(z) + "\n")

    def g(self):
        return speicher.cgroup_grenze_mb(self.w, self.proc)

    def test_v2_dienst_grenze_in_eigener_gruppe(self):
        # wie auf dem Server: Wurzel ohne memory.max, Dienst mit MemoryMax=1200M
        self.proc_zeilen("0::/system.slice/actions.runner.service")
        self.datei("system.slice/actions.runner.service/memory.max", str(1200 * MB) + "\n")
        self.datei("system.slice/memory.max", "max\n")
        self.assertEqual(self.g(), 1200)
        self.assertEqual(speicher.grenze(self.w, self.proc)[1], "v2")

    def test_v2_eltern_enger_gilt(self):
        self.proc_zeilen("0::/a/b/c")
        self.datei("a/b/c/memory.max", str(1200 * MB))
        self.datei("a/b/memory.max", "max")
        self.datei("a/memory.max", str(400 * MB))
        self.assertEqual(self.g(), 400)

    def test_v2_ueberall_max_keine(self):
        self.proc_zeilen("0::/a/b")
        self.datei("a/b/memory.max", "max")
        self.datei("a/memory.max", "max")
        self.assertIsNone(self.g())
        self.assertEqual(speicher.grenze(self.w, self.proc), (None, "keine"))

    def test_v2_datei_fehlt_oder_kaputt(self):
        self.proc_zeilen("0::/a/b")
        self.datei("a/b/memory.max", "kaputt")                                   # unlesbarer Wert = keine Grenze auf dieser Ebene
        self.assertIsNone(self.g())
        self.datei("a/memory.max", str(300 * MB))                                # Ebene darüber zählt
        self.assertEqual(self.g(), 300)

    def test_v2_wurzel_selbst(self):
        self.proc_zeilen("0::/")
        self.datei("memory.max", str(512 * MB))
        self.assertEqual(self.g(), 512)

    def test_v1_eigene_gruppe(self):
        # wie in dieser Testumgebung: memory-Controller mit eigenem Pfad
        self.proc_zeilen("9:name=systemd:/", "4:memory:/svc/job", "0::/")
        self.datei("memory/svc/job/memory.limit_in_bytes", str(800 * MB))
        self.datei("memory/svc/memory.limit_in_bytes", str(2000 * MB))
        self.datei("memory/memory.limit_in_bytes", "9223372036854771712")       # v1 "unbegrenzt"
        self.assertEqual(self.g(), 800)
        self.assertEqual(speicher.grenze(self.w, self.proc)[1], "v1")

    def test_v1_kombinierte_controller(self):
        self.proc_zeilen("3:cpu,memory:/x")
        self.datei("memory/x/memory.limit_in_bytes", str(700 * MB))
        self.assertEqual(self.g(), 700)

    def test_v1_unbegrenzt_keine(self):
        self.proc_zeilen("4:memory:/x")
        self.datei("memory/x/memory.limit_in_bytes", "9223372036854771712")
        self.assertIsNone(self.g())

    def test_ohne_proc_wie_bisher_wurzel(self):
        self.datei("memory.max", str(256 * MB))                                  # /proc/self/cgroup fehlt -> Wurzel-Datei
        self.assertEqual(self.g(), 256)
        os.remove(os.path.join(self.w, "memory.max"))
        self.assertIsNone(self.g())

    def test_pfad_mit_punkten_bleibt_im_baum(self):
        self.proc_zeilen("0::/../../etc")
        self.datei("etc/memory.max", str(100 * MB))                             # ".." wird ignoriert -> <wurzel>/etc
        self.assertEqual(self.g(), 100)

    def test_v1_und_v2_kleinste(self):
        self.proc_zeilen("4:memory:/x", "0::/y")
        self.datei("memory/x/memory.limit_in_bytes", str(900 * MB))
        self.datei("y/memory.max", str(600 * MB))
        self.assertEqual(self.g(), 600)


class Budget(unittest.TestCase):
    def test_formel(self):
        # frei 3000 MB, Anteil 0,5 -> 1500 MB; Grenze 1200 MB, RSS 300 MB, Reserve 128 MB -> 772 MB
        self.assertEqual(speicher.budget_kb(3000 * 1024, 300 * 1024, 1200, 0.5), 772 * 1024)
        self.assertEqual(speicher.budget_kb(3000 * 1024, 300 * 1024, None, 0.5), 1500 * 1024)     # ohne Grenze wie bisher
        self.assertEqual(speicher.budget_kb(1000 * 1024, 0, 4000, 0.5), 500 * 1024)                # freier Anteil kleiner
        self.assertEqual(speicher.budget_kb(3000 * 1024, 390 * 1024, 400, 0.5), 0)                 # über der Grenze -> 0, nie negativ
        self.assertEqual(speicher.budget_kb(3000 * 1024, 0, 400, 0.5, reserve_mb=0), 400 * 1024)

    def test_training_nimmt_steuergruppe(self):
        import resource
        gesetzt, logs = [], []
        orig = training._kb, resource.setrlimit, training.CGROUP
        training._kb = lambda datei, feld: {"MemAvailable": 1555 * 1024, "VmSize": 100_000, "VmRSS": 200 * 1024}[feld]
        resource.setrlimit = lambda art, werte: gesetzt.append(werte[0])
        training.CGROUP = lambda: 400                                           # wie RUNNER-ABBRUCH1: Dienst 400M
        try:
            self.assertEqual(training.speicher_grenze({}, logs.append), 72)     # 400 − 200 − 128
            self.assertEqual(gesetzt[-1], (100_000 + 72 * 1024) * 1024)
            self.assertEqual(training.CGROUP_MB[0], 400)
            self.assertEqual(training.speicher_grenze({"TRAIN_SPEICHER_MB": "300"}, logs.append), 300)   # fest eingestellt gilt weiter
        finally:
            training._kb, resource.setrlimit, training.CGROUP = orig
        self.assertIn("Grenze Steuergruppe 400 MB, Grenze für dieses Training 72 MB (50 % des freien, höchstens Grenze Steuergruppe − belegt − 128 MB Reserve)",
                      logs[0])

    def test_gehirn_nimmt_steuergruppe(self):
        import resource
        gesetzt, logs = [], []
        orig = zentral._kb, zentral.cgroup_grenze_mb, resource.setrlimit, resource.getrlimit
        zentral._kb = lambda datei, feld: {"MemAvailable": 1470 * 1024, "VmSize": 500 * 1024, "VmRSS": 300 * 1024}[feld]
        zentral.cgroup_grenze_mb = lambda: 1200
        resource.getrlimit = lambda art: (resource.RLIM_INFINITY, resource.RLIM_INFINITY)
        resource.setrlimit = lambda art, werte: gesetzt.append(werte[0])
        try:
            self.assertIsNotNone(zentral.gehirn_grenze(logs.append))
            self.assertEqual(gesetzt[-1], (500 * 1024 + 735 * 1024) * 1024)     # min(735, 1200 − 300 − 128 = 772) = 735
            zentral.cgroup_grenze_mb = lambda: 800
            zentral.gehirn_grenze(logs.append)
            self.assertEqual(gesetzt[-1], (500 * 1024 + 372 * 1024) * 1024)     # 800 − 300 − 128 = 372
        finally:
            zentral._kb, zentral.cgroup_grenze_mb, resource.setrlimit, resource.getrlimit = orig
        self.assertIn("Grenze Steuergruppe 800 MB − belegt − 128 MB Reserve", logs[-1])
        self.assertIn("Gehirn: Speicher-Grenze 372 MB zusätzlich", logs[-1])

    def test_zentral_ruft_speicher(self):
        orig = speicher.cgroup_grenze_mb
        speicher.cgroup_grenze_mb = lambda: 1234
        try:
            self.assertEqual(zentral.cgroup_grenze_mb(), 1234)
            self.assertIn("Grenze Steuergruppe 1234 MB", zentral.speicher_zeile("Test"))
        finally:
            speicher.cgroup_grenze_mb = orig


if __name__ == "__main__":
    unittest.main()
