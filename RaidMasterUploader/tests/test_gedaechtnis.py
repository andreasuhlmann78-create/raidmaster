"""GEHIRN-GEDAECHTNIS1 (Nutzer 17.12.2026 04:53): Das Gehirn-Journal wird nur ergänzt. Einzige Kürzung: Runden älter als JOURNAL_HALTE (14 Tage),
mit Zahl im Protokoll. Unlesbares Journal oder Verlust ohne Regel -> nichts schreiben, Lauf rot. Gesicherte Runden (Zweig GEDAECHTNIS_ZWEIG) werden einmal
je Stand zurückgeholt (ohne Doppelte, Schlüssel = Rundenzeit)."""
from __future__ import annotations

import gzip
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gehirn  # noqa: E402
import verlauf  # noqa: E402
import zentral  # noqa: E402
import test_gehirn  # noqa: E402
import test_zentral  # noqa: E402  (Hilfen; Klassen nicht importieren, sonst sammelt pytest deren Tests doppelt)
from test_fremd_teil import T0  # noqa: E402

H = 3600
TAG = 24 * H
IDS = range(1, 31)


class Gedaechtnis(unittest.TestCase):
    setUp, tearDown, lage, zweig, lauf = (test_gehirn.ImJob.setUp, test_gehirn.ImJob.tearDown, test_gehirn.ImJob.lage, test_gehirn.ImJob.zweig,
                                          test_gehirn.ImJob.lauf)

    def schritt(self, t):
        self.lage({i: [(t - k * H, 100) for k in range(3)] for i in IDS}, {i: (150, 150, 1, 150, 150, 10) for i in IDS}, t)
        return self.lauf(t + 60)

    def runden(self):
        return json.loads(self.zweig()[gehirn.META])["journal_runden"]

    def test_runden_bleiben_laenger_als_84_std(self):
        t = T0 - T0 % H
        for k in range(5):                                                   # alle 30 Std. eine Runde, zuletzt 120 Std. nach der ersten
            self.assertEqual(self.schritt(t + k * 30 * H), "gerechnet")
        self.assertEqual(self.runden(), [t + k * 30 * H for k in range(5)])  # bisher: Runde t nach 84 Std. weg
        self.assertIn("Gehirn: Journal 5 Runde(n) (vorher 4, aus Sicherung +0, diese Runde +1, nach Regel > 14 Tage −0).", self.out)

    def test_kuerzung_nur_nach_regel(self):
        t = T0 - T0 % H
        self.schritt(t)
        self.schritt(t + 30 * H)
        self.assertEqual(self.schritt(t + 14 * TAG + 2 * H), "gerechnet")     # Runde t ist älter als 14 Tage, t + 30 Std. nicht
        self.assertEqual(self.runden(), [t + 30 * H, t + 14 * TAG + 2 * H])
        self.assertIn("Gehirn: Journal 2 Runde(n) (vorher 2, aus Sicherung +0, diese Runde +1, nach Regel > 14 Tage −1).", self.out)

    def test_unlesbar_rot_und_nichts_geschrieben(self):
        t = T0 - T0 % H
        self.schritt(t)
        files = {p: self.api.blob(b) for p, b in self.zweig().items()}
        files[gehirn.runden_pfad(t)] = self.api.blob(b"kaputt")               # eine Runden-Datei kaputt
        self.gh.refs[verlauf.BRANCH] = self.api.commit("x", self.api.make_tree(files))
        self.lage({i: [(t + 30 * H, 100)] for i in IDS}, {i: (150, 150, 1, 150, 150, 10) for i in IDS}, t + 30 * H)
        nach_lage = self.gh.refs[verlauf.BRANCH]
        self.assertEqual(self.lauf(t + 30 * H + 60), "journal_unlesbar")
        self.assertEqual(self.gh.refs[verlauf.BRANCH], nach_lage)             # Gehirn schreibt nichts (Verlauf-Stand der Lage bleibt)
        self.assertEqual(self.zweig()[gehirn.runden_pfad(t)], b"kaputt")      # Runde unangetastet
        self.assertIn(f"Gehirn: Journal-Runde {t} unlesbar – nichts geschrieben (Journal bleibt).", self.out)
        self.assertEqual(zentral.ausgang("ok", {"gehirn": "journal_unlesbar"})[0], 1)
        self.assertEqual(zentral.ausgang("ok", {"gehirn": "journal_verlust"})[0], 1)

    def test_alte_einzeldatei_unlesbar_rot(self):
        t = T0 - T0 % H
        self.schritt(t)
        files = {p: self.api.blob(b) for p, b in self.zweig().items()}
        files[gehirn.JOURNAL] = self.api.blob(b"kaputt")
        self.gh.refs[verlauf.BRANCH] = self.api.commit("x", self.api.make_tree(files))
        self.lage({i: [(t + 30 * H, 100)] for i in IDS}, {i: (150, 150, 1, 150, 150, 10) for i in IDS}, t + 30 * H)
        self.assertEqual(self.lauf(t + 30 * H + 60), "journal_unlesbar")

    def test_einzeldatei_wird_in_runden_geteilt(self):
        t = T0 - T0 % H
        self.schritt(t)
        r_t = json.loads(gzip.decompress(self.zweig()[gehirn.runden_pfad(t)]))
        alt = {"format": 1, "runden": {str(t - 2 * TAG): {"1": [100, 100, 3, 0, 150]}, str(t): {"9": [1, 1, 1, 1, 1]}}}   # wie bis 17.12. (eine Datei)
        files = {p: self.api.blob(b) for p, b in self.zweig().items() if not p.startswith(gehirn.JOURNAL_ORDNER)}
        files[gehirn.JOURNAL] = self.api.blob(gzip.compress(json.dumps(alt).encode(), mtime=0))
        files[gehirn.runden_pfad(t)] = self.api.blob(gzip.compress(json.dumps(r_t).encode(), mtime=0))
        self.gh.refs[verlauf.BRANCH] = self.api.commit("x", self.api.make_tree(files))
        self.assertEqual(self.schritt(t + 7 * H), "gerechnet")
        z = self.zweig()
        self.assertNotIn(gehirn.JOURNAL, z)                                   # Einzeldatei geteilt …
        self.assertEqual(json.loads(gzip.decompress(z[gehirn.runden_pfad(t - 2 * TAG)])), {"1": [100, 100, 3, 0, 150]})
        self.assertEqual(json.loads(gzip.decompress(z[gehirn.runden_pfad(t)])), r_t)   # … vorhandene Runden-Datei hat Vorrang
        self.assertEqual(self.runden(), [t - 2 * TAG, t, t + 7 * H])
        self.assertTrue(any("Einzeldatei in Runden-Dateien geteilt" in x for x in self.out))

    def test_sicherung_einmal_zurueckholen_ohne_doppelte(self):
        t = T0 - T0 % H
        self.schritt(t)
        eigene = self.zweig()[gehirn.runden_pfad(t)]
        alt1, alt2, zu_alt = t - 3 * TAG, t - 2 * TAG, t - 20 * TAG
        sich = {alt1: {"1": [100, 100, 3, 0, 150]}, alt2: {"2": [100, 100, 3, 0, 150]}, zu_alt: {"3": [1, 1, 3, 0, 1]}, t: {"9": [1, 1, 1, 1, 1]}}
        blobs = {gehirn.runden_pfad(k): self.api.blob(gzip.compress(json.dumps(v).encode(), mtime=0)) for k, v in sich.items()}
        self.gh.refs[gehirn.GEDAECHTNIS_ZWEIG] = self.api.commit("Sicherung", self.api.make_tree(blobs))
        gelesen, orig = [], self.api.blob_text
        self.api.blob_text = lambda sha: (gelesen.append(sha), orig(sha))[1]
        self.assertEqual(self.schritt(t + 7 * H), "gerechnet")
        self.assertEqual(self.runden(), [alt1, alt2, t, t + 7 * H])          # 20 Tage alt: nach Regel nicht übernommen
        z = self.zweig()
        self.assertEqual(z[gehirn.runden_pfad(t)], eigene)                    # vorhandene Runde nicht überschrieben
        self.assertEqual(json.loads(gzip.decompress(z[gehirn.runden_pfad(alt1)])), {"1": [100, 100, 3, 0, 150]})
        self.assertNotIn(blobs[gehirn.runden_pfad(zu_alt)], gelesen)          # Sicherung nur über sha übernommen, zu alte nie gelesen
        self.assertIn("aus Sicherung +2", "\n".join(self.out))
        self.assertEqual(json.loads(z[gehirn.META])["gedaechtnis"], self.gh.refs[gehirn.GEDAECHTNIS_ZWEIG])
        self.out.clear()
        baum, orig_tree = [], self.api.tree
        self.api.tree = lambda sha: (baum.append(sha), orig_tree(sha))[1]
        self.assertEqual(self.schritt(t + 14 * H), "gerechnet")              # gleicher Sicherungsstand -> nicht noch einmal gelesen
        self.api.tree, self.api.blob_text = orig_tree, orig
        self.assertNotIn(self.gh.refs[gehirn.GEDAECHTNIS_ZWEIG], baum)
        self.assertIn("aus Sicherung +0", "\n".join(self.out))
        self.assertEqual(self.runden(), [alt1, alt2, t, t + 7 * H, t + 14 * H])

    def test_verlust_ohne_regel_rot(self):
        t = T0 - T0 % H
        self.schritt(t)
        weg = []

        class Verlierer(dict):                                                # Nachbau eines Fehlers: beim Ergänzen fällt eine Runde still weg
            def __setitem__(s, k, v):
                for x in list(s):
                    weg.append(x)
                    dict.__delitem__(s, x)
                dict.__setitem__(s, k, v)
        orig = gehirn.runden_im_baum
        gehirn.runden_im_baum = lambda files: Verlierer(orig(files))
        try:
            self.lage({i: [(t + 30 * H, 100)] for i in IDS}, {i: (150, 150, 1, 150, 150, 10) for i in IDS}, t + 30 * H)
            stand_vorher = self.gh.refs[verlauf.BRANCH]
            self.assertEqual(self.lauf(t + 30 * H + 60), "journal_verlust")
            self.assertEqual(self.gh.refs[verlauf.BRANCH], stand_vorher)
            self.assertEqual(weg, [t])
        finally:
            gehirn.runden_im_baum = orig


