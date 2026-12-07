"""HIST-VOLLGAS1 (Entscheid Nutzer 06.12. 07:38): Preisgeschichte mit 95 % der AHledger-Grenze – gemeinsamer Takt + gleitendes 60-s-Fenster für
höchstens 2 gleichzeitige Abrufe, Pause in den Minuten 15–19 (Stunden-Job), 429 -> Takt ×2, 3× -> alter Takt 24 Std., Sicherung alle 500, Kette."""
from __future__ import annotations

import json
import os
import sys
import threading
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import historie  # noqa: E402
import test_historie as th  # noqa: E402
from test_historie import KEY  # noqa: E402


def fenster_max(beginne: list[float]) -> int:
    """Grösste Zahl von Beginnen in einem gleitenden Fenster (t − 60 s, t]."""
    j, best = 0, 0
    for i, t in enumerate(beginne):
        while beginne[j] <= t - 60:
            j += 1
        best = max(best, i - j + 1)
    return best


class Grenzen(unittest.TestCase):
    def test_rate_je_minute(self):
        self.assertEqual(historie.rate_je_minute(historie.NEU_AB - 1, False), 285.0)
        self.assertEqual(historie.rate_je_minute(historie.NEU_AB, False), 28.5)
        self.assertEqual(historie.rate_je_minute(historie.NEU_AB - 1, True), 285.0)
        self.assertEqual(historie.rate_je_minute(historie.NEU_AB, True), 285.0)
        self.assertEqual(historie.NEU_AB, 1796860800)                                 # 10.12.2026 00:00:00 UTC


