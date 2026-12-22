"""UP-FREMD-VERLAUF: Preisverlauf aus den geteilten AHledger-Tabellen im Zweig "verlauf" (nur im zentralen Job, nie ein eigener Abruf).
Nachbau mit echter daten.GitHubAPI gegen das nachgebaute private Repo (FakeGitHub) und einer Uhr."""
from __future__ import annotations

import gzip
import json
import os
import random
import shutil
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
import verlauf  # noqa: E402
import zentral  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import AHledger, T0  # noqa: E402

# Echte Tabellenzeile (Form wie AHledger: id:median:minBuyout:menge:med7:med30:tief30:hoch30:absatz×10) – Leinenstoff-Beleg 03.12.:
# Feld 2 = 224 (median), Feld 3 = 46 (minBuyout).
ECHT = "2589:224:46:22760:229:231:180:260:306560"


class Werte:
    """AHledger-Nachbau mit wählbaren Zeilen; zählt jeden Abruf."""

    def __init__(self, clock, rows=None):
        self.clock, self.calls, self.rows, self.mode = clock, [], rows or [ECHT, "2592:30:28:100:29:31:20:40:"], "ok"

    def __call__(self, url, headers):
        self.calls.append((self.clock[0], dict(headers)))
        if self.mode == "304" and headers.get("If-None-Match"):
            return 304, {}, b""
        rows = self.rows(self.clock[0]) if callable(self.rows) else self.rows
        body = "\n".join([f"AHL1|forever/pvp/horde/eu|{int(self.clock[0]) - 60}|{len(rows)}"] + rows) + "\n"
        return 200, {"ETag": f'"e{int(self.clock[0])}"'}, body.encode()


