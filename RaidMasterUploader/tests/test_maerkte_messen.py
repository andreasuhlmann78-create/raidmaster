"""MARKT-ALLE Messung (zentral/maerkte_messen.py): Abrufe gezählt, Pausen, Retry-After, nichts gespeichert, Kopf je Markt geprüft."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "zentral"))
import maerkte_messen as mm  # noqa: E402

T0 = 1796600000


class Netz:
    def __init__(self, maerkte, gebremst=()):
        self.maerkte, self.gebremst, self.urls = maerkte, set(gebremst), []

    def __call__(self, url, ua):
        self.urls.append((url, ua))
        if url.endswith("/markets"):
            return 200, {}, json.dumps({"markets": [{"id": m} for m in self.maerkte] + [{"id": "kaputt"}]}).encode()
        mid = url.rsplit("/", 1)[1]
        if mid in self.gebremst:
            self.gebremst.discard(mid)
            return 429, {"Retry-After": "7"}, b""
        if self.maerkte[mid] is None:
            return 404, {}, b""
        n = self.maerkte[mid]
        rows = [f"{i}:1:1:1:1:1:1:1:1" for i in range(n)]
        return 200, {}, ("\n".join([f"AHL1|{mid.replace('.', '/')}|{T0 - 600}|{n}"] + rows) + "\n").encode()


class Messen(unittest.TestCase):
    def test_retry_after_zu_gross_kein_zweiter_versuch(self):
        for ra in ("121", "3600", None, "Wed, 21 Oct 2026 07:28:00 GMT"):
            net = Netz({"forever.rp.alliance.us": 2})
            orig = net.__call__

            def bremst(url, ua, ra=ra, net=net):
                if "/pricetable/" in url:
                    net.urls.append((url, ua))
                    return 429, ({"Retry-After": ra} if ra else {}), b""
                return orig(url, ua)
            pausen = []
            r = mm.run(get=bremst, sleep=pausen.append, clock=lambda: float(T0), log=[].append)
            self.assertEqual(r["abrufe"], 2, ra)                               # Liste + 1 Tabelle, kein zweiter Versuch
            self.assertEqual(pausen, [3.0], ra)
            self.assertTrue(r["maerkte"]["forever.rp.alliance.us"]["gebremst"], ra)

    def test_zweites_429_gebremst(self):
        net = Netz({"forever.rp.alliance.us": 2})
        calls = {"n": 0}

        def immer(url, ua):
            if "/pricetable/" in url:
                calls["n"] += 1
                return 429, {"Retry-After": "120"}, b""
            return net(url, ua)
        r = mm.run(get=immer, sleep=[].append, clock=lambda: float(T0), log=[].append)
        self.assertEqual((calls["n"], r["abrufe"]), (2, 3))                   # genau 1 Wiederholung bei 120 s
        self.assertTrue(r["maerkte"]["forever.rp.alliance.us"]["gebremst"])

    def test_unser_markt_ausgelassen(self):
        net = Netz({"forever.pvp.horde.eu": 3, "forever.pvp.horde.us": 1})
        out = []
        r = mm.run(get=net, sleep=[].append, clock=lambda: float(T0), log=out.append)
        self.assertFalse(any("forever.pvp.horde.eu" in u for u, _ua in net.urls))
        self.assertEqual(r["maerkte"]["forever.pvp.horde.eu"], {"status": "ausgelassen"})
        self.assertEqual(r["abrufe"], 2)

    def test_sperrminuten(self):
        for minute, erlaubt in ((9, True), (10, False), (16, False), (25, False), (26, True)):
            net = Netz({"forever.rp.alliance.us": 1})
            t = float(T0 - T0 % 3600 + minute * 60)
            r = mm.run(get=net, sleep=[].append, clock=lambda t=t: t, log=[].append)
            self.assertEqual(bool(net.urls), erlaubt, minute)
            self.assertEqual(r.get("abgelehnt", False), not erlaubt, minute)

    def test_zaehlt_abrufe_pausen_und_retry(self):
        net = Netz({"forever.pvp.horde.us": 3, "forever.normal.alliance.us": 2, "forever.rp.horde.kr": None}, gebremst={"forever.normal.alliance.us"})
        pausen, out = [], []
        r = mm.run(get=net, sleep=pausen.append, clock=lambda: float(T0), log=out.append, version="2.3.39")
        self.assertEqual(r["abrufe"], 5)                                     # 1 Liste + 3 Tabellen + 1 Wiederholung nach 429
        self.assertEqual(len(net.urls), 5)
        self.assertEqual(pausen, [3.0, 7, 3.0, 3.0])                          # sortiert: normal.alliance.us zuerst (429 -> Retry-After 7)
        self.assertEqual(r["maerkte"]["forever.pvp.horde.us"], {"status": 200, "bytes": r["maerkte"]["forever.pvp.horde.us"]["bytes"],
                                                                "sek": 0.0, "zeilen": 3, "alter_min": 10})
        self.assertEqual(r["maerkte"]["forever.rp.horde.kr"]["status"], 404)
        self.assertNotIn("kaputt", r["maerkte"])
        self.assertTrue(all("RaidMasterUploader/2.3.39" in ua and "Authorization" not in ua for _u, ua in net.urls))
        self.assertIn("Märkte: Abrufe 5; mit Daten 2;", "\n".join(out))

    def test_kopf_falscher_markt_oder_zeilen(self):
        with self.assertRaises(ValueError):
            mm.kopf(f"AHL1|forever/pvp/horde/eu|{T0}|1\n1:1\n".encode(), "forever.pvp.horde.us")
        with self.assertRaises(ValueError):
            mm.kopf(f"AHL1|forever/pvp/horde/eu|{T0}|2\n1:1\n".encode(), "forever.pvp.horde.eu")
        self.assertEqual(mm.kopf(f"AHL1|forever/pvp/horde/eu|{T0}|1\n1:1\n".encode(), "forever.pvp.horde.eu"), (T0, 1))

    def test_liste_als_reine_liste(self):
        self.assertEqual(mm.markt_ids(json.dumps(["forever.pvp.horde.eu", "forever/rp/alliance/us"]).encode()),
                         ["forever.pvp.horde.eu", "forever.rp.alliance.us"])

    def test_vorlage_nur_von_hand(self):
        yml = open(os.path.join(HERE, "zentral", "maerkte-messen.yml"), encoding="utf-8").read()
        self.assertIn("workflow_dispatch", yml)
        self.assertNotIn("schedule", yml)
        self.assertNotIn("secrets.", yml)                                    # kein Schlüssel nötig, keiner verteilt


if __name__ == "__main__":
    unittest.main()
