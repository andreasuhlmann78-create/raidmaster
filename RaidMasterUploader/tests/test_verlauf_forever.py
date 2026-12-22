"""VERLAUF-FOREVER1: je UTC-Stunde zuerst der Forever-Stand (Daten-Repo-Zweig "forever"), Zentral nur, wenn Forever für die Stunde fehlt.
Nachbau: zentral.run (Stunden-Job) gegen FakeGitHub, AHledger-Nachbau (Werte) und einen von Hand gesetzten Zweig "forever" wie forever/teilen.py."""
from __future__ import annotations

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
import fremd  # noqa: E402
import verlauf  # noqa: E402
import zentral  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_verlauf import Werte  # noqa: E402

H0 = 1797897600                      # 22.12.2026 00:00 UTC (volle Stunde)
FROWS = ["2589:33:27:120:34:35:21:41:3060", "2592:250:205:31:::::", "7777:70:60:5:::::"]   # 2589 mit Absatz (wird im Verlauf leer)


def ftext(stand, rows=FROWS):
    return ("\n".join(["# Kommentar", f"GSF1|forever/pvp/horde/eu|{stand}|{len(rows)}"] + rows) + "\n").encode()


class Basis(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.clock = [float(H0 + 16 * 60)]
        self.net = Werte(self.clock)
        self.out = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def lauf(self, t=None):
        if t is not None:
            self.clock[0] = float(t)
        info = {}
        zentral.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, get=self.net, sleep=lambda s: None,
                    clock=lambda: self.clock[0], log=self.out.append, info=info)
        return info.get("verlauf")

    def forever(self, stand, aktiv=True, text=None, meta_stand=None):
        meta = {"format": 1, "markt": "forever/pvp/horde/eu", "stand": stand if meta_stand is None else meta_stand, "aktiv": aktiv, "tage": 4}
        tree = self.api.make_tree({fremd.FOREVER_TXT: self.api.blob(text if text is not None else ftext(stand)),
                                   fremd.FOREVER_META: self.api.blob(json.dumps(meta).encode())})
        c = self.api.commit("x", tree)
        if self.api.head(fremd.FOREVER_ZWEIG):
            self.api.set_ref(fremd.FOREVER_ZWEIG, c)
        else:
            self.api.create_ref(fremd.FOREVER_ZWEIG, c)

    def index(self):
        _h, files, idx = verlauf.Verlauf(self.api)._index()
        return files, idx

    def staende(self):
        return [(int(s[0]), s[1]) for s in self.index()[1].get("staende") or []]

    def wartend(self):
        return sorted(k for k in self.index()[0] if k.startswith(verlauf.WARTEND))


