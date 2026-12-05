"""GEHIRN-PROGNOSE1 (Plan 2140, Auflage 21:55): Preisrichtung +24/+48 Std. je Gruppe, s24_null daneben, nur liefern wo besser als "bleibt gleich";
zusätzliches Feld in Param.lua (alte Clients unberührt), bei Platznot zuerst die Prognose kürzen."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fremd  # noqa: E402
import gehirn  # noqa: E402
import hist_train  # noqa: E402
from test_fremd_teil import T0  # noqa: E402

LUA = shutil.which("lua5.1") or shutil.which("lua")


def fall(mb, m24, m7, z24, z48=None, menge=60, t=T0):
    return (t, 1, mb, m24, m7, menge, z24, z48, None, None)


class Messen(unittest.TestCase):
    def test_richtung_schwelle(self):
        self.assertEqual([hist_train.richtung(v, 1000) for v in (1051, 1050, 1000, 950, 949)], [1, 0, 0, 0, -1])

    def test_modell_schlaegt_gleich(self):
        # Modell sagt "steigt" (m7 2000 > min 1000), Wahrheit steigt in 80 % der Fälle, bleibt in 20 % -> s24 0,8, s24_null 0,2
        fs = [fall(1000, 1000, 2000, 2000 if i % 5 else 1000, 2000) for i in range(1000)]
        g = hist_train.prognose_messen(fs, (0.0, 0.0, 1.0), {})["1s-1g|dicht"]
        self.assertEqual((g["n24"], g["s24"], g["s24_null"], g["s48"], g["s48_null"]), (1000, 0.8, 0.2, 1.0, 0.0))
        self.assertTrue(g["liefern"])

    def test_gleich_besser_als_modell_nicht_liefern(self):
        fs = [fall(1000, 1000, 2000, 1000) for i in range(1000)]                          # Modell "steigt", Wahrheit bleibt gleich
        g = hist_train.prognose_messen(fs, (0.0, 0.0, 1.0), {})["1s-1g|dicht"]
        self.assertEqual((g["s24"], g["s24_null"], g["liefern"]), (0.0, 1.0, False))

    def test_zu_wenige_nicht_liefern(self):
        fs = [fall(1000, 1000, 2000, 2000) for i in range(499)]
        self.assertFalse(hist_train.prognose_messen(fs, (0.0, 0.0, 1.0), {})["1s-1g|dicht"]["liefern"])

    def test_gruppen_gewichte_werden_genutzt(self):
        fs = [fall(1000, 1000, 2000, 1000, menge=2) for i in range(600)]                  # 1s-1g|duenn: Wahrheit bleibt
        allg = hist_train.prognose_messen(fs, (0.0, 0.0, 1.0), {})["1s-1g|duenn"]
        eigen = hist_train.prognose_messen(fs, (0.0, 0.0, 1.0), {"1s-1g|duenn": (1.0, 0.0, 0.0)})["1s-1g|duenn"]
        self.assertEqual((allg["s24"], eigen["s24"]), (0.0, 1.0))


class ImGehirn(unittest.TestCase):
    def par(self):
        return dict(gehirn.B3_START, w=[0.0, 0.0, 1.0], gruppen={}, m7={7: 2000, 8: 2000},
                    prognose={"1s-1g|dicht": {"s24": 0.61, "s24_null": 0.32, "s48": 0.62, "s48_null": 0.28, "n24": 27144, "n48": 21640, "liefern": True}})

    def test_je_item_nur_gelieferte_gruppen(self):
        table = {7: (0, 1000, 60, 0, 0, None, None, 240), 8: (0, 1000, 2, 0, 0, None, None, 24), 9: (0, 1000, 60, 0, 0, None, None, None)}
        pr = gehirn.prognose_je_item(table, set(), {7: 1000, 8: 1000, 9: 1000}, self.par(), [7, 8, 9])
        self.assertEqual(pr, {7: (1, 1, 1.0), 9: (0, 0, None)})                            # 8 = duenn (nicht geliefert); 9 ohne m7 -> m24 = gleich
        self.assertEqual(gehirn.prognose_je_item(table, {7}, {7: 1000, 9: 1000}, self.par(), [7, 9]), {9: (0, 0, None)})   # unplausibel aus
        self.assertEqual(gehirn.prognose_je_item(table, set(), {7: 1000}, dict(gehirn.B3_START), [7]), {})               # ohne Prognose: leer

    def test_hoechstens_1000(self):
        table = {i: (0, 1000, 60, 0, 0, None, None, 10) for i in range(1, 1501)}
        pr = gehirn.prognose_je_item(table, set(), {i: 1000 for i in table}, self.par(), list(range(1, 1501)))
        self.assertEqual(len(pr), gehirn.PROGNOSE_MAX)
        self.assertEqual(max(pr), 1000)                                                    # Reihenfolge = Wichtigkeit

    def test_param_lua_alt_und_neu(self):
        items = {7: (1500.0, 0.2, 2), 8: (900.0, 0.0, 0)}
        p = {"faelle": 0, "k": 5, "h_std": 24}
        ohne = gehirn.param_lua(T0, items, True, "x", p)
        self.assertNotIn("prognose", ohne)
        mit = gehirn.param_lua(T0, items, True, "x", p, prognose={7: (1, -1, 2.5), 8: (0, 0, None)}, prognose_sicher=self.par()["prognose"])
        self.assertTrue(mit.startswith(ohne[: ohne.index("\t},\n}")]))                    # alles Bisherige unverändert davor
        self.assertIn('["1s-1g|dicht"] = { s24 = 0.61, s24_null = 0.32, s48 = 0.62, s48_null = 0.28, n = 27144 },', mit)
        self.assertIn("[7] = { 1, -1, 2.5 },", mit)
        self.assertIn("[8] = { 0, 0, nil },", mit)
        # der Uploader (bis 2.3.43) nimmt die Datei an; seine Zählung "items" (nur Protokoll/Status) zählt heute die 2 Prognose-Zeilen mit -> 4
        self.assertEqual(fremd.param_pruefen(mit.encode(), T0 + 60)["items"], 4)
        if LUA:
            prog = mit + ('local d = AHSentinelParamDB\nassert(d.items[7][1] == 1500 and d.prognose[7][2] == -1 and d.prognose[8][3] == nil)\n'
                          'assert(d.prognose_sicher["1s-1g|dicht"].s24_null == 0.32 and d.prognose_felder[3] == "absatz_h")\nprint("ok")')
            r = subprocess.run([LUA, "-"], input=prog.encode(), capture_output=True)
            self.assertEqual(r.stdout.strip(), b"ok", r.stderr)

    def test_kuerzen_zuerst_prognose(self):
        items = {i: (123456.0, 0.37, 4) for i in range(1, 501)}
        prog = {i: (1, -1, 12.34) for i in range(1, 301)}
        wichtig = list(range(1, 501))

        def bauen(it, pr):
            return gehirn.param_lua(T0, it, True, "x", {"faelle": 0}, "nutzer", pr, self.par()["prognose"])
        ganz = len(bauen(items, prog).encode())
        ohne_prog = len(bauen(items, {}).encode())
        grenze = (ganz + ohne_prog) // 2                                                  # Platz reicht ohne einen Teil der Prognose
        text = gehirn.kuerzen(bauen, items, prog, wichtig, grenze)
        self.assertLessEqual(len(text.encode()), grenze)
        self.assertEqual(len(items), 500)                                                 # items unangetastet …
        self.assertTrue(0 < len(prog) < 300)                                              # … nur die Prognose gekürzt
        self.assertEqual(sorted(prog), list(range(1, len(prog) + 1)))                     # unwichtigste zuerst weg
        text = gehirn.kuerzen(bauen, items, prog, wichtig, ohne_prog - 500)               # noch enger: Prognose ganz weg, dann items
        self.assertEqual(prog, {})
        self.assertLess(len(items), 500)

    def test_groesse_mit_3000_items_und_1000_prognosen(self):
        items = {i: (123456.0, 0.37, 4) for i in range(10000, 13000)}
        prog = {i: (1, -1, 12.34) for i in range(10000, 11000)}
        text = gehirn.param_lua(T0, items, True, "Entscheid Nutzer 05.12.; Prüfstein: 0", {"faelle": 0, "k": 5, "h_std": 24}, "nutzer", prog,
                                self.par()["prognose"])
        n = len(text.encode())
        self.assertLessEqual(n, gehirn.MAX_BYTES)
        self.assertLess(n, fremd.PARAM_MAX)


class Training(unittest.TestCase):
    def test_training_werte_nur_gelieferte_und_gueltige(self):
        import json
        import daten
        import training
        from test_daten import TOKEN, FakeGitHub
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        try:
            api = daten.GitHubAPI(gh.repo, TOKEN)
            gh.refs["main"] = "0" * 40
            pg = {"a": {"liefern": True, "s24": 0.6, "s24_null": 0.3, "n24": 900}, "b": {"liefern": False, "s24": 0.6, "s24_null": 0.3, "n24": 900},
                  "c": {"liefern": True, "s24": 0.2, "s24_null": 0.3, "n24": 900}, "d": {"liefern": True, "s24": "x", "s24_null": 0.3, "n24": 900}}
            d = {"format": 1, "gerechnet": T0, "uebernommen": False, "modell3": {"uebernommen": False, "prognose": {"gruppen": pg}}}
            gh.refs[training.ZWEIG] = api.commit("T", api.make_tree({training.DATEI: api.blob(json.dumps(d).encode())}))
            par, von = gehirn.training_werte(api, T0 + 60)
            self.assertEqual(set(par["prognose"]), {"a"})                                 # b nicht geliefert, c schlechter als gleich, d kaputt
            self.assertEqual(von, "Prognose 1 Gruppe(n)")
            self.assertNotIn("w", par)                                                     # Startwerte bleiben
        finally:
            daten.urllib.request.urlopen = orig


class PinPrognose(unittest.TestCase):
    """PIN-PROGNOSE (19.12.): gemessen wird mit den Gewichten, mit denen das Gehirn liefert (Betrieb der festen Menge + SCHUTZ-M7-1)."""

    def test_betrieb_und_schutz(self):
        import training
        m3 = {"uebernommen": True, "betrieb": {"w": [0.2, 0.5, 0.3], "gruppen": {"a|1": [0.3, 0.7, 0.0], "b|2": [0.1, 0.6, 0.3]}},
              "w": [0.9, 0.1, 0.0], "gruppen": {"a|1": {"w": [0.5, 0.5, 0.0], "genutzt": True}}}            # alte Felder: nie mehr massgebend
        w, g = training.prognose_gewichte(m3)
        if gehirn.SCHUTZ_M7:
            self.assertEqual((w, g), ((1.0, 0.0, 0.0), {"a|1": (0.3, 0.7, 0.0), "b|2": (1.0, 0.0, 0.0)}))
        else:
            self.assertEqual((w, g), ((0.2, 0.5, 0.3), {"a|1": (0.3, 0.7, 0.0), "b|2": (0.1, 0.6, 0.3)}))

    def test_nicht_uebernommen_startwerte(self):
        import training
        self.assertEqual(training.prognose_gewichte({"uebernommen": False, "betrieb": {"w": [0.2, 0.5, 0.3]}}), (tuple(hist_train.W_START), {}))

    def test_geschuetzte_gruppe_wird_nie_geliefert(self):
        # Modell = "Preis bleibt" -> Richtung immer 0 -> Treffer = "bleibt gleich" -> s24 > s24_null nie -> liefern nein
        f = [(T0 + i, 100 + i, 100, 120, 110, 5, 130, 130) for i in range(hist_train.P_MIN + 10)]
        r = hist_train.prognose_messen(f, (1.0, 0.0, 0.0), {})
        self.assertTrue(r)
        self.assertTrue(all(not z["liefern"] for z in r.values()))


if __name__ == "__main__":
    unittest.main()
