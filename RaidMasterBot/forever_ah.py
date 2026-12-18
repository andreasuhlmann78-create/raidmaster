"""FOREVER-STUENDLICH (Auftrag Supervisor 18.12.2026 05:20, Entscheid des Nutzers 05:18: "ich will, dass die Messungen stündlich wiederholt
werden, und es muss abgeklärt werden, wie wir die Daten verwenden dürfen"), ab Bot 1.5.214.

Was:   Alle 15 Minuten fragt der Bot die Forever-Auktionshäuser EU bei Blizzard ab (dynamic-forever-eu, Rulesets – Werkzeug W4-FOREVER,
       blizzard_alle.py). Mit If-Modified-Since: Blizzard antwortet 304, solange kein neuer Stand da ist; geladen wird nur ein neuer Stand
       (gemessen 18.12.: Blizzard erneuert etwa stündlich). So entsteht je Haus etwa ein Stand pro Stunde, ohne eine Stunde zu verpassen.
Speichern: NUR KENNZAHLEN, keine Rohdaten: je Haus, Art (Auktionen/Waren) und Item: Min-Stückpreis, Median-Stückpreis, Menge gesamt,
       Anzahl Angebote; dazu die Snapshot-Zeit (Last-Modified). Eine kleine gzip-CSV je Haus/Art/Stand in data/forever_ah/<Datum>/ – nur auf
       dem Server (data/ wird vom Update nie angefasst, von keiner Sicherung kopiert, nie ins Repo, nie in Discord).
Grenzen: Aufbewahrung HÖCHSTENS 30 Tage (Blizzard-Bedingungen 2.18, Supervisor 18.12.): bei jedem Lauf wird jede Datei gelöscht, deren
       Snapshot älter als 30 Tage ist. Platz-Wächter: Ordner > 2 GB -> nichts mehr schreiben, 1 Meldung, Entwarnung wenn wieder darunter.
Protokoll: je Haus/Art eine Zeile im Bot-Protokoll: Haus, Art, Code, Last-Modified, Einträge, Items, Dauer, geschrieben KB.
Fehler: dieselbe Abfrage 3× hintereinander fehlerhaft (kein 200/304, Netz, kaputtes Format) -> 1 Meldung in #bot-befehle (wie alle Server-Wächter,
       nur Haus und Code – keine Preise), Entwarnung bei Erholung. (Mail: der Bot-Server kann keine Mail senden – siehe Bericht.)
VERWENDUNG: KEINE. Nichts davon geht an Gilde, Discord, AHSentinel, Gehirn oder ZIPs, bis der Supervisor die Nutzungsrechte geklärt und der
       Nutzer entschieden hat (Auftrag Punkt 4). Dieses Modul liest die Dateien selbst nie wieder (ausser zum Löschen).
Speicher: eine Antwort nach der anderen, Auktionen gestreamt zerlegt (blizzard_alle.iter_eintraege); nur die Preise eines Hauses im Speicher.
"""
from __future__ import annotations

import array
import asyncio
import gzip
import http.client
import json
import os
import re
import statistics
import time
from datetime import datetime, timedelta, timezone
from datetime import time as dtime
from email.utils import parsedate_to_datetime

from discord.ext import tasks

import blizzard_alle as ba
import blizzard_api_check as bac
from kern import BASE, log, state

REGION = "eu"
MAX_TAGE = 30
MAX_BYTES = 2 * 1024 ** 3
FEHLER_GRENZE = 3
ORDNER_NAME = os.path.join("data", "forever_ah")
_DATEI_RE = re.compile(r"^(\d{8}T\d{6}Z)-(\w+)-([aw])\.csv\.gz$")
ARTEN = (("a", "Auktionen", ""), ("w", "Waren", "/commodities"))

