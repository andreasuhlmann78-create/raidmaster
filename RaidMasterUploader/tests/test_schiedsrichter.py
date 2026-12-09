"""AHL-ABSATZ-FILTER1 Weg 3 – Absatz-Schiedsrichter (ARBEIT-1150 Punkt 3): echte Ergebnisse aus saleObs.res gegen die Absatz-Vorhersage von AHledger und der
eigenen Messung (ahlAbsatzFilter) kurz vor dem Einstellen. Nur messen – im Ergebnis des Wächter-Trainings, nie im Gehirn."""
from __future__ import annotations

import calendar
import gzip
import json
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import schiedsrichter as sr  # noqa: E402
import verlauf  # noqa: E402
import waechter_training as wt  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

T = calendar.timegm((2026, 12, 8, 10, 0, 0))


def upload(res: dict, seller: dict | None = None, filt: dict | None = None) -> str:
    """AHSentinel.lua-Text wie SavedVariables (eine Zeile je Eintrag, Kommentare wie im Spiel)."""
    s = "AHSentinelDB = {\n"
    s += '["saleObs"] = {\n["pending"] = {\n[1] = {\n},\n},\n["res"] = {\n'
    for iid, zeilen in res.items():
        s += f"[{iid}] = {{\n" + "".join(f'"{z}", -- [{i + 1}]\n' for i, z in enumerate(zeilen)) + "},\n"
    s += "},\n},\n"
    s += '["seller"] = {\n["items"] = {\n'
    for iid, d in (seller or {}).items():
        s += f'[{iid}] = {{\n["price"] = 100,\n["duration"] = {d},\n["qty"] = 1,\n}},\n'
    s += "},\n},\n"
    s += '["ahlAbsatzFilter"] = {\n["zellen"] = {\n["misc/1s-1g"] = {\n["n"] = 20,\n},\n},\n["items"] = {\n'
    for iid, txt in (filt or {}).items():
        s += f'[{iid}] = "{txt}",\n'
    s += '},\n["v"] = 1,\n},\n["dbVersion"] = 4,\n}\n'
    return s


class Lesen(unittest.TestCase):
    def test_ergebnisse_dauern_verhaeltnisse(self):
        text = upload({10: [f"{T};v;2;-1;3600;100", f"{T};a;1;5;;120", f"{T};b;1;0;;99"], 11: []}, {10: 1, 11: 3, 12: 9},
                      {10: "20261207:4.000,20261208:2.500"})
        self.assertEqual(sr.ergebnisse(text), [(10, T, "v", 2, -1, 3600, 100), (10, T, "a", 1, 5, None, 120), (10, T, "b", 1, 0, None, 99)])
        self.assertEqual(sr.dauern(text), {10: 2, 11: 24})                                   # Stufe 9 unbekannt -> ausgelassen
        self.assertEqual(sr.verhaeltnisse(text), {10: {20261207: 4.0, 20261208: 2.5}})
        self.assertEqual(sr.ergebnisse("AHSentinelDB = {\n}\n"), [])

    def test_faelle_einstellzeit_und_doppelte(self):
        text = upload({10: [f"{T};v;2;-1;3600;100", f"{T};a;1;5;;120", f"{T};b;1;0;;99", f"{T};v;1;0;;100"], 20: [f"{T};a;1;0;;50"]}, {10: 1})
        fs, _v = sr.faelle([text, text])                                                       # gleiches Konto auf zwei Rechnern
        self.assertEqual(fs, [(10, T - 3600, 1, 2, -1, 2), (10, T - 2 * 3600, 0, 1, 5, 2),    # b und v ohne d fallen weg
                              (20, T - 24 * 3600, 0, 1, 0, 24)])                              # ohne Seller-Einstellung: 24 Std. (AHS-Standard)


