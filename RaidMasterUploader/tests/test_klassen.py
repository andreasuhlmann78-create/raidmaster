"""ITEM-KLASSE: fcGroups aus AHSentinel.lua strikt lesen (zentral/klassen.py) – mit Gegenproben."""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "zentral"))
import klassen  # noqa: E402


def sv(block: str) -> str:
    return 'AHSentinelDB = {\n\t["version"] = 3,\n' + block + '\t["andere"] = {\n\t\t["x"] = "y",\n\t},\n}\n'


GUT = ('\t["fcGroups"] = {\n\t\t["n"] = 4,\n\t\t["s"] = {\n\t\t\t["metal"] = "2770,2771",\n\t\t\t["herb"] = "765",\n\t\t\t["gear3"] = "19019",\n'
       '\t\t},\n\t\t["t"] = 1796500000,\n\t\t["v"] = 1,\n\t},\n')


class Lesen(unittest.TestCase):
    def test_gueltig(self):
        self.assertEqual(klassen.lies(sv(GUT)), (1796500000, {2770: "metal", 2771: "metal", 765: "herb", 19019: "gear3"}))

    def test_ohne_block(self):
        self.assertIsNone(klassen.lies(sv("")))

    def test_falsche_fassung(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('["v"] = 1', '["v"] = 2'))))

    def test_fremde_klasse_ganz_verworfen(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('["herb"]', '["Kraut"]'))))

    def test_kaputte_ids(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('"765"', '"765,abc"'))))
        self.assertIsNone(klassen.lies(sv(GUT.replace('"765"', '"765,"'))))

    def test_anzahl_falsch(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('["n"] = 4', '["n"] = 5'))))

    def test_abgeschnitten(self):
        text = sv(GUT)
        self.assertIsNone(klassen.lies(text[:text.index('["herb"]')]))

    def test_ohne_t(self):
        self.assertIsNone(klassen.lies(sv(GUT.replace('\t\t["t"] = 1796500000,\n', ''))))

    def test_leere_gruppe_ok(self):
        g = GUT.replace('["n"] = 4', '["n"] = 3').replace('"765"', '""')
        self.assertEqual(klassen.lies(sv(g))[1], {2770: "metal", 2771: "metal", 19019: "gear3"})


class Vereinigen(unittest.TestCase):
    def test_neuestes_t_gewinnt_und_widerspruch_gezaehlt(self):
        out, w = klassen.vereinige([(100, {1: "herb", 3: "de"}), (200, {1: "metal", 2: "herb"}), (300, {2: "herb"}), (50, {1: "cloth"})])
        self.assertEqual((out, w), ({1: "metal", 2: "herb", 3: "de"}, 1))   # 1: herb/metal/cloth = 1 Item mit Widerspruch


if __name__ == "__main__":
    unittest.main()