# ---- FOREVER-PREIS1 Teil A (Bot, Freigabe Supervisor 18.12. 23:31, Plan RaidMaster 2026-12-18-2323) ------------------------------------
# Zusätzliche Kennzahlen je Item, als NEUE SPALTEN HINTEN in derselben CSV (die ersten 5 Spalten bleiben gleich, alte Leser unverändert):
#   median_stueck  unterer mengengewichteter Median: kleinster Stückpreis, bei dem die kumulierte Stückzahl >= ceil(T/2) erreicht (T = Stück mit Preis)
#   p15            dasselbe innerhalb der günstigsten k = ceil(0,15 × T) Stück (mindestens 1): Stückpreis an Stelle ceil(k/2)
#   weg_q          Stück, deren Angebot seit dem Vorstand verschwunden ist, OHNE Angebote mit Restlaufzeit SHORT im Vorstand  (SCHÄTZUNG)
#   weg_kurz_q     dieselbe Menge NUR für SHORT im Vorstand (vermutlich Ablauf)                                                 (SCHÄTZUNG)
#   teil_q         Mengenabnahme bei gleicher Angebots-id (Teilverkauf, v. a. Waren)                                             (SCHÄTZUNG)
#   menge_ohne_sk  Stück ohne Sofortkauf (in "menge" enthalten, NICHT in min/median/median_stueck/p15)
# Ohne gültigen Vorstand (erster Stand, Neustart ohne ID-Liste, Lücke > 90 Min.) sind weg_q/weg_kurz_q/teil_q LEER (nicht 0).
# Items, die im Vorstand standen und jetzt ganz fehlen, bekommen eine Zeile mit menge 0 und ihren weg-Werten.
# ID-Liste des letzten Stands je Haus/Art: data/forever_ah_ids/<haus>-<a|w>.ids.gz – nur id, Item, Menge, Restlaufzeit-Klasse, KEINE Preise,
#   jede Stunde ersetzt; Dateien älter als 3 Std. löscht jeder Lauf ("nie älter als 1 Stand" + Puffer für einen verspäteten Stand).
IDS_NAME = os.path.join("data", "forever_ah_ids")
LUECKE_MAX = timedelta(minutes=90)
IDS_MAX_ALTER = 3 * 3600
SPEICHER_GRENZE_MB = 300
TEIL_A_PAUSE_S = 24 * 3600
TL_CODE = {"SHORT": 1, "MEDIUM": 2, "LONG": 3, "VERY_LONG": 4}
SPALTEN_A = "median_stueck;p15;weg_q;weg_kurz_q;teil_q;menge_ohne_sk"


def _gew_median(paare: list, pos: int):
    """paare = [(preis, stück)] aufsteigend nach Preis; Stückpreis an Stelle pos (1-basiert) der Stück-Reihe."""
    kum = 0
    for p, q in paare:
        kum += q
        if kum >= pos:
            return p
    return paare[-1][0] if paare else None


