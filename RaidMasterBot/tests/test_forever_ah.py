"""T-FOREVER-STUENDLICH (Auftrag Supervisor 18.12.2026 05:20, ab Bot 1.5.214): Forever-AH-Kennzahlen – Nachbau ohne Netz.
Geprüft: Kennzahlen exakt (Min/Median/Menge/Angebote, ohne Sofortkauf), bedingter Abruf (If-Modified-Since -> 304 -> nichts gelesen/geschrieben),
nur Kennzahlen in der Datei (keine Rohfelder), leere Häuser ohne Datei, Aufbewahrung höchstens 30 Tage (Grenze genau), Platz-Wächter 2 GB,
3 Fehler in Folge -> 1 Meldung, Erholung -> Entwarnung, Token/Geheimnis nie im Protokoll, Lauf im Hintergrund-Thread."""
import asyncio
import email.message
import gzip
import json
import os
import shutil
import sys
import tempfile
import unittest
import urllib.error
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

TOK = "tok-forever-geheim"
CID, SEC = "cid-geheim-123", "sec-geheim-456"
NOW = datetime(2026, 12, 18, 5, 30, tzinfo=timezone.utc)
LM1 = "Fri, 18 Dec 2026 04:02:22 GMT"
LM2 = "Fri, 18 Dec 2026 05:02:25 GMT"

AUKT = {"auctions": [
    {"id": 1, "item": {"id": 2589}, "buyout": 1000, "quantity": 10, "time_left": "LONG"},   # 100 je Stück
    {"id": 2, "item": {"id": 2589}, "buyout": 600, "quantity": 2, "time_left": "SHORT"},    # 300
    {"id": 3, "item": {"id": 2589}, "bid": 50, "quantity": 4, "time_left": "SHORT"},        # ohne Sofortkauf: zählt Menge/Angebot, kein Preis
    {"id": 4, "item": {"id": 7000, "rand": 5}, "bid": 9, "quantity": 1, "time_left": "LONG"},  # nur ohne Sofortkauf
]}
WAREN = {"auctions": [{"id": 9, "item": {"id": 2770}, "quantity": 20, "unit_price": 450, "time_left": "LONG"},
                      {"id": 10, "item": {"id": 2770}, "quantity": 5, "unit_price": 350, "time_left": "LONG"},
                      {"id": 11, "item": {"id": 2770}, "quantity": 1, "unit_price": 351, "time_left": "LONG"}]}


