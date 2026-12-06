"""AHL-HIST1-SCHNELL + AHL-HIST1-502b: Preisgeschichte schneller (Rest-Pause 1,5 s, bis 600 je Lauf, nach 429 Pausen ×2 bis 6 s);
lesende GitHub-Aufrufe bei 5xx wiederholt; bricht ein Lauf ab, wird Geholtes vorher gesichert und kein Block geleert. Mit Gegenproben."""
from __future__ import annotations

import gzip
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import historie  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
import test_historie as th  # noqa: E402
from test_historie import KEY  # noqa: E402


class LeseStoerung(FakeGitHub):
    """Lässt lesende Aufrufe einer Art (blob/tree/commit/ref) scheitern: die ersten <n> ab dem <ab>-ten Treffer (n = -1: immer)."""

    def __init__(self):
        super().__init__()
        self.st_art, self.st_ab, self.st_n, self.st_code, self.st_treffer, self.st_nur = None, 0, 0, 502, 0, None

    def __call__(self, req, timeout=None, context=None):
        m, url = req.get_method(), req.full_url
        trifft = m == "GET" and self.st_art and re.search({"blob": r"/git/blobs/\w+$", "tree": r"/git/trees/\w+\?recursive=1$",
                                                        "commit": r"/git/commits/\w+$", "ref": r"/git/ref/heads/[\w-]+$"}[self.st_art], url)
        if trifft and (self.st_nur is None or url.rsplit("/", 1)[1] in self.st_nur):
            self.st_treffer += 1
            if self.st_treffer > self.st_ab and self.st_n != 0:
                self.st_n -= 1
                self.calls.append((m, url, {}))
                raise self.err(url, self.st_code)
        return super().__call__(req, timeout, context)


class Lesen5xx(unittest.TestCase):
    def mit(self, art, n, code=502):
        gh = LeseStoerung()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        self.addCleanup(setattr, daten.urllib.request, "urlopen", orig)
        api = daten.GitHubAPI(gh.repo, TOKEN)
        self.pausen: list[float] = []
        api.sleep = self.pausen.append
        gh.refs["main"] = "0" * 40
        sha = api.blob(b"Inhalt")
        gh.refs["x"] = api.commit("c", api.make_tree({"a.txt": sha}))
        gh.st_art, gh.st_n, gh.st_code = art, n, code
        return gh, api, sha

    def test_alle_lesenden_502_einmal_dann_ok(self):
        for art in ("blob", "tree", "commit", "ref"):
            with self.subTest(art=art):
                gh, api, sha = self.mit(art, 1)
                head = api.head("x")
                self.assertEqual([e["path"] for e in api.tree(head)], ["a.txt"])
                self.assertEqual(api.blob_text(sha), b"Inhalt")
                self.assertEqual((self.pausen, api.wiederholt), ([5], 1))

    def test_dreimal_502_meldet(self):
        gh, api, sha = self.mit("blob", 3)
        with self.assertRaises(daten.GitHubError) as cm:
            api.blob_text(sha)
        self.assertEqual((cm.exception.code, self.pausen), (502, [5, 15]))

    def test_404_beim_zweig_nicht_wiederholt(self):
        gh, api, _ = self.mit(None, 0)
        self.assertIsNone(api.head("gibtsnicht"))
        self.assertEqual(self.pausen, [])

    def test_403_nicht_wiederholt(self):
        gh, api, sha = self.mit("blob", 1, 403)
        with self.assertRaises(daten.GitHubError):
            api.blob_text(sha)
        self.assertEqual(self.pausen, [])


