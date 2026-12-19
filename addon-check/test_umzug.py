"""SICHER-UMZUG1 (U2): werkzeuge/umzug.sh (Kopie + sha256 beider Seiten) und BETRIEB_DIR für testberichte.py / wege_check.py. Temp-Ordner, kein Netz."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKRIPT = ROOT / "werkzeuge" / "umzug.sh"


def git(cwd, *a):
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, check=True).stdout.strip()


class Umzug(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.src, self.ziel = self.tmp / "rm", self.tmp / "betrieb"
        self.ziel.mkdir()
        for p, t in {"auftraege/RaidMaster/offen.txt": "a\n", "berichte/X/b ü.txt": "b\n", "shared/wissen/entscheide.md": "c\n",
                     "addon-check/nachpruefung-stand.json": "{}\n", "testberichte/status.md": "t\n", "anderes/bleibt.txt": "x\n"}.items():
            f = self.src / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(t, encoding="utf-8")
        git(self.tmp, "init", "-q", str(self.src))
        git(self.src, "add", "-A")
        git(self.src, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "s")
        (self.src / "auftraege/RaidMaster/offen.txt").write_text("NICHT COMMITTET\n")         # Arbeitsordner zählt nicht, nur der Stand

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def lauf(self, *a, env=None):
        return subprocess.run(["bash", str(SKRIPT), str(self.src), str(self.ziel), *a], capture_output=True, text=True, env=env)

    def test_kopie_und_pruefsummen(self):
        r = self.lauf()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("UMZUG OK 4 Dateien", r.stdout)
        self.assertEqual((self.ziel / "auftraege/RaidMaster/offen.txt").read_text(), "a\n")
        self.assertEqual((self.ziel / "wissen/entscheide.md").read_text(), "c\n")
        self.assertEqual((self.ziel / "pruefung/nachpruefung-stand.json").read_text(), "{}\n")
        self.assertTrue((self.ziel / "berichte/X/b ü.txt").exists())
        self.assertFalse((self.ziel / "testberichte").exists())                               # Schritt 2 nur mit Schalter
        self.assertFalse((self.ziel / "anderes").exists())
        sha = git(self.src, "rev-parse", "HEAD")
        liste = (self.ziel / f"umzug/pruefsummen-{sha}.txt").read_text().splitlines()
        self.assertEqual(len(liste), 4)

    def test_mit_testberichte(self):
        r = self.lauf("HEAD", "--mit-testberichte")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("UMZUG OK 5 Dateien", r.stdout)

    def test_ziel_veraendert_rot(self):
        env = dict(os.environ, UMZUG_TEST_HAKEN=f"echo kaputt >> '{self.ziel}/wissen/entscheide.md'")
        r = self.lauf(env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("UMZUG FEHLER", r.stderr)

    def test_datei_fehlt_rot(self):
        env = dict(os.environ, UMZUG_TEST_HAKEN=f"rm '{self.ziel}/berichte/X/b ü.txt'")
        r = self.lauf(env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("1 fehlen", r.stderr)


class BetriebDir(unittest.TestCase):
    def test_testberichte_und_wege_schreiben_ins_betriebs_repo(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            env = dict(os.environ, BETRIEB_DIR=str(tmp))
            r = subprocess.run([sys.executable, "-I", str(HERE / "testberichte.py"), "--nur-auswerten"], capture_output=True, text=True, env=env, cwd=str(tmp))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((tmp / "testberichte" / "status.md").exists())
            code = ("import sys; sys.path.insert(0, %r); import wege_check as w; print(w.WEGE)" % str(HERE))
            r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env)
            self.assertEqual(Path(r.stdout.strip()), (tmp / "testberichte" / "wege").resolve())
            r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "BETRIEB_DIR"})
            self.assertEqual(Path(r.stdout.strip()), ROOT / "testberichte" / "wege")       # ohne Variable wie bisher
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main(verbosity=1)
