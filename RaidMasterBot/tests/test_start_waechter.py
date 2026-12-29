"""T-START-WAECHTER (BOT-UPDATE1 f, Supervisor 29.12.2026, ab Bot 1.5.226): Starter zählt Starts, > 2 in 15 Min. oder 5 Min. ohne data/bereit
-> status.txt "alarm=…" + höchstens 1 REST-Meldung je Stunde; Senden scheitert -> Starter läuft weiter; Token nie im Protokoll."""
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import launcher  # noqa: E402
import start_waechter as sw  # noqa: E402

GEHEIM = "TOKEN-DARF-NIE-INS-PROTOKOLL"


class Zaehlen(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp()

    def test_starts_im_fenster(self):
        self.assertEqual([sw.start_vermerken(self.base, t) for t in (0, 60, 120)], [1, 2, 3])
        self.assertFalse(sw.zu_viele(2))
        self.assertTrue(sw.zu_viele(3))
        self.assertEqual(sw.start_vermerken(self.base, 120 + sw.FENSTER), 1)        # alte Starts fallen heraus

    def test_kaputte_datei(self):
        os.makedirs(os.path.join(self.base, "data"))
        with open(os.path.join(self.base, "data", "launcher_starts.json"), "w") as f:
            f.write("{kaputt")
        self.assertEqual(sw.start_vermerken(self.base, 5), 1)

    def test_bereit(self):
        sw.bereit_melden(self.base)
        self.assertTrue(sw.ist_bereit(self.base))
        sw.start_vermerken(self.base, 1)                                             # neuer Start löscht die alte Marke
        self.assertFalse(sw.ist_bereit(self.base))


class Alarm(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp()
        self.status = tempfile.mkdtemp()
        with open(os.path.join(self.status, "status.txt"), "w") as f:
            f.write("version=1.5.226\nbereit=2026-12-29T12:00:00Z\n")

    def test_status_und_einmal_je_stunde(self):
        gesendet = []
        senden = lambda base, text, version: gesendet.append(text) or ""          # noqa: E731
        r1 = sw.alarm(self.base, "Schleife", "1.5.226", jetzt=1000, folder=self.status, senden=senden)
        r2 = sw.alarm(self.base, "Schleife", "1.5.226", jetzt=1000 + 600, folder=self.status, senden=senden)
        r3 = sw.alarm(self.base, "Schleife", "1.5.226", jetzt=1000 + sw.ALARM_ABSTAND, folder=self.status, senden=senden)
        self.assertEqual([r1["gesendet"], r2["gesendet"], r3["gesendet"]], [True, False, True])
        self.assertTrue(r2["status"])                                               # Status-Zeile trotzdem
        self.assertEqual(len(gesendet), 2)
        zeilen = open(os.path.join(self.status, "status.txt")).read().splitlines()
        self.assertEqual(zeilen[:2], ["version=1.5.226", "bereit=2026-12-29T12:00:00Z"])   # Zeilen des Bots bleiben
        self.assertEqual(sum(z.startswith("alarm=") for z in zeilen), 1)                    # nur die neueste Alarmzeile

    def test_senden_scheitert_naechster_versuch_erlaubt(self):
        r = sw.alarm(self.base, "x", jetzt=10, folder=self.status, senden=lambda *a: "HTTP 403")
        self.assertEqual((r["gesendet"], r["fehler"]), (False, "HTTP 403"))
        r = sw.alarm(self.base, "x", jetzt=20, folder=self.status, senden=lambda *a: "")
        self.assertTrue(r["gesendet"])                                              # gescheitert zählt nicht als gesendet

    def test_wirft_nie(self):
        def kaputt(*a):
            raise RuntimeError("weg")
        r = sw.alarm(self.base, "x", jetzt=10, folder=self.status, senden=kaputt)
        self.assertEqual(r["fehler"], "RuntimeError")

    def test_rest_ohne_token_im_fehler(self):
        with open(os.path.join(self.base, "config.json"), "w") as f:
            json.dump({"token": GEHEIM, "botcmd_channel_id": "123"}, f)
        gesehen = {}

        def urlopen(req, timeout):
            gesehen["url"], gesehen["auth"], gesehen["daten"] = req.full_url, req.get_header("Authorization"), json.loads(req.data)
            raise sw.urllib.error.HTTPError(req.full_url, 401, "Unauthorized " + GEHEIM, {}, None)
        with mock.patch.object(sw.urllib.request, "urlopen", urlopen):
            fehler = sw._senden(self.base, "Hallo", "1.5.226")
        self.assertEqual(fehler, "HTTP 401")
        self.assertNotIn(GEHEIM, fehler)
        self.assertEqual(gesehen["url"], "https://discord.com/api/v10/channels/123/messages")
        self.assertEqual(gesehen["auth"], "Bot " + GEHEIM)
        self.assertEqual(gesehen["daten"]["allowed_mentions"], {"parse": []})        # niemand wird angepingt

    def test_ohne_konfiguration(self):
        self.assertIn("kein Bot-Kanal", sw._senden(self.base, "x", ""))


class Starter(unittest.TestCase):
    """Der Starter selbst: Alarm bei Schleife und bei fehlendem "bereit"; scheiternder Wächter hält ihn nie an."""
    def lauf(self, codes, bereit=True, alarm=None, haengt=False):
        base = tempfile.mkdtemp()
        codes = iter(codes)
        alarme = []

        class Proc:
            def __init__(self, *a, **k):
                self.code = next(codes)
                self.erst = haengt

            def wait(self, timeout=None):
                if timeout is not None and self.erst:
                    self.erst = False
                    raise subprocess.TimeoutExpired("bot.py", timeout)
                return self.code
        out = io.StringIO()
        with mock.patch.object(launcher, "BASE", base), \
                mock.patch.object(launcher.subprocess, "Popen", Proc), \
                mock.patch.object(launcher.time, "sleep", lambda s: None), \
                mock.patch.object(sw, "ist_bereit", lambda b: bereit), \
                mock.patch.object(sw, "alarm", alarm or (lambda b, text, v="": alarme.append(text) or {"gesendet": True})), \
                redirect_stdout(out):
            self.assertEqual(launcher.main(), 0)
        return alarme, out.getvalue()

    def test_schleife_alarm_ab_drittem_start(self):
        alarme, _ = self.lauf([1, 1, 1, 0])                     # 4 Starts kurz hintereinander
        self.assertEqual(len(alarme), 2)                        # beim 3. und 4. Start (Discord drosselt sw.alarm selbst)
        self.assertIn("Neustart-Schleife – 3 Starts", alarme[0])

    def test_nicht_bereit_nach_5_min(self):
        alarme, _ = self.lauf([0], bereit=False, haengt=True)
        self.assertEqual(len(alarme), 1)
        self.assertIn("meldet aber nicht \"bereit\"", alarme[0])

    def test_bereit_kein_alarm(self):
        alarme, _ = self.lauf([0], bereit=True, haengt=True)
        self.assertEqual(alarme, [])

    def test_senden_scheitert_starter_laeuft_weiter(self):
        def kaputt(*a, **k):
            raise RuntimeError("Discord weg")
        _, out = self.lauf([1, 1, 1, 0], alarm=kaputt)          # Wächter wirft -> Starter startet trotzdem bis Code 0
        self.assertIn("Wächter-Fehler RuntimeError", out)

    def test_bot_meldet_bereit(self):
        src = open(os.path.join(os.path.dirname(__file__), "..", "bot.py"), encoding="utf-8").read()
        self.assertIn("start_waechter.bereit_melden(BASE)", src)


if __name__ == "__main__":
    unittest.main()