class Verlauf(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.clock = [float(T0)]
        self.net = Werte(self.clock)
        self.out = []
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def lauf(self, info=None):
        return zentral.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, get=self.net, sleep=lambda s: None,
                           clock=lambda: self.clock[0], log=self.out.append, info=info)

    def uploader(self, name="PC", net=None):
        adir = os.path.join(self.tmp, name)
        os.makedirs(adir, exist_ok=True)
        net = net or AHledger(self.clock)
        f = fremd.Fremd({"fremdpreise": True}, {}, lambda: None, [].append, "2.3.37", adir, None, get=net,
                        clock=lambda: self.clock[0], shared=fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), fremd.machine_id(name),
                                                                          sleep=lambda s: None))
        f.logs = []
        f.log = f.logs.append
        return f, net

    def zweig(self):
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        return c, {p: self.gh.blobs[s] for p, s in self.gh.trees[c["tree"]].items()}

    def index(self):
        return json.loads(self.zweig()[1][verlauf.INDEX])

    def stunden(self):
        return sorted(p for p in self.zweig()[1] if p.startswith("verlauf/") and p.endswith(".csv.gz"))

    # -- Format ----------------------------------------------------------------------------------------------------------------
    def test_stundendatei_nach_position_echte_zeile(self):
        stand, items = fremd.parse_table(f"AHL1|forever/pvp/horde/eu|{T0}|1\n{ECHT}\n".encode(), T0 + 60)
        data = gzip.decompress(verlauf.stunden_datei(stand, items, "zentral")).decode().split("\n")
        # Fassung 2 (Supervisor 05.12. 19:30): alle Felder; die 4 neuen HINTEN, damit alte Leser (Positionen 0–3) gleich bleiben
        self.assertEqual(data[0], f"GSVERLAUF1|{T0}|1|id:minBuyout:median:menge:absatzx10:med7:med30:tief30:hoch30|von=zentral")
        self.assertEqual(data[1], "2589:46:224:22760:306560:229:231:180:260")  # minBuyout = Feld 3 (46), median = Feld 2 (224), med7 229 …
        s, rows = verlauf.lies_stunde(verlauf.stunden_datei(stand, items, "zentral"))
        self.assertEqual((s, rows), (T0, {2589: (46, 224, 22760, 306560)}))  # Vorgabe: 4 Werte wie bisher (eigen/aktivitaet entpacken 4)
        s, rows = verlauf.lies_stunde(verlauf.stunden_datei(stand, items, "zentral"), voll=True)
        self.assertEqual(rows, {2589: (46, 224, 22760, 306560, 229, 231, 180, 260)})

    def test_alte_stundendatei_5_felder_bleibt_lesbar(self):
        alt = gzip.compress(f"GSVERLAUF1|{T0}|2|id:minBuyout:median:menge:absatzx10|von=zentral\n2589:46:224:22760:306560\n2592:28:30:100:\n".encode())
        self.assertEqual(verlauf.lies_stunde(alt), (T0, {2589: (46, 224, 22760, 306560), 2592: (28, 30, 100, None)}))
        self.assertEqual(verlauf.lies_stunde(alt, voll=True)[1][2589], (46, 224, 22760, 306560, None, None, None, None))
        kaputt = gzip.compress(f"GSVERLAUF1|{T0}|1|id:minBuyout:median:menge:absatzx10|von=zentral\n2589:46:224:22760:306560:229\n".encode())
        with self.assertRaises(ValueError):
            verlauf.lies_stunde(kaputt)                                        # Spaltenzahl passt nicht zum Kopf

    def test_tageswerte_aus_alten_und_neuen_stunden_gleich(self):
        stand, items = fremd.parse_table(f"AHL1|forever/pvp/horde/eu|{T0}|1\n{ECHT}\n".encode(), T0 + 60)
        neu = verlauf.lies_stunde(verlauf.stunden_datei(stand, items, "zentral"))
        alt = verlauf.lies_stunde(gzip.compress(f"GSVERLAUF1|{T0 + 3600}|1|id:minBuyout:median:menge:absatzx10|von=zentral\n"
                                                f"2589:46:224:22760:306560\n".encode()))
        tag = gzip.decompress(verlauf.tages_datei("2026-12-05", [neu, alt])).decode().split("\n")[1]
        self.assertEqual(tag, "2589:46:46:46:224:224:224:22760:306560:2")

    def test_gegenprobe_vertauschte_felder_faellt_auf(self):
        stand, items = fremd.parse_table(f"AHL1|forever/pvp/horde/eu|{T0}|1\n{ECHT}\n".encode(), T0 + 60)
        _s, rows = verlauf.lies_stunde(verlauf.stunden_datei(stand, items, "zentral"))
        self.assertNotEqual(rows[2589][0], 224)                            # wer median als minBuyout nähme, bekäme 224
        _s, rows = verlauf.lies_stunde(verlauf.stunden_datei(stand, items, "zentral"), voll=True)
        self.assertEqual(rows[2589][4:], (229, 231, 180, 260))            # med7, med30, tief30, hoch30 nicht vertauscht

    def test_leeres_feld_bleibt_leer(self):
        self.lauf()
        _s, rows = verlauf.lies_stunde(self.zweig()[1][self.stunden()[0]])
        self.assertEqual(rows[2592], (28, 30, 100, None))                 # absatz leer -> unbekannt, nicht 0

    # -- Ablauf ----------------------------------------------------------------------------------------------------------------
    def test_drei_stunden_drei_dateien_ohne_vorgaenger(self):
        for k in range(3):
            self.clock[0] = T0 + k * 3600 + 17 * 60
            self.assertEqual(self.lauf(), "ok")
        c, files = self.zweig()
        self.assertEqual(c["parents"], [])
        self.assertEqual(len(self.stunden()), 3)
        for p in self.stunden():
            self.assertRegex(p, r"^verlauf/\d{4}-\d\d-\d\d/\d{4}\.csv\.gz$")
        idx = self.index()
        self.assertEqual(len(idx["staende"]), 3)
        self.assertEqual(idx["luecken_zahl"], 0)
        self.assertEqual({s[1] for s in idx["staende"]}, {"zentral"})
        self.assertEqual(len(self.net.calls), 3)                          # Verlauf holt nie selbst
        self.assertIn("Verlauf: Stand", "\n".join(self.out))
        self.assertNotIn("2589:", "\n".join(self.out))                    # nie Tabelleninhalt im Protokoll

    def test_dateiname_ist_utc_zeit_des_stands(self):
        self.lauf()
        stand = int(self.clock[0]) - 60
        self.assertEqual(self.stunden(), [time.strftime("verlauf/%Y-%m-%d/%H%M.csv.gz", time.gmtime(stand))])

    def test_304_und_zweiter_lauf_schreiben_nichts(self):
        self.lauf()
        kopf = self.gh.refs[verlauf.BRANCH]
        self.clock[0] += 1800
        info = {}
        self.lauf(info)                                                    # gleiche Stunde: kein Abruf, kein neuer Stand
        self.assertEqual(info["verlauf"], ["vorhanden", "vorhanden"])
        self.clock[0] += 3600
        self.net.mode = "304"
        self.assertEqual(self.lauf(), "304")
        self.assertEqual(self.gh.refs[verlauf.BRANCH], kopf)               # kein neuer Commit
        self.assertEqual(len(self.stunden()), 1)

    def test_stand_eines_uploaders_wird_gesichert(self):
        self.lauf()                                                        # zentral T0
        f, net = self.uploader()
        self.clock[0] = T0 + fremd.ZENTRAL_MAX + 10                         # zentral fiel aus -> Reserve holt
        self.assertEqual(f.tick(), "ok")
        self.clock[0] = T0 + fremd.ZENTRAL_MAX + fremd.INTERVALL + 120      # nächster zentraler Lauf holt neu (> 1 Std.)
        info = {}
        self.assertEqual(self.lauf(info), "ok")
        self.assertEqual(info["verlauf"], ["gesichert", "gesichert"])      # vorher: Stand des Uploaders, nachher: eigener
        von = [s[1] for s in self.index()["staende"]]
        self.assertEqual(von, ["zentral", fremd.machine_id("PC"), "zentral"])
        self.assertEqual(len(self.stunden()), 3)

    def test_ausgefallene_stunden_gezaehlt(self):
        for h in (0, 1, 4):                                                # Stunden 2 und 3 fehlen
            self.clock[0] = T0 - T0 % 3600 + h * 3600 + 17 * 60
            self.lauf()
        idx = self.index()
        self.assertEqual(idx["luecken_zahl"], 2)
        self.assertEqual([h % 86400 // 3600 for h in idx["luecken"]],
                         [(T0 - T0 % 3600 + k * 3600) % 86400 // 3600 for k in (2, 3)])
        self.assertIn("ausgefallene Stunden 2", self.out[-3] + self.out[-1] + "\n".join(self.out))

    def test_ungueltige_geteilte_tabelle_nicht_gesichert(self):
        self.lauf()
        kopf = self.gh.refs[verlauf.BRANCH]
        api = daten.GitHubAPI(self.gh.repo, TOKEN)
        meta, _t = fremd.Shared(api, "x").read()
        fremd.Shared(api, "x").write(meta, table=b"<html>Sperrseite</html>")
        self.assertEqual(verlauf.Verlauf(api, log=self.out.append, clock=lambda: self.clock[0]).sichern(), "verworfen")
        self.assertEqual(self.gh.refs[verlauf.BRANCH], kopf)

    def test_fehler_im_verlauf_stoppt_abruf_nicht(self):
        orig = verlauf.Verlauf.sichern
        verlauf.Verlauf.sichern = lambda self: (_ for _ in ()).throw(RuntimeError("kaputt"))
        try:
            info = {}
            self.assertEqual(self.lauf(info), "ok")
        finally:
            verlauf.Verlauf.sichern = orig
        self.assertEqual(info["verlauf"], ["fehler", "fehler"])
        self.assertEqual(len(self.net.calls), 1)
        self.assertIn("Verlauf: Fehler (RuntimeError: kaputt)", "\n".join(self.out))

    def test_kein_name_nur_zahlen(self):
        f, _n = self.uploader("Offizier-Rechner")
        self.clock[0] = T0
        f.tick()
        self.clock[0] += 120
        self.lauf()
        _c, files = self.zweig()
        alles = b"".join(gzip.decompress(v) if p.endswith(".gz") else v for p, v in files.items()).decode()
        self.assertNotIn("Offizier", alles)
        self.assertIn(fremd.machine_id("Offizier-Rechner"), alles)

    # -- Verdichtung nach 30 Tagen ---------------------------------------------------------------------------------------------
    def test_tageswerte_nachgerechnet(self):
        stunden = [(T0, {7: (10, 100, 50, 20)}), (T0 + 3600, {7: (30, 300, 40, None)}), (T0 + 7200, {7: (20, 200, None, 40), 8: (5, 6, 7, 8)})]
        rows = gzip.decompress(verlauf.tages_datei("2026-12-04", stunden)).decode().split("\n")
        self.assertEqual(rows[0], "GSVERLAUF1-TAG|2026-12-04|2|" + verlauf.TAGE_FELDER + "|staende=3")
        # 7: minBuyout 10,30,20 -> Median 20, Min 10, Max 30; median 100,300,200 -> Median 200, Q25 Rang ceil(0,75)=1 -> 100,
        #    Q75 Rang ceil(2,25)=3 -> 300; letzte bekannte Menge 40 (Stunde 3 leer); absatz Mittel (20+40)/2 = 30; 3 Stände
        self.assertEqual(rows[1], "7:20:10:30:200:100:300:40:30:3")
        self.assertEqual(rows[2], "8:5:5:5:6:6:6:7:8:1")

    def test_verdichtung_nach_frist(self):
        orig = verlauf.STUNDEN_TAGE
        verlauf.STUNDEN_TAGE = 2
        try:
            start = T0 - T0 % 86400                                        # 00:00 UTC
            preis = lambda t: [f"2589:{100 + int((t - start) // 3600)}:{50 + int((t - start) // 3600) % 24}:1000:1:1:1:1:10"]
            self.net.rows = preis
            for h in range(4 * 24):
                self.clock[0] = start + h * 3600 + 17 * 60
                self.lauf()
        finally:
            verlauf.STUNDEN_TAGE = orig
        _c, files = self.zweig()
        tage = sorted(p for p in files if p.startswith(verlauf.TAGE))
        tag0 = time.strftime("%Y-%m-%d", time.gmtime(start))
        self.assertEqual(tage[0], f"{verlauf.TAGE}{tag0}.csv.gz")
        self.assertFalse(any(p.startswith(f"verlauf/{tag0}/") for p in files))   # Stundendateien des Tages entfernt
        rows = gzip.decompress(files[tage[0]]).decode().split("\n")
        self.assertTrue(rows[0].endswith("|staende=24|quelle=f0,z24"), rows[0])        # VERLAUF-DB1: Quelle je Art im Kopf
        # Tag 0: minBuyout 50..73 -> Median der 24 Werte (61+62)/2 = 61,5 -> 62; Min 50; Max 73; median 100..123 -> (111+112)/2 -> 112
        self.assertTrue(rows[1].startswith("2589:62:50:73:112:"), rows[1])
        self.assertIn(tag0, self.index()["verdichtet_tage"])
        self.assertEqual(len(self.index()["staende"]), 96)                 # Index behält alle Stände

    # -- Zeitplan "17,47": nie zwei Abrufe in < 1 Std. (Auflage 05:10) -----------------------------------------------------------
    def zeitplan(self, minuten, stunden=72, seed=1, uploader=True):
        rnd = random.Random(seed)
        rechner = [self.uploader(n, AHledger(self.clock)) for n in ("PC", "Laptop")] if uploader else []
        laeufe = []
        for h in range(stunden):
            for m in minuten:
                laeufe.append(T0 - T0 % 3600 + h * 3600 + m * 60 + rnd.choice([0, 0, 0, 60, 300, 480, 900, 1500]))   # GitHub-Verspätung
        laeufe.sort()
        t = laeufe[0]
        i = 0
        while i < len(laeufe):
            self.clock[0] = t
            while i < len(laeufe) and laeufe[i] <= t:
                self.lauf()
                i += 1
            for f, _n in rechner:
                f.tick()
            t += 60
        abrufe = sorted([c for c, _h in self.net.calls] + [c for _f, n in rechner for c, _h in n.calls])
        return abrufe, self.index()["luecken_zahl"]

    def test_zwei_laeufe_je_stunde_nie_zwei_abrufe(self):
        abrufe, lk = self.zeitplan((17, 47))
        for a, b in zip(abrufe, abrufe[1:]):
            self.assertGreaterEqual(b - a, fremd.INTERVALL)
        self.assertGreater(len(abrufe), 40)
        self.out.append(f"MESSUNG 17,47: Abrufe {len(abrufe)}, ausgefallene Stunden {lk}")

    def test_ein_lauf_je_stunde_luecken_gezaehlt(self):
        abrufe, lk = self.zeitplan((17,), uploader=False)
        for a, b in zip(abrufe, abrufe[1:]):
            self.assertGreaterEqual(b - a, fremd.INTERVALL)
        self.assertGreater(lk, 0)                                          # Verspätung -> Stunde fällt aus (Befund Auflage)


if __name__ == "__main__":
    unittest.main()
