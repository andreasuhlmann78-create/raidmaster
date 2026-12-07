"""HIST-WAECHTER1 Ergänzung Supervisor 07.12. 07:53: (a) NACHZIEHEN – täglich range 7d für alle Items, Antworten VEREINIGT (nie ersetzt); (c) FORMAT –
fehlen Pflichtfelder, stoppt der Lauf mit "format" und behält die alten Daten; neue Felder nur gemeldet."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fremd  # noqa: E402
import historie  # noqa: E402
import test_hist_allianz as ta  # noqa: E402
import test_historie as th  # noqa: E402
import maerkte  # noqa: E402

H = 3600


class Vereine(unittest.TestCase):
    def test_vereinigt_nach_zeit_neu_gewinnt(self):
        alt = {"range": "7d", "latest": {"minBuyout": 1}, "series": [{"t": "2026-12-01T10:00:00Z", "min": 50}, {"t": "2026-12-02T10:00:00Z", "min": 60}]}
        neu = {"range": "7d", "latest": {"minBuyout": 2}, "series": [{"t": "2026-12-02T10:00:00Z", "min": 61}, {"t": "2026-12-03T10:00:00Z", "min": 70}]}
        v = historie.vereine(alt, neu)
        self.assertEqual([(x["t"][:10], x["min"]) for x in v["series"]], [("2026-12-01", 50), ("2026-12-02", 61), ("2026-12-03", 70)])
        self.assertEqual(v["latest"], {"minBuyout": 2})                                 # übrige Felder aus der neueren
        self.assertEqual(alt["series"][1]["min"], 60)                                    # alte Antwort unverändert

    def test_ohne_zwei_listen_die_neuere(self):
        n = {"series": [{"t": 1, "min": 2}]}
        self.assertIs(historie.vereine(None, n), n)
        self.assertIs(historie.vereine({"x": 1}, n), n)
        self.assertEqual(historie.vereine(n, {"fehler": 1}), {"fehler": 1})


class Format(unittest.TestCase):
    def test_pflichtfelder(self):
        self.assertEqual(historie.format_fehlt({"series": []}), [])
        self.assertEqual(historie.format_fehlt({"series": [{"t": 1, "min": None}]}), [])   # min darf leer sein, muss aber da sein
        self.assertEqual(historie.format_fehlt({"serie": []}), ["series"])
        self.assertEqual(historie.format_fehlt({"series": [{"t": 1}]}), ["series[].min"])
        self.assertEqual(historie.format_fehlt({"series": [{"time": 1, "low": 2}]}), ["series[].t", "series[].min"])
        self.assertEqual(historie.format_fehlt([1]), ["Antwort ist kein Objekt"])


class ImLauf(unittest.TestCase):
    setUp, tearDown, sleep, zweig = th.Ablauf.setUp, th.Ablauf.tearDown, th.Ablauf.sleep, th.Ablauf.zweig

    def lauf(self, nachziehen=False, get=None):
        return historie.Historie(self.api, get or self.net, "2.3.44", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append, voll=True,
                                 ausfuehrer=historie._Sofort(), nachziehen=nachziehen).lauf()

    def get_zeit(self, url, headers):
        """wie th.Netz, aber der Stundenpunkt liegt bei der aktuellen Uhr (jeder Tag ein neuer Punkt)."""
        st, h, b = self.net(url, headers)
        if st == 200:
            o = json.loads(b)
            o["series"] = [{"t": int(self.clock[0]) // H * H, "min": 100, "quantity": 1}]
            b = json.dumps(o).encode()
        return st, h, b

    def neue_tabelle(self):
        fremd.Shared(self.api, "zentral", sleep=lambda s: None).write(
            {"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": int(self.clock[0]), "geholt": int(self.clock[0])},
            table=th.tabelle(self.n).replace(f"|{th.T0}|".encode(), f"|{int(self.clock[0])}|".encode()))

    def test_nachziehen_holt_alle_und_vereinigt(self):
        self.n = 60
        self.tab = th.tabelle(self.n)
        self.order = historie.reihenfolge(fremd.parse_table(self.tab, th.T0)[1])
        self.neue_tabelle()
        self.assertEqual(self.lauf(get=self.get_zeit), "fertig")
        index, _b = self.zweig()
        f1 = index["fertig"]["7d"]
        self.clock[0] += 23 * H
        self.neue_tabelle()
        self.assertIsNone(historie.waehle_nachziehen(self.api, self.clock[0], self.logs.append))   # < 24 Std.: nichts
        self.clock[0] = f1 + 24 * H                                                     # täglich: genau 24 Std.
        self.neue_tabelle()
        self.assertEqual(historie.waehle_nachziehen(self.api, self.clock[0], self.logs.append), fremd.MARKT)   # genau 24 Std.
        n = len(self.net.calls)
        self.assertEqual(self.lauf(nachziehen=True, get=self.get_zeit), "fertig")
        self.assertEqual(len(self.net.calls) - n, 60)                                    # alle Items neu, range 7d
        self.assertTrue(all("range=7d" in c[2] for c in self.net.calls[n:]))
        index, bloecke = self.zweig()
        self.assertGreater(index["fertig"]["7d"], f1)                                    # fertig frisch -> morgen wieder
        self.assertIsNone(historie.waehle_nachziehen(self.api, self.clock[0], self.logs.append))
        # Zusammenführen (nächster Lauf) vereinigt: jedes Item hat jetzt 2 Stundenpunkte (alter Tag + neuer Tag)
        h = historie.Historie(self.api, self.net, "x", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append)
        head, files, idx = h._lesen()
        h._zusammenfuehren(head, files, idx)
        _i, roh = self.zweig(roh=True)
        punkte = {iid: len(v["7d"]["series"]) for p, b in roh.items() if not p.startswith(historie.NEU) for iid, v in b.items()}
        self.assertEqual(set(punkte.values()), {2})
        self.assertEqual(len(punkte), 60)

    def test_nachziehen_offen_nur_vor_stichtag(self):
        self.n = 40
        self.tab = th.tabelle(self.n)
        self.order = historie.reihenfolge(fremd.parse_table(self.tab, th.T0)[1])
        self.neue_tabelle()
        self.lauf()
        index, _b = self.zweig()
        index["fertig"]["7d"] = int(self.clock[0]) + 10                                 # Stichtag nach allen Abrufen
        index["items"][str(self.order[5])]["7d"][1] = int(self.clock[0]) + 10          # genau zum Stichtag geholt -> offen
        frisch = self.order[:5]
        for i in frisch:
            index["items"][str(i)]["7d"][1] = int(self.clock[0]) + 20                  # diese 5 schon NACH dem Stichtag geholt
        h = historie.Historie(self.api, self.net, "x", clock=lambda: self.clock[0], log=self.logs.append)
        head, files, _x = h._lesen()
        h._sichern(head, files, index, {})
        self.clock[0] += 30
        n = len(self.net.calls)
        self.lauf(nachziehen=True)
        self.assertEqual(sorted(c[0] for c in self.net.calls[n:]), sorted(self.order[5:]))

    def test_nachziehen_ohne_offene_setzt_fertig_frisch(self):
        """Sonst wäre derselbe Markt sofort wieder fällig (Endlos-Gefahr)."""
        self.n = 10
        self.tab = th.tabelle(self.n)
        self.order = historie.reihenfolge(fremd.parse_table(self.tab, th.T0)[1])
        self.neue_tabelle()
        self.lauf()
        index, _b = self.zweig()
        index["fertig"]["7d"] = 5                                                       # alter Stichtag, alle Items danach geholt
        h = historie.Historie(self.api, self.net, "x", clock=lambda: self.clock[0], log=self.logs.append)
        head, files, _x = h._lesen()
        h._sichern(head, files, index, {})
        self.clock[0] += 100
        self.assertEqual(self.lauf(nachziehen=True), "fertig")
        index, _b = self.zweig()
        self.assertEqual(index["fertig"]["7d"], int(self.clock[0]))
        self.assertIsNone(historie.waehle_nachziehen(self.api, self.clock[0], self.logs.append))

    def test_leser_vereinigt_auch_block_neu_dateien(self):
        import gzip
        import hist_train
        alt = {"range": "7d", "series": [{"t": "2026-12-01T10:00:00Z", "min": 50, "quantity": 1}]}
        neu = {"range": "7d", "series": [{"t": "2026-12-05T10:00:00Z", "min": 70, "quantity": 1}]}
        dat = lambda d: self.api.blob(gzip.compress(json.dumps(d).encode()))
        baum = {"h/0000.json.gz": dat({"7": {"7d": alt}}), "h/neu/1-001-0000.json.gz": dat({"7": {"7d": neu}})}
        self.gh.refs[historie.ZWEIG] = self.api.commit("x", self.api.make_tree(baum))
        gesehen = []
        orig, alt_min = hist_train.faelle_aus_reihe, hist_train.FENSTER_MIN_WERTE
        hist_train.faelle_aus_reihe = lambda iid, r, *_: gesehen.append((iid, [x[1] for x in r])) or []
        hist_train.FENSTER_MIN_WERTE = 1
        try:
            hist_train.lies_historie(self.api, log=self.logs.append)
        finally:
            hist_train.faelle_aus_reihe, hist_train.FENSTER_MIN_WERTE = orig, alt_min
        self.assertEqual(gesehen, [(7, [50, 70])])

    def test_format_geaendert_stoppt_behaelt_alte_daten(self):
        self.n = 40
        self.tab = th.tabelle(self.n)
        self.order = historie.reihenfolge(fremd.parse_table(self.tab, th.T0)[1])
        self.neue_tabelle()
        o = self.order
        for i in o[10:]:
            self.net.sonder[i] = (200, {}, json.dumps({"range": "7d", "serie": [{"t": 1, "min": 2}]}).encode())
        self.assertEqual(self.lauf(), "format")
        index, bloecke = self.zweig()
        self.assertEqual(len(index["items"]), 10)                                       # nur die 10 guten gemerkt
        self.assertEqual(index["format_geaendert"]["fehlend"], ["series"])
        self.assertIn("Ende: FORMAT GEÄNDERT – 3× ohne series; nichts davon gespeichert", self.logs[-1])
        gespeichert = {iid for b in bloecke.values() for iid in b}
        self.assertEqual(gespeichert, {str(i) for i in o[:10]})
        # Format wieder gut -> weiter, Merker weg
        self.net.sonder.clear()
        self.assertEqual(self.lauf(), "fertig")
        index, _b = self.zweig()
        self.assertNotIn("format_geaendert", index)

    def test_zwei_schlechte_dann_gut_kein_stopp(self):
        self.n = 20
        self.tab = th.tabelle(self.n)
        self.order = historie.reihenfolge(fremd.parse_table(self.tab, th.T0)[1])
        self.neue_tabelle()
        for i in self.order[3:5]:
            self.net.sonder[i] = (200, {}, json.dumps({"range": "7d", "series": [{"t": 1}]}).encode())
        self.assertEqual(self.lauf(), "weiter")                                         # 2 offen, kein Stopp
        index, _b = self.zweig()
        self.assertEqual(len(index["items"]), 18)
        self.assertNotIn("format_geaendert", index)

    def test_neue_felder_nur_gemeldet(self):
        self.n = 20
        self.tab = th.tabelle(self.n)
        self.order = historie.reihenfolge(fremd.parse_table(self.tab, th.T0)[1])
        self.neue_tabelle()

        def get(url, headers):
            st, h, b = self.net(url, headers)
            o = json.loads(b)
            if len(self.net.calls) > 1:
                o["neu_feld"] = 1
            return st, h, json.dumps(o).encode()
        self.assertEqual(self.lauf(get=get), "fertig")
        index, _b = self.zweig()
        self.assertEqual(index["schema_neu"]["felder"], ["neu_feld"])
        self.assertEqual(sum(1 for z in self.logs if "neue Felder in der Antwort" in z), 1)
        self.assertEqual(len(index["items"]), 20)


class Run(unittest.TestCase):
    tearDown, sleep = th.Ablauf.tearDown, th.Ablauf.sleep
    maerkte_zweig, index_fertig = ta.Allianz.maerkte_zweig, ta.Allianz.index_fertig

    def setUp(self):
        ta.Allianz.setUp(self)
        import zentral
        alt = zentral.uploader_version
        zentral.uploader_version = lambda: "2.3.44"
        self.addCleanup(setattr, zentral, "uploader_version", alt)
        self.net.dauer = 0.0

    def run_(self):
        return historie.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": th.TOKEN}, get=self.net, sleep=self.sleep,
                            clock=lambda: self.clock[0], log=self.logs.append)

    def test_alle_fertig_alt_nachziehen_dann_fertig(self):
        self.index_fertig(fremd.MARKT, wann=self.clock[0] - historie.NACHZIEH_ALTER)
        self.assertEqual(self.run_(), "fertig")
        self.assertIn(f"Historie: Nachziehen {fremd.MARKT} (range 7d, Items vor dem letzten Fertig).", self.logs)
        self.assertEqual(len(self.net.calls), len(self.order))
        self.assertEqual(self.run_(), "keine_tabelle")                                   # jetzt frisch: nichts (die Allianz-Märkte haben hier keine Tabelle)
        self.assertEqual(len(self.net.calls), len(self.order))

    def test_nach_nachziehen_naechster_markt_weiter(self):
        a = maerkte.FEST[0]
        self.index_fertig(fremd.MARKT, wann=self.clock[0] - historie.NACHZIEH_ALTER)
        self.maerkte_zweig({a: ta.tab(a)})
        self.index_fertig(a, wann=self.clock[0] - historie.NACHZIEH_ALTER - 5)
        self.assertEqual(self.run_(), "weiter")
        self.assertIn(f"Historie: {fremd.MARKT} fertig – nächster offener Markt {a}, Kette geht weiter.", self.logs)

    def test_hauptrange_offen_geht_vor(self):
        a = maerkte.FEST[0]
        self.index_fertig(fremd.MARKT, wann=self.clock[0] - historie.NACHZIEH_ALTER)
        self.maerkte_zweig({a: ta.tab(a)})                                               # a: 7d nie fertig -> offen
        self.assertEqual(historie.waehle_markt(self.api, "7d", self.clock[0], self.logs.append)[0], a)
        self.run_()
        self.assertIn(f"Historie: Markt {a} (unser Markt ist fertig).", self.logs)       # offene Haupt-range vor dem Nachziehen
        self.assertFalse([z for z in self.logs if z.startswith("Historie: Nachziehen")])


if __name__ == "__main__":
    unittest.main()
