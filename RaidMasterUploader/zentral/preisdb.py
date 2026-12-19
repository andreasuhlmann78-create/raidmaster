"""PREIS-DB1 Schritt 3 (Plan berichte/RaidMaster/2026-12-08-1149, angenommen Supervisor 08.12. 12:20; Discord-Teil 2026-12-08-0018): eigene
Preis-Datenbank (SQLite) auf dem Bot-Server. STUFE 1: nur Schreiben + Abgleich + Auszug – niemand liest daraus (Lesen erst nach Schatten-Woche
UND Bericht, Auflage 1). Nutzung geklärt.

Grundsätze (Plan):
  * GitHub bleibt die QUELLE: die Jobs schreiben wie bisher zuerst in die Zweige; erst danach spielt nach_lauf() neue Dateien ein. Scheitert die DB,
    scheitert der Job NICHT (eine Protokollzeile). Ohne Variable PREISDB (z. B. Lauf bei GitHub) geschieht nichts.
  * Jede Tabelle hat genau EINE Quelle, jede Zeile trägt ihre Markt-Nummer – Quellen und Märkte werden nie gemischt:
      stunde  <- Stundendateien  (Zweig "verlauf" für unseren Markt, "verlauf-maerkte" <kennung>/stunden/ für maerkte.FEST)
      tag     <- Tageswerte      ("verlauf-tage/", <kennung>/tage/) – verdichtet wie der Zweig (30 Tage Stundenwerte, dann Tageswerte; E1)
      hist7   <- Preisgeschichte 7d  (Zweige "historie", "historie-<kennung>": Blöcke h/NNNN.json.gz + h/neu/…)
      hist30  <- Preisgeschichte 30d (dieselben Dateien, range 30d)
  * Abgleich je Datei: einspielen, dann "Zahlen gleich" (Zeilen, Summe mb/min, Summe Menge, Prüfsumme der sortierten Zeilen aus der DB = aus der
    Datei); erst dann Buchung in "eingespielt". Abweichung -> Rollback, Meldung, Datei bleibt offen (nächster Abgleich versucht es wieder).
  * Verdichtung: kommt eine Tagesdatei, wird – wenn die DB alle Stände dieses Tages hat – verlauf.tages_datei aus den DB-Stunden gebildet und muss
    BYTEGLEICH der Datei im Zweig sein; danach werden die Stunden des Tages gelöscht (wie im Zweig). Fehlen der DB Stände: nur Tageswerte (gemeldet).
  * Geschichte: gleicher Zeitpunkt -> die neuere Antwort gewinnt (wie historie.vereine). Wird ein Block neu eingespielt, werden die neu-Dateien seines
    Blocks (und ältere gemischte) danach erneut angewendet – sonst überschriebe ein älterer Blockinhalt einen schon eingespielten neueren Punkt.
  * Sperre: Datei-Sperre schreiben.lock (fcntl.flock, Zeitlimit SPERRE_S) + BEGIN IMMEDIATE + busy_timeout. Lesen sperrt nie (WAL).
  * Auszug (Prüfbarkeit, Plan f): einmal je UTC-Tag (im ersten Training nach 00:00 UTC, nicht im Stunden-Job) in den privaten Daten-Repo, Zweig "preisdb-auszug", ein Commit ohne Vorgänger: Zahlen je
    Markt × Tag × Tabelle, Prüfsumme je Tag, 100 Stichproben mit Quelle (Zweig, Pfad, sha), integrity_check, Grösse. Nur Kennungen und Zahlen.
  * Lese-Schicht (für Stufe 2/3, hier nur gebaut und getestet): stunden(), tage(), reihe7() – Weg "zweig" (wie heute) und Weg "db" liefern dieselbe
    Form; quelle_waehlen() nimmt die DB nur, wenn PREISDB gesetzt, Datei lesbar, Schema passt UND der neueste Stand = der im Zweig; sonst Zweig.
Ausgabe ins Protokoll: nur Kennungen, Zeiten, Zahlen.
"""
from __future__ import annotations

import calendar
import errno
import fcntl
import gzip
import hashlib
import json
import os
import sqlite3
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import fremd  # noqa: E402
import historie as hi  # noqa: E402
import maerkte  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte as vm  # noqa: E402

SCHEMA_VERSION = 1
SPERRE_S = 600                     # Datei-Sperre: höchstens 10 Min. warten (Discord c), dann Abbruch mit Meldung – Obergrenze, je Aufrufer kürzer (BUDGET)
# PRÜFUNG 19.12. 09:50 P1/P2: Warten und Arbeit je Aufrufer UNTER dessen Job-Zeit (timeout-minutes: ahledger 5, historie 25 bei Lauf ≤ 22 Min., training 10).
# (Sperre warten s, Arbeit s, höchstens neue Dateien je Markt). Rest holt der nächste Lauf bzw. das Training. Der Stundenjob wartet nie.
BUDGET = {"stunde": (0, 20, 6), "historie": (15, 45, 30), "training": (30, 120, None)}
SPERRE_TAKT = 0.5
BUSY_MS = 30000
CACHE_KB = 64 * 1024               # cache_size 64 MB (Discord), kein mmap
AUSZUG_ZWEIG = "preisdb-auszug"
STICHPROBEN = 100
QUELLEN = ("stunde", "tag", "hist")
VACUUM_STUNDE = 3                  # nur 03:00–03:59 UTC, nicht 03:35–03:50 (Sicherung 03:41)
VACUUM_ANTEIL = 0.2                # nur bei Bedarf: freie Seiten > 20 % der Datei
STUNDE_FELDER = ("mb", "median", "menge", "absatz10", "med7", "med30", "tief30", "hoch30")
TAG_FELDER = ("mb_median", "mb_min", "mb_max", "med_median", "med_q25", "med_q75", "menge_letzt", "absatzx10_mittel", "n")
HIST_FELDER = ("min", "p25", "median", "p75", "menge", "auktionen")
HIST_JSON = ("min", "p25", "median", "p75", "quantity", "auctions")
# Werte der Geschichte OHNE Spaltentyp (keine Umwandlung): 5.0 bleibt 5.0 wie in der Antwort – sonst wäre "Zahlen gleich" (Prüfsumme) falsch.

