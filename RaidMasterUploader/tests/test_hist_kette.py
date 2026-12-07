"""HIST-KETTE (Befunde Supervisor 06.12. 10:27 MARKTWECHSEL und 07.12. 05:01 FEHLER) und Befund HIST-VOLLGAS1-TEMPO:
- ein fertiger Markt hält die Kette nicht an, solange ein anderer Markt mit Tabelle offen ist; "fertig" erst, wenn keiner mehr offen ist,
- "3 Fehler hintereinander" beendet nur den Lauf: "weiter", nächster Lauf nach 5 Min. Pause mit Takt ×2; erst 3 Fehler-Abbrüche in Folge -> "gestoppt",
- ein Lauf mit Erfolg setzt die Fehlerfolge zurück (keine Bremse ohne Ende),
- Tempo-Messwerte je Lauf im Protokoll; Median der letzten 50 Antworten > 1,5 s -> 1 gleichzeitiger Abruf, < 1,0 s -> wieder 2."""
from __future__ import annotations

import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fremd  # noqa: E402
import historie  # noqa: E402
import maerkte  # noqa: E402
import test_hist_allianz as ta  # noqa: E402
import test_historie as th  # noqa: E402


class Fehler(unittest.TestCase):
    setUp, tearDown, sleep, zweig = th.Ablauf.setUp, th.Ablauf.tearDown, th.Ablauf.sleep, th.Ablauf.zweig

    def lauf(self):
        return historie.Historie(self.api, self.net, "2.3.44", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append,
                                 voll=True, ausfuehrer=historie._Sofort()).lauf()

    def kein_netz(self, an: bool):
        if an:
            self.net.sonder["alle"] = OSError("kein Netz")
        else:
            self.net.sonder.pop("alle", None)

    def test_fehler_abbruch_kette_geht_weiter_mit_pause_und_takt_doppelt(self):
        self.net.dauer = 0.0
        self.kein_netz(True)
        self.assertEqual(self.lauf(), "weiter")                                        # früher "gebremst" -> Kette stand 12 Std.
        index, _ = self.zweig()
        ende1 = self.clock[0]
        self.assertEqual((index["fehler_abbrueche"], index["takt_faktor"]), (1, 2))
        self.assertEqual(index["pause_bis"], math.ceil(ende1 + historie.FEHLER_PAUSE))
        self.assertIn("Ende: 3 Fehler hintereinander", self.logs[-1])
        self.assertIn("Fehler-Abbruch 1/3 in Folge – Kette geht weiter: nächster Lauf nach 5 Min. Pause, Takt ×2.", self.logs[-1])
        self.kein_netz(False)
        n = len(self.net.calls)
        self.assertEqual(self.lauf(), "fertig")                                        # Netz wieder da: alles geholt
        b = [c[1] for c in self.net.calls[n:]]
        self.assertGreaterEqual(b[0], index["pause_bis"])                              # 5 Min. Pause vor dem ersten Abruf
        self.assertGreaterEqual(min(y - x for x, y in zip(b, b[1:])), 2 * 60 / 285 - 1e-6)   # Takt ×2
        self.assertIn("Historie: Pause nach Fehler-Abbruch (1. in Folge) – warte 300 s, Takt ×2.", self.logs)
        self.assertIn("Takt ×2 nach Fehler-Abbruch", self.logs[-1])
        self.assertIn("Fehlerfolge zurückgesetzt (Takt wieder ×1).", self.logs[-1])
        index, _ = self.zweig()
        self.assertEqual((index["fehler_abbrueche"], index["takt_faktor"], index["pause_bis"]), (0, 1, 0))

    def test_drei_fehler_abbrueche_in_folge_kette_gestoppt(self):
        self.net.dauer = 0.0
        self.kein_netz(True)
        self.assertEqual(self.lauf(), "weiter")
        self.assertEqual(self.lauf(), "weiter")
        index, _ = self.zweig()
        self.assertEqual((index["fehler_abbrueche"], index["takt_faktor"]), (2, 4))
        self.assertEqual(self.lauf(), "gestoppt")
        self.assertIn("KETTE GESTOPPT: 3 Fehler-Abbrüche in Folge", self.logs[-1])
        index, _ = self.zweig()
        self.assertEqual((index["fehler_abbrueche"], index["takt_faktor"], index["pause_bis"]), (0, 1, 0))   # von Hand angestossen: volle Versuche
        self.assertEqual(index["kette_gestoppt"], int(self.clock[0]))
        self.assertEqual(self.lauf(), "weiter")                                        # Neustart von Hand: wieder 1/3, keine Sperre
        index, _ = self.zweig()
        self.assertEqual(index["fehler_abbrueche"], 1)

    def test_erfolg_dazwischen_setzt_folge_zurueck(self):
        self.net.dauer = 0.0
        self.kein_netz(True)
        self.assertEqual(self.lauf(), "weiter")
        self.kein_netz(False)
        o = self.order
        for k in range(600, 1000):                                                    # Erfolg bis Item 600, dann wieder kein Netz
            self.net.sonder[o[k]] = OSError("kein Netz")
        self.assertEqual(self.lauf(), "weiter")
        index, _ = self.zweig()
        self.assertEqual(index["fehler_abbrueche"], 1)                                 # NICHT 2: der Lauf hatte Erfolge, die Folge begann neu
        self.assertEqual(index["takt_faktor"], 2)

    def test_kein_json_zaehlt_auch(self):
        self.net.dauer = 0.0
        self.net.sonder["alle"] = (200, {}, b"kein json")
        self.assertEqual(self.lauf(), "weiter")
        index, _ = self.zweig()
        self.assertEqual(index["fehler_abbrueche"], 1)

    def test_403_haelt_weiter_an(self):
        self.net.dauer = 0.0
        self.net.sonder["alle"] = (403, {}, b"")
        self.assertEqual(self.lauf(), "gebremst")                                      # 403: range nicht erlaubt – Kette hält (unverändert)


