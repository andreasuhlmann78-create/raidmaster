"""PREIS-DB1 Schritt 3 (zentral/preisdb.py), Stufe 1: nur Schreiben + Abgleich + Auszug. Tests nach Plan 2026-12-08-1149 Punkt 3:
Einspielen idempotent; "Zahlen gleich" schlägt bei veränderter Zeile an; Sperre mit Zeitlimit; Rückfall bei fehlender/alter/falscher DB; Abgleich nach
Ausfall; Verdichtung = tages_datei; Auszug ohne Namen; bitgleiche Lese-Ergebnisse beider Wege; Job scheitert nie an der DB. Testdaten erfunden."""
from __future__ import annotations

import fcntl
import gzip
import json
import os
import shutil
import sqlite3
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
import hist_train  # noqa: E402
import historie as hi  # noqa: E402
import maerkte  # noqa: E402
import preisdb as pdb  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte as vm  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402

T0 = 1796688000                    # 2026-12-08 00:00:00 UTC (Tagesbeginn)
H = 3600
PVP_A = maerkte.FEST[0]


def items(stunde: int, n: int = 4, extra: int = 0) -> dict:
    """{id: (median, minBuyout, menge, med7, med30, tief30, hoch30, absatz_x10)} wie fremd.parse_table (erfunden)."""
    return {i: (100 + i + stunde, 90 + i + stunde + extra, 5 + i, 95, 99, 80, 120, None if i == 2 else 3 * i) for i in range(1, n + 1)}


def punkt(t: str, mn, q=4, **k) -> dict:
    d = {"t": t, "min": mn, "p25": mn, "median": mn, "p75": mn, "quantity": q, "auctions": 2}
    d.update(k)
    return d


def gz(obj) -> bytes:
    return gzip.compress(json.dumps(obj, sort_keys=True).encode(), mtime=0)


