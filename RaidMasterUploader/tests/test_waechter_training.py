"""AUFTRAG WAECHTER-TRAIN1 (Nutzer 08.12. 00:19/00:22, Supervisor 45e2b356 / d51a41a7 / 44ee1bed): zweiter Trainingslauf für die Frage des Wächters.
Prüft Fälle und Ausgänge, die Trennung Lern/Prüf, q* mit Sicherheitsmarge, die Zwischenregel (nur senken), die Kennzahlen und Regel E, den eigenen
Zweig, die Speichergrenze, den Workflow und den Anstoss durch den Wächter (Fenster, nie neben dem Marktwert-Training)."""
from __future__ import annotations

import calendar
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
import hist_waechter as hw  # noqa: E402
import test_hist_waechter as thw  # noqa: E402
import training  # noqa: E402
import waechter_training as wt  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

H, TAG = 3600, 86400
T0 = 1796000400 - 1796000400 % H


def reihe(punkte):
    """[(Stunde, min, Menge)] -> [(t, min, Menge)]"""
    return [(T0 + h * H, m, q) for h, m, q in punkte]


def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(t))


def bins(*eintraege):
    """(k, n, Liste der Renditen je Hälfte) -> {k: [n, Σr, Σr², ja, verkauft]}"""
    out = {}
    for k, n, rs in eintraege:
        werte = [rs[i % len(rs)] for i in range(n)]
        out[k] = [n, sum(werte), sum(r * r for r in werte), 0, n]
    return out


class Ausgang(unittest.TestCase):
    def aus(self, punkte, s=100, tage=3, dep=0.1):
        r = reihe(punkte)
        return wt.ausgang([x[0] for x in r], [x[1] for x in r], [x[2] for x in r], 0, s, tage, dep)

    def test_verkauf_wenn_billigstes_verschwindet(self):
        a, g = self.aus([(0, 50, 5), (1, 100, 5), (2, 120, 5)])
        self.assertEqual((a, round(g, 4)), ("verkauft", 0.95))                         # 5 % Gebühr, Einzahlung zurück

    def test_verkauf_wenn_menge_beim_billigsten_sinkt(self):
        self.assertEqual(self.aus([(0, 50, 5), (1, 100, 5), (2, 100, 4)])[0], "verkauft")

    def test_kein_beleg_wenn_billigstes_unter_unserem_preis(self):
        punkte = [(0, 50, 5)] + [(h, 90 + (h % 2) * 5, 5) for h in range(1, 75)]        # min 90/95 < s 100: wir wären nicht die Billigsten
        a, g = self.aus(punkte)
        self.assertEqual(a, "nicht")
        self.assertAlmostEqual(g, 0.95 * 90 / 100 - 0.3)                             # Markt bei t + 72 Std. (90), 3 verlorene Einzahlungen

    def test_nicht_verkauft_bei_gleichem_billigstem_und_gleicher_menge(self):
        a, g = self.aus([(0, 50, 5)] + [(h, 100, 5) for h in range(1, 75)])
        self.assertEqual((a, round(g, 4)), ("nicht", 0.65))

    def test_stunden_mit_min_bis_p_zaehlen_nicht(self):
        # das gekaufte Angebot (50) bleibt in der Geschichte stehen -> weder Beleg noch Deckung -> unbekannt (nicht "nein")
        self.assertEqual(self.aus([(0, 50, 5)] + [(h, 50, 5) for h in range(1, 75)]), ("unbekannt", None))
        # ab Stunde 10 ist es weg: Verkauf belegt
        punkte = [(0, 50, 5)] + [(h, 50, 5) for h in range(1, 10)] + [(10, 100, 5), (11, 130, 5)]
        self.assertEqual(self.aus(punkte)[0], "verkauft")

    def test_luecke_ueber_2_std_kein_beleg(self):
        punkte = [(0, 50, 5), (1, 100, 5), (4, 120, 5)] + [(h, 80, 5) for h in range(5, 75)]
        self.assertEqual(self.aus(punkte)[0], "nicht")

    def test_verlorene_einzahlungen_bis_zum_verkauf(self):
        punkte = [(0, 50, 5)] + [(h, 90, 5) for h in range(1, 30)] + [(30, 100, 5), (31, 110, 5)]
        a, g = self.aus(punkte)
        self.assertEqual(a, "verkauft")
        self.assertAlmostEqual(g, 0.95 - 0.1)                                          # 1 Auktion à 24 Std. abgelaufen

    def test_kurze_reihe_unbekannt(self):
        self.assertEqual(self.aus([(0, 50, 5)] + [(h, 90, 5) for h in range(1, 40)]), ("unbekannt", None))

    def test_ja_braucht_mindestgewinn(self):
        self.assertTrue(wt.ist_ja("verkauft", 0.95, 0.79))                             # 0,95 ≥ 1,2 × 0,79 = 0,948
        self.assertFalse(wt.ist_ja("verkauft", 0.95, 0.80))
        self.assertFalse(wt.ist_ja("nicht", 0.95, 0.5))


