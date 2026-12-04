"""UP-FREMD-VERLAUF, einmaliges Nachtragen alter Stände aus dem Zweig "verlauf-import" (zentral/einspielen.py)."""
from __future__ import annotations

import gzip
import json
import os
import re
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import einspielen  # noqa: E402
import fremd  # noqa: E402
import verlauf  # noqa: E402
import zentral  # noqa: E402
from test_daten import TOKEN, FakeGitHub, Resp  # noqa: E402
from test_fremd_teil import T0  # noqa: E402
from test_verlauf import ECHT, Werte  # noqa: E402


class MitLoeschen(FakeGitHub):
    """Wie FakeGitHub, dazu DELETE eines Zweigs (GitHub: 204 ohne Inhalt) und Zweignamen mit Bindestrich."""

    def __call__(self, req, timeout=None, context=None):
        g = re.match(rf"https://api\.github\.com/repos/{re.escape(self.repo)}/git/ref/heads/([\w-]+-[\w-]+)$", req.full_url)
        if g and req.get_method() == "GET":                                  # Zweigname mit Bindestrich (Grund-Fake kennt nur \w+)
            self.calls.append(("GET", req.full_url, {}))
            if not self.refs.get(g.group(1)):
                raise self.err(req.full_url, 404)
            return Resp({"object": {"sha": self.refs[g.group(1)]}})
        m = re.match(rf"https://api\.github\.com/repos/{re.escape(self.repo)}/git/refs/heads/([\w-]+)$", req.full_url)
        if m and req.get_method() == "DELETE":
            self.calls.append(("DELETE", req.full_url, {}))
            self.refs.pop(m.group(1))
            return Resp(None)
        return super().__call__(req, timeout, context)


def tabelle(stand, rows=(ECHT,)):
    return ("\n".join([f"AHL1|forever/pvp/horde/eu|{stand}|{len(rows)}"] + list(rows)) + "\n").encode()


