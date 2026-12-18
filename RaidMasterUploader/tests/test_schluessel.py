"""UPLOADER-SCHLÜSSEL (Uploader 2.3.45; Plan 2026-12-07-0906, angenommen ARBEIT-1150 08.12. 11:50): Ablaufdatum des Schlüssels aus dem GitHub-Kopf,
stand.json, Statuszeile, Warnung 30/7 Tage (je Schwelle höchstens 1× am Tag), Schluessel-tauschen.bat (alter bleibt bei jedem Fehler), Bot-Meldung
über den Wächter (nie Rechner-Namen), nie ein Schlüssel in einer Ausgabe."""
from __future__ import annotations

import json
import os
import re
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
import hist_waechter as hw  # noqa: E402
import test_daten as td  # noqa: E402
import test_hist_waechter as thw  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

NEU = "github_pat_NEUERSCHLUESSEL_0987654321xyz"
REPO = "ich/goldsentinel-daten"


def mitternacht(tag: str) -> float:
    return time.mktime(time.strptime(tag + " 12:00", "%Y-%m-%d %H:%M"))


class Datum(unittest.TestCase):
    def test_kopf_lesen(self):
        self.assertEqual(daten.ablauf_tag("2027-02-09 12:00:00 +0100"), "2027-02-09")
        self.assertEqual(daten.ablauf_tag("2027-11-12 00:00:00 UTC"), "2027-11-12")
        for x in ("", None, "nie", "09.02.2027"):
            self.assertEqual(daten.ablauf_tag(x), "")
        self.assertEqual(daten.tag_text("2027-02-09"), "09.02.2027")

    def test_schwellen(self):
        m = daten.ablauf_meldung
        self.assertIsNone(m("2027-02-09", "2027-01-09"))                                  # 31 Tage
        self.assertEqual(m("2027-02-09", "2027-01-10")[0], 30)
        self.assertIn("in 30 Tagen", m("2027-02-09", "2027-01-10")[1])
        self.assertEqual(m("2027-02-09", "2027-02-01")[0], 30)                           # 8 Tage
        self.assertEqual(m("2027-02-09", "2027-02-02")[0], 7)
        self.assertIn("morgen", m("2027-02-09", "2027-02-08")[1])
        self.assertIn("heute", m("2027-02-09", "2027-02-09")[1])
        self.assertEqual(m("2027-02-09", "2027-02-10")[0], 0)
        self.assertIn("abgelaufen", m("2027-02-09", "2027-02-10")[1])
        self.assertIsNone(m("", "2027-02-10"))
        # Sommerzeit-Wechsel dazwischen (28.03.2027): trotzdem ganze Tage
        self.assertEqual(m("2027-04-04", "2027-03-28")[0], 7)
        self.assertIn("in 7 Tagen", m("2027-04-04", "2027-03-28")[1])
        for t in (m("2027-02-09", "2027-01-10"), m("2027-02-09", "2027-02-10")):
            self.assertIn("Schluessel-tauschen.bat", t[1])


class Netz(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.logs: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.d, ignore_errors=True)

    def config(self, token=TOKEN):
        daten.save_config(self.d, REPO, token)

    def lies_token(self):
        return json.load(open(os.path.join(self.d, daten.DATEN_CONFIG), encoding="utf-8"))["token"]

    def nie_ein_schluessel(self):
        alles = "\n".join(self.logs)
        for t in (TOKEN, NEU, "TESTGEHEIM", "NEUERSCHLUESSEL"):
            self.assertNotIn(t, alles)


class Kopf(Netz):
    def test_api_merkt_den_tag(self):
        api = daten.GitHubAPI(REPO, TOKEN)
        api.repo_info()
        self.assertEqual(api.ablauf, "")                                                  # ohne Kopf: unbekannt
        self.gh.ablauf = "2027-02-09 12:00:00 +0100"
        api.repo_info()
        self.assertEqual(api.ablauf, "2027-02-09")
        self.gh.ablauf = None
        api.repo_info()
        self.assertEqual(api.ablauf, "2027-02-09")                                        # bleibt

    def test_kopf_auch_bei_fehler(self):
        api = daten.GitHubAPI(REPO, TOKEN)
        err = daten.urllib.error.HTTPError("u", 404, "x", {daten.ABLAUF_KOPF: "2027-11-12 00:00:00 UTC"}, None)
        err.read = lambda: b"{}"
        self.gh.fail = err
        with self.assertRaises(daten.GitHubError):
            api.repo_info()
        self.assertEqual(api.ablauf, "2027-11-12")

    def test_verbindung_testen_zeigt_datum(self):
        self.gh.ablauf = "2027-02-09 12:00:00 +0100"
        self.assertTrue(daten.test_connection({"repo": REPO, "token": TOKEN}, self.logs.append))
        self.assertIn("Schlüssel gültig bis 09.02.2027.", self.logs)
        self.gh.ablauf = None
        self.logs.clear()
        daten.test_connection({"repo": REPO, "token": TOKEN}, self.logs.append)
        self.assertTrue(self.logs[-1].startswith("Ablaufdatum des Schlüssels unbekannt"))
        self.nie_ein_schluessel()


