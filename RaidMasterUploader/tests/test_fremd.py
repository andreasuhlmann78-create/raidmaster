"""UP-FREMD1 (2.3.31): Fremdpreise von AHledger – Tests nach B4 des Auftrags, mit Gegenproben.

Nachbau: AHledger-Antworten im Speicher (200/304/429/503/Netzfehler/kaputte Tabellen), AddOns-Ordner und AHSentinel.lua in einem
Arbeitsordner, Uhr zum Einstellen. Ab 2.3.32 (UP-FREMD1-C): keine Frist mehr, 8 Spalten, User-Agent "RaidMasterUploader/<V> (AHSentinel)".
"""
from __future__ import annotations

import calendar
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import fremd  # noqa: E402
import addons  # noqa: E402

NOW = 1796600000            # 06.12.2026


def table(rows, stand=NOW - 300, markt="forever/pvp/horde/eu", count=None):
    head = f"AHL1|{markt}|{stand}|{len(rows) if count is None else count}"
    return ("\n".join([head] + rows) + "\n").encode()


ROWS = ["2589:30:28:22760:29:31:20:40:306560",      # Leinenstoff: Median 30, minBuyout 28, Menge 22760, Absatz 30656/Tag
        "14047:490:485:17954:480:500:400:600:8000",
        "16072:10000:9499:47::::12000:4",           # leere Felder = unbekannt
        "999999:100:::::::"]                         # minBuyout unbekannt


def sv_text(price, qty, t=NOW - 3600, u=None, other_first=False):
    def tab(d):
        return "{\n" + "".join(f"[{k}] = {v},\n" for k, v in d.items()) + "}"
    uu = tab({k: "true" for k in (u or [])})
    own = (f'["own"] = {{\n["data"] = {{\n["price"] = {tab(price)},\n["qty"] = {tab(qty)},\n["minQty"] = {{\n}},\n'
           f'["u"] = {uu},\n}},\n["t"] = {t},\n}},\n')
    other = '["Alle|Allianz"] = {\n["own"] = {\n["data"] = {\n["price"] = {\n[2589] = 1,\n},\n["qty"] = {\n[2589] = 1,\n},\n},\n["t"] = 5,\n},\n},\n'
    return ('AHSentinelDB = {\n["note"] = "text mit { Klammer }",\n["markets"] = {\n' + (other if other_first else "") +
            '["Alle|Horde"] = {\n["recv"] = 1,\n' + own + '["data"] = {\n["history"] = {\n{\n["t"] = 7,\n["p"] = 1,\n},\n},\n},\n},\n'
            + ("" if other_first else other) + '},\n}\n')


class FakeNet:
    def __init__(self):
        self.answers = []
        self.calls = []

    def __call__(self, url, headers):
        self.calls.append((url, dict(headers)))
        a = self.answers.pop(0) if self.answers else (200, {"ETag": '"e1"'}, table(ROWS))
        if isinstance(a, Exception):
            raise a
        return a


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.adir = os.path.join(self.tmp, "AddOns")
        os.makedirs(self.adir)
        self.svdir = os.path.join(self.tmp, "SV")
        os.makedirs(self.svdir)
        with open(os.path.join(self.svdir, "AHSentinel.lua"), "w", encoding="utf-8") as f:
            f.write(sv_text({2589: 35, 14047: 501, 16072: 10400, 4306: 200}, {2589: 17454, 14047: 14840, 16072: 77}))
        self.clock = [NOW]
        self.net = FakeNet()
        self.st = {}
        self.saves = 0
        self.logs = []
        self.f = self.make()

    def make(self, cfg=None):
        def save():
            self.saves += 1
        return fremd.Fremd({"fremdpreise": True} if cfg is None else cfg, self.st, save, self.logs.append, "2.3.31", self.adir, self.svdir,
                           get=self.net, clock=lambda: self.clock[0])

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def lua(self):
        with open(os.path.join(self.adir, fremd.ADDON, fremd.LUA), encoding="utf-8") as f:
            return f.read()


class KeineFrist(unittest.TestCase):
    def test_frist_entfernt(self):
        # UP-FREMD1-C C1: AHledger hat die Nutzung erlaubt – keine Frist, kein "ablauf"/"abgelaufen" mehr
        self.assertFalse(hasattr(fremd, "FRIST"))
        self.assertNotIn("ablauf", fremd.lua_text(NOW, NOW, {}))
        self.assertEqual(calendar.timegm((2026, 12, 9, 23, 0, 0)), 1796857200)   # alte Frist (2.3.31), für test_nach_alter_frist


