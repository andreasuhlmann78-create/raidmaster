"""FOREVER-MAERKTE1: Verlauf der festen weiteren Märkte mit Blizzard-Vorrang (zentral/verlauf_maerkte.py) und Nachtragen der Forever-Rohstände
dieser Märkte (zentral/einspielen.py). Nachbau: FakeGitHub mit Zweig "maerkte" (AHledger-Tabellen) und Zweig "forever" wie forever/teilen.py
(maerkte.json + maerkte/<kennung>.txt). Gegenproben je Regel."""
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
import einspielen  # noqa: E402
import fremd  # noqa: E402
import maerkte  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte as vm  # noqa: E402
from test_daten import TOKEN  # noqa: E402
from test_einspielen import MitLoeschen  # noqa: E402

H0 = 1797897600                      # 22.12.2026 00:00 UTC
NH = "forever.normal.horde.eu"
RA = "forever.rp.alliance.eu"
AROWS = ["2589:224:46:22760:229:231:180:260:306560", "2592:250:205:31:::::"]
FROWS = ["2589:33:27:120:34:35:21:41:3060", "7777:70:60:5:::::"]


def ahl(k, stand, rows=AROWS):
    return ("\n".join([f"AHL1|{k.replace('.', '/')}|{stand}|{len(rows)}"] + rows) + "\n").encode()


def gsf(k, stand, rows=FROWS, markt=None):
    return ("\n".join(["# Daten: Blizzard Entertainment", f"GSF1|{(markt or k).replace('.', '/')}|{stand}|{len(rows)}"] + rows) + "\n").encode()


class Basis(unittest.TestCase):
    def setUp(self):
        self.gh = MitLoeschen()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.clock = [float(H0 + 16 * 60)]
        self.out: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def zweig(self, name, dateien: dict):
        c = self.api.commit("x", self.api.make_tree({p: self.api.blob(d) for p, d in dateien.items()}))
        if self.api.head(name):
            self.api.set_ref(name, c)
        else:
            self.api.create_ref(name, c)

    def zentral(self, staende: dict):
        """Zweig "maerkte": {kennung: stand} -> AHledger-Tabellen."""
        self.zweig(maerkte.ZWEIG, {f"{k}.txt": ahl(k, s) for k, s in staende.items()})

    def forever(self, staende: dict, aktiv=True, meta=None, texte=None):
        """Zweig "forever" wie teilen.py: forever.txt/json (unser Markt) + maerkte.json + maerkte/<k>.txt."""
        mj = {"format": 1, "aktiv": aktiv, "maerkte": {k: {"haus": 0, "stand": s, "items": len(FROWS)} for k, s in staende.items()}, "fehlt": {}}
        if meta:
            mj.update(meta)
        d = {fremd.FOREVER_TXT: b"# x\nGSF1|forever/pvp/horde/eu|1|0\n", fremd.FOREVER_META: b'{"aktiv": true}', vm.FOREVER_META: json.dumps(mj).encode()}
        for k, s in staende.items():
            d[vm.forever_pfad(k)] = (texte or {}).get(k) or gsf(k, s)
        self.zweig(fremd.FOREVER_ZWEIG, d)

    def sichern(self, t=None):
        if t is not None:
            self.clock[0] = float(t)
        return vm.VerlaufMaerkte(self.api, log=self.out.append, clock=lambda: self.clock[0]).sichern()

    def files(self):
        h = self.api.head(vm.ZWEIG)
        return {e["path"]: e["sha"] for e in self.api.tree(h)} if h else {}

    def index(self, k=NH):
        return json.loads(self.api.blob_text(self.files()[vm.index_pfad(k)]))

    def staende(self, k=NH):
        return [(int(s[0]), s[3] if len(s) > 3 else "ahledger") for s in self.index(k)["staende"]]

    def wartend(self, k=NH):
        return sorted(p for p in self.files() if p.startswith(f"{k}/wartend/"))