class Faelle(unittest.TestCase):
    def setUp(self):
        self.pm = {"von": 0, "bis": 0, "teil": 10 ** 9}                               # alles Lern-Item, Fenster leer -> jeder Fall "lern"
        self.iid = next(i for i in range(1, 100) if not wt.pruef_item(i, self.pm))

    def test_wert_ohne_den_punkt_selbst(self):
        r = reihe([(0, 1000, 5), (1, 1000, 5), (12, 600, 5), (24, 400, 5)])
        f = [x for x in wt.faelle_item(self.iid, r, "metal", pm=self.pm) if x[3] == 400]
        self.assertEqual(len(f), 1)
        tl, zelle, q, p, w, a, g = f[0]
        self.assertEqual((tl, zelle, p, w, q), ("lern", ("metal", "duenn", "1s-1g"), 400, 800, 0.5))   # Median von 1000/600, nicht 600

    def test_schranken_der_heutigen_regel(self):
        def mit(p):
            r = reihe([(0, 1000, 5), (1, 1000, 5), (24, p, 5)])
            return [x for x in wt.faelle_item(self.iid, r, "ohne", pm=self.pm) if x[3] == p]
        self.assertEqual(len(mit(99)), 0)                                              # unter 1s
        self.assertEqual(len(mit(99 + 1)), 1)
        self.assertEqual(len(mit(1001)), 0)                                            # über dem Wert
        self.assertEqual(len(mit(1000)), 1)
        r = reihe([(0, 2000, 5), (1, 2000, 5), (24, 199, 5)])
        self.assertEqual([x for x in wt.faelle_item(self.iid, r, "ohne", pm=self.pm) if x[3] == 199], [])   # unter 10 % vom Wert
        r = reihe([(0, 2000, 5), (1, 2000, 5), (24, 200, 5)])
        self.assertEqual(len([x for x in wt.faelle_item(self.iid, r, "ohne", pm=self.pm) if x[3] == 200]), 1)

    def test_fenster_muss_gefuellt_sein(self):
        r = reihe([(1, 1000, 5), (2, 1000, 5), (24, 400, 5)])                         # erster Punkt nach t − 24 Std.
        self.assertEqual(wt.faelle_item(self.iid, r, "ohne", pm=self.pm), [])

    def test_tage_je_warengruppe(self):
        punkte = [(0, 1000, 5), (1, 1000, 5), (24, 400, 5)] + [(h, 900, 5) for h in range(25, 75)]
        r = reihe(punkte)
        alt = dict(wt.TAGE_JE_KLASSE)
        try:
            self.assertEqual([x[5] for x in wt.faelle_item(self.iid, r, "herb", pm=self.pm) if x[3] == 400], ["unbekannt"])   # 3 Tage: zu kurz
            wt.TAGE_JE_KLASSE["herb"] = 2
            self.assertEqual([x[5] for x in wt.faelle_item(self.iid, r, "herb", pm=self.pm) if x[3] == 400], ["nicht"])
        finally:
            wt.TAGE_JE_KLASSE.clear()
            wt.TAGE_JE_KLASSE.update(alt)

    def test_lage_und_band(self):
        self.assertEqual([wt.lage(d) for d in (1, 3, 4, 11, 12, 99)], ["duenn", "duenn", "mittel", "mittel", "dicht", "dicht"])
        self.assertEqual([wt.band(w) for w in (99, 100, 9999, 10_000, 99_999, 100_000)], ["<1s", "1s-1g", "1s-1g", "1g-10g", "1g-10g", ">10g"])


