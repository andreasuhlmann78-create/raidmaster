"""VERLAUF-TAGE1 Schritt 2: AHledger-Tageswerte aus gespeicherten 30d-Antworten (zentral/ahledger_tage.py). Nachbau mit FakeGitHub. Gegenproben je Regel."""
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
import ahledger_tage as at  # noqa: E402
import test_forever_maerkte as tfm  # noqa: E402

ABRUF = 1796534537                                                   # 06.12.2026 05:22 UTC


def pkt(tag, mn=2, med=5, p25=1, p75=9, q=100, a=20):
    return {"t": f"{tag}T00:00:00.000Z", "min": mn, "median": med, "p25": p25, "p75": p75, "quantity": q, "auctions": a}


def antwort(tage, **k):
    return {"30d": {"range": "30d", "series": [pkt(t, **k) for t in tage]}, "7d": {"series": [{"t": "2026-12-05T03:00:00.000Z", "min": 1}]}}


class Basis(tfm.Basis):
    def historie(self, markt, bloecke: dict, index=True, neu: dict | None = None):
        d = {f"h/{i:04d}.json.gz": gzip.compress(json.dumps(b).encode()) for i, b in enumerate(bloecke)}
        for p, b in (neu or {}).items():
            d[f"h/neu/{p}.json.gz"] = gzip.compress(json.dumps(b).encode())
        if index:
            items = {iid: {"30d": [200, ABRUF, 1]} for b in bloecke for iid in b}
            d["index.json"] = json.dumps({"format": 2, "markt": markt, "items": items}).encode()
        self.zweig(at.hist_zweig(markt), d)

    def lauf(self, liste=None):
        return at.run(env={}, log=self.out.append, api=self.api, maerkte_liste=liste)

    def datei(self, zweig, p):
        h = self.api.head(zweig)
        if not h:
            return None
        f = {e["path"]: e["sha"] for e in self.api.tree(h)}
        return at.lies_tag(self.api.blob_text(f[p])) if p in f else None


