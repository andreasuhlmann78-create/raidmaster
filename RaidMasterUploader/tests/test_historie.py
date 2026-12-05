"""AHL-HIST1: 30-Tage-Preisgeschichte aller Items stückweise holen (zentral/historie.py) – Fortsetzen, Ratenbremse, 429, 404, Speicher, keine Namen."""
from __future__ import annotations

import gzip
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
import historie  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402


def tabelle(n: int, stand=T0) -> bytes:
    """Item i: median 100 + i, absatz×10 = (n − i) -> Tagesumsatz NICHT nach ID sortiert (Reihenfolge prüfbar)."""
    z = [f"AHL1|forever/pvp/horde/eu|{stand}|{n}"]
    for i in range(1, n + 1):
        z.append(f"{i * 7}:{100 + (i * 37) % 500}:{90 + i}:5:100:100:80:120:{(i * 13) % 97 + 1}")
    return ("\n".join(z) + "\n").encode()


class Netz:
    def __init__(self, clock, dauer=0.2):
        self.clock, self.dauer, self.calls, self.sonder = clock, dauer, [], {}

    def __call__(self, url, headers):
        iid = int(url.split("/eu/")[1].split("?")[0])
        self.calls.append((iid, self.clock[0], url, dict(headers)))
        self.clock[0] += self.dauer
        a = self.sonder.get(iid) or self.sonder.get("alle")
        if isinstance(a, BaseException):
            raise a
        if a:
            return a
        return 200, {}, json.dumps({"itemId": iid, "range": "30d", "points": [{"t": T0 - 3600, "minBuyout": 90 + iid, "quantity": 5}]}).encode()


