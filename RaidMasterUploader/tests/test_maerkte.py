"""MARKT-ALLE S2c: Zentral holt die weiteren gemeldeten Forever-Märkte je Markt (zentral/maerkte.py) – Zweig "maerkte", ≤ 1 Abruf/Std./Markt."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
import maerkte  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402

RP = "forever.rp.alliance.eu"
NO = "forever.normal.horde.us"


def tabelle(markt: str, stand: int, n: int = 3) -> bytes:
    rows = "".join(f"{i}:{100 + i}:{90 + i}:5:3:95:99:80:120\n" for i in range(1, n + 1))
    return f"AHL1|{markt.replace('.', '/')}|{stand}|{n}\n{rows}".encode("ascii")


class Netz:
    """AHledger-Nachbau: je Markt eine Antwort (Status, Kopf, Inhalt) oder eine Ausnahme; zählt Abrufe mit Zeit und Kopf."""

    def __init__(self, clock):
        self.clock, self.calls, self.antwort = clock, [], {}

    def __call__(self, url, headers):
        k = url.rsplit("/", 1)[1]
        self.calls.append((k, self.clock[0], dict(headers)))
        a = self.antwort.get(k) or (200, {"ETag": f'"{k}-1"'}, tabelle(k, int(self.clock[0]) - 600))
        if isinstance(a, BaseException):
            raise a
        if a[0] == 200 and a[1].get("ETag") and headers.get("If-None-Match") == a[1]["ETag"]:
            return 304, {}, b""
        return a


class Grundlagen(unittest.TestCase):
    def test_gemeldet_nur_forever_kennungen_ohne_unseren_markt(self):
        doc = {"a1b2": {"maerkte": [RP, fremd.MARKT, "forever.?.horde.eu", "era.pvp.horde.eu.realm", "Forever.rp.alliance.eu"]},
               "c3d4": {"maerkte": [NO, RP, "forever.rp.alliance.eu/../x", 5]}, "e5f6": {"maerkte": "kein"}, "x": 3}
        self.assertEqual(maerkte.gemeldet(doc), [NO, RP])
        self.assertEqual(maerkte.gemeldet({}), [])

    def test_pruefen_kopf_des_markts(self):
        stand, items = maerkte.pruefen(tabelle(RP, T0), RP, T0)
        self.assertEqual((stand, len(items), items[1][0]), (T0, 3, 101))
        with self.assertRaises(ValueError) as cm:
            maerkte.pruefen(tabelle(NO, T0), RP, T0)
        self.assertIn("anderer Markt", str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            maerkte.pruefen(f"AHL1|{RP.replace('.', '/')}|{T0}|0\n".encode(), RP, T0)
        self.assertEqual(str(cm.exception), "leere Tabelle")
        with self.assertRaises(ValueError):
            maerkte.pruefen(tabelle(RP, T0).replace(b"|3\n", b"|4\n"), RP, T0)        # Anzahl falsch (Regel aus parse_table)


class ImJob(unittest.TestCase):
    def setUp(self):
        fest, maerkte.FEST = maerkte.FEST, ()                                  # S2c-Verhalten ohne feste Märkte (die prüft test_markt_allianz.py)
        self.addCleanup(setattr, maerkte, "FEST", fest)
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.clock = [float(T0)]
        self.net = Netz(self.clock)
        self.logs: list[str] = []
        self.pausen: list[float] = []
        self.stand({"a1b2": {"maerkte": [fremd.MARKT, RP]}, "c3d4": {"maerkte": [NO]}})

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def stand(self, doc):
        tree = self.api.make_tree({"stand.json": self.api.blob(json.dumps(doc).encode())})
        self.gh.refs["main"] = self.api.commit("Daten", tree)

    def lauf(self):
        return maerkte.Maerkte(self.api, self.net, "2.3.41", sleep=self.pausen.append, clock=lambda: self.clock[0],
                               log=self.logs.append).lauf()

    def zweig(self):
        c = self.gh.commits[self.gh.refs[maerkte.ZWEIG]]
        files = self.gh.trees[c["tree"]]
        return json.loads(self.gh.blobs[files[maerkte.META]]), {p: self.gh.blobs[s] for p, s in files.items() if p != maerkte.META}

    def test_ablauf_je_markt_hoechstens_stuendlich_mit_etag(self):
        self.assertEqual(self.lauf(), "geholt")
        self.assertEqual([c[0] for c in self.net.calls], [NO, RP])                    # unser Markt NICHT (holt der bestehende Schritt)
        self.assertEqual(self.pausen, [maerkte.PAUSE])                                # Pause zwischen zwei Abrufen
        self.assertTrue(all(c[2]["User-Agent"] == "RaidMasterUploader/2.3.41 (AHSentinel)" and "If-None-Match" not in c[2]
                            for c in self.net.calls))
        meta, tab = self.zweig()
        self.assertEqual(set(tab), {f"{RP}.txt", f"{NO}.txt"})
        self.assertEqual(tab[f"{RP}.txt"], tabelle(RP, T0 - 600))
        self.assertEqual((meta["format"], meta["nennung"]), (1, fremd.NENNUNG))
        self.assertEqual({k: (v["status"], v["stand"], v["items"], v["etag"]) for k, v in meta["maerkte"].items()},
                         {RP: ("ok", T0 - 600, 3, f'"{RP}-1"'), NO: ("ok", T0 - 600, 3, f'"{NO}-1"')})
        kopf = self.gh.refs[maerkte.ZWEIG]
        self.clock[0] += fremd.INTERVALL - 1                                           # 1 Sek. vor der Stunde: kein Abruf, kein Commit
        self.assertEqual(self.lauf(), "aktuell")
        self.assertEqual(len(self.net.calls), 2)
        self.assertEqual(self.gh.refs[maerkte.ZWEIG], kopf)
        self.clock[0] += 1                                                             # genau 1 Std.: je Markt 1 Abruf mit ETag -> 304
        self.assertEqual(self.lauf(), "gespeichert")
        self.assertEqual(len(self.net.calls), 4)
        self.assertTrue(all(c[2].get("If-None-Match") for c in self.net.calls[2:]))
        meta, tab = self.zweig()
        self.assertEqual(meta["maerkte"][RP]["status"], "unverändert (304)")
        self.assertEqual(meta["maerkte"][RP]["geholt"], int(self.clock[0]))
        self.assertEqual(tab[f"{RP}.txt"], tabelle(RP, T0 - 600))                     # Tabelle bleibt
        self.assertEqual(meta["maerkte"][RP]["stand"], T0 - 600)

    def test_hoechstens_ein_abruf_je_stunde_ueber_einen_tag(self):
        for _ in range(24 * 12):                                                       # Lauf alle 5 Min., 24 Std. lang
            self.lauf()
            self.clock[0] += 300
        for k in (RP, NO):
            zeiten = [c[1] for c in self.net.calls if c[0] == k]
            self.assertEqual(len(zeiten), 24)
            self.assertTrue(all(b - a >= fremd.INTERVALL for a, b in zip(zeiten, zeiten[1:])))

    def test_neue_tabelle_ersetzt_die_alte(self):
        self.lauf()
        self.clock[0] += fremd.INTERVALL
        self.net.antwort[RP] = (200, {"ETag": '"neu"'}, tabelle(RP, int(self.clock[0]) - 60, n=5))
        self.assertEqual(self.lauf(), "geholt")
        meta, tab = self.zweig()
        self.assertEqual(tab[f"{RP}.txt"], tabelle(RP, int(self.clock[0]) - 60, n=5))
        self.assertEqual((meta["maerkte"][RP]["items"], meta["maerkte"][RP]["etag"]), (5, '"neu"'))
        self.assertEqual(tab[f"{NO}.txt"], tabelle(NO, T0 - 600))                     # anderer Markt unverändert behalten
        self.assertEqual(len(self.gh.commits[self.gh.refs[maerkte.ZWEIG]].get("parents") or []), 0)   # nur neueste, kein Verlauf

    def test_leer_und_404_erst_nach_24_std_wieder(self):
        self.net.antwort[RP] = (200, {}, f"AHL1|{RP.replace('.', '/')}|{T0}|0\n".encode())
        self.net.antwort[NO] = (404, {}, b"")
        self.lauf()
        meta, tab = self.zweig()
        self.assertEqual((meta["maerkte"][RP]["status"], meta["maerkte"][NO]["status"]), ("verworfen (leere Tabelle)", "HTTP 404"))
        self.assertEqual(tab, {})
        for _ in range(23):
            self.clock[0] += 3600
            self.lauf()
        self.assertEqual(len(self.net.calls), 2)
        self.clock[0] += 3600
        self.lauf()
        self.assertEqual(len(self.net.calls), 4)

    def test_ungueltig_wird_nicht_abgelegt(self):
        self.net.antwort[RP] = (200, {"ETag": '"x"'}, tabelle(NO, T0))                 # Kopf eines anderen Markts
        self.lauf()
        meta, tab = self.zweig()
        self.assertEqual(meta["maerkte"][RP]["status"], "verworfen (anderer Markt (forever/normal/horde/us))")
        self.assertNotIn(f"{RP}.txt", tab)
        self.assertNotIn("etag", meta["maerkte"][RP])

    def test_429_bremst_den_ganzen_lauf_und_wartet_retry_after(self):
        self.net.antwort[NO] = (429, {"Retry-After": "7200"}, b"")
        self.assertEqual(self.lauf(), "gebremst")
        self.assertEqual([c[0] for c in self.net.calls], [NO])                         # RP in diesem Lauf nicht mehr
        self.clock[0] += 300
        self.lauf()
        self.assertEqual([c[0] for c in self.net.calls], [NO, RP])
        del self.net.antwort[NO]
        self.clock[0] += 3600
        self.lauf()
        self.assertEqual([c[0] for c in self.net.calls], [NO, RP, RP])                 # NO wartet 2 Std. (Retry-After)
        self.clock[0] += 3600
        self.lauf()
        self.assertEqual([c[0] for c in self.net.calls].count(NO), 2)

    def test_netzfehler_zaehlt_nicht(self):
        self.net.antwort[RP] = ConnectionResetError(10054, "zurückgesetzt")
        self.lauf()
        meta, _ = self.zweig()
        self.assertTrue(meta["maerkte"][RP]["status"].startswith("kein Netz"))
        del self.net.antwort[RP]
        self.clock[0] += 300
        self.lauf()
        self.assertEqual([c[0] for c in self.net.calls], [NO, RP, RP])

    def test_nichts_gemeldet_kein_abruf_kein_zweig(self):
        self.stand({"a1b2": {"maerkte": [fremd.MARKT]}, "c3d4": {"zeit": 1}})
        self.assertEqual(self.lauf(), "nichts")
        self.assertEqual(self.net.calls, [])
        self.assertNotIn(maerkte.ZWEIG, self.gh.refs)

    def test_nicht_mehr_gemeldet_nach_7_tagen_entfernt(self):
        self.lauf()
        self.stand({"a1b2": {"maerkte": [RP]}})
        self.clock[0] += 6 * 86400
        self.lauf()
        self.assertIn(NO, self.zweig()[0]["maerkte"])
        self.clock[0] += 86400
        self.lauf()
        meta, tab = self.zweig()
        self.assertEqual(set(meta["maerkte"]), {RP})
        self.assertEqual(set(tab), {f"{RP}.txt"})
        self.assertIn(f"Märkte: {NO} seit 7 Tagen nicht mehr gemeldet", "\n".join(self.logs))

    def test_mehr_als_max_maerkte(self):
        viele = [f"forever.r{i}.horde.eu" for i in range(maerkte.MAX_MAERKTE + 2)]
        self.stand({"a": {"maerkte": viele}})
        self.lauf()
        self.assertEqual(len(self.net.calls), maerkte.MAX_MAERKTE)
        self.assertIn(f"nur die ersten {maerkte.MAX_MAERKTE}", "\n".join(self.logs))

    def test_keine_namen_und_kein_tabelleninhalt_im_protokoll(self):
        self.stand({"PC-NAME": {"maerkte": [RP], "dateien": {"forever/Charname/AHSentinel.lua.gz": {"sha": "x"}}}})
        self.lauf()
        text = "\n".join(self.logs) + json.dumps(self.zweig()[0])
        for wort in ("PC-NAME", "Charname", "101:91"):
            self.assertNotIn(wort, text)


class ImZentralLauf(unittest.TestCase):
    def setUp(self):
        fest, maerkte.FEST = maerkte.FEST, ()
        self.addCleanup(setattr, maerkte, "FEST", fest)
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        tree = self.api.make_tree({"stand.json": self.api.blob(json.dumps({"a": {"maerkte": [fremd.MARKT, RP]}}).encode())})
        self.gh.refs["main"] = self.api.commit("Daten", tree)
        self.out: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def run_zentral(self, get):
        import zentral
        info: dict = {}
        r = zentral.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, get=get, sleep=lambda s: None,
                        clock=lambda: float(T0), log=self.out.append, info=info)
        return r, info

    def get(self, url, headers):
        k = url.rsplit("/", 1)[1]
        self.urls.append(k)
        if k == fremd.MARKT:
            return 200, {"ETag": '"u"'}, tabelle(fremd.MARKT, T0 - 600, n=4)
        return 200, {"ETag": '"r"'}, tabelle(k, T0 - 600)

    def test_beide_schritte_getrennt_abgelegt(self):
        self.urls: list[str] = []
        r, info = self.run_zentral(self.get)
        self.assertEqual((r, info["maerkte"]), ("ok", "geholt"))
        self.assertEqual(self.urls, [fremd.MARKT, RP])                                # je Markt genau 1 Abruf
        ahl = self.gh.trees[self.gh.commits[self.gh.refs[fremd.SHARE_BRANCH]]["tree"]]
        self.assertEqual(set(ahl), {fremd.SHARE_TABLE, fremd.SHARE_META})            # Zweig "ahledger" unverändert im Aufbau
        mk = self.gh.trees[self.gh.commits[self.gh.refs[maerkte.ZWEIG]]["tree"]]
        self.assertEqual(set(mk), {maerkte.META, f"{RP}.txt"})

    def test_fehler_stoppt_nichts(self):
        self.urls = []
        orig = maerkte.Maerkte.lauf
        maerkte.Maerkte.lauf = lambda self: (_ for _ in ()).throw(RuntimeError("kaputt"))
        try:
            r, info = self.run_zentral(self.get)
        finally:
            maerkte.Maerkte.lauf = orig
        self.assertEqual((r, info["maerkte"]), ("ok", "fehler"))
        self.assertIn(fremd.SHARE_BRANCH, self.gh.refs)
        self.assertIn("eigen", info)
        self.assertIn("gehirn", info)
        self.assertIn("Märkte: Fehler (RuntimeError: kaputt)", "\n".join(self.out))


if __name__ == "__main__":
    unittest.main()