class Tage(Basis):
    def test_unser_markt_nur_tage_vor_abruf(self):
        self.historie(at.UNSER, [{"117": antwort(["2026-12-04", "2026-12-05", "2026-12-06"]), "118": antwort(["2026-12-05"], med=None, p25=None)}])
        self.assertEqual(self.lauf([at.UNSER]), "fertig")
        self.assertEqual(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-04.csv.gz"), ("2026-12-04", {117: (2, 5, 1, 9, 100, 20)}))
        self.assertEqual(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-05.csv.gz")[1],
                         {117: (2, 5, 1, 9, 100, 20), 118: (2, None, None, 9, 100, 20)})
        self.assertIsNone(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-06.csv.gz"))       # Abruftag 06.12. unvollständig
        h = self.api.head("verlauf")
        f = {e["path"]: e["sha"] for e in self.api.tree(h)}
        kopf = gzip.decompress(self.api.blob_text(f["verlauf-ahledger-tage/2026-12-04.csv.gz"])).decode().split("\n")[0]
        self.assertEqual(kopf, "GSVERLAUF1-AHLTAG|2026-12-04|1|id:min:median_ahl:p25_ahl:p75_ahl:menge_mittel:auktionen_mittel|quelle=a|abruf=2026-12-06")
        self.assertFalse(any(p.startswith("verlauf/") for p in f))                               # nie in den Stundenordner
        self.assertIn("AHledger-Tage Zweig verlauf: 2 Tag-Dateien neu, 0 schon vorhanden", "\n".join(self.out))

    def test_ohne_index_letzter_punkt_ist_abruftag(self):
        self.historie(at.UNSER, [{"117": antwort(["2026-12-04", "2026-12-05"])}], index=False)
        self.lauf([at.UNSER])
        self.assertIsNotNone(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-04.csv.gz"))
        self.assertIsNone(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-05.csv.gz"))

    def test_neu_datei_gewinnt(self):
        self.historie(at.UNSER, [{"117": antwort(["2026-12-04"], med=5)}], neu={"1-001-0000": {"117": antwort(["2026-12-04"], med=7)}})
        self.lauf([at.UNSER])
        self.assertEqual(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-04.csv.gz")[1][117][1], 7)

    def test_nie_ueberschreiben_und_stunden_unberuehrt(self):
        alt = at.tag_datei("2026-12-04", {1: (9, 9, 9, 9, 9, 9)}, "2026-12-05")
        stunde = b"x"
        self.zweig("verlauf", {"verlauf-ahledger-tage/2026-12-04.csv.gz": alt, "verlauf/2026-12-04/0102.csv.gz": stunde})
        self.historie(at.UNSER, [{"117": antwort(["2026-12-04", "2026-12-05"])}])
        self.lauf([at.UNSER])
        self.assertEqual(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-04.csv.gz")[1], {1: (9, 9, 9, 9, 9, 9)})
        h = self.api.head("verlauf")
        f = {e["path"]: e["sha"] for e in self.api.tree(h)}
        self.assertEqual(self.api.blob_text(f["verlauf/2026-12-04/0102.csv.gz"]), stunde)
        self.assertIn("1 Tag-Dateien neu, 1 schon vorhanden (nicht überschrieben)", "\n".join(self.out))
        c = len(self.gh.commits)
        self.lauf([at.UNSER])                                                                    # nichts neu -> kein Commit
        self.assertEqual(len(self.gh.commits), c)

    def test_weitere_maerkte_ein_commit(self):
        self.historie(tfm.NH, [{"117": antwort(["2026-11-20", "2026-11-21"])}])
        self.historie(tfm.RA, [{"5": antwort(["2026-11-08"])}], index=False)
        c = len(self.gh.commits)
        self.assertEqual(self.lauf([tfm.NH, tfm.RA]), "fertig")
        self.assertEqual(len(self.gh.commits) - c, 1)
        self.assertEqual(self.datei("verlauf-maerkte", f"{tfm.NH}/ahledger-tage/2026-11-20.csv.gz")[1], {117: (2, 5, 1, 9, 100, 20)})
        self.assertIsNotNone(self.datei("verlauf-maerkte", f"{tfm.NH}/ahledger-tage/2026-11-21.csv.gz"))   # Abruftag laut index 06.12.
        self.assertIsNone(self.datei("verlauf-maerkte", f"{tfm.RA}/ahledger-tage/2026-11-08.csv.gz"))   # einziger Punkt = Abruftag

    def test_ungueltige_werte_leer(self):
        self.historie(at.UNSER, [{"117": antwort(["2026-12-04"], mn=-1, med=True, p25="3", q=None, a=None, p75=None)}])
        self.lauf([at.UNSER])
        self.assertIsNone(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-04.csv.gz"))      # alle Werte ungültig -> kein Eintrag
        self.historie(at.UNSER, [{"117": antwort(["2026-12-04"], mn=-1, med=True, p25="3", q=4, a=None, p75=None)}])
        self.lauf([at.UNSER])
        self.assertEqual(self.datei("verlauf", "verlauf-ahledger-tage/2026-12-04.csv.gz")[1], {117: (None, None, None, None, 4, None)})

    def test_kaputter_block_und_fehlende_zweige(self):
        self.zweig(at.hist_zweig(at.UNSER), {"h/0000.json.gz": b"kaputt", "index.json": b"{"})
        self.assertEqual(self.lauf([at.UNSER, tfm.NH]), "fertig")
        log = "\n".join(self.out)
        self.assertIn("h/0000.json.gz unlesbar", log)
        self.assertIn("index.json unlesbar", log)
        self.assertIn(f"AHledger-Tage {tfm.NH}: keine gespeicherten 30d-Reihen.", log)

    def test_lies_tag_prueft(self):
        d = at.tag_datei("2026-12-04", {1: (1, 2, 3, 4, 5, 6)}, "2026-12-05")
        self.assertEqual(at.lies_tag(d), ("2026-12-04", {1: (1, 2, 3, 4, 5, 6)}))
        with self.assertRaises(ValueError):
            at.lies_tag(gzip.compress(gzip.decompress(d).replace(b"|1|", b"|2|", 1)))
        with self.assertRaises(ValueError):
            at.lies_tag(gzip.compress(gzip.decompress(d).replace(b"quelle=a", b"quelle=f")))

    def test_ein_markt_fehler_haelt_andere_nicht_auf(self):
        self.historie(tfm.NH, [{"117": antwort(["2026-11-20", "2026-11-21"])}])
        orig = at.tage_aus_historie

        def teils(api, m, log=print):
            if m == at.UNSER:
                raise RuntimeError("x")
            return orig(api, m, log)
        at.tage_aus_historie = teils
        try:
            self.assertEqual(self.lauf([at.UNSER, tfm.NH]), "fehler")
        finally:
            at.tage_aus_historie = orig
        self.assertIsNotNone(self.datei("verlauf-maerkte", f"{tfm.NH}/ahledger-tage/2026-11-20.csv.gz"))


if __name__ == "__main__":
    unittest.main()