class Tempo(unittest.TestCase):
    setUp, tearDown, sleep, zweig = th.Ablauf.setUp, th.Ablauf.tearDown, th.Ablauf.sleep, th.Ablauf.zweig

    def test_messwerte_im_protokoll(self):
        self.net.dauer = 0.3
        historie.Historie(self.api, self.net, "2.3.44", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append,
                          voll=True, ausfuehrer=historie._Sofort()).lauf()
        t = [z for z in self.logs if z.startswith("Historie Tempo:")]
        self.assertEqual(len(t), 1)
        for teil in ("gleichzeitig Spitze 2", "Antwort Mittel 0.30 s", "90 % 0.30 s", "Zeit in Sicherungen", "in Takt/Fenster", "in Pausen"):
            self.assertIn(teil, t[0])
        m = [z for z in self.logs if z.startswith("Historie Antwort je Minute")]
        self.assertEqual(len(m), 1)
        self.assertIn("0: ", m[0])
        self.assertTrue(self.logs[-1].startswith("Historie (voll"))                    # Zusammenfassung bleibt die letzte Zeile

    def test_langsam_auf_1_und_zurueck_auf_2(self):
        gleichzeitig: list[int] = []
        orig_submit = historie._Sofort.submit
        offen = [0]

        class Zaehler(historie._Sofort):
            def submit(s, fn, *a):
                offen[0] += 1
                gleichzeitig.append(offen[0])
                return orig_submit(s, fn, *a)
        ex = Zaehler()
        h = historie.Historie(self.api, self.net, "2.3.44", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append,
                              voll=True, ausfuehrer=ex)
        orig_wait = historie.concurrent.futures.wait

        def wait(fs, return_when=None):
            r = orig_wait(fs, return_when=return_when)
            offen[0] -= len(r.done)
            return r
        anz = [0]

        def get(url, headers):
            anz[0] += 1
            self.net.dauer = 2.0 if anz[0] <= 100 else 0.2                              # erst langsam (2 s), dann schnell
            return self.net(url, headers)
        h.get = get
        historie.concurrent.futures.wait = wait
        try:
            h.lauf()
        finally:
            historie.concurrent.futures.wait = orig_wait
        log = "\n".join(self.logs)
        self.assertIn("Antwort langsam (Median der letzten 50 2.00 s > 1.5 s) – nur noch 1 gleichzeitig.", log)
        self.assertIn("Antwort wieder schnell", log)
        self.assertIn("Wechsel: Abruf 50: Median 2.00 s -> 1 gleichzeitig", log)
        i1 = 50
        self.assertEqual(max(gleichzeitig[:i1]), 2)                                     # vorher 2 gleichzeitig
        j = next(k for k in range(i1, len(gleichzeitig)) if gleichzeitig[k] == 2)       # wieder 2 erst nach "schnell"
        self.assertTrue(all(g == 1 for g in gleichzeitig[i1:j]))
        self.assertGreater(j, 100)


class Marktwechsel(unittest.TestCase):
    tearDown, sleep = th.Ablauf.tearDown, th.Ablauf.sleep
    maerkte_zweig, index_fertig = ta.Allianz.maerkte_zweig, ta.Allianz.index_fertig

    def setUp(self):
        ta.Allianz.setUp(self)
        import zentral
        alt = zentral.uploader_version
        zentral.uploader_version = lambda: "2.3.44"
        self.addCleanup(setattr, zentral, "uploader_version", alt)
        self.net.dauer = 0.0

    def run_(self):
        return historie.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": th.TOKEN}, get=self.net, sleep=self.sleep,
                            clock=lambda: self.clock[0], log=self.logs.append)

    def test_markt_fertig_naechster_offen_weiter(self):
        self.maerkte_zweig({maerkte.FEST[0]: ta.tab(maerkte.FEST[0])})
        self.assertEqual(self.run_(), "weiter")                                        # Horde fertig, pvp-Allianz offen -> Kette geht weiter
        self.assertIn(f"Historie: {fremd.MARKT} fertig – nächster offener Markt {maerkte.FEST[0]}, Kette geht weiter.", self.logs)
        self.assertEqual(historie.waehle_markt(self.api, "7d", self.clock[0], lambda *_: None)[0], maerkte.FEST[0])

    def test_letzter_markt_fertig(self):
        self.assertEqual(self.run_(), "fertig")                                        # kein anderer Markt mit Tabelle -> Ende (nie endlos)

    def test_alle_schon_fertig_im_index_gesichert(self):
        """Lauf findet 0 offene Items: "fertig" muss im Index stehen, sonst wählt run() denselben Markt wieder (Endlos-Gefahr)."""
        self.maerkte_zweig({maerkte.FEST[0]: ta.tab(maerkte.FEST[0])})
        h = historie.Historie(self.api, self.net, "2.3.44", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append, voll=True,
                              ausfuehrer=historie._Sofort())
        self.assertEqual(h.lauf(), "fertig")                                           # 1. Lauf holt alles
        index, _ = th.Ablauf.zweig(self)
        del index["fertig"]["7d"]                                                       # Zustand wie vor dem Befund: Items da, "fertig" fehlt
        head, files, _ = h._lesen()
        h._sichern(head, files, index, {})
        n = len(self.net.calls)
        self.assertEqual(self.run_(), "weiter")                                        # 0 Abrufe, Index gesichert, nächster Markt
        self.assertEqual(len(self.net.calls), n)                                        # kein Abruf
        index, _ = th.Ablauf.zweig(self)
        self.assertIn("7d", index["fertig"])


if __name__ == "__main__":
    unittest.main()