class Voll(unittest.TestCase):
    setUp, tearDown, sleep, stunde, zweig = th.Ablauf.setUp, th.Ablauf.tearDown, th.Ablauf.sleep, th.Ablauf.stunde, th.Ablauf.zweig

    def lauf(self, key=None):
        return historie.Historie(self.api, self.net, "2.3.44", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append,
                                 schluessel_wert=key, voll=True, ausfuehrer=historie._Sofort()).lauf()

    def beginne(self, ab=0):
        return [c[1] for c in self.net.calls[ab:]]

    def test_bis_0912_285_je_minute_auch_bei_antwort_0(self):
        self.net.dauer = 0.0
        self.assertEqual(self.lauf(), "fertig")                                        # 1000 Items in einem Lauf
        b = self.beginne()
        self.assertEqual(len(b), 1000)
        self.assertGreaterEqual(min(y - x for x, y in zip(b, b[1:])), 60 / 285 - 1e-6)
        self.assertLessEqual(fenster_max(b), 285)
        self.assertFalse(any(15 <= time.gmtime(t).tm_min < 20 for t in b))           # Stunden-Job-Pause eingehalten
        self.assertIn("voll 285/Min.", "\n".join(self.logs))

    def test_ab_1012_ohne_schluessel_28_je_minute(self):
        self.clock[0] = float(historie.NEU_AB + 12 * 60)                               # 00:12 UTC: der Lauf kreuzt die Pause 00:15–00:20
        self.net.dauer = 0.0
        self.assertEqual(self.lauf(), "weiter")                                        # Zeitgrenze
        b = self.beginne()
        self.assertLessEqual(fenster_max(b), 28)
        self.assertGreaterEqual(min(y - x for x, y in zip(b, b[1:])), 60 / 28.5 - 1e-6)
        self.assertFalse(any(15 <= time.gmtime(t).tm_min < 20 for t in b))
        self.assertTrue(any(time.gmtime(t).tm_min < 15 for t in b) and any(time.gmtime(t).tm_min >= 20 for t in b))   # Pause gekreuzt
        self.assertLess(b[-1] - b[0], historie.MAX_DAUER)
        self.assertIn("Ende: Zeitgrenze", self.logs[-1])

    def test_ab_1012_mit_schluessel_285(self):
        self.clock[0] = float(historie.NEU_AB + 21 * 60)
        self.net.dauer = 0.0
        self.lauf(key=KEY)
        self.assertLessEqual(fenster_max(self.beginne()), 285)
        self.assertGreater(fenster_max(self.beginne()), 28)

    def test_429_takt_doppelt_retry_after_dann_alter_takt(self):
        alt, historie.STUFEN = historie.STUFEN, (2,)                                   # 2 gleichzeitig fest (Stufen: test_hist_kette)
        self.addCleanup(setattr, historie, "STUFEN", alt)
        self.net.dauer = 0.0
        o = self.order
        self.net.sonder[o[50]] = (429, {"Retry-After": "30"}, b"")
        self.assertEqual(self.lauf(), "weiter")                                        # 1× 429: Lauf geht weiter, Item 50 bleibt offen
        b = self.beginne()
        i50 = [c[0] for c in self.net.calls].index(o[50])
        self.assertGreaterEqual(b[i50 + 2] - b[i50], 30 - 1e-6)                        # Retry-After (der parallele nächste begann schon)
        self.assertGreaterEqual(min(y - x for x, y in zip(b[i50 + 2:], b[i50 + 3:])), 2 * 60 / 285 - 1e-6)   # Takt ×2
        self.assertIn("Historie: HTTP 429 (1.) – Takt jetzt 0.4211 s, warte 30 s.", self.logs)

    def test_dreimal_429_lauf_endet_alter_takt_24_std(self):
        self.net.dauer = 0.0
        for k in (10, 20, 30):
            self.net.sonder[self.order[k]] = (429, {}, b"")
        self.assertEqual(self.lauf(), "gebremst")
        index, _ = self.zweig()
        t429 = [c[1] for c in self.net.calls if c[0] == self.order[30]][0]
        self.assertEqual(index["alt_bis"], int(t429 + historie.ALT_DAUER))
        self.assertIn("3× HTTP 429/503 – nächste Läufe alter Takt (2.2 s)", self.logs[-1])
        for k in (10, 20, 30):
            del self.net.sonder[self.order[k]]
        n = len(self.net.calls)
        self.stunde()
        self.lauf()
        self.assertIn("Historie: alter Takt bis", "\n".join(self.logs))
        b = self.beginne(n)
        self.assertGreaterEqual(min(y - x for x, y in zip(b[-50:], b[-49:])), historie.MIN_TAKT - 1e-6)   # alter Takt
        self.clock[0] = float(index["alt_bis"] + 21 * 60 - (index["alt_bis"] % 3600))                       # nach Ablauf: wieder voll
        self.clock[0] += 3600
        self.lauf()
        self.assertIn("voll 285/Min.", self.logs[-1])

    def test_sicherung_alle_500(self):
        self.net.dauer = 0.0
        self.lauf()
        _, roh = self.zweig(roh=True)
        je_sicherung: dict = {}
        for p in roh:
            if p.startswith(historie.NEU):
                start, nr, blk = historie.neu_schluessel(p)
                self.assertEqual(historie.neu_block(p), f"h/{blk:04d}.json.gz")
                self.assertTrue(all(historie.block_pfad(int(i)) == historie.neu_block(p) for i in roh[p]))   # je Datei nur EIN Block
                je_sicherung[nr] = je_sicherung.get(nr, 0) + len(roh[p])
        self.assertEqual(je_sicherung, {1: 500, 2: 500})                                # 1000 Items -> 2 Zwischensicherungen, Ende leer

    def test_kette_ergebnis(self):
        self.net.dauer = 0.0
        self.clock[0] = float(historie.NEU_AB + 21 * 60)
        self.assertEqual(self.lauf(), "weiter")                                        # Zeitgrenze -> weiter
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_gh_out.txt")
        try:
            os.environ["GITHUB_OUTPUT"] = out
            historie._ergebnis_melden("weiter")
            historie._ergebnis_melden("fertig")
            self.assertEqual(open(out).read(), "ergebnis=weiter\nergebnis=fertig\n")
        finally:
            os.environ.pop("GITHUB_OUTPUT", None)
            if os.path.exists(out):
                os.remove(out)