SCHEMA = """
CREATE TABLE IF NOT EXISTS schema(version INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS meta(schluessel TEXT PRIMARY KEY, wert TEXT);
CREATE TABLE IF NOT EXISTS markt(id INTEGER PRIMARY KEY, kennung TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS stunde(markt INTEGER NOT NULL, t INTEGER NOT NULL, item INTEGER NOT NULL,
  mb INTEGER, median INTEGER, menge INTEGER, absatz10 INTEGER, med7 INTEGER, med30 INTEGER, tief30 INTEGER, hoch30 INTEGER,
  PRIMARY KEY(markt, t, item)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS stunde_item ON stunde(markt, item, t);
CREATE TABLE IF NOT EXISTS tag(markt INTEGER NOT NULL, tag TEXT NOT NULL, item INTEGER NOT NULL,
  mb_median INTEGER, mb_min INTEGER, mb_max INTEGER, med_median INTEGER, med_q25 INTEGER, med_q75 INTEGER, menge_letzt INTEGER,
  absatzx10_mittel INTEGER, n INTEGER, staende INTEGER, PRIMARY KEY(markt, tag, item));
CREATE TABLE IF NOT EXISTS hist7(markt INTEGER NOT NULL, item INTEGER NOT NULL, t INTEGER NOT NULL,
  min, p25, median, p75, menge, auktionen, datei INTEGER,
  PRIMARY KEY(markt, item, t)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS hist30(markt INTEGER NOT NULL, item INTEGER NOT NULL, tag TEXT NOT NULL,
  min, p25, median, p75, menge, auktionen, datei INTEGER,
  PRIMARY KEY(markt, item, tag));
CREATE TABLE IF NOT EXISTS eingespielt(quelle TEXT NOT NULL, markt INTEGER NOT NULL, pfad TEXT NOT NULL, sha TEXT NOT NULL, zweig TEXT NOT NULL,
  stand INTEGER, zeilen INTEGER, summe_mb INTEGER, summe_menge INTEGER, pruefsumme TEXT, eingespielt_um INTEGER,
  UNIQUE(quelle, markt, pfad, sha));
"""


class SperreBelegt(RuntimeError):
    pass


class Abweichung(ValueError):
    """Zahlen aus der DB ≠ Zahlen aus der Datei (oder Datei widerspricht sich) – die Datei bleibt offen."""


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Öffnen, Sperre
# ---------------------------------------------------------------------------------------------------------------------------------------------

def oeffnen(pfad: str, nur_lesen: bool = False) -> sqlite3.Connection:
    """DB öffnen (WAL, synchronous NORMAL, busy_timeout, cache 64 MB, kein mmap). Schreibend: Schema anlegen bzw. Version prüfen."""
    if nur_lesen:
        con = sqlite3.connect(f"file:{pfad}?mode=ro", uri=True, isolation_level=None, timeout=BUSY_MS / 1000)
    else:
        con = sqlite3.connect(pfad, isolation_level=None, timeout=BUSY_MS / 1000)
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA synchronous=NORMAL")
    con.execute(f"PRAGMA busy_timeout={BUSY_MS}")
    con.execute(f"PRAGMA cache_size=-{CACHE_KB}")
    con.execute("PRAGMA mmap_size=0")
    if not nur_lesen:
        con.executescript(SCHEMA)
        v = con.execute("SELECT version FROM schema").fetchall()
        if not v:
            con.execute("INSERT INTO schema(version) VALUES (?)", (SCHEMA_VERSION,))
        elif v[0][0] != SCHEMA_VERSION:
            con.close()
            raise RuntimeError(f"Schema-Version {v[0][0]} ≠ {SCHEMA_VERSION} – nichts geschrieben")
    return con


class Sperre:
    """Datei-Sperre neben der DB (schreiben.lock): flock LOCK_EX|LOCK_NB in einer Schleife bis zum Zeitlimit, dann SperreBelegt."""

    def __init__(self, db_pfad: str, zeitlimit: float = SPERRE_S, clock=time.monotonic, sleep=time.sleep):
        self.pfad = os.path.join(os.path.dirname(os.path.abspath(db_pfad)), "schreiben.lock")
        self.zeitlimit, self.clock, self.sleep, self.fd = zeitlimit, clock, sleep, None

    def __enter__(self):
        self.fd = os.open(self.pfad, os.O_RDWR | os.O_CREAT, 0o600)
        start = self.clock()
        while True:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return self
            except OSError as e:
                if e.errno not in (errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK):
                    raise
            if self.clock() - start >= self.zeitlimit:
                os.close(self.fd)
                self.fd = None
                raise SperreBelegt(f"Sperre nach {self.zeitlimit:.0f} s noch belegt")
            self.sleep(SPERRE_TAKT)

    def __exit__(self, *a):
        if self.fd is not None:
            fcntl.flock(self.fd, fcntl.LOCK_UN)
            os.close(self.fd)
            self.fd = None


def markt_id(con, kennung: str) -> int:
    """Feste Nummer je Kennung: unser Markt 1, dann maerkte.FEST in ihrer Reihenfolge (2…), weitere danach."""
    r = con.execute("SELECT id FROM markt WHERE kennung=?", (kennung,)).fetchone()
    if r:
        return r[0]
    for i, k in enumerate((fremd.MARKT,) + tuple(maerkte.FEST), start=1):
        if not con.execute("SELECT 1 FROM markt WHERE id=? OR kennung=?", (i, k)).fetchone():
            con.execute("INSERT INTO markt(id, kennung) VALUES (?, ?)", (i, k))
    r = con.execute("SELECT id FROM markt WHERE kennung=?", (kennung,)).fetchone()
    if r:
        return r[0]
    con.execute("INSERT INTO markt(id, kennung) VALUES ((SELECT MAX(id) + 1 FROM markt), ?)", (kennung,))
    return con.execute("SELECT id FROM markt WHERE kennung=?", (kennung,)).fetchone()[0]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Dateien lesen (dieselben Regeln wie die Zweige)
