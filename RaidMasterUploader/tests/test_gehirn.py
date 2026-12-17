"""GEHIRN-PLUS Stufe 2 (zentral/gehirn.py): P1 minBuyout, P2 Ziel 24–72 Std. später + "alt" = Nachbau A:GetMarketValue, P3 Gewicht nach Menge und
Alter, Vorhersage-Journal (speichern jetzt, messen später), Param.lua, Lernquellen-Auflage, gleiche Lage = gleiches Ergebnis (GEHIRN-SPRUNG1)."""
from __future__ import annotations

import gzip
import json
import os
import shutil
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
import gehirn  # noqa: E402
import verlauf  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402

H = 3600
D = 86400


def sv(hist: dict[int, list[tuple]], crlf=True) -> bytes:
    """AHSentinel.lua wie im Spiel (ohne Einrückung, CRLF): data[id].history = {{q, t, p[, u]}, …}. Zeilen (t, p[, q[, u]])."""
    z = ["AHSentinelDB = {", '["markets"] = {', "},", '["data"] = {']
    for iid, rows in hist.items():
        z += [f"[{iid}] = {{", '["history"] = {']
        for r in rows:
            t, p = r[0], r[1]
            q = r[2] if len(r) > 2 else 5
            u = len(r) > 3 and r[3]
            z += ["{", f'["q"] = {q},', f'["t"] = {t},', f'["p"] = {p},'] + (['["u"] = true,'] if u else []) + ["},"]
        z += ["},", '["name"] = "Testding",', "},"]
    z += ["},", "}"]
    return ("\r\n" if crlf else "\n").join(z).encode()


def tabelle(rows: dict[int, tuple], stand=T0) -> bytes:
    """rows: {id: (median, minBuyout, menge, med7, med30, absatz×10)} -> AHledger-Text (Felder nach Position)."""
    z = [f"AHL1|forever/pvp/horde/eu|{stand}|{len(rows)}"]
    for i, (med, mb, m, m7, m30, ax) in rows.items():
        z.append(f"{i}:{med}:{mb if mb is not None else ''}:{m}:{m7 if m7 is not None else ''}:{m30 if m30 is not None else ''}:::{ax}")  # tief30/hoch30 leer
    return ("\n".join(z) + "\n").encode()