class Leser(unittest.TestCase):
    setUp, tearDown = th.Ablauf.setUp, th.Ablauf.tearDown

    def test_neu_je_block_ersetzt_block_und_gemischte(self):
        import gzip
        import hist_train
        reihe = lambda *mins: {"range": "7d", "series": [{"t": f"2026-12-05T{10 + k:02d}:00:00Z", "min": m, "quantity": 1} for k, m in enumerate(mins)]}
        dat = lambda d: self.api.blob(gzip.compress(json.dumps(d).encode()))
        baum = {"h/0000.json.gz": dat({"7": {"7d": reihe(50)}, "14": {"7d": reihe(51)}}),
                "h/neu/1-001.json.gz": dat({"7": {"7d": reihe(60)}, "14": {"7d": reihe(61)}}),          # älter, gemischt
                "h/neu/2-001-0000.json.gz": dat({"7": {"7d": reihe(70, 71)}}),                         # neuer, je Block
                "h/neu/2-001-0002.json.gz": dat({"2100": {"7d": reihe(80)}})}                          # Block 0002 gibt es noch nicht
        self.gh.refs[historie.ZWEIG] = self.api.commit("x", self.api.make_tree(baum))
        gesehen = []
        orig, alt_min = hist_train.faelle_aus_reihe, hist_train.FENSTER_MIN_WERTE
        hist_train.faelle_aus_reihe = lambda iid, r, *_: gesehen.append((iid, [x[1] for x in r])) or []
        hist_train.FENSTER_MIN_WERTE = 1
        try:
            _f, z = hist_train.lies_historie(self.api, log=self.logs.append)
        finally:
            hist_train.faelle_aus_reihe, hist_train.FENSTER_MIN_WERTE = orig, alt_min
        self.assertEqual(sorted(gesehen), [(7, [70, 71]), (14, [61]), (2100, [80])])   # je Item genau 1×, neueste Quelle

    def test_zusammenfuehren_je_block(self):
        import gzip
        dat = lambda d: self.api.blob(gzip.compress(json.dumps(d).encode()))
        baum = {"h/0000.json.gz": dat({"7": {"7d": {"a": 1}}, "14": {"7d": {"a": 2}}}),
                "h/neu/1-001.json.gz": dat({"14": {"7d": {"a": 3}}, "2100": {"7d": {"a": 4}}}),
                "h/neu/2-001-0000.json.gz": dat({"7": {"30d": {"b": 5}}}),
                "h/neu/2-002-0002.json.gz": dat({"2100": {"7d": {"a": 6}}})}
        self.gh.refs[historie.ZWEIG] = self.api.commit("x", self.api.make_tree(baum))
        h = historie.Historie(self.api, self.net, "x", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append)
        head, files, index = h._lesen()
        h._zusammenfuehren(head, files, index)
        _, roh = self.zweig(roh=True)
        self.assertFalse(any(p.startswith(historie.NEU) for p in roh))
        self.assertEqual(roh["h/0000.json.gz"], {"7": {"7d": {"a": 1}, "30d": {"b": 5}}, "14": {"7d": {"a": 3}}})
        self.assertEqual(roh["h/0002.json.gz"], {"2100": {"7d": {"a": 6}}})          # neuere je-Block-Datei gewinnt gegen die gemischte

    sleep, zweig = th.Ablauf.sleep, th.Ablauf.zweig


