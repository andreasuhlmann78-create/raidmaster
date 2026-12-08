"""HAENDLERPREIS1 + WAECHTER-ECHT1 (ARBEIT-1150 Punkt 5): Händlerpreise und echte Wächter-/Sniper-Käufe aus den Uploads lesen (zentral/upload.py), exakte
Einzahlung im Wächter-Training und die Gegenprobe "wirklich gegen Stellvertreter" (zentral/waechter_training.py)."""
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
import upload  # noqa: E402
import waechter_training as wt  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

H, TAG = 3600, 86400
F = upload.ECHT_FELDER


def vp_block(d):
    return '["vendorPrices"] = {\n' + "".join(f"[{i}] = {v},\n" for i, v in d.items()) + "},\n"


def echt_block(zeilen, t=1796700000, n=None, f=F, v=1):
    s = "".join(f'"{z}",\n' for z in zeilen)
    return (f'["waechterEcht"] = {{\n["s"] = {{\n{s}}},\n["f"] = "{f}",\n["t"] = {t},\n["n"] = {len(zeilen) if n is None else n},\n'
            f'["v"] = {v},\n}},\n')


def datei(*bloecke):
    return "AHSentinelDB = {\n" + "".join(bloecke) + '["dbVersion"] = 4,\n}\n'


class Lesen(unittest.TestCase):
    def test_haendlerpreise(self):
        self.assertEqual(upload.haendlerpreise(datei(vp_block({2589: 13, 7933: 5769, 4306: 0}))), {2589: 13, 7933: 5769, 4306: 0})
        self.assertIsNone(upload.haendlerpreise(datei()))
        self.assertIsNone(upload.haendlerpreise(datei('["vendorPrices"] = {\n[2589] = 13,\n["x"] = 1,\n},\n')))      # fremder Eintrag: ganz verwerfen
        self.assertIsNone(upload.haendlerpreise('["vendorPrices"] = {\n[2589] = 13,\n'))                              # abgeschnitten

    def test_waechter_echt(self):
        z = ["1796600000;2592;5;127;125;33;sniper;lager;0;;;0", "1796600000;2592;5;127;125;33;sniper;verkauft;5;180;1.5;1"]
        t, rows = upload.waechter_echt(datei(echt_block(z)))
        self.assertEqual(t, 1796700000)
        self.assertEqual([r["weg"] for r in rows], ["lager", "verkauft"])
        self.assertEqual((rows[1]["net"], rows[1]["tage"], rows[1]["hp"]), ("180", "1.5", "33"))
        self.assertIsNone(upload.waechter_echt(datei(echt_block(z, n=3))))                                         # Anzahl falsch
        self.assertIsNone(upload.waechter_echt(datei(echt_block(z, v=2))))
        self.assertIsNone(upload.waechter_echt(datei(echt_block(z, f="t;id"))))
        self.assertIsNone(upload.waechter_echt(datei(echt_block(["1;2;3"]))))                                       # zu wenig Felder
        self.assertIsNone(upload.waechter_echt(datei()))

    def test_ist_upload(self):
        self.assertTrue(upload.ist_upload("aktuell/PC/forever/konto-1/AHSentinel.lua.gz"))
        for p in ("aktuell/PC/anniversary/konto-1/AHSentinel.lua.gz", "tage/2026-12-08/PC/forever/konto-1/AHSentinel.lua.gz",
                  "aktuell/PC/forever/konto-1/RaidMaster.lua.gz"):
            self.assertFalse(upload.ist_upload(p))


