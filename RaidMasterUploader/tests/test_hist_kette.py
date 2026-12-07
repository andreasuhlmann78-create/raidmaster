"""HIST-KETTE (Befunde Supervisor 06.12. 10:27 MARKTWECHSEL und 07.12. 05:01 FEHLER) und Befund HIST-VOLLGAS1-TEMPO:
- ein fertiger Markt hält die Kette nicht an, solange ein anderer Markt mit Tabelle offen ist; "fertig" erst, wenn keiner mehr offen ist,
- "3 Fehler hintereinander" beendet nur den Lauf: "weiter", nächster Lauf nach 5 Min. Pause mit Takt ×2; erst 3 Fehler-Abbrüche in Folge -> "gestoppt",
- ein Lauf mit Erfolg setzt die Fehlerfolge zurück (keine Bremse ohne Ende),
- HIST-TEMPO2 (Auftrag 07.12. 05:14): gleichzeitige Abrufe 2 -> 4 -> 8 -> 16 je Stufe gemessen (Median +50 %, Timeouts, 429 -> eine zurück), Timeout 75 s,
  Timeout-Items später erneut statt Abbruch, je Lauf "erledigt x von y, Tempo z/Min., Rest ca. n Std."."""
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
    """HIST-TEMPO2: Stufen 2 -> 4 -> 8 -> 16, je Stufe gemessen; Timeouts später erneut; Fortschritt je Lauf."""
    setUp, tearDown, sleep, zweig = th.Ablauf.setUp, th.Ablauf.tearDown, th.Ablauf.sleep, th.Ablauf.zweig

    def lauf(self, dauer=lambda offen, iid, n: 0.3, sonder=lambda offen, iid, n: None):
        """Lauf mit Zähl-Ausführer: gleichzeitig[k] = laufende Abrufe beim k-ten Beginn; dauer/sonder je (laufend, Item, wievielter Abruf dieses Items)."""
        self.gleichzeitig: list[int] = []
        offen = [0]
        je_item: dict = {}
        orig_submit = historie._Sofort.submit
        test = self

        class Zaehler(historie._Sofort):
            def submit(s, fn, *a):
                offen[0] += 1
                test.gleichzeitig.append(offen[0])
                return orig_submit(s, fn, *a)

        def get(url, headers):
            iid = int(url.split("/")[-1].split("?")[0])
            je_item[iid] = je_item.get(iid, 0) + 1
            self.net.dauer = dauer(offen[0], iid, je_item[iid])
            x = sonder(offen[0], iid, je_item[iid])
            if x is not None:
                self.net.calls.append((iid, self.clock[0], url, dict(headers)))
                self.clock[0] += self.net.dauer
                if isinstance(x, BaseException):
                    raise x
                return x
            return self.net(url, headers)
        orig_wait = historie.concurrent.futures.wait

        def wait(fs, return_when=None):
            r = orig_wait(fs, return_when=return_when)
            offen[0] -= len(r.done)
            return r
        historie.concurrent.futures.wait = wait
        try:
            return historie.Historie(self.api, get, "2.3.44", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append,
                                     voll=True, ausfuehrer=Zaehler()).lauf()
        finally:
            historie.concurrent.futures.wait = orig_wait

    def text(self):
        return "\n".join(self.logs)

    def test_messwerte_und_fortschritt_im_protokoll(self):
        self.assertEqual(self.lauf(), "fertig")
        t = [z for z in self.logs if z.startswith("Historie Tempo:")]
        self.assertEqual(len(t), 1)
        for teil in ("gleichzeitig Spitze 16", "Stufe Start 2 Ende 16 (nächster Lauf 16)", "Zeitüberschreitungen 0", "Antwort Mittel 0.30 s",
                     "90 % 0.30 s", "Zeit in Sicherungen", "in Takt/Fenster", "in Pausen"):
            self.assertIn(teil, t[0])
        f = [z for z in self.logs if z.startswith("Historie Fortschritt")]
        self.assertEqual(len(f), 1)
        self.assertRegex(f[0], r"^Historie Fortschritt forever\.pvp\.horde\.eu range 7d: erledigt 1000 von 1000, Tempo \d+/Min\. \(ohne Pausen\), Rest ca\. 0\.0 Std\.$")
        self.assertEqual(len([z for z in self.logs if z.startswith("Historie Antwort je Minute")]), 1)
        self.assertTrue(self.logs[-1].startswith("Historie (voll"))                    # Zusammenfassung bleibt die letzte Zeile

    def test_fortschritt_rest_in_stunden(self):
        self.clock[0] = float(historie.NEU_AB + 21 * 60)                               # ab 10.12. ohne Schlüssel 28,5/Min. -> Zeitgrenze
        self.assertEqual(self.lauf(dauer=lambda o, i, n: 0.0), "weiter")
        f = [z for z in self.logs if z.startswith("Historie Fortschritt")][0]
        erledigt = int(f.split("erledigt ")[1].split(" von")[0])
        tempo = int(f.split("Tempo ")[1].split("/Min.")[0])
        rest_std = float(f.split("Rest ca. ")[1].split(" Std.")[0])
        self.assertEqual(tempo, 28)                                                     # 627 in 22 Min. ≈ 28,5/Min.
        self.assertAlmostEqual(rest_std, (1000 - erledigt) / (erledigt / 22) / 60, delta=0.1)   # unabhängig nachgerechnet

    def test_stufen_hoch_bis_16_und_gemerkt(self):
        self.lauf()
        log = self.text()
        for a, b in ((2, 4), (4, 8), (8, 16)):
            self.assertIn(f"Historie: Stufe {a}: 24 Antworten, Median 0.30 s", log)
            self.assertIn(f"-> hoch auf {b} gleichzeitig.", log)
        self.assertEqual(max(self.gleichzeitig), 16)
        self.assertEqual(max(self.gleichzeitig[:24]), 2)                                # erst 24 Antworten auf Stufe 2
        index, _ = self.zweig()
        self.assertEqual(index["parallel"], 16)
        index["fertig"] = {}
        index["items"] = {}
        h = historie.Historie(self.api, self.net, "x", log=self.logs.append, clock=lambda: self.clock[0], sleep=self.sleep)
        head, files, _ = h._lesen()
        h._sichern(head, files, index, {})
        self.lauf()
        self.assertEqual(max(self.gleichzeitig[:16]), 16)                               # nächster Lauf beginnt mit der gemerkten Stufe
        self.assertIn("Stufe Start 16", [z for z in self.logs if z.startswith("Historie Tempo:")][-1])

    def test_median_steigt_um_mehr_als_50_prozent_eine_stufe_zurueck(self):
        self.lauf(dauer=lambda o, i, n: 1.4 if o <= 4 else 2.5)
        log = self.text()
        self.assertIn("Historie: Stufe 8: 24 Antworten, Median 2.50 s (Stufe 4: 1.40 s), Timeouts 0, 429/503 0 -> zurück auf 4 gleichzeitig.", log)
        self.assertNotIn("auf 16 gleichzeitig", log)
        k = next(n for n, g in enumerate(self.gleichzeitig) if g > 4)
        self.assertLessEqual(max(self.gleichzeitig[k + 24:]), 4)                         # nach den 24 Proben der Stufe 8 nie mehr über 4
        index, _ = self.zweig()
        self.assertEqual(index["parallel"], 4)

    def test_rauschen_unter_2_s_stuft_nicht_zurueck(self):
        """Befund HIST-TEMPO2-STUFE, Zahlen aus Lauf 47754160232: Stufe 8 Median 0,26 s, Stufe 16 Median 0,48 s (+85 %) -> KEIN Rückschritt."""
        self.lauf(dauer=lambda o, i, n: 0.26 if o <= 8 else 0.48)
        log = self.text()
        self.assertIn("Historie: Stufe 8: 24 Antworten, Median 0.26 s", log)
        self.assertNotIn("zurück", log)
        self.assertEqual(max(self.gleichzeitig), 16)
        self.assertIn("Stufe Start 2 Ende 16 (nächster Lauf 16)", [z for z in self.logs if z.startswith("Historie Tempo:")][0])   # bleibt auf 16
        index, _ = self.zweig()
        self.assertEqual(index["parallel"], 16)

    def test_ueber_50_prozent_aber_genau_2_s_bleibt(self):
        self.lauf(dauer=lambda o, i, n: 1.0 if o <= 4 else 2.0)                       # +100 %, aber nicht ÜBER 2 s
        self.assertNotIn("zurück", self.text())

    def test_anstieg_genau_50_prozent_bleibt(self):
        self.lauf(dauer=lambda o, i, n: 2.0 if o <= 4 else 3.0)                       # über 2 s, aber genau +50 %
        self.assertIn("Stufe 8: 24 Antworten, Median 3.00 s (Stufe 4: 2.00 s), Timeouts 0, 429/503 0 -> hoch auf 16", self.text())

    def test_timeouts_gehaeuft_eine_stufe_zurueck(self):
        r = self.lauf(sonder=lambda o, i, n: TimeoutError("timed out") if o >= 5 and i % 3 == 0 and n == 1 else None)
        log = self.text()
        self.assertRegex(log, r"Historie: Stufe 8: 24 Antworten, Median 0\.30 s \(Stufe 4: 0\.30 s\), Timeouts [2-9]\d*, 429/503 0 -> zurück auf 4 gleichzeitig\.")
        self.assertEqual(r, "fertig")                                                   # Timeout-Items später erneut geholt

    def test_429_gehaeuft_eine_stufe_zurueck(self):
        o = self.order
        ziel = {o[30], o[33]}                                                          # beide in Stufe 4 (Abruf 25–48)
        self.lauf(sonder=lambda of, i, n: (429, {}, b"") if i in ziel and n == 1 else None)
        self.assertIn("429/503 2 -> zurück auf 2 gleichzeitig.", self.text())

    def test_timeout_item_spaeter_erneut_statt_abbruch(self):
        o = self.order
        ziel = {o[5], o[6], o[7]}                                                      # 3 Timeouts hintereinander auf Stufe 2: KEIN Abbruch (Grenze 4)
        r = self.lauf(sonder=lambda of, i, n: TimeoutError("timed out") if i in ziel and n == 1 else None)
        self.assertEqual(r, "fertig")
        for iid in ziel:
            nr = [k for k, c in enumerate(self.net.calls) if c[0] == iid]
            self.assertEqual(len(nr), 2)                                                # 1× Timeout, 1× später erneut
            self.assertGreaterEqual(nr[1] - nr[0], historie.TIMEOUT_NOCHMAL_NACH)
        self.assertIn(f"Historie: Item {o[5]}: Zeitüberschreitung (75 s) – kommt später noch 1× dran.", self.logs)
        self.assertNotIn("Fehler hintereinander", self.text())
        self.assertIn("Zeitüberschreitungen 3 (davon später erneut 3)", self.text())

    def test_zweiter_timeout_bleibt_offen_fuer_naechsten_lauf(self):
        o = self.order
        r = self.lauf(sonder=lambda of, i, n: TimeoutError("timed out") if i == o[5] else None)
        self.assertEqual(r, "weiter")                                                   # 999 geholt, 1 offen
        self.assertIn(f"Historie: Item {o[5]}: Zeitüberschreitung (75 s) – bleibt offen (nächster Lauf).", self.logs)
        self.assertEqual(len([c for c in self.net.calls if c[0] == o[5]]), 2)

    def test_netz_weg_viele_timeouts_fehler_abbruch_kette_weiter(self):
        r = self.lauf(sonder=lambda o, i, n: TimeoutError("timed out"))
        self.assertEqual(r, "weiter")
        self.assertIn("Ende: 4 Zeitüberschreitungen hintereinander", self.logs[-1])     # Stufe 2: max(3, 2×2) = 4
        index, _ = self.zweig()
        self.assertEqual((index["fehler_abbrueche"], index["parallel"]), (1, 2))

    def test_fehler_abbruch_eine_stufe_tiefer(self):
        o = self.order
        tot = set(o[200:])
        self.lauf(sonder=lambda of, i, n: OSError("kein Netz") if i in tot else None)
        index, _ = self.zweig()
        self.assertIn("Ende: 3 Fehler hintereinander", self.logs[-1])
        self.assertEqual(index["parallel"], 8)                                          # Stufe 16 erreicht, nach Fehler-Abbruch 8

    def test_ist_timeout(self):
        import socket
        import urllib.error
        self.assertTrue(historie.ist_timeout(TimeoutError()))
        self.assertTrue(historie.ist_timeout(socket.timeout("timed out")))
        self.assertTrue(historie.ist_timeout(urllib.error.URLError(TimeoutError("timed out"))))
        self.assertTrue(historie.ist_timeout(urllib.error.URLError("_ssl.c:1000: The read operation timed out")))
        self.assertFalse(historie.ist_timeout(OSError("kein Netz")))
        self.assertFalse(historie.ist_timeout(urllib.error.URLError(ConnectionRefusedError())))

    def test_eigener_abruf_wartet_75_s_ein_ssl_kontext(self):
        import urllib.request
        gesehen = []

        class Antwort:
            status, headers = 200, {"X": "1"}

            def __enter__(s):
                return s

            def __exit__(s, *a):
                return False

            def read(s, n):
                gesehen.append(n)
                return b"{}"
        orig = urllib.request.urlopen
        urllib.request.urlopen = lambda req, timeout=None, context=None: gesehen.append((timeout, id(context))) or Antwort()
        try:
            historie.http_get_hist("https://api.ahledger.com/v1/prices/x/1?range=30d", {})
            historie.http_get_hist("https://api.ahledger.com/v1/prices/x/2?range=30d", {})
        finally:
            urllib.request.urlopen = orig
        self.assertEqual(gesehen[0][0], 75)
        self.assertGreaterEqual(historie.HIST_TIMEOUT, 60)                              # Auftrag: mindestens 60 s
        self.assertEqual(gesehen[0][1], gesehen[2][1])                                  # derselbe SSL-Kontext
        self.assertEqual(gesehen[1], historie.MAX_ANTWORT + 1)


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