class Lieferung(unittest.TestCase):
    """stand.json, Statuszeile und Warnung über die echte Lieferung (Hilfen aus test_daten.Lieferung, ohne deren Tests zu wiederholen)."""
    setUp, tearDown, make, write, run_until = (td.Lieferung.setUp, td.Lieferung.tearDown, td.Lieferung.make, td.Lieferung.write,
                                               td.Lieferung.run_until)

    def test_stand_json_und_statuszeile(self):
        self.gh.ablauf = "2027-02-09 12:00:00 +0100"
        self.write("AHSentinel.lua", "AHSentinelDB = { 1 }\n", td.T0)
        self.run_until(td.T0 + 1, td.T0 + 20)
        stand = json.loads(self.gh.files()["stand.json"])
        self.assertEqual(stand["PC"]["schluessel_ablauf"], "2027-02-09")
        self.assertEqual(self.st["daten"]["schluessel_ablauf"], "2027-02-09")
        self.assertIn("Schlüssel bis 09.02.2027", self.dl.status_line())

    def test_ohne_kopf_kein_feld(self):
        self.write("AHSentinel.lua", "AHSentinelDB = { 1 }\n", td.T0)
        self.run_until(td.T0 + 1, td.T0 + 20)
        self.assertNotIn("schluessel_ablauf", json.loads(self.gh.files()["stand.json"])["PC"])
        self.assertNotIn("Schlüssel bis", self.dl.status_line())

    def test_warnung_nach_upload_und_beim_start(self):
        tag = time.strftime("%Y-%m-%d", time.localtime(td.T0 + 20 * 86400))                  # in 20 Tagen
        self.gh.ablauf = tag + " 12:00:00 +0100"
        self.write("AHSentinel.lua", "AHSentinelDB = { 1 }\n", td.T0)
        self.run_until(td.T0 + 1, td.T0 + 20)
        warn = [x for x in self.logs if "WARNUNG" in x]
        self.assertEqual(len(warn), 1)
        self.assertIn("in 20 Tagen", warn[0])
        # zweiter Upload am selben Tag: keine zweite Warnung
        self.write("AHSentinel.lua", "AHSentinelDB = { 2 }\n", td.T0 + 100)
        self.run_until(td.T0 + 101, td.T0 + 200)
        self.assertEqual(len([x for x in self.logs if "WARNUNG" in x]), 1)
        # Neustart am nächsten Tag (gemerkter Tag, noch kein Netz): Warnung beim Start
        dl2 = self.make()
        self.assertIsNotNone(dl2.ablauf_pruefen(td.T0 + 86400 + 60))
        self.assertIsNone(dl2.ablauf_pruefen(td.T0 + 86400 + 120))                       # gleicher Tag: nicht nochmals
        # 7-Tage-Schwelle am selben Tag wie eine 30er-Warnung: neue Schwelle -> warnt
        self.st["daten"]["schluessel_ablauf"] = time.strftime("%Y-%m-%d", time.localtime(td.T0 + 86400 + 5 * 86400))
        self.assertIn("in 5 Tagen", dl2.ablauf_pruefen(td.T0 + 86400 + 180))

    def test_keine_warnung_bei_langem_ablauf(self):
        self.gh.ablauf = time.strftime("%Y-%m-%d", time.localtime(td.T0 + 200 * 86400)) + " 00:00:00 UTC"
        self.write("AHSentinel.lua", "AHSentinelDB = { 1 }\n", td.T0)
        self.run_until(td.T0 + 1, td.T0 + 20)
        self.assertFalse([x for x in self.logs if "WARNUNG" in x])