class Bausteine(unittest.TestCase):
    def test_lies_history_mit_menge(self):
        h = gehirn.lies_history(sv({7: [(T0 + 2, 120, 3), (T0, 100, 1), (T0 + 1, 999, 1, True), (T0 + 3, 0, 1)], 8: []}))
        self.assertEqual(h, {7: [(T0, 100, 1), (T0 + 2, 120, 3)]})
        self.assertEqual(gehirn.lies_history(sv({7: [(T0, 100)]}, crlf=False)), {7: [(T0, 100, 5)]})

    def test_stundenwerte_median_je_stunde_und_fenster(self):
        t = T0 - T0 % H
        rows = [(t - 15 * D, 999, 1), (t + 10, 100, 1), (t + 20, 300, 2), (t + 30, 200, 3), (t + H + 5, 50, 4)]
        # Menge = die der Beobachtung mit dem Median-Preis (200 -> q 3), nicht die Summe (AHS (b)); 15 Tage alt fällt weg
        self.assertEqual(gehirn.stundenwerte(rows, t + 2 * H), [(t + 30, 200.0, 3), (t + H + 5, 50.0, 4)])
        self.assertEqual(gehirn.stundenwerte([(t, 100, -1)], t), [(t, 100.0, 99)])                      # unbekannte Menge -> 99
        # gerade Zahl (AHS 08:38): 10/12/20/30 -> Stundenwert 12 (unterer der beiden mittleren, KEIN Mittel 16) mit der Menge des 12er-Preises
        vier = [(t + 1, 30, 1), (t + 2, 12, 7), (t + 3, 20, 2), (t + 4, 10, 9)]
        self.assertEqual(gehirn.stundenwerte(vier, t + H), [(t + 4, 12.0, 7)])

    def test_marktwert_nach_ahs_f1(self):
        t = T0 - T0 % H
        self.assertIsNone(gehirn.marktwert([(t, 100, 5), (t + H, 100, 5)], t + 2 * H))     # < 3 Stundenwerte -> unbekannt
        # gleiche Zeit-Gewichte (alle in der neuesten Stunde nahe): 3 Werte 100/110/120 -> gewichteter Median 110
        rows = [(t + k * H, p, 5) for k, p in enumerate((100, 110, 120))]
        self.assertEqual(gehirn.marktwert(rows, t + 3 * H), 110)
        # Mondpreis 19'999 (Schnapszahl, > 3 × Median ohne Schnapszahlen 110) fällt weg; Lockangebot 50 (q 1 ≤ 2, < 0,6 × 110) fällt weg, ≥ 3 bleiben
        rows2 = rows + [(t + 3 * H, 19999, 5), (t + 4 * H, 50, 1)]
        self.assertEqual(gehirn.marktwert(rows2, t + 5 * H), 110)
        # > 3 × Median OHNE Schnapszahl bleibt drin (AHS (a)): Gewichte 0,5^(Alter/3 Tage): 100 (3 Std.) 0,9715, 110 0,9809, 120 0,9904, 1000 1,0
        # -> Summe 3,9429, Hälfte 1,9714; kumuliert 100: 0,9715, 110: 1,9525, 120: 2,9429 > Hälfte -> 120 (ohne 1000 wäre es 110)
        rows3 = rows + [(t + 3 * H, 1000, 5)]
        self.assertEqual(gehirn.marktwert(rows3, t + 3 * H), 120)
        # Halbwertszeit 3 Tage: alter Wert 100 (6 Tage alt, Gewicht 0,25), neue 200/200 (Gewicht 1) -> 200
        rows4 = [(t - 6 * D, 100, 5), (t - H, 200, 5), (t, 200, 5)]
        self.assertEqual(gehirn.marktwert(rows4, t), 200)

    def test_schnapszahl(self):
        for p, odd in ((9999, False), (19999, True), (19990, True), (19989, False), (19900, True), (29901, False), (10000, False)):
            self.assertEqual(gehirn.ist_schnapszahl(p), odd, p)

    def test_lock_unbekannte_menge_nie(self):
        t = T0 - T0 % H
        rows = [(t + k * H, p, 5) for k, p in enumerate((100, 110, 120))] + [(t + 3 * H, 50, -1)]
        # Menge unbekannt -> 99 -> kein Lockangebot -> 50 bleibt. Gewichte: 50 1,0; 100 0,97153; 110 0,98093; 120 0,99042 -> Hälfte 1,97144;
        # kumuliert 50: 1,0; 100: 1,97153 > Hälfte -> 100 (als Lockangebot entfernt wäre es 110)
        self.assertEqual(gehirn.marktwert(rows, t + 3 * H), 100)
        self.assertEqual(gehirn.marktwert(rows[:3] + [(t + 3 * H, 50, 1)], t + 3 * H), 110)       # Menge 1 -> Lockangebot raus

    def test_gewichteter_median_haelfte_genau(self):
        self.assertEqual(gehirn.gewichteter_median([(100, 1), (200, 1)]), 150)              # Gleichstand -> Mittel der beiden mittleren
        self.assertEqual(gehirn.gewichteter_median([(100, 1), (200, 3)]), 200)

    def test_ahl_merkmal_minbuyout_sonst_med7(self):
        _s, t = fremd.parse_table(tabelle({1: (500, 400, 3, 300, 250, 10), 2: (500, None, 3, 300, 250, 10), 3: (5, 4000, 1, 50, 50, 0)}), T0 + 60)
        self.assertEqual(gehirn.ahl_wert(t[1], set(), 1), 400)                            # minBuyout = Feld 3 (P1)
        self.assertEqual(gehirn.ahl_wert(t[2], set(), 2), 300)                            # ohne minBuyout -> med7
        self.assertEqual(gehirn.ahl_wert(t[3], {3}, 3), 50)                               # minBuyout unplausibel -> med7

    def test_prior_gewicht_menge_und_alter(self):
        # n 4, k 4 -> 0,5; Alter = h -> × 0,5 -> w 0,25: 0,25 × 100 + 0,75 × 200 = 175
        self.assertEqual(gehirn.prior(100, 4, 24 * H, 200, 4, 24 * H), (175.0, 0.25))
        self.assertEqual(gehirn.prior(None, 0, None, 200, 4, 24 * H), (200.0, 0.0))
        self.assertEqual(gehirn.prior(100, 2, 0, None, 4, 24 * H), (100.0, 1.0))
        self.assertEqual(gehirn.prior(None, 0, None, None, 4, 24 * H), (None, 0.0))

    def test_ziel_24_bis_72_std(self):
        rows = [(T0 + 23 * H, 1, 1), (T0 + 25 * H, 2, 1), (T0 + 30 * H, 3, 1)]
        self.assertEqual(gehirn.ziel(rows, T0), 2)
        self.assertIsNone(gehirn.ziel([(T0 + 73 * H, 9, 1)], T0))