class Lesen(Basis):
    def test_nur_aktiv_richtiger_markt_stand_gleich(self):
        self.forever({NH: H0 + 120, RA: H0 + 120})
        fv = vm.forever_lesen(self.api, self.clock[0], self.out.append)
        self.assertEqual(sorted(fv), [NH, RA])
        self.assertEqual(fv[NH][0], H0 + 120)
        self.assertEqual(fv[NH][1][2589], (33, 27, 120, 34, 35, 21, 41, None))       # Absatz leer, übrige Felder nach Position
        self.forever({NH: H0 + 120}, aktiv=False)
        self.assertEqual(vm.forever_lesen(self.api, self.clock[0], self.out.append), {})
        self.forever({NH: H0 + 120}, meta={"aktiv": "ja"})                             # nur echtes true
        self.assertEqual(vm.forever_lesen(self.api, self.clock[0], self.out.append), {})

    def test_verworfen_kopf_anderer_markt_oder_stand_passt_nicht(self):
        self.forever({NH: H0 + 120, RA: H0 + 120}, texte={NH: gsf(NH, H0 + 120, markt=RA)})
        self.assertEqual(sorted(vm.forever_lesen(self.api, self.clock[0], self.out.append)), [RA])
        self.assertIn(f"{NH}: Tabelle verworfen (anderer Markt", "\n".join(self.out))
        self.forever({NH: H0 + 120}, texte={NH: gsf(NH, H0 + 60)})                      # Vermerk 00:02, Tabelle 00:01
        self.assertEqual(vm.forever_lesen(self.api, self.clock[0], self.out.append), {})
        self.assertIn("Stand im Vermerk passt nicht", self.out[-1])
        self.forever({NH: H0 + 120}, texte={NH: gsf(NH, H0 + 120)[2:]})               # ohne Kommentarzeile
        self.assertEqual(vm.forever_lesen(self.api, self.clock[0], self.out.append), {})

    def test_unser_markt_und_fremde_kennung_nie(self):
        self.forever({"forever.pvp.horde.eu": H0 + 120, "forever.normal.horde.us": H0 + 120})
        self.assertEqual(vm.forever_lesen(self.api, self.clock[0], self.out.append), {})

    def test_ohne_zweig_oder_vermerk_leer(self):
        self.assertEqual(vm.forever_lesen(self.api, self.clock[0], self.out.append), {})
        self.zweig(fremd.FOREVER_ZWEIG, {fremd.FOREVER_TXT: b"x"})
        self.assertEqual(vm.forever_lesen(self.api, self.clock[0], self.out.append), {})
        self.zweig(fremd.FOREVER_ZWEIG, {vm.FOREVER_META: b"{kaputt"})
        self.assertEqual(vm.forever_lesen(self.api, self.clock[0], self.out.append), {})

    def test_lies_kopf_kennung(self):
        for von in (vm.VON, vm.FOREVER_VON, vm.NACH_FOREVER_VON):
            d = verlauf.stunden_datei(H0, {1: (1, 2, 3, None, None, None, None, None)}, von + NH)
            self.assertEqual(vm.lies(d, NH)[0], H0)
            self.assertEqual(vm.ist_blizzard(d), von != vm.VON)
            with self.assertRaises(ValueError):
                vm.lies(d, RA)
        with self.assertRaises(ValueError):
            vm.lies(verlauf.stunden_datei(H0, {}, "forever"), NH)                       # Kopf unseres Markts nie in einem weiteren Markt
        for von in ("fremd:" + NH, "forever" + NH, "ahledger:x" + NH):
            with self.assertRaises(ValueError):
                vm.lies(verlauf.stunden_datei(H0, {}, von), NH)