class Tauschen(Netz):
    def tausch(self, eingabe):
        return daten.schluessel_tauschen(self.d, ask_secret=lambda q: eingabe, log=self.logs.append)

    def assert_alt(self):
        self.assertEqual(self.lies_token(), TOKEN)
        self.assertFalse(os.path.exists(os.path.join(self.d, daten.DATEN_CONFIG_ALT)))
        self.nie_ein_schluessel()

    def test_nicht_eingerichtet(self):
        self.assertFalse(self.tausch(NEU))
        self.assertIn("Noch nicht eingerichtet", self.logs[-1])

    def test_enter_bricht_ab(self):
        self.config()
        self.gh.ablauf = "2027-02-09 12:00:00 +0100"
        self.assertFalse(self.tausch(""))
        self.assertIn("Jetziger Schlüssel: Schlüssel gültig bis 09.02.2027.", self.logs)
        self.assertIn(f"Repo: {REPO}", self.logs)
        self.assertEqual(self.logs[-1], "Abgebrochen – nichts geändert.")
        self.assert_alt()

    def test_falsche_form(self):
        self.config()
        self.assertFalse(self.tausch("abc123"))
        self.assertIn("der alte Schlüssel bleibt", self.logs[-1])
        self.assert_alt()

    def test_kein_zugriff(self):
        self.config()
        self.assertFalse(self.tausch(NEU))                                                # NEU kennt GitHub (noch) nicht -> 401
        self.assertIn("Prüfung des neuen Schlüssels fehlgeschlagen", self.logs[-1])
        self.assert_alt()

    def test_nicht_privat(self):
        self.config()
        self.gh.gueltig.add(NEU)
        self.gh.private = False
        self.assertFalse(self.tausch(NEU))
        self.assertIn("NICHT privat", self.logs[-1])
        self.assert_alt()

    def test_schreib_test_scheitert(self):
        self.config()
        self.gh.gueltig.add(NEU)
        self.gh.reject_blob = lambda data: "nur lesen" if data == daten.TAUSCH_TEST else None
        self.assertFalse(self.tausch(NEU))
        self.assertIn("Prüfung des neuen Schlüssels fehlgeschlagen", self.logs[-1])
        self.assert_alt()

    def test_erfolg(self):
        self.config()
        self.gh.gueltig = {NEU}                                                           # der alte gilt nicht mehr (abgelaufen)
        self.gh.ablauf = "2027-12-08 12:00:00 +0100"
        self.assertTrue(self.tausch(NEU))
        self.assertEqual(self.lies_token(), NEU)
        self.assertFalse(os.path.exists(os.path.join(self.d, daten.DATEN_CONFIG_ALT)))   # Kopie nach Erfolg gelöscht
        self.assertTrue(any(x.startswith("Jetziger Schlüssel: nicht mehr gültig") for x in self.logs))
        self.assertIn("Neuer Schlüssel gespeichert (geprüft: Zugriff, privat, Schreiben).", self.logs)
        self.assertEqual(self.logs[-1], "Schlüssel gültig bis 08.12.2027.")
        posted = [u for m, u, _ in self.gh.calls if m == "POST" and u.endswith("/git/blobs")]
        self.assertEqual(len(posted), 1)                                                  # genau ein Schreib-Test
        self.assertIn(daten.git_blob_sha(daten.TAUSCH_TEST), self.gh.blobs)
        self.nie_ein_schluessel()

    def test_speichern_scheitert_alter_zurueck(self):
        self.config()
        self.gh.gueltig.add(NEU)
        alt = daten.save_config

        def kaputt(here, repo, token):
            raise OSError("Platte voll")
        daten.save_config = kaputt
        try:
            self.assertFalse(self.tausch(NEU))
        finally:
            daten.save_config = alt
        self.assertIn("Speichern fehlgeschlagen (OSError) – der alte Schlüssel bleibt.", self.logs)
        self.assert_alt()

    def test_gespeicherte_datei_unlesbar_alter_zurueck(self):
        self.config()
        self.gh.gueltig.add(NEU)
        alt = daten.save_config

        def falsch(here, repo, token):
            with open(os.path.join(here, daten.DATEN_CONFIG), "w", encoding="utf-8") as f:
                f.write("{kaputt")
        daten.save_config = falsch
        try:
            self.assertFalse(self.tausch(NEU))
        finally:
            daten.save_config = alt
        self.assertIn("wiederhergestellt", self.logs[-1])
        self.assert_alt()


class Uploader(unittest.TestCase):
    def test_version_bat_und_aufruf(self):
        src = open(os.path.join(HERE, "uploader.py"), encoding="utf-8").read()
        v = re.search(r'^VERSION = "(\d+)\.(\d+)\.(\d+)"$', src, re.M)       # ab 2.3.45 (2.3.46: AHL-STALL1 11 Felder)
        self.assertGreaterEqual(tuple(int(x) for x in v.groups()), (2, 3, 45))
        self.assertIn('if "--schluessel-tauschen" in sys.argv:', src)
        self.assertIn("daten.schluessel_tauschen(HERE)", src)
        self.assertIn("deliverer.ablauf_pruefen(time.time())", src)
        bat = open(os.path.join(HERE, "Schluessel-tauschen.bat"), "rb").read()
        self.assertIn(b"uploader.py --schluessel-tauschen", bat)
        self.assertNotIn(b"\n", bat.replace(b"\r\n", b""))                                  # nur CRLF
        bat.decode("ascii")                                                                 # ohne Umlaute (Entscheid: Name ohne Umlaut)