class Ablauf(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.clock = [float(T0)]
        self.net = Netz(self.clock)
        self.logs: list[str] = []
        self.n = 1000
        sh = fremd.Shared(self.api, "zentral", sleep=lambda s: None)
        self.tab = tabelle(self.n)
        sh.write({"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": T0, "geholt": T0}, table=self.tab)

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def sleep(self, s):
        self.clock[0] += s

    def lauf(self):
        return historie.Historie(self.api, self.net, "2.3.42", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append).lauf()

    def zweig(self):
        c = self.gh.commits[self.gh.refs[historie.ZWEIG]]
        files = {p: self.gh.blobs[s] for p, s in self.gh.trees[c["tree"]].items()}
        index = json.loads(files.pop(historie.INDEX))
        bloecke = {p: json.loads(gzip.decompress(b)) for p, b in files.items()}
        return index, bloecke

    def test_uhr_nachbau_alle_items_reihenfolge_abstaende(self):
        ergebnisse = []
        for _ in range(24):                                                        # stündlich, 24 Std.
            ergebnisse.append(self.lauf())
            self.clock[0] = (self.clock[0] // 3600 + 1) * 3600 + 35 * 60
        self.assertEqual(ergebnisse[:4], ["weiter", "weiter", "fertig", "fertig"])     # 400 + 400 + 200
        ids = [c[0] for c in self.net.calls]
        self.assertEqual(len(ids), self.n)
        self.assertEqual(len(set(ids)), self.n)                                       # jedes Item genau einmal
        _s, table = fremd.parse_table(self.tab, T0)
        self.assertEqual(ids, historie.reihenfolge(table))                           # Tagesumsatz absteigend
        umsatz = [table[i][0] * table[i][7] for i in ids]
        self.assertEqual(umsatz, sorted(umsatz, reverse=True))
        zeiten = [c[1] for c in self.net.calls]
        for a, b in zip(zeiten, zeiten[1:]):
            self.assertGreaterEqual(b - a, historie.PAUSE)                            # Abstände ≥ 3 s (auch über Laufgrenzen)
        index, bloecke = self.zweig()
        self.assertEqual(len(index["items"]), self.n)
        self.assertTrue(index["fertig"])
        alle = {int(i): v for b in bloecke.values() for i, v in b.items()}
        self.assertEqual(set(alle), set(table))
        self.assertEqual(alle[7]["points"][0]["minBuyout"], 97)                       # wie geliefert gespeichert
        self.assertTrue(all(p == historie.block_pfad(int(i)) for p, b in bloecke.items() for i in b))
        self.assertIn("Historie: Aufbau der Antwort (nur Schlüssel): itemId, points, points.[]minBuyout, points.[]quantity, points.[]t, range.",
                      self.logs)
        self.assertEqual(self.lauf(), "fertig")
        self.assertEqual(len(self.net.calls), self.n)                                 # danach kein Abruf mehr (kein tägliches Nachladen)

    def test_lauf_haelt_zeit_und_menge(self):
        self.assertEqual(self.lauf(), "weiter")                                       # 0,2 s Antwort: 400 × 3,2 s = 1280 s < 1320 s
        self.assertEqual(len(self.net.calls), historie.MAX_JE_LAUF)
        self.assertIn("Ende: Grenze je Lauf", self.logs[-1])
        self.net.dauer = 5.0                                                          # langsame Antworten: Zeitgrenze greift zuerst
        start = self.clock[0] = self.clock[0] + 3600
        self.lauf()
        zweiter = self.net.calls[historie.MAX_JE_LAUF:]
        # nach j Abrufen: 5 j + 3 (j − 1) = 8 j − 3 s; der nächste begänne nach der Pause bei 8 j s -> Schluss, sobald 8 j ≥ 1320 -> j = 165
        self.assertEqual(len(zweiter), 165)
        self.assertLess(zweiter[-1][1] - start, historie.MAX_DAUER)                   # kein Abruf beginnt nach der Zeitgrenze
        self.assertIn("Ende: Zeitgrenze", self.logs[-1])

    def test_fortsetzen_nach_abbruch(self):
        class Abbruch(BaseException):
            pass
        net = self.net
        orig = net.__call__

        def get(url, headers):
            if len(net.calls) == 150:
                raise Abbruch()                                                       # z. B. Workflow-Zeitgrenze, Prozess weg
            return orig(url, headers)
        with self.assertRaises(Abbruch):
            historie.Historie(self.api, get, "2.3.42", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append).lauf()
        index, bloecke = self.zweig()
        self.assertEqual(len(index["items"]), historie.SICHERN_ALLE)                 # Zwischenstand nach 100 gesichert
        self.assertEqual(sum(len(b) for b in bloecke.values()), historie.SICHERN_ALLE)
        self.clock[0] += 3600
        self.lauf()
        ids = [c[0] for c in self.net.calls]
        self.assertEqual(ids[150:150 + 50], ids[100:150])                            # nur die 50 ungesicherten noch einmal
        index, bloecke = self.zweig()
        self.assertEqual(len(index["items"]), 100 + historie.MAX_JE_LAUF)
        self.assertEqual(sum(len(b) for b in bloecke.values()), 100 + historie.MAX_JE_LAUF)   # Blöcke zusammengeführt, nichts verloren

    def test_429_bremst_und_wartet(self):
        self.lauf()
        n = len(self.net.calls)
        self.clock[0] += 3600
        nxt = historie.reihenfolge(fremd.parse_table(self.tab, T0)[1])[n]
        self.net.sonder[nxt] = (429, {"Retry-After": "7200"}, b"")
        self.assertEqual(self.lauf(), "gebremst")
        self.assertEqual(len(self.net.calls), n + 1)                                  # sofort Schluss, kein zweiter Versuch
        index, _ = self.zweig()
        self.assertEqual(index["nicht_vor"], int(self.net.calls[-1][1]) + 7200)
        self.assertNotIn(str(nxt), index["items"])
        del self.net.sonder[nxt]
        self.clock[0] += 3600
        self.assertEqual(self.lauf(), "gebremst")                                     # vor Ablauf: 0 Abrufe
        self.assertEqual(len(self.net.calls), n + 1)
        self.clock[0] += 3600 + 60
        self.lauf()
        self.assertEqual(self.net.calls[n + 1][0], nxt)                               # danach genau dort weiter

    def test_404_erst_nach_einem_erfolg_gemerkt(self):
        self.net.sonder["alle"] = (404, {}, b"")
        self.lauf()
        self.assertEqual(len(self.net.calls), historie.FALSCHER_PFAD)                 # falscher Pfad: Abbruch nach 5
        self.assertIn("Abruf-Pfad prüfen", self.logs[-1])
        index, _ = self.zweig()
        self.assertEqual(index["items"], {})                                          # nichts gesperrt
        del self.net.sonder["alle"]
        order = historie.reihenfolge(fremd.parse_table(self.tab, T0)[1])
        self.net.sonder[order[3]] = (404, {}, b"")
        self.clock[0] += 3600
        self.lauf()
        index, bloecke = self.zweig()
        self.assertEqual(index["items"][str(order[3])][0], 404)                       # nach Erfolg: "ohne Geschichte" gemerkt
        self.assertNotIn(str(order[3]), {i for b in bloecke.values() for i in b})

    def test_fehler_folge_und_kein_json(self):
        order = historie.reihenfolge(fremd.parse_table(self.tab, T0)[1])
        self.net.sonder[order[0]] = (200, {}, b"<html>")
        self.net.sonder[order[1]] = (500, {}, b"")
        self.net.sonder[order[2]] = ConnectionResetError(104, "weg")
        self.lauf()
        self.assertEqual(len(self.net.calls), 3)
        self.assertIn("Ende: 3 Fehler hintereinander", self.logs[-1])
        index, _ = self.zweig()
        self.assertEqual(index["items"], {})                                          # alle drei bleiben offen

    def test_zu_grosse_antwort_verworfen(self):
        order = historie.reihenfolge(fremd.parse_table(self.tab, T0)[1])
        self.net.sonder[order[0]] = (200, {}, b"[" + b"1," * historie.MAX_ANTWORT + b"1]")
        self.lauf()
        index, _ = self.zweig()
        self.assertNotIn(str(order[0]), index["items"])
        self.assertIn(str(order[1]), index["items"])

    def test_ohne_tabelle_kein_abruf(self):
        gh = FakeGitHub()
        daten.urllib.request.urlopen = gh
        api = daten.GitHubAPI(gh.repo, TOKEN)
        r = historie.Historie(api, self.net, "2.3.42", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append).lauf()
        self.assertEqual((r, self.net.calls), ("keine_tabelle", []))

    def test_url_kopf_und_keine_namen(self):
        self.lauf()
        iid, _t, url, kopf = self.net.calls[0]
        self.assertEqual(url, f"https://api.ahledger.com/v1/prices/forever/pvp/horde/eu/{iid}?range=30d")
        self.assertEqual(kopf["User-Agent"], "RaidMasterUploader/2.3.42 (AHSentinel; Preisgeschichte)")
        self.assertNotIn("Authorization", kopf)
        index, _ = self.zweig()
        self.assertEqual((index["markt"], index["nennung"]), (fremd.MARKT, fremd.NENNUNG))
        schema = next(z for z in self.logs if "Schlüssel" in z)
        self.assertFalse(any(ch.isdigit() for ch in schema))                          # nur Namen, keine Werte


if __name__ == "__main__":
    unittest.main()
