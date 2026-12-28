"""STARTPREISE3: Items OHNE AHledger-Tabellenzeile, deren eigene Preise nur von höchstens 2 Stück kommen, nicht in die Startdatei (wie START-AUSREISSER).
Param.lua bleibt unverändert. Gegenproben."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gehirn  # noqa: E402
import startpreise  # noqa: E402
import test_gehirn as tg  # noqa: E402

H = 3600


class Regel(unittest.TestCase):
    def test_grenzen(self):
        t = tg.T0
        f = gehirn.eigen_ohne_beleg
        self.assertEqual(f([(t - H, 100, 1), (t - 2 * H, 100, 2)], t, 2), "wenige Stunden")              # 2 Stundenwerte -> wenige
        self.assertIsNone(f([(t - H, 100, 1), (t - 2 * H, 100, 3)], t, 2))                              # eine Stunde mit 3 Stück -> Beleg
        self.assertIsNone(f([(t - H, 100, -1)], t, 2))                                                  # Menge unbekannt -> behalten
        self.assertIsNone(f([], t, 2))
        self.assertIsNone(f([(t + H, 100, 1)], t, 2))                                                   # nur Zukunft -> keine Stundenwerte
        self.assertEqual(f([(t - 20 * 86400, 100, 50), (t - H, 100, 1)], t, 2), "wenige Stunden")      # älter als 14 Tage zählt nicht
        self.assertEqual(f([(t - H, 100, 1), (t - H + 60, 200, 9)], t, 2), "wenige Stunden")            # unterer Median der Stunde: Menge 1
        # STARTPREISE3b: 3 Stundenwerte, gleicher Preis -> echter Wert, bleibt; Spannweite genau 3 -> bleibt; über 3 -> weg
        drei = lambda a, b, c: [(t - 3 * H, a, 1), (t - 2 * H, b, 1), (t - H, c, 1)]
        self.assertIsNone(f(drei(100, 100, 100), t, 2))
        self.assertIsNone(f(drei(100, 300, 200), t, 2))
        self.assertEqual(f(drei(100, 301, 200), t, 2), "Spannweite")
        self.assertIsNone(f(drei(100, 301, 200)[:2] + [(t - H, 200, 3)], t, 2))                         # Spannweite, aber eine Stunde mit 3 Stück


class ImGehirn(unittest.TestCase):
    setUp, tearDown, lage, zweig, lauf = tg.ImJob.setUp, tg.ImJob.tearDown, tg.ImJob.lage, tg.ImJob.zweig, tg.ImJob.lauf

    def test_startdatei(self):
        t = tg.T0 - tg.T0 % H
        # 2521: ohne Tabellenzeile, nur 1 Stück -> weg (wenige Stunden); 13895: ohne Zeile, 2 Stück -> weg; 10: ohne Zeile, 5 Stück -> bleibt;
        # 1395: ohne Zeile, 6 Stunden je 1 Stück, gleicher Preis -> bleibt (3b); 2620: 4 Stunden je 1 Stück, Spannweite 10 -> weg (Spannweite);
        # 8: MIT Tabellenzeile (Beleg aus AHledger) und eigenen Einzelangeboten -> bleibt (Regel nur ohne Zeile); 11: ohne Zeile, Menge unbekannt -> bleibt
        hist = {2521: [(t - 3 * H, 1_009_300, 1), (t - 2 * H, 1_009_300, 1)], 13895: [(t - H, 20_000_000, 2)], 10: [(t - H, 500, 5)],
                8: [(t - H, 5000, 1)], 11: [(t - H, 700, -1)],
                1395: [(t - k * H, 7800, 1) for k in range(1, 7)], 2620: [(t - k * H, p, 1) for k, p in ((1, 1000), (2, 10000), (3, 2000), (4, 3000))]}
        self.lage(hist, {8: (1, 5000, 3, 1, 1, 5)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        z = self.zweig()
        text = z[startpreise.DATEI].decode()
        for i in (2521, 13895, 2620):
            self.assertNotIn(f"[{i}]=", text)
            self.assertIn(f"[{i}] = {{", z[gehirn.PARAM].decode())             # Param.lua unverändert (nur die Startdatei)
        for i in (8, 10, 11, 1395):
            self.assertIn(f"[{i}]=", text)
        startpreise.pruefen(text, t + 60)
        meta = json.loads(z[gehirn.META])
        self.assertEqual(meta["start_ohne_beleg_eigen"], [2521, 2620, 13895])
        self.assertEqual(meta["start_ohne_beleg_eigen_grund"], {"Spannweite": 1, "wenige Stunden": 2})
        self.assertEqual(meta["start_items"], 4)
        self.assertIn("Startpreise: 3 Items ohne AHledger-Zeile, deren eigene Preise nur von ≤ 2 Stück kommen (wenige Stunden oder Spannweite > 3), "
                      "weggelassen: 2521, 2620, 13895.", "\n".join(self.out))

    def test_keine_meldung_ohne_fall(self):
        t = tg.T0 - tg.T0 % H
        self.lage({10: [(t - H, 500, 5)]}, {8: (1, 5000, 3, 1, 1, 5)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual((meta["start_ohne_beleg_eigen"], meta["start_ohne_beleg_eigen_grund"]), ([], {}))
        self.assertFalse(any("ohne AHledger-Zeile" in z for z in self.out))


if __name__ == "__main__":
    unittest.main()