class Tabelle(unittest.TestCase):
    def test_felder_nach_doku(self):
        stand, items = fremd.parse_table(table(ROWS), NOW)
        self.assertEqual(stand, NOW - 300)
        self.assertEqual(items[2589], (30, 28, 22760, 29, 31, 20, 40, 306560))
        self.assertEqual(items[16072], (10000, 9499, 47, None, None, None, 12000, 4))

    def test_kaputt(self):
        bad = {
            "leer": b"",
            "nur Kopf": table([]),
            "Kopf falsch": b"AHL2|forever/pvp/horde/eu|1796599700|1\n2589:1:1:1:1:1:1:1:1\n",
            "anderer Markt": table(ROWS, markt="forever/pvp/horde/us"),
            "Anzahl": table(ROWS, count=5),
            "8 Felder": table(["2589:1:1:1:1:1:1:1"]),
            "Buchstabe": table(["2589:1:x:1:1:1:1:1:1"]),
            "doppelt": table(["2589:1:1:1:1:1:1:1:1", "2589:1:1:1:1:1:1:1:1"]),
            "Zeit Zukunft": table(ROWS, stand=NOW + 90000),
            "kein ASCII": "AHL1|forever/pvp/horde/eu|1796599700|1\n2589:1:1:1:1:1:1:1:ä\n".encode(),
            "HTML": b"<html>error</html>",
        }
        for name, body in bad.items():
            with self.subTest(name):
                with self.assertRaises(ValueError):
                    fremd.parse_table(body, NOW)


