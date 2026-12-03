"""UP-FREMD-TEIL (2.3.35, Entscheide des Nutzers 03.12. 15:20 und 15:38): AHledger-Tabelle unter ALLEN Uploadern der Gilde teilen.

Nachbau: ein privates Daten-Repo (FakeGitHub aus test_daten, echte daten.GitHubAPI), drei Rechner mit je eigenem AHledger-Zugang (zählt
die Abrufe), gemeinsame Uhr. Belegt: höchstens 1 Abruf je Stunde für alle, Übernahme ohne Abruf, Holer offline -> nächster holt,
gleichzeitig -> höchstens 1 Abruf, kein Verlauf (Zweig = 1 Commit ohne Vorgänger, 1 Tabelle), alte Uploader holen weiter selbst.
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest
import urllib.error

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

T0 = 1796600000


def table(stand, n=3):
    rows = [f"{2589 + i}:30:28:22760:29:31:20:40:306560" for i in range(n)]
    return ("\n".join([f"AHL1|forever/pvp/horde/eu|{stand}|{n}"] + rows) + "\n").encode()


class AHledger:
    """Zählt jeden Abruf (mit HTTP-Antwort oder ohne)."""

    def __init__(self, clock):
        self.clock, self.calls, self.mode = clock, [], "ok"

    def __call__(self, url, headers):
        self.calls.append((self.clock[0], dict(headers)))
        if self.mode == "reset":
            raise urllib.error.URLError(ConnectionResetError(10054, "reset"))
        if self.mode == "429":
            return 429, {"Retry-After": "7200"}, b""
        if headers.get("If-None-Match") == '"e1"' and self.mode == "304":
            return 304, {}, b""
        return 200, {"ETag": '"e1"'}, table(int(self.clock[0]) - 60)


class Teilen(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40                  # Repo nicht leer
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.tmp = tempfile.mkdtemp()
        self.clock = [float(T0)]
        self.rechner = {}
        for name in ("PC", "Laptop", "Offizier"):
            adir = os.path.join(self.tmp, name, "AddOns")
            os.makedirs(adir)
            net = AHledger(self.clock)
            st = {}
            sh = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), fremd.machine_id(name), sleep=lambda s: None)
            f = fremd.Fremd({"fremdpreise": True}, st, lambda: None, [].append, "2.3.35", adir, None, get=net,
                            clock=lambda: self.clock[0], shared=sh)
            f.logs = []
            f.log = f.logs.append
            self.rechner[name] = (f, net, st, adir)

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def abrufe(self):
        return sum(len(n.calls) for _f, n, _s, _a in self.rechner.values())

    def runde(self, step=61):
        """Alle Rechner ticken nacheinander; dann Uhr weiter."""
        out = {k: f.tick() for k, (f, _n, _s, _a) in self.rechner.items()}
        self.clock[0] += step
        return out

    def lua(self, name):
        with open(os.path.join(self.rechner[name][3], fremd.ADDON, fremd.LUA), encoding="utf-8") as f:
            return f.read()

    def kein_verlauf(self):
        """Zweig "ahledger" = genau 1 Commit ohne Vorgänger mit genau 1 Tabelle + Vermerk."""
        head = self.gh.refs[fremd.SHARE_BRANCH]
        c = self.gh.commits[head]
        self.assertEqual(c["parents"], [])
        self.assertEqual(sorted(self.gh.trees[c["tree"]]), [fremd.SHARE_TABLE, fremd.SHARE_META])
        self.assertNotIn(fremd.SHARE_BRANCH, ("main", "sicherung"))

    def test_einer_holt_andere_uebernehmen(self):
        r = self.runde()
        self.assertEqual(r, {"PC": "ok", "Laptop": "geteilt", "Offizier": "geteilt"})
        self.assertEqual(self.abrufe(), 1)
        for name in ("PC", "Laptop", "Offizier"):
            self.assertIn("[2589] = { 28, 30, 22760, 30656", self.lua(name))
        lap = self.rechner["Laptop"][0]
        line = [x for x in lap.logs if x.startswith("Fremdpreise:")][-1]
        self.assertIn(f"geteilt von Rechner {fremd.machine_id('PC')}", line)
        self.assertNotIn("PC", line.replace(fremd.machine_id("PC"), ""))   # kein Rechnername
        self.assertIn("selbst geholt", [x for x in self.rechner["PC"][0].logs if x.startswith("Fremdpreise:")][-1])
        self.kein_verlauf()

    def test_drei_stunden_je_stunde_ein_abruf(self):
        heads = set()
        for _ in range(3 * 60):                          # 3 Std. in Minutenschritten
            self.runde(step=60)
            heads.add(self.gh.refs.get(fremd.SHARE_BRANCH))
            self.kein_verlauf() if self.gh.refs.get(fremd.SHARE_BRANCH) else None
        zeiten = sorted(t for _f, n, _s, _a in self.rechner.values() for t, _h in n.calls)
        self.assertEqual(len(zeiten), 3, zeiten)                            # 3 Std. -> 3 Abrufe für alle zusammen
        for a, b in zip(zeiten, zeiten[1:]):
            self.assertGreaterEqual(b - a, fremd.INTERVALL)                 # nie 2 innerhalb einer Stunde
        self.kein_verlauf()
        # Gegenprobe ohne Teilen (alter Weg): jeder Rechner holt selbst -> 3 Abrufe je Stunde
        for f, _n, _s, _a in self.rechner.values():
            f.shared = None

    def test_ohne_teilen_holt_jeder(self):
        for f, _n, _s, _a in self.rechner.values():
            f.shared = None                              # wie Uploader bis 2.3.34 bzw. ohne Daten-Repo
        self.runde()
        self.assertEqual(self.abrufe(), 3)               # Gegenprobe: ohne Teilen 3 Abrufe in derselben Minute
        self.assertNotIn(fremd.SHARE_BRANCH, self.gh.refs)

    def test_holer_offline_naechster_holt(self):
        self.rechner["PC"][1].mode = "reset"             # PC: AHledger setzt zurück (keine HTTP-Antwort)
        r = self.runde()
        self.assertEqual(r["PC"], "netz")
        self.assertEqual(r["Laptop"], "ok")              # Vermerk freigegeben -> der nächste holt in derselben Runde
        self.assertEqual(r["Offizier"], "geteilt")
        self.assertEqual(len(self.rechner["Laptop"][1].calls), 1)
        self.assertEqual(self.abrufe(), 2)               # 1 ohne Antwort (zählt nicht) + 1 mit Antwort
        self.assertFalse(os.path.exists(os.path.join(self.rechner["PC"][3], fremd.ADDON, fremd.LUA)))
        self.clock[0] += 120
        self.assertIsNone(self.rechner["PC"][0].tick())                     # vor dem Nachsehen (5 Min.) nichts
        self.clock[0] = T0 + fremd.SHARE_RECHECK + 1
        self.assertEqual(self.rechner["PC"][0].tick(), "geteilt")          # PC übernimmt die Tabelle des Laptops
        self.assertIn("[2589] = { 28, 30, 22760, 30656", self.lua("PC"))
        self.assertEqual(len(self.rechner["PC"][1].calls), 1)              # ohne zweiten eigenen Abruf

    def test_gesperrtes_netz_keine_haeufung(self):
        """Alle Rechner im gesperrten Netz (10054): je Rechner höchstens 1 Versuch je Stunde, keine Häufung."""
        for _f, n, _s, _a in self.rechner.values():
            n.mode = "reset"
        for _ in range(120):                                                # 2 Std. in Minutenschritten
            self.runde(step=60)
        for name, (_f, n, _s, _a) in self.rechner.items():
            zeiten = [t for t, _h in n.calls]
            self.assertLessEqual(len(zeiten), 2, (name, zeiten))
            for a, b in zip(zeiten, zeiten[1:]):
                self.assertGreaterEqual(b - a, fremd.INTERVALL, name)

    def test_http_antwort_zaehlt_fuer_alle(self):
        self.rechner["PC"][1].mode = "429"
        r = self.runde()
        self.assertEqual(r, {"PC": "429", "Laptop": "wartet", "Offizier": "wartet"})
        self.assertEqual(self.abrufe(), 1)
        for _ in range(100):                             # 100 Min.: Retry-After 2 Std. gilt für alle
            self.runde(step=60)
        self.assertEqual(self.abrufe(), 1)

    def test_gleichzeitig_hoechstens_ein_abruf(self):
        pc, lap = self.rechner["PC"][0], self.rechner["Laptop"][0]
        results = []

        def lap_mitten_drin(_s):                         # während PC nach seinem Vermerk wartet, tickt der Laptop
            results.append(lap.tick())
        pc.shared.sleep = lap_mitten_drin
        self.assertEqual(pc.tick(), "ok")
        self.assertEqual(results, ["wartet"])            # sieht "holt gerade" -> holt nicht
        self.assertEqual(self.abrufe(), 1)

    def test_vermerk_ueberschrieben_holt_nicht(self):
        pc, lap = self.rechner["PC"][0], self.rechner["Laptop"][0]

        def lap_schreibt_zuerst(_s):                     # beide vermerken fast gleichzeitig; der Laptop schreibt zuletzt
            meta, tsha = lap.shared.read()
            lap.shared.write(dict(meta, holt=lap.shared.me, seit=int(self.clock[0])), table_sha=tsha)
        pc.shared.sleep = lap_schreibt_zuerst
        self.assertEqual(pc.tick(), "wartet")            # PC sieht beim Nachlesen fremden Vermerk -> holt nicht
        self.assertEqual(self.abrufe(), 0)

    def test_sperre_mit_zeitlimit(self):
        pc, lap = self.rechner["PC"][0], self.rechner["Laptop"][0]
        meta, tsha = pc.shared.read()
        pc.shared.write(dict(meta, holt=pc.shared.me, seit=int(self.clock[0])), table_sha=tsha)   # PC vermerkt und fällt aus
        self.assertEqual(lap.tick(), "wartet")
        self.clock[0] += fremd.SHARE_LOCK + 200                              # Sperre abgelaufen (+ Versatz)
        self.assertEqual(lap.tick(), "ok")
        self.assertEqual(self.abrufe(), 1)

    def test_304_haelt_geteilte_tabelle_frisch(self):
        self.runde()
        self.clock[0] = T0 + fremd.INTERVALL + 200
        for _f, n, _s, _a in self.rechner.values():
            n.mode = "304"
        r = self.runde()
        self.assertEqual(sorted(r.values()).count("304"), 1)
        self.assertEqual(self.abrufe(), 2)
        meta, _t = self.rechner["PC"][0].shared.read()
        self.assertGreaterEqual(meta["geholt"], T0 + fremd.INTERVALL)
        self.kein_verlauf()

    def test_kaputte_geteilte_tabelle(self):
        sh = self.rechner["PC"][0].shared
        sh.write({"format": 1, "markt": fremd.MARKT, "geholt": T0, "von": "beef"}, table=b"AHL1|forever/pvp/horde/eu|1|5\nkaputt\n")
        self.assertEqual(self.rechner["Laptop"][0].tick(), "verworfen")
        self.assertEqual(self.abrufe(), 0)

    def test_daten_repo_weg_holt_selbst(self):
        self.gh.fail = urllib.error.URLError(OSError("weg"))
        self.assertEqual(self.rechner["PC"][0].tick(), "ok")                # wie bisher selbst geholt
        self.gh.fail = None
        self.assertEqual(self.abrufe(), 1)

    def test_nie_im_oeffentlichen_repo(self):
        src = open(os.path.join(HERE, "uploader.py"), encoding="utf-8").read()
        self.assertIn("fremd.Shared(deliverer.api,", src)                   # nur über das private Daten-Repo (daten_config.json)
        self.assertTrue(self.gh.private)


if __name__ == "__main__":
    unittest.main()