class Trennung(unittest.TestCase):
    def test_pruef_und_lern_getrennt(self):
        pm = {"von": 100 * TAG, "bis": 102 * TAG, "teil": 2}
        p = next(i for i in range(1, 100) if wt.pruef_item(i, pm))
        lrn = next(i for i in range(1, 100) if not wt.pruef_item(i, pm))
        self.assertEqual([wt.teil(p, t, 3, pm) for t in (99 * TAG, 100 * TAG, 102 * TAG - 1, 102 * TAG)], [None, "pruef", "pruef", None])
        self.assertEqual([wt.teil(lrn, t, 3, pm) for t in (100 * TAG - 1, 100 * TAG, 105 * TAG - 1, 105 * TAG)], ["lern", None, None, "lern"])

    def test_feste_pruefmenge_version_1(self):
        pm = wt.PRUEFMENGE_W
        self.assertEqual((pm["version"], time.strftime("%Y-%m-%d %H:%M", time.gmtime(pm["von"])),
                          time.strftime("%Y-%m-%d %H:%M", time.gmtime(pm["bis"])), pm["teil"]), (1, "2026-12-02 00:00", "2026-12-04 00:00", 2))
        anteil = sum(wt.pruef_item(i) for i in range(1, 30001)) / 30000
        self.assertAlmostEqual(anteil, 0.5, delta=0.02)


class Lernen(unittest.TestCase):
    def test_q_stern_erstes_verfehlendes_zwanzigstel(self):
        b = bins((8, 100, [0.5]), (10, 100, [0.5]), (14, 100, [0.1]), (16, 100, [0.5]))
        self.assertEqual(wt.q_stern(b), 0.65)                                          # Untergrenze von 0,65–0,70
        self.assertEqual(wt.q_stern(bins((8, 100, [0.5]), (12, 100, [0.5]))), 0.6)    # alle erfüllt -> Obergrenze des höchsten

    def test_zu_kleine_zwanzigstel_zaehlen_nicht(self):
        b = bins((8, 100, [0.5]), (9, wt.BIN_MIN_N - 1, [-0.5]), (12, 100, [0.5]))
        self.assertEqual(wt.q_stern(b), 0.6)
        self.assertIsNone(wt.q_stern(bins((8, wt.BIN_MIN_N - 1, [0.5]))))

    def test_unterstes_verfehlt_ueber_der_schwelle_nicht_belegt(self):
        self.assertIsNone(wt.q_stern(bins((19, 500, [0.0]))))                          # sagt nichts über q ≤ 0,5
        self.assertEqual(wt.q_stern(bins((9, 500, [0.0]))), 0.4)                       # ≤ 0,5: belegt "dort nicht kaufen"

    def test_sicherheitsmarge(self):
        b = bins((10, 100, [-0.5, 1.0]), (12, 100, [0.5]))                             # Mittel 0,25 ≥ 0,2, untere Grenze < 0,2
        self.assertEqual(wt.q_stern(b, 0.0), 0.6)
        self.assertEqual(wt.q_stern(b), 0.45)
        w = wt.zelle_werte(b)
        self.assertEqual((w["q_punkt"], w["q_stern"], w["marge"], w["n"], w["n_kauf"]), (0.6, 0.45, 0.15, 200, 0))

    def test_ebenen_und_rueckfall(self):
        lern = {}
        for (kl, lg, bd), n in ((("metal", "dicht", "1s-1g"), 300), (("herb", "dicht", "1s-1g"), 50)):
            for k, b in bins((8, n, [0.5]), (16, n, [0.0])).items():
                lern[((kl, lg, bd), k)] = b
        g = wt.lernen(lern)
        self.assertEqual(set(g["zellen"]), {"metal|dicht|1s-1g"})                       # herb: < ZELLE_MIN_N
        self.assertEqual(wt.quelle(g, ("herb", "dicht", "1s-1g"))[0], "lage_band")
        self.assertEqual(wt.quelle(g, ("herb", "mittel", "1s-1g"))[0], "band")
        self.assertEqual(wt.quelle(g, ("herb", "mittel", "1g-10g"))[0], "alle")
        self.assertEqual(g["zellen"]["metal|dicht|1s-1g"]["q_stern"], 0.75)

    def test_zwischenregel_nur_senken(self):
        g = {"zellen": {"a|dicht|1s-1g": {"q_stern": 0.3}, "b|dicht|1s-1g": {"q_stern": 0.7}}, "ebenen": {"lage_band": {}, "band": {}, "alle": {}}}
        self.assertEqual(wt.grenze(g, ("a", "dicht", "1s-1g")), 0.3)
        self.assertEqual(wt.grenze(g, ("b", "dicht", "1s-1g")), wt.SCHWELLE_HEUTE)       # nie über 0,50
        self.assertEqual(wt.grenze(g, ("b", "dicht", "1s-1g"), deckel=False), 0.7)    # nur Auskunft
        self.assertEqual(wt.grenze(g, ("c", "dicht", "1s-1g")), wt.SCHWELLE_HEUTE)       # ohne Wissen: heutige Regel