class Speicher(unittest.TestCase):
    """GEHIRN-SPEICHER1 (4): messen() Runde für Runde braucht deutlich weniger Speicher als das ganze Journal auf einmal (Stand d24a7344) –
    bei gleichem Ergebnis."""

    def daten(self, n_runden=24, n_items=1500):
        t0 = T0 - T0 % H
        hist = {i: [(t0 + k * 6 * H + 30 * H, 100 + i % 7, 5) for k in range(n_runden)] for i in range(1, n_items + 1)}
        runden = {t0 + k * 6 * H: {str(i): ([100.0, 101.5, 3, 2187, 102, [102, 102, 52, 103, 104, 95, 120, 271, 0], 103, 104] if i % 3 else
                                       [None, 101.5, 0, 0, 102, [102, 102, 52, 103, 104, 95, 120, 271, 0], 103, 104]) for i in range(1, n_items + 1)} for k in range(n_runden)}
        return hist, runden, t0 + n_runden * 6 * H + 4 * TAG

    def spitze(self, f):
        import tracemalloc
        tracemalloc.start()
        try:
            erg = f()
            return tracemalloc.get_traced_memory()[1], erg
        finally:
            tracemalloc.stop()

    def test_runde_fuer_runde_weniger_speicher_gleiches_ergebnis(self):
        hist, runden, jetzt = self.daten()
        gepackt = {t: gzip.compress(json.dumps(r).encode(), mtime=0) for t, r in runden.items()}
        text = gzip.compress(json.dumps({"format": 1, "runden": {str(t): r for t, r in runden.items()}}).encode(), mtime=0)
        del runden

        class Api:
            def blob_text(self, sha):
                return gepackt[sha]
        p_alt, e_alt = self.spitze(lambda: gehirn.messen(json.loads(gzip.decompress(text)), hist, jetzt))        # Gegenprobe d24a7344
        p_neu, e_neu = self.spitze(lambda: gehirn.messen(gehirn.runden_lesen(Api(), {t: t for t in gepackt}), hist, jetzt))
        self.assertEqual(e_neu, e_alt)
        self.assertGreater(e_neu["faelle"] + e_neu["faelle_ohne_alt"], 0)
        self.assertLess(p_neu, 0.6 * p_alt, (p_neu, p_alt))

    def test_lauf_gibt_runden_einzeln_weiter(self):
        import types
        job = Gedaechtnis("test_runden_bleiben_laenger_als_84_std")
        job.setUp()
        arten, orig = [], gehirn.messen
        gehirn.messen = lambda j, h, jetzt: (arten.append(type(j)), orig(j, h, jetzt))[1]
        try:
            t = T0 - T0 % H
            job.schritt(t)
            job.schritt(t + 30 * H)
        finally:
            gehirn.messen = orig
            job.tearDown()
        self.assertEqual(arten, [types.GeneratorType, types.GeneratorType])  # nie das ganze Journal als Liste/dict (Stand d24a7344)

    def test_grenze_bricht_sauber_ab(self):
        import subprocess
        code = ("import sys,resource; sys.path[:0]=[%r,%r]; import zentral; log=[]; zentral.GEHIRN_ANTEIL=0.0;"
                "alt=zentral.gehirn_grenze(log.append);"
                "ok=False\ntry: b=bytearray(400*2**20)\nexcept MemoryError: ok=True\n"
                "resource.setrlimit(resource.RLIMIT_AS, alt); print(ok, log[0] if log else '')") % (os.path.join(HERE, "zentral"), HERE)
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
        self.assertTrue(r.stdout.startswith("True Gehirn: Speicher-Grenze 0 MB zusätzlich"), r.stdout + r.stderr)

    def test_grenze_unter_harter_grenze(self):
        import subprocess
        code = ("import sys,resource; sys.path[:0]=[%r,%r]; import zentral; log=[];"
                "resource.setrlimit(resource.RLIMIT_AS, (3*2**30, 3*2**30)); zentral.GEHIRN_ANTEIL=100.0;"
                "alt=zentral.gehirn_grenze(log.append); print(alt is not None, resource.getrlimit(resource.RLIMIT_AS)[0] <= 3*2**30, log)") % (
            os.path.join(HERE, "zentral"), HERE)
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
        self.assertTrue(r.stdout.startswith("True True"), r.stdout + r.stderr)

    def test_speicher_abbruch_rot_tabelle_bleibt(self):
        self.assertEqual(zentral.ausgang("ok", {"gehirn": "speicher"}),
                         (1, ["::error::Gehirn: Speicher-Grenze erreicht – Parameter nicht neu (Tabelle abgelegt)"]))