# ---------------------------------------------------------------------------------------------------------------------------------------------

def tag_start(tag: str) -> int:
    return calendar.timegm(time.strptime(tag, "%Y-%m-%d"))


def lies_tag(data: bytes) -> tuple[str, int, dict[int, tuple]]:
    """(Tag, Stände, {id: 9 Werte}) aus einer Tagesdatei (verlauf.tages_datei)."""
    text = gzip.decompress(data).decode("ascii").split("\n")
    kopf = text[0].split("|")
    if len(kopf) != 5 or kopf[0] != f"{verlauf.KOPF}-TAG" or kopf[3] != verlauf.TAGE_FELDER or not kopf[4].startswith("staende="):
        raise ValueError("Kopf der Tagesdatei ungültig")
    out = {}
    for row in text[1:]:
        if row:
            f = row.split(":")
            if len(f) != 10:
                raise ValueError("Zeile der Tagesdatei ungültig")
            out[int(f[0])] = tuple(int(x) if x != "" else None for x in f[1:])
    if len(out) != int(kopf[2]):
        raise ValueError("Zeilenzahl der Tagesdatei falsch")
    return kopf[1], int(kopf[4][len("staende="):]), out


def zeit7(t) -> int | None:
    """Zeit eines 7d-Punkts wie hist_train.reihe_aus_antwort (None = nicht lesbar -> dort ausgelassen, hier auch)."""
    try:
        return calendar.timegm(time.strptime(str(t)[:19], "%Y-%m-%dT%H:%M:%S"))
    except (TypeError, ValueError):
        return None


def tag30(t) -> str | None:
    s = str(t)[:10] if t is not None else ""
    try:
        time.strptime(s, "%Y-%m-%d")
    except ValueError:
        return None
    return s


