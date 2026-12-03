"""UP-UPD-FRIST (2.3.34): die neue Version meldet "läuft" FRÜH (vor Suche und Netz), damit die alte (2.3.31/2.3.32, Frist 60 s) das
Update annimmt, auch wenn die Suche nach einer neueren RaidMaster.lua lange dauert (Laptop des Nutzers: 71 s). Mit Gegenprobe gegen
den Stand von main (2.3.32/2.3.33: "läuft" erst nach der Suche).
Zeiten verkleinert: Frist 1 s statt 60 s, Suche 2,5 s statt 71 s – dasselbe Verhältnis (Suche länger als die Frist)."""
from __future__ import annotations

import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import selfupdate  # noqa: E402
import uploader as up  # noqa: E402

FRIST_TEST, SUCHE_TEST = 1.0, 2.5


class Stop(Exception):
    pass


def load_old_uploader(tmp):
    """uploader.py von 2.3.32 (Commit b6155cc4, Stand vor UP-UPD-FRIST) – None, wenn git/Commit fehlt."""
    try:
        src = subprocess.run(["git", "-C", HERE, "show", "b6155cc4:RaidMasterUploader/uploader.py"], capture_output=True,
                             check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    p = os.path.join(tmp, "uploader_alt.py")
    with open(p, "wb") as f:
        f.write(src)
    spec = importlib.util.spec_from_file_location("uploader_alt", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Start(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.sv = os.path.join(self.tmp, "WoW", "_forever_", "WTF", "Account", "A", "SavedVariables", "RaidMaster.lua")
        os.makedirs(os.path.dirname(self.sv))
        with open(self.sv, "w") as f:
            f.write("RaidMasterDB = {}\n")
        os.makedirs(os.path.join(self.tmp, selfupdate.UPDATE_DIR))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_update(self, mod):
        """Alte Version wartet wie SelfUpdate.install (Status "läuft", Frist), die neue startet mit langsamer Suche."""
        with open(selfupdate.status_path(self.tmp), "w") as f:
            json.dump({"von": "2.3.31", "nach": mod.VERSION, "zeit": int(time.time()), "laeuft": False}, f)
        saved = {}

        def patch(obj, name, val):
            saved[(obj, name)] = getattr(obj, name, None)
            setattr(obj, name, val)
        searched = []

        def slow(*a, **k):
            searched.append(selfupdate.read_status(self.tmp).get("laeuft"))
            time.sleep(SUCHE_TEST)
            raise Stop
        patch(mod, "HERE", self.tmp)
        patch(mod, "load_config", lambda: {"savedvariables_path": self.sv, "fremdpreise": False})
        patch(mod.sync, "instance_acquire", lambda *a, **k: (True, None))
        patch(mod.sync, "startup_entries", lambda: [])
        patch(mod, "log", lambda *a, **k: None)
        if hasattr(mod, "search_saved_variables"):
            patch(mod, "search_saved_variables", slow)
        patch(mod, "find_saved_variables", slow)
        result = {}

        def old_waits():                                  # wie SelfUpdate.install: bis FRIST auf "läuft" warten
            t0 = time.time()
            while time.time() - t0 < FRIST_TEST:
                if selfupdate.read_status(self.tmp).get("laeuft"):
                    result["ok"] = time.time() - t0
                    return
                time.sleep(0.02)
            result["ok"] = None
        th = threading.Thread(target=old_waits)
        argv = sys.argv
        sys.argv = ["uploader.py"]
        th.start()
        try:
            with self.assertRaises(Stop):
                mod.main()
        finally:
            sys.argv = argv
            th.join()
            for (obj, name), val in saved.items():
                setattr(obj, name, val)
        return result.get("ok"), searched

    def test_neu_meldet_vor_der_suche(self):
        ok, searched = self.run_update(up)
        self.assertEqual(searched, [True])                 # bei Beginn der Suche ist "läuft" schon gemeldet
        self.assertIsNotNone(ok, "Update wäre zurückgerollt")
        self.assertLess(ok, 0.5)
        st = selfupdate.read_status(self.tmp)
        self.assertEqual((st["laeuft"], st["pid"]), (True, os.getpid()))

    def test_gegenprobe_alter_stand_rollt_zurueck(self):
        old = load_old_uploader(self.tmp)
        if old is None or hasattr(old, "search_saved_variables"):
            self.skipTest("Stand von main nicht verfügbar oder schon neu")
        ok, searched = self.run_update(old)
        self.assertEqual(searched, [False])                # alter Stand: Suche läuft, bevor "läuft" gemeldet ist
        self.assertIsNone(ok)                              # -> die alte Version rollt zurück (Befund UP-UPD-FRIST)


class Eintragen(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, selfupdate.UPDATE_DIR))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def status(self, **kw):
        d = {"von": "2.3.31", "nach": "2.3.34", "zeit": 1000, "laeuft": False}
        d.update(kw)
        with open(selfupdate.status_path(self.tmp), "w") as f:
            json.dump(d, f)

    def test_frueh_melden_spaeter_eintragen(self):
        self.status()
        self.assertTrue(selfupdate.report_running(self.tmp, "2.3.34", None, now=lambda: 1003))
        st = {}
        self.assertTrue(selfupdate.record_update(self.tmp, "2.3.34", st, now=lambda: 1150))   # Suche 147 s später
        self.assertEqual(st["daten"]["update"], {"von": "2.3.31", "nach": "2.3.34", "ergebnis": "ok", "zeit": 1000})
        self.assertFalse(selfupdate.record_update(self.tmp, "2.3.34", {}, now=lambda: 1200))   # nur einmal

    def test_nicht_eintragen(self):
        for kw, why in (({"pid": 1}, "anderer Prozess"), ({"von": "2.3.34"}, "kein Update"), ({"gemeldet": 1200}, "zu spät gemeldet")):
            with self.subTest(why):
                self.status()
                selfupdate.report_running(self.tmp, "2.3.34", None, now=lambda: 1003)
                d = selfupdate.read_status(self.tmp)
                d.update(kw)
                with open(selfupdate.status_path(self.tmp), "w") as f:
                    json.dump(d, f)
                self.assertFalse(selfupdate.record_update(self.tmp, "2.3.34", {}, now=lambda: 1300))

    def test_alte_version_liest_meldung(self):
        # 2.3.31/2.3.32 prüfen nur read_status(...).get("laeuft") – zusätzliche Schlüssel stören nicht
        self.status()
        selfupdate.report_running(self.tmp, "2.3.34", None)
        d = selfupdate.read_status(self.tmp)
        self.assertIs(d.get("laeuft"), True)
        self.assertEqual(set(d) - {"von", "nach", "zeit", "laeuft", "pid", "gemeldet"}, set())


class Suche(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def mk(self, *parts):
        p = os.path.join(self.tmp, *parts, "WTF", "Account", "K", "SavedVariables", "RaidMaster.lua")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write("x")
        return os.path.normpath(p)

    def old_glob(self):
        tail = os.path.join("WTF", "Account", "*", "SavedVariables", "RaidMaster.lua")
        out = set()
        for depth in range(0, 4):
            out |= {os.path.normpath(p) for p in glob.glob(os.path.join(self.tmp, *(["*"] * depth), tail))}
        return out

    def test_gleiche_funde_wie_bisher(self):
        want = {self.mk(), self.mk("Games", "WoW"), self.mk("A", "B", "C"), self.mk("x", "World of Warcraft", "_classic_era_")}
        self.mk("1", "2", "3", "4")                         # Tiefe 4: wie bisher nicht gesucht
        found, complete, _ = up.search_saved_variables(roots=[self.tmp])
        self.assertTrue(complete)
        self.assertEqual(set(found), self.old_glob())        # Gegenprobe: dieselben Funde wie die Suche bis 2.3.33
        self.assertEqual(set(found), want)

    def test_zeitlimit_bekannte_zuerst(self):
        ann = self.mk("G", "World of Warcraft", "_anniversary_")
        fov = self.mk("G", "World of Warcraft", "_forever_")
        far = self.mk("Y", "Q", "R")                         # tief: wird in 3 s nicht erreicht
        t = [0.0]

        def clock():
            t[0] += 1.0                                      # jede Abfrage 1 s – Limit 3 s ist nach wenigen Ordnern erreicht
            return t[0]
        found, complete, secs = up.search_saved_variables(up.known_wow_dirs([ann]), limit=3, roots=[self.tmp], clock=clock)
        self.assertFalse(complete)
        self.assertIn(fov, found)                            # Geschwister-Spielversion über die bekannten Ordner gefunden
        self.assertIn(ann, found)
        self.assertNotIn(far, found)
        self.assertGreater(secs, 3)

    def test_bekannte_ordner(self):
        p = os.path.join(self.tmp, "G", "World of Warcraft", "_forever_", "WTF", "Account", "K", "SavedVariables", "RaidMaster.lua")
        d = up.known_wow_dirs([p, None, "ohne-wtf"])
        self.assertEqual(d, [os.path.join(self.tmp, "G", "World of Warcraft", "_forever_"), os.path.join(self.tmp, "G", "World of Warcraft")])


class Reihenfolge(unittest.TestCase):
    def test_meldung_vor_suche_und_netz(self):
        src = open(os.path.join(HERE, "uploader.py"), encoding="utf-8").read()
        body = src[src.index("\ndef main():"):]
        i = body.index("early_running = selfupdate.report_running(HERE, VERSION)")
        for later in ("choose_path(cfg)", "switch_if_newer(cfg, path, verbose=True)", "daten.ssl_context()", "make_sync(",
                      "make_daten(", "Reporter(cfg"):
            self.assertLess(i, body.index(later), later)
        self.assertLess(body.index("atexit.register(sync.instance_release)"), i)   # erst nach der Instanz


if __name__ == "__main__":
    unittest.main()


class AbsturzNachMeldung(unittest.TestCase):
    """UP-UPD-NETZ (2.3.35): neue Version meldet früh "läuft" und stürzt danach ab -> alte Version zurück und gestartet."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        alt = os.path.join(self.tmp, selfupdate.UPDATE_DIR, "alt")
        os.makedirs(alt)
        for name, old, new in (("uploader.py", "ALT", "NEU"), ("fremd.py", "alt-f", "neu-f"), ("uploader.bat", "bat-alt", "bat-neu")):
            with open(os.path.join(alt, name), "w") as f:
                f.write(old)
            with open(os.path.join(self.tmp, name), "w") as f:
                f.write(new)
        self.calls = {"spawn": 0, "post": [], "release": 0}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def status(self, **kw):
        d = {"von": "2.3.34", "nach": "2.3.35", "zeit": 1000, "laeuft": True, "pid": os.getpid(), "gemeldet": 1001}
        d.update(kw)
        with open(selfupdate.status_path(self.tmp), "w") as f:
            json.dump(d, f)

    def crash(self, now=1100):
        def spawn(here):
            self.calls["spawn"] += 1

        def release():
            self.calls["release"] += 1
        orig = up.log
        up.log = lambda *a, **k: None
        try:
            return up.after_crash(RuntimeError("Absturz im Start"), here=self.tmp, version="2.3.35", now=lambda: now, spawn=spawn,
                                  post=self.calls["post"].append, release=release)
        finally:
            up.log = orig

    def read(self, name):
        with open(os.path.join(self.tmp, name)) as f:
            return f.read()

    def test_frisches_update_alte_version_zurueck(self):
        self.status()
        self.assertEqual(self.crash(), "zurueck")
        self.assertEqual((self.read("uploader.py"), self.read("fremd.py")), ("ALT", "alt-f"))
        self.assertEqual(self.read("uploader.bat"), "bat-neu")                 # laufende .bat nie ersetzt
        self.assertEqual((self.calls["spawn"], self.calls["release"]), (1, 1))
        st = selfupdate.read_status(self.tmp)
        self.assertEqual(st["zurueck"], 1100)
        self.assertIn("RuntimeError: Absturz im Start", st["grund"])
        self.assertEqual(len(self.calls["post"]), 1)
        self.assertIn("alte Version 2.3.34 wiederhergestellt", self.calls["post"][0])
        self.assertNotIn(self.tmp, self.calls["post"][0])                       # keine Pfade an Discord
        self.assertEqual(self.crash(), "hinweis")                               # nur einmal je Übergabe

    def test_gegenproben_nur_hinweis(self):
        for kw, now, why in (({}, 1000 + up.CRASH_RESTORE_SECONDS + 1, "zu spät"), ({"pid": 1}, 1100, "anderer Prozess"),
                             ({"von": "2.3.35"}, 1100, "kein Update (Neustart)"), ({"laeuft": False}, 1100, "nie gemeldet")):
            with self.subTest(why):
                self.status(**kw)
                self.calls = {"spawn": 0, "post": [], "release": 0}
                self.assertEqual(self.crash(now=now), "hinweis")
                self.assertEqual(self.read("uploader.py"), "NEU")
                self.assertEqual(self.calls["spawn"], 0)
                self.assertIn("im Fenster steht", self.calls["post"][0])

    def test_ohne_alte_dateien(self):
        self.status()
        shutil.rmtree(os.path.join(self.tmp, selfupdate.UPDATE_DIR, "alt"))
        self.assertEqual(self.crash(), "hinweis")
        self.assertEqual(self.calls["spawn"], 0)

    def test_run_ruft_absturzbehandlung(self):
        seen = []
        orig_main, orig_after, orig_sleep = up.main, up.after_crash, up.time.sleep
        up.main = lambda: (_ for _ in ()).throw(ValueError("kaputt"))
        up.after_crash = lambda e: seen.append(str(e)) or "zurueck"
        up.time.sleep = lambda s: None
        try:
            up.run()                                                            # "zurueck": kein Fehler nach aussen
            up.after_crash = lambda e: seen.append(str(e)) or "hinweis"
            with self.assertRaises(ValueError):
                up.run()                                                        # "hinweis": Fehler bleibt sichtbar (pause in .bat)
        finally:
            up.main, up.after_crash, up.time.sleep = orig_main, orig_after, orig_sleep
        self.assertEqual(seen, ["kaputt", "kaputt"])
