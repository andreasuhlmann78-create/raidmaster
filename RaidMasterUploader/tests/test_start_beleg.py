"""BEFUND START-AUSREISSER (Supervisor 07.12. 10:57): Items ohne Beleg im Markt (0 Verkäufe in 30 Tagen UND ≤ 2 Angebote) kommen nicht in die Startdatei."""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import startpreise  # noqa: E402
import test_gehirn as tg  # noqa: E402

H = 3600


class Regel(unittest.TestCase):
    def test_grenzen(self):
        z = lambda menge, ax: (1, 120000000, menge, 1, 1, 1, 1, ax)
        self.assertTrue(startpreise.ohne_beleg(z(1, 0)))                       # Beleg 1728: 1 Angebot, 0 Verkäufe
        self.assertTrue(startpreise.ohne_beleg(z(2, 0)))
        self.assertFalse(startpreise.ohne_beleg(z(3, 0)))                      # 3 Angebote: Markt da
        self.assertFalse(startpreise.ohne_beleg(z(1, 1)))                      # 0,1 Verkäufe/Tag: Beleg
        self.assertFalse(startpreise.ohne_beleg(z(1, None)))                   # Absatz unbekannt: behalten
        self.assertFalse(startpreise.ohne_beleg(None))                         # nicht in der Tabelle (nur eigene Scans): behalten
        self.assertTrue(startpreise.ohne_beleg(z(None, 0)))                    # Menge unbekannt zählt als 0


class ImGehirn(unittest.TestCase):
    setUp, tearDown, lage, zweig, lauf = tg.ImJob.setUp, tg.ImJob.tearDown, tg.ImJob.lage, tg.ImJob.zweig, tg.ImJob.lauf

    def test_startdatei_ohne_beleg(self):
        t = tg.T0 - tg.T0 % H
        # 7: 1 Angebot, 0 Verkäufe -> weg; 8: 3 Angebote, 0 Verkäufe -> bleibt; 9: Verkäufe -> bleibt; 10: nur eigener Scan -> bleibt
        self.lage({10: [(t - H, 500)]}, {7: (1, 120000000, 1, 1, 1, 0), 8: (1, 5000, 3, 1, 1, 0), 9: (1, 7000, 1, 1, 1, 5)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        text = self.zweig()[startpreise.DATEI].decode()
        self.assertNotIn("[7]=", text)
        for i in (8, 9, 10):
            self.assertIn(f"[{i}]=", text)
        info = startpreise.pruefen(text, t + 60)
        self.assertEqual(info["items"], 3)
        import json
        import gehirn
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual((meta["start_items"], meta["start_ohne_beleg"]), (3, 1))
        self.assertIn("Startpreise: 3 Items, 1 ohne Beleg weggelassen (0 Verkäufe in 30 Tagen und ≤ 2 Angebote)", "\n".join(self.out))


if __name__ == "__main__":
    unittest.main()
