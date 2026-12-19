"""ARCHIV-ZENTRAL1: Archiv stündlich auf dem Server aus dem Daten-Repo (zentral/archiv_zentral.py) – nur neue Stände, kein Commit ohne Änderung,
zwei Schreiber (Server + Uploader) ohne doppelte Zeilen, ohne Schlüssel grün, Wächter. Testdaten erfunden."""
from __future__ import annotations

import gzip
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import archiv  # noqa: E402
import archiv_zentral as az  # noqa: E402
import daten  # noqa: E402
import test_archiv as ta  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

DREPO, AREPO = "ich/goldsentinel-daten", "ich/goldsentinel-archiv"
K1, K2 = "konto-1234abcd", "konto-99998888"


class Weiche:
    """Zwei nachgebildete Repos hinter EINEM urlopen."""

    def __init__(self, *ghs):
        self.ghs = ghs

    def __call__(self, req, timeout=None, context=None):
        for g in self.ghs:
            if f"/repos/{g.repo}" in req.full_url:
                return g(req, timeout, context)
        raise AssertionError(req.full_url)


class Basis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dg, self.ag = FakeGitHub(DREPO), ta.GH(AREPO)
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = Weiche(self.dg, self.ag)
        self.dapi, self.aapi = daten.GitHubAPI(DREPO, TOKEN), daten.GitHubAPI(AREPO, TOKEN)
        self.ag.refs["main"] = self.aapi.commit("start", self.aapi.make_tree({"LIESMICH.md": self.aapi.blob(b"Archiv\n")}))
        self.daten_dateien: dict[str, bytes] = {}
        self.env = {"DATEN_REPO": DREPO, "DATEN_TOKEN": TOKEN, "ARCHIV_REPO": AREPO, "ARCHIV_TOKEN": TOKEN}
        self.logs: list[str] = []
        self.uhr = [1797850000.0]

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp)

    def hochladen(self, rechner: str, spiel: str, konto: str, text: str):
        self.daten_dateien[f"aktuell/{rechner}/{spiel}/{konto}/AHSentinel.lua.gz"] = gzip.compress(text.encode(), mtime=0)
        self.daten_dateien["stand.json"] = b"{}"
        self.dg.refs["main"] = self.dapi.commit("Daten", self.dapi.make_tree({p: self.dapi.blob(b) for p, b in self.daten_dateien.items()}))

    def lauf(self, **kw):
        kw.setdefault("clock", lambda: self.uhr[0])
        return az.run(self.env, self.logs.append, **kw)

    def archiv_dateien(self) -> dict[str, bytes]:
        return {p: self.ag.blobs[s] for p, s in self.ag.trees[self.ag.commits[self.ag.refs["main"]]["tree"]].items()}


class Server(Basis):
    def test_ohne_schluessel_gruen(self):
        self.assertEqual(az.run({"DATEN_REPO": DREPO, "DATEN_TOKEN": TOKEN}, self.logs.append), "aus")
        self.assertEqual(az.main(log=self.logs.append, env={}), 0)
        self.assertIn("Archiv aus", self.logs[0])

    def test_erster_lauf_ohne_namen_stand_als_kuerzel(self):
        self.hochladen("RECHNER-EINS", "forever", K1, ta.ahs(ta.LEDGER, ta.BOOKS, ta.DELOG))
        self.hochladen("RECHNER-ZWEI", "anniversary", K2, ta.ahs([ta.LEDGER[1]]))
        self.assertEqual(self.lauf(), "geschrieben")
        f = self.archiv_dateien()
        self.assertIn(f"forever/{K1}/ledger/2026-12/2026-12-21.csv.gz", f)
        self.assertIn(f"anniversary/{K2}/ledger/2026-12/2026-12-21.csv.gz", f)
        alles = "\n".join((gzip.decompress(v) if p.endswith(".gz") else v).decode() for p, v in f.items())
        for wort in ("RECHNER", "Bob", "Realm", "Leinenstoff"):
            self.assertNotIn(wort, alles)
        st = json.loads(f[az.STAND])
        self.assertEqual(set(st["dateien"]), {az.kuerzel(p) for p in self.daten_dateien if p.endswith(".lua.gz")})
        self.assertNotIn("offen_seit", st)

    def test_ohne_aenderung_kein_commit_nur_neue_staende_gelesen(self):
        self.hochladen("R1", "forever", K1, ta.ahs(ta.LEDGER))
        self.hochladen("R2", "forever", K2, ta.ahs(ta.LEDGER))
        self.lauf()
        kopf = self.ag.refs["main"]
        self.assertEqual(self.lauf(), "aktuell")
        self.assertEqual(self.ag.refs["main"], kopf)                                  # kein Commit ohne Änderung
        self.hochladen("R2", "forever", K2, ta.ahs(ta.LEDGER + [dict(ta.LEDGER[0], t=ta.T + 3600)]))
        vorher = len(self.dg.calls)
        self.assertEqual(self.lauf(), "geschrieben")
        blobs = [c for c in self.dg.calls[vorher:] if c[0] == "GET" and "/git/blobs/" in c[1]]
        self.assertEqual(len(blobs), 1)                                                # nur die geänderte Datei aus dem Daten-Repo gelesen

    def test_nur_anderer_inhalt_der_datei_nur_stand(self):
        self.hochladen("R1", "forever", K1, ta.ahs(ta.LEDGER))
        self.lauf()
        self.hochladen("R1", "forever", K1, ta.ahs(ta.LEDGER).replace("Klammer", "Klammer!"))   # marketData o. ä. geändert, Buchungen gleich
        self.assertEqual(self.lauf(), "geschrieben")
        c = self.ag.commits[self.ag.refs["main"]]
        self.assertEqual(c["message"], "Archiv: 0 Tagesdatei(en) + Stand")

    def test_nicht_privat(self):
        self.ag.private = False
        self.hochladen("R1", "forever", K1, ta.ahs(ta.LEDGER))
        kopf = self.ag.refs["main"]
        self.assertEqual(self.lauf(), "fehler")
        self.assertEqual(self.ag.refs["main"], kopf)

    def test_zeitlimit_rest_und_waechter(self):
        for i in range(3):
            self.hochladen(f"R{i}", "forever", f"konto-0000000{i}", ta.ahs(ta.LEDGER))
        z = [0]

        def uhr():                                                                    # Start 0, erste Datei bei 0, danach über dem Zeitlimit
            z[0] += 1
            return 0.0 if z[0] <= 2 else float(az.ZEITLIMIT_S)
        self.assertEqual(self.lauf(uhr=uhr), "geschrieben")
        st = json.loads(self.archiv_dateien()[az.STAND])
        self.assertEqual((len(st["dateien"]), st["offen_seit"]), (1, int(self.uhr[0])))
        self.uhr[0] += az.HINTER_S
        z[0] = 0
        self.assertEqual(self.lauf(uhr=uhr), "hinterher")
        self.assertTrue(any(z_.startswith("::error::Archiv liegt über 3 Std.") for z_ in self.logs))
        self.assertEqual(self.lauf(), "geschrieben")                                  # Rest geholt -> offen_seit fällt weg
        self.assertNotIn("offen_seit", json.loads(self.archiv_dateien()[az.STAND]))

    def test_nichts_geschafft_zweimal_kein_leerer_commit(self):
        self.hochladen("R1", "forever", K1, ta.ahs(ta.LEDGER))
        def uhr():
            return float(az.ZEITLIMIT_S) if uhr.n else (setattr(uhr, "n", 1) or 0.0)
        uhr.n = 0
        self.lauf(uhr=uhr)                                                            # Stand: offen_seit gesetzt, nichts gelesen
        kopf = self.ag.refs["main"]
        uhr.n = 0
        self.lauf(uhr=uhr)                                                            # gleicher Stand -> kein Commit
        self.assertEqual(self.ag.refs["main"], kopf)

    def test_schluessel_oder_repo_fehlt_gruen(self):
        for weg in ("ARCHIV_REPO", "ARCHIV_TOKEN"):
            env = dict(self.env)
            env[weg] = ""
            self.assertEqual(az.run(env, self.logs.append), "aus", weg)

    def test_main_fehler_rot(self):
        self.assertEqual(az.main(log=self.logs.append, env=dict(self.env, DATEN_TOKEN="")), 1)