class Ablauf(Base):
    def test_erster_lauf_schreibt_datei_und_statistik(self):
        self.assertEqual(self.f.tick(), "ok")
        txt = self.lua()
        self.assertIn('nennung = "Prices from AHledger (ahledger.com)"', txt)
        self.assertNotIn("ablauf", txt)
        self.assertIn('felder = { "minBuyout", "median", "menge", "absatzTag", "med7", "med30", "tief30", "hoch30" },', txt)
        # minBuyout (F3), Median (F2), Menge (F4), Absatz/Tag (F9/10), med7 (F5), med30 (F6), tief30 (F7), hoch30 (F8)
        self.assertIn("[2589] = { 28, 30, 22760, 30656, 29, 31, 20, 40 },", txt)
        self.assertIn("[16072] = { 9499, 10000, 47, 0.4, nil, nil, nil, 12000 },", txt)
        self.assertIn("[999999] = { nil, 100, nil, nil, nil, nil, nil, nil },", txt)
        toc = open(os.path.join(self.adir, fremd.ADDON, fremd.ADDON + ".toc"), encoding="utf-8").read()
        self.assertIn("## Interface: 11508", toc)
        self.assertTrue(toc.rstrip().endswith("Fremd.lua"))
        st = self.st["daten"]["fremd"]
        self.assertEqual(st["gemeinsam"], 3)                     # 2589, 14047, 16072 (999999 ohne minBuyout, 4306 fehlt bei AHledger)
        self.assertEqual(st["scan_zeit"], NOW - 3600)
        self.assertEqual(st["abstand_min"], 55)
        self.assertTrue(st["zeile"].startswith("GSFREMD1|1|"))
        self.assertEqual(st["groesste"][0], [2589, 25.0])        # (35-28)/28
        self.assertEqual(self.st["fremd"]["etag"], '"e1"')
        hdr = self.net.calls[0][1]
        self.assertEqual(hdr["User-Agent"], "RaidMasterUploader/2.3.31 (AHSentinel)")   # App-Name + Version (C2)
        self.assertFalse([k for k in hdr if k.lower() in ("authorization", "x-api-key", "api-key")])   # kein API-Schlüssel
        self.assertEqual(self.net.calls[0][0], "https://api.ahledger.com/v1/pricetable/forever.pvp.horde.eu")   # ohne ?key=
        self.assertNotIn("If-None-Match", self.net.calls[0][1])
        # keine Fremdpreise in der Daten-Lieferung
        self.assertNotIn("22760", json.dumps(st))

    def test_hoechstens_einmal_je_stunde(self):
        self.f.tick()
        for dt in (1, 600, 3599):
            self.clock[0] = NOW + dt
            self.assertIsNone(self.f.tick())
        self.assertEqual(len(self.net.calls), 1)
        self.clock[0] = NOW + 3600
        self.net.answers.append((304, {}, b""))
        self.assertEqual(self.f.tick(), "304")
        self.assertEqual(self.net.calls[1][1].get("If-None-Match"), '"e1"')
        self.assertIn("[2589]", self.lua())                         # 304: Datei bleibt

    def test_ohne_datei_kein_if_none_match(self):
        self.f.tick()
        os.remove(os.path.join(self.adir, fremd.ADDON, fremd.LUA))
        self.clock[0] = NOW + 3600
        self.f.tick()
        self.assertNotIn("If-None-Match", self.net.calls[1][1])

    def test_429_503_retry_after(self):
        self.net.answers.append((429, {"Retry-After": "7200"}, b""))
        self.assertEqual(self.f.tick(), "429")
        self.clock[0] = NOW + 3600
        self.assertIsNone(self.f.tick())                            # Retry-After 2 Std. gilt
        self.clock[0] = NOW + 7200
        self.net.answers.append((503, {"Retry-After": "5"}, b""))
        self.assertEqual(self.f.tick(), "503")
        self.clock[0] = NOW + 7200 + 60
        self.assertIsNone(self.f.tick())                            # mindestens 1 Stunde
        self.assertEqual(len(self.net.calls), 2)
        self.assertFalse(os.path.exists(os.path.join(self.adir, fremd.ADDON)))

    def test_kein_netz(self):
        self.net.answers.append(OSError("weg"))
        self.assertEqual(self.f.tick(), "netz")
        self.assertTrue(any("nicht möglich" in x for x in self.logs))
        self.clock[0] = NOW + 3600
        self.assertEqual(self.f.tick(), "ok")

    def test_netzfehler_mit_grund(self):
        # UP-FREMD-URLERR (2.3.33): das Fenster nennt den Grund, nicht nur "URLError"
        import socket
        import ssl
        import urllib.error
        cases = [
            (urllib.error.URLError(ssl.SSLCertVerificationError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: "
                                                                   "unable to get local issuer certificate (_ssl.c:1006)")),
             "CERTIFICATE_VERIFY_FAILED"),
            (urllib.error.URLError(socket.gaierror(11001, "getaddrinfo failed")), "getaddrinfo failed"),
            (urllib.error.URLError("timed out"), "timed out"),
            (TimeoutError("The read operation timed out"), "TimeoutError: The read operation timed out"),
            (urllib.error.URLError(ConnectionRefusedError(10061, "refused")), "ConnectionRefusedError"),
            (urllib.error.URLError("Tunnel connection failed: 407 https://user:geheim@proxy.local:8080"), "Tunnel connection failed"),
        ]
        for k, (exc, want) in enumerate(cases):
            with self.subTest(want):
                self.logs.clear()
                self.clock[0] = NOW + 3600 * k
                self.net.answers.append(exc)
                self.assertEqual(self.f.tick(), "netz")
                line = [x for x in self.logs if "nicht möglich" in x]
                self.assertEqual(len(line), 1, self.logs)
                self.assertIn(want, line[0])
                self.assertNotIn("geheim", line[0])
                self.assertLessEqual(len(fremd.net_reason(exc)), 160)
                self.assertIn(want, self.st["fremd"]["status"])

    def test_verbindung_zurueckgesetzt(self):
        # Beleg 03.12. 15:16 (Laptop): AHledger setzt Verbindungen aus diesem Netz zurück -> eigene Meldung, Takt bleibt 1 Std.
        import urllib.error
        self.net.answers.append(urllib.error.URLError(ConnectionResetError(10054, "Eine vorhandene Verbindung wurde vom Remotehost geschlossen")))
        self.assertEqual(self.f.tick(), "netz")
        line = [x for x in self.logs if x.startswith("Fremdpreise:")]
        self.assertEqual(len(line), 1)
        self.assertIn("AHledger setzt die Verbindung aus diesem Netz zurück", line[0])
        self.assertIn("10054", line[0])
        self.assertEqual(self.st["fremd"]["naechster"], NOW + 3600)
        self.clock[0] = NOW + 600
        self.assertIsNone(self.f.tick())
        self.assertFalse(fremd.is_reset(urllib.error.URLError("timed out")))

    def test_status_in_daten_lieferung(self):
        # UP-FREMD-URLERR: je Rechner belegbar – auch Fehler stehen in st["daten"]["fremd_status"] (-> stand.json)
        import urllib.error
        self.net.answers.append(urllib.error.URLError("timed out"))
        self.f.tick()
        fs = self.st["daten"]["fremd_status"]
        self.assertIn("timed out", fs["status"])
        self.assertEqual((fs["letzter"], fs["ok"], fs["version"]), (NOW, 0, "2.3.31"))
        self.clock[0] = NOW + 3600
        self.f.tick()
        fs = self.st["daten"]["fremd_status"]
        self.assertEqual((fs["status"], fs["ok"]), ("ok", NOW + 3600))
        self.clock[0] = NOW + 7200
        self.net.answers.append((429, {"Retry-After": "60"}, b""))
        self.f.tick()
        fs = self.st["daten"]["fremd_status"]
        self.assertIn("HTTP 429", fs["status"])
        self.assertEqual(fs["ok"], NOW + 3600)                       # letzter Erfolg bleibt sichtbar
        st = {}
        fremd.mark_off(st, "2.3.33")
        self.assertEqual(st["daten"]["fremd_status"]["status"], "Schalter aus")

    def test_kaputte_tabelle_laesst_alte_datei(self):
        self.f.tick()
        before = self.lua()
        self.clock[0] = NOW + 3600
        self.net.answers.append((200, {"ETag": '"e2"'}, b"AHL1|forever/pvp/horde/eu|1796599700|2\n2589:1:1:1:1:1:1:1:1\n"))
        self.assertEqual(self.f.tick(), "verworfen")
        self.assertEqual(self.lua(), before)
        self.assertEqual(self.st["fremd"]["etag"], '"e1"')
        self.assertFalse([n for n in os.listdir(os.path.join(self.adir, fremd.ADDON)) if n.endswith(".gsneu")])

    def test_leere_tabelle(self):
        self.net.answers.append((200, {}, table([])))
        self.assertEqual(self.f.tick(), "verworfen")
        self.assertFalse(os.path.exists(os.path.join(self.adir, fremd.ADDON)))

    def test_schalter_aus(self):
        f = self.make({"fremdpreise": False})
        self.assertIsNone(f.tick())
        f = self.make({})
        self.assertIsNone(f.tick())
        self.assertEqual(self.net.calls, [])

    def test_nach_alter_frist_weiter(self):
        # 2.3.31 hätte ab 09.12.2026 23:00 UTC (1796857200) geleert und nichts mehr geholt – ab 2.3.32 läuft es weiter
        for t in (1796857200 - 3600, 1796857200, 1796857200 + 3600, 1796857200 + 86400 * 365):   # je 1 Std. oder mehr auseinander
            self.clock[0] = t
            self.assertEqual(self.f.tick(), "ok")
        self.assertEqual(len(self.net.calls), 4)
        self.assertIn("[2589] = { 28,", self.lua())

    def test_nur_neueste_tabelle(self):
        # C2: die Datei hält nur die neueste Tabelle – keine Kopien, keine Sammlung
        self.f.tick()
        self.clock[0] = NOW + 3600
        self.net.answers.append((200, {"ETag": '"e2"'}, table(["14047:600:590:100:1:2:3:4:50"], stand=NOW + 3000)))
        self.assertEqual(self.f.tick(), "ok")
        txt = self.lua()
        self.assertNotIn("[2589]", txt)
        self.assertIn("[14047] = { 590, 600, 100, 5, 1, 2, 3, 4 },", txt)
        self.assertIn(f"stand = {NOW + 3000},", txt)
        self.assertEqual(sorted(os.listdir(os.path.join(self.adir, fremd.ADDON))), ["AHSentinel_Fremd.toc", "Fremd.lua"])
        self.assertEqual(self.st["fremd"]["etag"], '"e2"')
        # Statistik ersetzt, nicht angehängt (kein Verlauf aus AHledger-Daten)
        self.assertNotIsInstance(self.st["daten"]["fremd"], list)
        self.assertEqual(self.st["daten"]["fremd"]["ahledger_zeit"], NOW + 3000)

    def test_addons_ordner_fehlt(self):
        shutil.rmtree(self.adir)
        self.assertEqual(self.f.tick(), "ok")
        self.assertIn("gemeinsam", self.st["daten"]["fremd"])        # Stufe A läuft trotzdem
        self.assertNotIn("etag", self.st["fremd"])                    # ohne Datei kein ETag merken
        self.assertTrue(any("AddOns-Ordner" in x for x in self.logs))

    def test_ohne_eigenen_scan(self):
        os.remove(os.path.join(self.svdir, "AHSentinel.lua"))
        self.assertEqual(self.f.tick(), "ok")
        self.assertEqual(self.st["daten"]["fremd"]["eigener_scan"], "fehlt")


