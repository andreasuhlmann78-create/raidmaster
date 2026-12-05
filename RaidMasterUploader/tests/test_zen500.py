"""ZEN-500 (Befund Supervisor 04.12. 14:45, Uploader 2.3.38): "Stand anlegen" und "Zweig setzen" bei 500/502/503/504 bis zu 2× mit Pause
wiederholen – sonst geht z. B. eine eben geholte AHledger-Tabelle beim Teilen verloren (Lauf 13:24 UTC: "GitHub antwortet 500 (Zweig setzen)")."""
from __future__ import annotations

import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402


class Stoerung(FakeGitHub):
    """Lässt die ersten n Aufrufe einer Art (PATCH Zweig / POST Stand) mit einem Status scheitern."""

    def __init__(self, art: str, n: int, code: int = 500):
        super().__init__()
        self.art, self.stoer_n, self.code = art, n, code

    def __call__(self, req, timeout=None, context=None):
        m = req.get_method()
        url = req.full_url
        trifft = (self.art == "ref" and m == "PATCH" and "/git/refs/heads/" in url) or \
                 (self.art == "commit" and m == "POST" and re.search(r"/git/commits$", url)) or \
                 (self.art == "blob" and m == "POST" and re.search(r"/git/blobs$", url)) or \
                 (self.art == "tree" and m == "POST" and re.search(r"/git/trees$", url))
        if trifft and self.stoer_n > 0:
            self.stoer_n -= 1
            self.calls.append((m, url, {}))
            raise self.err(url, self.code)
        return super().__call__(req, timeout, context)


class Wiederholen(unittest.TestCase):
    def mit(self, gh):
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        self.addCleanup(setattr, daten.urllib.request, "urlopen", self.orig)
        api = daten.GitHubAPI(gh.repo, TOKEN)
        self.pausen = []
        api.sleep = self.pausen.append
        return api

    def anlegen(self, api, gh):
        gh.refs["x"] = "0" * 40
        tree = api.make_tree({"a.txt": api.blob(b"1")})
        return api.commit("Test", tree)

    def test_zweig_setzen_500_zweimal_dann_ok(self):
        gh = Stoerung("ref", 2)
        api = self.mit(gh)
        c = self.anlegen(api, gh)
        api.set_ref("x", c)
        self.assertEqual(gh.refs["x"], c)
        self.assertEqual(self.pausen, [5, 15])
        self.assertEqual(api.wiederholt, 2)

    def test_stand_anlegen_502_einmal_dann_ok(self):
        gh = Stoerung("commit", 1, 502)
        api = self.mit(gh)
        gh.refs["x"] = "0" * 40
        tree = api.make_tree({"a.txt": api.blob(b"1")})
        self.assertTrue(api.commit("Test", tree))
        self.assertEqual(self.pausen, [5])

    def test_dreimal_500_meldet_fehler(self):
        gh = Stoerung("ref", 3, 503)
        api = self.mit(gh)
        c = self.anlegen(api, gh)
        with self.assertRaises(daten.GitHubError) as cm:
            api.set_ref("x", c)
        self.assertEqual(cm.exception.code, 503)
        self.assertEqual(self.pausen, [5, 15])                          # genau 3 Versuche, nicht mehr

    def test_andere_fehler_nicht_wiederholt(self):
        for code in (422, 404, 401):
            gh = Stoerung("ref", 1, code)
            api = self.mit(gh)
            c = self.anlegen(api, gh)
            with self.assertRaises(daten.GitHubError):
                api.set_ref("x", c)
            self.assertEqual(self.pausen, [], code)

    def test_geteilte_tabelle_geht_bei_500_nicht_verloren(self):
        gh = Stoerung("ref", 0)
        gh.refs["main"] = "0" * 40
        api = self.mit(gh)
        sh = fremd.Shared(api, "zentral", sleep=lambda s: None)
        sh.write({"format": 1, "von": "x"}, table=b"alt")                   # Zweig gibt es schon (wie im Feld) -> "Zweig setzen"
        gh.stoer_n = 1                                                       # der nächste "Zweig setzen" antwortet 500 (Lauf 13:24 UTC)
        tab = f"AHL1|forever/pvp/horde/eu|{T0}|1\n2589:224:46:22760:229:231:180:260:306560\n".encode()
        sh.write({"format": 1, "von": "zentral", "geholt": T0, "stand": T0}, table=tab)
        meta, tsha = sh.read()
        self.assertEqual(meta.get("von"), "zentral")
        self.assertEqual(api.blob_text(tsha), tab)
        self.assertEqual(self.pausen, [5])



