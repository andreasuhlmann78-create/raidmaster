"""AUFTRAG HIST-WAECHTER1 (Nutzer 07.12. 07:50/07:52): Wächter für Preisgeschichte, Stunden-Job und Training – nie aufgeben, wachsende Pause 5/15/30/60,
Runner-Ausweichen, nie zwei Läufe, Meldungen nicht öfter als erlaubt."""
from __future__ import annotations

import io
import json
import os
import sys
import time
import unittest
import urllib.error

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import hist_waechter as hw  # noqa: E402
import historie  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

J = 1796650000
M = 60


def zeit(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def run(status, t_start, t_ende=None, concl=None, rid=1):
    return {"id": rid, "status": status, "conclusion": concl, "created_at": zeit(t_start), "updated_at": zeit(t_ende or t_start)}


class Entscheide(unittest.TestCase):
    def test_laeuft_oder_wartet_frisch_nichts(self):
        for st_lauf in ("in_progress", "queued"):
            st = {}
            (a, _i), m = hw.entscheide("historie.yml", [run(st_lauf, J - 5 * M)], J, st, True, False)
            self.assertEqual((a, m), ("nichts", []))

    def test_runner_weg_ausweichen(self):
        st = {}
        (a, i), m = hw.entscheide("historie.yml", [run("queued", J - 21 * M, rid=77)], J, st, True, False)
        self.assertEqual((a, i), ("ausweichen", [77]))
        (a, _i), _m = hw.entscheide("historie.yml", [run("queued", J - 21 * M, rid=78)], J + 4 * M, st, True, False)
        self.assertEqual(a, "nichts")                                                  # Pause 5 Min. gilt auch hier
        (a, _i), _m = hw.entscheide("historie.yml", [run("queued", J - 21 * M, rid=78)], J + 20 * M, st, False, False)
        self.assertEqual(a, "nichts")                                                  # nichts offen -> nicht ausweichen

    def test_kette_ruhe_20_min(self):
        st = {}
        fertig = [run("completed", J - 40 * M, J - 10 * M, "success")]
        self.assertEqual(hw.entscheide("historie.yml", fertig, J, st, True, False)[0][0], "nichts")
        fertig = [run("completed", J - 40 * M, J - 21 * M, "failure")]
        (a, _i), m = hw.entscheide("historie.yml", fertig, J, st, True, False)
        self.assertEqual((a, m, st["stufe"] if "stufe" in st else 0), ("anstossen", [], 0))   # 1. Anstoss: keine Meldung
        self.assertEqual(st["grund"], "letzter Lauf failure")

    def test_nie_aufgeben_wachsende_pause_und_meldungen(self):
        """gestoppt 1..10: Anstösse mit Pausen 5, 15, 30, 60, 60, … Min.; Meldung höchstens 1× je 6 Std.; nie Schluss."""
        st, t, anstoesse, meld = {}, J, [], []
        fertig = [run("completed", J - 60 * M, J - 30 * M, "failure")]
        while t < J + 12 * 3600:
            (a, _i), m = hw.entscheide("historie.yml", fertig, t, st, True, False)
            if a == "anstossen":
                anstoesse.append((t - J) // M)
            meld += [(t, x) for x in m]
            t += 30 * M                                                                # Wächter alle 30 Min.
        # 0: Stufe 0; +30 (≥ 5): Stufe 1; +60 (≥ 15): 2; +90 (≥ 30): 3; +150 (≥ 60): 4; danach alle 60 Min.
        self.assertEqual(anstoesse[:6], [0, 30, 60, 90, 150, 210])
        self.assertEqual([y - x for x, y in zip(anstoesse[4:], anstoesse[5:])], [60] * (len(anstoesse) - 5))
        self.assertEqual(len(anstoesse), 14)                                            # 0, 30, 60, 90, dann 150 … 690: nach 12 Std. immer noch dran
        self.assertEqual([x[0] - J for x in meld], [30 * M, 30 * M + 6 * 3600])         # ab Stufe 1, dann frühestens nach 6 Std.
        self.assertIn("Kette Preisgeschichte steht seit 1,0 Std. – Grund: letzter Lauf failure – Wächter versucht weiter (nächster Versuch in 15 Min.).",
                      meld[0][1])

    def test_pause_genau(self):
        for stufe, minuten in ((0, 5), (1, 5), (2, 15), (3, 30), (4, 60), (9, 60)):
            st = {"stufe": stufe - 1 if stufe else 0, "letzter_anstoss": J, "steht_seit": J}
            fertig = [run("completed", J - 60 * M, J - 30 * M, "failure")]
            soll_stufe = stufe if stufe else 1
            self.assertEqual(hw.pause(soll_stufe - 1), hw.PAUSEN_MIN[min(soll_stufe - 1, 3)] * 60)
            (a, _i), _m = hw.entscheide("historie.yml", fertig, J + hw.pause(st["stufe"]) - 1, dict(st), True, False)
            self.assertEqual(a, "nichts")
            (a, _i), _m = hw.entscheide("historie.yml", fertig, J + hw.pause(st["stufe"]), dict(st), True, False)
            self.assertEqual(a, "anstossen")

    def test_erfolg_setzt_zurueck_und_meldet_1x(self):
        st = {"stufe": 3, "letzter_anstoss": J - 10 * M, "steht_seit": J - 5 * 3600, "gemeldet": J - 3600, "grund": "x"}
        (a, _i), m = hw.entscheide("historie.yml", [run("in_progress", J - 5 * M)], J, st, True, True)
        self.assertEqual((a, m), ("nichts", ["Preisgeschichte läuft wieder."]))
        self.assertEqual((st["stufe"], st["steht_seit"], st["gemeldet"]), (0, 0, 0))
        (_a, _i), m = hw.entscheide("historie.yml", [run("in_progress", J - 5 * M)], J + 30 * M, st, True, True)
        self.assertEqual(m, [])                                                        # "läuft wieder" nur 1×

    def test_fertig_nichts(self):
        st = {"stufe": 2, "letzter_anstoss": J - 3600, "steht_seit": J - 7200}
        (a, _i), m = hw.entscheide("historie.yml", [run("completed", J - 7200, J - 3600, "success")], J, st, False, False)
        self.assertEqual((a, m, st["stufe"]), ("nichts", [], 0))

    def test_stundenjob_und_training(self):
        st = {}
        (a, _i), m = hw.entscheide("ahledger.yml", [run("completed", J - 3 * 3600, J - 3 * 3600 + 60, "failure")], J, st, True, False,
                                   "letzter erfolgreicher Lauf vor 3,0 Std.")
        self.assertEqual(a, "anstossen")                                               # Takt: keine 20-Min.-Ruhe nötig
        (a, _i), m = hw.entscheide("training.yml", [run("in_progress", J - 60)], J, {}, True, False)
        self.assertEqual(a, "nichts")


class FakeJob:
    def __init__(self, runs=None, erfolg=None, fehler=None):
        self.r, self.e, self.f = runs or {}, erfolg or {}, fehler or set()
        self.anstoss, self.abbruch = [], []

    def runs(self, d):
        if d in self.f:
            raise OSError("kein Netz")
        return self.r.get(d, [])

    def letzter_erfolg(self, d):
        return self.e.get(d, 0)

    def anstossen(self, d, ref, runner=None):
        self.anstoss.append((d, ref, runner))

    def abbrechen(self, rid):
        self.abbruch.append(rid)


class Lauf(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.logs = []
        self.lage = {"haupt": True, "nachziehen": False, "fortschritt": 100, "fertig": [], "format": []}
        self.alt = hw.kette_lage, hw.speicher, hw.forever_meldungen
        hw.kette_lage = lambda api, rng, now, log: self.lage
        hw.forever_meldungen = lambda job, api, jetzt, st: []          # eigener Test: Klasse Forever
        self.sp = {"repo_kb": 1000, "zweige": {"historie": 5 * 1048576}, "groesste": ["historie:h/0001.json.gz", 1048576]}
        hw.speicher = lambda api: self.sp

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        hw.kette_lage, hw.speicher, hw.forever_meldungen = self.alt

    def zustand(self):
        z, _h = hw.lies_zustand(self.api)
        return z

    def test_alle_drei_und_zustand(self):
        job = FakeJob({"historie.yml": [run("completed", J - 3600, J - 30 * M, "failure")],
                       "ahledger.yml": [run("completed", J - 3 * 3600, J - 3 * 3600, "failure")], "training.yml": [run("in_progress", J - 60)]},
                      {"ahledger.yml": J - 3 * 3600, "training.yml": J - 3600, "waechter_training.yml": J - 60})
        erg = hw.lauf(job, self.api, "main", "30d", J, self.logs.append)
        self.assertEqual(erg, {"historie.yml": "anstossen", "ahledger.yml": "anstossen", "training.yml": "nichts", "waechter_training.yml": "nichts"})
        self.assertEqual(job.anstoss, [("historie.yml", "main", None), ("ahledger.yml", "main", None)])
        z = self.zustand()
        self.assertEqual(z["ablaeufe"]["historie.yml"]["fortschritt"], 100)
        self.assertEqual(z["gerechnet"], J)

    def test_ein_fehler_haelt_andere_nicht_auf(self):
        job = FakeJob({"ahledger.yml": [run("completed", J - 3 * 3600, J - 3 * 3600, "failure")]}, {"ahledger.yml": J - 3 * 3600},
                      fehler={"historie.yml"})
        erg = hw.lauf(job, self.api, "main", "7d", J, self.logs.append)
        self.assertEqual((erg["historie.yml"], erg["ahledger.yml"]), ("fehler", "anstossen"))
        self.assertIn("Wächter Preisgeschichte: Fehler (OSError: kein Netz)", "\n".join(self.logs))

    def test_ausweichen_bricht_ab_und_stoesst_auf_ubuntu_an(self):
        job = FakeJob({"historie.yml": [run("queued", J - 25 * M, rid=5)]})
        hw.lauf(job, self.api, "main", "7d", J, self.logs.append)
        self.assertEqual((job.abbruch, job.anstoss[0]), ([5], ("historie.yml", "main", "ubuntu-latest")))

    def test_ausweichen_bricht_alle_wartenden_ab(self):
        """Befund 22.12.: ein älterer wartender Lauf (05:16 queued) hielt die concurrency-Gruppe, der Ausweich-Lauf blieb "pending" dahinter.
        Jetzt werden ALLE wartenden Läufe abgebrochen (auch der frühere Ausweich-Lauf in "pending"); laufende bleiben."""
        job = FakeJob({"ahledger.yml": [run("pending", J - 59 * M, rid=9), run("in_progress", J - 70 * M, rid=8),
                                        run("queued", J - 2 * 3600, rid=7), run("completed", J - 3 * 3600, J - 3 * 3600, "success", rid=6)]},
                      {"ahledger.yml": J - 3 * 3600, "training.yml": J})
        hw.lauf(job, self.api, "main", "7d", J, self.logs.append)
        self.assertEqual(job.abbruch, [9, 7])                              # pending + queued, nicht in_progress
        self.assertIn(("ahledger.yml", "main", "ubuntu-latest"), job.anstoss)

    def test_markt_fertig_und_alle_fertig_je_1x(self):
        job = FakeJob({"historie.yml": [run("completed", J - 3600, J - 3000, "success")]}, {"ahledger.yml": J, "training.yml": J,
                                                                                          "waechter_training.yml": 10 ** 10})
        self.lage = dict(self.lage, fertig=["forever.pvp.horde.eu"])
        hw.lauf(job, self.api, "main", "30d", J, self.logs.append)
        self.lage = dict(self.lage, haupt=False, fortschritt=200, fertig=["forever.pvp.horde.eu", "forever.pvp.alliance.eu"])
        hw.lauf(job, self.api, "main", "30d", J + 1800, self.logs.append)
        hw.lauf(job, self.api, "main", "30d", J + 3600, self.logs.append)
        texte = [m["text"] for m in self.zustand()["meldungen"]]
        self.assertEqual(texte, ["Markt forever.pvp.horde.eu fertig (Preisgeschichte 30d).", "Markt forever.pvp.alliance.eu fertig (Preisgeschichte 30d).",
                                 "Alle Märkte fertig (Preisgeschichte 30d)."])
        self.assertEqual(job.anstoss, [("historie.yml", "main", None)])                # nach "alle fertig" kein Anstoss mehr

    def test_fortschritt_ist_erfolg(self):
        job = FakeJob({"historie.yml": [run("completed", J - 3600, J - 30 * M, "failure")]})
        hw.lauf(job, self.api, "main", "7d", J, self.logs.append)
        hw.lauf(job, self.api, "main", "7d", J + 30 * M, self.logs.append)              # kein Fortschritt -> Stufe 1
        self.assertEqual(self.zustand()["ablaeufe"]["historie.yml"]["stufe"], 1)
        self.lage = dict(self.lage, fortschritt=150)
        job.r["historie.yml"] = [run("in_progress", J + 50 * M)]
        hw.lauf(job, self.api, "main", "7d", J + 60 * M, self.logs.append)
        st = self.zustand()["ablaeufe"]["historie.yml"]
        self.assertEqual((st["stufe"], st["fortschritt"]), (0, 150))
        self.assertEqual(self.zustand()["meldungen"][-1]["text"], "Preisgeschichte läuft wieder.")

    def test_nachziehen_haelt_kette_am_laufen_alle_fertig_nur_1x(self):
        job = FakeJob({"historie.yml": [run("completed", J - 3600, J - 30 * M, "success")]}, {"ahledger.yml": J, "training.yml": J})
        self.lage = dict(self.lage, haupt=False, nachziehen=True, fertig=["forever.pvp.horde.eu"])
        erg = hw.lauf(job, self.api, "main", "30d", J, self.logs.append)
        self.assertEqual(erg["historie.yml"], "anstossen")
        hw.lauf(job, self.api, "main", "30d", J + 86400, self.logs.append)               # nächster Tag: wieder Nachziehen
        texte = [m["text"] for m in self.zustand()["meldungen"]]
        self.assertEqual(texte.count("Alle Märkte fertig (Preisgeschichte 30d)."), 1)

    def test_format_meldung_1x_je_ereignis(self):
        job = FakeJob({"historie.yml": [run("completed", J - 3600, J - 30 * M, "failure")]}, {"ahledger.yml": J, "training.yml": J})
        self.lage = dict(self.lage, format=[("forever.pvp.horde.eu", 77, ["series[].min"])])
        hw.lauf(job, self.api, "main", "7d", J, self.logs.append)
        hw.lauf(job, self.api, "main", "7d", J + 30 * M, self.logs.append)
        self.lage = dict(self.lage, format=[("forever.pvp.horde.eu", 99, ["series"])])
        hw.lauf(job, self.api, "main", "7d", J + 60 * M, self.logs.append)
        texte = [m["text"] for m in self.zustand()["meldungen"] if m["text"].startswith("Format")]
        self.assertEqual(texte, ["Format geändert (Preisgeschichte, Markt forever.pvp.horde.eu): fehlende Felder series[].min – alte Daten bleiben, "
                                 "Läufe stoppen nach 3 solchen Antworten, bis es geklärt ist.",
                                 "Format geändert (Preisgeschichte, Markt forever.pvp.horde.eu): fehlende Felder series – alte Daten bleiben, "
                                 "Läufe stoppen nach 3 solchen Antworten, bis es geklärt ist."])
        self.assertIn("Format der AHledger-Antwort geändert", self.zustand()["ablaeufe"]["historie.yml"]["grund"])

    def test_speicher_meldung_ab_70_prozent_1x_je_tag(self):
        job = FakeJob({}, {"ahledger.yml": J, "training.yml": J})
        self.lage = dict(self.lage, haupt=False)
        self.sp = {"repo_kb": int(0.7 * 5 * 1048576) - 1, "zweige": {}, "groesste": ["x", int(0.7 * 100 * 1048576) - 1]}
        hw.lauf(job, self.api, "main", "7d", J, self.logs.append)
        self.assertFalse([m for m in self.zustand()["meldungen"] if m["text"].startswith("Speicher")])   # knapp darunter: still
        self.sp = {"repo_kb": int(0.7 * 5 * 1048576), "zweige": {}, "groesste": ["historie:h/0002.json.gz", int(0.7 * 100 * 1048576)]}
        for k in range(3):
            hw.lauf(job, self.api, "main", "7d", J + k * 3600, self.logs.append)
        hw.lauf(job, self.api, "main", "7d", J + 86400, self.logs.append)
        sp = [m["text"] for m in self.zustand()["meldungen"] if m["text"].startswith("Speicher")]
        self.assertEqual(len(sp), 2)                                                     # 1× je Tag
        self.assertEqual(sp[0], "Speicher: Daten-Repo 3.50 GB (≥ 70 % von 5 GB); Datei historie:h/0002.json.gz 70.0 MB (≥ 70 % von 100 MB) – bitte "
                                "verdichten planen (Vorschlag im Bericht); der Wächter löscht nie etwas.")
        self.assertEqual(self.zustand()["speicher"]["repo_kb"], int(0.7 * 5 * 1048576))

    def test_meldungen_begrenzt(self):
        z = {"format": 1, "ablaeufe": {}, "meldungen": [{"zeit": k, "text": "x"} for k in range(60)], "maerkte_fertig": []}
        hw.schreibe_zustand(self.api, z, None)
        hw.lauf(FakeJob(), self.api, "main", "7d", J, self.logs.append)
        self.assertEqual(len(self.zustand()["meldungen"]), hw.MELDUNGEN_MAX)


class Forever(unittest.TestCase):
    """FOREVER-WACHE1: Lauf rot -> 1 Meldung je Folge + Entwarnung; Uploader-Tabelle > 3 Std. alt/fehlt -> 1 Meldung je Zustand + Entwarnung."""

    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.st = {}

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def tabelle(self, stand, roh=None):
        body = roh if roh is not None else json.dumps({"stand": stand, "aktiv": True}).encode()
        c = self.api.commit("x", self.api.make_tree({"forever.json": self.api.blob(body), "forever.txt": self.api.blob(b"x")}))
        if self.api.head("forever"):
            self.api.set_ref("forever", c)
        else:
            self.api.create_ref("forever", c)

    def m(self, runs, jetzt=J):
        return hw.forever_meldungen(FakeJob({"forever.yml": runs}), self.api, jetzt, self.st)

    def test_gruen_und_frisch_still(self):
        self.tabelle(J - 1200)
        self.assertEqual(self.m([run("completed", J - 900, J - 800, "success")]), [])

    def test_rot_einmal_je_folge_dann_entwarnung(self):
        self.tabelle(J - 1200)
        m1 = self.m([run("completed", J - 900, J - 800, "failure", rid=2), run("completed", J - 4500, J - 4400, "success", rid=1)])
        self.assertEqual(len(m1), 1)
        self.assertIn("Forever-Preis: Lauf ", m1[0])
        self.assertIn(" rot – Grund steht im Lauf-Protokoll (Schritt Wache)", m1[0])
        self.assertEqual(self.m([run("completed", J + 2700, J + 2800, "failure", rid=3)], J + 3000), [])          # gleiche Folge: still
        self.assertEqual(self.m([run("in_progress", J + 6300, rid=4), run("completed", J + 2700, J + 2800, "failure", rid=3)], J + 6400), [])
        m2 = self.m([run("completed", J + 6300, J + 6400, "success", rid=4)], J + 6500)
        self.assertEqual(len(m2), 1)
        self.assertIn("Forever-Preis: wieder grün (", m2[0])
        self.tabelle(J + 9000)                                         # Tabelle bleibt frisch (nur Lauf-Folge prüfen)
        self.assertEqual(self.m([run("completed", J + 9900, J + 10000, "success", rid=5)], J + 10100), [])

    def test_abgebrochen_ist_kein_rot(self):
        self.tabelle(J - 1200)
        self.assertEqual(self.m([run("completed", J - 900, J - 800, "cancelled")]), [])

    def test_tabelle_alt_1x_dann_entwarnung(self):
        self.tabelle(J - 3 * 3600 - 1)
        m1 = self.m([])
        self.assertEqual(len(m1), 1)
        self.assertIn("Tabelle für die Uploader seit ", m1[0])
        self.assertIn("ohne neuen Stand (vor 3,0 Std.)", m1[0])
        self.assertEqual(self.m([], J + 3600), [])
        self.tabelle(J + 3000)
        self.assertEqual(self.m([], J + 3600), [f"Forever-Preis: Tabelle für die Uploader wieder frisch (Stand {hw._uhr(J + 3000)})."])

    def test_genau_3_std_still(self):
        self.tabelle(J - 3 * 3600)
        self.assertEqual(self.m([]), [])

    def test_zweig_fehlt_oder_kaputt(self):
        self.assertIn("fehlt oder unlesbar", self.m([])[0])
        for roh in (b"{kaputt", b'{"stand": "1"}', b'{"stand": true}'):
            with self.subTest(roh=roh):
                self.st = {}
                self.tabelle(0, roh)
                self.assertIn("fehlt oder unlesbar", self.m([])[0])

    def test_kein_geheimnis_in_meldungen(self):
        self.tabelle(J - 5 * 3600)
        for x in self.m([run("completed", J - 900, J - 800, "failure")]):
            self.assertNotIn("http", x)
            self.assertNotIn(TOKEN, x)

    def test_lauf_ruft_forever_und_fehler_haelt_nichts_auf(self):
        hw.kette_lage, alt_k = (lambda api, rng, now, log: {"haupt": False, "nachziehen": False, "fortschritt": 0, "fertig": [], "format": []}), hw.kette_lage
        hw.speicher, alt_s = (lambda api: {"repo_kb": 1, "zweige": {}, "groesste": ["x", 1]}), hw.speicher
        logs = []
        try:
            self.tabelle(J - 1200)
            hw.lauf(FakeJob({"forever.yml": [run("completed", J - 900, J - 800, "failure")]}, {"ahledger.yml": J, "training.yml": J}),
                    self.api, "main", "30d", J, logs.append)
            self.assertTrue(any(x.startswith("MELDUNG: Forever-Preis: Lauf ") for x in logs), logs)
            z, _ = hw.lies_zustand(self.api)
            self.assertTrue(z["forever"]["rot_seit"])
            logs.clear()
            hw.lauf(FakeJob({}, {"ahledger.yml": J, "training.yml": J}, fehler={"forever.yml"}), self.api, "main", "30d", J + 3600, logs.append)
            self.assertTrue(any(x.startswith("Wächter Forever: Fehler (OSError") for x in logs), logs)
        finally:
            hw.kette_lage, hw.speicher = alt_k, alt_s


class KetteLage(unittest.TestCase):
    def test_summe_und_fertig(self):
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        self.addCleanup(setattr, daten.urllib.request, "urlopen", orig)
        api = daten.GitHubAPI(gh.repo, TOKEN)
        gh.refs["main"] = "0" * 40
        idx = {"format": 2, "items": {"1": {"7d": [200, 10, 9]}, "2": {"7d": [404, 20, 0]}, "3": {"30d": [200, 300, 9], "7d": [200, 4000, 9]}},
               "fertig": {"7d": 1}, "format_geaendert": {"zeit": 77, "fehlend": ["series[].min"]}}
        gh.refs[historie.ZWEIG] = api.commit("x", api.make_tree({historie.INDEX: api.blob(json.dumps(idx).encode())}))
        alt = historie.waehle_markt, historie.waehle_nachziehen
        historie.waehle_markt = lambda api, rng, now, log: (None, [])
        historie.waehle_nachziehen = lambda api, now, log: "forever.pvp.horde.eu"
        try:
            self.assertEqual(hw.kette_lage(api, "7d", J, print),
                             {"haupt": False, "nachziehen": True, "fortschritt": 10 + 20 + 300 + 4000, "fertig": ["forever.pvp.horde.eu"],
                              "format": [("forever.pvp.horde.eu", 77, ["series[].min"])]})   # Fortschritt = Summe ALLER Abrufzeiten
            self.assertEqual(hw.kette_lage(api, "30d", J, print)["fertig"], [])
        finally:
            historie.waehle_markt, historie.waehle_nachziehen = alt


class Speicher(unittest.TestCase):
    def test_zweige_und_groesste(self):
        gh = FakeGitHub()
        orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = gh
        self.addCleanup(setattr, daten.urllib.request, "urlopen", orig)
        api = daten.GitHubAPI(gh.repo, TOKEN)
        gh.refs["main"] = "0" * 40
        gh.refs[historie.ZWEIG] = api.commit("x", api.make_tree({"a": api.blob(b"x" * 10), "b": api.blob(b"y" * 30)}))
        sp = hw.speicher(api)
        self.assertEqual((sp["zweige"], sp["groesste"]), ({historie.ZWEIG: 40}, [f"{historie.ZWEIG}:b", 30]))


class Api(unittest.TestCase):
    def test_anstossen_422_ohne_runner_und_abbrechen_409(self):
        gesehen = []

        class R:
            def __init__(s, b=b""):
                s.b = b

            def __enter__(s):
                return s

            def __exit__(s, *a):
                return False

            def read(s):
                return s.b

        def opener(req, timeout=None):
            body = json.loads(req.data) if req.data else None
            gesehen.append((req.get_method(), req.full_url, body))
            if body and "inputs" in body:
                raise urllib.error.HTTPError(req.full_url, 422, "x", {}, io.BytesIO(b""))
            if req.full_url.endswith("/cancel"):
                raise urllib.error.HTTPError(req.full_url, 409, "x", {}, io.BytesIO(b""))
            return R()
        j = hw.GitHubJob("o/r", "t", opener)
        j.anstossen("ahledger.yml", "main", runner="ubuntu-latest")
        j.abbrechen(9)
        self.assertEqual([g[2] for g in gesehen[:2]], [{"ref": "main", "inputs": {"runner": "ubuntu-latest"}}, {"ref": "main"}])
        self.assertTrue(gesehen[2][1].endswith("/repos/o/r/actions/runs/9/cancel"))


class Vorlagen(unittest.TestCase):
    def test_yml(self):
        import yaml
        w = yaml.safe_load(open(os.path.join(HERE, "zentral", "hist_waechter.yml"), encoding="utf-8"))
        self.assertEqual(w[True]["schedule"][0]["cron"], "7,37 * * * *")              # nicht :00, nicht 15–19
        self.assertEqual(w["permissions"]["actions"], "write")
        self.assertEqual(w["concurrency"]["group"], "waechter")
        h = open(os.path.join(HERE, "zentral", "historie.yml"), encoding="utf-8").read()
        self.assertIn("inputs.runner != '' && inputs.runner || (vars.RUNNER_LANG && fromJSON(vars.RUNNER_LANG)) || 'ubuntu-latest'", h)
        self.assertIn('"inputs":{"runner":"${{ inputs.runner }}"}', h)


if __name__ == "__main__":
    unittest.main()