class ImJob(unittest.TestCase):
    setUp, tearDown, haupt = test_zentral.Zentral.setUp, test_zentral.Zentral.tearDown, test_zentral.Zentral.haupt

    def test_speicher_im_gehirn_tabelle_schon_abgelegt_grenze_zurueck(self):
        import resource
        vorher = resource.getrlimit(resource.RLIMIT_AS)
        orig = gehirn.Gehirn.lauf
        gehirn.Gehirn.lauf = lambda s: (_ for _ in ()).throw(MemoryError())
        try:
            self.assertEqual(self.haupt(), 1)
        finally:
            gehirn.Gehirn.lauf = orig
        self.assertIn("Gehirn: ABGEBROCHEN – Speicher-Grenze erreicht, nichts geschrieben (Tabelle und Verlauf sind schon abgelegt).", self.out)
        self.assertIn("::error::Gehirn: Speicher-Grenze erreicht – Parameter nicht neu (Tabelle abgelegt)", self.out)
        self.assertTrue(any(z.startswith("AHledger zentral: Ergebnis ok") for z in self.out))
        _c, files = test_zentral.Zentral.kopf(self)
        self.assertIn("ahledger.txt", "\n".join(files))                       # Tabelle vor dem Gehirn abgelegt
        self.assertTrue(any(z.startswith("Speicher vor dem Gehirn: frei ") for z in self.out))
        self.assertEqual(resource.getrlimit(resource.RLIMIT_AS), vorher)        # Grenze wieder wie vorher


if __name__ == "__main__":
    unittest.main()
