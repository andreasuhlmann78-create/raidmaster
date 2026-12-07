"""Plan C STARTPREISE täglich: holen aus dem Daten-Repo (Nur-Lese-Schlüssel), prüfen, nur bei neuerem Stand schreiben; nie ein Schlüssel in Ausgaben."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import startpreise  # noqa: E402
import startpreise_holen as sh  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

T = 1796630000


class Holen(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.d = tempfile.mkdtemp()
        self.ziel = os.path.join(self.d, "startpreise", "AHSentinel_Start.lua")
        self.logs = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def lege(self, stand, text=None):
        text = text or startpreise.start_lua(stand, stand + 60, {1: (100, "m"), 2: (5000, "a")})
        self.gh.refs[sh.ZWEIG] = self.api.commit("v", self.api.make_tree({startpreise.DATEI: self.api.blob(text.encode())}))
        return text

    def test_neu_gleich_neuer(self):
        t1 = self.lege(T)
        self.assertEqual(sh.lauf(self.api, self.ziel, T + 3600, self.logs.append), "neu")
        self.assertEqual(open(self.ziel, encoding="utf-8").read(), t1)                 # unverändert übernommen
        self.assertEqual(sh.lauf(self.api, self.ziel, T + 3600, self.logs.append), "gleich")
        t2 = self.lege(T + 7200)
        self.assertEqual(sh.lauf(self.api, self.ziel, T + 7300, self.logs.append), "neu")
        self.assertEqual(open(self.ziel, encoding="utf-8").read(), t2)
        self.assertEqual(os.listdir(os.path.dirname(self.ziel)), ["AHSentinel_Start.lua"])   # keine Zwischendatei bleibt

    def test_aelterer_stand_ueberschreibt_nicht(self):
        self.lege(T + 7200)
        sh.lauf(self.api, self.ziel, T + 7300, self.logs.append)
        self.lege(T)
        self.assertEqual(sh.lauf(self.api, self.ziel, T + 7300, self.logs.append), "gleich")
        self.assertEqual(sh.stand_aus(open(self.ziel, encoding="utf-8").read()), T + 7200)

    def test_pruefung_scheitert_ziel_bleibt(self):
        t1 = self.lege(T)
        sh.lauf(self.api, self.ziel, T + 60, self.logs.append)
        self.lege(T + 7200, startpreise.start_lua(T + 7200, T + 7260, {1: (100, "m")}).replace("items_anzahl = 1", "items_anzahl = 2"))
        self.assertEqual(sh.lauf(self.api, self.ziel, T + 7300, self.logs.append), "fehler")
        self.assertEqual(open(self.ziel, encoding="utf-8").read(), t1)
        self.assertIn("Startpreise NICHT veröffentlicht: Anzahl im Kopf", "\n".join(self.logs))
        self.lege(T)                                                                   # zu alt (> 26 Std.) -> fehler
        os.remove(self.ziel)
        self.assertEqual(sh.lauf(self.api, self.ziel, T + 27 * 3600, self.logs.append), "fehler")
        self.assertFalse(os.path.exists(self.ziel))

    def test_keine_datei_und_ohne_schluessel(self):
        self.assertEqual(sh.lauf(self.api, self.ziel, T, self.logs.append), "fehler")
        self.assertEqual(sh.run({"DATEN_REPO": "", "STARTPREISE_LESEN": ""}, self.logs.append), "fehler")
        r = sh.run({"DATEN_REPO": self.gh.repo, "STARTPREISE_LESEN": TOKEN, "ZIEL": self.ziel}, self.logs.append)
        self.assertEqual(r, "fehler")
        self.assertNotIn(TOKEN, "\n".join(self.logs))

    def test_vorlage(self):
        import yaml
        w = yaml.safe_load(open(os.path.join(os.path.dirname(HERE), ".github", "workflows", "startpreise.yml"), encoding="utf-8"))
        self.assertEqual(w["permissions"], {"contents": "write"})
        self.assertEqual(w[True]["schedule"][0]["cron"], "41 6 * * *")
        text = open(os.path.join(os.path.dirname(HERE), ".github", "workflows", "startpreise.yml"), encoding="utf-8").read()
        self.assertIn("git add startpreise/AHSentinel_Start.lua", text)
        self.assertNotIn("git add -A", text)
        self.assertNotIn("goldsentinel-daten", text)


if __name__ == "__main__":
    unittest.main()
