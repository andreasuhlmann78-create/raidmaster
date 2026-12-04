"""T-W4-MESSEN (04.12.2026): Verdichten je Item – tiefster Stückpreis, Gesamtmenge, Basis-36-Format, Summen, Geheimnisse geschwärzt.
Kein Netz (http ersetzt). Start: python3 -I -m unittest discover -s RaidMasterBot/tests"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import blizzard_api_check as bac  # noqa: E402
import blizzard_verdichten as bv  # noqa: E402

CID, SEC, TOK = "client-id-123456", "sehr-geheim-987654", "token-abcdef"


def fake_http(url, headers, data=None, timeout=60):
    path = url.split("?")[0]
    if "oauth.battle.net" in url:
        return 200, json.dumps({"access_token": TOK}).encode(), {}
    if path.endswith("/auctions/commodities"):
        return 200, json.dumps({"auctions": [
            {"item": {"id": 10}, "quantity": 5, "unit_price": 300},
            {"item": {"id": 10}, "quantity": 2, "unit_price": 200},
            {"item": {"id": 11}, "quantity": 1, "unit_price": 36}]}).encode(), {"last-modified": "LM"}
    if path.endswith("/connected-realm/index") and "dynamic-classic-" in url:
        return 200, json.dumps({"connected_realms": [{"href": "https://x/data/wow/connected-realm/4440?n"}]}).encode(), {}
    if path.endswith("/connected-realm/4440/auctions"):
        return 200, json.dumps({"auctions": [
            {"item": {"id": 7}, "quantity": 20, "buyout": 2000},      # 100 je Stück
            {"item": {"id": 7}, "quantity": 1, "buyout": 90},
            {"item": {"id": 8}, "quantity": 3, "bid": 50},             # ohne Sofortkauf: nicht gezählt
            {"item": {"id": 9}, "quantity": 0, "buyout": 5}]}).encode(), {}
    return 404, b"{}", {}


class Verdichten(unittest.TestCase):
    def test_b36(self):
        self.assertEqual([bv.b36(x) for x in (0, 35, 36, 1295)], ["0", "z", "10", "zz"])

    def test_condense(self):
        w = bv.condense([{"item": {"id": 10}, "quantity": 5, "unit_price": 300},
                         {"item": {"id": 10}, "quantity": 2, "unit_price": 200}], True)
        self.assertEqual(w, {10: [200, 7]})
        p = bv.condense([{"item": {"id": 7}, "quantity": 20, "buyout": 2000}, {"item": {"id": 7}, "quantity": 1, "buyout": 90},
                         {"item": {"id": 8}, "quantity": 3, "bid": 50}], False)
        self.assertEqual(p, {7: [90, 21]})
        self.assertEqual(bv.encode({11: [36, 1], 10: [200, 7]}), b"a,5k,7\nb,10,1")

    def test_T_W4_MESSEN_lauf(self):
        orig = bac.http
        bac.http = fake_http
        lines = []
        try:
            res = bv.run(CID, SEC, lines.append, regions=("eu",))
        finally:
            bac.http = orig
        text = "\n".join(lines)
        self.assertNotIn(SEC, text)
        self.assertNotIn(CID, text)
        self.assertEqual([(r["art"], r["items"], r["auktionen"]) for r in res], [("waren", 2, 3), ("progression", 1, 4)])
        self.assertIn("Last-Modified LM", text)
        self.assertIn("GESAMT: 3 Items", text)


if __name__ == "__main__":
    unittest.main()