class Vorrang(Basis):
    def test_forever_zuerst_ahledger_wartet_und_wird_verworfen(self):
        self.forever({NH: H0 + 120})                                                  # Forever 00:02
        self.zentral({NH: H0 + 3600 + 5 * 60})                                        # AHledger 01:05
        self.assertEqual(self.sichern(H0 + 3600 + 16 * 60), "gesichert")               # 01:16
        self.assertEqual(self.staende(), [(H0 + 120, "forever")])
        self.assertEqual(self.wartend(), [vm.wartend_pfad(NH, H0 + 3600 + 300)])
        self.forever({NH: H0 + 3600 + 120})                                           # Forever 01:02 kommt nach dem Stunden-Job
        self.assertEqual(self.sichern(H0 + 2 * 3600 + 16 * 60), "gesichert")
        self.assertEqual(self.staende(), [(H0 + 120, "forever"), (H0 + 3600 + 120, "forever")])
        self.assertEqual(self.wartend(), [])
        self.assertIn("verworfen – Forever hat die Stunde", "\n".join(self.out))
        f = self.files()
        d = self.api.blob_text(f[vm.pfad(NH, H0 + 120)])
        self.assertTrue(vm.ist_blizzard(d))
        self.assertEqual(vm.lies(d, NH)[1][2589][3], None)                            # Absatz leer
        self.assertEqual(self.index()["luecken_zahl"], 0)

    def test_zweiter_forever_stand_derselben_stunde_nicht(self):
        self.forever({NH: H0 + 120})
        self.sichern(H0 + 16 * 60)
        self.forever({NH: H0 + 40 * 60})                                              # neuer Stand 00:40 – Stunde hat schon Forever
        self.assertEqual(self.sichern(H0 + 50 * 60), "vorhanden")
        self.assertEqual(self.staende(), [(H0 + 120, "forever")])

    def test_forever_ueberspringt_stunde_ahledger_abgelegt(self):
        self.forever({NH: H0 + 120})
        self.zentral({NH: H0 + 3600 + 300})
        self.sichern(H0 + 3600 + 16 * 60)
        self.forever({NH: H0 + 2 * 3600 + 120})                                       # Forever 02:02 – Stunde 01 übersprungen
        self.sichern(H0 + 2 * 3600 + 16 * 60)
        self.assertEqual(self.staende(), [(H0 + 120, "forever"), (H0 + 3600 + 300, "ahledger"), (H0 + 2 * 3600 + 120, "forever")])
        self.assertEqual(self.wartend(), [])
        self.assertIn("Forever hat die Stunde übersprungen", "\n".join(self.out))

    def test_wartezeit_um(self):
        self.forever({NH: H0 + 3600 + 120})                                           # Forever 01:02
        self.zentral({NH: H0 + 3600 + 300})                                           # AHledger 01:05 – gleiche Stunde, Forever schon da
        self.sichern(H0 + 3600 + 16 * 60)
        self.assertEqual(self.staende(), [(H0 + 3600 + 120, "forever")])              # AHledger dieser Stunde nicht abgelegt, wartet nicht
        self.assertEqual(self.wartend(), [])
        self.zentral({NH: H0 + 2 * 3600 + 300})                                       # AHledger 02:05, Forever bleibt 01:02 (noch frisch)
        self.assertEqual(self.sichern(H0 + 2 * 3600 + 16 * 60), "wartet")
        self.assertEqual(len(self.wartend()), 1)
        self.assertEqual(self.sichern(H0 + 4 * 3600 + 15 * 60), "gesichert")           # 04:15: Forever 01:02 nicht mehr frisch (> 3 Std.)
        self.assertEqual(self.staende()[-1], (H0 + 2 * 3600 + 300, "ahledger"))
        self.assertIn("Forever nicht frisch", "\n".join(self.out))

    def test_wartezeit_grenze(self):
        # Mit echten Zahlen ist Forever nach 3 Std. Wartezeit nie mehr frisch (gleiche Grenze wie unser Markt); die Wartezeit allein prüfen:
        # Frische hier künstlich 10 Std.
        alt = verlauf.FOREVER_FRISCH_S
        verlauf.FOREVER_FRISCH_S = 10 * 3600
        try:
            self.forever({NH: H0 + 3600 + 3000})                                      # Forever 01:50
            self.zentral({NH: H0 + 2 * 3600 + 3300})                                  # AHledger 02:55 wartet
            self.sichern(H0 + 2 * 3600 + 3400)
            self.assertEqual(len(self.wartend()), 1)
            self.sichern(H0 + 2 * 3600 + 3300 + verlauf.WARTEN_MAX_S)                   # genau 3 Std.: wartet weiter
            self.assertEqual(len(self.wartend()), 1)
            self.sichern(H0 + 2 * 3600 + 3300 + verlauf.WARTEN_MAX_S + 1)
            self.assertEqual(self.wartend(), [])
            self.assertEqual(self.staende()[-1], (H0 + 2 * 3600 + 3300, "ahledger"))
            self.assertIn("Wartezeit um", "\n".join(self.out))
        finally:
            verlauf.FOREVER_FRISCH_S = alt

    def test_ohne_forever_wie_bisher(self):
        self.zentral({NH: H0 + 300, RA: H0 + 300})
        self.assertEqual(self.sichern(), "gesichert")
        self.assertEqual((self.staende(), self.staende(RA)), ([(H0 + 300, "ahledger")], [(H0 + 300, "ahledger")]))
        self.assertEqual(len(self.index()["staende"][0]), 3)                           # Index-Eintrag unverändert [Zeit, Items, Bytes]
        self.assertEqual(self.sichern(), "vorhanden")
        self.forever({NH: H0 + 120}, aktiv=False)                                     # Umschalter aus -> AHledger sofort
        self.zentral({NH: H0 + 3600 + 300})
        self.sichern(H0 + 3600 + 16 * 60)
        self.assertEqual(self.staende()[-1], (H0 + 3600 + 300, "ahledger"))

    def test_nur_forever_ohne_ahledger_zweig(self):
        self.forever({RA: H0 + 120})
        self.assertEqual(self.sichern(), "gesichert")
        self.assertEqual(self.staende(RA), [(H0 + 120, "forever")])
        self.assertNotIn(vm.index_pfad(NH), self.files())
        self.assertEqual(self.sichern(), "vorhanden")                                 # gleicher Forever-Stand -> nichts neu
        self.assertEqual(len(self.staende(RA)), 1)

    def test_maerkte_getrennt(self):
        self.forever({NH: H0 + 120})
        self.zentral({NH: H0 + 300, RA: H0 + 300})
        self.sichern()
        self.assertEqual(self.staende(), [(H0 + 120, "forever")])
        self.assertEqual(self.staende(RA), [(H0 + 300, "ahledger")])                   # RA ohne Forever: sofort, wartet nicht
        self.assertEqual(self.wartend(RA), [])
        self.assertTrue(all(p.split("/", 1)[0] in maerkte.FEST for p in self.files()))

    def test_fehler_im_forever_teil_haelt_ahledger_nicht_auf(self):
        orig = vm.forever_lesen
        vm.forever_lesen = lambda *a: (_ for _ in ()).throw(RuntimeError("kaputt"))
        try:
            self.zentral({NH: H0 + 300})
            self.assertEqual(self.sichern(), "gesichert")
        finally:
            vm.forever_lesen = orig
        self.assertEqual(self.staende(), [(H0 + 300, "ahledger")])
        self.assertIn("Verlauf Märkte Forever: Fehler (RuntimeError: kaputt)", "\n".join(self.out))

    def test_kaputter_wartender_stand(self):
        self.zweig(vm.ZWEIG, {f"{NH}/wartend/abc.txt.gz": b"x", vm.wartend_pfad(NH, H0 + 300): b"keingzip"})
        self.assertEqual(self.sichern(H0 + 5 * 3600), "vorhanden")                     # beide entfernt, nichts abgelegt
        self.assertEqual(self.wartend(), [])
        self.assertIn("unlesbarer wartender Stand entfernt", "\n".join(self.out))
        self.assertIn("wartender Stand verworfen", "\n".join(self.out))

    def test_verdichten_mit_quelle(self):
        self.forever({NH: H0 + 120})
        self.zentral({NH: H0 + 3600 + 300})
        self.sichern(H0 + 3600 + 16 * 60)
        self.sichern(H0 + 5 * 3600)                                                   # AHledger 01:05 abgelegt (Forever nicht frisch)
        neu = H0 + (verlauf.STUNDEN_TAGE + 2) * 86400
        self.forever({NH: neu})
        self.zentral({})
        self.sichern(neu + 60)
        f = self.files()
        tag = time.strftime("%Y-%m-%d", time.gmtime(H0))
        z = gzip.decompress(self.api.blob_text(f[vm.tag_pfad(NH, tag)])).decode().split("\n")
        self.assertTrue(z[0].endswith("|staende=2|quelle=f1,z1"), z[0])
        q = {r.split(":")[0]: r.split(":")[-1] for r in z[1:] if r}
        self.assertEqual(q, {"2589": "g", "2592": "z", "7777": "f"})
        self.assertFalse(any(p.startswith(f"{NH}/stunden/{tag}") for p in f))