class Basis(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.tmp = tempfile.mkdtemp()
        self.db = os.path.join(self.tmp, "preise.sqlite")
        self.env = {"PREISDB": self.db}
        self.uhr = [float(T0 + 20 * H)]
        self.logs: list[str] = []
        self.verlauf_dateien: dict[str, bytes] = {}
        self.vm_dateien: dict[str, bytes] = {}
        self.zweig("main", {"stand.json": b"{}"})                                    # wie GitHub: ohne main antwortet das Repo mit 409

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp)

    def zweig(self, name, dateien: dict):
        tree = self.api.make_tree({p: self.api.blob(b) for p, b in dateien.items()})
        self.gh.refs[name] = self.api.commit("x", tree)

    def stunde(self, t: int, markt: str = fremd.MARKT, **k):
        """Stand t im passenden Zweig ablegen (wie verlauf.py bzw. verlauf_maerkte.py), Index mitführen."""
        if markt == fremd.MARKT:
            self.verlauf_dateien[verlauf.pfad(t)] = verlauf.stunden_datei(t, items((t - T0) // H, **k), "zentral")
            st = sorted(int(p) for p in json.loads(self.verlauf_dateien.get(verlauf.INDEX, b'{"s":[]}')).get("s", []))
            st = sorted(set(st) | {t})
            self.verlauf_dateien[verlauf.INDEX] = json.dumps({"s": st, "staende": [[x, "zentral", 0, 4] for x in st]}).encode()
            self.zweig(verlauf.BRANCH, self.verlauf_dateien)
        else:
            self.vm_dateien[vm.pfad(markt, t)] = verlauf.stunden_datei(t, items((t - T0) // H, **k), vm.VON + markt)
            alt = json.loads(self.vm_dateien.get(vm.index_pfad(markt), b'{"staende":[]}'))
            st = sorted({s[0] for s in alt["staende"]} | {t})
            self.vm_dateien[vm.index_pfad(markt)] = json.dumps({"markt": markt, "staende": [[x, 4, 0] for x in st]}).encode()
            self.zweig(vm.ZWEIG, self.vm_dateien)

    def lauf(self, **k):
        k.setdefault("clock", lambda: self.uhr[0])
        return pdb.nach_lauf(self.api, self.env, log=self.logs.append, **k)

    def con(self):
        return sqlite3.connect(self.db)


class Einspielen(Basis):
    def test_idempotent_und_zahlen(self):
        for h in range(3):
            self.stunde(T0 + h * H + 600)
            self.stunde(T0 + h * H + 900, PVP_A)
        self.assertEqual(self.lauf(), "ok")
        c = self.con()
        n1 = c.execute("SELECT COUNT(*) FROM stunde").fetchone()[0]
        self.assertEqual(n1, 24)                                                    # 2 Märkte × 3 Stände × 4 Items
        self.assertEqual(c.execute("SELECT COUNT(*) FROM eingespielt").fetchone()[0], 6)
        self.assertEqual(self.lauf(), "ok")                                         # zweiter Lauf: nichts neu
        self.assertIn("Preis-DB: 0 Dateien neu (0 Zeilen)", self.logs[-1])
        self.assertEqual(c.execute("SELECT COUNT(*) FROM stunde").fetchone()[0], n1)
        self.assertEqual(c.execute("SELECT COUNT(*) FROM eingespielt").fetchone()[0], 6)

    def test_maerkte_nie_gemischt_und_feste_nummern(self):
        self.stunde(T0 + 600)
        self.stunde(T0 + 900, PVP_A)
        self.lauf()
        c = self.con()
        self.assertEqual(c.execute("SELECT id, kennung FROM markt ORDER BY id LIMIT 2").fetchall(), [(1, fremd.MARKT), (2, PVP_A)])
        self.assertEqual(c.execute("SELECT DISTINCT t FROM stunde WHERE markt=1").fetchall(), [(T0 + 600,)])
        self.assertEqual(c.execute("SELECT DISTINCT t FROM stunde WHERE markt=2").fetchall(), [(T0 + 900,)])
        # Datei eines anderen Markts im Ordner von PVP_A -> verworfen (Kopf-Kennung), bleibt offen
        self.vm_dateien[vm.pfad(PVP_A, T0 + H)] = verlauf.stunden_datei(T0 + H, items(1), vm.VON + maerkte.FEST[1])
        self.zweig(vm.ZWEIG, self.vm_dateien)
        self.assertEqual(self.lauf(), "offen")
        self.assertIn("anderen Markt", "\n".join(self.logs))
        self.assertFalse(c.execute("SELECT 1 FROM stunde WHERE t=?", (T0 + H,)).fetchone())

    def test_zahlen_gleich_schlaegt_an_rollback(self):
        self.stunde(T0 + 600)
        pdb.oeffnen(self.db).close()
        c = self.con()                                                              # Nachbau: die DB verändert beim Einfügen eine Zeile
        c.execute("CREATE TRIGGER falsch AFTER INSERT ON stunde WHEN NEW.item = 3 BEGIN UPDATE stunde SET mb = mb + 1 "
                  "WHERE markt = NEW.markt AND t = NEW.t AND item = 3; END")
        c.commit()
        self.assertEqual(self.lauf(), "offen")
        self.assertIn("Zahlen ungleich", "\n".join(self.logs))
        self.assertEqual(c.execute("SELECT COUNT(*) FROM stunde").fetchone()[0], 0)    # Rollback: nichts halb übernommen
        self.assertEqual(c.execute("SELECT COUNT(*) FROM eingespielt").fetchone()[0], 0)
        c.execute("DROP TRIGGER falsch")
        c.commit()
        self.assertEqual(self.lauf(), "ok")                                         # Datei blieb offen -> jetzt übernommen
        self.assertEqual(c.execute("SELECT COUNT(*) FROM stunde").fetchone()[0], 4)

    def test_abgleich_nach_ausfall(self):
        self.stunde(T0 + 600)
        self.assertEqual(pdb.nach_lauf(self.api, {}, log=self.logs.append), "aus")   # ohne Variable: nichts (Lauf bei GitHub)
        self.assertFalse(os.path.exists(self.db))
        self.stunde(T0 + H + 600)
        self.stunde(T0 + 2 * H + 600)
        self.assertEqual(self.lauf(), "ok")
        self.assertEqual(self.con().execute("SELECT COUNT(DISTINCT t) FROM stunde").fetchone()[0], 3)

    def test_gleicher_stand_neu_geschrieben_ersetzt(self):
        self.stunde(T0 + 600)
        self.lauf()
        self.stunde(T0 + 600, extra=7)                                              # anderer Inhalt, gleicher Stand -> anderer sha
        self.lauf()
        c = self.con()
        self.assertEqual(c.execute("SELECT COUNT(*) FROM stunde").fetchone()[0], 4)
        self.assertEqual(c.execute("SELECT mb FROM stunde WHERE item=1").fetchone()[0], 91 + 7)

    def test_schema_falsch_fehler_job_laeuft(self):
        pdb.oeffnen(self.db).close()
        c = self.con()
        c.execute("UPDATE schema SET version = 99")
        c.commit()
        self.stunde(T0 + 600)
        self.assertEqual(self.lauf(), "fehler")
        self.assertIn("Schema-Version 99", "\n".join(self.logs))

    def test_ordner_fehlt_fehler_job_laeuft(self):
        self.env = {"PREISDB": os.path.join(self.tmp, "gibtsnicht", "preise.sqlite")}
        self.stunde(T0 + 600)
        self.assertEqual(self.lauf(), "fehler")


class Sperren(Basis):
    def test_belegt_zeitlimit(self):
        pfad = os.path.join(self.tmp, "schreiben.lock")
        fd = os.open(pfad, os.O_RDWR | os.O_CREAT)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            uhr = [0.0]
            schlafen = []
            sp = pdb.Sperre(self.db, zeitlimit=5, clock=lambda: uhr[0], sleep=lambda s: (schlafen.append(s), uhr.__setitem__(0, uhr[0] + s)))
            with self.assertRaises(pdb.SperreBelegt):
                sp.__enter__()
            self.assertEqual(len(schlafen), int(5 / pdb.SPERRE_TAKT))               # bis zum Zeitlimit gewartet, nicht länger
            self.stunde(T0 + 600)
            self.assertEqual(self.lauf(sperre_s=0), "sperre")
            self.assertFalse(os.path.exists(self.db))                                # nichts geschrieben
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)
        self.assertEqual(self.lauf(sperre_s=0), "ok")                                # Sperre frei -> geht

    def test_sperre_wird_freigegeben(self):
        with pdb.Sperre(self.db, 1):
            pass
        with pdb.Sperre(self.db, 0):
            pass


class Budget(Basis):
    """PRÜFUNG 19.12. 09:50 P1 (Sperre länger als der Job) und P2 (kein Rückstau-Deckel)."""

    def rueckstau(self, n: int):
        for i in range(n):
            t = T0 - n * H + i * H + 600
            self.verlauf_dateien[verlauf.pfad(t)] = verlauf.stunden_datei(t, items(i % 24), "zentral")
        st = sorted(T0 - n * H + i * H + 600 for i in range(n))
        self.verlauf_dateien[verlauf.INDEX] = json.dumps({"staende": [[x, "zentral", 0, 4] for x in st]}).encode()
        self.zweig(verlauf.BRANCH, self.verlauf_dateien)
        return st

    def test_stundenjob_nimmt_nur_das_budget_neueste_zuerst(self):
        st = self.rueckstau(500)
        self.assertEqual(self.lauf(kennungen=(fremd.MARKT,), quellen=("stunde",)), "ok")
        c = self.con()
        drin = [t for (t,) in c.execute("SELECT DISTINCT t FROM stunde ORDER BY t")]
        self.assertEqual(drin, st[-pdb.BUDGET["stunde"][2]:])                        # nur die neuesten 6 – die DB bleibt frisch
        self.assertIn(f"{500 - 6} fürs nächste Mal (Budget stunde)", self.logs[-1])
        art, con = pdb.quelle_waehlen(self.api, self.env, fremd.MARKT, self.logs.append)
        self.assertEqual(art, "db")                                                  # neuester Stand = Zweig
        con.close()
        self.assertEqual(self.lauf(aufrufer="training", kennungen=(fremd.MARKT,), quellen=("stunde",)), "ok")   # Training holt den Rest
        self.assertEqual(c.execute("SELECT COUNT(DISTINCT t) FROM stunde").fetchone()[0], 500)

    def test_zeitbudget(self):
        self.rueckstau(40)
        uhr = [0.0]

        def u():                                                                     # jede Abfrage der Uhr = 3 s Arbeit
            uhr[0] += 3
            return uhr[0]
        self.lauf(kennungen=(fremd.MARKT,), quellen=("stunde",), aufrufer="historie", uhr=u)
        n = self.con().execute("SELECT COUNT(DISTINCT t) FROM stunde").fetchone()[0]
        self.assertGreater(n, 0)
        self.assertLess(n, 30)                                                       # Zeit (45 s) vor der Menge (30) erreicht
        self.assertIn(f"{40 - n} fürs nächste Mal (Budget historie)", self.logs[-1])   # nichts verloren, nichts doppelt

    def test_stundenjob_wartet_nie_auf_die_sperre(self):
        fd = os.open(os.path.join(self.tmp, "schreiben.lock"), os.O_RDWR | os.O_CREAT)
        fcntl.flock(fd, fcntl.LOCK_EX)                                               # Training hält die Sperre
        try:
            self.stunde(T0 + 600)
            schlafen = []
            uhr = [0.0]

            def sl(s):
                schlafen.append(s)
                uhr[0] += s
            self.assertEqual(self.lauf(sleep=sl, uhr=lambda: uhr[0]), "sperre")
            self.assertEqual(schlafen, [])                                           # Stundenjob: sofort weiter, nächster Lauf holt nach
            self.assertEqual(self.lauf(sleep=sl, uhr=lambda: uhr[0], aufrufer="historie"), "sperre")
            self.assertEqual(sum(schlafen), pdb.BUDGET["historie"][0])               # Geschichte: höchstens 15 s
            for name, (warten, arbeit, _n) in pdb.BUDGET.items():
                frei = {"stunde": 5 * 60 - 120, "historie": 25 * 60 - 22 * 60 - 60, "training": 10 * 60 - 360}[name]   # Job-Zeit minus eigene Arbeit
                self.assertLess(warten + arbeit, frei, name)
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)


class Verdichtung(Basis):
    def tag_bauen(self, markt=fremd.MARKT, aendern=False):
        tag = time.strftime("%Y-%m-%d", time.gmtime(T0))
        if markt == fremd.MARKT:
            pf = sorted(p for p in self.verlauf_dateien if p.startswith(verlauf.STUNDEN + tag))
            stunden = [verlauf.lies_stunde(self.verlauf_dateien[p]) for p in pf]
        else:
            pf = sorted(p for p in self.vm_dateien if p.startswith(f"{markt}/stunden/{tag}"))
            stunden = [vm.lies(self.vm_dateien[p], markt) for p in pf]
        data = verlauf.tages_datei(tag, stunden)
        if aendern:
            data = gzip.compress(gzip.decompress(data).replace(b"\n1:", b"\n1:1"), mtime=0)
        if markt == fremd.MARKT:
            for p in pf:
                del self.verlauf_dateien[p]
            self.verlauf_dateien[verlauf.TAGE + tag + ".csv.gz"] = data
            self.zweig(verlauf.BRANCH, self.verlauf_dateien)
        else:
            for p in pf:
                del self.vm_dateien[p]
            self.vm_dateien[vm.tag_pfad(markt, tag)] = data
            self.zweig(vm.ZWEIG, self.vm_dateien)
        return tag

    def test_verdichtung_gleich_tages_datei(self):
        for h in range(5):
            self.stunde(T0 + h * H + 600)
            self.stunde(T0 + h * H + 600, PVP_A)
        self.lauf()
        tag = self.tag_bauen()
        self.tag_bauen(PVP_A)
        self.assertEqual(self.lauf(), "ok")
        c = self.con()
        self.assertEqual(c.execute("SELECT COUNT(*) FROM stunde").fetchone()[0], 0)           # Stunden des Tages gelöscht (wie im Zweig)
        self.assertEqual(c.execute("SELECT COUNT(*), MAX(staende) FROM tag WHERE markt=1").fetchone(), (4, 5))
        self.assertEqual(pdb.tage_db(c, fremd.MARKT, tag, tag), pdb.tage_zweig(self.api, fremd.MARKT, tag, tag))
        self.assertNotIn("nur Tageswerte", "\n".join(self.logs))

    def test_verdichtung_abweichend_bleibt_offen(self):
        for h in range(3):
            self.stunde(T0 + h * H + 600)
        self.lauf()
        self.tag_bauen(aendern=True)
        self.assertEqual(self.lauf(), "offen")
        self.assertIn("Tageswerte aus der DB ≠ Tagesdatei", "\n".join(self.logs))
        self.assertEqual(self.con().execute("SELECT COUNT(*) FROM stunde").fetchone()[0], 12)  # Stunden bleiben

    def test_db_unvollstaendig_nur_tageswerte(self):
        self.stunde(T0 + 600)
        self.lauf()                                                                 # DB hat nur den ersten Stand
        self.stunde(T0 + H + 600)
        self.stunde(T0 + 2 * H + 600)
        self.tag_bauen()
        self.assertEqual(self.lauf(), "ok")
        self.assertIn("DB hat 1 von 3 Ständen – nur Tageswerte übernommen", "\n".join(self.logs))
        self.assertEqual(self.con().execute("SELECT COUNT(*) FROM stunde").fetchone()[0], 0)


class Geschichte(Basis):
    def hist(self, dateien, markt=fremd.MARKT):
        self.zweig(hi.zweig_fuer(markt), {p: gz(v) for p, v in dateien.items()})

    def test_bitgleich_mit_dem_zweig_und_training(self):
        a = {"7d": {"series": [punkt("2026-12-01T10:00:00Z", 50), punkt("2026-12-01T11:00:00Z", 0), punkt("kaputt", 7),
                               punkt("2026-12-01T12:00:00Z", 52.5, q=None)]},
             "30d": {"series": [punkt("2026-11-20", 49), punkt("2026-11-21T00:00:00Z", 51)]}}
        b = {"7d": {"series": [punkt("2026-12-01T10:00:00Z", 60), punkt("2026-12-01T13:00:00Z", 61)]}}
        n1 = {"7d": {"series": [punkt("2026-12-01T10:00:00Z", 55), punkt("2026-12-01T14:00:00Z", 56)]}}
        mix = {"1005": {"7d": {"series": [punkt("2026-12-01T15:00:00Z", 70)]}}}
        self.hist({"h/0001.json.gz": {"1001": a, "1002": b}, "h/neu/1796600000-001-0001.json.gz": {"1001": n1}, "h/neu/1796500000-1.json.gz": mix})
        self.assertEqual(self.lauf(quellen=("hist",)), "ok")
        c = self.con()
        z = pdb.reihe7_zweig(self.api, fremd.MARKT)
        self.assertEqual(pdb.reihe7_db(c, fremd.MARKT), z)
        self.assertEqual(z[1001][0][1], 55)                                          # neu-Datei gewinnt bei gleichem t
        self.assertEqual(sorted(z), [1001, 1002, 1005])
        _f, info = hist_train.lies_historie(self.api, log=self.logs.append, min_werte=1)   # gleiche Punkte wie das Training heute
        self.assertEqual({k: v for k, v in info["preise_je_item"].items() if v}, {k: len(v) for k, v in z.items()})
        self.assertEqual(c.execute("SELECT tag, min FROM hist30 WHERE item=1001 ORDER BY tag").fetchall(), [("2026-11-20", 49), ("2026-11-21", 51)])
        self.assertEqual(c.execute("SELECT min FROM hist7 WHERE item=1001 AND t=?", (pdb.zeit7("2026-12-01T12:00:00Z"),)).fetchone()[0], 52.5)

    def test_block_neu_eingespielt_neuere_neu_datei_gewinnt_weiter(self):
        t5 = "2026-12-01T05:00:00Z"
        b1 = {"1001": {"7d": {"series": [punkt(t5, 10)]}}}
        n1 = {"1001": {"7d": {"series": [punkt(t5, 20)]}}}
        n2 = {"1001": {"7d": {"series": [punkt(t5, 30)]}}}
        p1, p2 = "h/neu/1796600000-001-0001.json.gz", "h/neu/1796603600-001-0001.json.gz"
        self.hist({"h/0001.json.gz": b1, p1: n1})
        self.lauf(quellen=("hist",))
        self.hist({"h/0001.json.gz": b1, p1: n1, p2: n2})
        self.lauf(quellen=("hist",))
        b2 = {"1001": {"7d": hi.vereine(b1["1001"]["7d"], n1["1001"]["7d"])}}       # Lauf führt n1 in den Block (n2 noch nicht)
        self.hist({"h/0001.json.gz": b2, p2: n2})
        self.assertEqual(self.lauf(quellen=("hist",)), "ok")
        c = self.con()
        self.assertEqual(pdb.reihe7_zweig(self.api, fremd.MARKT)[1001], [(pdb.zeit7(t5), 30, 4)])
        self.assertEqual(pdb.reihe7_db(c, fremd.MARKT)[1001], [(pdb.zeit7(t5), 30, 4)])
        self.assertIn("1 wieder angewendet", self.logs[-1])

    def test_zahlen_gleich_geschichte_rollback(self):
        pdb.oeffnen(self.db).close()
        c = self.con()
        c.execute("CREATE TRIGGER falsch AFTER INSERT ON hist30 BEGIN UPDATE hist30 SET menge = 99 WHERE markt = NEW.markt AND item = NEW.item "
                  "AND tag = NEW.tag; END")
        c.commit()
        self.hist({"h/0001.json.gz": {"1001": {"7d": {"series": [punkt("2026-12-01T05:00:00Z", 1)]}, "30d": {"series": [punkt("2026-11-01", 2)]}}}})
        self.assertEqual(self.lauf(quellen=("hist",)), "offen")
        self.assertEqual(c.execute("SELECT (SELECT COUNT(*) FROM hist7) + (SELECT COUNT(*) FROM hist30) + (SELECT COUNT(*) FROM eingespielt)").fetchone(),
                         (0,))

    def test_zwei_rohe_zeiten_gleicher_schluessel_abweichung(self):
        self.hist({"h/0001.json.gz": {"1001": {"7d": {"series": [punkt("2026-12-01T05:00:00Z", 1), punkt("2026-12-01T05:00:00+00:00", 2)]}}}})
        self.assertEqual(self.lauf(quellen=("hist",)), "offen")
        self.assertIn("zwei Zeiten mit demselben Schlüssel", "\n".join(self.logs))

    def test_geschichte_je_markt_eigene_nummer(self):
        self.hist({"h/0001.json.gz": {"1001": {"7d": {"series": [punkt("2026-12-01T05:00:00Z", 1)]}}}}, markt=PVP_A)
        self.lauf(kennungen=(PVP_A,), quellen=("hist",))
        c = self.con()
        self.assertEqual(c.execute("SELECT DISTINCT markt FROM hist7").fetchall(), [(2,)])
        self.assertEqual(pdb.reihe7_db(c, fremd.MARKT), {})


class Lesen(Basis):
    def test_stunden_bitgleich(self):
        for h in range(4):
            self.stunde(T0 + h * H + 600)
            self.stunde(T0 + h * H + 600, PVP_A)
        self.lauf()
        c = self.con()
        for m in (fremd.MARKT, PVP_A):
            z = pdb.stunden_zweig(self.api, m, T0 + H, T0 + 3 * H + 600)
            self.assertEqual(len(z), 3)
            self.assertEqual(pdb.stunden_db(c, m, T0 + H, T0 + 3 * H + 600), z)
        self.assertEqual(z[0][1][2][3], None)                                         # leere Werte bleiben leer (nicht 0)

    def test_quelle_waehlen_rueckfall(self):
        self.stunde(T0 + 600)
        self.assertEqual(pdb.quelle_waehlen(self.api, {}, fremd.MARKT, self.logs.append), ("zweig", None))
        self.assertEqual(pdb.quelle_waehlen(self.api, self.env, fremd.MARKT, self.logs.append)[0], "zweig")   # Datei fehlt
        self.lauf()
        art, con = pdb.quelle_waehlen(self.api, self.env, fremd.MARKT, self.logs.append)
        self.assertEqual(art, "db")
        con.close()
        self.stunde(T0 + H + 600)                                                     # Zweig neuer als die DB
        self.assertEqual(pdb.quelle_waehlen(self.api, self.env, fremd.MARKT, self.logs.append)[0], "zweig")
        self.assertIn("DB nicht frisch", self.logs[-1])
        self.lauf()
        c = self.con()
        c.execute("UPDATE schema SET version = 2")
        c.commit()
        self.assertEqual(pdb.quelle_waehlen(self.api, self.env, fremd.MARKT, self.logs.append)[0], "zweig")
        self.assertIn("Schema passt nicht", self.logs[-1])
        with open(self.db, "wb") as f:
            f.write(b"kein sqlite" * 100)
        self.assertEqual(pdb.quelle_waehlen(self.api, self.env, fremd.MARKT, self.logs.append)[0], "zweig")
        self.assertIn("DB unlesbar", self.logs[-1])


class Auszug(Basis):
    def test_auszug_nur_zahlen_einmal_je_tag(self):
        for h in range(3):
            self.stunde(T0 + h * H + 600)
        self.zweig(hi.zweig_fuer(fremd.MARKT), {"h/0001.json.gz": gz({"1001": {"7d": {"series": [punkt("2026-12-01T05:00:00Z", 3)]},
                                                                                  "30d": {"series": [punkt("2026-11-01", 4)]}}})})
        self.zweig("main", {"stand.json": json.dumps({"Rechnername-X": {"dateien": {"forever/Charname/AHSentinel.lua.gz": {}}}}).encode()})
        self.lauf(auszug_erlaubt=True)
        c1 = self.gh.refs[pdb.AUSZUG_ZWEIG]
        self.assertFalse(self.gh.commits[c1].get("parents"))                          # Commit ohne Vorgänger
        doc = json.loads(self.gh.blobs[self.gh.trees[self.gh.commits[c1]["tree"]]["auszug.json"]])
        text = json.dumps(doc)
        for wort in ("Rechnername", "Charname", "gsrunner", self.tmp):
            self.assertNotIn(wort, text)
        self.assertEqual(doc["integrity"], "ok")
        self.assertEqual(doc["tabellen"][fremd.MARKT]["2026-12-08"]["stunde"], {"zeilen": 12, "summe_mb": sum(sum(v[1] for v in items(h).values())
                                                                                                               for h in range(3)),
                                                                              "summe_menge": 3 * (6 + 7 + 8 + 9), "staende": 3})
        tabs = [p["tabelle"] for p in doc["stichproben"]]
        self.assertEqual(set(tabs), {"stunde", "hist7", "hist30"})                    # keine Tagesdatei -> die übrigen füllen auf
        self.assertEqual((tabs.count("hist7"), tabs.count("hist30"), len(tabs)), (1, 1, 14))   # 12 Stunden-Zeilen + 1 + 1 (weniger Zeilen als 100)
        for p in doc["stichproben"]:                                                  # jede Probe mit nachprüfbarer Quelle
            self.assertEqual(self.gh.trees[self.gh.commits[self.gh.refs[p["zweig"]]]["tree"]].get(p["pfad"]), p["sha"])
        self.uhr[0] += 600
        self.stunde(T0 + 3 * H + 600)
        self.lauf(auszug_erlaubt=True)
        self.assertEqual(self.gh.refs[pdb.AUSZUG_ZWEIG], c1)                          # derselbe Tag: kein zweiter Auszug
        self.uhr[0] += 86400
        self.lauf(auszug_erlaubt=True)
        self.assertNotEqual(self.gh.refs[pdb.AUSZUG_ZWEIG], c1)                       # nächster UTC-Tag: neuer Auszug

    def test_immer_100_stichproben_verteilt(self):
        c = pdb.oeffnen(self.db)
        pdb.markt_id(c, fremd.MARKT)
        c.execute("INSERT INTO eingespielt(quelle, markt, pfad, sha, zweig, stand) VALUES ('stunde', 1, 'p', 's', 'z', ?)", (T0,))
        c.executemany("INSERT INTO stunde(markt, t, item, mb, menge) VALUES (1, ?, ?, 5, 1)", [(T0, i) for i in range(200)])
        c.executemany("INSERT INTO tag(markt, tag, item, mb_median, menge_letzt) VALUES (1, '2026-11-01', ?, 5, 1)", [(i,) for i in range(200)])
        c.executemany("INSERT INTO hist7(markt, item, t, min, menge, datei) VALUES (1, ?, ?, 5, 1, 1)", [(i, T0) for i in range(200)])
        c.executemany("INSERT INTO hist30(markt, item, tag, min, menge, datei) VALUES (1, ?, '2026-11-01', 5, 1, 1)", [(i,) for i in range(5)])
        tabs = [p["tabelle"] for p in pdb.auszug(c, self.db)["stichproben"]]
        self.assertEqual([tabs.count(n) for n in ("stunde", "tag", "hist7", "hist30")], [45, 25, 25, 5])
        c.close()

    def test_status_datei_nur_zahlen(self):
        self.stunde(T0 + 600)
        ziel = os.path.join(self.tmp, "status.txt")
        self.env["PREISDB_STATUS"] = ziel
        self.lauf()
        self.assertIn("integrity=-", open(ziel, encoding="ascii").read().split("\n"))   # Stunden-Job: noch kein Auszug -> unbekannt
        self.lauf(auszug_erlaubt=True)
        zeilen = open(ziel, encoding="ascii").read().split("\n")
        self.assertIn("integrity=ok", zeilen)
        self.assertIn("zeilen_stunde_1=4", zeilen)
        groesse = int(next(z for z in zeilen if z.startswith("groesse_bytes=")).split("=")[1])
        self.assertGreater(groesse, 0)                                               # DB + WAL im Moment des Schreibens (beim Schliessen eingeführt)
        self.assertTrue(all(z == "" or z.split("=")[1].replace("-", "").isalnum() for z in zeilen))

    def test_vacuum_nur_nachts_ausser_sicherung(self):
        pdb.oeffnen(self.db).close()
        c = pdb.oeffnen(self.db)
        c.execute("CREATE TABLE gross(x)")
        c.executemany("INSERT INTO gross VALUES (?)", [("x" * 500,)] * 4000)
        c.execute("DROP TABLE gross")
        um = lambda h, m: calendar_ts(h, m)  # noqa: E731
        self.assertFalse(pdb.vacuum_bei_bedarf(c, self.db, lambda: um(2, 10), self.logs.append))
        self.assertFalse(pdb.vacuum_bei_bedarf(c, self.db, lambda: um(3, 41), self.logs.append))
        self.assertTrue(pdb.vacuum_bei_bedarf(c, self.db, lambda: um(3, 10), self.logs.append))
        self.assertFalse(pdb.vacuum_bei_bedarf(c, self.db, lambda: um(3, 20), self.logs.append))   # kein Bedarf mehr
        c.close()


def calendar_ts(h, m):
    return T0 + h * H + m * 60


class ImJob(Basis):
    def get(self, url, headers):
        from test_maerkte import tabelle
        k = url.rsplit("/", 1)[1]
        return 200, {"ETag": f'"{k}"'}, tabelle(k, T0 + 20 * H - 600, n=4 if k == fremd.MARKT else 3)

    def run_zentral(self, env):
        import zentral
        self.zweig("main", {"stand.json": b"{}"})
        info: dict = {}
        r = zentral.run(env=dict({"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": TOKEN}, **env), get=self.get, sleep=lambda s: None,
                        clock=lambda: float(T0 + 20 * H), log=self.logs.append, info=info)
        return r, info

    def test_zentral_schreibt_nach_den_commits(self):
        r, info = self.run_zentral(self.env)
        self.assertEqual((r, info["preisdb"]), ("ok", "ok"))
        self.assertNotIn(pdb.AUSZUG_ZWEIG, self.gh.refs)                             # kein Auszug im Stunden-Job (Speicher)
        c = self.con()
        self.assertEqual(c.execute("SELECT markt, COUNT(*) FROM stunde GROUP BY markt ORDER BY markt").fetchall()[0], (1, 4))
        self.assertEqual({k for (k,) in c.execute("SELECT m.kennung FROM stunde s JOIN markt m ON m.id = s.markt")},
                         {fremd.MARKT} | set(maerkte.FEST))

    def test_zentral_ohne_variable_unveraendert(self):
        r, info = self.run_zentral({})
        self.assertEqual((r, info["preisdb"]), ("ok", "aus"))
        self.assertFalse(any(z.startswith("Preis-DB") for z in self.logs))

    def test_db_kaputt_job_ok(self):
        with open(self.db, "wb") as f:
            f.write(b"kein sqlite" * 100)
        r, info = self.run_zentral(self.env)
        self.assertEqual((r, info["preisdb"]), ("ok", "fehler"))
        self.assertIn("gehirn", info)


if __name__ == "__main__":
    unittest.main()
