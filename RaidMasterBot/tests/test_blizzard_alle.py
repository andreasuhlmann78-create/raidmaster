"""T-MN8b-ALLE (Auftrag MN8b, 04.12.2026): Messung aller Spielversionen – zählen über Stückgrenzen, Header ohne
Gross-/Kleinschreibung, je Fraktion gemessen, Forever erkannt, Geheimnisse nie in der Ausgabe. Kein Netz (alles ersetzt).
Start: python3 -I -m unittest discover -s RaidMasterBot/tests"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import blizzard_alle as ba  # noqa: E402
import blizzard_api_check as bac  # noqa: E402

TOK = "token-abcdef-geheim"


def fake_api(region, tok, path, namespace):
    if namespace not in ("dynamic", "dynamic-classic1x"):
        return 403, b"{}", {}
    if path == "/data/wow/connected-realm/index":
        return 200, json.dumps({"connected_realms": [
            {"href": f"https://{region}.api.blizzard.com/data/wow/connected-realm/{i}?x"} for i in (5, 6, 7)]}).encode(), {}
    if path.endswith("/auctions/index"):
        if namespace == "dynamic":
            return 404, b"{}", {}
        return 200, json.dumps({"auctions": [{"id": 2, "name": {"de_DE": "Allianz"}}, {"id": 6, "name": "Horde"},
                                             {"id": 7, "name": "Neutral"}]}).encode(), {}
    return 404, b"{}", {}


def fake_names(region, tok, ns, href):
    cr = href.split("?")[0].rstrip("/").split("/")[-1]
    return {"5": ["Alpha"], "6": ["Forever Horde"], "7": ["Beta", "Gamma"]}[cr]


class Alle(unittest.TestCase):
    def setUp(self):
        self.orig = (bac.api, bac.realm_names, ba.stream_count)
        self.urls = []

        def fake_stream(url, headers, timeout=180):
            self.urls.append(url)
            if "dynamic-classic1x" in url and url.split("?")[0].endswith("/auctions/6"):
                return 200, 2048, 3, {"last-modified": "Fri, 4 Dec 2026 15:00:00 GMT"}, 0.1
            if "dynamic-" in url and "classic" not in url:
                return 200, 4096, 10, {"Last-Modified": "Fri, 4 Dec 2026 15:36:21 GMT"}, 0.1
            return 404, 0, None, {}, 0.1
        bac.api, bac.realm_names, ba.stream_count = fake_api, fake_names, fake_stream

    def tearDown(self):
        bac.api, bac.realm_names, ba.stream_count = self.orig

    def test_zaehlen_ueber_stueckgrenzen(self):
        data = b"x" * 10 + b'"item":' + b"y" * 3 + b'"item":' + b"z"
        for chunk in range(1, len(data) + 2):
            self.assertEqual(ba.count_items(data, chunk), 2, chunk)
        self.assertEqual(ba.count_items(b'"item":"item":', 7), 2)

    def test_header_ohne_gross_klein(self):
        self.assertEqual(ba.hget({"last-modified": "A"}, "Last-Modified"), "A")
        self.assertEqual(ba.hget({}, "Last-Modified"), "-")
        self.assertEqual(ba.limit_info({"X-RateLimit-Remaining": "5"}), "X-RateLimit-Remaining: 5")
        self.assertEqual(ba.limit_info({"Date": "x"}), "keine Ratenlimit-Header")

    def test_T_MN8b_ALLE_fraktionen_forever_und_geheimnisse(self):
        lines = []
        rows = ba.survey("eu", TOK, lines.append, sample=1)
        text = "\n".join(lines + ba.table(rows))
        self.assertNotIn(TOK, text)
        era = next(r for r in rows if r["ns"] == "dynamic-classic1x-eu")
        self.assertEqual(era["forever"], ["6 (Forever Horde)"])
        haeuser = {(h["gruppe"], h["haus"]): (h["code"], h["anzahl"]) for h in era["haeuser"]}
        self.assertEqual(haeuser[("6", "Horde")], (200, 3))                 # Forever-Gruppe immer gemessen
        self.assertEqual(haeuser[("6", "Allianz")], (404, None))            # beide Fraktionen und neutral
        self.assertIn(("6", "Neutral"), haeuser)
        self.assertIn(("6", "ohne Haus-Kennung"), haeuser)
        self.assertIn(("5", "Horde"), haeuser)                              # + Stichprobe 1
        self.assertNotIn(("7", "Horde"), haeuser)
        retail = next(r for r in rows if r["ns"] == "dynamic-eu")
        self.assertIn(("commodities", "Waren (regionsweit)"), {(h["gruppe"], h["haus"]) for h in retail["haeuser"]})
        self.assertTrue(any("Last-Modified Fri, 4 Dec 2026 15:00:00 GMT" in ln for ln in lines))
        self.assertEqual(next(r for r in rows if r["ns"] == "dynamic-forever-eu")["index"], 403)
        self.assertTrue(any(ln.startswith("dynamic-classic1x-eu | Classic Era") for ln in ba.table(rows)))

    def test_T_MN8c_signale(self):
        rows = ba.survey("eu", TOK, lambda x: None, sample=1)
        self.assertEqual(ba.signals(rows), ["auktionen:dynamic-classic1x-eu", "forever:dynamic-classic1x-eu",
                                            "forever:dynamic-eu"])  # Ersatz-Realm "Forever Horde" in beiden Namespaces
        leer = [{"ns": "dynamic-classicann-eu", "forever": [], "haeuser": [{"code": 200, "anzahl": 0}]},
                {"ns": "dynamic-eu", "forever": [], "haeuser": [{"code": 200, "anzahl": 9}]}]
        self.assertEqual(ba.signals(leer), [])                 # Index (200 mit 0) und Retail lösen nichts aus
        self.assertIn("dynamic-classic1x-eu 200/3G/", ba.summary(rows))

    def test_suffix_probe(self):
        calls = []

        def api(region, tok, path, ns):
            calls.append(ns)
            return (200 if ns == "static-wowf" else 404), b"{}", {}
        orig = bac.api
        bac.api = api
        try:
            self.assertEqual(ba.suffix_probe("eu", TOK, lambda x: None), ["wowf"])
        finally:
            bac.api = orig
        self.assertEqual(len(calls), len(ba.STATIC_SUFFIXE))

    def test_forever_probe(self):
        def api(region, tok, path, ns):
            if ns == "dynamic-forever" and path == "/data/wow/realm/index":
                return 200, json.dumps({"realms": [{"slug": "r1", "name": "Forever Eins"}, {"slug": "r2", "name": {"de_DE": "Zwei"}}]}).encode(), {}
            if ns == "dynamic-forever" and path.startswith("/data/wow/realm/r"):
                return 200, json.dumps({"connected_realm": {"href": "https://eu.api.blizzard.com/data/wow/connected-realm/7001?x"}}).encode(), {}
            if path == "/data/wow/connected-realm/7001/auctions/index":
                return 200, json.dumps({"auctions": [{"id": 6, "name": "Horde"}]}).encode(), {}
            if path == "/data/wow/connected-realm/7001":
                return 200, b"{}", {}
            return 404, b"", {}
        streams = []

        def stream(url, headers, timeout=180):
            streams.append(url.split("?")[0])
            return (200, 5000, 12, {"last-modified": "LM"}, 0.1) if url.split("?")[0].endswith("/auctions/6") else (404, 0, None, {}, 0.1)
        orig = (bac.api, ba.stream_count)
        bac.api, ba.stream_count = api, stream
        lines = []
        try:
            out = ba.forever_probe("eu", TOK, lines.append)
        finally:
            bac.api, ba.stream_count = orig
        self.assertEqual(out["realms"], 2)
        self.assertEqual(out["gruppen"], {"7001": ["Forever Eins", "Zwei"]})
        self.assertEqual([(h["haus"], h["code"], h["anzahl"]) for h in out["haeuser"]], [("Horde", 200, 12), ("ohne Haus-Kennung", 404, None)])
        self.assertTrue(any("ERGEBNIS Forever eu: 1 Gruppen, 2 Abrufe, mit Auktionen: 1" in x for x in lines))
        self.assertNotIn(TOK, "\n".join(lines))

    def test_ohne_zugang_sauberer_abbruch(self):
        orig = bac.credentials
        bac.credentials = lambda *a: (None, None)
        try:
            self.assertEqual(ba.main([]), 3)
        finally:
            bac.credentials = orig


if __name__ == "__main__":
    unittest.main()
