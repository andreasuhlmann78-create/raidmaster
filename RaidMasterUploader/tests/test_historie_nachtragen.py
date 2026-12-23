"""VERLAUF-HISTORIE1: Lücken im Verlauf aus der gespeicherten AHledger-Historie füllen (zentral/historie_nachtragen.py) – nur echte Lücken,
eigener Ordner und eigene Art, nie überschreiben, alle Märkte. Nachbau mit FakeGitHub (kein Netz, kein AHledger-Abruf)."""
from __future__ import annotations

import gzip
import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import gehirn  # noqa: E402
import historie_nachtragen as hn  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

H0 = 1796256000                      # 03.12.2026 00:00 UTC


def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(t))


class Basis(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.out = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def zweig(self, name, files: dict):
        c = self.api.commit("x", self.api.make_tree({k: self.api.blob(v) for k, v in files.items()}))
        if self.api.head(name):
            self.api.set_ref(name, c)
        else:
            self.api.create_ref(name, c)

    def historie(self, markt, punkte: dict):
        """punkte {iid: [(t, min, quantity), …]} -> ein Block wie historie.py (7d-Reihe, dazu 30d, das NICHT benutzt wird)."""
        block = {str(i): {"7d": {"range": "7d", "series": [{"t": iso(t), "min": mn, "median": 999, "quantity": q} for t, mn, q in ps]},
                          "30d": {"range": "30d", "series": [{"t": iso(H0), "min": 1, "median": 1, "quantity": 1}]}} for i, ps in punkte.items()}
        self.zweig(hn.hist_zweig(markt), {"h/0000.json.gz": gzip.compress(json.dumps(block).encode()), "index.json": b"{}"})

    def files(self, zweig):
        return {e["path"]: e["sha"] for e in self.api.tree(self.api.head(zweig))}


class UnserMarkt(Basis):
    def setUp(self):
        super().setUp()
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: H0 + 10 * 3600)
        z = {2589: (30, 28, 100, 29, 31, 20, 40, 3060)}
        vl.ablegen(H0 + 600, z, "zentral")                              # Stunde 0: Zentral
        vl.ablegen(H0 + 3 * 3600 + 120, z, "forever", H0 + 3 * 3600)     # Stunde 3: forever
        self.alt = self.files(verlauf.BRANCH)
        self.historie(hn.UNSER, {2589: [(H0, 11, 5), (H0 + 3600, 12, 6), (H0 + 2 * 3600, 13, 7), (H0 + 3 * 3600, 14, 8), (H0 + 20 * 3600, 15, 9)],
                                 7777: [(H0 + 3600, 70, 1), (H0 + 4 * 3600 + 1800, 1, 1)]})   # 04:30 keine volle Stunde

    def test_nur_echte_luecken_eigener_ordner_nie_ueberschreiben(self):
        r = hn.markt_nachtragen(self.api, hn.UNSER, H0 + 10 * 3600, self.out.append)
        self.assertEqual((r["neu"], r["items"]), (2, 3))               # Stunden 1 und 2; Stunde 20 liegt in der Zukunft; 04:30 ist keine volle Stunde
        f = self.files(verlauf.BRANCH)
        for p, sha in self.alt.items():                                 # alle bisherigen Dateien unverändert (ausser index.json)
            if p != verlauf.INDEX:
                self.assertEqual(f[p], sha, p)
        neu = sorted(p for p in f if p.startswith(verlauf.HISTORIE))
        self.assertEqual(neu, [hn.ziel_pfad(hn.UNSER, H0 + 3600), hn.ziel_pfad(hn.UNSER, H0 + 2 * 3600)])
        self.assertFalse(any(p.startswith(verlauf.STUNDEN) and p not in self.alt for p in f))   # nichts im normalen Stundenordner
        stand, rows = verlauf.lies_stunde(self.api.blob_text(f[neu[0]]), voll=True)
        self.assertEqual(stand, H0 + 3600)
        self.assertEqual(rows[2589], (12, None, 6, None, None, None, None, None))   # min, median LEER, menge; Rest leer – keine Rundung
        self.assertEqual(rows[7777], (70, None, 1, None, None, None, None, None))
        self.assertIn("|von=nachgetragen-historie", gzip.decompress(self.api.blob_text(f[neu[0]])).decode().split("\n")[0])
        idx = json.loads(self.api.blob_text(f[verlauf.INDEX]))
        self.assertEqual([s[1] for s in idx["staende"]], ["zentral", "nachgetragen-historie", "nachgetragen-historie", "forever"])
        self.assertEqual(idx["luecken_zahl"], 0)
        self.assertIn(f"Historie {hn.UNSER}: 2 Stände nachgetragen (3 Item-Zeilen); ausgefallene Stunden vorher 2, nachher 0.", self.out)

    def test_zweiter_lauf_schreibt_nichts(self):
        hn.markt_nachtragen(self.api, hn.UNSER, H0 + 10 * 3600, self.out.append)
        head = self.api.head(verlauf.BRANCH)
        r = hn.markt_nachtragen(self.api, hn.UNSER, H0 + 10 * 3600, self.out.append)
        self.assertEqual(r["neu"], 0)
        self.assertEqual(self.api.head(verlauf.BRANCH), head)

    def test_gehirn_zaehlt_historie_nicht(self):
        hn.markt_nachtragen(self.api, hn.UNSER, H0 + 10 * 3600, self.out.append)
        m, d = gehirn.median24_und_dichte(self.api, self.files(verlauf.BRANCH), H0 + 4 * 3600)
        self.assertEqual((m[2589], d[2589]), (28, 2))                   # nur Zentral (28) und forever (28), nicht 12/13
        self.assertNotIn(7777, m)

    def test_hoeherer_rang_darf_spaeter_in_historie_stunde(self):
        hn.markt_nachtragen(self.api, hn.UNSER, H0 + 10 * 3600, self.out.append)
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: H0 + 10 * 3600)
        self.assertFalse(vl._stunde_hat(H0 + 3600 + 300, ohne_historie=True))   # einspielen.py: Historie blockiert Blizzard nicht
        self.assertTrue(vl._stunde_hat(H0 + 3600 + 300))
        self.assertFalse(vl._stunde_hat(H0 + 3600 + 300, "forever"))           # Stunden-Job: forever darf in die Stunde

    def test_aktivitaet_ueberspringt_historie(self):
        hn.markt_nachtragen(self.api, hn.UNSER, H0 + 10 * 3600, self.out.append)
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: H0 + 10 * 3600)
        vl.ablegen(H0 + 5 * 3600 + 600, {2589: (30, 28, 90, 29, 31, 20, 40, 3060)}, "zentral")
        akt = json.loads(self.api.blob_text(self.files(verlauf.BRANCH)["auswertung/aktivitaet.json"]))
        self.assertNotIn(H0 + 3600, [int(z["stand"]) for z in akt["staende"]])
        self.assertNotIn(H0 + 2 * 3600, [int(z["stand"]) for z in akt["staende"]])

    def test_ohne_historie_zweig_nichts(self):
        self.gh.refs.pop("historie")
        self.assertEqual(hn.markt_nachtragen(self.api, hn.UNSER, H0 + 10 * 3600, self.out.append)["neu"], 0)