class Parallel(unittest.TestCase):
    """Echte Threads, echte Uhr: höchstens 2 gleichzeitig, gemeinsamer Takt (Rate hier 600/Min. = 0,1 s, damit der Test kurz bleibt)."""

    def test_zwei_gleichzeitig_ein_takt(self):
        job = th.Ablauf("test_zeitgrenze")
        job.setUp()
        self.addCleanup(job.tearDown)
        aktiv, spitze, beginne, sperre = [0], [0], [], threading.Lock()

        def get(url, headers):
            with sperre:
                aktiv[0] += 1
                spitze[0] = max(spitze[0], aktiv[0])
                beginne.append(time.monotonic())
            time.sleep(0.25)                                                           # Antwort länger als der Takt -> 2 gleichzeitig nötig
            with sperre:
                aktiv[0] -= 1
            iid = int(url.split("/")[-1].split("?")[0])
            return 200, {}, json.dumps({"range": "7d", "series": [], "item": {"id": iid}}).encode()
        orig = historie.rate_je_minute, historie.PAUSE_MINUTEN, historie.REST_JE_LAUF_VOLL, historie.ERSTLAUF, historie.STUFEN
        historie.rate_je_minute, historie.PAUSE_MINUTEN, historie.REST_JE_LAUF_VOLL, historie.ERSTLAUF = (lambda now, k: 600.0), (0, 0), 0, 40
        historie.STUFEN = (2,)                                                         # HIST-TEMPO2: Stufen echt in test_stufen_echte_threads
        try:
            r = historie.Historie(job.api, get, "x", log=job.logs.append, voll=True).lauf()        # 40 Items, Takt 0,1 s, Antwort 0,25 s
        finally:
            historie.rate_je_minute, historie.PAUSE_MINUTEN, historie.REST_JE_LAUF_VOLL, historie.ERSTLAUF, historie.STUFEN = orig
        self.assertEqual(len(beginne), 40)
        self.assertEqual(spitze[0], 2)                                                  # nie mehr als 2 gleichzeitig
        self.assertGreaterEqual(min(y - x for x, y in zip(beginne, beginne[1:])), 0.1 - 0.02)   # gemeinsamer Takt (Toleranz Thread-Start)
        self.assertEqual(r, "weiter")                                                  # 40 von 1000 geholt
        self.assertLessEqual(max(beginne) - min(beginne), 40 * 0.25 / 2 + 1.0)        # parallel: ~5 s statt 10 s nacheinander


    def test_stufen_echte_threads(self):
        """HIST-TEMPO2 mit echten Threads: Stufe 2 -> 4 nach 10 Antworten (Probe hier 10), nie mehr als 4, Takt bleibt."""
        job = th.Ablauf("test_zeitgrenze")
        job.setUp()
        self.addCleanup(job.tearDown)
        aktiv, spitze, beginne, sperre = [0], [0], [], threading.Lock()

        def get(url, headers):
            with sperre:
                aktiv[0] += 1
                spitze[0] = max(spitze[0], aktiv[0])
                beginne.append(time.monotonic())
            time.sleep(0.4)
            with sperre:
                aktiv[0] -= 1
            iid = int(url.split("/")[-1].split("?")[0])
            return 200, {}, json.dumps({"range": "7d", "series": [], "item": {"id": iid}}).encode()
        namen = ("rate_je_minute", "PAUSE_MINUTEN", "REST_JE_LAUF_VOLL", "ERSTLAUF", "STUFEN", "STUFE_PROBE")
        orig = [getattr(historie, n) for n in namen]
        for n, v in zip(namen, ((lambda now, k: 600.0), (0, 0), 0, 50, (2, 4), 10)):
            setattr(historie, n, v)
        try:
            historie.Historie(job.api, get, "x", log=job.logs.append, voll=True).lauf()
        finally:
            for n, v in zip(namen, orig):
                setattr(historie, n, v)
        self.assertEqual(len(beginne), 50)
        self.assertEqual(spitze[0], 4)
        self.assertGreaterEqual(min(y - x for x, y in zip(beginne, beginne[1:])), 0.1 - 0.02)
        self.assertIn("Historie: Stufe 2: 10 Antworten", "\n".join(job.logs))


if __name__ == "__main__":
    unittest.main()