class EigenerScan(Base):
    def test_anderer_markt_zuerst_und_klammer_in_text(self):
        with open(os.path.join(self.svdir, "AHSentinel.lua"), "w", encoding="utf-8") as f:
            f.write(sv_text({2589: 35}, {2589: 17454}, t=111, u=[2589], other_first=True))
        t, price, qty, u = fremd.read_own_scan(os.path.join(self.svdir, "AHSentinel.lua"))
        self.assertEqual((t, price, qty, u), (111, {2589: 35}, {2589: 17454}, {2589}))

    def test_unbestaetigte_zaehlen_nicht(self):
        own = (NOW, {2589: 35, 14047: 501}, {2589: 1, 14047: 1}, {2589})
        _, items = fremd.parse_table(table(ROWS), NOW)
        st = fremd.compare(NOW, items, own)
        self.assertEqual(st["gemeinsam"], 1)
        self.assertEqual(st["unbestaetigt_ausgelassen"], 1)

    def test_quantil_nachrechnen(self):
        rows = [f"{i}:100:100:10:::::" for i in range(1, 11)]
        own = (NOW, {i: 100 + i for i in range(1, 11)}, {i: 20 for i in range(1, 11)}, set())
        _, items = fremd.parse_table(table(rows), NOW)
        st = fremd.compare(NOW, items, own)
        # Abweichungen 1..10 %: Median (nächster Rang, Stelle 5) = 5 %, 90 % (Stelle 9) = 9 %
        self.assertEqual((st["median_abw_prozent"], st["q90_betrag_prozent"]), (5.0, 9.0))
        self.assertEqual(st["median_mengen_verhaeltnis"], 2.0)
        self.assertEqual(st["innerhalb_10_prozent"], 10)
        self.assertEqual(st["groesste"][0], [10, 10.0])


