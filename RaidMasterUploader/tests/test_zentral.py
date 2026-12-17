"""UP-FREMD-ZENTRAL (2.3.37): stündliche zentrale Tabelle aus GitHub Actions + Uploader holen nur noch als Reserve (Tabelle > 2 Std.).
Nachbau mit echter daten.GitHubAPI gegen das nachgebaute private Repo (FakeGitHub). Gegenprobe = Verhalten 2.3.36."""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
import zentral  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import AHledger, T0  # noqa: E402


class Zentral(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.clock = [float(T0)]
        self.net = AHledger(self.clock)
        self.out = []
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def lauf(self):
        return zentral.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, get=self.net, sleep=lambda s: None,
                           clock=lambda: self.clock[0], log=self.out.append)

    def uploader(self, name="PC", doh=None):
        adir = os.path.join(self.tmp, name)
        os.makedirs(adir, exist_ok=True)
        net = AHledger(self.clock)
        f = fremd.Fremd({"fremdpreise": True}, {}, lambda: None, [].append, "2.3.37", adir, None, get=net,
                        clock=lambda: self.clock[0], shared=fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), fremd.machine_id(name),
                                                                          sleep=lambda s: None))
        f.logs = []
        f.log = f.logs.append
        return f, net

    def kopf(self):
        c = self.gh.commits[self.gh.refs[fremd.SHARE_BRANCH]]
        return c, self.gh.trees[c["tree"]]

    def test_drei_laeufe_ohne_verlauf(self):
        for k in range(3):
            self.clock[0] = T0 + k * 3600 + 17 * 60
            self.assertEqual(self.lauf(), "ok")
            c, files = self.kopf()
            self.assertEqual(c["parents"], [])
            self.assertEqual(sorted(files), [fremd.SHARE_TABLE, fremd.SHARE_META])
        self.assertEqual(len(self.net.calls), 3)
        meta, _ = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "x").read()
        self.assertEqual(meta["von"], "zentral")
        ua = self.net.calls[0][1]["User-Agent"]
        self.assertEqual(ua, f"RaidMasterUploader/{zentral.uploader_version()} (AHSentinel)")
        self.assertEqual(self.net.calls[1][1].get("If-None-Match"), '"e1"')
        text = "\n".join(self.out)
        self.assertNotIn("2589:", text)                                    # nie Tabelleninhalt im Protokoll
        self.assertIn("Ergebnis ok", text)

    def test_zweimal_in_einer_stunde_nur_ein_abruf(self):
        self.assertEqual(self.lauf(), "ok")
        self.clock[0] += 1800                                               # verspäteter zweiter Lauf
        self.assertIn(self.lauf(), ("aktuell", "geteilt"))
        self.assertEqual(len(self.net.calls), 1)

    def test_304_und_429(self):
        self.lauf()
        self.clock[0] += 3600
        self.net.mode = "304"
        self.assertEqual(self.lauf(), "304")
        _c, files = self.kopf()
        self.assertEqual(len(files), 2)
        self.clock[0] += 3600
        self.net.mode = "429"
        self.assertEqual(self.lauf(), "429")
        self.clock[0] += 3600                                               # Retry-After 7200 gilt noch
        self.assertEqual(self.lauf(), "wartet")
        self.assertEqual(len(self.net.calls), 3)

    def test_ungueltige_antwort_nicht_geteilt(self):
        self.net.mode = "ok"
        orig = self.net.__call__
        self.net.__class__ = type("Kaputt", (AHledger,), {"__call__": lambda s, u, h: (s.calls.append((s.clock[0], h)) or
                                                                                      (200, {}, b"<html>Sperrseite</html>"))})
        self.assertEqual(self.lauf(), "verworfen")
        self.assertNotIn(fremd.SHARE_BRANCH, {k: v for k, v in self.gh.refs.items() if "holt" in str(v)})
        meta, tsha = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "x").read()
        self.assertIsNone(tsha)                                             # keine Tabelle geteilt

    def test_uploader_nimmt_zentrale_ohne_abruf(self):
        self.lauf()
        f, net = self.uploader()
        self.clock[0] += 60
        self.assertEqual(f.tick(), "geteilt")
        self.assertEqual(len(net.calls), 0)
        self.assertIn("Fremdpreise: zentrale Tabelle (Stand", f.logs[-1])
        self.assertIn(") übernommen", f.logs[-1])
        # zentral 1,5 Std. alt (Lauf ausgefallen): Uploader holt NICHT selbst (bis 2 Std.)
        self.clock[0] = T0 + 5400
        self.assertIn(f.tick(), ("aktuell", None))
        self.assertEqual(len(net.calls), 0)

    def test_gegenprobe_236_haette_geholt(self):
        self.lauf()
        f, net = self.uploader()
        orig = fremd.ZENTRAL_MAX
        fremd.ZENTRAL_MAX = fremd.INTERVALL                                 # wie 2.3.36: nur "< 1 Std." zählt
        try:
            self.clock[0] = T0 + 5400
            f.tick()
        finally:
            fremd.ZENTRAL_MAX = orig
        self.assertEqual(len(net.calls), 1)

    def test_zentral_drei_std_alt_reserve(self):
        self.lauf()                                                         # zentral um T0, danach fällt Actions aus
        rechner = [self.uploader(n) for n in ("PC", "Laptop", "Offizier")]
        for minute in range(0, 5 * 60):
            self.clock[0] = T0 + minute * 60
            for f, _n in rechner:
                f.tick()
        zeiten = sorted(t for _f, n in rechner for t, _h in n.calls)
        self.assertTrue(zeiten, "Reserve griff nicht")
        self.assertGreaterEqual(zeiten[0], T0 + fremd.ZENTRAL_MAX)          # erst ab 2 Std. Alter
        for a, b in zip(zeiten, zeiten[1:]):
            self.assertGreaterEqual(b - a, fremd.INTERVALL)                 # höchstens 1 Abruf/Std. für alle
        self.assertEqual(len(zeiten), 3)                                    # 2:00, 3:00, 4:00 (Std. 5 noch nicht)

    def test_zentral_nach_reserve_kein_doppelabruf(self):
        self.lauf()
        f, net = self.uploader()
        self.clock[0] = T0 + fremd.ZENTRAL_MAX + 10
        self.assertEqual(f.tick(), "ok")                                    # Reserve holt
        self.clock[0] += 600                                                # zentraler Lauf 10 Min. später
        self.assertIn(self.lauf(), ("aktuell", "geteilt", "wartet"))
        self.assertEqual(len(self.net.calls), 1)                            # zentral holte nicht nochmal

    # -- AHL-MAIL1 (Entscheid des Nutzers 16.12.2026 04:50): verworfene Lieferung = Warnung (grün), Ernstes rot -------------------------------------
    def kaputt(self, an=True):
        self.net.__class__ = type("Kaputt", (AHledger,), {"__call__": lambda s, u, h: (s.calls.append((s.clock[0], h)) or
                                                                                      (200, {}, b"GSPRICES1|forever|x\nkaputt\n"))}) if an else AHledger

    def haupt(self):
        if self.gh.refs["main"] == "0" * 40:                                # echter main-Stand, sonst scheitern Märkte/Eigen/Gehirn am Test-Ref
            api = daten.GitHubAPI(self.gh.repo, TOKEN)
            self.gh.refs["main"] = api.commit("Daten", api.make_tree({"LIESMICH.txt": api.blob(b"x")}))
        self.out.clear()
        return zentral.main(log=self.out.append, env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, get=self.net,
                            sleep=lambda s: None, clock=lambda: self.clock[0])

    def zeilen(self, art):
        return [z for z in self.out if z.startswith(f"::{art}::")]

    def test_verworfen_einmal_gruen_mit_warnung(self):
        self.assertEqual(self.haupt(), 0)                                   # gute Tabelle
        self.clock[0] += 3600
        self.kaputt()
        self.assertEqual(self.haupt(), 0)
        self.assertEqual(self.zeilen("error"), [])
        self.assertEqual(len(self.zeilen("warning")), 1)
        self.assertIn("verworfen (1× in Folge, rot ab 3×); letzte gute Tabelle 1.0 Std. alt", self.zeilen("warning")[0])
        meta, tsha = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "x").read()
        self.assertEqual((meta["verworfen_folge"], meta["verworfen_zuletzt"]), (1, int(self.clock[0])))
        self.assertIsNotNone(tsha)                                          # gute Tabelle bleibt geteilt
        self.assertNotIn("kaputt", "\n".join(self.out))                    # nie Inhalt im Protokoll

    def test_drei_in_folge_rot(self):
        self.haupt()
        self.kaputt()
        codes = []
        for _ in range(3):
            self.clock[0] += 3600
            codes.append(self.haupt())
        self.assertEqual(codes, [0, 0, 1])
        self.assertIn("::error::AHledger-Lieferung 3× in Folge verworfen – Preisquelle weg", self.out)
        self.assertEqual(self.zeilen("warning"), [])

    def test_gute_tabelle_setzt_zaehler_zurueck(self):
        self.haupt()
        for kaputt in (True, True, False, True, True):                     # dazwischen 304 = gute (unveränderte) Tabelle, Vermerk behält Felder
            self.clock[0] += 3600
            self.kaputt(kaputt)
            self.net.mode = "304"
            self.assertEqual(self.haupt(), 0)
            self.assertIn("Ergebnis verworfen" if kaputt else "Ergebnis 304", self.out[0])
        self.assertIn("verworfen (2× in Folge", self.zeilen("warning")[0])
        meta, _ = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "x").read()
        self.assertEqual(meta["verworfen_folge"], 2)

    def test_gute_tabelle_eines_uploaders_setzt_zurueck(self):
        self.haupt()
        self.kaputt()
        for _ in range(2):
            self.clock[0] += 3600
            self.haupt()
        sh = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "pc")      # Uploader holt 2 Std. später eine gute Tabelle (Reserve)
        meta, tsha = sh.read()
        sh.write(dict(meta, geholt=int(self.clock[0]) + 60), table_sha=tsha)   # 1 Min. nach dem letzten Verwerfen; Zähler-Felder bleiben stehen
        self.clock[0] += 3660
        self.assertEqual(self.haupt(), 0)
        self.assertIn("verworfen (1× in Folge", self.zeilen("warning")[0])

    def test_alte_tabelle_rot_auch_ohne_verwerfen(self):
        self.haupt()
        self.net.mode = "429"                                               # AHledger bremst lange: nichts Brauchbares
        codes = []
        for k in range(7):
            self.clock[0] += 3600
            codes.append(self.haupt())
        self.assertEqual(codes, [0, 0, 0, 0, 0, 1, 1])                      # AHL-STALL1: Daten (Stand T0 − 60 s) 6 Std. + 60 s alt -> rot
        self.assertEqual(self.zeilen("error")[0], "::error::letzte gute AHledger-Tabelle 7.0 Std. alt (Grenze 6 Std.)")

    def test_401_rot(self):
        self.net.__class__ = type("Gesperrt", (AHledger,), {"__call__": lambda s, u, h: (s.calls.append((s.clock[0], h)) or (401, {}, b""))})
        self.assertEqual(self.haupt(), 1)
        self.assertIn("::error::AHledger antwortet 401 (gesperrt?)", self.out)

    def test_push_scheitert_rot(self):
        orig = daten.GitHubAPI.make_tree
        daten.GitHubAPI.make_tree = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("push"))
        try:
            with self.assertRaises(RuntimeError):                           # Python endet mit 1 -> rot
                self.haupt()
        finally:
            daten.GitHubAPI.make_tree = orig

    def test_eigener_teilfehler_rot(self):
        self.assertEqual(zentral.ausgang("ok", {"gehirn": "fehler"})[0], 1)
        self.assertEqual(zentral.ausgang("ok", {"verlauf": ["ok", "fehler"]})[0], 1)
        self.assertEqual(zentral.ausgang("fehler", {})[0], 1)
        self.assertEqual(zentral.ausgang("ok", {"ahl": {"folge": 0, "alter_s": 6 * 3600}}), (0, []))   # genau 6 Std. noch grün

    def test_vorlage(self):
        yml = open(os.path.join(HERE, "zentral", "ahledger.yml"), encoding="utf-8").read()
        self.assertIn("workflow_dispatch", yml)
        self.assertIn('#   - cron: "17 * * * *"', yml)                         # Zeitplan erst nach Abnahme
        self.assertNotIn("upload-artifact", yml)
        self.assertIn("contents: read", yml)                                # Job-Repo wird nicht beschrieben (Weg B)
        self.assertIn("secrets.DATEN_TOKEN", yml)
        self.assertNotIn("secrets.GITHUB_TOKEN", yml)
        self.assertFalse(os.path.exists(os.path.join(HERE, "..", ".github", "workflows", "ahledger.yml")))   # nie im öffentlichen Repo aktiv


if __name__ == "__main__":
    unittest.main()