class Messen(unittest.TestCase):
    Z = ("x", "dicht", "1s-1g")

    def test_genau_0_50_wird_gekauft(self):
        pruef = {(self.Z, 50): [1, 0, 0, 1, 100, 50.0, 1], (self.Z, 51): [1, 0, 0, 1, 100, 50.0, 1]}
        k = wt.kennzahlen(pruef, lambda z: 0.5)
        self.assertEqual((k["kaeufe"], k["gold"], k["gewinn"], k["je_gold"]), (1, 100, 50, 0.5))

    def test_regel_e(self):
        def m(hj, hg, nj, ng, gruppen=None):
            return {"heute": {"kaeufe": 10, "anteil_ja": hj, "je_gold": hg}, "gelernt": {"kaeufe": 8, "anteil_ja": nj, "je_gold": ng},
                    "gruppen": gruppen or {}}
        self.assertTrue(wt.regel_e(m(0.70, 0.30, 0.71, 0.31))[0])
        self.assertFalse(wt.regel_e(m(0.70, 0.30, 0.7019, 0.31))[0])                  # Anteil "ja" < 0,2 Punkte besser
        self.assertFalse(wt.regel_e(m(0.70, 0.30, 0.71, 0.3019))[0])
        schlecht = {"band:1g-10g": {"heute": {"kaeufe": 500, "je_gold": 0.30}, "gelernt": {"kaeufe": 400, "je_gold": 0.294}}}
        self.assertFalse(wt.regel_e(m(0.70, 0.30, 0.71, 0.31, schlecht))[0])
        klein = {"band:1g-10g": {"heute": {"kaeufe": 499, "je_gold": 0.30}, "gelernt": {"kaeufe": 400, "je_gold": 0.2}}}
        self.assertTrue(wt.regel_e(m(0.70, 0.30, 0.71, 0.31, klein))[0])

    def test_kandidat_ohne_deckel_betrieb_mit_deckel(self):
        z2 = ("y", "dicht", "1s-1g")
        pruef = {(self.Z, 40): [3, 1, 0, 3, 400, 300.0, 4], (self.Z, 65): [5, 0, 0, 5, 650, 400.0, 5], (z2, 65): [1, 1, 0, 1, 130, 10.0, 2]}
        g = {"zellen": {"x|dicht|1s-1g": {"q_stern": 0.7}, "y|dicht|1s-1g": {"q_stern": 0.3}},
             "ebenen": {"lage_band": {"dicht|1s-1g": {"q_stern": 0.6}}, "band": {"1s-1g": {"q_stern": 0.6}}, "alle": {"*": {"q_stern": 0.65}}}}
        m = wt.messen(pruef, g)
        self.assertEqual(m["gelernt"]["kaeufe"], 4)                                    # mit Deckel: x nur bis 0,50, y bis 0,30
        self.assertEqual(m["ohne_deckel"]["kaeufe"], 9)                                # Kandidat: x bis 0,70 (65 gekauft), y bis 0,30
        k = wt.kandidat(g, m)
        self.assertEqual((k["zellen"], k["band"], k["alle"], k["im_spiel"]), ({"x|dicht|1s-1g": 0.7, "y|dicht|1s-1g": 0.3}, {"1s-1g": 0.6}, 0.65, False))
        self.assertEqual(k["mehr"], {"kaeufe": 9 - 4, "ja": 8 - 3, "gewinn": 700 - 300})  # heute: nur (x, 0,40)
        self.assertEqual(k["heute"]["kaeufe"], 4)
        self.assertIsInstance(k["besser_regel_e"], bool)
        self.assertEqual(m["gruppen"]["klasse:x"]["kandidat"]["kaeufe"], 9)
        b = wt.betrieb_aus(g)                                                           # Spiel: nie über 0,50
        self.assertEqual((b["zellen"], b["lage_band"], b["band"], b["alle"]),
                         ({"x|dicht|1s-1g": 0.5, "y|dicht|1s-1g": 0.3}, {"dicht|1s-1g": 0.5}, {"1s-1g": 0.5}, 0.5))

    def test_verpasste_schnaeppchen(self):
        z2 = ("y", "dicht", "1s-1g")
        pruef = {(self.Z, 40): [3, 1, 0, 3, 400, 300.0, 4], (z2, 40): [2, 0, 0, 2, 200, 150.0, 2]}
        g = {"zellen": {"y|dicht|1s-1g": {"q_stern": 0.3}}, "ebenen": {"lage_band": {}, "band": {}, "alle": {}}}
        m = wt.messen(pruef, g)
        self.assertEqual(m["verpasst"], {"ja": 2, "gewinn": 150, "kaeufe": 2})
        self.assertEqual(m["gruppen"]["klasse:y"]["gelernt"]["kaeufe"], 0)