class Nachtragen(Basis):
    def importzweig(self, dateien: dict):
        self.zweig(einspielen.IMPORT, dateien)

    def einspielen(self):
        return einspielen.run(env={}, clock=lambda: self.clock[0], log=self.out.append, api=self.api)

    def test_nur_luecken_ein_commit_je_markt(self):
        self.zentral({NH: H0 + 300})
        self.sichern(H0 + 600)
        self.zentral({NH: H0 + 3 * 3600 + 300})
        self.sichern(H0 + 3 * 3600 + 600)                                             # Lücken 01, 02
        self.assertEqual(self.index()["luecken_zahl"], 2)
        commits = len(self.gh.commits)
        self.importzweig({f"maerkte/{NH}/forever-{H0 + 120}.txt": gsf(NH, H0 + 120),            # Stunde 00 hat AHledger -> vorhanden
                          f"maerkte/{NH}/forever-{H0 + 3600 + 120}.txt": gsf(NH, H0 + 3600 + 120),
                          f"maerkte/{NH}/forever-{H0 + 2 * 3600 + 120}.txt": gsf(NH, H0 + 2 * 3600 + 120),
                          f"maerkte/{RA}/forever-{H0 + 120}.txt": gsf(RA, H0 + 120)})
        self.clock[0] = float(H0 + 10 * 3600)
        self.assertEqual(self.einspielen(), "fertig")
        self.assertEqual(self.staende(), [(H0 + 300, "ahledger"), (H0 + 3600 + 120, "nachgetragen-forever"),
                                          (H0 + 2 * 3600 + 120, "nachgetragen-forever"), (H0 + 3 * 3600 + 300, "ahledger")])
        self.assertEqual(self.index()["luecken_zahl"], 0)
        self.assertEqual(self.staende(RA), [(H0 + 120, "nachgetragen-forever")])
        self.assertEqual(len(self.gh.commits) - commits, 2 + 1)                       # Import-Zweig + je Markt EIN Commit
        log = "\n".join(self.out)
        self.assertIn(f"Nachtragen {NH}: Dateien 3; abgelegt 2, schon vorhanden 1, unvollständig 0; ausgefallene Stunden vorher 2, nachher 0.", log)
        self.assertIn(f"Nachtragen {NH}: ausgefallene Stunden {time.strftime('%Y-%m-%d', time.gmtime(H0))}: vorher 2, nachher 0.", log)
        self.assertIsNone(self.api.head(einspielen.IMPORT))
        d = self.api.blob_text(self.files()[vm.pfad(NH, H0 + 3600 + 120)])
        self.assertTrue(vm.ist_blizzard(d))
        self.assertEqual(vm.lies(d, NH)[1][2589][3], None)                            # Absatz leer

    def test_historie_stunde_wird_mit_blizzard_gefuellt(self):
        self.zentral({NH: H0 + 300})
        self.sichern(H0 + 600)
        idx = self.index()
        idx["staende"].append([H0 + 3600, 1, 10, verlauf.HISTORIE_VON])
        f = self.files()
        self.zweig(vm.ZWEIG, {p: self.api.blob_text(s) for p, s in f.items() if p != vm.index_pfad(NH)}
                   | {vm.index_pfad(NH): json.dumps(idx).encode()})
        self.importzweig({f"maerkte/{NH}/forever-{H0 + 3600 + 120}.txt": gsf(NH, H0 + 3600 + 120)})
        self.assertEqual(self.einspielen(), "fertig")
        self.assertIn((H0 + 3600 + 120, "nachgetragen-forever"), self.staende())

    def test_falsche_dateien_bleiben_stehen(self):
        self.importzweig({f"maerkte/{NH}/forever-{H0 + 120}.txt": gsf(RA, H0 + 120),           # Kopf anderer Markt
                          f"maerkte/{NH}/forever-{H0 + 3600}.txt": gsf(NH, H0 + 120),          # Zeit im Namen falsch
                          f"maerkte/forever.pvp.horde.eu/forever-{H0}.txt": gsf("forever.pvp.horde.eu", H0)})   # kein fester Markt
        self.assertEqual(self.einspielen(), "fehler")
        self.assertIsNotNone(self.api.head(einspielen.IMPORT))
        self.assertNotIn(vm.index_pfad(NH), self.files())
        self.assertIn("Fehler 3", self.out[-3])
        self.assertIn("forever.pvp.horde.eu/forever-" + str(H0) + ".txt – kein fester Markt, nicht abgelegt.", "\n".join(self.out))

    def test_nachtragen_nur_feste_maerkte(self):
        with self.assertRaises(ValueError):
            vm.VerlaufMaerkte(self.api).nachtragen("forever.pvp.horde.eu", [])


if __name__ == "__main__":
    unittest.main()
