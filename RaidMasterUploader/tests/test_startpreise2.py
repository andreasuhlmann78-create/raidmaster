"""BEFUND STARTPREISE2: eigene Preise über der Goldgrenze (2^31 − 1 Kupfer) – z. B. 1e10 bei Item 2521 am 23.12. – kommen nie in Prior, Param.lua oder
Start.lua; die Startdatei besteht danach die Veröffentlichungs-Prüfung (startpreise.pruefen, unverändert streng). Gegenproben."""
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


class Lesen(unittest.TestCase):
    def test_goldgrenze(self):
        self.assertEqual(gehirn.GOLDGRENZE, 2 ** 31 - 1)
        v = {}
        h = gehirn.lies_history(tg.sv({2521: [(tg.T0, 10_000_000_000, 1), (tg.T0 + 1, 5_000_000, 2)], 24282: [(tg.T0, 50_000_000_994, 1)],
                                       7: [(tg.T0, gehirn.GOLDGRENZE, 1)]}), v)
        self.assertEqual(h, {2521: [(tg.T0 + 1, 5_000_000, 2)], 7: [(tg.T0, gehirn.GOLDGRENZE, 1)]})   # genau die Grenze bleibt
        self.assertEqual(v, {2521: 1, 24282: 1})
        self.assertEqual(gehirn.lies_history(tg.sv({2521: [(tg.T0, 10_000_000_000, 1)]})), {})          # ohne Zähler: ebenso verworfen


class ImGehirn(unittest.TestCase):
    setUp, tearDown, lage, zweig, lauf = tg.ImJob.setUp, tg.ImJob.tearDown, tg.ImJob.lage, tg.ImJob.zweig, tg.ImJob.lauf

    def test_mondpreis_nie_in_den_dateien(self):
        t = tg.T0 - tg.T0 % H
        # 2521 wie am 23./24.12.: vier eigene Preise 1e10 (1 Angebot), danach 1 009 300; 10: normaler eigener Scan
        hist = {2521: [(t - 30 * H, 10_000_000_000), (t - 29 * H, 10_000_000_000), (t - 27 * H, 10_000_000_000), (t - 23 * H, 10_000_000_000),
                       (t - 5 * H, 1_009_300), (t - 4 * H, 1_009_300), (t - 3 * H, 1_009_300)], 10: [(t - H, 500)]}
        self.lage(hist, {8: (1, 5000, 3, 1, 1, 0)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        z = self.zweig()
        text = z[startpreise.DATEI].decode()
        info = startpreise.pruefen(text, t + 60)                                # Veröffentlichungs-Prüfung unverändert streng – besteht
        self.assertEqual(info["items"], 3)
        self.assertIn("[2521]={1009300,", text)                                 # Wert aus den kaufbaren Preisen
        self.assertNotIn("10000000000", text + z[gehirn.PARAM].decode())
        meta = json.loads(z[gehirn.META])
        self.assertEqual(meta["ueber_goldgrenze"], {"2521": 4})
        self.assertIn("Gehirn: 4 eigene Preise über der Goldgrenze (214 748 g) verworfen – Items 2521 (nie kaufbar).", "\n".join(self.out))

    def test_ohne_mondpreis_keine_meldung(self):
        t = tg.T0 - tg.T0 % H
        self.lage({10: [(t - H, 500)]}, {8: (1, 5000, 3, 1, 1, 0)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        self.assertEqual(json.loads(self.zweig()[gehirn.META])["ueber_goldgrenze"], {})
        self.assertFalse(any("Goldgrenze" in z for z in self.out))

    def test_pruefung_lehnt_weiter_ab(self):
        # Gegenprobe zur Veröffentlichung: eine Datei mit 1e10 lehnt die Prüfung weiter ab (nicht gelockert)
        text = startpreise.start_lua(tg.T0, tg.T0 + 60, {2521: (10_000_000_000, "e"), 10: (500, "e")})
        with self.assertRaises(ValueError):
            startpreise.pruefen(text, tg.T0 + 60)

    def test_zweites_netz_prior(self):
        # Prior über der Grenze (z. B. aus AHledger) kommt nicht in Param.lua/Start.lua
        t = tg.T0 - tg.T0 % H
        self.lage({10: [(t - H, 500)]}, {8: (1, 5000, 3, 1, 1, 0), 9: (1, 3_000_000_000, 3, 1, 1, 5)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        z = self.zweig()
        self.assertNotIn("[9]=", z[startpreise.DATEI].decode())
        self.assertNotIn("[9] = {", z[gehirn.PARAM].decode())
        self.assertIn("Gehirn: Item 9 Wert", "\n".join(self.out))
        startpreise.pruefen(z[startpreise.DATEI].decode(), t + 60)


if __name__ == "__main__":
    unittest.main()
