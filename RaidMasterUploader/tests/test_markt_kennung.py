"""MARKT-ALLE S2b (Uploader 2.3.41): Markt-Kennungen aus AHSentinel.lua (AHSentinelDB.markt, AHS 0.65.578) lesen und in stand.json melden –
nur Kennungen, nie Charakter-Namen."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402


def sv(markt: dict, crlf=True) -> bytes:
    z = ["AHSentinelDB = {", '["data"] = {', "},", '["markt"] = {']
    z += [f'["{k}"] = "{v}",' for k, v in markt.items()]
    z += ["},", '["markets"] = {', '["Alle|Horde"] = {', '["markt"] = "nicht-ich",', "},", "},", "}"]
    return ("\r\n" if crlf else "\n").join(z).encode()


class Lesen(unittest.TestCase):
    def test_kennungen_ohne_namen(self):
        d = sv({"Grimbart-Realm8": "forever.pvp.horde.eu", "Zweitchar-Realm8": "forever.pvp.horde.eu",
                "Alli-Realm2": "forever.normal.alliance.us", "Era-Firemaw": "era.?.horde.eu.firemaw"})
        self.assertEqual(daten.markt_kennungen(d), {"forever.pvp.horde.eu", "forever.normal.alliance.us", "era.?.horde.eu.firemaw"})
        self.assertEqual(daten.markt_kennungen(sv({"A-B": "forever.rp.horde.kr"}, crlf=False)), {"forever.rp.horde.kr"})

    def test_ungueltige_werte_ignoriert(self):
        d = sv({"A-B": "Forever.PvP.Horde.EU", "C-D": "kein markt", "E-F": "a.b", "G-H": "x" * 90 + ".a.b.c", "I-J": ""})
        self.assertEqual(daten.markt_kennungen(d), set())

    def test_ohne_markt_tabelle(self):
        self.assertEqual(daten.markt_kennungen(b"AHSentinelDB = {\n[\"data\"] = {\n},\n}"), set())


class ImStand(unittest.TestCase):
    """Liefern über den Nachbau aus test_daten (Lieferung): stand.json enthält "maerkte" (sortiert), keine Namen."""

    def test_stand_meldet_maerkte(self):
        import test_daten
        t = test_daten.Lieferung("test_du1_geaendert_ein_commit_unveraendert_keiner")
        t.setUp()
        try:
            t.write("AHSentinel.lua", sv({"Geheimname-Realm8": "forever.pvp.horde.eu", "Anderer-Realm8": "forever.rp.alliance.eu"}).decode(),
                    test_daten.T0)
            t.run_until(test_daten.T0 + 1, test_daten.T0 + 20)
            files = t.gh.files()
            stand = json.loads(files["stand.json"])
            self.assertEqual(stand["PC"]["maerkte"], ["forever.pvp.horde.eu", "forever.rp.alliance.eu"])
            self.assertNotIn("Geheimname", files["stand.json"].decode())
        finally:
            t.tearDown()

    def test_ohne_ahsentinel_leere_liste(self):
        import test_daten
        t = test_daten.Lieferung("test_du1_geaendert_ein_commit_unveraendert_keiner")
        t.setUp()
        try:
            t.write("RaidMaster.lua", "RaidMasterDB = {}\n", test_daten.T0)
            t.run_until(test_daten.T0 + 1, test_daten.T0 + 20)
            self.assertEqual(json.loads(t.gh.files()["stand.json"])["PC"]["maerkte"], [])
        finally:
            t.tearDown()


if __name__ == "__main__":
    unittest.main()