class Stufe3b(unittest.TestCase):
    """GEHIRN-BESSER1 Stufe 3b (Startwerte Supervisor 05.12. 19:30): 0,1 × minBuyout + 0,9 × 24-Std.-Median, < 1s nur minBuyout, Klemme Band."""

    def t(self, mb, tief=None, hoch=None, menge=5, absatz=10, med7=150):
        return (200, mb, menge, med7, 160, tief, hoch, absatz)                          # Positionen wie parse_table

    def test_mischung_und_regeln(self):
        self.assertEqual(gehirn.ahl_3b(self.t(1000), set(), 1, 2000), 1900)             # 0,1 × 1000 + 0,9 × 2000
        self.assertEqual(gehirn.ahl_3b(self.t(99), set(), 1, 2000), 99)                 # unter 1s: nur minBuyout
        self.assertEqual(gehirn.ahl_3b(self.t(100), set(), 1, 2000), 1810)              # genau 1s: Mischung
        self.assertEqual(gehirn.ahl_3b(self.t(1000), set(), 1, None), 1000)             # ohne 24-Std.-Median: Stufe 2
        self.assertEqual(gehirn.ahl_3b(self.t(1000), {1}, 1, 2000), 2000)               # minBuyout unplausibel: nur Median
        self.assertEqual(gehirn.ahl_3b(None, set(), 1, 2000), None)                     # nicht in der Tabelle
        self.assertEqual(gehirn.ahl_3b(self.t(None), set(), 1, None), 150)              # Stufe 2 (med7)

    def test_klemme_band(self):
        self.assertEqual(gehirn.ahl_3b(self.t(1000, 1000, 1200), set(), 1, 2000), 1500)   # hoch30 × 1,25
        self.assertEqual(gehirn.ahl_3b(self.t(1000, 1200, 2000), set(), 1, 500), 900)     # 0,1 × 1000 + 0,9 × 500 = 550 -> tief30 × 0,75
        self.assertEqual(gehirn.ahl_3b(self.t(1000, 500, 3000), set(), 1, 2000), 1900)    # im Band: unverändert
        self.assertEqual(gehirn.ahl_3b(self.t(1000, 3000, 1000), set(), 1, 2000), 1900)   # Band unsinnig (tief > hoch): keine Klemme

    def test_duenn(self):
        self.assertTrue(gehirn.duenn(self.t(1, menge=4, absatz=50)))                    # 4 Stück < 5/Tag
        self.assertFalse(gehirn.duenn(self.t(1, menge=5, absatz=50)))
        self.assertFalse(gehirn.duenn(self.t(1, menge=4, absatz=None)))
        self.assertFalse(gehirn.duenn(None))

    def test_median24_fenster(self):
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        try:
            api = daten.GitHubAPI(gh.repo, TOKEN)
            t = T0 - T0 % H
            vf = {}
            for dt, mb in ((-24 * H, 1), (-23 * H, 100), (-H, 300), (0, 200), (H, 9999)):
                _s, items = fremd.parse_table(tabelle({7: (1, mb, 1, 1, 1, 1)}, t + dt), t + 2 * H)
                vf[verlauf.pfad(t + dt)] = api.blob(verlauf.stunden_datei(t + dt, items, "zentral"))
            self.assertEqual(gehirn.median24(api, vf, t), {7: 200})                        # 100, 300, 200 -> 200
        finally:
            daten.urllib.request.urlopen = orig

    def test_schatten_messung(self):
        t = T0 - T0 % H
        tab = [200, 150, 5, 150, 160, None, None, 10, 0]
        hilft = {str(i): [100, 100, 3, 0, 150, tab, 190] for i in range(1, 301)}        # ohne 3b 150, mit 3b 190, Ziel 200
        hist = {i: [(t + 30 * H, 200, 5)] for i in range(1, 301)}
        p = gehirn.messen({"runden": {str(t): hilft}}, hist, t + 40 * H)
        self.assertEqual(p["stufe_3b"]["faelle"], 300)
        self.assertTrue(p["stufe_3b"]["urteil"].startswith("hilft (Median "), p["stufe_3b"])
        self.assertLess(p["stufe_3b"]["mit_median"], p["stufe_3b"]["ohne_median"])
        self.assertEqual(p["neu_median"], p["stufe_3b"]["mit_median"])                  # "neu" im Betrieb = mit 3b
        schadet = {str(i): [100, 100, 3, 0, 200, tab, 150] for i in range(1, 301)}
        p = gehirn.messen({"runden": {str(t): schadet}}, hist, t + 40 * H)
        self.assertTrue(p["stufe_3b"]["urteil"].startswith("schadet ("), p["stufe_3b"])
        alte = {str(i): [100, 100, 3, 0, 150] for i in range(1, 301)}                     # Runden vor 3b zählen nicht in die Schatten-Messung
        p = gehirn.messen({"runden": {str(t): alte}}, hist, t + 40 * H)
        self.assertEqual((p["stufe_3b"]["faelle"], p["stufe_3b"]["urteil"]), (0, "zu wenige Fälle (0 < 200)"))

    def test_duenn_halbiert_k_nur_mit_3b(self):
        t = T0 - T0 % H
        tab = [200, 150, 1, 150, 160, None, None, 50, 0]                                  # 1 Stück < 5/Tag -> dünn
        rows = {"1": [100, 100, 3, 0, 150, tab, 150]}
        p = gehirn.messen({"runden": {str(t): rows}}, {1: [(t + 30 * H, 100, 5)]}, t + 40 * H)
        k, h = p["k"], p["h_std"] * H
        mit = gehirn.prior(100, 3, 0, 150, k / 2, h)[0]
        ohne = gehirn.prior(100, 3, 0, 150, k, h)[0]
        self.assertEqual(p["stufe_3b"]["mit_median"], round(abs(mit - 100) / 100, 4))
        self.assertEqual(p["stufe_3b"]["ohne_median"], round(abs(ohne - 100) / 100, 4))
        self.assertLess(p["stufe_3b"]["mit_median"], p["stufe_3b"]["ohne_median"])


