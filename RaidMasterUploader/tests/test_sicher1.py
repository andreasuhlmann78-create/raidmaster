"""SICHER1 (Uploader 2.3.49): Schlüssel-Dateien nur für das eigene Konto (Punkt 3), Job-Vorlagen mit Actions auf Commit festgelegt (Punkt 4)."""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import archiv  # noqa: E402
import daten  # noqa: E402


class Rechte(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.alt = os.umask(0o022)

    def tearDown(self):
        os.umask(self.alt)
        shutil.rmtree(self.tmp)

    def modus(self, name):
        return stat.S_IMODE(os.stat(os.path.join(self.tmp, name)).st_mode)

    def test_daten_und_archiv_config_nur_ich(self):
        daten.save_config(self.tmp, "a/b", "github_pat_x")
        archiv.save_config(self.tmp, "a/c", "github_pat_y")
        self.assertEqual(self.modus(daten.DATEN_CONFIG), 0o600)
        self.assertEqual(self.modus(archiv.CONFIG), 0o600)

    def test_beim_start_alle_vorhandenen(self):
        for n in ("uploader_config.json", "sync_config.json", "andere.json"):
            with open(os.path.join(self.tmp, n), "w") as f:
                f.write("{}")
        logs = []
        self.assertEqual(daten.geheim_einschraenken(self.tmp, logs.append), 2)
        self.assertEqual((self.modus("uploader_config.json"), self.modus("sync_config.json"), self.modus("andere.json")), (0o600, 0o600, 0o644))
        self.assertEqual(logs, [])

    def test_windows_icacls_als_liste_ohne_shell(self):
        p = os.path.join(self.tmp, "uploader_config.json")
        open(p, "w").write("{}")
        aufrufe = []

        class R:
            returncode = 0

        def run(args, **kw):
            aufrufe.append((args, kw))
            return R()
        alt = dict(os.environ)
        os.environ.update(USERNAME="spieler", USERDOMAIN="PC1")
        try:
            self.assertTrue(daten.nur_ich(p, run, "nt"))
        finally:
            os.environ.clear()
            os.environ.update(alt)
        args, kw = aufrufe[0]
        self.assertEqual(args, ["icacls", p, "/inheritance:r", "/grant:r", "PC1\\spieler:(F)"])
        self.assertNotIn("shell", kw)
        self.assertIn("timeout", kw)

    def test_windows_fehler_bleibt_und_meldet_ohne_inhalt(self):
        open(os.path.join(self.tmp, "daten_config.json"), "w").write('{"token": "geheim123"}')

        class R:
            returncode = 5
        logs = []
        alt = dict(os.environ)
        os.environ["USERNAME"] = "spieler"
        try:
            self.assertEqual(daten.geheim_einschraenken(self.tmp, logs.append, run=lambda *a, **k: R(), system="nt"), 0)
        finally:
            os.environ.clear()
            os.environ.update(alt)
        self.assertEqual(logs, ["Hinweis: Dateirechte nicht eingeschränkt für daten_config.json (bleiben wie bisher)."])
        self.assertNotIn("geheim123", "".join(logs))

    def test_uploader_config_nach_speichern(self):
        import uploader
        alt = uploader.CONFIG
        uploader.CONFIG = os.path.join(self.tmp, "uploader_config.json")
        try:
            uploader.save_config({"webhook_url": "x"}, keep_user_keys=False)
        finally:
            uploader.CONFIG = alt
        self.assertEqual(self.modus("uploader_config.json"), 0o600)

    def test_fehlende_datei(self):
        self.assertFalse(daten.nur_ich(os.path.join(self.tmp, "fehlt.json")))


class Vorlagen(unittest.TestCase):
    def test_actions_auf_commit(self):
        dateien = glob.glob(os.path.join(HERE, "zentral", "*.yml"))
        self.assertTrue(dateien)
        for p in dateien:
            for zeile in open(p, encoding="utf-8"):
                m = re.search(r"uses:\s*(\S+)", zeile)
                if m:
                    self.assertRegex(m.group(1), r"^[\w.-]+/[\w.-]+@[0-9a-f]{40}$", os.path.basename(p))


class Version(unittest.TestCase):
    def test_version(self):
        import uploader
        self.assertGreaterEqual(tuple(map(int, uploader.VERSION.split("."))), (2, 3, 49))
        self.assertIn("2.3.49", open(os.path.join(HERE, "LIESMICH.txt"), encoding="utf-8").read())


if __name__ == "__main__":
    unittest.main()