class Rechnen(unittest.TestCase):
    def test_poisson(self):
        self.assertEqual(sr.p_verkauft(5, 0, 24), 1.0)
        self.assertAlmostEqual(sr.p_verkauft(24, 1, 1), 1 - math.exp(-1))
        self.assertAlmostEqual(sr.p_verkauft(48, 2, 1), 1 - math.exp(-2) * (1 + 2))
        self.assertEqual(sr.p_verkauft(0, 1, 24), 0.0)

    def test_bewerten(self):
        rows = {10: (100, 110, 7, 240), 11: (100, 110, 3, 0), 12: (100, 110, 5, None)}
        stand = (T - 7200, rows)
        fs = [(10, T - 3600, 1, 1, -1, 2),          # billigstes: k = 1, Absatz 24/Tag, 2 Std. -> p = 1 − e^−2
              (10, T - 3600, 0, 1, 5, 2),           # nicht billigstes: k = 1 + 7
              (11, T - 3600, 0, 1, 0, 24),          # kein Absatz -> p 0
              (12, T - 3600, 1, 1, 0, 24),          # Absatz unbekannt -> ohne_absatz
              (13, T - 3600, 1, 1, 0, 24),          # Item nicht im Stand
              (10, T + 1, 1, 1, 0, 2)]              # neuester Stand > 2 Std. vor dem Einstellen
        verh = {10: {20261208: 4.0}}
        e = sr.bewerten(fs, verh, lambda t: stand if t >= stand[0] else None)
        self.assertEqual((e["faelle"], e["bewertet"], e["ohne_stand"], e["ohne_absatz"]), (6, 3, 2, 1))
        p1 = 1 - math.exp(-2)
        p2 = sr.p_verkauft(24, 8, 2)
        a = e["ahledger_alle"]
        self.assertEqual((a["n"], a["richtig"]), (3, 1.0))
        self.assertAlmostEqual(a["brier"], round(((p1 - 1) ** 2 + p2 ** 2 + 0) / 3, 4))
        pe = sr.p_verkauft(6, 1, 2)                                                            # eigen = 24 ÷ 4
        self.assertEqual((e["eigen"]["n"], e["ahledger"]["n"]), (2, 2))                        # nur Item 10 hat ein Verhältnis
        self.assertAlmostEqual(e["eigen"]["brier"], round(((pe - 1) ** 2 + sr.p_verkauft(6, 8, 2) ** 2) / 2, 4))
        self.assertIn("Absatz-Schiedsrichter: 6 Fälle (3 mit Verlauf-Stand), beide Quellen 2", sr.zeile(e))
        self.assertIn("nicht im Gehirn", sr.zeile(e))

    def test_verhaeltnis_vom_vortag(self):
        rows = {10: (100, 110, 7, 240)}
        fs = [(10, T, 1, 1, -1, 2)]
        e = sr.bewerten(fs, {10: {20261207: 2.0}}, lambda t: (T - 60, rows))
        self.assertEqual(e["eigen"]["n"], 1)
        e = sr.bewerten(fs, {10: {20261206: 2.0}}, lambda t: (T - 60, rows))
        self.assertEqual(e["eigen"]["n"], 0)                                                   # älter als ein Tag: kein eigener Wert


class ImTraining(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.logs: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def test_lauf_misst_und_schreibt(self):
        stand = T - 7200
        items = {10: (110, 100, 7, 0, 0, 0, 0, 240)}
        self.gh.refs["verlauf"] = self.api.commit("V", self.api.make_tree({verlauf.pfad(stand): self.api.blob(verlauf.stunden_datei(stand, items, "ahledger"))}))
        text = upload({10: [f"{T};v;1;-1;3600;100", f"{T};a;1;5;;120"]}, {10: 1}, {10: "20261208:4.000"})
        self.gh.refs["main"] = self.api.commit("U", self.api.make_tree({"aktuell/PC-GEHEIM/forever/konto-1/AHSentinel.lua.gz":
                                                                       self.api.blob(gzip.compress(text.encode()))}))
        wt.lauf(self.api, clock=lambda: float(T), log=self.logs.append)
        d = json.loads(self.gh.blobs[self.gh.trees[self.gh.commits[self.gh.refs[wt.ZWEIG]]["tree"]][wt.DATEI]])
        a = d["absatz_schiedsrichter"]
        self.assertEqual((a["faelle"], a["bewertet"], a["eigen"]["n"]), (2, 2, 2))
        self.assertTrue(any(x.startswith("Absatz-Schiedsrichter: 2 Fälle (2 mit Verlauf-Stand), beide Quellen 2") for x in self.logs))
        self.assertNotIn("GEHEIM", json.dumps(d))
        self.assertNotIn("absatz", json.dumps(d.get("betrieb") or {}))                       # nie im Betrieb

    def test_fehler_haelt_training_nicht_auf(self):
        alt = sr.bewerten

        def kaputt(*a, **k):
            raise RuntimeError("x")
        sr.bewerten = kaputt
        try:
            self.gh.refs["main"] = "0" * 40
            self.assertIn(wt.lauf(self.api, clock=lambda: float(T), log=self.logs.append), ("gerechnet", "uebernommen"))
        finally:
            sr.bewerten = alt
        self.assertIn("Absatz-Schiedsrichter: nicht gerechnet (RuntimeError).", self.logs)


if __name__ == "__main__":
    unittest.main()