class Einspielen(unittest.TestCase):
    def setUp(self):
        self.gh = MitLoeschen()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.clock = [float(T0)]
        self.out = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def import_zweig(self, dateien: dict[str, bytes]):
        tree = self.api.make_tree({p: self.api.blob(b) for p, b in dateien.items()})
        c = self.api.commit("Import", tree)
        self.gh.refs[einspielen.IMPORT] = c                                    # wie "git push" des Supervisors (Fake: Zweig-Wurzel egal)

    def lauf(self):
        return einspielen.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, clock=lambda: self.clock[0], log=self.out.append)

    def zweig(self):
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        return c, {p: self.gh.blobs[s] for p, s in self.gh.trees[c["tree"]].items()}

    def test_sieben_staende_nachgetragen_und_zweig_geloescht(self):
        staende = [T0 - 14 * 3600 + k * 7200 + 120 for k in range(7)]
        self.import_zweig({f"ahledger-{s}.txt": tabelle(s) for s in staende})
        calls_vorher = len(self.gh.calls)
        self.assertEqual(self.lauf(), "fertig")
        self.assertNotIn(einspielen.IMPORT, self.gh.refs)
        c, files = self.zweig()
        self.assertEqual(c["parents"], [])
        stunden = sorted(p for p in files if p.endswith(".csv.gz"))
        self.assertEqual(stunden, sorted(verlauf.pfad(s) for s in staende))
        for s in staende:
            st, rows = verlauf.lies_stunde(files[verlauf.pfad(s)])
            self.assertEqual((st, rows), (s, {2589: (46, 224, 22760, 306560)}))   # minBuyout Feld 3, median Feld 2
            self.assertIn(b"von=nachgetragen", gzip.decompress(files[verlauf.pfad(s)]).split(b"\n")[0])
        idx = json.loads(files[verlauf.INDEX])
        self.assertEqual([x[0] for x in idx["staende"]], staende)
        self.assertEqual({x[1] for x in idx["staende"]}, {"nachgetragen"})
        self.assertEqual(idx["luecken_zahl"], 6)                                # Stände alle 2 Std. -> je 1 Stunde dazwischen
        self.assertTrue(all("api.ahledger.com" not in u for _m, u, _h in self.gh.calls[calls_vorher:]))
        self.assertIn("abgelegt 7, schon vorhanden 0, Fehler 0", "\n".join(self.out))
        self.assertNotIn("2589:", "\n".join(self.out))

    def test_nichts_ueberschrieben_und_mischt_mit_laufendem_verlauf(self):
        net = Werte(self.clock)
        zentral.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, get=net, sleep=lambda s: None,
                    clock=lambda: self.clock[0], log=self.out.append)                   # laufender Verlauf: Stand T0-60 von zentral
        _c, vorher = self.zweig()
        laufend = verlauf.pfad(int(T0) - 60)
        self.import_zweig({f"ahledger-{T0 - 60}.txt": tabelle(T0 - 60, ("2589:1:1:1:1:1:1:1:1",)),   # gleicher Stand, andere Werte
                           f"ahledger-{T0 - 3600}.txt": tabelle(T0 - 3600)})
        self.assertEqual(self.lauf(), "fertig")
        _c, files = self.zweig()
        self.assertEqual(files[laufend], vorher[laufend])                    # bestehende Datei unverändert
        idx = json.loads(files[verlauf.INDEX])
        self.assertEqual([x[1] for x in idx["staende"]], ["nachgetragen", "zentral"])
        self.assertIn("abgelegt 1, schon vorhanden 1", "\n".join(self.out))

    def test_ungueltig_zweig_bleibt(self):
        self.import_zweig({f"ahledger-{T0}.txt": tabelle(T0), f"ahledger-{T0 + 1}.txt": b"<html>Sperrseite</html>",
                           f"ahledger-{T0 + 99}.txt": tabelle(T0 + 5), "liesmich.txt": b"x"})
        self.assertEqual(self.lauf(), "fehler")
        self.assertIn(einspielen.IMPORT, self.gh.refs)                       # nicht gelöscht
        text = "\n".join(self.out)
        self.assertIn("verworfen (Kopfzeile ungültig)", text)
        self.assertIn("Zeit im Namen ≠ Zeit im Kopf", text)
        self.assertIn("Name passt nicht", text)
        self.assertIn("abgelegt 1, schon vorhanden 0, Fehler 3", text)
        _c, files = self.zweig()
        self.assertEqual([p for p in files if p.endswith(".csv.gz")], [verlauf.pfad(T0)])

    def test_zweiter_lauf_ohne_zweig(self):
        self.assertEqual(self.lauf(), "leer")
        self.assertNotIn(verlauf.BRANCH, self.gh.refs)

    def test_verdichteter_tag_wird_nicht_ueberschrieben(self):
        orig = verlauf.STUNDEN_TAGE
        verlauf.STUNDEN_TAGE = 1
        try:
            start = T0 - T0 % 86400
            vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: start + 10 * 86400)
            for h in range(0, 72, 6):
                vl.ablegen(start + h * 3600, {2589: (224, 46, 1, 0, 0, 0, 0, 5)}, "zentral")
            _c, files = self.zweig()
            tag0 = time.strftime("%Y-%m-%d", time.gmtime(start))
            tagesdatei = files[f"{verlauf.TAGE}{tag0}.csv.gz"]
            self.assertEqual(vl.ablegen(start + 3 * 3600, {2589: (9, 9, 9, 9, 9, 9, 9, 9)}, "nachgetragen"), "vorhanden")
            _c, files = self.zweig()
            self.assertEqual(files[f"{verlauf.TAGE}{tag0}.csv.gz"], tagesdatei)
        finally:
            verlauf.STUNDEN_TAGE = orig

    def test_vorlage(self):
        yml = open(os.path.join(HERE, "zentral", "einspielen.yml"), encoding="utf-8").read()
        self.assertIn("workflow_dispatch", yml)
        self.assertNotIn("schedule", yml)
        self.assertIn("group: ahledger", yml)                                  # nie gleichzeitig mit dem stündlichen Lauf
        self.assertIn("secrets.DATEN_TOKEN", yml)
        self.assertIn("contents: read", yml)


if __name__ == "__main__":
    unittest.main()
