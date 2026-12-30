"""NETZ-WIEDERHOLUNG1 (Supervisor 30.12.2026, Uploader 2.3.53): Stand/Zweig/Lesen bei ABGEBROCHENER Verbindung wie bei 5xx bis zu 2× wiederholen
(Pausen 5/15 s), Protokollzeile "Verbindung abgebrochen – Versuch n/3"; Zweig setzen gleicht nach einem Abbruch zuerst ab (kein zweites PATCH,
wenn schon angekommen). Anlass: "Verbindung zu api.github.com abgebrochen" in 5 Läufen auf dem Bot-Server seit 29.12. 19:20 UTC."""
from __future__ import annotations

import http.client
import os
import re
import socket
import ssl
import sys
import unittest
import urllib.error

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402


class Abbruch(FakeGitHub):
    """Die ersten n Aufrufe einer Art brechen ab. nachher=True: GitHub führt den Aufruf AUS, die Antwort geht verloren."""

    def __init__(self, art: str, n: int, fehler=None, nachher: bool = False):
        super().__init__()
        self.art, self.stoer_n, self.nachher = art, n, nachher
        self.fehler = fehler or (lambda: http.client.RemoteDisconnected("Remote end closed connection without response"))
        self.patches = 0

    def __call__(self, req, timeout=None, context=None):
        m, url = req.get_method(), req.full_url
        if m == "PATCH" and "/git/refs/heads/" in url:
            self.patches += 1
        trifft = (self.art == "ref" and m == "PATCH" and "/git/refs/heads/" in url) or \
                 (self.art == "commit" and m == "POST" and re.search(r"/git/commits$", url)) or \
                 (self.art == "lesen" and m == "GET" and "/git/ref/heads/" in url) or \
                 (self.art == "blob" and m == "GET" and "/git/blobs/" in url)
        if trifft and self.stoer_n > 0:
            self.stoer_n -= 1
            if self.nachher:
                super().__call__(req, timeout, context)
            self.calls.append((m, url, {}))
            raise self.fehler()
        return super().__call__(req, timeout, context)


