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
    """uploader.py so, wie er auf origin/main liegt (2.3.32 bzw. 2.3.33) – None, wenn git/Datei fehlt."""
    try:
        src = subprocess.run(["git", "-C", HERE, "show", "origin/main:RaidMasterUploader/uploader.py"], capture_output=True,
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
