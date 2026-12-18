"""T-W4-FOREVER-WERKZEUG (Auftrag Supervisor 18.12.2026 04:58): blizzard_alle.py --forever-ruleset ohne Netz.
Geprüft: gestreamtes Zerlegen über beliebige Stückgrenzen (auch mitten in UTF-8-Zeichen), Stückpreise (Waren unit_price,
Auktionen buyout/quantity), Median/Min/Stück, Feldnamen ohne Werte, Häuser je Haus-ID nur einmal, Schrägstrich bei auctions/,
Takt mit If-Modified-Since, kaputtes Format -> Fehler statt falscher Zahl, Token nie in der Ausgabe.
Start: python3 -I -m unittest discover -s RaidMasterBot/tests"""
import email.message
import json
import os
import sys
import unittest
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import blizzard_alle as ba  # noqa: E402
import blizzard_api_check as bac  # noqa: E402

TOK = "token-forever-geheim"

AUKTIONEN = {"_links": {"self": {"href": "https://eu.api.blizzard.com/data/wow/ruleset/1/auctions/6?namespace=x"}},
             "auctions": [
                 {"id": 1, "item": {"id": 2589}, "buyout": 1000, "quantity": 10, "time_left": "LONG"},     # 100 je Stück
                 {"id": 2, "item": {"id": 2589}, "buyout": 600, "quantity": 2, "time_left": "SHORT"},      # 300
                 {"id": 3, "item": {"id": 2589}, "bid": 50, "quantity": 1, "time_left": "SHORT"},          # ohne Sofortkauf
                 {"id": 4, "item": {"id": 2589}, "buyout": 200, "quantity": 1, "time_left": "MEDIUM"},     # 200
                 {"id": 5, "item": {"id": 9999, "rand": 7}, "buyout": 5000000, "quantity": 1, "time_left": "LONG", "text": "Grüße ä"},
             ]}
WAREN = {"auctions": [{"id": 11, "item": {"id": 2770}, "quantity": 20, "unit_price": 450, "time_left": "LONG"},
                      {"id": 12, "item": {"id": 2770}, "quantity": 5, "unit_price": 350, "time_left": "LONG"}]}


def stuecke(data: bytes, n: int):
    for i in range(0, len(data), n):
        yield data[i:i + n]


class Zerlegen(unittest.TestCase):
    def test_jede_stueckgroesse_gleiches_ergebnis(self):
        data = json.dumps(AUKTIONEN, ensure_ascii=False).encode("utf-8")
        ref = ba.auswerten(ba.iter_eintraege([data]))
        self.assertEqual(ref["anzahl"], 5)
        for n in (1, 2, 3, 7, 64, 1000):
            self.assertEqual(ba.auswerten(ba.iter_eintraege(stuecke(data, n))), ref, n)

    def test_preise(self):
        r = ba.auswerten(ba.iter_eintraege([json.dumps(AUKTIONEN).encode()]))
        self.assertEqual(r["preise"][2589], {"median": 200, "min": 100, "angebote": 3, "stueck": 13})
        self.assertIsNone(r["preise"][2592])
        w = ba.auswerten(ba.iter_eintraege([json.dumps(WAREN).encode()]))
        self.assertEqual(w["preise"][2770], {"median": 400, "min": 350, "angebote": 2, "stueck": 25})
        self.assertEqual(ba.gold(12345), "1g23s45c")

    def test_feldnamen_ohne_werte(self):
        r = ba.auswerten(ba.iter_eintraege([json.dumps(AUKTIONEN).encode()]))
        self.assertEqual(r["felder"], ["buyout", "id", "item", "item.id", "quantity", "time_left"])

    def test_leer_und_kaputt(self):
        self.assertEqual(ba.auswerten(ba.iter_eintraege([b'{"auctions": []}']))["anzahl"], 0)
        self.assertEqual(ba.auswerten(ba.iter_eintraege([b'{"code": 404}']))["anzahl"], 0)
        with self.assertRaises(ba.FormatFehler):
            ba.auswerten(ba.iter_eintraege([b'{"auctions": [{"id": 1}, {"id": 2, "item"']))