class Vorrang(Basis):
    def test_forever_zuerst_zentral_wartet_und_wird_verworfen(self):
        self.forever(H0 + 120)                                            # Forever-Stand 00:02
        self.assertEqual(self.lauf(H0 + 3600 + 16 * 60), ["keine", "wartet"])    # 01:16: Zentral-Stand 01:15 wartet (Forever 01:xx kann kommen)
        self.assertEqual(self.staende(), [(H0 + 120, "forever")])
        self.assertEqual(len(self.wartend()), 1)
        self.forever(H0 + 3600 + 120)                                     # Forever 01:02 kommt nach dem Stunden-Job
        self.lauf(H0 + 2 * 3600 + 16 * 60)                                # 02:16
        self.assertEqual(self.staende(), [(H0 + 120, "forever"), (H0 + 3600 + 120, "forever")])
        self.assertEqual(len(self.wartend()), 1)                          # alter verworfen, neuer (02:15) wartet
        self.assertTrue(self.wartend()[0].startswith(f"{verlauf.WARTEND}{H0 + 2 * 3600 + 15 * 60}-"))
        self.assertTrue(any("verworfen – Forever hat die Stunde" in x for x in self.out), self.out)
        self.assertEqual(self.index()[1]["luecken_zahl"], 0)

    def test_forever_ueberspringt_stunde_zentral_wird_abgelegt(self):
        self.forever(H0 + 120)
        self.lauf(H0 + 3600 + 16 * 60)                                    # Zentral 01:15 wartet
        self.forever(H0 + 2 * 3600 + 120)                                 # Forever springt von 00:02 auf 02:02 (01 fehlt)
        self.lauf(H0 + 2 * 3600 + 16 * 60)
        st = self.staende()
        self.assertIn((H0 + 3600 + 15 * 60, "zentral"), st)               # Zentral füllt die Stunde 01
        self.assertIn((H0 + 2 * 3600 + 120, "forever"), st)
        self.assertNotIn(H0 + 2 * 3600 + 15 * 60, [s for s, _ in st])     # Zentral 02:15: Stunde 02 hat Forever -> nicht abgelegt
        self.assertEqual(self.wartend(), [])
        self.assertTrue(any("Forever hat die Stunde übersprungen" in x for x in self.out), self.out)

    def test_wartezeit_um_nach_3_std(self):
        self.forever(H0 + 120)
        self.lauf(H0 + 3600 + 16 * 60)
        self.net.mode = "304"                                             # keine neue Zentral-Tabelle
        self.forever(H0 + 120)
        self.lauf(H0 + 3600 + 15 * 60 + verlauf.WARTEN_MAX_S - 1)         # Forever jetzt > 3 Std. alt -> nicht frisch -> sofort
        self.assertIn((H0 + 3600 + 15 * 60, "zentral"), self.staende())

    def test_forever_nicht_frisch_zentral_sofort(self):
        self.forever(H0 + 120)
        self.lauf(H0 + 120 + verlauf.FOREVER_FRISCH_S + 1)
        self.assertEqual(self.wartend(), [])
        self.assertIn((H0 + 120 + verlauf.FOREVER_FRISCH_S + 1 - 60, "zentral"), self.staende())

    def test_genau_3_std_ist_noch_frisch(self):
        self.forever(H0 + 120)
        self.assertEqual(self.lauf(H0 + 120 + verlauf.FOREVER_FRISCH_S), ["keine", "wartet"])

    def test_forever_aus_oder_kaputt_zentral_wie_bisher(self):
        for kw in ({"aktiv": False}, {"text": b"kaputt"}, {"meta_stand": H0 + 121}):
            with self.subTest(kw=kw):
                self.tearDown(); self.setUp()
                self.forever(H0 + 120, **kw)
                self.lauf(H0 + 3600 + 16 * 60)
                self.assertEqual(self.staende(), [(H0 + 3600 + 15 * 60, "zentral")])
                self.assertEqual(self.wartend(), [])

    def test_ohne_zweig_forever_wie_bisher(self):
        self.assertEqual(self.lauf(H0 + 16 * 60), ["keine", "gesichert"])
        self.assertEqual(self.staende(), [(H0 + 15 * 60, "zentral")])

    def test_zentral_in_stunde_mit_forever_vorhanden(self):
        self.forever(H0 + 3600 + 120)
        self.assertEqual(self.lauf(H0 + 3600 + 30 * 60), ["keine", "vorhanden"])
        self.assertEqual(self.staende(), [(H0 + 3600 + 120, "forever")])


class NieUeberschreiben(Basis):
    def test_bestehender_zentral_stand_bleibt(self):
        self.lauf(H0 + 16 * 60)                                           # ohne Forever: Zentral 00:15 abgelegt
        files, _ = self.index()
        alt = files[verlauf.pfad(H0 + 15 * 60)]
        self.forever(H0 + 120)                                            # Forever 00:02 derselben Stunde
        self.net.mode = "304"
        self.lauf(H0 + 3600 + 16 * 60)
        files, _ = self.index()
        self.assertEqual(files[verlauf.pfad(H0 + 15 * 60)], alt)           # Datei unverändert
        self.assertIn((H0 + 120, "forever"), self.staende())
        self.assertIn((H0 + 15 * 60, "zentral"), self.staende())

    def test_forever_stand_nur_einmal(self):
        self.forever(H0 + 120)
        self.lauf(H0 + 3600 + 16 * 60)
        self.net.mode = "304"
        self.lauf(H0 + 3600 + 40 * 60)
        self.assertEqual([s for s in self.staende() if s[1] == "forever"], [(H0 + 120, "forever")])

    def test_zweiter_forever_stand_derselben_stunde_nicht(self):
        self.forever(H0 + 120)
        self.lauf(H0 + 16 * 60)
        self.forever(H0 + 45 * 60)                                        # zweiter Forever-Stand in Stunde 00
        self.net.mode = "304"
        self.lauf(H0 + 50 * 60)
        self.assertEqual([s for s in self.staende() if s[1] == "forever"], [(H0 + 120, "forever")])

    def test_grenzen(self):
        self.assertEqual((verlauf.FOREVER_FRISCH_S, verlauf.WARTEN_MAX_S), (3 * 3600, 3 * 3600))