class WeitereMaerkte(Basis):
    def test_markt_eigener_ordner_index_mit_art(self):
        k = "forever.pvp.alliance.eu"
        stand_datei = verlauf.stunden_datei(H0 + 600, {1: (10, 9, 8, None, None, None, None, None)}, verlauf_maerkte.VON + k)
        idx = {"format": 1, "markt": k, "staende": [[H0 + 600, 1, len(stand_datei)], [H0 + 3 * 3600, 1, 10]], "bytes_tag": {}, "luecken": [], "luecken_zahl": 2}
        self.zweig(verlauf_maerkte.ZWEIG, {verlauf_maerkte.pfad(k, H0 + 600): stand_datei, verlauf_maerkte.index_pfad(k): json.dumps(idx).encode()})
        self.historie(k, {1: [(H0 + 3600, 7, 3), (H0 + 2 * 3600, 8, 4)]})
        r = hn.markt_nachtragen(self.api, k, H0 + 10 * 3600, self.out.append)
        self.assertEqual(r["neu"], 2)
        f = self.files(verlauf_maerkte.ZWEIG)
        self.assertIn(f"{k}/historie/" + time.strftime("%Y-%m-%d/%H%M", time.gmtime(H0 + 3600)) + ".csv.gz", f)
        idx2 = json.loads(self.api.blob_text(f[verlauf_maerkte.index_pfad(k)]))
        self.assertEqual([s[3] if len(s) > 3 else None for s in idx2["staende"]], [None, hn.VON, hn.VON, None])
        self.assertEqual(idx2["luecken_zahl"], 0)
        self.assertEqual(f[verlauf_maerkte.pfad(k, H0 + 600)], self.api.blob(stand_datei))    # bestehender Stand unverändert

    def test_run_alle_maerkte_fehler_haelt_nichts_auf(self):
        r = hn.run(api=self.api, clock=lambda: H0, log=self.out.append)
        self.assertEqual(r, "fertig")                                    # ohne Index je Markt: nichts, kein Fehler
        self.assertEqual(sum(1 for x in self.out if "kein Verlauf-Index" in x), 8)


