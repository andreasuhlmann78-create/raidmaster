"""AHL-VORRANG1 (17.12.2026): Die Zentrale wartet die Abruf-Stunde eines Uploaders nicht ab, wenn die geteilte Tabelle ≥ 2 Std. alt ist und der letzte
Abruf nicht von ihr kam. Hintergrund AHL-STALL1: Uploader bis 2.3.45 verwerfen die 11-Felder-Tabelle, setzen aber "abruf" – mit Takt 5 Min. kamen sie
der Zentrale (Cron :17, oft 20+ Min. später) jede Stunde zuvor, und die Zentrale wartete jedes Mal ("wartet")."""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
import test_zentral  # noqa: E402  (Hilfen; Klassen nicht importieren, sonst sammelt pytest deren Tests doppelt)
from test_daten import TOKEN  # noqa: E402
from test_fremd_teil import T0, table  # noqa: E402


class Vorrang(unittest.TestCase):
    setUp, tearDown, haupt, kopf = test_zentral.Zentral.setUp, test_zentral.Zentral.tearDown, test_zentral.Zentral.haupt, test_zentral.Zentral.kopf
    kaputt, uploader = test_zentral.Zentral.kaputt, test_zentral.Zentral.uploader

    def lage(self, alter_h: float, **abruf):
        """Geteilte Tabelle (von zentral), vor alter_h Std. geholt; dazu ein späterer Abruf (abruf=…, abruf_von=…, nicht_vor=…)."""
        sh = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "x")
        g = int(self.clock[0] - alter_h * 3600)
        sh.write(dict({"format": 1, "markt": fremd.MARKT, "stand": g - 60, "geholt": g, "abruf": g, "von": fremd.ZENTRAL, "etag": '"alt"'}, **abruf),
                 table=table(g - 60))

    def ergebnis(self):
        self.haupt()
        z = [x for x in self.out if x.startswith("AHledger zentral: Ergebnis ")]
        return z[0].split("Ergebnis ")[1].split(";")[0]

    def test_uploader_kam_zuvor_zentrale_holt_trotzdem(self):
        self.lage(3, abruf=int(self.clock[0]) - 600, abruf_ergebnis="Tabelle verworfen (Zeile 2 ungültig)", abruf_von="1a2b")
        self.assertEqual(self.ergebnis(), "ok")
        meta, _ = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "x").read()
        self.assertEqual(meta["geholt"], int(self.clock[0]))

    def test_alter_uploader_ohne_abruf_von(self):
        self.lage(3, abruf=int(self.clock[0]) - 600)                                     # Uploader bis 2.3.45 schreiben kein abruf_von
        self.assertEqual(self.ergebnis(), "ok")

    def test_gegenprobe_eigener_abruf_zaehlt_weiter(self):
        self.lage(3, abruf=int(self.clock[0]) - 600, abruf_von=fremd.ZENTRAL)
        self.assertEqual(self.ergebnis(), "wartet")

    def test_gegenprobe_junge_tabelle_wartet(self):
        self.lage(1.5, abruf=int(self.clock[0]) - 600, abruf_von="1a2b")                 # < 2 Std.: Stunde des Uploaders gilt
        self.assertEqual(self.ergebnis(), "wartet")

    def test_nicht_vor_gilt_immer(self):
        self.lage(3, abruf=int(self.clock[0]) - 600, abruf_von="1a2b", nicht_vor=int(self.clock[0]) + 1800)   # AHledger 429/503
        self.assertEqual(self.ergebnis(), "wartet")

    def test_hoechstens_einmal_je_stunde_wenn_es_scheitert(self):
        self.lage(3, abruf=int(self.clock[0]) - 3000, abruf_von="1a2b")
        self.kaputt()                                                                     # auch die Zentrale bekommt eine ungültige Lieferung
        self.assertEqual(self.ergebnis(), "verworfen")
        meta, _ = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "x").read()
        self.assertEqual((meta["abruf"], meta["abruf_von"]), (int(self.clock[0]), fremd.ZENTRAL))
        self.clock[0] += 1800                                                             # Stunde des Uploaders wäre um, die eigene nicht
        self.kaputt(False)
        self.assertEqual(self.ergebnis(), "wartet")


    def test_uploader_ohne_vorrang(self):
        self.lage(3, abruf=int(self.clock[0]) - 600, abruf_von="9f9f")                 # anderer Uploader hat eben geholt
        f, net = self.uploader("PC")
        self.assertEqual(f._tick_shared(self.clock[0]), "wartet")                       # Uploader warten wie bisher
        self.assertEqual(net.calls, [])

if __name__ == "__main__":
    unittest.main()