class Blob502(unittest.TestCase):
    """AHL-HIST1-502 (Befund Supervisor 05.12. 22:05, 2.3.43): Datei anlegen und Baum NUR MIT ÄNDERUNGEN bei 5xx wiederholen; der ganze Baum nicht
    (dort schaltet UP-502-BAUM selbst auf "nur Änderungen" um)."""

    def mit(self, gh):
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        self.addCleanup(setattr, daten.urllib.request, "urlopen", orig)
        api = daten.GitHubAPI(gh.repo, TOKEN)
        self.pausen = []
        api.sleep = self.pausen.append
        gh.refs["main"] = "0" * 40
        return api

    def test_blob_502_dann_ok(self):
        gh = Stoerung("blob", 1, 502)
        api = self.mit(gh)
        sha = api.blob(b"Inhalt")
        self.assertTrue(sha)
        self.assertEqual(gh.blobs[sha], b"Inhalt")
        self.assertEqual((self.pausen, api.wiederholt), ([5], 1))

    def test_blob_dreimal_502_meldet(self):
        gh = Stoerung("blob", 3, 502)
        api = self.mit(gh)
        with self.assertRaises(daten.GitHubError) as cm:
            api.blob(b"x")
        self.assertEqual(cm.exception.code, 502)
        self.assertEqual(self.pausen, [5, 15])

    def test_blob_422_nicht_wiederholt(self):
        gh = Stoerung("blob", 1, 422)
        api = self.mit(gh)
        with self.assertRaises(daten.GitHubError):
            api.blob(b"x")
        self.assertEqual(self.pausen, [])

    def test_baum_nur_aenderungen_wiederholt_ganzer_baum_nicht(self):
        gh = Stoerung("tree", 0, 502)
        api = self.mit(gh)
        b = api.blob(b"1")
        voll = api.make_tree({"a.txt": b})
        gh.stoer_n = 1
        with self.assertRaises(daten.GitHubError):                                    # ganzer Baum: sofort 502 (UP-502-BAUM rettet weiter oben)
            api.make_tree({"a.txt": b, "b.txt": b})
        self.assertEqual(self.pausen, [])
        gh.stoer_n = 1
        neu = api.make_tree({"a.txt": b, "b.txt": b}, base=voll, old={"a.txt": b})     # nur Änderungen: wiederholt
        self.assertTrue(neu)
        self.assertEqual(self.pausen, [5])

    def test_historie_lauf_bleibt_gruen(self):
        """Wie der Abbruch von Lauf 5: 502 beim ersten blob der Sicherung -> zweiter Versuch ok, Lauf grün, nichts verloren."""
        sys.path.insert(0, os.path.join(HERE, "zentral"))
        import historie
        from test_historie import Netz, tabelle
        gh = Stoerung("blob", 0, 502)
        api = self.mit(gh)
        fremd.Shared(api, "zentral", sleep=lambda s: None).write(
            {"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": T0, "geholt": T0}, table=tabelle(50))
        clock = [float(T0)]
        net = Netz(clock)
        gh.stoer_n = 1                                                                 # nächster blob (erste Sicherung) scheitert einmal
        r = historie.Historie(api, net, "2.3.43", sleep=lambda s: clock.__setitem__(0, clock[0] + s), clock=lambda: clock[0],
                              log=lambda m: None).lauf()
        self.assertEqual(r, "fertig")
        c = gh.commits[gh.refs[historie.ZWEIG]]
        import json
        self.assertEqual(len(json.loads(gh.blobs[gh.trees[c["tree"]][historie.INDEX]])["items"]), 50)
        self.assertEqual(api.wiederholt, 1)


if __name__ == "__main__":
    unittest.main()
