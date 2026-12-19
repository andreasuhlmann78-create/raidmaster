"""MARKT-ALLIANZ1: die vier EU-Allianz-Märkte (maerkte.FEST) immer holen, ihr Verlauf getrennt im Zweig "verlauf-maerkte" (zentral/verlauf_maerkte.py).
Gegenproben je Regel: Kennungs-Filter, Markt nie vermischt, Kopf-Kennung = Markt."""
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
import fremd  # noqa: E402
import maerkte  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte as vm  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402
from test_maerkte import Netz, tabelle  # noqa: E402

PVP, NORMAL, RP, RPPVP = ("forever.pvp.alliance.eu", "forever.normal.alliance.eu", "forever.rp.alliance.eu", "forever.rppvp.alliance.eu")
FREMD = "forever.normal.horde.us"


class Grundlagen(unittest.TestCase):
    def test_fest_genau_die_vier_eu_allianz_maerkte(self):
        self.assertEqual(maerkte.ALLIANZ, (PVP, NORMAL, RP, RPPVP))                 # Entscheid Nutzer 23:42
        self.assertEqual(maerkte.FEST[:4], maerkte.ALLIANZ)                          # Allianz zuerst (MARKT-HORDE-EU1: Horde EU danach)
        for k in maerkte.ALLIANZ:
            self.assertRegex(k, maerkte.KENNUNG)
            self.assertTrue(k.endswith(".alliance.eu"))
        self.assertNotIn(fremd.MARKT, maerkte.FEST)                                  # Horde nie in der Allianz-Liste

    def test_lies_prueft_kopf_kennung(self):
        items = fremd.parse_table(tabelle(fremd.MARKT, T0).replace(fremd.MARKT.replace(".", "/").encode(), fremd.KOPF_MARKT.encode()), T0)[1]
        d = verlauf.stunden_datei(T0, items, vm.VON + PVP)
        self.assertEqual(vm.lies(d, PVP)[0], T0)
        with self.assertRaises(ValueError):
            vm.lies(d, RP)                                                           # Datei eines anderen Markts
        with self.assertRaises(ValueError):
            vm.lies(verlauf.stunden_datei(T0, items, "zentral"), PVP)                # Horde-Datei (von=zentral) nie als Allianz lesbar

    def test_pfade_je_markt_getrennt(self):
        self.assertEqual(vm.pfad(PVP, T0 - T0 % 3600), f"{PVP}/stunden/" + time.strftime("%Y-%m-%d/%H00", time.gmtime(T0)) + ".csv.gz")
        self.assertNotEqual(vm.pfad(PVP, T0), vm.pfad(RP, T0))
        self.assertFalse(vm.pfad(PVP, T0).startswith(verlauf.STUNDEN))               # nie im Pfad des Horde-Verlaufs
        self.assertNotEqual(vm.ZWEIG, verlauf.BRANCH)


