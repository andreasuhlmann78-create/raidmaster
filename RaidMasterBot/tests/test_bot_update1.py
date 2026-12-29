"""T-BOT-UPDATE1 (Supervisor 29.12.2026, ab Bot 1.5.225) – Nachbau des Vorfalls 29.12.: ein nicht löschbarer Unterordner (root-eigenes tools/__pycache__)
durfte das Update nicht mehr den Bot-Ordner leeren lassen.
a) vorher prüfen -> Abbruch ohne Änderung; b) restore pro Eintrag + Vollständigkeit; c) Probe nach dem Kopieren -> Rückweg; d) Sicherungen: 5 + neueste vollständige.
Die Tests laufen als root, chmod greift dort nicht – "nicht löschbar" wird über os.access bzw. shutil.rmtree im Modul nachgebildet."""
import hashlib
import io
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import updater  # noqa: E402

BOT = {
    "bot.py": "import kern\nimport member_area\n",
    "kern.py": "X = 1\n",
    "member_area.py": "Y = 2\n",
    "launcher.py": "import os\n",
    "raidmaster_data.py": "", "server_setup.py": "", "updater.py": "",
    "VERSION": "1.0.0\n",
    "raid_tactics.json": "{}",
    "tools/runner.sh": "echo alt\n",
}


def schreibe(base, dateien):
    for rel, txt in dateien.items():
        p = os.path.join(base, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt)


