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


if __name__ == "__main__":
    unittest.main()