class BotMeldung(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(REPO, TOKEN)
        self.jetzt = int(time.mktime(time.strptime("2027-01-10 12:00", "%Y-%m-%d %H:%M")))

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def stand(self, d):
        self.gh.refs["main"] = self.api.commit("S", self.api.make_tree({"stand.json": self.api.blob(json.dumps(d).encode())}))

    def test_meldung_je_tag_und_schwelle_ohne_namen(self):
        j = self.jetzt
        self.stand({"PC-GEHEIMNAME": {"zeit": j - 3600, "schluessel_ablauf": "2027-02-09"},
                    "LAPTOP-GEHEIMNAME": {"zeit": j - 7200, "schluessel_ablauf": "2027-02-09"},
                    "ALT": {"zeit": j - 61 * 86400, "schluessel_ablauf": "2027-01-11"},          # liefert seit 61 Tagen nicht -> zählt nicht
                    "FERN": {"zeit": j, "schluessel_ablauf": "2027-11-12"},
                    "OHNE": {"zeit": j}})
        gem: list = []
        m = hw.schluessel_meldungen(self.api, j, gem)
        self.assertEqual(m, ["Schlüssel fürs Daten-Repo (2 Rechner) läuft in 30 Tagen ab (09.02.2027). Am betroffenen Rechner neuen Schlüssel auf "
                             "github.com erstellen und mit Schluessel-tauschen.bat eintragen."])
        self.assertEqual(gem, ["2027-02-09|30"])
        self.assertEqual(hw.schluessel_meldungen(self.api, j + 86400, gem), [])             # gleiche Schwelle: nie nochmals
        m7 = hw.schluessel_meldungen(self.api, j + 23 * 86400, gem)
        self.assertEqual(len(m7), 1)
        self.assertIn("in 7 Tagen", m7[0])
        weg = hw.schluessel_meldungen(self.api, j + 31 * 86400, gem)
        self.assertIn("ist am 09.02.2027 abgelaufen", weg[0])
        self.assertFalse(any("GEHEIM" in x or "PC" in x or "LAPTOP" in x for x in m + m7 + weg))

    def test_ohne_stand_oder_zweig(self):
        self.gh.refs["main"] = self.api.commit("S", self.api.make_tree({"LIESMICH.md": self.api.blob(b"x")}))
        self.assertEqual(hw.schluessel_meldungen(self.api, self.jetzt, []), [])


class WaechterLauf(unittest.TestCase):
    setUp, tearDown, zustand = thw.Lauf.setUp, thw.Lauf.tearDown, thw.Lauf.zustand

    def test_meldung_im_protokoll_und_zustand(self):
        j = int(time.mktime(time.strptime("2027-02-05 12:00", "%Y-%m-%d %H:%M")))
        self.gh.refs["main"] = self.api.commit("S", self.api.make_tree({"stand.json": self.api.blob(json.dumps(
            {"PC": {"zeit": j - 600, "schluessel_ablauf": "2027-02-09"}}).encode())}))
        job = thw.FakeJob({"historie.yml": [thw.run("in_progress", j - 60)]}, {"ahledger.yml": 10 ** 10, "training.yml": 10 ** 10,
                                                                             "waechter_training.yml": 10 ** 10})
        hw.lauf(job, self.api, "main", "7d", j, self.logs.append)
        zeilen = [x for x in self.logs if x.startswith("MELDUNG: Schlüssel fürs Daten-Repo (1 Rechner) läuft in 4 Tagen ab (09.02.2027)")]
        self.assertEqual(len(zeilen), 1)
        z = self.zustand()
        self.assertEqual(z["schluessel_gemeldet"], ["2027-02-09|7"])
        self.assertTrue(z["meldungen"][-1]["text"].startswith("Schlüssel fürs Daten-Repo (1 Rechner)"))
        self.logs.clear()
        hw.lauf(job, self.api, "main", "7d", j + 3600, self.logs.append)                     # nächster Lauf: nicht nochmals
        self.assertFalse([x for x in self.logs if x.startswith("MELDUNG: Schlüssel")])
        self.assertNotIn("PC", "\n".join(x for x in self.logs if x.startswith("MELDUNG")))


if __name__ == "__main__":
    unittest.main()