class ZweiSchreiber(Basis):
    def tagesdateien(self):
        return {p: v for p, v in self.archiv_dateien().items() if p.endswith(".csv.gz")}

    def test_uploader_dann_server_keine_doppelten(self):
        text = ta.ahs(ta.LEDGER, ta.BOOKS, ta.DELOG)
        p = os.path.join(self.tmp, "a.lua")
        open(p, "w", encoding="utf-8").write(text)
        archiv.archivieren(self.aapi, [("forever", K1, p)], self.logs.append)        # Uploader 2.3.47
        vorher = self.tagesdateien()
        self.hochladen("R1", "forever", K1, text)
        self.lauf()
        self.assertEqual(self.tagesdateien(), vorher)                                 # gleiche Bytes, keine doppelte Zeile
        self.assertEqual(self.ag.commits[self.ag.refs["main"]]["message"], "Archiv: 0 Tagesdatei(en) + Stand")

    def test_server_dann_uploader_kein_commit(self):
        text = ta.ahs(ta.LEDGER, ta.BOOKS, ta.DELOG)
        self.hochladen("R1", "forever", K1, text)
        self.lauf()
        kopf = self.ag.refs["main"]
        p = os.path.join(self.tmp, "a.lua")
        open(p, "w", encoding="utf-8").write(text)
        e = archiv.archivieren(self.aapi, [("forever", K1, p)], self.logs.append)
        self.assertEqual((e["dateien_neu"], self.ag.refs["main"]), (0, kopf))       # kein leerer Commit

    def test_gleichzeitig_beide_einträge(self):
        self.hochladen("R1", "forever", K1, ta.ahs([ta.LEDGER[0]]))
        p = os.path.join(self.tmp, "b.lua")
        open(p, "w", encoding="utf-8").write(ta.ahs([ta.LEDGER[1]]))
        self.ag.vor_patch = lambda: archiv.archivieren(daten.GitHubAPI(AREPO, TOKEN), [("forever", K1, p)], lambda *_: None)
        self.assertEqual(self.lauf(), "geschrieben")
        led = gzip.decompress(self.archiv_dateien()[f"forever/{K1}/ledger/2026-12/2026-12-21.csv.gz"]).decode().strip().split("\n")
        self.assertEqual(len(led), 3)


class Vorlage(unittest.TestCase):
    def test_workflow(self):
        y = open(os.path.join(HERE, "zentral", "archiv.yml"), encoding="utf-8").read()
        for s in ("timeout-minutes: 10", "group: archiv", "secrets.ARCHIV_TOKEN", "vars.ARCHIV_REPO", "RUNNER_LANG", "archiv_zentral.py",
                  "sparse-checkout: RaidMasterUploader"):
            self.assertIn(s, y)
        self.assertNotIn("schedule:", y)                                              # angestossen von ahledger.yml


if __name__ == "__main__":
    unittest.main()