class Resp:
    def __init__(self, body, headers):
        self._b, self.headers, self.status = body, headers, 200
        self.gelesen = 0

    def read(self, n=-1):
        b, self._b = (self._b, b"") if n is None or n < 0 else (self._b[:n], self._b[n:])
        self.gelesen += len(b)
        return b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Forever(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from bot_harness import load_bot
        load_bot()
        cls.m = sys.modules["forever_ah"]
        cls.ba = sys.modules["blizzard_alle"]
        cls.bac = sys.modules["blizzard_api_check"]

    def setUp(self):
        m, ba, bac = self.m, self.ba, self.bac
        self.dir = tempfile.mkdtemp()
        self.saved = (bac.token, bac.api, ba.urllib.request.urlopen, ba.CHUNK, m._frei, m._jetzt, m.ORDNER_STANDARD)
        self.frei = [100 * 1024 ** 3]          # FOREVER-AUFBEWAHRUNG1: freier Platz im Nachbau (statt der echten Platte)
        m._frei = lambda pfad: self.frei[0]
        m._jetzt = lambda: NOW                 # feste Lauf-Zeit (FOREVER-VERZUG1: Alter = Lauf-Zeit − Last-Modified)
        m.ORDNER_STANDARD = os.path.join(self.dir, "gs-forever")      # FOREVER-ORDNER1: Ordner für den Job (im Test beschreibbar)
        os.makedirs(m.ORDNER_STANDARD)
        self.lm = {"113": LM1, "114": LM1, "112": LM1}
        self.fehl, self.urls, self.ims = set(), [], []
        bac.token = lambda region, cid, sec: (TOK, 200)

        def api(region, tok, path, ns):
            if path == "/data/wow/ruleset/index":
                return 200, json.dumps({"rulesets": [{"id": 1, "name": "PvP"}, {"id": 2, "name": "Normal"}]}).encode(), {}
            if path == "/data/wow/ruleset/1/auctions/":
                return 200, json.dumps({"auctions": [{"id": 113, "name": "Horde"}, {"id": 112, "name": "Allianz"}]}).encode(), {}
            return 404, b"", {}

        def urlopen(req, timeout=0):
            u = req.full_url.split("?")[0]
            self.urls.append(u)
            ims = req.get_header("If-modified-since")
            self.ims.append(ims)
            haus = u.split("/auctions/")[1].split("/")[0]
            if haus in self.fehl:
                raise urllib.error.HTTPError(u, 503, "x", email.message.Message(), None)
            lm = self.lm[haus]
            if ims == lm:
                h = email.message.Message()
                h["Last-Modified"] = lm
                raise urllib.error.HTTPError(u, 304, "Not Modified", h, None)
            if haus == "112":
                return Resp(b'{"auctions": []}', {"Last-Modified": lm})
            body = WAREN if u.endswith("/commodities") else AUKT
            return Resp(json.dumps(body).encode(), {"Last-Modified": lm})
        bac.api, ba.urllib.request.urlopen, ba.CHUNK = api, urlopen, 7
        self.log = []

    def tearDown(self):
        m, ba, bac = self.m, self.ba, self.bac
        bac.token, bac.api, ba.urllib.request.urlopen, ba.CHUNK, m._frei, m._jetzt, m.ORDNER_STANDARD = self.saved
        shutil.rmtree(self.dir, ignore_errors=True)

    def lauf(self, zustand=None, now=NOW):
        return self.m.lauf(CID, SEC, zustand or {}, self.dir, now, self.log.append)

    def dateien(self):
        out = []
        for root, _, files in os.walk(os.path.join(self.dir, "data", "forever_ah")):
            out += sorted(files)
        return out

    def test_kennzahlen(self):
        n, st = self.m.kennzahlen(AUKT["auctions"])
        self.assertEqual(n, 4)
        self.assertEqual(st[2589], (100, 200, 16, 3))          # Preise 100 und 300 -> Median 200; Menge 10+2+4
        self.assertEqual(st[7000], (None, None, 1, 1))
        n, st = self.m.kennzahlen(WAREN["auctions"])
        self.assertEqual(st[2770], (350, 351, 26, 3))

    def test_T_FOREVER_STUENDLICH_lauf_304_und_datei(self):
        r1 = self.lauf()
        self.assertEqual(r1["geschrieben"], 2)                 # 113 Auktionen + Waren; 112 leer -> keine Datei
        self.assertEqual(self.dateien(), ["20261218T040222Z-113-a.csv.gz", "20261218T040222Z-113-w.csv.gz"])
        p = os.path.join(self.dir, "data", "forever_ah", "2026-12-18", "20261218T040222Z-113-a.csv.gz")
        with gzip.open(p, "rt", encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(text.splitlines()[1:], ["item;min;median;menge;angebote", "2589;100;200;16;3", "7000;;;1;1"])
        self.assertNotIn("time_left", text)
        self.assertNotIn("LONG", text)
        self.assertEqual(r1["zustand"]["lm"]["113-a"], LM1)
        # zweiter Lauf: gleicher Stand -> 304, nichts gelesen, nichts geschrieben
        self.urls.clear()
        self.ims.clear()
        r2 = self.lauf(r1["zustand"])
        self.assertEqual(r2["geschrieben"], 0)
        self.assertTrue(all(x == LM1 for x in self.ims))
        # neuer Stand bei 113 -> genau 2 neue Dateien
        self.lm["113"] = LM2
        r3 = self.lauf(r2["zustand"])
        self.assertEqual(r3["geschrieben"], 2)
        self.assertEqual(len(self.dateien()), 4)
        text = "\n".join(self.log)
        for g in (TOK, CID, SEC):
            self.assertNotIn(g, text)
        self.assertIn("Forever-AH Haus 113 Auktionen: 200, Last-Modified " + LM1 + ", 4 Einträge, 2 Items", text)
        self.assertIn("Forever-AH Haus 113 Waren: 304", text)

    def test_T_FOREVER_AUFBEWAHRUNG1_keine_altersgrenze(self):
        """Entscheid 22.12.: Kennzahlen bleiben – auch nach 30 und 400 Tagen. Gelöscht werden nur liegen gebliebene .tmp (> 1 Std.)."""
        m = self.m
        ordner = os.path.join(self.dir, "data", "forever_ah")
        alt = NOW - timedelta(days=400)
        m.schreiben(ordner, 113, "a", alt, 1, {1: (1, 1, 1, 1)})
        m.schreiben(ordner, 113, "a", NOW - timedelta(days=30, seconds=1), 1, {1: (1, 1, 1, 1)})
        tmp = os.path.join(ordner, alt.strftime("%Y-%m-%d"), "x.csv.gz.tmp")
        open(tmp, "w").close()
        os.utime(tmp, (0, 0))
        self.assertEqual(m.aufraeumen(ordner, NOW), 1)                               # nur die .tmp
        self.assertEqual(len(self.dateien()), 2)
        r = self.lauf(now=NOW + timedelta(days=365))
        self.assertEqual(r["geloescht"], 0)
        self.assertEqual(len([d for d in self.dateien() if d.endswith(".csv.gz")]), 4)  # 2 alte + 2 neue Stände
        self.assertEqual(m.aufraeumen(ordner, NOW, max_tage=30), 2)                   # nach Alter nur mit ausdrücklicher Grenze (400 T + 30 T 1 s)

    def test_platz_voll(self):
        """Halt nach FREIEM Platz: unter FREI_HALT nichts schreiben, nichts löschen; danach weiter."""
        m = self.m
        self.frei[0] = m.FREI_HALT - 1
        r = self.lauf()
        self.assertEqual((r["geschrieben"], r["platz_voll"]), (0, True))
        self.assertIn("PLATZ: frei unter 6 GB – nichts geschrieben", "\n".join(self.log))
        self.frei[0] = m.FREI_HALT + 1
        r = self.lauf({})
        self.assertEqual((r["geschrieben"], r["platz_voll"]), (2, False))
        # Platz wird während des Laufs knapp: nach der ersten Datei Halt
        werte = iter([m.FREI_HALT + 1, m.FREI_HALT - 1])
        m._frei = lambda pfad: next(werte, m.FREI_HALT - 1)
        self.lm["113"] = LM2
        r = self.lauf(r["zustand"])
        self.assertEqual((r["geschrieben"], r["platz_voll"]), (1, True))

    def test_platz_vorrat_tage(self):
        """MB/Tag aus vollen Tagen (ohne heute); reicht = (frei − Halt) / MB/Tag."""
        m = self.m
        ordner = os.path.join(self.dir, "data", "forever_ah")
        for tag in ("2026-12-15", "2026-12-16"):
            os.makedirs(os.path.join(ordner, tag))
            with open(os.path.join(ordner, tag, "20261215T000000Z-113-a.csv.gz"), "wb") as f:
                f.write(b"x" * (3 * 1024 ** 2 if tag.endswith("15") else 1024 ** 2))   # 3 MB + 1 MB -> 2 MB/Tag
        self.assertAlmostEqual(m.mb_je_tag(ordner, "2026-12-18"), 2.0)
        self.frei[0] = m.FREI_HALT + 50 * 1024 ** 2                                     # 50 MB über dem Halt -> 25 Tage
        r = self.lauf()
        self.assertAlmostEqual(r["tage_rest"], 25.0)
        self.assertIn("2.0 MB/Tag, reicht ~25 Tage", "\n".join(self.log))
        self.assertIsNone(m.mb_je_tag(os.path.join(self.dir, "leer"), "2026-12-18"))

    def test_drei_fehler_meldung_und_entwarnung(self):
        m = self.m
        fz = sys.modules["frische_bot"]
        msgs = []

        async def melden(t):
            msgs.append(t)
        saved = (fz._melden, m.state.save, m.bac.credentials, m.BASE)
        fz._melden, m.state.save, m.bac.credentials, m.BASE = melden, (lambda: None), (lambda: (CID, SEC)), self.dir
        alt_state = {k: m.state.data.pop(k, None) for k in ("forever_ah", "server_waechter")}
        try:
            self.fehl.add("113")
            for _ in range(2):
                asyncio.run(m.einmal())
            self.assertEqual(msgs, [])
            asyncio.run(m.einmal())
            asyncio.run(m.einmal())
            self.assertEqual(len(msgs), 1)
            self.assertIn("113-a, 113-w", msgs[0])
            self.assertNotIn("Leinen", msgs[0])
            self.fehl.clear()
            asyncio.run(m.einmal())
            self.assertEqual(len(msgs), 2)
            self.assertIn("wieder ok", msgs[1])
            for g in (TOK, CID, SEC):
                self.assertNotIn(g, "\n".join(msgs))
        finally:
            fz._melden, m.state.save, m.bac.credentials, m.BASE = saved
            for k, v in alt_state.items():
                m.state.data.pop(k, None)
                if v is not None:
                    m.state.data[k] = v

    def test_abgebrochener_download_zaehlt_als_fehler(self):
        import http.client
        orig = Resp.read

        def kaputt(self_, n=-1):
            raise http.client.IncompleteRead(b"", 100)
        Resp.read = kaputt
        try:
            r = self.lauf()
        finally:
            Resp.read = orig
        self.assertEqual(r["zustand"]["folge"]["113-a"], 1)
        self.assertNotIn("113-a", r["zustand"]["lm"])           # nicht als gelesen gemerkt -> nächster Lauf holt nach
        self.assertEqual(r["geschrieben"], 0)

    def test_kein_token(self):
        self.bac.token = lambda region, cid, sec: (None, 401)
        z = {}
        for _ in range(3):
            z = self.lauf(z)["zustand"]
        self.assertEqual(z["folge"]["token"], 3)



LM3 = "Fri, 18 Dec 2026 06:02:25 GMT"      # 1 Std. nach LM2
LM9 = "Fri, 18 Dec 2026 09:02:25 GMT"      # Lücke 3 Std. nach LM3

A1 = {"auctions": [
    {"id": 1, "item": {"id": 2589}, "buyout": 1000, "quantity": 10, "time_left": "LONG"},       # 100/St.
    {"id": 2, "item": {"id": 2589}, "buyout": 600, "quantity": 2, "time_left": "SHORT"},        # 300/St.
    {"id": 3, "item": {"id": 2589}, "bid": 50, "quantity": 4, "time_left": "VERY_LONG"},        # ohne Sofortkauf
    {"id": 4, "item": {"id": 2589}, "buyout": 200, "quantity": 1, "time_left": "MEDIUM"},       # 200/St.
    {"id": 5, "item": {"id": 7000}, "buyout": 900, "quantity": 3, "time_left": "LONG"},         # 300/St., verschwindet ganz
]}
A2 = {"auctions": [   # id 1 weg (LONG -> weg_q 10), id 2 weg (SHORT -> weg_kurz_q 2), id 5 weg (Item 7000 ganz weg, weg_q 3), id 6 neu
    {"id": 3, "item": {"id": 2589}, "bid": 50, "quantity": 4, "time_left": "LONG"},
    {"id": 4, "item": {"id": 2589}, "buyout": 200, "quantity": 1, "time_left": "MEDIUM"},
    {"id": 6, "item": {"id": 2589}, "buyout": 90, "quantity": 1, "time_left": "VERY_LONG"},
]}
W1 = {"auctions": [{"id": 9, "item": {"id": 2770}, "quantity": 20, "unit_price": 450, "time_left": "LONG"},
                   {"id": 10, "item": {"id": 2770}, "quantity": 5, "unit_price": 350, "time_left": "LONG"},
                   {"id": 11, "item": {"id": 2770}, "quantity": 1, "unit_price": 351, "time_left": "LONG"}]}
W2 = {"auctions": [{"id": 9, "item": {"id": 2770}, "quantity": 12, "unit_price": 450, "time_left": "LONG"},   # Teilverkauf 8
                   {"id": 10, "item": {"id": 2770}, "quantity": 5, "unit_price": 350, "time_left": "LONG"}]}  # id 11 weg (1)


class TeilA(unittest.TestCase):
    """T-FOREVER-PREIS1-A (Freigabe Supervisor 18.12. 23:31): neue Spalten hinten, Absatz-Schätzung, ID-Liste ohne Preise, Speicher-Wächter.
    Nutzt den Nachbau von Forever (setUp/tearDown), ohne dessen Tests zu erben."""
    @classmethod
    def setUpClass(cls):
        Forever.setUpClass.__func__(cls)

    lauf = Forever.lauf
    dateien = Forever.dateien

    def setUp(self):
        Forever.setUp(self)
        global AUKT, WAREN
        self._alt = (AUKT, WAREN)
        AUKT, WAREN = A1, W1

    def tearDown(self):
        global AUKT, WAREN
        AUKT, WAREN = self._alt
        Forever.tearDown(self)

    def stand(self, zustand, lm, a, w):
        global AUKT, WAREN
        AUKT, WAREN = a, w
        self.lm["113"] = lm
        return self.m.lauf(CID, SEC, zustand, self.dir, NOW, self.log.append, teil_a=True)

    def zeilen(self, stempel, art):
        p = os.path.join(self.dir, "data", "forever_ah", "2026-12-18", f"{stempel}-113-{art}.csv.gz")
        with gzip.open(p, "rt", encoding="utf-8") as f:
            return f.read().splitlines()

    def test_median_stueck_p15_gegenprobe(self):
        m = self.m
        # 100×10, 200×1, 300×2: T=13 -> Stelle 7 -> 100; k=ceil(1,95)=2 -> Stelle 1 -> 100
        self.assertEqual(m.median_stueck_p15([(100, 10), (300, 2), (200, 1)]), (100, 100))
        # 350×5, 351×1, 450×20: T=26 -> Stelle 13 -> 450 (ungewichtet wäre es 351); k=ceil(3,9)=4 -> Stelle 2 -> 350
        self.assertEqual(m.median_stueck_p15([(450, 20), (350, 5), (351, 1)]), (450, 350))
        # 20 Einzelstücke 1..20: T=20 -> Stelle 10 -> 10; k=3 -> Stelle 2 -> 2
        self.assertEqual(m.median_stueck_p15([(i, 1) for i in range(20, 0, -1)]), (10, 2))
        self.assertEqual(m.median_stueck_p15([]), (None, None))

    def test_absatz_gegenprobe(self):
        m = self.m
        v, j = m.IdListe(), m.IdListe()
        for aid, it, q, tl in ((5, 1, 3, "LONG"), (1, 1, 10, "SHORT"), (7, 2, 20, "MEDIUM"), (9, 2, 4, "VERY_LONG")):
            v.add(aid, it, q, tl)
        for aid, it, q, tl in ((7, 2, 15, "MEDIUM"), (8, 2, 1, "LONG"), (9, 2, 4, "LONG")):
            j.add(aid, it, q, tl)
        self.assertEqual(m.absatz(v.sortiert(), j.sortiert()), ({1: 3}, {1: 10}, {2: 5}))

    def test_T_FOREVER_PREIS1_A_ablauf(self):
        r1 = self.stand({}, LM1, A1, W1)
        z = self.zeilen("20261218T040222Z", "a")
        self.assertIn("Daten: Blizzard Entertainment", z[0])
        self.assertIn("Schätzung", z[0])
        self.assertEqual(z[1], "item;min;median;menge;angebote;median_stueck;p15;weg_q;weg_ablauf_q;teil_q;menge_ohne_sk;weg_min;weg_median_stueck;weg_max")
        self.assertIn("vorstand=- abstand_s=- zaehlt=-", z[0])
        # erster Stand: weg-Spalten LEER; ohne Sofortkauf (id 3, 4 St.) in menge, nicht in min/median (Bedingung 2 + 3)
        self.assertEqual(z[2:], ["2589;100;200;17;4;100;100;;;;4;;;", "7000;300;300;3;1;300;300;;;;0;;;"])
        # ID-Liste (Format 2, DC-WEGPREIS1): id/Item/Menge/Klasse + Stückpreis, 21 Byte je Angebot
        ids_p = os.path.join(self.dir, "data", "forever_ah_ids", "113-a.ids.gz")
        with gzip.open(ids_p, "rb") as f:
            kopf = json.loads(f.readline())
            rest = f.read()
        self.assertEqual(kopf["n"], 5)
        self.assertEqual(len(rest), 5 * sum(kopf["isz"]))
        self.assertEqual((kopf["v"], kopf["isz"]), (2, [8, 4, 4, 1, 4]))
        snap, ids = self.m.ids_lesen(os.path.join(self.dir, "data", "forever_ah_ids"), 113, "a")
        self.assertEqual(list(ids.id), [1, 2, 3, 4, 5])
        self.assertEqual(list(ids.q), [10, 2, 4, 1, 3])
        self.assertEqual(list(ids.p), [100, 300, 0, 200, 300])        # Stückpreis: 1000/10, 600/2, ohne Sofortkauf 0, 200/1, 900/3
        # zweiter Stand 1 Std. später
        self.stand(r1["zustand"], LM2, A2, W2)
        z = self.zeilen("20261218T050225Z", "a")
        self.assertEqual(z[2:], ["2589;90;145;6;3;90;90;10;2;0;4;100;100;100", "7000;;;0;0;;;3;0;0;0;300;300;300"])
        w = self.zeilen("20261218T050225Z", "w")
        self.assertEqual(w[2:], ["2770;350;400;17;2;450;350;1;0;8;0;351;351;351"])
        self.assertIn("vorstand=20261218T040222Z abstand_s=3603 zaehlt=LONG,VERY_LONG", z[0])
        self.assertIn("Teil A: Vorstand 20261218T040222Z (Abstand 1.00 Std., zählt LONG,VERY_LONG), weg 13 St., weg_ablauf 2 St., teil 0 St.",
                      "\n".join(self.log))

    def test_luecke_4std_nur_very_long(self):
        """Bedingung 9: Paar mit 4 Std. Abstand wird NICHT verworfen; es zählt nur VERY_LONG (Untergrenze 12 Std. > 4 Std.).
        id 1 (LONG 10) und id 5 (LONG 3) können in 4 Std. abgelaufen sein -> weg_ablauf; id 2 (SHORT 2) ebenso."""
        r = self.stand({}, LM2, A1, W1)
        self.stand(r["zustand"], LM9, A2, W2)
        z = self.zeilen("20261218T090225Z", "a")
        self.assertIn("abstand_s=14400 zaehlt=VERY_LONG", z[0])
        self.assertEqual(z[2:], ["2589;90;145;6;3;90;90;0;12;0;4;;;", "7000;;;0;0;;;0;3;0;0;;;"])
        w = self.zeilen("20261218T090225Z", "w")
        self.assertEqual(w[2:], ["2770;350;400;17;2;450;350;0;1;8;0;;;"])

    def test_abstand_12std_leer(self):
        r = self.stand({}, LM1, A1, W1)
        self.stand(r["zustand"], "Fri, 18 Dec 2026 16:02:22 GMT", A2, W2)     # genau 12 Std.: VERY_LONG (> 12 Std.) kann nicht mehr zählen
        z = self.zeilen("20261218T160222Z", "a")
        self.assertIn("abstand_s=43200 zaehlt=-", z[0])
        self.assertEqual(z[2:], ["2589;90;145;6;3;90;90;;;;4;;;"])
        self.assertIn("keine Klasse kann zählen", "\n".join(self.log))

    def test_klassen_grenzen(self):
        m = self.m
        n = {v: k for k, v in m.KLASSE_NAME.items()}
        self.assertEqual(m.zaehlende_klassen(1799), {n["MEDIUM"], n["LONG"], n["VERY_LONG"]})
        self.assertEqual(m.zaehlende_klassen(3603), {n["LONG"], n["VERY_LONG"]})          # 1 Std.: MEDIUM kann abgelaufen sein
        self.assertEqual(m.zaehlende_klassen(7177), {n["LONG"], n["VERY_LONG"]})          # 21:03:10 -> 23:02:47 (Stand ausgefallen)
        self.assertEqual(m.zaehlende_klassen(7200), {n["VERY_LONG"]})                     # genau 2 Std.: LONG nicht mehr sicher
        self.assertEqual(m.zaehlende_klassen(43200), set())
        # Gegenprobe zum gemessenen Fall (Homezugriff 19.12.): bei 2 Std. fast alle MEDIUM weg -> Ablauf, nicht Absatz
        v, j = m.IdListe(), m.IdListe()
        for aid, tl in ((1, "MEDIUM"), (2, "MEDIUM"), (3, "LONG"), (4, "VERY_LONG"), (5, "SHORT")):
            v.add(aid, 9, 1, tl)
        self.assertEqual(m.absatz(v.sortiert(), j.sortiert(), m.zaehlende_klassen(7177)), ({9: 2}, {9: 3}, {}))

    def test_ids_alt_geloescht(self):
        m = self.m
        o = os.path.join(self.dir, "ids")
        os.makedirs(o)
        for n, alter in (("alt.ids.gz", m.IDS_MAX_ALTER + 1), ("neu.ids.gz", m.IDS_MAX_ALTER - 60)):
            p = os.path.join(o, n)
            open(p, "w").close()
            t = NOW.timestamp() - alter
            os.utime(p, (t, t))
        self.assertEqual(m.ids_aufraeumen(o, NOW.timestamp()), 1)
        self.assertEqual(os.listdir(o), ["neu.ids.gz"])

    def test_kaputte_ids_datei(self):
        o = os.path.join(self.dir, "data", "forever_ah_ids")
        os.makedirs(o)
        with gzip.open(os.path.join(o, "113-a.ids.gz"), "wb") as f:
            f.write(b'{"v":1,"haus":"113","art":"a","snap":"20261218T040222Z","n":9,"isz":[8,8,8,1]}\nkurz')
        self.assertEqual(self.m.ids_lesen(o, 113, "a"), (None, None))

    def test_T_FOREVER_VERZUG1_tag_und_datei(self):
        m = self.m
        t1 = datetime(2026, 12, 18, 4, 10, tzinfo=timezone.utc)
        r = m.lauf(CID, SEC, {}, self.dir, t1, self.log.append)                      # Stand 04:02 (113 Daten, 112 leer)
        self.assertEqual(r["zustand"]["verzug"]["ab"], "04:10")
        self.lm["113"] = LM2
        r = m.lauf(CID, SEC, r["zustand"], self.dir, datetime(2026, 12, 18, 5, 40, tzinfo=timezone.utc), self.log.append)
        self.assertEqual(r["verzug3"], {})
        # 113 liefert nichts Neues mehr; 08:10 = 3 Std. 8 Min. nach 05:02 -> Meldung nur für 113 (112 hatte keine Einträge)
        r = m.lauf(CID, SEC, r["zustand"], self.dir, datetime(2026, 12, 18, 8, 10, tzinfo=timezone.utc), self.log.append)
        self.assertEqual(sorted(r["verzug3"]), ["113-a", "113-w"])
        self.assertAlmostEqual(r["verzug3"]["113-a"], 3 * 3600 + 7 * 60 + 35)
        # Tageswechsel: Datei für den 18.12.
        r = m.lauf(CID, SEC, r["zustand"], self.dir, datetime(2026, 12, 19, 0, 10, tzinfo=timezone.utc), self.log.append)
        with open(os.path.join(self.dir, "data", "forever_ah", "verzug", "2026-12-18.txt"), encoding="utf-8") as f:
            zeilen = f.read().splitlines()
        self.assertIn("abgedeckt_ab=04:10", zeilen[0])
        self.assertIn("Daten: Blizzard Entertainment", zeilen[0])
        # 04:10–23:59 = 20 Stunden; 113: Stände 04 und 05 -> 2, ohne 18; längster Verzug 19.12. 00:10 − 05:02:25 ist schon neuer Tag,
        # am 18.12. zuletzt 08:10 − 05:02:25 = 11'255 s
        self.assertIn("113-a;2;20;18;11255", zeilen)
        self.assertIn("112-a;1;20;19;14858", zeilen)      # 112: ein Stand 04:02:22, zuletzt 08:10 -> 4 Std. 7 Min. 38 s
        self.assertIn("Forever-AH Tag 2026-12-18 (ab 04:10 UTC): ", "\n".join(self.log))
        self.assertEqual(r["zustand"]["verzug"]["tag"], "2026-12-19")
        # 30 Tage
        self.assertEqual(m.verzug_aufraeumen(os.path.join(self.dir, "data", "forever_ah"), datetime(2027, 1, 17, tzinfo=timezone.utc)), 0)
        self.assertEqual(m.verzug_aufraeumen(os.path.join(self.dir, "data", "forever_ah"), datetime(2027, 1, 18, tzinfo=timezone.utc)), 1)

    def test_verzug_meldung_einmal(self):
        m = self.m
        fz = sys.modules["frische_bot"]
        msgs = []

        async def melden(t):
            msgs.append(t)
        saved = (fz._melden, m.state.save, m.bac.credentials, m.BASE, m._jetzt)
        fz._melden, m.state.save, m.bac.credentials, m.BASE = melden, (lambda: None), (lambda: (CID, SEC)), self.dir
        alt_state = {k: m.state.data.pop(k, None) for k in ("forever_ah", "forever_ah_teil_a", "server_waechter")}
        try:
            for t, n in ((datetime(2026, 12, 18, 4, 10, tzinfo=timezone.utc), 0), (datetime(2026, 12, 18, 7, 10, tzinfo=timezone.utc), 1),
                         (datetime(2026, 12, 18, 7, 25, tzinfo=timezone.utc), 1)):
                m._jetzt = lambda t=t: t
                asyncio.run(m.einmal())
                self.assertEqual(len([x for x in msgs if "keinen neuen Stand" in x]), n, msgs)
            self.assertIn("113-a, 113-w", msgs[-1])
            self.lm["113"] = "Fri, 18 Dec 2026 07:02:22 GMT"
            m._jetzt = lambda: datetime(2026, 12, 18, 7, 40, tzinfo=timezone.utc)
            asyncio.run(m.einmal())
            self.assertIn("wieder neue Stände", msgs[-1])
        finally:
            fz._melden, m.state.save, m.bac.credentials, m.BASE, m._jetzt = saved
            for k, v in alt_state.items():
                m.state.data.pop(k, None)
                if v is not None:
                    m.state.data[k] = v

    def test_T_FOREVER_ORDNER1(self):
        m = self.m
        job = m.ORDNER_STANDARD
        alt = os.path.join(self.dir, "data", "forever_ah")
        # 1) ohne Ziel (alter Weg): Dateien in data/forever_ah, Rechte 640
        r = m.lauf(CID, SEC, {}, self.dir, NOW, self.log.append)
        p_alt = os.path.join(alt, "2026-12-18", "20261218T040222Z-113-a.csv.gz")
        self.assertEqual(os.stat(p_alt).st_mode & 0o777, 0o640)
        # 2) mit Ziel: vorhandene Dateien übernommen (neu geschrieben, 640), alt gelöscht, Verzug bleibt in data/, neue Stände nur im Job-Ordner
        self.lm["113"] = LM2
        r = m.lauf(CID, SEC, r["zustand"], self.dir, datetime(2026, 12, 19, 0, 10, tzinfo=timezone.utc), self.log.append, ziel=job)
        self.assertEqual(r["uebernommen"], 2)
        self.assertEqual(r["ordner"], job)
        self.assertFalse(os.path.exists(p_alt))
        self.assertFalse(os.path.exists(os.path.join(alt, "2026-12-18")))
        p_neu = os.path.join(job, "2026-12-18", "20261218T040222Z-113-a.csv.gz")
        with gzip.open(p_neu, "rt", encoding="utf-8") as f:
            self.assertIn("2589;100;200;17;4", f.read())
        self.assertEqual(os.stat(p_neu).st_mode & 0o777, 0o640)
        self.assertTrue(os.path.exists(os.path.join(job, "2026-12-18", "20261218T050225Z-113-w.csv.gz")))
        self.assertTrue(os.path.exists(os.path.join(alt, "verzug", "2026-12-18.txt")))
        self.assertFalse(os.path.exists(os.path.join(job, "verzug")))
        self.assertFalse(os.path.exists(os.path.join(job, "..", "gs-forever", "forever_ah_ids")))
        # 3) keine Altersgrenze (seit 1.5.222), auch nicht im alten Ordner; liegen gebliebene .tmp im alten Ordner räumt der Lauf weg
        os.makedirs(os.path.join(alt, "2026-11-01"))
        open(os.path.join(alt, "2026-11-01", "x.csv.gz.tmp"), "w").close()
        os.utime(os.path.join(alt, "2026-11-01", "x.csv.gz.tmp"), (0, 0))
        self.assertEqual(m.aufraeumen(job, datetime(2028, 1, 18, tzinfo=timezone.utc)), 0)
        r2 = m.lauf(CID, SEC, r["zustand"], self.dir, datetime(2026, 12, 19, 0, 20, tzinfo=timezone.utc), self.log.append, ziel=job)
        self.assertEqual(r2["geloescht"], 1)
        self.assertFalse(os.path.exists(os.path.join(alt, "2026-11-01")))
        # 4) Platz-Wächter fragt den Datenträger des Job-Ordners
        gefragt = []
        m._frei = lambda pfad: (gefragt.append(pfad), m.FREI_HALT - 1)[1]
        self.lm["113"] = LM3
        r = m.lauf(CID, SEC, r["zustand"], self.dir, datetime(2026, 12, 19, 0, 30, tzinfo=timezone.utc), self.log.append, ziel=job)
        self.assertTrue(r["platz_voll"])
        self.assertEqual(r["geschrieben"], 0)
        self.assertEqual(set(gefragt), {job})

    def test_ordner_rueckfall_und_meldung(self):
        m = self.m
        self.assertEqual(m.ziel_ordner(None), (m.ORDNER_STANDARD, "ok"))
        self.assertEqual(m.ziel_ordner(os.path.join(self.dir, "fehlt")), (None, os.path.join(self.dir, "fehlt") + " fehlt"))
        gesperrt = os.path.join(self.dir, "gesperrt")
        os.makedirs(gesperrt)
        os.chmod(gesperrt, 0o500)
        try:
            if os.access(gesperrt, os.W_OK):              # als root greift chmod nicht – dann nur die anderen Fälle
                self.skipTest("läuft als root")
            self.assertEqual(m.ziel_ordner(gesperrt)[0], None)
        finally:
            os.chmod(gesperrt, 0o700)

    def test_ordner_meldung_einmal(self):
        m = self.m
        fz = sys.modules["frische_bot"]
        msgs = []

        async def melden(t):
            msgs.append(t)
        saved = (fz._melden, m.state.save, m.bac.credentials, m.BASE, m.ORDNER_STANDARD)
        fz._melden, m.state.save, m.bac.credentials, m.BASE = melden, (lambda: None), (lambda: (CID, SEC)), self.dir
        alt_state = {k: m.state.data.pop(k, None) for k in ("forever_ah", "forever_ah_teil_a", "server_waechter")}
        try:
            m.ORDNER_STANDARD = os.path.join(self.dir, "gibt-es-nicht")
            asyncio.run(m.einmal())
            asyncio.run(m.einmal())
            self.assertEqual(len(msgs), 1, msgs)
            self.assertIn("nicht nutzbar", msgs[0])
            self.assertTrue(os.path.exists(os.path.join(self.dir, "data", "forever_ah", "2026-12-18")))    # Rückfall schreibt in data/
            m.ORDNER_STANDARD = saved[4]
            asyncio.run(m.einmal())
            self.assertEqual(len(msgs), 2)
            self.assertIn("wieder in den Ordner", msgs[1])
        finally:
            fz._melden, m.state.save, m.bac.credentials, m.BASE, m.ORDNER_STANDARD = saved
            for k, v in alt_state.items():
                m.state.data.pop(k, None)
                if v is not None:
                    m.state.data[k] = v

    def test_platz_meldungen_einmal(self):
        m = self.m
        fz = sys.modules["frische_bot"]
        msgs = []

        async def melden(t):
            msgs.append(t)
        saved = (fz._melden, m.state.save, m.bac.credentials, m.BASE)
        fz._melden, m.state.save, m.bac.credentials, m.BASE = melden, (lambda: None), (lambda: (CID, SEC)), self.dir
        alt_state = {k: m.state.data.pop(k, None) for k in ("forever_ah", "forever_ah_teil_a", "server_waechter")}
        job = m.ORDNER_STANDARD
        os.makedirs(os.path.join(job, "2026-12-15"))
        with open(os.path.join(job, "2026-12-15", "20261215T000000Z-113-a.csv.gz"), "wb") as f:
            f.write(b"x" * (10 * 1024 ** 2))                                                  # 10 MB je voller Tag
        try:
            self.frei[0] = m.FREI_HALT + 100 * 1024 ** 2                                        # reicht 10 Tage -> Vorwarnung
            asyncio.run(m.einmal())
            asyncio.run(m.einmal())
            self.assertEqual(len(msgs), 1, msgs)
            self.assertIn("noch etwa 10 Tage", msgs[0])
            self.frei[0] = m.FREI_HALT - 1                                                      # Halt: 1 Meldung, keine falsche Entwarnung
            asyncio.run(m.einmal())
            self.assertEqual(len(msgs), 2, msgs)
            self.assertIn("unter 6 GB", msgs[1])
            self.assertIn("nichts gelöscht", msgs[1])
            self.frei[0] = 500 * 1024 ** 3                                                      # Platz geschaffen: beide Entwarnungen
            asyncio.run(m.einmal())
            self.assertEqual(len(msgs), 4, msgs)
            self.assertTrue(any("Platz wieder ok" in x for x in msgs[2:]))
            self.assertTrue(any("reicht wieder über 30 Tage" in x for x in msgs[2:]))
        finally:
            fz._melden, m.state.save, m.bac.credentials, m.BASE = saved
            for k, v in alt_state.items():
                m.state.data.pop(k, None)
                if v is not None:
                    m.state.data[k] = v

    def test_T_DC_WEGPREIS1_preise_der_verkauften(self):
        """weg_min / weg_median_stueck (unterer, mengengewichtet) / weg_max nur aus den in weg_q gezählten Angeboten mit Sofortkauf."""
        m = self.m
        v, j = m.IdListe(), m.IdListe()
        # Item 9: verkauft (LONG) 3×50, 1×80, 5×60; abgelaufen-möglich (MEDIUM bei 1 Std.) 2×10 zählt NICHT; ohne Sofortkauf (LONG) 4 St. ohne Preis
        for aid, q, tl, pr in ((1, 3, "LONG", 50), (2, 1, "VERY_LONG", 80), (3, 5, "LONG", 60), (4, 2, "MEDIUM", 10), (5, 4, "LONG", None)):
            v.add(aid, 9, q, tl, pr)
        v.add(6, 7, 1, "LONG", None)                                        # Item 7: nur ohne Sofortkauf verschwunden
        wp = {}
        weg, ablauf, teil = m.absatz(v.sortiert(), j.sortiert(), m.zaehlende_klassen(3603), wp)
        self.assertEqual((weg, ablauf), ({9: 13, 7: 1}, {9: 2}))
        self.assertEqual(sorted(wp[9]), [(50, 3), (60, 5), (80, 1)])
        self.assertNotIn(7, wp)
        # gewichteter unterer Median über 9 Stück: Stelle 5 -> 50,50,50,60,60 -> 60
        o = m.IdListe()
        extra = {"ids": o, "paare": {}, "ohne_sk": {}}
        ordner = os.path.join(self.dir, "ids")
        m.ids_schreiben(ordner, 113, "a", NOW - timedelta(hours=1), v.sortiert())
        ta, txt, kopf = m.teil_a_rechnen(ordner, 113, "a", NOW, {}, extra)
        self.assertEqual(ta[9][6:], (50, 60, 80))
        self.assertEqual(ta[7][2], 1)
        self.assertEqual(ta[7][6:], (None, None, None))                   # weg_q 1, aber ohne Preis -> leer
        self.assertIn("zaehlt=LONG,VERY_LONG", kopf)

    def test_altes_id_format_ein_stand_ohne_vorstand(self):
        m = self.m
        o = os.path.join(self.dir, "data", "forever_ah_ids")
        os.makedirs(o)
        import array as arr
        with gzip.open(os.path.join(o, "113-a.ids.gz"), "wb") as f:           # Format 1 (bis 1.5.222): 4 Felder, 8-Byte-Item/Menge
            f.write(b'{"v":1,"haus":"113","art":"a","snap":"20261218T040222Z","n":1,"isz":[8,8,8,1]}\n')
            for t, w in (("Q", 1), ("L", 2589), ("L", 10), ("B", 3)):
                f.write(arr.array(t, [w]).tobytes())
        self.assertEqual(m.ids_lesen(o, 113, "a"), (None, None))
        self.assertEqual(m.IdListe()._arrays()[4].itemsize, 4)
        g = m.IdListe()
        g.add(1, 9, 1, "LONG", 2 ** 40)                                       # sehr hoher Preis wird begrenzt, kein Fehler
        self.assertEqual(g.p[0], 2 ** 32 - 1)

    def test_lauf_zeiten(self):
        zs = self.m.LAUF_ZEITEN
        self.assertEqual(len(zs), 96)
        self.assertEqual({t.minute for t in zs}, {10, 25, 40, 55})
        self.assertEqual(len(self.m.forever_loop.time), 96)

    def test_speicher_waechter(self):
        m = self.m
        fz = sys.modules["frische_bot"]
        msgs, rss = [], {"VmRSS": [800 * 1024, 820 * 1024], "VmHWM": 1200 * 1024}

        async def melden(t):
            msgs.append(t)

        def rss_kb(feld):
            return rss["VmHWM"] if feld == "VmHWM" else rss["VmRSS"].pop(0)
        seen = []
        orig_lauf = m.lauf

        def lauf(*a):
            seen.append(a[6])                     # teil_a (danach folgt ziel)
            return orig_lauf(*a)
        saved = (fz._melden, m.state.save, m.bac.credentials, m.BASE, m._rss_kb, m._spitze_zuruecksetzen, m.lauf)
        fz._melden, m.state.save, m.bac.credentials, m.BASE = melden, (lambda: None), (lambda: (CID, SEC)), self.dir
        m._rss_kb, m._spitze_zuruecksetzen, m.lauf = rss_kb, (lambda: True), lauf
        alt_state = {k: m.state.data.pop(k, None) for k in ("forever_ah", "forever_ah_teil_a", "server_waechter")}
        try:
            asyncio.run(m.einmal())                                   # +400 MB -> aus + 1 Meldung
            self.assertTrue(m.state.data["forever_ah_teil_a"].get("aus_seit"))
            self.assertEqual(len(msgs), 1, msgs)
            self.assertIn("+400 MB", msgs[0])
            rss.update(VmRSS=[800 * 1024, 800 * 1024], VmHWM=810 * 1024)
            asyncio.run(m.einmal())                                   # innerhalb 24 Std.: Teil A aus, keine 2. Meldung
            self.assertEqual(seen, [True, False])
            self.assertEqual(len(msgs), 1)
            m.state.data["forever_ah_teil_a"]["aus_seit"] -= m.TEIL_A_PAUSE_S + 1
            rss.update(VmRSS=[800 * 1024, 800 * 1024], VmHWM=850 * 1024)
            asyncio.run(m.einmal())                                   # nach 24 Std. neuer Versuch, +50 MB -> wieder an, Entwarnung
            self.assertEqual(seen, [True, False, True])
            self.assertNotIn("aus_seit", m.state.data["forever_ah_teil_a"])
            self.assertEqual(len(msgs), 2)
            self.assertIn("wieder unter der Grenze", msgs[1])
        finally:
            fz._melden, m.state.save, m.bac.credentials, m.BASE, m._rss_kb, m._spitze_zuruecksetzen, m.lauf = saved
            for k, v in alt_state.items():
                m.state.data.pop(k, None)
                if v is not None:
                    m.state.data[k] = v


if __name__ == "__main__":
    unittest.main()