class Stufe3c(unittest.TestCase):
    """GEHIRN-BESSER1 Stufe 3c (Entscheid 18:59, Startwerte): Menge −65 % UND Preis +20 % gegen ~24 Std. vorher -> AHledger-Teil = med7."""

    def t(self, mb, menge, med7=1050):
        return (1000, mb, menge, med7, 1000, None, None, 10)

    def test_grenzen_genau(self):
        self.assertTrue(gehirn.aufkauf(self.t(1200, 35), (1000, 100), set(), 1))        # genau −65 % und genau +20 %
        self.assertFalse(gehirn.aufkauf(self.t(1200, 36), (1000, 100), set(), 1))       # Menge nur −64 %
        self.assertFalse(gehirn.aufkauf(self.t(1199, 35), (1000, 100), set(), 1))       # Preis nur +19,9 %
        self.assertFalse(gehirn.aufkauf(self.t(1200, 35), None, set(), 1))              # kein Stand vorher
        self.assertFalse(gehirn.aufkauf(self.t(1200, 35), (1000, 0), set(), 1))         # Menge vorher 0/unbekannt
        self.assertFalse(gehirn.aufkauf(self.t(1200, 35), (1000, 100), {1}, 1))         # minBuyout unplausibel
        self.assertFalse(gehirn.aufkauf(self.t(1200, None), (1000, 100), set(), 1))

    def test_ersatz(self):
        self.assertEqual(gehirn.ahl_3c(self.t(1300, 30), set(), 1, 1000, None, (1000, 100)), 1050)          # med7
        self.assertEqual(gehirn.ahl_3c(self.t(1300, 30, med7=None), set(), 1, 1010, None, (1000, 100)), 1010)  # ohne med7: 24-Std.-Median
        ohne = gehirn.ahl_3b(self.t(1300, 90), set(), 1, 1000, None)
        self.assertEqual(gehirn.ahl_3c(self.t(1300, 90), set(), 1, 1000, None, (1000, 100)), ohne)          # kein Aufkauf: wie 3b

    def test_vor24_naechster_stand(self):
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        try:
            api = daten.GitHubAPI(gh.repo, TOKEN)
            t = T0 - T0 % H
            vf = {}
            for dt, mb in ((-26 * H, 1), (-24 * H - 40 * 60, 2), (-24 * H + 20 * 60, 3), (0, 4)):
                _s, items = fremd.parse_table(tabelle({7: (1, mb, 50, 1, 1, 1)}, t + dt), t)
                vf[verlauf.pfad(t + dt)] = api.blob(verlauf.stunden_datei(t + dt, items, "zentral"))
            self.assertEqual(gehirn.vor24(api, vf, t), {7: (3, 50)})                       # 20 Min. daneben schlägt 40 Min.
            self.assertEqual(gehirn.vor24(api, {verlauf.pfad(t - 26 * H): vf[verlauf.pfad(t - 26 * H)]}, t), {})   # > 1 Std. daneben
        finally:
            daten.urllib.request.urlopen = orig

    def test_schatten_3c(self):
        t = T0 - T0 % H
        tab = [200, 150, 5, 150, 160, None, None, 10, 0]
        rows = {str(i): [100, 100, 3, 0, 150, tab, 150, 200 if i <= 250 else 150] for i in range(1, 301)}   # 250 betroffen: 3c 200, 3b 150
        hist = {i: [(t + 30 * H, 200, 5)] for i in range(1, 301)}                                             # Ziel 200
        p = gehirn.messen({"runden": {str(t): rows}}, hist, t + 40 * H)
        self.assertEqual((p["stufe_3c"]["faelle"], p["stufe_3c"]["faelle_mit_3c_daten"]), (250, 300))
        self.assertTrue(p["stufe_3c"]["urteil"].startswith("hilft ("), p["stufe_3c"])
        self.assertLess(p["neu_mittel"], p["stufe_3b"]["mit_mittel"])                   # "neu" im Betrieb = mit 3c
        alte = {str(i): [100, 100, 3, 0, 150, tab, 150] for i in range(1, 301)}          # Runden vor 3c: keine 3c-Fälle
        p = gehirn.messen({"runden": {str(t): alte}}, hist, t + 40 * H)
        self.assertEqual((p["stufe_3c"]["faelle"], p["stufe_3c"]["urteil"]), (0, "zu wenige Fälle (0 < 200)"))