def stand(base):
    out = {}
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in ("backup", "update", "__pycache__", "data")]
        for f in files:
            p = os.path.join(root, f)
            out[os.path.relpath(p, base)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


def repo_zip(dateien):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for rel, txt in dateien.items():
            z.writestr(f"raidmaster-abc/RaidMasterBot/{rel}", txt)
    return buf.getvalue()


class BotUpdate1(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp()
        schreibe(self.base, BOT)
        schreibe(self.base, {"tools/__pycache__/x.pyc": "root", "config.json": "{}", "data/state.json": "{}"})
        self.neu = dict(BOT, **{"VERSION": "1.0.1\n", "tools/runner.sh": "echo neu\n", "kern.py": "X = 2\n"})

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def test_T_BOT_UPDATE1_gesperrt_abbruch_ohne_aenderung(self):
        vorher = stand(self.base)
        gesperrt = os.path.join(self.base, "tools", "__pycache__")
        echt = os.access
        with mock.patch.object(updater.os, "access", lambda p, m: False if p == gesperrt else echt(p, m)):
            with self.assertRaises(updater.UpdateError) as cm:
                updater.install_zip(repo_zip(self.neu), self.base, "GitHub", "abc")
        self.assertIn("nichts geändert", str(cm.exception))
        self.assertIn("tools/__pycache__", str(cm.exception))
        self.assertEqual(stand(self.base), vorher)                                     # nichts gelöscht, nichts kopiert
        self.assertFalse(os.path.isdir(os.path.join(self.base, "backup")))             # nicht einmal eine Sicherung angelegt

    def test_restore_pro_eintrag_vollstaendig(self):
        """Vorfall: tools/ liess sich nicht löschen -> früher FileExistsError beim Zurückkopieren und alle Einträge danach fehlten."""
        bk = updater.backup_current(self.base)
        for f in ("member_area.py", "raid_tactics.json", "bot.py"):
            os.remove(os.path.join(self.base, f))
        schreibe(self.base, {"tools/runner.sh": "kaputt", "neu_vom_update.py": "x"})
        echt = shutil.rmtree

        def rmtree(p, *a, **k):
            if os.path.basename(p) == "tools":                    # wie root-Unterordner: lässt sich nicht (ganz) löschen
                return None
            return echt(p, *a, **k)
        with mock.patch.object(updater.shutil, "rmtree", rmtree):
            fehler = updater.restore(self.base, bk)
        self.assertEqual(fehler, [])
        for f in ("member_area.py", "raid_tactics.json", "bot.py"):
            self.assertTrue(os.path.isfile(os.path.join(self.base, f)), f)
        self.assertEqual(open(os.path.join(self.base, "tools", "runner.sh")).read(), "echo alt\n")
        self.assertFalse(os.path.exists(os.path.join(self.base, "neu_vom_update.py")))

    def test_restore_meldet_luecken(self):
        bk = updater.backup_current(self.base)
        with mock.patch.object(updater.shutil, "copy2", side_effect=PermissionError("x")):
            fehler = updater.restore(self.base, bk)
        self.assertTrue(any("zurück member_area.py" in f for f in fehler))           # gesammelt, nicht beim ersten abgebrochen
        self.assertTrue(any("zurück raid_tactics.json" in f for f in fehler))

    def test_kopierfehler_rueckweg_vollstaendig(self):
        vorher = stand(self.base)
        with mock.patch.object(updater, "_copy_new", side_effect=FileExistsError(17, "File exists", "tools")):
            with self.assertRaises(updater.UpdateError) as cm:
                updater.install_zip(repo_zip(self.neu), self.base, "GitHub", "abc")
        self.assertIn("FileExistsError", str(cm.exception))
        self.assertIn("alte Version vollständig wiederhergestellt", str(cm.exception))
        nachher = stand(self.base)
        self.assertEqual({k: v for k, v in nachher.items() if not k.startswith("tools/__pycache__")},
                         {k: v for k, v in vorher.items() if not k.startswith("tools/__pycache__")})

    def test_probe_nach_kopieren_rueckweg(self):
        """c) neue Version importiert ein Modul, das fehlt -> kein Neustart, alte Version zurück."""
        kaputt = dict(self.neu, **{"bot.py": "import kern\nimport member_area\nimport gibt_es_nicht_xyz\n"})
        with self.assertRaises(updater.UpdateError) as cm:
            updater.install_zip(repo_zip(kaputt), self.base, "GitHub", "abc")
        self.assertIn("import gibt_es_nicht_xyz nicht auffindbar", str(cm.exception))
        self.assertIn("alte Version vollständig wiederhergestellt", str(cm.exception))
        self.assertEqual(open(os.path.join(self.base, "bot.py")).read(), BOT["bot.py"])
        self.assertFalse(os.path.isfile(updater.pending_path(self.base)))              # kein Neustart vorgemerkt

    def test_gutes_update(self):
        r = updater.install_zip(repo_zip(self.neu), self.base, "GitHub", "abc")
        self.assertEqual(r["version"], "1.0.1")
        self.assertIn("tools", r["bot_changed"])
        self.assertTrue(os.path.isfile(updater.pending_path(self.base)))
        self.assertTrue(os.path.isfile(r["backup"] + ".ok"))                             # Sicherung vollständig (Probe bestanden)

    def test_probe(self):
        self.assertEqual(updater.probe(self.base), [])
        os.remove(os.path.join(self.base, "member_area.py"))
        self.assertEqual(updater.probe(self.base), ["bot.py: import member_area nicht auffindbar"])
        schreibe(self.base, {"bot.py": "try:\n    import optional_xyz\nexcept ImportError:\n    pass\nimport kern\n"})
        self.assertEqual(updater.probe(self.base), [])                                  # optionale Importe zählen nicht
        schreibe(self.base, {"bot.py": "def (:\n"})
        self.assertEqual(updater.probe(self.base), ["bot.py: SyntaxError"])
        self.assertFalse(os.path.isdir(os.path.join(self.base, "__pycache__")))          # die Probe schreibt nichts

    def test_sicherungen_fuenf_plus_vollstaendige(self):
        folder = os.path.join(self.base, "backup")
        for i in range(8):
            os.makedirs(os.path.join(folder, f"code-2026122{i}-000000"))
        open(os.path.join(folder, "code-20261221-000000.ok"), "w").close()               # die einzige vollständige, alt
        weg = updater.backup_aufraeumen(folder)
        self.assertEqual(sorted(d for d in os.listdir(folder) if not d.endswith(".ok")),
                         ["code-20261221-000000"] + [f"code-2026122{i}-000000" for i in range(3, 8)])
        self.assertEqual(len(weg), 2)
        self.assertEqual(updater.letzte_vollstaendige(self.base), os.path.join(folder, "code-20261221-000000"))

    def test_echter_bot_ordner_besteht_probe(self):
        self.assertEqual(updater.probe(os.path.join(os.path.dirname(__file__), "..")), [])



class FehlerMelden(unittest.TestCase):
    """Unerwarteter Fehler der Update-Prüfung: 1 Meldung je Fehlerart, nicht alle 30 Min.; Netzfehler nie.
    BOT-TEST1 (29.12.): update_bot nur über dieselbe Test-Konfiguration wie die übrigen update_bot-Tests laden (bot_harness) –
    sonst SystemExit 3 ohne config.json, wenn die Datei allein läuft (CI)."""
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.dirname(__file__))
        from bot_harness import load_bot
        load_bot()

    def test_einmal_je_art(self):
        import asyncio
        import aiohttp
        ub = sys.modules["update_bot"]
        gesendet = []

        async def post(text):
            gesendet.append(text)
        alt = ub.state.data.pop("update_fehler_art", None)
        try:
            with mock.patch.object(ub, "post_bot_log", post), mock.patch.object(ub.state, "save", lambda: None):
                lauf = asyncio.run
                self.assertTrue(lauf(ub.fehler_melden(FileExistsError(17, "File exists", "tools"))))
                self.assertFalse(lauf(ub.fehler_melden(FileExistsError(17, "File exists", "tools"))))     # 30 Min. später: still
                self.assertFalse(lauf(ub.fehler_melden(aiohttp.ClientConnectionError("weg"))))           # Netz: nie
                self.assertFalse(lauf(ub.fehler_melden(asyncio.TimeoutError())))
                self.assertTrue(lauf(ub.fehler_melden(PermissionError("x"))))                             # neue Art: wieder
        finally:
            ub.state.data.pop("update_fehler_art", None)
            if alt is not None:
                ub.state.data["update_fehler_art"] = alt
        self.assertEqual(len(gesendet), 2)
        self.assertIn("FileExistsError", gesendet[0])


if __name__ == "__main__":
    unittest.main()