def median_stueck_p15(paare: list) -> tuple:
    """(median_stueck, p15) aus [(preis, stück)] – Definition oben. Leer -> (None, None)."""
    paare = sorted(p for p in paare if p[1] > 0)
    t = sum(q for _, q in paare)
    if t <= 0:
        return None, None
    k = max(1, (15 * t + 99) // 100)
    return _gew_median(paare, (t + 1) // 2), _gew_median(paare, (k + 1) // 2)


class IdListe:
    """Kompakte ID-Liste eines Stands (array statt dict: ~17 Byte je Angebot)."""

    def __init__(self):
        self.id, self.item, self.q, self.tl = array.array("Q"), array.array("L"), array.array("L"), array.array("B")

    def add(self, aid, item, q, tl):
        if isinstance(aid, int) and aid >= 0 and isinstance(item, int) and item >= 0:
            self.id.append(aid)
            self.item.append(item)
            self.q.append(max(0, min(q, 2 ** 32 - 1)))
            self.tl.append(TL_CODE.get(tl, 0))

    def sortiert(self) -> "IdListe":
        idx = sorted(range(len(self.id)), key=self.id.__getitem__)
        o = IdListe()
        o.id = array.array("Q", (self.id[i] for i in idx))
        o.item = array.array("L", (self.item[i] for i in idx))
        o.q = array.array("L", (self.q[i] for i in idx))
        o.tl = array.array("B", (self.tl[i] for i in idx))
        return o

    def __len__(self):
        return len(self.id)


def ids_schreiben(ordner: str, haus, art: str, snap: datetime, ids: IdListe) -> int:
    os.makedirs(ordner, exist_ok=True)
    pfad = os.path.join(ordner, f"{haus}-{art}.ids.gz")
    kopf = json.dumps({"v": 1, "haus": str(haus), "art": art, "snap": _stempel(snap), "n": len(ids),
                       "isz": [ids.id.itemsize, ids.item.itemsize, ids.q.itemsize, ids.tl.itemsize]}) + "\n"
    tmp = pfad + ".tmp"
    with gzip.open(tmp, "wb", compresslevel=6) as f:
        f.write(kopf.encode())
        for a in (ids.id, ids.item, ids.q, ids.tl):
            f.write(a.tobytes())
    os.replace(tmp, pfad)
    return os.path.getsize(pfad)


def ids_lesen(ordner: str, haus, art: str):
    """(snap, IdListe sortiert) oder (None, None) bei fehlender/kaputter Datei."""
    pfad = os.path.join(ordner, f"{haus}-{art}.ids.gz")
    try:
        with gzip.open(pfad, "rb") as f:
            kopf = json.loads(f.readline().decode())
            rest = f.read()
        ids = IdListe()
        n, pos = kopf["n"], 0
        for a, sz in zip((ids.id, ids.item, ids.q, ids.tl), kopf["isz"]):
            if a.itemsize != sz:
                return None, None
            a.frombytes(rest[pos:pos + n * sz])
            pos += n * sz
        if kopf.get("haus") != str(haus) or kopf.get("art") != art or len(ids.tl) != n or pos != len(rest):
            return None, None
        return datetime.strptime(kopf["snap"], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc), ids
    except (OSError, ValueError, KeyError, EOFError, TypeError):
        return None, None


def ids_aufraeumen(ordner: str, jetzt: float | None = None) -> int:
    if not os.path.isdir(ordner):
        return 0
    jetzt = jetzt or time.time()
    weg = 0
    for name in os.listdir(ordner):
        p = os.path.join(ordner, name)
        if os.path.isfile(p) and jetzt - os.path.getmtime(p) > IDS_MAX_ALTER:
            os.remove(p)
            weg += 1
    return weg


def absatz(vor: IdListe, jetzt: IdListe) -> tuple[dict, dict, dict]:
    """Beide nach id sortiert. -> (weg_q, weg_kurz_q, teil_q) je Item. Zusammenlauf in einem Durchgang."""
    weg, kurz, teil = {}, {}, {}
    i = j = 0
    na, nb = len(vor), len(jetzt)
    while i < na:
        if j < nb and jetzt.id[j] < vor.id[i]:
            j += 1
            continue
        it = vor.item[i]
        if j < nb and jetzt.id[j] == vor.id[i]:
            d = vor.q[i] - jetzt.q[j]
            if d > 0:
                teil[it] = teil.get(it, 0) + d
            j += 1
        else:
            ziel = kurz if vor.tl[i] == TL_CODE["SHORT"] else weg
            ziel[it] = ziel.get(it, 0) + vor.q[i]
        i += 1
    return weg, kurz, teil


def kennzahlen(eintraege, extra: dict | None = None) -> tuple[int, dict]:
    """(Anzahl Einträge, {item: (min, median, menge, angebote)}). min/median None, wenn kein Angebot einen Stückpreis hat
    (Auktion ohne Sofortkauf). Median je Angebot (ungewichtet), ganzzahlig abgerundet.
    extra (Teil A): dict, wird gefüllt mit "paare" {item: [(preis, stück)]}, "ohne_sk" {item: stück}, "ids" IdListe."""
    preise: dict[int, list[int]] = {}
    menge: dict[int, int] = {}
    angebote: dict[int, int] = {}
    if extra is not None:
        extra.update(paare={}, ohne_sk={}, ids=IdListe())
    n = 0
    for a in eintraege:
        n += 1
        it = a.get("item") if isinstance(a.get("item"), dict) else {}
        iid = it.get("id")
        if not isinstance(iid, int):
            continue
        q = a.get("quantity") if isinstance(a.get("quantity"), int) else 1
        menge[iid] = menge.get(iid, 0) + q
        angebote[iid] = angebote.get(iid, 0) + 1
        p = ba.stueckpreis(a)
        if p is not None:
            preise.setdefault(iid, []).append(p)
        if extra is not None:
            if p is not None:
                extra["paare"].setdefault(iid, []).append((p, q))
            else:
                extra["ohne_sk"][iid] = extra["ohne_sk"].get(iid, 0) + q
            extra["ids"].add(a.get("id"), iid, q, a.get("time_left"))
    out = {}
    for iid in angebote:
        v = preise.get(iid)
        out[iid] = (min(v) if v else None, int(statistics.median(v)) if v else None, menge[iid], angebote[iid])
    return n, out


def _stempel(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def schreiben(ordner: str, haus, art: str, snap: datetime, n: int, stats: dict, teil_a: dict | None = None) -> tuple[str, int]:
    """Eine gzip-CSV je Haus/Art/Stand, atomar (erst .tmp, dann umbenennen). Rückgabe (Pfad, Bytes).
    teil_a = {item: (median_stueck, p15, weg_q, weg_kurz_q, teil_q, menge_ohne_sk)} -> neue Spalten hinten (None = leer)."""
    tag = os.path.join(ordner, snap.astimezone(timezone.utc).strftime("%Y-%m-%d"))
    os.makedirs(tag, exist_ok=True)
    pfad = os.path.join(tag, f"{_stempel(snap)}-{haus}-{art}.csv.gz")
    def f(v):
        return "" if v is None else str(v)
    if teil_a is None:
        zeilen = [f"# forever-ah eu haus={haus} art={art} snapshot={_stempel(snap)} eintraege={n} items={len(stats)}",
                  "item;min;median;menge;angebote"]
    else:
        zeilen = [f"# forever-ah eu haus={haus} art={art} snapshot={_stempel(snap)} eintraege={n} items={len(set(stats) | set(teil_a))}"
                  " · Daten: Blizzard Entertainment · weg_q/weg_kurz_q/teil_q = Schätzung",
                  "item;min;median;menge;angebote;" + SPALTEN_A]
    for iid in sorted(set(stats) | set(teil_a or {})):
        mn, md, mg, an = stats.get(iid, (None, None, 0, 0))
        z = f"{iid};{f(mn)};{f(md)};{mg};{an}"
        if teil_a is not None:
            z += ";" + ";".join(f(v) for v in teil_a.get(iid, (None,) * 6))
        zeilen.append(z)
    tmp = pfad + ".tmp"
    with gzip.open(tmp, "wt", encoding="utf-8", compresslevel=6) as f:
        f.write("\n".join(zeilen) + "\n")
    os.replace(tmp, pfad)
    return pfad, os.path.getsize(pfad)


def _snap_aus_name(name: str) -> datetime | None:
    m = _DATEI_RE.match(name)
    if not m:
        return None
    return datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)


def aufraeumen(ordner: str, now: datetime, max_tage: int = MAX_TAGE) -> int:
    """Löscht jede Datei, deren Snapshot älter als max_tage ist (und liegen gebliebene .tmp), danach leere Tages-Ordner. Rückgabe: Anzahl."""
    if not os.path.isdir(ordner):
        return 0
    grenze = now - timedelta(days=max_tage)
    weg = 0
    for tag in sorted(os.listdir(ordner)):
        tp = os.path.join(ordner, tag)
        if not os.path.isdir(tp):
            continue
        for name in os.listdir(tp):
            p = os.path.join(tp, name)
            snap = _snap_aus_name(name)
            alt_tmp = name.endswith(".tmp") and time.time() - os.path.getmtime(p) > 3600
            if (snap is not None and snap < grenze) or alt_tmp:
                os.remove(p)
                weg += 1
        if not os.listdir(tp):
            os.rmdir(tp)
    return weg


def groesse(ordner: str) -> int:
    s = 0
    for root, _, files in os.walk(ordner):
        for f in files:
            try:
                s += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return s


def _lm_zeit(lm: str) -> datetime | None:
    try:
        d = parsedate_to_datetime(lm)
    except (TypeError, ValueError, IndexError):
        return None
    if d is None:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def haeuser(tok: str) -> tuple[int, list]:
    """Haus-IDs aus dem ersten Ruleset (alle Rulesets nennen dieselben 15 Häuser, gemessen 18.12. 04:08 UTC)."""
    code, body, _ = bac.api(REGION, tok, "/data/wow/ruleset/index", ba.FOREVER_NS)
    if code != 200:
        return code, []
    try:
        rs = ba._liste_mit_id(json.loads(body))
    except ValueError:
        return -1, []
    if not rs:
        return -1, []
    rid = rs[0]["id"]
    code, body, _ = bac.api(REGION, tok, f"/data/wow/ruleset/{rid}/auctions/", ba.FOREVER_NS)
    if code != 200:
        return code, []
    try:
        hs = ba._liste_mit_id(json.loads(body))
    except ValueError:
        return -1, []
    return 200, [(rid, h["id"]) for h in hs]


def abruf(tok: str, rid, haus, suffix: str, lm_alt: str, teil_a: bool = False) -> dict:
    """Bedingter Abruf eines Hauses: 304 / gleicher Stand -> nichts lesen; 200 neu -> gestreamt zu Kennzahlen."""
    t0 = time.time()
    hdr = {"Authorization": "Bearer " + tok}
    if lm_alt:
        hdr["If-Modified-Since"] = lm_alt
    url = ba._url(REGION, f"/data/wow/ruleset/{rid}/auctions/{haus}{suffix}")
    r, err = ba._oeffnen(url, hdr)
    if r is None:
        return {"code": err[0], "lm": ba.hget(err[1], "Last-Modified", lm_alt if err[0] == 304 else "-"), "neu": False,
                "n": None, "stats": None, "kb": 0, "s": time.time() - t0, "fehler": None}
    with r:
        lm = ba.hget(dict(r.headers), "Last-Modified")
        if lm_alt and lm == lm_alt:                       # Server hat If-Modified-Since nicht beachtet: gleicher Stand, nicht lesen
            return {"code": 304, "lm": lm, "neu": False, "n": None, "stats": None, "kb": 0, "s": time.time() - t0, "fehler": None}
        size = [0]

        def chunks():
            while True:
                c = r.read(ba.CHUNK)
                if not c:
                    return
                size[0] += len(c)
                yield c
        extra = {} if teil_a else None
        try:
            n, stats = kennzahlen(ba.iter_eintraege(chunks()), extra)
            fehler = None
        except (ba.FormatFehler, OSError, TimeoutError, http.client.HTTPException) as e:   # IncompleteRead ist kein OSError (Supervisor 05:37)
            n, stats, fehler = None, None, str(e)[:120]
        return {"code": r.status, "lm": lm, "neu": fehler is None, "n": n, "stats": stats, "kb": size[0] // 1024,
                "s": time.time() - t0, "fehler": fehler, "extra": extra if fehler is None else None}


def teil_a_rechnen(ids_ordner: str, haus, kz: str, snap: datetime, stats: dict, extra: dict) -> tuple[dict, str]:
    """Neue Spalten je Item + ID-Liste ersetzen. Rückgabe ({item: 6er-Tupel}, Text fürs Protokoll)."""
    jetzt = extra["ids"].sortiert()
    extra["ids"] = None
    v_snap, vor = ids_lesen(ids_ordner, haus, kz)
    gueltig = vor is not None and v_snap < snap and snap - v_snap <= LUECKE_MAX
    weg, kurz, teil = absatz(vor, jetzt) if gueltig else ({}, {}, {})
    del vor
    ids_schreiben(ids_ordner, haus, kz, snap, jetzt)
    out = {}
    for iid in set(stats) | set(weg) | set(kurz) | set(teil):
        ms, p15 = median_stueck_p15(extra["paare"].get(iid, []))
        out[iid] = (ms, p15, weg.get(iid, 0) if gueltig else None, kurz.get(iid, 0) if gueltig else None,
                    teil.get(iid, 0) if gueltig else None, extra["ohne_sk"].get(iid, 0))
    txt = (f"Vorstand {_stempel(v_snap)}, weg {sum(weg.values())} St., weg_kurz {sum(kurz.values())} St., teil {sum(teil.values())} St."
           if gueltig else "kein gültiger Vorstand (weg-Spalten leer)")
    return out, txt


def lauf(cid: str, sec: str, zustand: dict, base: str, now: datetime | None = None, say=print, teil_a: bool = False) -> dict:
    """Ein Lauf (läuft im Hintergrund-Thread). `zustand` = {"lm": {schlüssel: Last-Modified}, "folge": {schlüssel: Fehler in Folge}}
    wird kopiert und neu zurückgegeben. Rückgabe: {"zustand", "fehler3": [schlüssel…], "platz_voll": bool, "geschrieben", "geloescht", "bytes"}."""
    now = now or datetime.now(timezone.utc)
    z = {"lm": dict(zustand.get("lm", {})), "folge": dict(zustand.get("folge", {}))}
    ordner = os.path.join(base, ORDNER_NAME)
    os.makedirs(ordner, exist_ok=True)
    geloescht = aufraeumen(ordner, now)
    ids_ordner = os.path.join(base, IDS_NAME)
    ids_aufraeumen(ids_ordner)
    belegt = groesse(ordner)
    platz_voll = belegt > MAX_BYTES
    geschrieben = 0

    def fehlschlag(key: str, text: str):
        z["folge"][key] = z["folge"].get(key, 0) + 1
        say(f"Forever-AH {text} (Fehler {z['folge'][key]}× in Folge)")

    tok, tcode = bac.token(REGION, cid, sec)
    if not tok:
        fehlschlag("token", f"Token -> {tcode}")
        hs = []
    else:
        z["folge"]["token"] = 0
        icode, hs = haeuser(tok)
        if icode != 200 or not hs:
            fehlschlag("index", f"ruleset/index bzw. auctions/ -> {icode}, {len(hs)} Häuser")
        else:
            z["folge"]["index"] = 0
    for rid, haus in hs:
        for kz, art, suffix in ARTEN:
            key = f"{haus}-{kz}"
            m = abruf(tok, rid, haus, suffix, z["lm"].get(key, ""), teil_a)
            kb_ds = 0
            if m["code"] in (200, 304) and not m["fehler"]:
                z["folge"][key] = 0
                if m["neu"]:
                    z["lm"][key] = m["lm"]
                    snap = _lm_zeit(m["lm"]) or now
                    ta, ta_txt = None, ""
                    if teil_a and m.get("extra") is not None:
                        ta, ta_txt = teil_a_rechnen(ids_ordner, haus, kz, snap, m["stats"], m["extra"])
                        m["extra"] = None
                        ta_txt = " · Teil A: " + ta_txt
                    if (m["n"] or ta) and not platz_voll:
                        _, b = schreiben(ordner, haus, kz, snap, m["n"] or 0, m["stats"] or {}, ta)
                        kb_ds = b // 1024
                        belegt += b
                        geschrieben += 1
                        platz_voll = belegt > MAX_BYTES
                say(f"Forever-AH Haus {haus} {art}: {m['code']}, Last-Modified {m['lm']}, "
                    f"{m['n'] if m['n'] is not None else '-'} Einträge, {len(m['stats']) if m['stats'] else '-'} Items, "
                    f"{m['kb']} KB, {m['s']:.1f} s, geschrieben {kb_ds} KB" + (ta_txt if m["neu"] else ""))
            else:
                fehlschlag(key, f"Haus {haus} {art}: Code {m['code']}" + (f", {m['fehler']}" if m["fehler"] else ""))
    fehler3 = sorted(k for k, v in z["folge"].items() if v >= FEHLER_GRENZE)
    say(f"Forever-AH Lauf: {len(hs)} Häuser, {geschrieben} Stände geschrieben, {geloescht} alte gelöscht, Ordner {belegt / 1024 ** 2:.1f} MB"
        + (", PLATZ VOLL – nichts geschrieben" if platz_voll else ""))
    return {"zustand": z, "fehler3": fehler3, "platz_voll": platz_voll, "geschrieben": geschrieben, "geloescht": geloescht, "bytes": belegt}


# ------------------------------------------------------------------ Bot-Teil (asynchron) ------------------------------------------------
def _rss_kb(feld: str) -> int | None:
    try:
        with open("/proc/self/status", encoding="ascii") as f:
            for z in f:
                if z.startswith(feld + ":"):
                    return int(z.split()[1])
    except (OSError, ValueError):
        pass
    return None


def _spitze_zuruecksetzen() -> bool:
    """Setzt VmHWM (Spitze) des Bot-Prozesses auf den jetzigen Wert zurück (Linux clear_refs 5). False, wenn nicht möglich."""
    try:
        with open("/proc/self/clear_refs", "w", encoding="ascii") as f:
            f.write("5")
        return True
    except OSError:
        return False


# Abruf zu festen Minuten: Blizzard liefert HH:02–HH:03 GMT, um HH:07 noch nicht immer (Supervisor 18.12. 23:15: frühestens HH:10).
# Danach alle 15 Min. bedingt nachsehen (304, solange nichts Neues), damit ein verspäteter Stand nicht eine Stunde verloren geht.
LAUF_ZEITEN = [dtime(h, m, tzinfo=timezone.utc) for h in range(24) for m in (10, 25, 40, 55)]
_LAEUFT = asyncio.Lock()


async def einmal() -> str:
    """Ein Lauf im Hintergrund-Thread + Meldungen (gleiche Regel wie alle Server-Wächter: neuer Zustand 1×, Entwarnung bei Erholung)."""
    from frische_bot import _zustand
    if _LAEUFT.locked():
        return "laeuft_noch"
    async with _LAEUFT:
        cid, sec = bac.credentials()
        if not cid or not sec:
            log.info("Forever-AH: kein Blizzard-Zugang eingetragen – nichts abgefragt")
            return "kein_zugang"
        alt = state.data.get("forever_ah", {})
        ta_z = state.data.setdefault("forever_ah_teil_a", {})
        aus_seit = ta_z.get("aus_seit")
        teil_a = not aus_seit or time.time() - aus_seit > TEIL_A_PAUSE_S       # nach 24 Std. neuer Versuch (keine Sperre ohne Zeitlimit)
        rss0 = _rss_kb("VmRSS")
        spitze_neu = _spitze_zuruecksetzen()
        res = await asyncio.to_thread(lauf, cid, sec, alt, BASE, None, lambda t: log.info(bac.redact(t, cid, sec)), teil_a)
        rss1, hwm = _rss_kb("VmRSS"), _rss_kb("VmHWM")
        spitze = hwm if spitze_neu and hwm else max(rss0 or 0, rss1 or 0)
        plus_mb = ((spitze or 0) - (rss0 or 0)) / 1024
        log.info(f"Forever-AH Speicher: RSS vorher {(rss0 or 0) / 1024:.0f} MB, nachher {(rss1 or 0) / 1024:.0f} MB, "
                 f"Spitze {(spitze or 0) / 1024:.0f} MB ({'gemessen' if spitze_neu else 'nur vorher/nachher'}), +{plus_mb:.0f} MB, Teil A {'an' if teil_a else 'aus'}")
        if teil_a and plus_mb > SPEICHER_GRENZE_MB:
            ta_z["aus_seit"] = time.time()
            ta_z["aus_mb"] = round(plus_mb)
        elif teil_a and aus_seit:
            ta_z.pop("aus_seit", None)
            ta_z.pop("aus_mb", None)
        # Zustand ohne Zahlen (sonst neue Meldung bei jeder anderen Zahl), Zahl nur im Text
        speicher = f"Forever-AH Teil A über {SPEICHER_GRENZE_MB} MB Speicher – abgeschaltet" if ta_z.get("aus_seit") else ""
        await _zustand("forever_ah_speicher", speicher, "Forever-AH Teil A: Speicher wieder unter der Grenze, Teil A läuft.",
                       f"Forever-AH Teil A (Absatz-Kennzahlen) braucht beim Abruf +{ta_z.get('aus_mb', 0)} MB Speicher (Grenze {SPEICHER_GRENZE_MB} MB) – "
                       "abgeschaltet, neuer Versuch nach 24 Std. Die Preis-Kennzahlen laufen weiter." if speicher else None)
        state.data["forever_ah"] = res["zustand"]
        state.save()
        problem = ("Forever-AH-Abfrage bei Blizzard: " + ", ".join(res["fehler3"]) + f" – {FEHLER_GRENZE}× oder öfter in Folge fehlerhaft "
                   "(Bot-Protokoll: Zeilen 'Forever-AH')") if res["fehler3"] else ""
        await _zustand("forever_ah", problem, "Forever-AH-Abfrage wieder ok.")
        platz = (f"Forever-AH-Kennzahlen auf dem Server über {MAX_BYTES // 1024 ** 3} GB – es wird nichts mehr gespeichert, bis Platz frei ist."
                 if res["platz_voll"] else "")
        await _zustand("forever_ah_platz", platz, "Forever-AH-Kennzahlen: Platz wieder ok, es wird wieder gespeichert.")
        return "ok"


@tasks.loop(time=LAUF_ZEITEN)
async def forever_loop():
    try:
        await einmal()
    except Exception:  # noqa: BLE001
        log.exception("Forever-AH-Abfrage fehlgeschlagen")