def _zahl(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


class _P(tuple):
    """Punkt der series schon beim JSON-Lesen verkleinert: (t, min, p25, median, p75, quantity, auctions) – Speicher (Messung: Block 4 MB gz)."""
    __slots__ = ()


def _punkt_haken(d: dict):
    if "t" in d and "min" in d:
        return _P((d.get("t"),) + tuple(d.get(f) for f in HIST_JSON))
    return d


def hist_punkte(antwort, rng: str) -> dict:
    """{Zeitschlüssel: 6 Werte} der series einer gespeicherten Antwort. Zwei rohe Zeiten mit demselben Schlüssel (z. B. "…Z" und "+00:00") kann der
    Zweig auseinanderhalten, die DB nicht -> Abweichung (gemeldet statt still zusammengelegt)."""
    out, roh = {}, {}
    ser = (antwort or {}).get("series") if isinstance(antwort, dict) else None
    for x in ser if isinstance(ser, list) else []:
        if isinstance(x, _P):
            t, werte = x[0], x[1:]
        elif isinstance(x, dict):
            t, werte = x.get("t"), tuple(x.get(f) for f in HIST_JSON)
        else:
            continue
        if t is None:
            continue
        k = zeit7(t) if rng == "7d" else tag30(t)
        if k is None:
            continue
        if k in out and roh[k] != str(t):
            raise Abweichung(f"zwei Zeiten mit demselben Schlüssel ({rng})")
        roh[k] = str(t)
        out[k] = tuple(_zahl(w) for w in werte)
    return out


def dateien(api, kennung: str, quellen=QUELLEN, baum_cache: dict | None = None) -> list[tuple[str, str, str, str]]:
    """[(quelle, zweig, pfad, sha)] eines Markts in Abgleich-Reihenfolge: Stunden, Tage, dann Geschichte (Blöcke, gemischte neu, neu je Block)."""
    cache = {} if baum_cache is None else baum_cache

    def baum(zweig):
        if zweig not in cache:
            head = api.head(zweig)
            cache[zweig] = {e.get("path"): e.get("sha") for e in api.tree(head)} if head else {}
        return cache[zweig]
    out = []
    if "stunde" in quellen or "tag" in quellen:
        if kennung == fremd.MARKT:
            z, st, tg = verlauf.BRANCH, verlauf.STUNDEN, verlauf.TAGE
        else:
            z, st, tg = vm.ZWEIG, f"{kennung}/stunden/", f"{kennung}/tage/"
        f = baum(z)
        if "stunde" in quellen:
            out += [("stunde", z, p, f[p]) for p in sorted(f) if p and p.startswith(st) and p.endswith(".csv.gz")]
        if "tag" in quellen:
            out += [("tag", z, p, f[p]) for p in sorted(f) if p and p.startswith(tg) and p.endswith(".csv.gz")]
    if "hist" in quellen:
        z = hi.zweig_fuer(kennung)
        f = baum(z)
        bloecke = sorted(p for p in f if p and p.startswith("h/") and not p.startswith(hi.NEU) and p.endswith(".json.gz"))
        neu = sorted((p for p in f if p and p.startswith(hi.NEU) and p.endswith(".json.gz")), key=hi.neu_schluessel)
        out += [("hist", z, p, f[p]) for p in bloecke]
        out += [("hist", z, p, f[p]) for p in neu if not hi.neu_block(p)]
        out += [("hist", z, p, f[p]) for p in neu if hi.neu_block(p)]
    return out


def _summe(rows, i_mb: int, i_menge: int) -> tuple[int, int]:
    return (sum(r[i_mb] or 0 for r in rows), sum(r[i_menge] or 0 for r in rows))


def pruefsumme(rows) -> str:
    h = hashlib.sha256()
    for r in rows:
        h.update(repr(tuple(r)).encode("ascii"))
        h.update(b"\n")
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Einspielen je Datei (in EINER Schreib-Transaktion; Prüfung "Zahlen gleich" vor dem Commit)
# ---------------------------------------------------------------------------------------------------------------------------------------------

def _stunde(con, mid: int, kennung: str, data: bytes) -> dict:
    stand, rows = (verlauf.lies_stunde(data, voll=True) if kennung == fremd.MARKT else vm.lies(data, kennung, voll=True))
    if con.execute("SELECT 1 FROM tag WHERE markt=? AND tag=?", (mid, time.strftime("%Y-%m-%d", time.gmtime(stand)))).fetchone():
        raise Abweichung("Stand eines schon verdichteten Tages")
    datei = [(iid,) + tuple(rows[iid]) for iid in sorted(rows)]
    con.execute("DELETE FROM stunde WHERE markt=? AND t=?", (mid, stand))      # gleicher Stand neu geschrieben (anderer sha) -> ersetzt, nie gemischt
    con.executemany("INSERT INTO stunde VALUES (?,?,?,?,?,?,?,?,?,?,?)", [(mid, stand) + r for r in datei])
    db = con.execute("SELECT item, mb, median, menge, absatz10, med7, med30, tief30, hoch30 FROM stunde WHERE markt=? AND t=? ORDER BY item",
                     (mid, stand)).fetchall()
    return _vergleich(datei, db, 1, 3, stand)


def _tag(con, mid: int, data: bytes, log) -> dict:
    tag, staende, rows = lies_tag(data)
    t0 = tag_start(tag)
    st = [r[0] for r in con.execute("SELECT DISTINCT t FROM stunde WHERE markt=? AND t>=? AND t<? ORDER BY t", (mid, t0, t0 + 86400))]
    if st and len(st) == staende:                                             # DB hat alle Stände des Tages -> Verdichtung muss bytegleich sein
        stunden = []
        for t in st:
            stunden.append((t, {r[0]: tuple(r[1:]) for r in con.execute(
                "SELECT item, mb, median, menge, absatz10 FROM stunde WHERE markt=? AND t=?", (mid, t))}))
        if verlauf.tages_datei(tag, stunden) != data:
            raise Abweichung(f"Verdichtung {tag}: Tageswerte aus der DB ≠ Tagesdatei")
    elif st:
        log(f"Preis-DB: Tag {tag}: DB hat {len(st)} von {staende} Ständen – nur Tageswerte übernommen.")
    con.execute("DELETE FROM stunde WHERE markt=? AND t>=? AND t<?", (mid, t0, t0 + 86400))
    con.execute("DELETE FROM tag WHERE markt=? AND tag=?", (mid, tag))
    datei = [(iid,) + tuple(rows[iid]) + (staende,) for iid in sorted(rows)]
    con.executemany("INSERT INTO tag VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", [(mid, tag) + r for r in datei])
    db = con.execute("SELECT item, " + ", ".join(TAG_FELDER) + ", staende FROM tag WHERE markt=? AND tag=? ORDER BY item", (mid, tag)).fetchall()
    return _vergleich(datei, db, 1, 7, t0)


class Zahlen:
    """Zeilen, Summe mb/min, Summe Menge und Prüfsumme der Zeilen in Reihenfolge – Stück für Stück (ohne alle Zeilen im Speicher)."""

    def __init__(self, i_mb: int, i_menge: int):
        self.i_mb, self.i_menge, self.n, self.mb, self.menge, self.h = i_mb, i_menge, 0, 0, 0, hashlib.sha256()

    def dazu(self, r):
        self.n += 1
        self.mb += r[self.i_mb] or 0
        self.menge += r[self.i_menge] or 0
        self.h.update(repr(tuple(r)).encode("ascii"))
        self.h.update(b"\n")

    def wert(self):
        return self.n, self.mb, self.menge, self.h.hexdigest()


def _hist(con, mid: int, data: bytes, nr: int, nur_items=None) -> dict:
    """Block oder neu-Datei: je Item 7d/30d-Punkte; gleicher Zeitpunkt -> diese (neuere) Datei gewinnt. nur_items: nur diese Items (Wiederanwenden).
    Speicher (Messung 19.12.: grösster Block 34 MB roh, 298'574 Punkte): Punkte beim JSON-Lesen verkleinert, Item für Item eingefügt und gezählt."""
    text = gzip.decompress(data).decode("utf-8")
    d = json.loads(text, object_hook=_punkt_haken)
    del text
    if not isinstance(d, dict):
        raise Abweichung("Geschichte: kein Objekt")
    con.execute("CREATE TEMP TABLE IF NOT EXISTS k7(item INTEGER, t INTEGER, PRIMARY KEY(item, t)) WITHOUT ROWID")
    con.execute("CREATE TEMP TABLE IF NOT EXISTS k30(item INTEGER, tag TEXT, PRIMARY KEY(item, tag)) WITHOUT ROWID")
    con.execute("DELETE FROM k7")
    con.execute("DELETE FROM k30")
    f7, f30 = Zahlen(2, 6), Zahlen(2, 6)
    items = set()
    for iid, schluessel in sorted((int(k), k) for k in d):
        v = d.pop(schluessel)
        if not isinstance(v, dict) or (nur_items is not None and iid not in nur_items):
            continue
        for rng, tab, k_tab, fz in (("7d", "hist7", "k7", f7), ("30d", "hist30", "k30", f30)):
            zeilen = [(iid, k) + w for k, w in sorted(hist_punkte(v.get(rng), rng).items())]
            if not zeilen:
                continue
            items.add(iid)
            for r in zeilen:
                fz.dazu(r)
            con.executemany(f"INSERT OR REPLACE INTO {tab} VALUES (?,?,?,?,?,?,?,?,?,?)", ((mid,) + r + (nr,) for r in zeilen))
            con.executemany(f"INSERT INTO {k_tab} VALUES (?,?)", (r[:2] for r in zeilen))
    del d
    # CROSS JOIN: k7/k30 aussen (SQLite behält die Reihenfolge), je Schlüssel ein Zugriff über den Primärschlüssel – sonst Suche ohne Index (quadratisch).
    d7, d30 = Zahlen(2, 6), Zahlen(2, 6)
    for r in con.execute("SELECT h.item, h.t, h.min, h.p25, h.median, h.p75, h.menge, h.auktionen FROM k7 CROSS JOIN hist7 h ON h.markt=? "
                         "AND h.item=k7.item AND h.t=k7.t ORDER BY k7.item, k7.t", (mid,)):
        d7.dazu(r)
    for r in con.execute("SELECT h.item, h.tag, h.min, h.p25, h.median, h.p75, h.menge, h.auktionen FROM k30 CROSS JOIN hist30 h ON h.markt=? "
                         "AND h.item=k30.item AND h.tag=k30.tag ORDER BY k30.item, k30.tag", (mid,)):
        d30.dazu(r)
    for a, b in ((f7, d7), (f30, d30)):
        if a.wert() != b.wert():
            raise Abweichung(f"Zahlen ungleich (Datei {a.n} Zeilen, DB {b.n})")
    return {"zeilen": f7.n + f30.n, "summe_mb": f7.mb + f30.mb, "summe_menge": f7.menge + f30.menge,
            "pruefsumme": hashlib.sha256((f7.wert()[3] + f30.wert()[3]).encode()).hexdigest(), "stand": None, "items": items}


def _vergleich(datei: list, db: list, i_mb: int, i_menge: int, stand) -> dict:
    datei = [tuple(r) for r in datei]
    db = [tuple(r) for r in db]
    zd, zb = (len(datei), _summe(datei, i_mb, i_menge), pruefsumme(datei)), (len(db), _summe(db, i_mb, i_menge), pruefsumme(db))
    if zd != zb:
        raise Abweichung(f"Zahlen ungleich (Datei {zd[0]} Zeilen, DB {zb[0]})")
    return {"zeilen": zd[0], "summe_mb": zd[1][0], "summe_menge": zd[1][1], "pruefsumme": zd[2], "stand": stand}


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Abgleich
# ---------------------------------------------------------------------------------------------------------------------------------------------

def abgleichen(con, api, kennungen=None, quellen=QUELLEN, log=print, clock=time.time, budget_s: float | None = None,
               je_markt: int | None = None, uhr=time.monotonic) -> dict:
    """Noch nicht eingespielte Dateien (pfad, sha) der Märkte einspielen. Rückgabe Zahlen je Ergebnis. Läuft unter der Sperre (Aufrufer).
    Budget (P2): budget_s = Arbeitszeit über alle Märkte (keine neue Datei beginnt danach), je_markt = höchstens so viele neue Dateien je Markt.
    Mit Budget kommen die Stunden NEUESTE ZUERST (die DB bleibt frisch; Stunden sind voneinander unabhängig); Geschichte immer in der Reihenfolge des Zweigs
    (neuere gewinnt – nie eine neuere vor einer älteren Datei). "rest" = offene Dateien, die das Budget liegen liess."""
    kennungen = list(kennungen) if kennungen else [fremd.MARKT] + list(maerkte.FEST)
    erg = {"neu": 0, "offen": 0, "zeilen": 0, "wieder": 0, "rest": 0}
    cache: dict = {}
    start = uhr()
    for k in kennungen:
        mid = markt_id(con, k)
        liste = dateien(api, k, quellen, cache)
        bekannt = {(r[0], r[1]): r[2] for r in con.execute("SELECT pfad, sha, rowid FROM eingespielt WHERE markt=?", (mid,))}
        if budget_s is not None or je_markt is not None:
            st = [x for x in liste if x[0] == "stunde"]
            liste = st[::-1] + [x for x in liste if x[0] != "stunde"]
        neu_bloecke = set()
        n_markt = 0
        for q, z, p, sha in liste:
            if (p, sha) in bekannt:
                continue
            if (je_markt is not None and n_markt >= je_markt) or (budget_s is not None and uhr() - start >= budget_s):
                erg["rest"] += 1
                continue
            n_markt += 1
            if q == "hist" and not p.startswith(hi.NEU):
                neu_bloecke.add(p)
            try:
                data = api.blob_text(sha)
                con.execute("BEGIN IMMEDIATE")
                try:
                    cur = con.execute("INSERT INTO eingespielt(quelle, markt, pfad, sha, zweig, eingespielt_um) VALUES (?,?,?,?,?,?)",
                                      (q, mid, p, sha, z, int(clock())))
                    nr = cur.lastrowid
                    if q == "stunde":
                        z_ = _stunde(con, mid, k, data)
                    elif q == "tag":
                        z_ = _tag(con, mid, data, log)
                    else:
                        z_ = _hist(con, mid, data, nr)
                    con.execute("UPDATE eingespielt SET stand=?, zeilen=?, summe_mb=?, summe_menge=?, pruefsumme=? WHERE rowid=?",
                                (z_["stand"], z_["zeilen"], z_["summe_mb"], z_["summe_menge"], z_["pruefsumme"], nr))
                    if q == "hist" and p in neu_bloecke:                                   # Block neu -> neuere Dateien seines Blocks danach erneut
                        lo = int(p[2:6]) * hi.BLOCK
                        items = {i for i in z_.get("items", set()) if lo <= i < lo + hi.BLOCK}
                        for q2, _z2, p2, sha2 in liste:
                            if q2 == "hist" and p2.startswith(hi.NEU) and (p2, sha2) in bekannt and hi.neu_block(p2) in (None, p):
                                nr2 = bekannt[(p2, sha2)]
                                _hist(con, mid, api.blob_text(sha2), nr2, items if hi.neu_block(p2) is None else None)
                                erg["wieder"] += 1
                    con.execute("COMMIT")
                except BaseException:
                    con.execute("ROLLBACK")
                    raise
            except (Abweichung, ValueError, OSError, sqlite3.DatabaseError) as e:
                erg["offen"] += 1
                log(f"Preis-DB: {k} {p}: nicht übernommen ({type(e).__name__}: {str(e)[:160]}) – bleibt offen.")
                continue
            bekannt[(p, sha)] = nr
            erg["neu"] += 1
            erg["zeilen"] += z_["zeilen"]
    return erg


def vacuum_bei_bedarf(con, pfad: str, clock=time.time, log=print) -> bool:
    g = time.gmtime(clock())
    if g.tm_hour != VACUUM_STUNDE or 35 <= g.tm_min <= 50:
        return False
    frei = con.execute("PRAGMA freelist_count").fetchone()[0] * con.execute("PRAGMA page_size").fetchone()[0]
    groesse = os.path.getsize(pfad)
    if groesse <= 0 or frei <= VACUUM_ANTEIL * groesse:
        return False
    con.execute("VACUUM")
    log(f"Preis-DB: VACUUM ({frei / 1e6:.1f} MB frei von {groesse / 1e6:.1f} MB).")
    return True


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Auszug (Plan f) und Status für den Bot-Wächter
# ---------------------------------------------------------------------------------------------------------------------------------------------

def auszug(con, pfad: str, clock=time.time) -> dict:
    """Nur Kennungen und Zahlen: je Markt × Tag × Tabelle Zeilen, Summen, Stände; Prüfsumme je Tag; 100 Stichproben mit Quelle; integrity; Grösse."""
    namen = dict(con.execute("SELECT id, kennung FROM markt"))
    tab: dict = {}

    def setze(mid, tag, name, werte):
        tab.setdefault(namen[mid], {}).setdefault(tag, {})[name] = werte
    for mid, tag, n, smb, sme, st in con.execute(
            "SELECT markt, strftime('%Y-%m-%d', t, 'unixepoch'), COUNT(*), SUM(mb), SUM(menge), COUNT(DISTINCT t) FROM stunde GROUP BY 1, 2"):
        setze(mid, tag, "stunde", {"zeilen": n, "summe_mb": smb or 0, "summe_menge": sme or 0, "staende": st})
    for mid, tag, n, smb, sme, st in con.execute(
            "SELECT markt, tag, COUNT(*), SUM(mb_median), SUM(menge_letzt), MAX(staende) FROM tag GROUP BY 1, 2"):
        setze(mid, tag, "tag", {"zeilen": n, "summe_mb": smb or 0, "summe_menge": sme or 0, "staende": st})
    for mid, tag, n, smb, sme in con.execute(
            "SELECT markt, strftime('%Y-%m-%d', t, 'unixepoch'), COUNT(*), SUM(min), SUM(menge) FROM hist7 GROUP BY 1, 2"):
        setze(mid, tag, "hist7", {"zeilen": n, "summe_min": smb or 0, "summe_menge": sme or 0})
    for mid, tag, n, smb, sme in con.execute("SELECT markt, tag, COUNT(*), SUM(min), SUM(menge) FROM hist30 GROUP BY 1, 2"):
        setze(mid, tag, "hist30", {"zeilen": n, "summe_min": smb or 0, "summe_menge": sme or 0})
    summen = {m: {t: hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()[:16] for t, v in tage.items()} for m, tage in tab.items()}
    proben = []

    def quelle(where: str, args: tuple) -> tuple:
        r = con.execute(f"SELECT zweig, pfad, sha FROM eingespielt WHERE {where} ORDER BY rowid DESC LIMIT 1", args).fetchone()
        return r or (None, None, None)
    # Auswahl fest (Item × Zeit gestreut), erst danach die Quelle je Probe. Hat eine Tabelle zu wenig Zeilen, bekommen die übrigen ihren Rest (immer 100).
    arten = (
        ("stunde", "SELECT markt, t, item, mb, median, menge FROM stunde ORDER BY (item * 2654435761 + t) % 1000003, markt, t, item LIMIT ?",
         lambda r: dict(zip(("t", "item", "mb", "median", "menge"), r[1:]), **dict(zip(("zweig", "pfad", "sha"),
                                                                                         quelle("quelle='stunde' AND markt=? AND stand=?", (r[0], r[1])))))),
        ("tag", "SELECT markt, tag, item, mb_median, menge_letzt FROM tag ORDER BY (item * 2654435761 + CAST(strftime('%s', tag) AS INTEGER)) % 1000003, "
         "markt, tag, item LIMIT ?",
         lambda r: dict(zip(("tag", "item", "mb_median", "menge_letzt"), r[1:]), **dict(zip(("zweig", "pfad", "sha"),
                                                                                             quelle("quelle='tag' AND markt=? AND stand=?", (r[0], tag_start(r[1]))))))),
        ("hist7", "SELECT markt, t, item, min, menge, datei FROM hist7 ORDER BY (item * 2654435761 + t) % 1000003, markt, t, item LIMIT ?",
         lambda r: dict(zip(("t", "item", "min", "menge"), r[1:5]), **dict(zip(("zweig", "pfad", "sha"), quelle("rowid=?", (r[5],)))))),
        ("hist30", "SELECT markt, tag, item, min, menge, datei FROM hist30 ORDER BY (item * 2654435761 + CAST(strftime('%s', tag) AS INTEGER)) % 1000003, "
         "markt, tag, item LIMIT ?",
         lambda r: dict(zip(("tag", "item", "min", "menge"), r[1:5]), **dict(zip(("zweig", "pfad", "sha"), quelle("rowid=?", (r[5],)))))),
    )
    for nr, (name, sql, bau) in enumerate(arten):
        rest = STICHPROBEN - len(proben)
        n = rest // (len(arten) - nr)
        zeilen = con.execute(sql, (n,)).fetchall()
        for r in zeilen:
            proben.append(dict(bau(r), tabelle=name, markt=namen[r[0]]))
    if len(proben) < STICHPROBEN:                                               # letzte Tabellen hatten zu wenig: von vorn auffüllen
        for name, sql, bau in arten:
            schon = sum(1 for p in proben if p["tabelle"] == name)
            for r in con.execute(sql, (schon + STICHPROBEN - len(proben),)).fetchall()[schon:]:
                proben.append(dict(bau(r), tabelle=name, markt=namen[r[0]]))
    ic = con.execute("PRAGMA integrity_check").fetchone()[0]
    return {"format": 1, "schema": SCHEMA_VERSION, "erstellt": int(clock()), "db_bytes": db_bytes(pfad), "integrity": ic,
            "tabellen": tab, "pruefsumme_tag": summen, "stichproben": proben}


def auszug_ablegen(api, doc: dict) -> str:
    tree = api.make_tree({"auszug.json": api.blob(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8"))})
    c = api.commit("Preis-DB Auszug (nur Zahlen)", tree)
    if api.head(AUSZUG_ZWEIG):
        api.set_ref(AUSZUG_ZWEIG, c)
    elif not api.create_ref(AUSZUG_ZWEIG, c):
        api.set_ref(AUSZUG_ZWEIG, c)
    return c


def status_schreiben(con, db_pfad: str, ziel: str, integrity: str | None, clock=time.time):
    """Status für den Bot-Wächter (Discord f/g): nur Zahlen. Schreiben über eine Zwischendatei (nie halb geschrieben)."""
    zeilen = [f"groesse_bytes={db_bytes(db_pfad)}", f"letzte_schreibzeit={int(clock())}", f"integrity={integrity or '-'}"]
    for mid, k in con.execute("SELECT id, kennung FROM markt ORDER BY id"):
        n = con.execute("SELECT COUNT(*) FROM stunde WHERE markt=?", (mid,)).fetchone()[0]
        zeilen.append(f"zeilen_stunde_{mid}={n}")
    tmp = ziel + ".neu"
    with open(tmp, "w", encoding="ascii") as f:
        f.write("\n".join(zeilen) + "\n")
    os.replace(tmp, ziel)


def db_bytes(pfad: str) -> int:
    """Grösse der DB samt WAL (die Daten stehen bis zum Checkpoint dort)."""
    return sum(os.path.getsize(p) for p in (pfad, pfad + "-wal") if os.path.exists(p))


def _meta(con, k, v=None):
    if v is None:
        r = con.execute("SELECT wert FROM meta WHERE schluessel=?", (k,)).fetchone()
        return r[0] if r else None
    con.execute("INSERT OR REPLACE INTO meta(schluessel, wert) VALUES (?, ?)", (k, str(v)))


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Einhängen in die Jobs (nur Schreiben – Stufe 1)
# ---------------------------------------------------------------------------------------------------------------------------------------------

def nach_lauf(api, env=None, log=print, kennungen=None, quellen=QUELLEN, clock=time.time, sperre_s: float | None = None, sleep=time.sleep,
              auszug_erlaubt: bool = False, aufrufer: str = "stunde", uhr=time.monotonic) -> str:
    """Nach dem Commit des Jobs: neue Dateien einspielen (+ einmal je UTC-Tag Auszug, nachts VACUUM bei Bedarf). Scheitert nie nach aussen.
    Auszug und VACUUM nur mit auszug_erlaubt (Training, gs-lang): Auszug ~21 s / 183 MB (Messung 19.12.) – nicht im Stunden-Job (wenig Speicher).
    Rückgabe: aus / ok / offen / sperre / fehler."""
    env = os.environ if env is None else env
    pfad = (env.get("PREISDB") or "").strip()
    if not pfad:
        return "aus"
    warten, budget_s, je_markt = BUDGET[aufrufer]
    warten = min(SPERRE_S, warten if sperre_s is None else sperre_s)
    try:
        with Sperre(pfad, warten, clock=uhr, sleep=sleep):
            con = oeffnen(pfad)
            try:
                t0 = uhr()
                e = abgleichen(con, api, kennungen, quellen, log=log, clock=clock, budget_s=budget_s, je_markt=je_markt, uhr=uhr)
                tag = time.strftime("%Y-%m-%d", time.gmtime(clock()))
                ic = _meta(con, "integrity")
                if auszug_erlaubt and _meta(con, "auszug_tag") != tag:
                    doc = auszug(con, pfad, clock)
                    auszug_ablegen(api, doc)
                    ic = doc["integrity"]
                    _meta(con, "integrity", ic)
                    _meta(con, "auszug_tag", tag)
                    log(f"Preis-DB: Auszug {tag} abgelegt ({len(doc['stichproben'])} Stichproben, integrity {ic}).")
                if auszug_erlaubt:
                    vacuum_bei_bedarf(con, pfad, clock, log)
                if env.get("PREISDB_STATUS"):
                    status_schreiben(con, pfad, env["PREISDB_STATUS"], ic, clock)
                log(f"Preis-DB: {e['neu']} Dateien neu ({e['zeilen']} Zeilen), {e['wieder']} wieder angewendet, {e['offen']} offen, "
                    f"{e['rest']} fürs nächste Mal (Budget {aufrufer}), {uhr() - t0:.1f} s, {db_bytes(pfad) / 1e6:.1f} MB.")
                return "offen" if e["offen"] else "ok"
            finally:
                con.close()
    except SperreBelegt as e:
        log(f"Preis-DB: {e} – diesmal nicht eingespielt, der nächste Abgleich holt nach.")
        return "sperre"
    except Exception as e:  # noqa: BLE001 – Plan c: scheitert die DB, scheitert der Job NICHT
        log(f"Preis-DB: Fehler ({type(e).__name__}: {str(e)[:200]}) – Job läuft weiter, der nächste Abgleich holt nach.")
        return "fehler"


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Lese-Schicht (Stufe 2/3 – hier gebaut, noch von niemandem benutzt)
# ---------------------------------------------------------------------------------------------------------------------------------------------

def neuester_stand_zweig(api, kennung: str) -> int | None:
    z, p = (verlauf.BRANCH, verlauf.INDEX) if kennung == fremd.MARKT else (vm.ZWEIG, vm.index_pfad(kennung))
    head = api.head(z)
    sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == p), None) if head else None
    if not sha:
        return None
    st = [int(s[0]) for s in (json.loads(api.blob_text(sha).decode("utf-8")).get("staende") or [])]
    return max(st) if st else None


def quelle_waehlen(api, env, kennung: str, log=print):
    """("db", Verbindung) nur wenn PREISDB gesetzt, Datei lesbar, Schema passt UND neuester Stand in der DB = im Zweig; sonst ("zweig", None)."""
    pfad = (env.get("PREISDB") or "").strip()
    grund = None
    con = None
    if not pfad:
        grund = "keine Variable PREISDB"
    elif not os.access(pfad, os.R_OK):
        grund = "Datei fehlt/nicht lesbar"
    else:
        try:
            con = oeffnen(pfad, nur_lesen=True)
            v = con.execute("SELECT version FROM schema").fetchone()
            if not v or v[0] != SCHEMA_VERSION:
                grund = "Schema passt nicht"
            else:
                r = con.execute("SELECT id FROM markt WHERE kennung=?", (kennung,)).fetchone()
                db_neu = con.execute("SELECT MAX(t) FROM stunde WHERE markt=?", (r[0],)).fetchone()[0] if r else None
                if db_neu is None or db_neu != neuester_stand_zweig(api, kennung):
                    grund = "DB nicht frisch"
        except sqlite3.DatabaseError as e:
            grund = f"DB unlesbar ({type(e).__name__})"
    if grund:
        if con is not None:
            con.close()
        log(f"Preis-DB fehlt/alt ({grund}) -> Zweige.")
        return "zweig", None
    return "db", con


def stunden_db(con, kennung: str, von: int, bis: int) -> list[tuple[int, dict]]:
    r = con.execute("SELECT id FROM markt WHERE kennung=?", (kennung,)).fetchone()
    out: dict[int, dict] = {}
    if r:
        for row in con.execute("SELECT t, item, " + ", ".join(STUNDE_FELDER) + " FROM stunde WHERE markt=? AND t>=? AND t<=? ORDER BY t, item",
                               (r[0], von, bis)):
            out.setdefault(row[0], {})[row[1]] = tuple(row[2:])
    return sorted(out.items())


def stunden_zweig(api, kennung: str, von: int, bis: int) -> list[tuple[int, dict]]:
    out = []
    for _q, _z, p, sha in dateien(api, kennung, ("stunde",)):
        data = api.blob_text(sha)
        st, rows = verlauf.lies_stunde(data, voll=True) if kennung == fremd.MARKT else vm.lies(data, kennung, voll=True)
        if von <= st <= bis:
            out.append((st, rows))
    return sorted(out, key=lambda x: x[0])


def tage_db(con, kennung: str, von: str, bis: str) -> list[tuple[str, dict]]:
    r = con.execute("SELECT id FROM markt WHERE kennung=?", (kennung,)).fetchone()
    out: dict[str, dict] = {}
    if r:
        for row in con.execute("SELECT tag, item, " + ", ".join(TAG_FELDER) + " FROM tag WHERE markt=? AND tag>=? AND tag<=? ORDER BY tag, item",
                               (r[0], von, bis)):
            out.setdefault(row[0], {})[row[1]] = tuple(row[2:])
    return sorted(out.items())


def tage_zweig(api, kennung: str, von: str, bis: str) -> list[tuple[str, dict]]:
    out = []
    for _q, _z, _p, sha in dateien(api, kennung, ("tag",)):
        tag, _st, rows = lies_tag(api.blob_text(sha))
        if von <= tag <= bis:
            out.append((tag, rows))
    return sorted(out, key=lambda x: x[0])


def reihe7_db(con, kennung: str) -> dict[int, list[tuple]]:
    """{item: [(t, min, menge)]} wie hist_train.reihe_aus_antwort: nur min > 0, int(min), menge int oder None; Items ohne Punkt fehlen."""
    r = con.execute("SELECT id FROM markt WHERE kennung=?", (kennung,)).fetchone()
    out: dict[int, list] = {}
    if r:
        for item, t, m, q in con.execute("SELECT item, t, min, menge FROM hist7 WHERE markt=? ORDER BY item, t", (r[0],)):
            if isinstance(m, (int, float)) and m > 0:
                out.setdefault(item, []).append((t, int(m), int(q) if isinstance(q, (int, float)) else None))
    return out


def reihe7_zweig(api, kennung: str) -> dict[int, list[tuple]]:
    """Wie hist_train.lies_historie (Block, gemischte neu, neu je Block – vereinigt), aber je Item die Reihe."""
    import hist_train as ht
    f = dict((p, sha) for _q, _z, p, sha in dateien(api, kennung, ("hist",)))

    def lies(p):
        return json.loads(gzip.decompress(api.blob_text(f[p])).decode("utf-8"))
    neu = sorted((p for p in f if p.startswith(hi.NEU)), key=hi.neu_schluessel)
    neu7: dict[str, dict] = {}
    je_block: dict[str, list[str]] = {}
    for p in neu:
        b = hi.neu_block(p)
        if b:
            je_block.setdefault(b, []).append(p)
            continue
        for iid, v in lies(p).items():
            if isinstance(v, dict) and v.get("7d") is not None:
                neu7[iid] = hi.vereine(neu7.get(iid), v["7d"])
    vorhanden = {p for p in f if not p.startswith(hi.NEU)}
    out: dict[int, list] = {}
    for p in sorted(vorhanden | set(je_block) | {hi.block_pfad(int(i)) for i in neu7}):
        e: dict[str, dict] = {}
        if p in vorhanden:
            for iid, v in lies(p).items():
                e[iid] = (v or {}).get("7d")
        for iid in [i for i in neu7 if hi.block_pfad(int(i)) == p]:
            e[iid] = hi.vereine(e.get(iid), neu7.pop(iid))
        for q in je_block.get(p, []):
            for iid, v in lies(q).items():
                if isinstance(v, dict) and v.get("7d") is not None:
                    e[iid] = hi.vereine(e.get(iid), v["7d"])
        for iid, a7 in e.items():
            r = ht.reihe_aus_antwort(a7)
            if r:
                out[int(iid)] = r
    return out
