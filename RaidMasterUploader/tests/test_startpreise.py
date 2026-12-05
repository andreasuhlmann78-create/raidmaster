"""STARTPREISE1: Startdatei für alle AHS-Nutzer – Erzeugung im Gehirn-Lauf, strenge Prüfung vor der Veröffentlichung (nur IDs/Zahlen, Kopf-Zählungen,
Alter ≤ 26 Std., Grösse), Schreiben nur nach bestandener Prüfung."""
from __future__ import annotations

import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import startpreise  # noqa: E402
from test_fremd_teil import T0  # noqa: E402

LUA = shutil.which("lua5.1") or shutil.which("lua")
WERTE = {7: (1500, "m"), 2589: (46, "a"), 14047: (485, "e")}


class Datei(unittest.TestCase):
    def test_rundlauf_und_kopf_zaehlungen(self):
        text = startpreise.start_lua(T0, T0 + 60, WERTE)
        self.assertIn("\titems_anzahl = 3, anzahl_e = 1, anzahl_m = 1, anzahl_a = 1,\n", text)
        self.assertIn('[2589]={46,"a"},\n', text)
        info = startpreise.pruefen(text, T0 + 3600)
        self.assertEqual((info["stand"], info["items"], info["e"], info["m"], info["a"]), (T0, 3, 1, 1, 1))

    def test_lua_ladeprobe(self):
        if not LUA:
            self.skipTest("kein lua")
        prog = startpreise.start_lua(T0, T0, WERTE) + ('local d = AHSentinelStartDB\nassert(d.format == 1 and d.markt == "forever.pvp.horde.eu" and '
                                                     'd.items[7][1] == 1500 and d.items[2589][2] == "a" and d.items_anzahl == 3 and d.anzahl_e == 1 '
                                                     'and d.nennung == "Prices from AHledger (ahledger.com)")\nprint("ok")')
        r = subprocess.run([LUA, "-"], input=prog.encode(), capture_output=True)
        self.assertEqual(r.stdout.strip(), b"ok", r.stderr)

    def test_ablehnen(self):
        gut = startpreise.start_lua(T0, T0, WERTE)
        faelle = {
            "Name eingeschmuggelt": gut.replace('[7]={1500,"m"},', '[7]={1500,"m"}, -- Grimbart'),
            "Namenszeile": gut.replace("\titems = {\n", "\titems = {\n\tspieler = \"Grimbart\",\n"),
            "Anzahl falsch": gut.replace("items_anzahl = 3", "items_anzahl = 4"),
            "Quelle falsch gezählt": gut.replace("anzahl_e = 1, anzahl_m = 1", "anzahl_e = 2, anzahl_m = 0"),
            "fremder Markt": gut.replace("forever.pvp.horde.eu", "forever.pvp.horde.us"),
            "abgeschnitten": gut[: gut.index("[14047]")],
            "Quelle unbekannt": gut.replace('"e"},', '"x"},'),
            "ID doppelt": gut.replace('[14047]={485,"e"},', '[7]={485,"e"},'),
            "Wert 0": gut.replace("{46,", "{0,"),
            "Format 2": gut.replace("format = 1", "format = 2"),
        }
        for grund, text in faelle.items():
            with self.assertRaises(ValueError, msg=grund):
                startpreise.pruefen(text, T0 + 60)

    def test_alter(self):
        text = startpreise.start_lua(T0, T0, WERTE)
        startpreise.pruefen(text, T0 + startpreise.MAX_ALTER)                          # genau 26 Std.: ok
        with self.assertRaises(ValueError) as cm:
            startpreise.pruefen(text, T0 + startpreise.MAX_ALTER + 1)
        self.assertIn("zu alt", str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            startpreise.pruefen(text, T0 - 1)
        self.assertIn("in der Zukunft", str(cm.exception))

    def test_groesse_7200_items(self):
        werte = {i: (100 + (i * 7919) % 9_000_000, "ema"[i % 3]) for i in range(1, 25001, 3)}   # ~8'300 Items, gemischte Werte
        text = startpreise.start_lua(T0, T0, werte)
        info = startpreise.pruefen(text, T0)
        self.assertLessEqual(info["roh"], startpreise.MAX_ROH)
        self.assertLessEqual(info["zip"], startpreise.MAX_ZIP)
        zu_viel = {i: (123456789, "a") for i in range(1, 12001)}
        with self.assertRaises(ValueError) as cm:
            startpreise.pruefen(startpreise.start_lua(T0, T0, zu_viel), T0)
        self.assertIn("zu gross", str(cm.exception))

    def test_veroeffentlichen_nur_nach_pruefung(self):
        d = tempfile.mkdtemp()
        try:
            q, z = os.path.join(d, "Start.lua"), os.path.join(d, "startpreise", "AHSentinel_Start.lua")
            with open(q, "w", encoding="utf-8") as f:
                f.write(startpreise.start_lua(T0, T0, WERTE))
            info = startpreise.veroeffentlichen(q, z, T0 + 60, log=lambda m: None)
            self.assertEqual(info["items"], 3)
            with open(z, encoding="utf-8") as f:
                alt = f.read()
            with open(q, "w", encoding="utf-8") as f:
                f.write(startpreise.start_lua(T0, T0, WERTE).replace("items_anzahl = 3", "items_anzahl = 9"))
            with self.assertRaises(ValueError):
                startpreise.veroeffentlichen(q, z, T0 + 60, log=lambda m: None)
            with open(z, encoding="utf-8") as f:
                self.assertEqual(f.read(), alt)                                          # Ziel unverändert
            self.assertFalse(os.path.exists(z + ".neu"))
        finally:
            shutil.rmtree(d)


class ImGehirn(unittest.TestCase):
    def test_gehirn_legt_start_lua_an(self):
        import daten
        import gehirn
        import verlauf
        import test_gehirn as tg
        t = tg.ImJob("test_param_im_betrieb_mit_3b")
        t.setUp()
        try:
            st = tg.T0 - tg.T0 % tg.H
            orig = gehirn.MAX_ITEMS
            gehirn.MAX_ITEMS = 2                                                         # Param nur 2 Items – Startdatei trotzdem ALLE
            try:
                t.lage({8: [(st - tg.H, 500)]}, {7: (1, 1000, 9, 1500, 1500, 10), 8: (1, 1000, 1, 1500, 1500, 50), 9: (1, 3000, 9, 3000, 3000, 1)}, st)
                self.assertEqual(t.lauf(st + 60), "gerechnet")
            finally:
                gehirn.MAX_ITEMS = orig
            z = t.zweig()
            text = z[startpreise.DATEI].decode()
            info = startpreise.pruefen(text, st + 120)
            self.assertEqual(info["items"], 3)
            self.assertEqual((info["e"], info["m"], info["a"]), (0, 1, 2))
            param = z[gehirn.PARAM].decode()
            self.assertEqual(param.count("\t\t["), 2)                                    # Param unverändert begrenzt
            for zeile in param.split("\n"):                                              # gleiche Werte wie Param.lua
                if zeile.startswith("\t\t["):
                    iid = zeile.split("]")[0].split("[")[1]
                    wert = zeile.split("{ ")[1].split(",")[0]
                    self.assertIn(f"[{iid}]={{{wert},", text)
            meta = json.loads(z[gehirn.META])
            self.assertEqual(meta["start_items"], 3)
        finally:
            t.tearDown()

    def test_fehler_stoppt_gehirn_nicht(self):
        import gehirn
        import test_gehirn as tg
        t = tg.ImJob("test_param_im_betrieb_mit_3b")
        t.setUp()
        orig = startpreise.start_lua
        startpreise.start_lua = lambda *a: (_ for _ in ()).throw(RuntimeError("kaputt"))
        try:
            st = tg.T0 - tg.T0 % tg.H
            t.lage({}, {7: (1, 1000, 9, 1500, 1500, 10)}, st)
            self.assertEqual(t.lauf(st + 60), "gerechnet")
            self.assertIn(gehirn.PARAM, t.zweig())
            self.assertIn("Startpreise: Fehler (RuntimeError: kaputt)", "\n".join(t.out))
        finally:
            startpreise.start_lua = orig
            t.tearDown()


if __name__ == "__main__":
    unittest.main()