class LuaGueltig(Base):
    def test_datei_ist_gueltiges_lua(self):
        luac = shutil.which("luac5.1") or shutil.which("luac")
        if not luac:
            self.skipTest("luac fehlt")
        self.f.tick()
        p = os.path.join(self.adir, fremd.ADDON, fremd.LUA)
        r = subprocess.run([luac, "-p", p], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        lua = shutil.which("lua5.1") or shutil.which("lua")
        if lua:
            code = (f'dofile([[{p}]]); local d = AHSentinelFremdDB; local n = 0; for _ in pairs(d.items) do n = n + 1 end; '
                    'print(n, d.items[2589][1], d.items[16072][4], d.items[999999][1] == nil, d.items[16072][8], d.felder[5], d.ablauf == nil)')
            out = subprocess.run([lua, "-e", code], capture_output=True, text=True).stdout.split("\t")
            self.assertEqual(out[0], "4")
            self.assertEqual(out[1], "28")
            self.assertEqual(out[2], "0.4")
            self.assertEqual(out[3], "true")
            self.assertEqual(out[4], "12000")
            self.assertEqual(out[5], "med7")
            self.assertEqual(out[6].strip(), "true")

    def test_7000_items_laden(self):
        lua = shutil.which("lua5.1") or shutil.which("lua")
        if not lua:
            self.skipTest("lua fehlt")
        rows = [f"{i}:{i * 3}:{i * 2}:{i % 500}:::::{i % 97}" for i in range(1, 7050)]
        _, items = fremd.parse_table(table(rows), NOW)
        p = os.path.join(self.tmp, "x.lua")
        with open(p, "w", encoding="utf-8") as f:
            f.write(fremd.lua_text(NOW, NOW, items))
        code = (f'local t = os.clock(); dofile([[{p}]]); local n = 0; for _ in pairs(AHSentinelFremdDB.items) do n = n + 1 end; '
                'print(n, string.format("%.1f", (os.clock() - t) * 1000))')
        out = subprocess.run([lua, "-e", code], capture_output=True, text=True)
        n, ms = out.stdout.split()
        self.assertEqual(n, "7049", out.stderr)
        print(f"\n  7049 Items: {os.path.getsize(p)} Byte, Laden {ms} ms (lua5.1 offline)")


class Diagnose(unittest.TestCase):
    """UP-FREMD-URLERR (b): Fremdpreise-Diagnose.bat – Grund, Python, OpenSSL, certifi; Prüfung der Zertifikate bleibt an."""

    def run_diag(self, get, cf=None):
        lines = []
        res = fremd.diagnose("2.3.33", out=lines.append, ssl_context=None, certifi_file=lambda: cf, get=get,
                             resolve=lambda h, p: [(0, 0, 0, "", ("192.0.2.1", 443))])
        return res, "\n".join(lines)

    def test_zertifikat_abgelehnt_ohne_certifi(self):
        import ssl
        import urllib.error

        def get(url, headers, ctx):
            self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)          # nie ohne Prüfung
            self.assertTrue(ctx.check_hostname)
            self.assertEqual(headers["User-Agent"], "RaidMasterUploader/2.3.33 (AHSentinel)")
            raise urllib.error.URLError(ssl.SSLCertVerificationError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed"))
        res, text = self.run_diag(get)
        self.assertIn("OpenSSL:", text)
        self.assertIn("Python:", text)
        self.assertIn("certifi: nein", text)
        self.assertIn("DNS api.ahledger.com: 192.0.2.1", text)
        self.assertEqual(len(res["abrufe"]), 2)                            # ohne certifi: Uploader + nur Windows
        self.assertIn("CERTIFICATE_VERIFY_FAILED", text)
        self.assertIn("Ergebnis: Zertifikat wird nicht anerkannt. certifi fehlt", text)

    def test_nur_certifi_geht(self):
        import ssl
        import urllib.error
        cf = fremd.__file__                                                  # irgendeine Datei – Kontext wird nicht geladen
        calls = []

        def get(url, headers, ctx):
            calls.append(ctx)
            if len(calls) == 3:
                return 200, {}, table(ROWS, stand=int(__import__('time').time()) - 300)
            raise urllib.error.URLError(ssl.SSLCertVerificationError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] x"))
        orig = ssl.create_default_context
        ssl.create_default_context = lambda cafile=None: orig()
        try:
            res, text = self.run_diag(get, cf=cf)
        finally:
            ssl.create_default_context = orig
        self.assertEqual(len(calls), 3)
        self.assertIn("Tabelle gültig: 4 Items", text)
        self.assertIn('Ergebnis: Abruf geht – aber nur mit "nur certifi"', text)

    def test_proxy_ohne_passwort(self):
        import urllib.request
        orig = urllib.request.getproxies
        urllib.request.getproxies = lambda: {"https": "http://max:geheim@proxy.local:8080", "no": "x"}
        try:
            res, text = self.run_diag(lambda u, h, c: (200, {}, table(ROWS, stand=int(__import__('time').time()) - 300)))
        finally:
            urllib.request.getproxies = orig
        self.assertIn("https=http://***@proxy.local:8080", text)
        self.assertNotIn("geheim", text)
        self.assertNotIn("no=", text)
        self.assertIn("Ergebnis: Abruf geht.", text)


class Einbau(unittest.TestCase):
    def test_nie_automatisch_installieren(self):
        self.assertIn("ahsentinel_fremd", addons.NEVER)

    def test_standard(self):
        self.assertTrue(fremd.default_for({"savedvariables_path": "C:/x/RaidMaster.lua"}))
        self.assertFalse(fremd.default_for({}))
        self.assertFalse(fremd.enabled({}))
        self.assertFalse(fremd.enabled({"fremdpreise": "ja"}))

    def test_uploader_schalter(self):
        src = open(os.path.join(HERE, "uploader.py"), encoding="utf-8").read()
        self.assertIn('"fremdpreise")', src)                       # USER_KEYS
        self.assertIn("fremder.tick()", src)
        self.assertIn("cfg = fremd_default(load_config())", src)
        i, j = src.index("cfg = fremd_default(load_config())"), src.index("path = choose_path(cfg)\n    if had_stored")
        self.assertLess(i, j)                                       # vor choose_path
        diag = open(os.path.join(HERE, "Fremdpreise-Diagnose.bat"), "rb").read()
        self.assertIn(b"--fremd-diagnose", diag)
        self.assertIn('"--fremd-diagnose" in sys.argv', src)
        self.assertIn("fremd_get", src)
        for x in ("an", "aus"):
            bat = open(os.path.join(HERE, f"Fremdpreise-{x}.bat"), "rb").read()
            self.assertIn(f"--fremdpreise {x}".encode(), bat)
            self.assertIn(b"\r\n", bat)


if __name__ == "__main__":
    unittest.main()
