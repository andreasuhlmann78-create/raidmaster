"""AHL-HIST1: Preisgeschichte aller Items stückweise holen (zentral/historie.py) – Pfad mit Punkten, range 7d/30d mit Schlüssel, Top 300 zuerst
(3 s), danach bis 600 je Lauf (ohne Schlüssel Takt 2,2 s; HIST-TAKT), Fortsetzen, Ratenbremse, 429, 403, 404, Speicher, keine Namen, Schlüssel nie im Protokoll."""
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

KEY = "ahlk_TESTSCHLUESSEL_nie_im_protokoll"


def tabelle(n: int, stand=T0) -> bytes:
    """Item i × 7: median und absatz so, dass der Tagesumsatz NICHT nach ID sortiert ist (Reihenfolge prüfbar)."""
    z = [f"AHL1|forever/pvp/horde/eu|{stand}|{n}"]
    for i in range(1, n + 1):
        z.append(f"{i * 7}:{100 + (i * 37) % 500}:{90 + i}:5:100:100:80:120:{(i * 13) % 97 + 1}")
    return ("\n".join(z) + "\n").encode()


class Netz:
    """AHledger-Nachbau: Antwort im Aufbau der Doku (market, item, latest, range, series)."""

    def __init__(self, clock, dauer=0.2):
        self.clock, self.dauer, self.calls, self.sonder = clock, dauer, [], {}

    def __call__(self, url, headers):
        teil = url.split("/v1/prices/")[1]
        markt, rest = teil.split("/")
        iid, rng = int(rest.split("?")[0]), rest.split("range=")[1]
        self.calls.append((iid, self.clock[0], url, dict(headers)))
        self.clock[0] += self.dauer
        a = self.sonder.get(iid) or self.sonder.get("alle")
        if isinstance(a, BaseException):
            raise a
        if a:
            return a
        if markt != "forever.pvp.horde.eu":
            return 404, {}, b""
        return 200, {}, json.dumps({"market": markt, "item": {"id": iid, "quality": 1}, "range": rng,
                                    "latest": {"minBuyout": 90 + iid, "median": 100}, "series": [{"t": T0 - 3600, "min": 90 + iid, "quantity": 5}]}).encode()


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
        self.tab = tabelle(self.n)
        self.order = historie.reihenfolge(fremd.parse_table(self.tab, T0)[1])
        fremd.Shared(self.api, "zentral", sleep=lambda s: None).write(
            {"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": T0, "geholt": T0}, table=self.tab)

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def sleep(self, s):
        self.clock[0] += s

    def lauf(self, key=None, get=None):
        return historie.Historie(self.api, get or self.net, "2.3.42", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append,
                                 schluessel_wert=key).lauf()

    def stunde(self):
        self.clock[0] = (self.clock[0] // 3600 + 1) * 3600 + 35 * 60

    def zweig(self, roh=False):
        """(index, Blöcke) so, wie ein Leser sie sieht: h/neu/-Dateien (HIST-SICHERN A) in ihre Blöcke eingerechnet (neuere gewinnt je range).
        roh=True: die Dateien unverändert (Blöcke und h/neu/ getrennt)."""
        c = self.gh.commits[self.gh.refs[historie.ZWEIG]]
        files = {p: self.gh.blobs[s] for p, s in self.gh.trees[c["tree"]].items()}
        index = json.loads(files.pop(historie.INDEX))
        alle = {p: json.loads(gzip.decompress(b)) for p, b in files.items() if p.startswith("h/")}   # kaputt/ (unlesbar, Auflage 1) nicht
        if roh:
            return index, alle
        bloecke = {p: v for p, v in alle.items() if not p.startswith(historie.NEU)}
        for p in sorted(x for x in alle if x.startswith(historie.NEU)):
            for iid, ranges in alle[p].items():
                b = bloecke.setdefault(historie.block_pfad(int(iid)), {})
                b.setdefault(iid, {}).update(ranges)
        return index, bloecke

    # -- Pfad, Kopf, range (Befund AHL-HIST1-PFAD) ------------------------------------------------------------------------------
    def test_echte_url_form_ohne_schluessel_7d(self):
        self.lauf()
        iid, _t, url, kopf = self.net.calls[0]
        self.assertEqual(url, f"https://api.ahledger.com/v1/prices/forever.pvp.horde.eu/{iid}?range=7d")   # Doku: Markt mit Punkten
        self.assertEqual(kopf["User-Agent"], "RaidMasterUploader/2.3.42 (AHSentinel; Preisgeschichte)")
        self.assertNotIn("Authorization", kopf)
        index, bloecke = self.zweig()
        self.assertEqual(index["items"][str(iid)]["7d"][0], 200)
        self.assertEqual(bloecke[historie.block_pfad(iid)][str(iid)]["7d"]["range"], "7d")

    def test_mit_schluessel_30d_kopf_und_nie_im_protokoll(self):
        self.lauf(key=KEY)
        _iid, _t, url, kopf = self.net.calls[0]
        self.assertTrue(url.endswith("?range=30d"))
        self.assertEqual(kopf["Authorization"], f"Bearer {KEY}")
        index, bloecke = self.zweig()
        alles = "\n".join(self.logs) + json.dumps(index) + json.dumps(bloecke)
        alles += "".join(self.gh.blobs[s].decode("latin-1") for s in self.gh.blobs if isinstance(self.gh.blobs[s], bytes))
        self.assertNotIn("TESTSCHLUESSEL", alles)
        self.assertEqual(historie.Historie(self.api, self.net, "x", schluessel_wert="  ").range, "7d")   # leeres Geheimnis = ohne

    def test_mit_schluessel_werden_7d_items_mit_30d_nachgeholt(self):
        self.lauf()                                                                    # ohne Schlüssel: Top 300 + Rest mit 7d
        n7 = len(self.net.calls)
        self.stunde()
        self.assertEqual(self.lauf(key=KEY), "weiter")                                # mit Schlüssel: dieselben Items noch einmal mit 30d
        ids7 = [c[0] for c in self.net.calls[:n7]]
        ids30 = [c[0] for c in self.net.calls[n7:]]
        # ohne Schlüssel Takt 2,2 s -> 465 mit 7d; mit Schlüssel 1,5 s Pause -> 300 Top + 213 Rest = 513 mit 30d (dieselbe Reihenfolge)
        self.assertEqual((len(ids7), len(ids30)), (465, 513))
        self.assertEqual(ids30[:len(ids7)], ids7)
        index, bloecke = self.zweig()
        i = str(ids7[0])
        self.assertEqual(set(index["items"][i]), {"7d", "30d"})
        self.assertEqual(set(bloecke[historie.block_pfad(ids7[0])][i]), {"7d", "30d"})   # 7d-Stundenwerte bleiben neben 30d

    def test_403_range_nicht_erlaubt(self):
        self.net.sonder["alle"] = (403, {}, b"")
        self.lauf(key=KEY)
        self.assertEqual(len(self.net.calls), 1)                                       # sofort Schluss
        self.assertIn("HTTP 403 – range 30d nicht erlaubt (Schlüssel prüfen), nichts gemerkt", self.logs[-1])
        self.assertEqual(self.zweig()[0]["items"], {})

    # -- Tempo (Entscheid 19:50) ------------------------------------------------------------------------------------------------
    def test_uhr_nachbau_top_300_dann_400_je_lauf(self):
        erg = []
        for _ in range(24):
            erg.append(self.lauf())
            self.stunde()
        # HIST-TAKT ohne Schlüssel (Takt 2,2 s ab Beginn, bis 600): Lauf 1: 300 Top (300 × 0,2 + 299 × 3 = 957 s; letzter Top-Beginn 956,8),
        # Rest j beginnt bei 956,8 + 2,2 j < 1320 -> j ≤ 165 -> 465; Lauf 2: Rest 535 (Grenze 600; Zeit erlaubte 600) -> fertig.
        self.assertEqual(erg[:6], ["weiter", "fertig", "fertig", "fertig", "fertig", "fertig"])
        ids = [c[0] for c in self.net.calls]
        self.assertEqual(ids, self.order)                                              # jedes Item genau 1×, Umsatz absteigend
        zeiten = [c[1] for c in self.net.calls]
        for k in range(1, len(zeiten)):
            if zeiten[k] - zeiten[k - 1] < 600:                                        # innerhalb eines Laufs (Pause ≤ 6 s)
                self.assertGreaterEqual(zeiten[k] - zeiten[k - 1], historie.ERST_PAUSE if k < 300 else historie.REST_PAUSE)
        lauf_von = [0] + [k for k in range(1, len(zeiten)) if zeiten[k] - zeiten[k - 1] >= 600]
        self.assertEqual([b - a for a, b in zip(lauf_von, lauf_von[1:] + [len(zeiten)])], [465, 535])
        index, bloecke = self.zweig()
        self.assertEqual(len(index["items"]), self.n)
        self.assertTrue(index["fertig"]["7d"])
        alle = {int(i): v for b in bloecke.values() for i, v in b.items()}
        self.assertEqual(set(alle), set(self.order))
        self.assertEqual(alle[7]["7d"]["latest"]["minBuyout"], 97)                     # wie geliefert gespeichert
        self.assertIn("Historie: Aufbau der Antwort (nur Schlüssel): item, item.id, item.quality, latest, latest.median, latest.minBuyout, "
                      "market, range, series, series.[]min, series.[]quantity, series.[]t.", self.logs)
        self.assertIn("Historie (Top 300: 300 offen, Rest bis 600, range 7d, Pausen 3 s / Takt 2.2 s): 465 Abrufe", "\n".join(self.logs))
        self.assertIn("Historie (Top 300: 0 offen, Rest bis 600, range 7d, Pausen 3 s / Takt 2.2 s): 535 Abrufe", "\n".join(self.logs))
        self.assertIn("465 Abrufe (465 mit Geschichte), Ende: Zeitgrenze; gesamt 465 mit Geschichte, 0 ohne, noch offen 535; Dauer 1320 s; Antwortzeit Median 0.20 s; 429: 0, 503: 0, 403: 0.", "\n".join(self.logs))
        self.assertEqual(len(self.net.calls), self.n)                                  # nach "fertig" kein Abruf mehr

    def test_zeitgrenze(self):
        self.net.dauer = 5.0
        self.lauf()
        # Top 300 mit 3 s: nach j Abrufen 5 j + 3 (j − 1) s; der nächste begänne bei 8 j -> Schluss, sobald 8 j ≥ 1320 -> 165
        self.assertEqual(len(self.net.calls), 165)
        self.assertIn("Ende: Zeitgrenze", self.logs[-1])
        self.stunde()
        self.lauf()
        # Rest der Top 300 (135 × 5 + 134 × 3 = 1077 s), danach Rest im Takt 2,2 s – die Antwort (5 s) ist länger, also kein Warten:
        # j-ter beginnt bei 1077 + 5 (j − 1) < 1320 -> j − 1 ≤ 48 -> 49
        self.assertEqual(len(self.net.calls), 300 + 49)
        self.stunde()
        self.lauf()
        # Rest im Takt (Antwort 5 s > 2,2 s): der k-te beginnt bei 5 (k − 1) < 1320 -> k − 1 ≤ 263 -> 264 (unter der Grenze 600 je Lauf)
        self.assertEqual(len(self.net.calls) - 349, 264)
        start = self.net.calls[349][1]
        self.assertLess(self.net.calls[-1][1] - start, historie.MAX_DAUER)

    def test_fortsetzen_nach_abbruch(self):
        class Abbruch(BaseException):
            pass

        def get(url, headers):
            if len(self.net.calls) == 150:
                raise Abbruch()                                                        # Workflow-Zeitgrenze, Prozess weg
            return self.net(url, headers)
        with self.assertRaises(Abbruch):
            self.lauf(get=get)
        index, bloecke = self.zweig()
        self.assertEqual(len(index["items"]), historie.SICHERN_ALLE)                  # Zwischenstand nach 100 gesichert
        self.assertEqual(sum(len(b) for b in bloecke.values()), historie.SICHERN_ALLE)
        self.stunde()
        self.lauf()
        ids = [c[0] for c in self.net.calls]
        self.assertEqual(ids[150:200], ids[100:150])                                   # nur die 50 ungesicherten noch einmal
        # Lauf 2: 200 offene Top (200 × 0,2 + 199 × 3 = 637 s; letzter Top-Beginn 636,8), Rest j beginnt bei 636,8 + 2,2 j < 1320 -> j ≤ 310
        self.assertEqual(ids[150:], self.order[100:300 + 310])                         # Top fertig, dann Rest im selben Lauf
        index, bloecke = self.zweig()
        self.assertEqual(len(index["items"]), 610)
        self.assertEqual(sum(len(b) for b in bloecke.values()), 610)                   # Blöcke zusammengeführt, nichts verloren

    def test_wenige_offene_top_dann_rest_im_selben_lauf(self):
        """Befund AHL-HIST1-TOP: 4 offene Top-Items -> der Lauf holt die 4 UND danach den Rest (vorher: Lauf endete nach 4)."""
        self.lauf()
        n1 = len(self.net.calls)
        index, _ = self.zweig()
        weg = [str(i) for i in self.order[10:14]]                                      # 4 Top-Items wieder offen (wie neu in die Top gerutscht)
        for i in weg:
            del index["items"][i]
        c = self.gh.commits[self.gh.refs[historie.ZWEIG]]
        e = dict(self.gh.trees[c["tree"]])
        e[historie.INDEX] = self.api.blob(json.dumps(index).encode())
        self.gh.refs[historie.ZWEIG] = self.api.commit("4 offen", self.api.make_tree(e))
        self.stunde()
        self.lauf()
        neu = [c[0] for c in self.net.calls[n1:]]
        self.assertEqual(neu[:4], [int(i) for i in weg])                               # zuerst die 4 Top (3 s) …
        self.assertEqual(neu[4:], self.order[n1:n1 + 600])                             # … dann der ganze Rest (535 ≤ 600) im selben Lauf (Takt)
        self.assertEqual(len(neu), 4 + 535)
        zeiten = [c[1] for c in self.net.calls[n1:]]
        self.assertGreaterEqual(min(b - a for a, b in zip(zeiten[:4], zeiten[1:4])), historie.ERST_PAUSE)
        self.assertGreaterEqual(min(b - a for a, b in zip(zeiten[4:], zeiten[5:])), historie.REST_PAUSE)
        self.assertIn("Historie (Top 300: 4 offen, Rest bis 600", self.logs[-1])

    # -- Fehlerfälle ------------------------------------------------------------------------------------------------------------
    def test_429_bremst_und_wartet(self):
        self.lauf()
        n = len(self.net.calls)
        self.stunde()
        nxt = self.order[n]
        self.net.sonder[nxt] = (429, {"Retry-After": "7200"}, b"")
        self.assertEqual(self.lauf(), "gebremst")
        self.assertEqual(len(self.net.calls), n + 1)                                   # sofort Schluss, kein zweiter Versuch
        index, _ = self.zweig()
        self.assertEqual(index["nicht_vor"], int(self.net.calls[-1][1]) + 7200)
        self.assertNotIn(str(nxt), index["items"])
        del self.net.sonder[nxt]
        self.stunde()
        self.assertEqual(self.lauf(), "gebremst")                                      # vor Ablauf: 0 Abrufe
        self.assertEqual(len(self.net.calls), n + 1)
        self.stunde()
        self.lauf()
        self.assertEqual(self.net.calls[n + 1][0], nxt)                                # danach genau dort weiter

    def test_404_erst_nach_einem_erfolg_gemerkt(self):
        self.net.sonder["alle"] = (404, {}, b"")
        self.lauf()
        self.assertEqual(len(self.net.calls), historie.FALSCHER_PFAD)                  # falscher Pfad: Abbruch nach 5
        self.assertIn("Abruf-Pfad prüfen", self.logs[-1])
        self.assertEqual(self.zweig()[0]["items"], {})                                 # nichts gesperrt
        del self.net.sonder["alle"]
        self.net.sonder[self.order[3]] = (404, {}, b"")
        self.stunde()
        self.lauf()
        index, bloecke = self.zweig()
        self.assertEqual(index["items"][str(self.order[3])]["7d"][0], 404)            # nach Erfolg: "ohne Geschichte" gemerkt
        self.assertNotIn(str(self.order[3]), {i for b in bloecke.values() for i in b})

    def test_fehler_folge_und_kein_json(self):
        self.net.sonder[self.order[0]] = (200, {}, b"<html>")
        self.net.sonder[self.order[1]] = (500, {}, b"")
        self.net.sonder[self.order[2]] = ConnectionResetError(104, "weg")
        self.lauf()
        self.assertEqual(len(self.net.calls), 3)
        self.assertIn("Ende: 3 Fehler hintereinander", self.logs[-1])
        self.assertEqual(self.zweig()[0]["items"], {})                                 # alle drei bleiben offen

    def test_zu_grosse_antwort_verworfen(self):
        self.net.sonder[self.order[0]] = (200, {}, b"[" + b"1," * historie.MAX_ANTWORT + b"1]")
        self.lauf()
        index, _ = self.zweig()
        self.assertNotIn(str(self.order[0]), index["items"])
        self.assertIn(str(self.order[1]), index["items"])

    def test_ohne_tabelle_kein_abruf(self):
        gh = FakeGitHub()
        daten.urllib.request.urlopen = gh
        api = daten.GitHubAPI(gh.repo, TOKEN)
        r = historie.Historie(api, self.net, "2.3.42", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append).lauf()
        self.assertEqual((r, self.net.calls), ("keine_tabelle", []))

    def test_alter_index_fassung_1_gilt_als_30d(self):
        alt = {"format": 1, "items": {str(self.order[0]): [200, T0, 10]}, "laeufe": 1}
        e = {historie.INDEX: self.api.blob(json.dumps(alt).encode())}
        self.gh.refs[historie.ZWEIG] = self.api.commit("alt", self.api.make_tree(e))
        self.lauf()                                                                    # ohne Schlüssel (7d): auch das alte Item ist für 7d offen
        self.assertEqual(self.net.calls[0][0], self.order[0])
        index, _ = self.zweig()
        self.assertEqual((index["format"], set(index["items"][str(self.order[0])])), (2, {"7d", "30d"}))

    def test_keine_werte_im_protokoll(self):
        self.lauf()
        schema = next(z for z in self.logs if "Schlüssel" in z)
        self.assertFalse(any(ch.isdigit() for ch in schema))                          # nur Namen, keine Werte
        index, _ = self.zweig()
        self.assertEqual((index["markt"], index["nennung"]), (fremd.MARKT, fremd.NENNUNG))


if __name__ == "__main__":
    unittest.main()