class Wiederholen(unittest.TestCase):
    def mit(self, gh):
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        self.addCleanup(setattr, daten.urllib.request, "urlopen", orig)
        api = daten.GitHubAPI(gh.repo, TOKEN)
        self.pausen, self.logs = [], []
        api.sleep = self.pausen.append
        api.log = self.logs.append
        return api

    def anlegen(self, api, gh):
        gh.refs["main"] = gh.refs["x"] = "0" * 40                         # FakeGitHub: ohne main gilt das Repo als leer
        return api.make_tree({"a.txt": api.blob(b"1")})

    def test_stand_abbruch_einmal_dann_ok(self):
        gh = Abbruch("commit", 1)
        api = self.mit(gh)
        c = api.commit("Test", self.anlegen(api, gh))
        self.assertTrue(c)
        self.assertEqual(self.pausen, [5])
        self.assertEqual(api.wiederholt, 1)
        self.assertEqual(self.logs, ["GitHub: Verbindung abgebrochen (Stand anlegen) – Versuch 2/3 in 5 s."])

    def test_zweig_abbruch_vor_ausfuehrung_dann_ok(self):
        gh = Abbruch("ref", 1, fehler=lambda: urllib.error.URLError(ConnectionResetError(104, "Connection reset by peer")))
        api = self.mit(gh)
        c = api.commit("Test", self.anlegen(api, gh))
        api.set_ref("x", c)
        self.assertEqual(gh.refs["x"], c)
        self.assertEqual(gh.patches, 2)                                  # Abgleich: Zweig noch alt -> zweites PATCH
        self.assertEqual(self.pausen, [5])

    def test_zweig_schon_angekommen_kein_zweites_patch(self):
        gh = Abbruch("ref", 1, nachher=True)                            # GitHub hat den Zweig gesetzt, nur die Antwort fehlt
        api = self.mit(gh)
        c = api.commit("Test", self.anlegen(api, gh))
        api.set_ref("x", c)
        self.assertEqual(gh.refs["x"], c)
        self.assertEqual(gh.patches, 1)                                  # kein zweites PATCH
        self.assertIn("GitHub: nach dem Abbruch schon angekommen – keine Wiederholung nötig.", self.logs)

    def test_kein_doppelter_stand_im_zweig(self):
        gh = Abbruch("commit", 1, nachher=True)                         # Stand wurde angelegt, Antwort verloren -> zweiter Stand
        api = self.mit(gh)
        c = api.commit("Test", self.anlegen(api, gh))
        api.set_ref("x", c)
        self.assertEqual(len(gh.commits), 2)                             # der erste bleibt unbenutzt liegen (ohne Eltern, nirgends verwiesen)
        self.assertEqual(gh.refs["x"], c)                                 # Zweig zeigt auf GENAU einen Stand
        self.assertEqual(gh.commits[c]["parents"], [])
        self.assertEqual(gh.patches, 1)

    def test_dreimal_abbruch_fehler_wie_heute(self):
        gh = Abbruch("ref", 3)
        api = self.mit(gh)
        c = api.commit("Test", self.anlegen(api, gh))
        with self.assertRaises(daten.GitHubError) as cm:
            api.set_ref("x", c)
        self.assertTrue(cm.exception.abgebrochen)
        self.assertIn("api.github.com", str(cm.exception))
        self.assertEqual(self.pausen, [5, 15])                            # genau 3 Versuche
        self.assertEqual(gh.patches, 3)
        self.assertEqual([z for z in self.logs if "Versuch" in z],
                         ["GitHub: Verbindung abgebrochen (Zweig setzen) – Versuch 2/3 in 5 s.",
                          "GitHub: Verbindung abgebrochen (Zweig setzen) – Versuch 3/3 in 15 s."])

    def test_lesen_abbruch_unvollstaendige_antwort(self):
        gh = Abbruch("lesen", 1, fehler=lambda: http.client.IncompleteRead(b"{", 100))   # vorher gar nicht abgefangen
        api = self.mit(gh)
        gh.refs["main"] = "1" * 40
        gh.refs["x"] = "1" * 40
        self.assertEqual(api.head("x"), "1" * 40)
        self.assertEqual(self.pausen, [5])

    def test_lesen_zeitueberschreitung_beim_lesen(self):
        gh = Abbruch("lesen", 2, fehler=lambda: socket.timeout("The read operation timed out"))
        api = self.mit(gh)
        gh.refs["main"] = "2" * 40
        gh.refs["x"] = "2" * 40
        self.assertEqual(api.head("x"), "2" * 40)
        self.assertEqual(self.pausen, [5, 15])

    def test_verbindungsaufbau_laeuft_ab_keine_wiederholung(self):
        gh = Abbruch("lesen", 1, fehler=lambda: urllib.error.URLError(socket.timeout("timed out")))
        api = self.mit(gh)
        gh.refs["main"] = "3" * 40
        gh.refs["x"] = "3" * 40
        with self.assertRaises(daten.GitHubError) as cm:
            api.head("x")
        self.assertFalse(cm.exception.abgebrochen)
        self.assertEqual(self.pausen, [])                                  # wie bisher sofort Fehler
        self.assertIn("Verbindungsaufbau", str(cm.exception))

    def test_ohne_log_kein_fehler(self):
        gh = Abbruch("commit", 1)
        api = self.mit(gh)
        api.log = None
        self.assertTrue(api.commit("Test", self.anlegen(api, gh)))
        api.log = lambda t: int("kaputt")                                  # kaputtes Protokoll stört die Lieferung nie
        gh.stoer_n = 1
        self.assertTrue(api.commit("Test", api.make_tree({"b.txt": api.blob(b"2")})))

    def test_abgleich_scheitert_dann_normal_wiederholen(self):
        gh = Abbruch("ref", 1)
        api = self.mit(gh)
        c = api.commit("Test", self.anlegen(api, gh))
        orig = api._kopf_ohne_wiederholung
        api._kopf_ohne_wiederholung = lambda b: (_ for _ in ()).throw(daten.GitHubError("weg", abgebrochen=True))
        api.set_ref("x", c)
        api._kopf_ohne_wiederholung = orig
        self.assertEqual(gh.refs["x"], c)
        self.assertEqual(gh.patches, 2)


class Einordnung(unittest.TestCase):
    def test_was_als_abbruch_gilt(self):
        f = daten.verbindung_abgebrochen
        for e in (http.client.RemoteDisconnected("x"), ConnectionResetError(), ConnectionAbortedError(), BrokenPipeError(),
                  http.client.IncompleteRead(b""), ssl.SSLEOFError(), socket.timeout("read"), TimeoutError(),
                  urllib.error.URLError(ConnectionResetError()), urllib.error.URLError(http.client.RemoteDisconnected("x")),
                  urllib.error.URLError(ssl.SSLEOFError())):
            self.assertTrue(f(e), repr(e))
        for e in (urllib.error.URLError(socket.timeout()), urllib.error.URLError(socket.gaierror()), urllib.error.URLError(ConnectionRefusedError()),
                  ConnectionRefusedError(), ssl.SSLCertVerificationError(), ValueError("header"),
                  urllib.error.HTTPError("u", 500, "x", {}, None)):
            self.assertFalse(f(e), repr(e))

    def test_5xx_unveraendert(self):
        self.assertEqual(daten.GitHubAPI.RETRY_5XX, (5, 15))
        self.assertEqual(daten.GitHubAPI.CODES_5XX, (500, 502, 503, 504))


if __name__ == "__main__":
    unittest.main()