class Aufbewahrung(Basis):
    """VERLAUF-DB1: Blizzard-Stände gehen wie Zentral-Stände in die dauerhaften Tageswerte, Quelle je Tageswert vermerkt."""

    def test_verdichten_mit_quelle(self):
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: self.clock[0])
        alt = H0 - 40 * 86400                                             # Tag ganz älter als 30 Tage
        z = {2589: (30, 28, 100, 29, 31, 20, 40, 3060)}
        f = {2589: (33, 27, 120, None, None, None, None, None), 7777: (70, 60, 5, None, None, None, None, None)}
        vl.ablegen(alt + 120, f, "forever", alt + 120)
        vl.ablegen(alt + 3600 + 600, z, "zentral")
        vl.ablegen(alt + 2 * 3600 + 120, f, "nachgetragen-forever")
        nur_blizzard = H0 - 39 * 86400                                    # Tag nur mit Blizzard-Ständen
        vl.ablegen(nur_blizzard + 120, f, "forever", nur_blizzard + 120)
        vl.ablegen(H0 + 600, z, "zentral")                                # neuer Stand -> Verdichtung der alten Tage
        files, idx = self.index()
        tag = time.strftime("%Y-%m-%d", time.gmtime(alt))
        tag2 = time.strftime("%Y-%m-%d", time.gmtime(nur_blizzard))
        self.assertFalse(any(k.startswith(f"{verlauf.STUNDEN}{tag}") or k.startswith(f"{verlauf.STUNDEN}{tag2}") for k in files))
        import gzip

        def lesen(t):
            return gzip.decompress(self.api.blob_text(files[f"{verlauf.TAGE}{t}.csv.gz"])).decode().split("\n")
        text = lesen(tag)
        self.assertEqual(text[0].split("|")[3], verlauf.TAGE_FELDER_Q)
        self.assertTrue(text[0].endswith("|staende=3|quelle=f2,z1"), text[0])
        zeilen = {r.split(":")[0]: r.split(":") for r in text[1:] if r}
        self.assertEqual(zeilen["2589"][-2:], ["3", "g"])                 # 3 Stände, gemischt
        self.assertEqual(zeilen["2589"][1:4], ["27", "27", "28"])         # minBuyout Median/Min/Max über Forever 27, 27 und Zentral 28
        self.assertEqual(zeilen["7777"][-2:], ["2", "f"])                 # nur Forever
        text2 = lesen(tag2)                                               # Tag nur mit Blizzard -> Tageswerte, Quelle f
        self.assertTrue(text2[0].endswith("|staende=1|quelle=f1,z0"), text2[0])
        self.assertTrue(all(r.endswith(":f") for r in text2[1:] if r))
        self.assertIn(tag, idx["verdichtet_tage"])

    def test_nur_zentral_quelle_z_und_ohne_quelle_wie_bisher(self):
        rows = {1: (1, 2, 3, None)}
        mit = gzip_text(verlauf.tages_datei("2026-12-01", [(H0, rows, False)]))
        self.assertTrue(mit[0].endswith("|quelle=f0,z1"))
        self.assertTrue(mit[1].endswith(":1:z"))
        ohne = gzip_text(verlauf.tages_datei("2026-12-01", [(H0, rows)]))   # verlauf_maerkte: Format unverändert
        self.assertTrue(ohne[0].endswith("|staende=1"))
        self.assertEqual(ohne[0].split("|")[3], verlauf.TAGE_FELDER)
        self.assertTrue(ohne[1].endswith(":1"))

    def test_ist_blizzard(self):
        for von, soll in (("forever", True), ("nachgetragen-forever", True), ("zentral", False), ("nachgetragen", False), ("ab12", False)):
            self.assertEqual(verlauf.ist_blizzard(verlauf.stunden_datei(H0, {1: (1, 1, 1, None, None, None, None, None)}, von)), soll, von)


def gzip_text(data):
    import gzip
    return gzip.decompress(data).decode().split("\n")


class Felder(Basis):
    def test_forever_felder_nach_position(self):
        self.forever(H0 + 120)
        self.lauf(H0 + 3600 + 16 * 60)
        files, _ = self.index()
        stand, rows = verlauf.lies_stunde(self.api.blob_text(files[verlauf.pfad(H0 + 120)]), voll=True)
        self.assertEqual(stand, H0 + 120)
        self.assertEqual(rows[2589], (27, 33, 120, None, 34, 35, 21, 41))    # minBuyout, median, menge, absatz leer, med7, med30, tief30, hoch30
        self.assertEqual(rows[2592], (205, 250, 31, None, None, None, None, None))
        self.assertEqual(sorted(rows), [2589, 2592, 7777])


if __name__ == "__main__":
    unittest.main()