class FakeResp:
    def __init__(self, body: bytes, headers: dict, status=200):
        self._b, self.headers, self.status = body, headers, status

    def read(self, n=-1):
        if n is None or n < 0:
            b, self._b = self._b, b""
            return b
        b, self._b = self._b[:n], self._b[n:]
        return b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Ablauf(unittest.TestCase):
    def setUp(self):
        self.orig = (bac.api, ba.urllib.request.urlopen, ba.CHUNK)
        self.api_pfade, self.urls, self.hdrs = [], [], []

        def api(region, tok, path, ns):
            self.api_pfade.append(path)
            self.assertEqual(ns, "dynamic-forever")
            if path == "/data/wow/ruleset/index":
                return 200, json.dumps({"_links": {}, "rulesets": [{"id": 1, "name": "PvP"}, {"id": 2, "name": {"de_DE": "Normal"}}]}).encode(), {}
            if path in ("/data/wow/ruleset/1", "/data/wow/ruleset/2"):
                return 200, json.dumps({"id": 1, "name": "PvP", "status": {"name": "Aktiv"}}).encode(), {}
            if path in ("/data/wow/ruleset/1/auctions/", "/data/wow/ruleset/2/auctions/"):
                return 200, json.dumps({"auctions": [{"id": 6, "name": "Horde"}, {"id": 2, "name": "Allianz"}]}).encode(), {}
            return 404, b"", {}

        def urlopen(req, timeout=0):
            url = req.full_url
            self.urls.append(url.split("?")[0])
            self.hdrs.append(dict(req.header_items()))
            self.assertIn(TOK, req.get_header("Authorization"))
            if req.get_header("If-modified-since"):
                h = email.message.Message()
                h["Last-Modified"] = "LM1"
                raise urllib.error.HTTPError(url, 304, "Not Modified", h, None)
            if url.split("?")[0].endswith("/auctions/6"):
                return FakeResp(json.dumps(AUKTIONEN).encode(), {"last-modified": "LM1"})
            if url.split("?")[0].endswith("/auctions/6/commodities"):
                return FakeResp(json.dumps(WAREN).encode(), {"Last-Modified": "LM2"})
            raise urllib.error.HTTPError(url, 404, "Not Found", email.message.Message(), None)
        bac.api, ba.urllib.request.urlopen, ba.CHUNK = api, urlopen, 5

    def tearDown(self):
        bac.api, ba.urllib.request.urlopen, ba.CHUNK = self.orig

    def test_ablauf_und_takt(self):
        lines = []
        out = ba.forever_ruleset("eu", TOK, lines.append)
        self.assertIn("/data/wow/ruleset/1/auctions/", self.api_pfade)                 # Schrägstrich am Ende
        self.assertEqual(sorted(out["haeuser"]), [2, 6])                              # je Haus-ID einmal, nicht je Ruleset
        self.assertEqual(len(self.urls), 4)
        self.assertTrue(all("/ruleset/1/" in u for u in self.urls))
        a6 = [a for a in out["abrufe"] if a["haus"] == 6]
        self.assertEqual([(a["art"], a["code"], a["anzahl"], a["lm"]) for a in a6], [("Auktionen", 200, 5, "LM1"), ("Waren", 200, 2, "LM2")])
        text = "\n".join(lines)
        self.assertIn("Rulesets: 1=PvP, 2=Normal", text)
        self.assertIn("Leinenstoff 2589: Median 0g02s00c je Stück, Min 0g01s00c, 3 Angebote, 13 Stück", text)
        self.assertIn("Kupfererz 2770: Median 0g04s00c", text)
        self.assertIn("f) Felder je Eintrag (Auktionen): buyout, id, item, item.id, quantity, time_left", text)
        self.assertIn("ERGEBNIS Forever-Rulesets eu: 2 Rulesets, 2 Häuser, 4 Abrufe, 200: 2, mit Einträgen: 2, Einträge gesamt: 7", text)
        self.assertNotIn(TOK, text)
        self.assertNotIn("Grüße", text)                                               # keine Werte aus Auktionen
        tl = []
        res = ba.takt("eu", TOK, tl.append, out["abrufe"])
        self.assertEqual([(r["code"], r["vorher"]) for r in res], [(304, "LM1"), (304, "LM2")])
        self.assertEqual(self.hdrs[-1].get("If-modified-since"), "LM2")
        self.assertTrue(all("unverändert" in x for x in tl))
        self.assertNotIn(TOK, "\n".join(tl))

    def test_kein_ruleset(self):
        bac.api = lambda region, tok, path, ns: (404, b"", {})
        lines = []
        out = ba.forever_ruleset("eu", TOK, lines.append)
        self.assertEqual(out["abrufe"], [])
        self.assertIn("ruleset/index -> 404, Rulesets: keine", lines[0])