class Schnell(unittest.TestCase):
    tearDown, sleep, lauf, stunde, zweig = th.Ablauf.tearDown, th.Ablauf.sleep, th.Ablauf.lauf, th.Ablauf.stunde, th.Ablauf.zweig

    def setUp(self):
        orig, th.FakeGitHub = th.FakeGitHub, LeseStoerung                            # gleicher Aufbau wie test_historie, Nachbau mit Lese-Störung
        try:
            th.Ablauf.setUp(self)
        finally:
            th.FakeGitHub = orig

    def test_konstanten(self):
        self.assertEqual((historie.REST_PAUSE, historie.REST_JE_LAUF, historie.ERST_PAUSE, historie.PAUSE_MAX, historie.MIN_TAKT,
                          historie.REST_JE_LAUF_MIT), (1.5, 600, 3.0, 6.0, 2.2, 800))

    def pruef_429(self, key, erwartet, wort):
        for k, (e, rp) in enumerate(erwartet):
            n = len(self.net.calls)
            stopp = self.order[n + (320 if n == 0 else 20)]                            # nach (300 Top +) 20 Rest kommt 429
            self.net.sonder[stopp] = (429, {}, b"")
            self.assertEqual(self.lauf(key=key), "gebremst")
            del self.net.sonder[stopp]
            beginn = [c[1] for c in self.net.calls[n:]]
            abst = [b - a for a, b in zip(beginn, beginn[1:])]                         # Beginn zu Beginn
            top = 300 - n if n < 300 else 0
            if top > 1:
                self.assertAlmostEqual(min(abst[:top - 1]) - self.net.dauer, e, places=4)   # Top: Pause NACH der Antwort
            rest = abst[max(top, 1):]
            self.assertAlmostEqual(min(rest) - (0 if key is None else self.net.dauer), rp, places=4)   # ohne Schlüssel: Takt ab Beginn
            self.assertIn(wort.format(e=e, rp=rp), self.logs[-1])
            self.assertIn("429: 1, 503: 0, 403: 0.", self.logs[-1])
            self.clock[0] += 3 * 3600                                                 # nach der Sperre (1 Std.) weiter
        self.assertEqual(self.zweig()[0]["pause_faktor"], 4)

    def test_429_ohne_schluessel_takt_verdoppelt_bis_6(self):
        self.pruef_429(None, [(3.0, 2.2), (6.0, 4.4), (6.0, 6.0), (6.0, 6.0)], "Pausen {e:g} s / Takt {rp:g} s")   # Faktor 1, 2, 4, 4

    def test_429_mit_schluessel_pausen_verdoppelt_bis_6(self):
        self.pruef_429(KEY, [(3.0, 1.5), (6.0, 3.0), (6.0, 6.0), (6.0, 6.0)], "Pausen {e:g}/{rp:g} s")

    def test_takt_ohne_schluessel_auch_bei_antwort_0_nie_ueber_27_je_minute(self):
        self.net.dauer = 0.0
        for _ in range(3):
            self.lauf()
            self.stunde()
        beginn = [c[1] for c in self.net.calls]
        self.assertEqual(len(beginn), 1000)
        abst = [b - a for a, b in zip(beginn, beginn[1:])]
        self.assertGreaterEqual(min(abst), historie.MIN_TAKT - 1e-9)                  # nie schneller als 2,2 s Beginn zu Beginn
        j = 0
        for i, t in enumerate(beginn):                                                 # in JEDEM 60-s-Fenster höchstens 28 Beginne (< 30)
            while beginn[j] <= t - 60:
                j += 1
            self.assertLessEqual(i - j + 1, 28)
        lauf2 = [c for c in self.net.calls if c[1] >= beginn[0] + 3000]
        self.assertTrue(all(abs((b[1] - a[1]) - 2.2) < 1e-6 or b[1] - a[1] > 600 for a, b in zip(lauf2, lauf2[1:])))   # Rest genau im Takt

    def test_mit_schluessel_bis_800_je_lauf(self):
        self.tab = th.tabelle(3000)
        self.order = historie.reihenfolge(th.fremd.parse_table(self.tab, th.T0)[1])
        th.fremd.Shared(self.api, "zentral", sleep=lambda s: None).write(
            {"format": 1, "markt": th.fremd.MARKT, "von": "zentral", "stand": th.T0, "geholt": th.T0}, table=self.tab)
        self.net.dauer = 0.0
        self.lauf(key=KEY)
        self.stunde()
        n1 = len(self.net.calls)
        self.lauf(key=KEY)
        # Lauf 2 nur Rest, 1,5 s Pause, Antwort 0: der k-te beginnt bei 1,5 (k − 1) < 1320 -> 880 – die Grenze 800 je Lauf bindet
        self.assertEqual(len(self.net.calls) - n1, 800)
        self.assertIn("Rest bis 800, range 30d, Pausen 3/1.5 s): 800 Abrufe", self.logs[-1])

    def test_mit_schluessel_offene_items_direkt_30d(self):
        self.lauf(key=KEY)
        self.assertTrue(all(c[2].endswith("?range=30d") for c in self.net.calls))
        index, _ = self.zweig()
        self.assertTrue(all(set(v) == {"30d"} for v in index["items"].values()))      # nie zuerst 7d

    def stoerung(self, art, ab, n=-1, nur=None):
        self.gh.st_art, self.gh.st_ab, self.gh.st_n, self.gh.st_treffer, self.gh.st_nur = art, ab, n, 0, nur
        self.api.sleep = lambda s: None

    def test_fehler_beim_zusammenfuehren_nichts_verloren_dann_nachgeholt(self):
        """HIST-SICHERN A: Lauf 1 -> nur h/neu/; Lauf 2 führt zu Beginn zusammen (Blöcke entstehen). Scheitert in Lauf 3 das Lesen der Blöcke beim
        Zusammenführen, endet der Lauf OHNE Abruf, nichts wird entfernt; Lauf 4 holt das Zusammenführen nach."""
        self.lauf()
        _, roh1 = self.zweig(roh=True)
        self.assertTrue(roh1 and all(p.startswith(historie.NEU) for p in roh1))        # Lauf 1: nur Zwischensicherungen, kein Block
        self.stunde()
        self.lauf()
        _, roh2 = self.zweig(roh=True)
        self.assertTrue(any(not p.startswith(historie.NEU) for p in roh2))              # Blöcke da
        self.assertFalse(set(roh1) & set(roh2))                                         # neu-Dateien von Lauf 1 entfernt
        index2, sicht2 = self.zweig()
        n2 = len(self.net.calls)
        self.stunde()
        c = self.gh.commits[self.gh.refs[historie.ZWEIG]]
        shas = {s for p, s in self.gh.trees[c["tree"]].items() if p.startswith("h/") and not p.startswith(historie.NEU)}
        self.stoerung("blob", 0, nur=shas)                                             # JEDES Lesen eines Blocks: 502 (auch alle Wiederholungen)
        with self.assertRaises(daten.GitHubError):
            self.lauf()
        self.assertEqual(len(self.net.calls), n2)                                       # kein Abruf
        self.gh.st_art = None
        index3, sicht3 = self.zweig()
        _, roh3 = self.zweig(roh=True)
        self.assertEqual(roh3, roh2)                                                    # nichts geändert, nichts entfernt
        self.assertEqual((index3, sicht3), (index2, sicht2))
        self.stunde()
        self.lauf()                                                                     # Lauf 4: Zusammenführen nachgeholt
        _, roh4 = self.zweig(roh=True)
        self.assertFalse({p for p in roh2 if p.startswith(historie.NEU)} & set(roh4))
        index4, sicht4 = self.zweig()
        for p, b in sicht2.items():                                                     # nichts verloren
            self.assertTrue(set(b) <= set(sicht4[p]), p)
        self.assertIn("Zwischensicherung(en) in", "\n".join(self.logs))

    def test_training_liest_auch_zwischensicherungen(self):
        """HIST-SICHERN A: hist_train.lies_historie sieht dieselben Fälle vor und nach dem Zusammenführen (neu-Dateien zählen sofort)."""
        import hist_train
        alt, hist_train.FENSTER_MIN_WERTE = hist_train.FENSTER_MIN_WERTE, 1          # Nachbau liefert 1 Punkt je Item: jedes Item zählt
        self.addCleanup(setattr, hist_train, "FENSTER_MIN_WERTE", alt)
        self.net.sonder["alle"] = (200, {}, json.dumps({"range": "7d", "series": [{"t": "2026-12-05T10:00:00Z", "min": 95, "quantity": 3}]}).encode())
        self.lauf()
        f1, z1 = hist_train.lies_historie(self.api, log=self.logs.append)
        h = historie.Historie(self.api, self.net, "x", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append)
        head, files, index = h._lesen()
        h._zusammenfuehren(head, files, index)
        _, roh = self.zweig(roh=True)
        self.assertFalse(any(p.startswith(historie.NEU) for p in roh))
        f2, z2 = hist_train.lies_historie(self.api, log=self.logs.append)
        self.assertEqual(z1["items"], len({c[0] for c in self.net.calls}))            # alle geholten Items schon vor dem Zusammenführen
        self.assertEqual((f1, z1["items"]), (f2, z2["items"]))

    def test_unlesbarer_block_nie_ueberschrieben_items_wieder_offen(self):
        """Auflage (1) 04:55: unlesbarer Block -> nach kaputt/ verschoben (unverändert), nicht überschrieben; seine Items (nicht in h/neu/) wieder offen."""
        self.lauf()
        self.stunde()
        self.lauf()                                                                     # Blöcke entstehen, Lauf 2 liegt in h/neu/
        c = self.gh.commits[self.gh.refs[historie.ZWEIG]]
        baum = dict(self.gh.trees[c["tree"]])
        index, _ = self.zweig()
        _, roh = self.zweig(roh=True)
        in_neu = {i for p, b in roh.items() if p.startswith(historie.NEU) for i in b}
        p = next(x for x in sorted(baum) if x.startswith("h/") and not x.startswith(historie.NEU)
                 and any(historie.block_pfad(int(i)) == x for i in in_neu)
                 and any(historie.block_pfad(int(i)) == x and i not in in_neu for i in index["items"]))
        alt_items = {i for i in index["items"] if historie.block_pfad(int(i)) == p and i not in in_neu}
        baum[p] = self.api.blob(b"kein gzip")                                          # Block kaputt
        self.gh.refs[historie.ZWEIG] = self.api.commit("kaputt", self.api.make_tree(baum))
        n2 = len(self.net.calls)
        self.stunde()
        self.lauf()
        c = self.gh.commits[self.gh.refs[historie.ZWEIG]]
        neu_baum = self.gh.trees[c["tree"]]
        kap = [x for x in neu_baum if x.startswith("kaputt/")]
        self.assertEqual(len(kap), 1)
        self.assertEqual(neu_baum[kap[0]], baum[p])                                     # unverändert verschoben, nicht überschrieben
        self.assertIn("unlesbar – NICHT überschrieben", "\n".join(self.logs))
        index3, _ = self.zweig()
        neu_geholt = {str(x[0]) for x in self.net.calls[n2:]}
        self.assertTrue(all(i not in index3["items"] or i in neu_geholt for i in alt_items))   # wieder offen (oder schon neu geholt)
        self.assertTrue({str(x[0]) for x in self.net.calls[n2:]} & alt_items)          # und tatsächlich neu geholt
        verblieben = [x for x in neu_baum if x.startswith(historie.NEU) and any(historie.block_pfad(int(i)) == p for i in roh.get(x, {}))]
        self.assertTrue(verblieben)                                                     # neu-Dateien mit Items des Blocks bleiben liegen
        self.stunde()
        self.lauf()                                                                     # Lauf 4: Block aus den neu-Dateien neu gebaut
        _, roh4 = self.zweig(roh=True)
        self.assertIn(p, roh4)
        self.assertTrue(in_neu & set(roh4[p]) == {i for i in in_neu if historie.block_pfad(int(i)) == p})

    def test_leser_neu_ersetzt_block_eintrag(self):
        """Auflage (2): Leser streamt Block für Block; ein Item aus h/neu/ ersetzt seinen (älteren) Eintrag im Block, jedes Item genau 1×."""
        import hist_train
        alt = {"range": "7d", "series": [{"t": "2026-12-01T10:00:00Z", "min": 50, "quantity": 1}]}
        neu = {"range": "7d", "series": [{"t": "2026-12-05T10:00:00Z", "min": 70, "quantity": 1}, {"t": "2026-12-05T11:00:00Z", "min": 71, "quantity": 1}]}
        dat = lambda d: self.api.blob(gzip.compress(json.dumps(d).encode()))
        baum = {"h/0000.json.gz": dat({"7": {"7d": alt}, "14": {"7d": alt}}), "h/neu/1-001.json.gz": dat({"7": {"7d": neu}, "2100": {"7d": neu}})}
        self.gh.refs[historie.ZWEIG] = self.api.commit("x", self.api.make_tree(baum))
        gesehen = []
        orig, alt_min = hist_train.faelle_aus_reihe, hist_train.FENSTER_MIN_WERTE
        hist_train.faelle_aus_reihe = lambda iid, r: gesehen.append((iid, [x[1] for x in r])) or []
        hist_train.FENSTER_MIN_WERTE = 1
        try:
            _f, z = hist_train.lies_historie(self.api, log=self.logs.append)
        finally:
            hist_train.faelle_aus_reihe, hist_train.FENSTER_MIN_WERTE = orig, alt_min
        self.assertEqual(sorted(gesehen), [(7, [70, 71]), (14, [50]), (2100, [70, 71])])   # 7 aus h/neu/, 14 aus dem Block, 2100 nur in h/neu/
        self.assertEqual((z["items"], z["bloecke"]), (3, 2))

    def test_holen_liest_keinen_block(self):
        """HIST-SICHERN A: während der Abrufe wird kein Block gelesen – nur beim Zusammenführen zu Beginn (je Block höchstens 1×)."""
        self.tab = th.tabelle(3000)
        self.order = historie.reihenfolge(th.fremd.parse_table(self.tab, th.T0)[1])
        th.fremd.Shared(self.api, "zentral", sleep=lambda s: None).write(
            {"format": 1, "markt": th.fremd.MARKT, "von": "zentral", "stand": th.T0, "geholt": th.T0}, table=self.tab)
        self.lauf()
        self.stunde()
        self.lauf()                                                                     # Blöcke entstehen
        self.stunde()
        gelesen = []
        orig = self.api.blob_text
        self.api.blob_text = lambda sha: (gelesen.append(sha), orig(sha))[1]
        n_log = len(self.logs)
        self.lauf()
        block_shas = {sha for t in self.gh.trees.values() for p, sha in t.items() if p.startswith("h/") and not p.startswith(historie.NEU)}
        bl = [x for x in gelesen if x in block_shas]
        self.assertEqual(len(bl), len(set(bl)))                                        # jeder Block höchstens 1× je Lauf
        sich = [z for z in self.logs[n_log:] if z.startswith("Historie: Sicherung – ")]
        self.assertGreaterEqual(len(sich), 3)                                          # Zusammenführen + Zwischensicherungen + Ende
        self.assertRegex(sich[0], r"^Historie: Sicherung – \d+ Datei\(en\), [1-9]\d* entfernt, \d+\.\d\d MB, \d+ s\.$")
        self.assertTrue(all(z.startswith(("Historie: Sicherung – 1 Datei(en), 0 entfernt", "Historie: Sicherung – 0 Datei(en), 0 entfernt"))
                            for z in sich[1:]))                                         # danach je Sicherung höchstens 1 kleine Datei (Ende: nur Index)

    def test_abbruch_mitten_im_lauf_geholtes_gesichert(self):
        orig = historie.Historie._sichern
        zahl = [0]

        def sichern(this, head, files, index, bloecke, entfernen=()):
            zahl[0] += 1
            if zahl[0] == 2:                                                           # 2. Zwischensichern (nach 200) scheitert
                raise daten.GitHubError("GitHub antwortet 502 (Stand anlegen)", code=502)
            return orig(this, head, files, index, bloecke, entfernen)
        historie.Historie._sichern = sichern
        try:
            with self.assertRaises(daten.GitHubError):
                self.lauf()
        finally:
            historie.Historie._sichern = orig
        index, bloecke = self.zweig()
        self.assertEqual(len(index["items"]), 200)                                     # alle 200 geholten gesichert (vorher nur 100)
        self.assertEqual(sum(len(b) for b in bloecke.values()), 200)
        self.assertIn("100 geholte Item(s) vorher gesichert", "\n".join(self.logs))


if __name__ == "__main__":
    unittest.main()