class Basis(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.clock = [float(T0)]
        self.net = Netz(self.clock)
        self.logs: list[str] = []
        self.stand({})

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def stand(self, doc):
        tree = self.api.make_tree({"stand.json": self.api.blob(json.dumps(doc).encode())})
        self.gh.refs["main"] = self.api.commit("Daten", tree)

    def lauf(self):
        return maerkte.Maerkte(self.api, self.net, "2.3.43", sleep=lambda s: None, clock=lambda: self.clock[0], log=self.logs.append).lauf()

    def sichern(self):
        return vm.VerlaufMaerkte(self.api, log=self.logs.append, clock=lambda: self.clock[0]).sichern()

    def files(self, zweig):
        return {p: self.gh.blobs[s] for p, s in self.gh.trees[self.gh.commits[self.gh.refs[zweig]]["tree"]].items()}


class Holen(Basis):
    def test_fest_ohne_gemeldete_figur_geholt(self):
        self.assertEqual(self.lauf(), "geholt")
        self.assertEqual([c[0] for c in self.net.calls], list(maerkte.FEST))
        self.assertEqual({p for p in self.files(maerkte.ZWEIG) if p != maerkte.META}, {f"{k}.txt" for k in maerkte.FEST})

    def test_fest_zuerst_dann_gemeldete(self):
        self.stand({"a": {"maerkte": [FREMD, RP, fremd.MARKT]}})
        self.lauf()
        self.assertEqual([c[0] for c in self.net.calls], list(maerkte.FEST) + [FREMD])  # RP nicht doppelt, unser Markt nie

    def test_fest_wird_nie_vergessen(self):
        self.stand({"a": {"maerkte": [FREMD]}})
        self.lauf()
        self.stand({})
        self.clock[0] += maerkte.VERGESSEN + 3600
        self.lauf()
        meta = json.loads(self.files(maerkte.ZWEIG)[maerkte.META])
        self.assertEqual(set(meta["maerkte"]), set(maerkte.FEST))                    # FREMD entfernt, die vier bleiben
        self.assertIn(f"{FREMD} seit 7 Tagen nicht mehr gemeldet", "\n".join(self.logs))


class Verlauf(Basis):
    def test_je_markt_eigener_ordner_kopf_kennung(self):
        self.lauf()
        self.assertEqual(self.sichern(), "gesichert")
        f = self.files(vm.ZWEIG)
        for k in maerkte.FEST:
            p = vm.pfad(k, T0 - 600)
            self.assertIn(p, f)
            self.assertEqual(vm.lies(f[p], k)[0], T0 - 600)
            self.assertIn(f"von={vm.VON}{k}", gzip.decompress(f[p]).split(b"\n")[0].decode())
            idx = json.loads(f[vm.index_pfad(k)])
            self.assertEqual((idx["markt"], [s[:2] for s in idx["staende"]]), (k, [[T0 - 600, 3]]))
            self.assertEqual(sum(idx["bytes_tag"].values()), len(f[p]))
        self.assertTrue(all(p.split("/", 1)[0] in maerkte.FEST for p in f))       # nichts ausserhalb der vier Ordner
        self.assertNotIn(verlauf.BRANCH, self.gh.refs)                                # Horde-Verlauf unberührt

    def test_gleicher_stand_nichts_neu(self):
        self.lauf()
        self.sichern()
        kopf = self.gh.refs[vm.ZWEIG]
        self.assertEqual(self.sichern(), "vorhanden")
        self.assertEqual(self.gh.refs[vm.ZWEIG], kopf)

    def test_gemeldeter_markt_ohne_verlauf(self):
        self.stand({"a": {"maerkte": [FREMD]}})
        self.lauf()
        self.sichern()
        self.assertFalse(any(p.startswith(FREMD) for p in self.files(vm.ZWEIG)))    # nur FEST bekommt Verlauf

    def test_falsche_kopf_kennung_verworfen(self):
        self.net.antwort[PVP] = (200, {}, tabelle(RP, T0 - 600))                   # AHledger liefert unter PVP eine RP-Tabelle
        self.lauf()
        self.assertNotIn(f"{PVP}.txt", self.files(maerkte.ZWEIG))                    # schon maerkte.py verwirft
        # auch wenn eine falsche Tabelle im Zweig läge: verlauf_maerkte prüft selbst
        files = self.gh.trees[self.gh.commits[self.gh.refs[maerkte.ZWEIG]]["tree"]]
        files = dict(files)
        files[f"{PVP}.txt"] = self.api.blob(tabelle(RP, T0 - 600))
        self.gh.refs[maerkte.ZWEIG] = self.api.commit("x", self.api.make_tree(files))
        self.sichern()
        self.assertFalse(any(p.startswith(PVP + "/stunden/") for p in self.files(vm.ZWEIG)))
        self.assertIn(f"{PVP}: Tabelle verworfen (anderer Markt", "\n".join(self.logs))

    def test_index_eines_anderen_markts_wird_nicht_benutzt(self):
        self.lauf()
        self.sichern()
        files = dict(self.gh.trees[self.gh.commits[self.gh.refs[vm.ZWEIG]]["tree"]])
        files[vm.index_pfad(PVP)] = files[vm.index_pfad(RP)]                       # vertauschter Index
        self.gh.refs[vm.ZWEIG] = self.api.commit("x", self.api.make_tree(files))
        self.clock[0] += fremd.INTERVALL + 1
        self.net.antwort[PVP] = (200, {}, tabelle(PVP, int(self.clock[0]) - 600))
        self.lauf()
        with self.assertRaises(ValueError):
            self.sichern()

    def test_luecken_und_verdichten_nur_im_eigenen_ordner(self):
        for h in range(3):                                                           # Stunden 0, 1, (2 fehlt), 3 -> 1 Lücke
            if h == 2:
                self.clock[0] += 3600
                continue
            for k in maerkte.FEST:
                self.net.antwort[k] = (200, {}, tabelle(k, int(self.clock[0]) - 600))
            self.lauf()
            self.sichern()
            self.clock[0] += 3600
        for k in maerkte.FEST:
            self.net.antwort[k] = (200, {}, tabelle(k, int(self.clock[0]) - 600))
        self.lauf()
        self.sichern()
        idx = json.loads(self.files(vm.ZWEIG)[vm.index_pfad(PVP)])
        self.assertEqual((len(idx["staende"]), idx["luecken_zahl"]), (3, 1))
        alt = set(self.files(vm.ZWEIG))
        self.clock[0] += (verlauf.STUNDEN_TAGE + 2) * 86400                         # nur PVP bekommt einen neuen Stand
        for k in maerkte.FEST:
            self.net.antwort[k] = (200, {}, tabelle(k, T0 - 600) if k != PVP else tabelle(k, int(self.clock[0]) - 600))
        self.lauf()
        self.sichern()
        f = self.files(vm.ZWEIG)
        self.assertTrue(any(p.startswith(f"{PVP}/tage/") for p in f))
        self.assertFalse(any(p.startswith(f"{PVP}/stunden/") and p in alt for p in f))   # alte PVP-Stunden verdichtet
        for k in (NORMAL, RP, RPPVP):                                                # andere Märkte unberührt
            self.assertEqual({p for p in f if p.startswith(k)}, {p for p in alt if p.startswith(k)})


class ImZentralLauf(Basis):
    def get(self, url, headers):
        k = url.rsplit("/", 1)[1]
        self.urls.append(k)
        return 200, {"ETag": f'"{k}"'}, tabelle(k, T0 - 600, n=4 if k == fremd.MARKT else 3)

    def run_zentral(self):
        import zentral
        self.urls: list[str] = []
        info: dict = {}
        r = zentral.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, get=self.get, sleep=lambda s: None,
                        clock=lambda: float(T0), log=self.logs.append, info=info)
        return r, info

    def test_horde_und_allianz_getrennt(self):
        r, info = self.run_zentral()
        self.assertEqual((r, info["verlauf_maerkte"]), ("ok", ["keine", "gesichert"]))
        self.assertEqual(self.urls, [fremd.MARKT] + list(maerkte.FEST))
        hv = self.files(verlauf.BRANCH)
        self.assertTrue(all(not p.startswith(tuple(maerkte.FEST)) for p in hv))     # Allianz nie im Horde-Verlauf
        stunden = [p for p in hv if p.startswith(verlauf.STUNDEN) and p.endswith(".csv.gz")]
        self.assertEqual(len(verlauf.lies_stunde(hv[stunden[0]])[1]), 4)             # Horde-Stand (4 Items) unverändert
        av = self.files(vm.ZWEIG)
        self.assertTrue(all(p.split("/", 1)[0] in maerkte.FEST for p in av))         # Horde nie im Allianz-Verlauf
        self.assertEqual(len([p for p in av if "/stunden/" in p]), len(maerkte.FEST))

    def test_vorher_sichern_rettet_stand_aus_letztem_lauf(self):
        self.lauf()                                                                  # Stand A im Zweig "maerkte", Sichern damals ausgefallen
        orig = maerkte.Maerkte.lauf
        maerkte.Maerkte.lauf = lambda self: "aktuell"                                # dieser Lauf holt nichts Neues
        try:
            r, info = self.run_zentral()
        finally:
            maerkte.Maerkte.lauf = orig
        self.assertEqual(info["verlauf_maerkte"], ["gesichert", "vorhanden"])        # VOR dem Abruf gesichert

    def test_fehler_stoppt_nichts(self):
        orig = vm.VerlaufMaerkte.sichern
        vm.VerlaufMaerkte.sichern = lambda self: (_ for _ in ()).throw(RuntimeError("kaputt"))
        try:
            r, info = self.run_zentral()
        finally:
            vm.VerlaufMaerkte.sichern = orig
        self.assertEqual((r, info["verlauf_maerkte"], info["maerkte"]), ("ok", ["fehler", "fehler"], "geholt"))
        self.assertIn("gehirn", info)
        self.assertIn("Verlauf Märkte: Fehler (RuntimeError: kaputt)", "\n".join(self.logs))


if __name__ == "__main__":
    unittest.main()