class Inhalt(unittest.TestCase):
    ALT = {1: (2589, "LONG", 100, 10), 2: (2589, "SHORT", 300, 2), 3: (2589, "VERY_LONG", 200, 1), 4: (2770, "MEDIUM", 400, 5),
           5: (2770, "LONG", 450, 20)}
    NEU = {1: (2589, "MEDIUM", 100, 10), 4: (2770, "MEDIUM", 390, 5), 6: (2589, "VERY_LONG", 90, 3), 7: (2770, "VERY_LONG", 500, 1)}

    def test_vergleich(self):
        v = ba.vergleich(self.ALT, self.NEU)
        self.assertEqual((v["alt"], v["neu"], v["weg"], v["dazu"], v["blieb"]), (5, 4, 3, 2, 2))
        self.assertEqual(v["weg_tl"], {"SHORT": 1, "VERY_LONG": 1, "LONG": 1})
        self.assertEqual(v["preis_anders"], 1)                     # id 4: 400 -> 390
        self.assertEqual(v["tl_wechsel"], {"LONG->MEDIUM": 1, "MEDIUM->MEDIUM": 1})
        self.assertEqual(v["unterboten"], 1)                       # id 6: 90 < 100; id 7: 500 > 400
        self.assertEqual(v["je_item"][2589], {"alt": 3, "neu": 2, "weg": 2, "dazu": 1, "weg_frueh": 1, "stueck_weg": 3})
        self.assertEqual(v["je_item"][2770]["weg_frueh"], 1)

    def test_inhalt_messen_wartet_auf_neuen_stand(self):
        stände = {"": [("LM1", self.ALT), ("LM1", None), ("LM2", self.NEU)], "/commodities": [("W1", self.ALT), ("W2", self.NEU)]}
        aufrufe = []

        def schnapp(region, tok, rid, haus, suffix="", lm_alt=""):
            aufrufe.append((suffix, lm_alt))
            lm, a = stände[suffix].pop(0)
            return {"code": 200 if a is not None else 304, "lm": lm, "a": dict(a) if a else None}
        orig = ba.schnappschuss
        ba.schnappschuss = schnapp
        lines, schlaf = [], []
        try:
            erg = ba.inhalt_messen("eu", lambda: TOK, lines.append, haus=113, schlaf=schlaf.append)
        finally:
            ba.schnappschuss = orig
        self.assertEqual(len(schlaf), 2)                           # Auktionen erst beim 2. Nachsehen neu
        self.assertEqual([e["s2"]["lm"] for e in erg], ["LM2", "W2"])
        self.assertIn(("", "LM1"), aufrufe)
        text = "\n".join(lines)
        self.assertIn("Nachrechnung: 5 - 3 + 2 = 4, gemessen 4", text)
        self.assertNotIn(TOK, text)


class Zuordnung(unittest.TestCase):
    def test_genau_und_abweichung(self):
        wf = ba.parse_wowfah("PvP=282.850,285'494,44497; Normal=275834,271350,49198")
        self.assertEqual(wf[("PvP", "Horde")], 285494)
        summen = {113: 285494, 110: 282850, 116: 44497, 114: 271350, 111: 275834, 117: 49199}
        zuo, lines = ba.zuordnen(summen, wf)
        self.assertEqual(zuo[("PvP", "Horde")], 113)
        self.assertIsNone(zuo[("Normal", "Schwarzmeer")])
        self.assertIn("kein genauer Treffer (nächstes Haus 117: 49199, Abweichung +1", "\n".join(lines))
        self.assertIn("5 von 6 Feldern", lines[-1])
        with self.assertRaises(ValueError):
            ba.parse_wowfah("PvP=1,2")


if __name__ == "__main__":
    unittest.main()