class JournalUndMessen(unittest.TestCase):
    def test_runde_nur_wenige_daten_und_bausteine(self):
        t = T0 - T0 % H
        hist = {1: [(t - k * H, 100, 5) for k in range(6)],            # 6 Stundenwerte -> nicht vorhergesagt (> 5)
                2: [(t - k * H, 100, 5) for k in range(3)],            # 3 -> alt vorhanden
                3: [(t - H, 80, 5)]}                                   # 1 -> ohne alt
        _s, tab = fremd.parse_table(tabelle({1: (1, 1, 1, 1, 1, 1), 2: (150, 150, 1, 150, 150, 1), 4: (60, 60, 1, 60, 60, 1)}, t), t + 60)
        r = gehirn.runde(hist, tab, t, {4})
        self.assertEqual(sorted(r), ["2", "3", "4"])
        # Stufe 3a: 6. Wert = ALLE 8 Tabellenwerte (Positionen wie parse_table) + Merker unplausibel
        self.assertEqual(r["2"], [100, 100, 3, 0, 150, list(tab[2]) + [0], 150, 150])   # 7. mit 3b, 8. mit 3c (ohne Daten = Stufe 2)
        self.assertEqual(len(r["2"][5]), 9)
        self.assertEqual(r["3"], [None, 80, 1, H, None, None, None, None])    # nicht in der Tabelle
        self.assertEqual(r["4"][:5], [None, None, 0, None, 60])               # unplausibel -> ahl aus med7 (60), Merker 1
        self.assertEqual(r["4"][5], list(tab[4]) + [1])
        r = gehirn.runde(hist, tab, t, {4}, {2: 200, 4: 300})
        self.assertEqual((r["2"][4], r["2"][6]), (150, 195))                   # ohne 3b 150 | mit 3b 0,1 × 150 + 0,9 × 200 = 195
        self.assertEqual((r["4"][4], r["4"][6]), (60, 300))                    # minBuyout unplausibel -> 24-Std.-Median
        json.dumps(r)                                                           # speicherbar

    def test_messen_gleich_mit_alten_und_neuen_runden(self):
        t = T0 - T0 % H
        alt5 = {str(i): [100, 100, 3, 0, 150] for i in range(1, 301)}
        neu6 = {str(i): [100, 100, 3, 0, 150, [150, 150, 1, 150, 150, 1, 1, 1, 0]] for i in range(1, 301)}
        hist = {i: [(t + 30 * H, 150, 5)] for i in range(1, 301)}
        self.assertEqual(gehirn.messen({"runden": {str(t): alt5}}, hist, t + 40 * H), gehirn.messen({"runden": {str(t): neu6}}, hist, t + 40 * H))

    def test_messen_nur_gereifte_runden_und_entscheid(self):
        t = T0 - T0 % H
        rows = {str(i): [100, 100, 3, 0, 150] for i in range(1, 301)}     # alt 100, eigen 100, AHledger 150
        journal = {"runden": {str(t): rows, str(t + 20 * H): rows}}         # zweite Runde ist noch nicht gereift
        hist = {i: [(t + 30 * H, 150, 5)] for i in range(1, 301)}          # Ziel 30 Std. später: 150
        p = gehirn.messen(journal, hist, t + 40 * H)
        self.assertEqual(p["faelle"], 300)                                 # nur Runde t (t + 20 Std. erst bei t + 44 Std. reif)
        self.assertEqual((p["alt_median"], p["alt_mittel"]), (0.3333, 0.3333))
        # bestes (k, h): k 20, h 6 Std. -> w = 3/23 × 1 = 0,1304 -> 0,1304 × 100 + 0,8696 × 150 = 143,48 -> |143,48 − 150| / 150 = 0,0435
        self.assertEqual((p["k"], p["h_std"], p["neu_median"]), (20, 6, 0.0435))
        an, modus, grund = gehirn.entscheid(p)
        self.assertEqual((an, modus), (True, "nutzer"))
        self.assertIn("gemessen besser (Median 0.0435 gegen 0.3333", grund)

    def test_messen_neu_schlechter_bleibt_an_und_meldet(self):
        t = T0 - T0 % H
        journal = {"runden": {str(t): {str(i): [100, 100, 3, 0, 300] for i in range(1, 301)}}}
        p = gehirn.messen(journal, {i: [(t + 30 * H, 100, 5)] for i in range(1, 301)}, t + 40 * H)
        an, modus, grund = gehirn.entscheid(p)
        self.assertEqual((an, modus), (True, "nutzer"))                    # GEHIRN-BESSER1: schlechter -> bleibt an …
        self.assertIn("gemessen schlechter (", grund)                     # … und meldet es
        self.assertIn("muss besser werden", grund)

    # -- GEHIRN-BESSER1 (Entscheid Nutzer 05.12. 17:34): immer an; der Prüfstein meldet nur (Grenze 2 % in Median UND Mittel) -------------------------
    def p(self, faelle, alt_med, alt_mit, neu_med, neu_mit):
        return {"faelle": faelle, "alt_median": alt_med, "alt_mittel": alt_mit, "neu_median": neu_med, "neu_mittel": neu_mit}

    def meldung(self, p, **kw):
        an, modus, grund = gehirn.entscheid(p, **kw)
        self.assertEqual((an, modus), (True, "nutzer"), grund)             # in JEDEM Fall an
        self.assertTrue(grund.startswith("Entscheid Nutzer 05.12.; "), grund)
        return grund.split("; ", 1)[1].split(" (")[0]

    def test_unter_200_faellen(self):
        self.assertEqual(self.meldung(self.p(199, 0.1, 0.2, 0.5, 0.9)), "Prüfstein: 199 gereifte Fälle mit alt, < 200")
        self.assertEqual(self.meldung({"faelle": 0}), "Prüfstein: 0 gereifte Fälle mit alt, < 200")

    def test_grenze_genau_2_prozent(self):
        self.assertEqual(self.meldung(self.p(200, 0.10, 0.20, 0.102, 0.204)), "gemessen schlechter")
        self.assertEqual(self.meldung(self.p(200, 0.10, 0.20, 0.1019, 0.204)), "Prüfstein ohne klares Ergebnis")
        self.assertEqual(self.meldung(self.p(200, 0.10, 0.20, 0.102, 0.2039)), "Prüfstein ohne klares Ergebnis")
        self.assertEqual(self.meldung(self.p(200, 0.10, 0.20, 0.098, 0.196)), "gemessen besser")
        self.assertEqual(self.meldung(self.p(200, 0.10, 0.20, 0.0981, 0.196)), "Prüfstein ohne klares Ergebnis")
        self.assertEqual(self.meldung(self.p(200, 0.0, 0.0, 0.01, 0.01)), "gemessen schlechter")      # alt 0, neu > 0
        self.assertEqual(self.meldung(self.p(200, 0.0, 0.0, 0.0, 0.0)), "Prüfstein ohne klares Ergebnis")
        self.assertEqual(self.meldung(self.p(6918, 0.0974, 0.2062, 0.1002, 0.2102)), "Prüfstein ohne klares Ergebnis")

    def test_kein_gedaechtnis_mehr(self):
        schlechter = self.p(300, 0.10, 0.20, 0.12, 0.25)
        self.assertEqual(self.meldung(schlechter, vorher_gemessen_aus=True), "gemessen schlechter")
        self.assertEqual(self.meldung(self.p(300, 0.10, 0.20, 0.101, 0.201), vorher_gemessen_aus=True), "Prüfstein ohne klares Ergebnis")

    def test_messen_ohne_gereifte_faelle(self):
        p = gehirn.messen({"runden": {}}, {}, T0)
        self.assertEqual((p["faelle"], p["k"], p["h_std"]), (0, gehirn.K_START, gehirn.H_START // H))
        self.assertEqual(gehirn.entscheid(p)[:2], (True, "nutzer"))

    def test_param_lua_ist_gueltiges_lua(self):
        lua = shutil.which("lua5.1") or shutil.which("lua")
        if not lua:
            self.skipTest("kein lua")
        text = gehirn.param_lua(T0, {7: (157.5, 0.5, 4), 8: (200.0, 0.0, 0)}, False, "zu wenige gereifte Fälle", gehirn.messen({"runden": {}}, {}, T0))
        prog = text + '\nassert(AHSentinelParamDB.modus == "nutzer" and AHSentinelParamDB.items[7][1] == 158 and AHSentinelParamDB.items[7][4] == "m" and AHSentinelParamDB.felder[1] == "prior")' \
                      f'\nassert(AHSentinelParamDB.gueltig_bis == {T0 + D} and AHSentinelParamDB.k == 5 and AHSentinelParamDB.h_std == 24)\nprint("ok")'
        r = subprocess.run([lua, "-"], input=prog.encode(), capture_output=True)
        self.assertEqual(r.stdout.strip(), b"ok", r.stderr)


class ImJob(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.out = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def lage(self, hist, rows, stand):
        sh = fremd.Shared(self.api, "zentral", sleep=lambda s: None)
        sh.write({"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": stand, "geholt": stand}, table=tabelle(rows, stand))
        verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: stand + 60).sichern()
        blob = gzip.compress(sv(hist))
        self.gh.refs["main"] = self.api.commit("Daten", self.api.make_tree({"aktuell/R/forever/K/AHSentinel.lua.gz": self.api.blob(blob)}))

    def zweig(self):
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        return {p: self.gh.blobs[s] for p, s in self.gh.trees[c["tree"]].items()}

    def lauf(self, jetzt):
        return gehirn.Gehirn(self.api, log=self.out.append, clock=lambda: jetzt).lauf()

    def test_journal_ueber_zwei_tage_dann_an(self):
        t = T0 - T0 % H
        ids = range(1, 301)
        hist1 = {i: [(t - k * H, 100) for k in range(3)] for i in ids}                    # 3 Stundenwerte, eigener Wert 100
        self.lage(hist1, {i: (150, 150, 1, 150, 150, 10) for i in ids}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual((meta["pruefung"]["faelle"], meta["an"], meta["modus"], meta["journal_runden"]), (0, True, "nutzer", [t]))
        self.assertIn(b'\tmodus = "nutzer",', self.zweig()[gehirn.PARAM])
        # 30 Std. später: eigener Preis ist 150 (wie AHledger sagte) -> Runde t gereift
        hist2 = {i: hist1[i] + [(t + 30 * H, 150)] for i in ids}
        self.lage(hist2, {i: (150, 150, 1, 150, 150, 10) for i in ids}, t + 30 * H)
        self.assertEqual(self.lauf(t + 30 * H + 60), "gerechnet")
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual(meta["pruefung"]["faelle"], 300)
        self.assertEqual((meta["an"], meta["modus"], meta["an_regel"]), (True, "nutzer", 2))
        self.assertIn("gemessen besser (", meta["grund"])
        self.assertIn("gemessen besser (", "\n".join(self.out))                                  # im Protokoll gemeldet
        self.assertEqual(meta["journal_runden"], [t, t + 30 * H])
        self.assertIn(b"\tan = true,", self.zweig()[gehirn.PARAM])

    def test_gemessen_schlechter_bleibt_an_im_job(self):
        t = T0 - T0 % H
        ids = range(1, 301)
        hist1 = {i: [(t - k * H, 100) for k in range(3)] for i in ids}
        self.lage(hist1, {i: (150, 150, 1, 150, 150, 10) for i in ids}, t)
        self.lauf(t + 60)
        hist2 = {i: hist1[i] + [(t + 30 * H, 100)] for i in ids}                         # Ziel 100: alt (100) trifft, neu (näher an 150) nicht
        self.lage(hist2, {i: (150, 150, 1, 150, 150, 10) for i in ids}, t + 30 * H)
        self.assertEqual(self.lauf(t + 30 * H + 60), "gerechnet")
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual((meta["pruefung"]["faelle"], meta["an"], meta["modus"]), (300, True, "nutzer"))
        self.assertIn("gemessen schlechter (", meta["grund"])
        self.assertIn(b"\tan = true,", self.zweig()[gehirn.PARAM])
        self.assertIn("gemessen schlechter (", "\n".join(self.out))

    def test_alte_fassung_aus_wird_wieder_ein(self):
        t = T0 - T0 % H
        self.lage({i: [(t - H, 100)] for i in range(1, 50)}, {i: (150, 150, 1, 150, 150, 10) for i in range(1, 50)}, t)
        orig, regel = gehirn.entscheid, gehirn.AN_REGEL
        gehirn.entscheid, gehirn.AN_REGEL = (lambda p, v=False: (False, "gemessen", "gemessen schlechter (alt)")), 1   # wie Fassung 1 nach "aus"
        try:
            self.lauf(t + 60)
        finally:
            gehirn.entscheid, gehirn.AN_REGEL = orig, regel
        self.assertIn(b"\tan = false,", self.zweig()[gehirn.PARAM])
        self.assertEqual(self.lauf(t + 120), "gerechnet")                                # andere Fassung -> neu gerechnet, obwohl gleiche Lage
        self.assertIn(b"\tan = true,", self.zweig()[gehirn.PARAM])
        self.assertIn("Gehirn: Schalter wieder EIN (Entscheid Nutzer 05.12. 17:34", "\n".join(self.out))

    def test_gleiche_lage_nichts_neu_und_gleiches_ergebnis(self):
        t = T0 - T0 % H
        self.lage({i: [(t - H, 100)] for i in range(1, 50)}, {i: (150, 150, 1, 150, 150, 10) for i in range(1, 50)}, t)
        self.lauf(t + 60)
        erst = self.zweig()[gehirn.PARAM]
        self.assertEqual(self.lauf(t + 120), "nichts")
        self.assertEqual(self.zweig()[gehirn.PARAM], erst)

    def test_param_im_betrieb_mit_3b(self):
        t = T0 - T0 % H
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: t + H)
        _s, items = fremd.parse_table(tabelle({7: (1, 3000, 9, 1500, 1500, 10), 8: (1, 3000, 1, 1500, 1500, 50)}, t - 2 * H), t)
        vl.ablegen(t - 2 * H, items, "zentral")
        # jetzt: 7 ohne eigene Werte, minBuyout 1000 -> Median24 aus 3000 (t − 2 Std.) und 1000 (t) = 2000 -> 0,1 × 1000 + 0,9 × 2000 = 1900
        # 8 mit 1 eigenem Wert (1 Std. alt), dünn (1 Stück < 5/Tag) -> k halbiert: w = 1/(1 + 2,5) × 0,5^(1/24) = 0,2776 (ohne: 1/6 × … = 0,1619)
        #   prior = 0,2776 × 500 + 0,7224 × 1900 = 1511,4
        self.lage({8: [(t - H, 500)]}, {7: (1, 1000, 9, 1500, 1500, 10), 8: (1, 1000, 1, 1500, 1500, 50)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        text = self.zweig()[gehirn.PARAM].decode()
        self.assertIn('[7] = { 1900, 0.00, 0, "a" }', text)
        self.assertIn('[8] = { 1511, 0.28, 1, "m" }', text)
        self.assertIn('quelle = "Cloud-Auswertung (eigene Scans + AHledger-Tabelle und -Verlauf 24 Std.)"', text)

    def test_param_im_betrieb_mit_3c(self):
        t = T0 - T0 % H
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: t + H)
        _s, items = fremd.parse_table(tabelle({7: (1, 1000, 100, 1050, 1050, 10), 8: (1, 1000, 100, 1050, 1050, 10)}, t - 24 * H), t)
        vl.ablegen(t - 24 * H, items, "zentral")
        # 7: Menge 100 -> 30 (−70 %), Preis 1000 -> 1300 (+30 %) = Aufkauf -> AHledger-Teil med7 1050; 8: Menge 100 -> 90 -> kein Aufkauf (3b)
        self.lage({}, {7: (1, 1300, 30, 1050, 1050, 10), 8: (1, 1300, 90, 1050, 1050, 10)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        text = self.zweig()[gehirn.PARAM].decode()
        self.assertIn('[7] = { 1050, 0.00, 0, "a" }', text)
        self.assertIn('[8] = { 1300, 0.00, 0, "a" }', text)     # 3b: Stand t − 24 Std. liegt NICHT im Fenster -> Median 1300 -> 0,1 × 1300 + 0,9 × 1300
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual(meta["aufkauf_jetzt"], 1)

    def test_neue_trainingswerte_rechnen_neu(self):
        t = T0 - T0 % H
        self.lage({7: [(t - H, 500)]}, {7: (1, 1000, 9, 1500, 1500, 10)}, t)
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        self.assertEqual(self.lauf(t + 120), "nichts")                                     # gleiche Lage, gleiche Werte
        d = {"format": 1, "uebernommen": True, "gerechnet": t, "gelernt": {"a": 1.0, "unter": True, "klemme": None}}
        self.gh.refs[gehirn.TRAINING_ZWEIG] = self.api.commit("T", self.api.make_tree({gehirn.TRAINING_DATEI: self.api.blob(json.dumps(d).encode())}))
        self.assertEqual(self.lauf(t + 180), "gerechnet")                                  # neue Werte -> neu gerechnet
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual(meta["b3_werte"], {"a": 1.0, "unter": True, "klemme": None})
        self.assertTrue(meta["b3_herkunft"].startswith("Training "))

    def test_liest_verlauf_nur_24_std_davor(self):
        """Stufe 3b (Entscheid 05.12. 19:03): Verlauf erlaubt – aber nur Stände stand − 24 Std. < t ≤ stand, nie spätere."""
        t = T0 - T0 % H
        rows = {i: (150, 150, 1, 150, 150, 10) for i in range(1, 5)}
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: t + 9 * H)
        for dt, mb in ((-24 * H, 999), (-23 * H, 100), (2 * H, 999)):                  # genau 24 Std. davor: nicht; 23 Std.: ja; später: nie
            _s, items = fremd.parse_table(tabelle({i: (150, mb, 1, 150, 150, 10) for i in range(1, 5)}, t + dt), t + 9 * H)
            vl.ablegen(t + dt, items, "zentral")
        self.lage({i: [(t - H, 100)] for i in range(1, 5)}, rows, t)
        pfade = {p: s for p, s in ((e["path"], e["sha"]) for e in self.api.tree(self.api.head(verlauf.BRANCH))) if p.endswith(".csv.gz")}
        erlaubt = {pfade[verlauf.pfad(t - 23 * H)], pfade[verlauf.pfad(t)]}
        verboten = {pfade[verlauf.pfad(t - 24 * H)], pfade[verlauf.pfad(t + 2 * H)]}
        vorher = len(self.gh.calls)
        self.lauf(t + 60)
        gelesen = {u.rsplit("/", 1)[1] for m, u, _h in self.gh.calls[vorher:] if m == "GET" and "/git/blobs/" in u}
        # t − 24 Std. liest nur Stufe 3c (Stand ~24 Std. vorher, ± 1 Std.) – NIE für den 24-Std.-Median; t + 2 Std. nie
        self.assertEqual(gelesen & (erlaubt | verboten), erlaubt | {pfade[verlauf.pfad(t - 24 * H)]})
        self.assertEqual(gehirn.median24(self.api, pfade, t)[1], 125)                 # nur 100 (t − 23 Std.) und 150 (t), nicht 999
        meta = json.loads(self.zweig()[gehirn.META])
        self.assertEqual((meta["stufe"], meta["median24_items"], meta["vor24_items"]), (4, 4, 4))
        self.assertIn("Stufe 3b: zu wenige Fälle (0 < 200) (0 Fälle), 24-Std.-Median für 4 Items; Werte 3b: a 0.1, unter True, Klemme [0.75, 1.25] "
                      "(Startwerte (noch kein Training)); Stufe 3c: zu wenige Fälle (0 < 200) (0 betroffene Fälle), Aufkauf jetzt bei 0 Items "
                      "(Stand ~24 Std. vorher: 4 Items).", "\n".join(self.out))

    def test_alle_aktuellen_scans_laut_stand(self):
        t = T0 - T0 % H
        a = gzip.compress(sv({1: [(t - 2 * H, 100)]}))
        b = gzip.compress(sv({1: [(t - H, 120)]}))
        alt = gzip.compress(sv({999: [(t - 99 * D, 1)]}))
        sh = fremd.Shared(self.api, "zentral", sleep=lambda s: None)
        sh.write({"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": t, "geholt": t}, table=tabelle({1: (1, 1, 1, 1, 1, 1)}, t))
        verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: t + 60).sichern()
        sa, sb, salt = self.api.blob(a), self.api.blob(b), self.api.blob(alt)
        stand = {"R1": {"zeit": t, "dateien": {"forever/K1/AHSentinel.lua.gz": {"sha": sa}}},
                 "R2": {"zeit": t + 5, "dateien": {"forever/K2/AHSentinel.lua.gz": {"sha": sb}}}}
        self.gh.refs["main"] = self.api.commit("Daten", self.api.make_tree({
            "aktuell/R1/forever/K1/AHSentinel.lua.gz": sa, "aktuell/R2/forever/K2/AHSentinel.lua.gz": sb,
            "aktuell/R9/forever/K9/AHSentinel.lua.gz": salt, "stand.json": self.api.blob(json.dumps(stand).encode())}))
        self.assertEqual(gehirn.aktuelle_scans(self.api, {e["path"]: e["sha"] for e in self.api.tree(self.gh.refs["main"])}), sorted([sa, sb]))
        self.lauf(t + 60)
        self.assertEqual(json.loads(self.zweig()[gehirn.META])["scans"], 2)
        self.assertNotIn(b"[999] = {", self.zweig()[gehirn.PARAM])

    def test_3000_items_passen_und_keine_namen(self):
        t = T0 - T0 % H
        self.lage({i: [(t, 1_000_000 + i)] for i in range(1, 3201)},
                  {i: (9_999_999, 9_999_999, 1, 9_999_999, 9_999_999, i) for i in range(1, 3201)}, t)
        self.lauf(t + 60)
        files = self.zweig()
        meta = json.loads(files[gehirn.META])
        self.assertEqual(meta["items"], gehirn.MAX_ITEMS)
        self.assertLessEqual(meta["bytes"], gehirn.MAX_BYTES)
        text = (files[gehirn.PARAM] + files[gehirn.META] + b"".join(gzip.decompress(b) for q, b in files.items() if q.startswith(gehirn.JOURNAL_ORDNER))).decode() + "\n".join(self.out)
        for name in ("Testding", "aktuell/R", "/K/"):
            self.assertNotIn(name, text)

    def test_ohne_scan_nichts(self):
        sh = fremd.Shared(self.api, "zentral", sleep=lambda s: None)
        sh.write({"format": 1, "markt": fremd.MARKT, "von": "zentral", "stand": T0, "geholt": T0}, table=tabelle({1: (1, 1, 1, 1, 1, 1)}))
        verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: T0 + 60).sichern()
        self.gh.refs["main"] = self.api.commit("Daten", self.api.make_tree({"stand.json": self.api.blob(b"{}")}))
        self.assertEqual(self.lauf(T0 + 60), "kein_scan")


if __name__ == "__main__":
    unittest.main()