class AusDemRepo(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.logs: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def main(self, dateien):
        self.gh.refs["main"] = self.api.commit("U", self.api.make_tree({p: self.api.blob(gzip.compress(t.encode())) for p, t in dateien.items()}))

    def test_vereinigen_ohne_namen(self):
        z = ["1796600000;2592;5;127;125;33;sniper;lager;0;;;0", "1796600000;2592;5;127;125;33;sniper;lager;0;;;0",   # 2 echte Käufe, gleiche Sekunde
             "1796601000;4251;1;899;919;659;sniper;entzaubert;1;807;;0"]
        z_alt = [x.replace(";lager;0;;;0", ";lager;0;;;1") for x in z[:2]]                                         # derselbe Kauf, älterer Upload
        self.main({"aktuell/PC-GEHEIM/forever/konto-1/AHSentinel.lua.gz": datei(vp_block({2592: 33, 3775: 0, 253905: 345}), echt_block(z, t=200)),
                   "aktuell/LAPTOP-GEHEIM/forever/konto-1/AHSentinel.lua.gz": datei(vp_block({2592: 33, 3775: 13, 253905: 703}), echt_block(z_alt, t=100)),
                   "aktuell/PC-GEHEIM/anniversary/konto-1/AHSentinel.lua.gz": datei(vp_block({9999: 1})),
                   "aktuell/PC-GEHEIM/forever/konto-1/Anderes.lua.gz": datei(vp_block({8888: 1}))})
        up = upload.lies(self.api, self.logs.append)
        self.assertEqual(up["haendler"], {2592: 33, 3775: 13, 253905: 703})                                         # höherer Wert gewinnt
        self.assertEqual(up["zahl"], {"uploads": 2, "mit_haendler": 2, "mit_echt": 2, "widersprueche": 2, "doppelt": 2})
        self.assertEqual(len(up["echt"]), 3)                                                                          # 2 gleiche Käufe bleiben 2
        self.assertEqual(sorted(tu for tu, _ in up["echt"]), [200, 200, 200])                                         # neuester Upload
        self.assertNotIn("GEHEIM", json.dumps(up["zahl"]) + "\n".join(self.logs))

    def test_ohne_hauptzweig(self):
        self.assertEqual(upload.lies(self.api, self.logs.append)["haendler"], {})


class Einzahlung(unittest.TestCase):
    def test_aus_haendlerpreis(self):
        self.assertAlmostEqual(wt.einzahlung_je_w(1000, 100), 60 / 1000)                                               # 24 Std. = 60 %
        self.assertAlmostEqual(wt.einzahlung_je_w(1000, 1), 1 / 1000)                                                  # Minimum 1c
        self.assertAlmostEqual(wt.einzahlung_je_w(1000, 0), 1 / 1000)
        self.assertAlmostEqual(wt.einzahlung_je_w(1000, 3), 1 / 1000)                                                  # floor(1,8) = 1
        self.assertEqual(wt.einzahlung_je_w(1000, None), wt.EINZAHLUNG_JE_W)                                           # Rückfall
        self.assertEqual(wt.einzahlung_je_w(1000, 100, 0.15), 0.15)                                                    # Empfindlichkeit

    def test_faelle_nutzen_haendlerpreis(self):
        pm = {"von": 0, "bis": 0, "teil": 10 ** 9}
        iid = next(i for i in range(1, 100) if not wt.pruef_item(i, pm))
        r = [(10 ** 9 + h * H, m, 5) for h, m in [(0, 1000), (1, 1000), (24, 400)] + [(h, 900) for h in range(25, 100)]]
        f_hp = [x for x in wt.faelle_item(iid, r, "ohne", pm=pm, hp=500) if x[3] == 400][0]
        f_ohne = [x for x in wt.faelle_item(iid, r, "ohne", pm=pm) if x[3] == 400][0]
        self.assertEqual((f_hp[5], f_ohne[5]), ("nicht", "nicht"))
        self.assertAlmostEqual(f_hp[6], 0.95 * 900 / 1000 - 3 * 300 / 1000)                                           # 3 × 60 % × 500c bei W 1000
        self.assertAlmostEqual(f_ohne[6], 0.95 * 900 / 1000 - 3 * 0.10)


class Gegenprobe(unittest.TestCase):
    def reihe(self, n=100, preis=1000, start=0):
        return [(start + h * H, preis + (h % 3) * 150, 5) for h in range(n)]                    # 1000/1150/1300: 1150 -> 1300 steigt = Beleg

    def z(self, t, weg, rq="0", net="", tage="", abgl="0"):
        return {"t": str(t), "id": "1", "q": "1", "pr": "400", "mv": "1000", "hp": "10", "src": "watcher", "weg": weg, "rq": rq, "net": net,
                "tage": tage, "abgl": abgl}

    def test_wirklich_und_stellvertreter(self):
        r = self.reihe()
        tu = 100 * H + 4 * TAG
        zeilen = [(tu, self.z(30 * H, "entzaubert")), (tu, self.z(30 * H, "verkauft", "1", "950", "1.5")),
                  (tu, self.z(30 * H, "verkauft", "1", "950", "4.0")), (tu, self.z(30 * H, "teil", "1", "950")),
                  (tu, self.z(30 * H, "lager")), (tu, self.z(30 * H, "lager", abgl="2")), (tu, self.z(tu - TAG, "lager", abgl="1")),
                  (tu, self.z(5 * H, "lager", abgl="1")), (tu, self.z(500 * H, "lager", abgl="1"))]
        out = wt.echt_vergleich(r, zeilen, 3, 10)
        self.assertEqual([w for w, _s in out], ["entzaubert", "verkauft ≤ 3 T.", "verkauft > 3 T.", "verkauft (Zeit unbekannt)", "lager, nie abgelaufen",
                                                "nicht verkauft", "offen", "nicht verkauft", "offen"])
        self.assertEqual(out[0][1], "verkauft")                                                                         # Preise steigen 1150 -> 1300: Beleg
        self.assertEqual(out[7][1], "ohne Reihe")                                                                       # < 24 Std. Vorlauf
        self.assertEqual(out[8][1], "ohne Reihe")                                                                       # nach der Reihe
        self.assertEqual(wt.echt_vergleich(r, [(tu, {"t": "x"})], 3, 10), [])
        luecke = [x for x in r if not 31 * H <= x[0] < 40 * H]                                                         # Reihe fehlt 31–39 Std.
        self.assertEqual(wt.echt_vergleich(luecke, [(tu, self.z(31 * H, "lager", abgl="1"))], 3, 10)[0][1], "ohne Reihe")   # nächster Punkt 9 Std. später
        self.assertNotEqual(wt.echt_vergleich(luecke, [(tu, self.z(40 * H - 1800, "lager", abgl="1"))], 3, 10)[0][1], "ohne Reihe")

    def test_rechnen_zaehlt_vergleich_und_einzahlung(self):
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        try:
            api = daten.GitHubAPI(gh.repo, TOKEN)
            gh.refs["main"] = "0" * 40                                                                                  # sonst gilt das Repo als leer
            import time
            start = wt.PRUEFMENGE_W["von"] - 3 * TAG
            ser = [{"t": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(start + k * H)), "min": 1000 + (k % 3) * 150, "quantity": 5} for k in range(120)]
            block = {"7": {"7d": {"series": ser}}, "8": {"7d": {"series": ser}}}
            gh.refs[wt.ZWEIG_HIST] = api.commit("H", api.make_tree({"h/0000.json.gz": api.blob(gzip.compress(json.dumps(block).encode()))}))
            up = {"haendler": {7: 50}, "echt": [(start + 200 * H, {"t": str(start + 39 * H), "id": "7", "q": "1", "pr": "500", "mv": "1000", "hp": "50",
                                                                   "src": "watcher", "weg": "verkauft", "rq": "1", "net": "1100", "tage": "0.5", "abgl": "0"}),
                                                 (start, {"t": str(start), "id": "99", "weg": "entzaubert"})]}
            erg = wt.rechnen(api, {}, lambda *_: None, up=up)
            self.assertEqual(erg["einzahlung"]["art"], "haendlerpreis")
            self.assertEqual(erg["einzahlung"]["items_mit_haendlerpreis"], 1)
            self.assertGreater(erg["einzahlung"]["faelle_mit"], 0)
            self.assertGreater(erg["einzahlung"]["faelle_ohne"], 0)
            self.assertEqual(erg["echt"], {"kaeufe": 2, "vergleich": {"entzaubert|ohne Reihe": 1, "verkauft ≤ 3 T.|verkauft": 1}})
            self.assertEqual(wt.rechnen(api, {}, lambda *_: None, dep=0.1, up=up)["einzahlung"]["art"], "fest")
        finally:
            daten.urllib.request.urlopen = orig


if __name__ == "__main__":
    unittest.main()