class ImJob(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.logs: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def daten(self):
        start = wt.PRUEFMENGE_W["von"] - 3 * TAG
        block = {}
        for iid in range(1, 41):
            ser = []
            for k in range(8 * 24):
                m = 400 if k % 29 == 7 else 1000 + (k % 3) * 100                       # ab und zu ein Schnäppchen, sonst Wechsel 1000/1100/1200
                ser.append({"t": iso(start + k * H), "min": m, "quantity": 20 - (k % 4)})
            block[str(iid)] = {"7d": {"series": ser, "range": "7d"}, "30d": {"item": {"name": "Gegenstand"}}}
        self.gh.refs[wt.ZWEIG_HIST] = self.api.commit("H", self.api.make_tree({"index.json": self.api.blob(b"{}"),
                                                                              "h/0000.json.gz": self.api.blob(gzip.compress(json.dumps(block).encode()))}))
        kl = {"format": 1, "gelesen": 0, "items": {str(i): "metal" for i in range(1, 21)}}
        self.gh.refs[training.ZWEIG] = self.api.commit("T", self.api.make_tree({training.KLASSEN_DATEI: self.api.blob(json.dumps(kl).encode())}))

    def test_lauf_eigener_zweig_nur_lesen_sonst(self):
        self.daten()
        vorher = (self.gh.refs[wt.ZWEIG_HIST], self.gh.refs[training.ZWEIG])
        r = wt.lauf(self.api, clock=lambda: float(wt.PRUEFMENGE_W["bis"] + 5 * TAG), log=self.logs.append)
        self.assertIn(r, ("gerechnet", "uebernommen"))
        self.assertEqual((self.gh.refs[wt.ZWEIG_HIST], self.gh.refs[training.ZWEIG]), vorher)   # Geschichte und Marktwert-Training unberührt
        c = self.gh.commits[self.gh.refs[wt.ZWEIG]]
        self.assertEqual(set(self.gh.trees[c["tree"]]), {wt.DATEI})
        roh = self.gh.blobs[self.gh.trees[c["tree"]][wt.DATEI]]
        d = json.loads(roh)
        self.assertEqual(d["format"], 1)
        self.assertEqual(d["zahl"]["items"], 40)
        self.assertGreater(d["zahl"]["lern"], 0)
        self.assertGreater(d["zahl"]["pruef"], 0)
        self.assertEqual(d["pruefmenge"]["version"], 1)
        self.assertEqual(d["parameter"]["schwelle_heute"], 0.5)
        self.assertIsInstance(d["uebernommen"], bool)
        self.assertEqual(d["betrieb"] is not None, d["uebernommen"])
        self.assertFalse(d["kandidat"]["im_spiel"])
        for wert in list((d["betrieb"] or {}).get("zellen", {}).values()) + list((d["betrieb"] or {}).get("band", {}).values()):
            self.assertLessEqual(wert, 0.5)                                             # Betrieb nie über der heutigen Schwelle
        self.assertIn("Wächter-Training Kandidat (Testumgebung, nicht im Spiel)", "\n".join(self.logs))
        self.assertNotIn(b"Gegenstand", roh)                                           # keine Namen
        text = "\n".join(self.logs)
        for z in ("Wächter-Training: 40 Items", "Wächter-Training Prüfmenge: heute (50 %)", "Wächter-Training Laufzeit"):
            self.assertIn(z, text)
        # WT-ZEITEN: Laufzeit und Speicher je Teil, Summe = Gesamtdauer (bis aufs Schreiben)
        self.assertEqual(set(d["teile"]), {"vorlauf", "uploads", "reihen_und_lernen", "schiedsrichter"})   # Datei sortiert die Schlüssel
        self.assertTrue(all(set(v) == {"s", "mb"} for v in d["teile"].values()))
        self.assertTrue(any(x.startswith("Wächter-Training Teile: vorlauf ") and "uploads" in x and "schiedsrichter" in x for x in self.logs))

    def test_teile_zeiten_genau(self):
        self.daten()
        uhr = iter(float(x) for x in (0, 2, 7, 22, 25, 30, 30, 30, 30, 30))
        wt.lauf(self.api, clock=lambda: next(uhr), log=self.logs.append)
        d = json.loads(self.gh.blobs[self.gh.trees[self.gh.commits[self.gh.refs[wt.ZWEIG]]["tree"]][wt.DATEI]])
        self.assertEqual({k: v["s"] for k, v in d["teile"].items()}, {"vorlauf": 2.0, "uploads": 5.0, "reihen_und_lernen": 15.0, "schiedsrichter": 3.0})

    def test_lauf_ohne_geschichte(self):
        r = wt.lauf(self.api, clock=lambda: float(T0), log=self.logs.append)
        self.assertEqual(r, "gerechnet")
        d = json.loads(self.gh.blobs[self.gh.trees[self.gh.commits[self.gh.refs[wt.ZWEIG]]["tree"]][wt.DATEI]])
        self.assertEqual((d["zahl"]["items"], d["uebernommen"], d["betrieb"]), (0, False, None))

    def test_run_speicher_und_fehlende_umgebung(self):
        self.assertEqual(wt.run({}, log=self.logs.append, grenze_setzen=False), "fehler")
        alt = wt.lauf

        def voll(*a, **k):
            raise MemoryError()
        wt.lauf = voll
        try:
            self.assertEqual(wt.run({"DATEN_REPO": "a/b", "DATEN_TOKEN": "x"}, log=self.logs.append, grenze_setzen=False), "speicher")
        finally:
            wt.lauf = alt
        self.assertIn("Wächter-Training ABGEBROCHEN: Speicher knapp", "\n".join(self.logs))
        self.assertNotIn("x", "".join(z for z in self.logs if "ABGEBROCHEN" not in z))


class Takt(unittest.TestCase):
    def erg(self, ja, gold, ueb):
        # Kennzahlen des KANDIDATEN (ohne Deckel); die gelernte Regel mit Deckel zählt für den Takt nicht (Entscheid 01:04)
        return {"messung": {"ohne_deckel": {"anteil_ja": ja, "je_gold": gold}, "gelernt": {"anteil_ja": 0.0, "je_gold": 0.0}}, "uebernommen": ueb}

    def test_anlauf_bis_aufgeholt_dann_wechsel_bleibt(self):
        alt = {}
        folge = [(0.70, 0.30, False),
                 (0.73, 0.34, False),                                                   # Änderung 4 Punkte
                 (0.735, 0.345, False),                                                 # 1 ruhiger Lauf
                 (0.738, 0.348, False)]                                                 # 2. ruhiger Lauf -> aufgeholt, auch OHNE Übernahme (8b)
        modi = []
        for i, (ja, g, u) in enumerate(folge):
            alt = dict(alt, **wt.takt(alt, self.erg(ja, g, u), 1000 + i))
            modi.append(alt["modus"])
        self.assertEqual(modi, ["anlauf"] * 3 + ["wechsel"])
        self.assertEqual((alt["erste_uebernahme"], alt["aufgeholt"]), (None, 1003))
        alt2 = dict({}, **wt.takt({}, self.erg(0.7, 0.3, True), 7))
        self.assertEqual(alt2["erste_uebernahme"], 7)                                  # wird weiter berichtet
        alt = dict(alt, **wt.takt(alt, self.erg(0.5, 0.1, False), 2000))               # danach starke Änderung: bleibt Wechsel
        self.assertEqual((alt["modus"], alt["aufgeholt"]), ("wechsel", 1003))

    def test_grenze_1_punkt_und_ohne_kaeufe(self):
        alt = {"kennzahlen_verlauf": [{"anteil_ja": 0.70, "je_gold": 0.30}, {"anteil_ja": 0.70, "je_gold": 0.30}]}
        self.assertEqual(wt.takt(alt, self.erg(0.71, 0.30, False), 5)["modus"], "anlauf")   # genau 1 Punkt: nicht < 1
        self.assertEqual(wt.takt(alt, self.erg(0.7099, 0.30, False), 5)["modus"], "wechsel")
        self.assertEqual(wt.takt(alt, self.erg(None, None, False), 5)["modus"], "anlauf")
        v = wt.takt({"kennzahlen_verlauf": [{"anteil_ja": 0.1, "je_gold": 0.1}] * 20}, self.erg(0.1, 0.1, False), 5)["kennzahlen_verlauf"]
        self.assertEqual(len(v), wt.VERLAUF_MAX)

    def test_lauf_fuehrt_takt_weiter(self):
        job = ImJob("test_lauf_ohne_geschichte")
        job.setUp()
        try:
            for i in range(2):
                wt.lauf(job.api, clock=lambda: float(T0 + i), log=job.logs.append)
            d = json.loads(job.gh.blobs[job.gh.trees[job.gh.commits[job.gh.refs[wt.ZWEIG]]["tree"]][wt.DATEI]])
            self.assertEqual((d["modus"], len(d["kennzahlen_verlauf"])), ("anlauf", 2))
            self.assertIn("Wächter-Training Takt: Anlauf stündlich", "\n".join(job.logs))
            self.assertEqual(hw.wt_modus(job.api), "anlauf")
        finally:
            job.tearDown()


class Workflow(unittest.TestCase):
    def test_yml(self):
        import yaml
        w = yaml.safe_load(open(os.path.join(HERE, "zentral", "waechter_training.yml"), encoding="utf-8"))
        self.assertEqual(set(w[True]), {"workflow_dispatch"})                          # nur Anstoss, kein schedule
        self.assertEqual(w["concurrency"], {"group": "waechter-training", "cancel-in-progress": False})
        self.assertEqual(w["permissions"], {"contents": "read"})
        job = w["jobs"]["trainieren"]
        self.assertEqual(job["timeout-minutes"], 30)
        self.assertEqual(job["steps"][-1]["run"], "python3 rm/RaidMasterUploader/zentral/waechter_training.py")
        self.assertEqual(job["steps"][0]["with"]["ref"], "RAIDMASTER_COMMIT")


class Anstoss(unittest.TestCase):
    """Der Wächter stösst das Wächter-Training nur im Fenster 2 Std. nach dem Marktwert-Training an, nie neben ihm."""
    W = "waechter_training.yml"
    tearDown, zustand = thw.Lauf.tearDown, thw.Lauf.zustand

    def job(self, w_runs=None, w_ok=None, t_runs=None):
        return thw.FakeJob({"historie.yml": [thw.run("in_progress", self.t - 60)], self.W: w_runs or [], "training.yml": t_runs or []},
                           {"ahledger.yml": 10 ** 10, "training.yml": 10 ** 10, self.W: self.t - 5 * H if w_ok is None else w_ok})

    def setUp(self):
        thw.Lauf.setUp(self)
        self.t = calendar.timegm((2026, 12, 8, 1, 0, 0))
        self.modus("wechsel")

    def modus(self, m):
        if m is None:
            self.gh.refs.pop(hw.ZWEIG_WT, None)
            return
        self.gh.refs[hw.ZWEIG_WT] = self.api.commit("W", self.api.make_tree({hw.DATEI_WT: self.api.blob(json.dumps({"format": 1, "modus": m}).encode())}))

    def test_anlauf_stuendlich_ausser_marktwert_stunden(self):
        for m in ("anlauf", None, "unsinn"):                                            # ohne/unbekannte Datei = Anlauf
            self.modus(m)
            for stunde, minute, soll in ((0, 7, True), (1, 7, True), (2, 57, True), (2, 58, False), (3, 7, False), (3, 50, False), (4, 7, True),
                                         (23, 7, False), (22, 37, True)):
                t = calendar.timegm((2026, 12, 8, stunde, minute, 0))
                job = self.job(w_ok=t - 2 * H)
                erg = hw.lauf(job, self.api, "main", "7d", t, self.logs.append)
                self.assertEqual(erg[self.W], "anstossen" if soll else "nichts", (m, stunde, minute))
                self.gh.refs.pop(hw.ZWEIG, None)
            self.assertEqual(hw.wt_modus(self.api), "anlauf")
        # im Anlauf: Erfolg in Stunde 0 -> Stunde 1 ist ein neues Fenster
        self.modus("anlauf")
        erg = hw.lauf(self.job(w_ok=calendar.timegm((2026, 12, 8, 0, 20, 0))), self.api, "main", "7d", calendar.timegm((2026, 12, 8, 1, 7, 0)),
                      self.logs.append)
        self.assertEqual(erg[self.W], "anstossen")

    def test_wechsel_nur_2_std_nach_marktwert(self):
        self.assertEqual(hw.wt_modus(self.api), "wechsel")
        for stunde, soll in ((0, False), (1, True), (2, True), (3, False), (4, False), (5, True), (6, True), (21, True)):
            t = calendar.timegm((2026, 12, 8, stunde, 7, 0))
            erg = hw.lauf(self.job(w_ok=t - 3 * H), self.api, "main", "7d", t, self.logs.append)
            self.assertEqual(erg[self.W], "anstossen" if soll else "nichts", stunde)
            self.gh.refs.pop(hw.ZWEIG, None)

    def test_fenster_beginn(self):
        st = (1, 5, 9, 13, 17, 21)
        self.assertEqual(hw.fenster_beginn(self.t + 26 * 60, st), self.t)
        self.assertEqual(hw.fenster_beginn(self.t + 3 * H + 59 * 60, st), self.t)
        self.assertEqual(hw.fenster_beginn(self.t + 4 * H, st), self.t + 4 * H)
        self.assertEqual(hw.fenster_beginn(self.t - 30 * 60, st), self.t - 4 * H)     # 00:30 -> Fenster 21:00 vom Vortag
        self.assertEqual(time.gmtime(self.t).tm_hour, 1)

    def test_im_fenster_anstossen_sonst_nichts(self):
        for minute, soll in ((0, True), (7, True), (109, True), (110, False), (200, False)):
            job = self.job()
            erg = hw.lauf(job, self.api, "main", "7d", self.t + minute * 60, self.logs.append)
            self.assertEqual(erg[self.W], "anstossen" if soll else "nichts", minute)
            self.assertEqual([a for a in job.anstoss if a[0] == self.W], [(self.W, "main", None)] if soll else [], minute)
            self.gh.refs.pop(hw.ZWEIG, None)

    def test_erfolg_seit_fenster_beginn_nichts(self):
        erg = hw.lauf(self.job(w_ok=self.t + 60), self.api, "main", "7d", self.t + 30 * 60, self.logs.append)
        self.assertEqual(erg[self.W], "nichts")
        erg = hw.lauf(self.job(w_ok=self.t - 60), self.api, "main", "7d", self.t + 60 * 60, self.logs.append)   # Erfolg vor dem Fenster
        self.assertEqual(erg[self.W], "anstossen")

    def test_nie_neben_dem_marktwert_training(self):
        job = self.job(t_runs=[thw.run("in_progress", self.t - 60)])
        erg = hw.lauf(job, self.api, "main", "7d", self.t + 10 * 60, self.logs.append)
        self.assertEqual(erg[self.W], "nichts")
        self.assertIn("Wächter Wächter-Training: nichts (Training läuft oder wartet)", "\n".join(self.logs))
        # umgekehrt: Marktwert-Training zu alt, aber das Wächter-Training läuft -> nicht anstossen
        job = thw.FakeJob({"historie.yml": [thw.run("in_progress", self.t)], self.W: [thw.run("in_progress", self.t)]},
                          {"ahledger.yml": 10 ** 10, "training.yml": self.t - 6 * H, self.W: 0})
        erg = hw.lauf(job, self.api, "main", "7d", self.t + 10 * 60, self.logs.append)
        self.assertEqual((erg["training.yml"], erg[self.W]), ("nichts", "nichts"))
        self.assertEqual(job.anstoss, [])

    def test_laeuft_schon_nichts_und_nie_aufgeben_im_fenster(self):
        erg = hw.lauf(self.job(w_runs=[thw.run("queued", self.t)]), self.api, "main", "7d", self.t + 5 * 60, self.logs.append)
        self.assertEqual(erg[self.W], "nichts")
        job = self.job(w_runs=[thw.run("completed", self.t + 60, self.t + 120, "failure")])
        hw.lauf(job, self.api, "main", "7d", self.t + 10 * 60, self.logs.append)
        hw.lauf(job, self.api, "main", "7d", self.t + 40 * 60, self.logs.append)
        st = self.zustand()["ablaeufe"][self.W]
        self.assertEqual((st["stufe"], len([a for a in job.anstoss if a[0] == self.W])), (1, 2))
        self.assertIn("Wächter-Training steht seit", self.zustand()["meldungen"][-1]["text"])
        hw.lauf(job, self.api, "main", "7d", self.t + 3 * H, self.logs.append)        # ausserhalb: kein Anstoss, Stufe bleibt
        self.assertEqual((self.zustand()["ablaeufe"][self.W]["stufe"], len([a for a in job.anstoss if a[0] == self.W])), (1, 2))
        job.e[self.W] = self.t + 3 * H + 60                                             # Erfolg (z. B. Hand-Anstoss) -> zurück, "läuft wieder"
        hw.lauf(job, self.api, "main", "7d", self.t + 3 * H + 30 * 60, self.logs.append)
        self.assertEqual(self.zustand()["ablaeufe"][self.W]["stufe"], 0)
        self.assertEqual(self.zustand()["meldungen"][-1]["text"], "Wächter-Training läuft wieder.")


if __name__ == "__main__":
    unittest.main()