class Aufbewahrung(Basis):
    """VERLAUF-DB1 b): Historie-Stände nach 30 Tagen in EIGENE Tageswerte (Quelle h), nie mit den übrigen gemischt, nie überschrieben."""

    def test_unser_markt_historie_tage(self):
        alt = H0 - 40 * 86400
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: H0)
        vl.ablegen(alt + 600, {2589: (30, 28, 100, 29, 31, 20, 40, 3060)}, "zentral")
        self.historie(hn.UNSER, {2589: [(alt + 3600, 12, 6), (alt + 2 * 3600, 14, 7)], 7777: [(alt + 3600, 70, 1)]})
        self.assertEqual(hn.markt_nachtragen(self.api, hn.UNSER, H0, self.out.append)["neu"], 2)
        vl.ablegen(H0 + 600, {2589: (30, 28, 100, 29, 31, 20, 40, 3060)}, "zentral")      # neuer Stand -> Verdichtung
        f = self.files(verlauf.BRANCH)
        tag = time.strftime("%Y-%m-%d", time.gmtime(alt))
        self.assertFalse(any(p.startswith(verlauf.HISTORIE) for p in f))                  # Historie-Stunden weg
        h = gzip.decompress(self.api.blob_text(f[f"{verlauf.HISTORIE_TAGE}{tag}.csv.gz"])).decode().split("\n")
        self.assertTrue(h[0].endswith("|staende=2|quelle=h2"), h[0])
        zeilen = {r.split(":")[0]: r.split(":") for r in h[1:] if r}
        self.assertEqual(zeilen["2589"][1:4] + zeilen["2589"][-2:], ["13", "12", "14", "2", "h"])   # Median 12/14 -> 13 (halbe aufrunden)
        self.assertEqual(zeilen["2589"][4], "")                                            # median leer
        z = gzip.decompress(self.api.blob_text(f[f"{verlauf.TAGE}{tag}.csv.gz"])).decode().split("\n")
        self.assertTrue(z[0].endswith("|staende=1|quelle=f0,z1"), z[0])                  # übrige Tageswerte ohne Historie
        self.assertNotIn("7777", [r.split(":")[0] for r in z[1:] if r])
        # Tag ist verdichtet -> ein weiterer Lauf trägt dort nichts mehr nach (nie überschreiben)
        self.historie(hn.UNSER, {2589: [(alt + 5 * 3600, 99, 1)]})
        self.assertEqual(hn.markt_nachtragen(self.api, hn.UNSER, H0, self.out.append)["neu"], 0)

    def test_vorhandene_historie_tage_nie_ueberschrieben(self):
        alt = H0 - 40 * 86400
        tag = time.strftime("%Y-%m-%d", time.gmtime(alt))
        vorher = self.api.blob(b"bestehend")
        stunde = self.api.blob(verlauf.stunden_datei(alt + 3600, {1: (None, 7, 3, None, None, None, None, None)}, hn.VON))
        files = {f"{verlauf.HISTORIE_TAGE}{tag}.csv.gz": vorher, hn.ziel_pfad(hn.UNSER, alt + 3600): stunde}
        entries = dict(files)
        verlauf.Verlauf(self.api)._verdichten(files, entries, H0)
        self.assertEqual(entries[f"{verlauf.HISTORIE_TAGE}{tag}.csv.gz"], vorher)
        self.assertNotIn(hn.ziel_pfad(hn.UNSER, alt + 3600), entries)

    def test_weiterer_markt_historie_tage(self):
        k = "forever.pvp.alliance.eu"
        alt = H0 - 40 * 86400
        hz = verlauf.stunden_datei(alt + 3600, {1: (None, 7, 3, None, None, None, None, None)}, hn.VON)
        files = {f"{k}/historie/" + time.strftime("%Y-%m-%d/%H%M", time.gmtime(alt + 3600)) + ".csv.gz": self.api.blob(hz),
                 verlauf_maerkte.pfad(k, alt + 600): self.api.blob(verlauf.stunden_datei(alt + 600, {1: (10, 9, 8, None, None, None, None, None)},
                                                                                        verlauf_maerkte.VON + k))}
        entries = dict(files)
        vm = verlauf_maerkte.VerlaufMaerkte(self.api, log=self.out.append)
        tage = vm._verdichten(k, files, entries, H0)
        tag = time.strftime("%Y-%m-%d", time.gmtime(alt))
        self.assertEqual(tage, [tag])
        self.assertNotIn(f"{k}/historie/" + time.strftime("%Y-%m-%d/%H%M", time.gmtime(alt + 3600)) + ".csv.gz", entries)
        h = gzip.decompress(self.api.blob_text(entries[verlauf_maerkte.historie_tag_pfad(k, tag)])).decode().split("\n")
        self.assertTrue(h[0].endswith("|quelle=h1") and h[1].endswith(":1:h"), h[:2])
        z = gzip.decompress(self.api.blob_text(entries[verlauf_maerkte.tag_pfad(k, tag)])).decode().split("\n")
        # FOREVER-MAERKTE1: Markt-Tageswerte jetzt mit Quelle je Item wie unser Markt (AHledger-Stand -> z); Historie bleibt getrennt
        self.assertTrue(z[0].endswith("|staende=1|quelle=f0,z1") and z[1].endswith(":1:z"), z[:2])


if __name__ == "__main__":
    unittest.main()
