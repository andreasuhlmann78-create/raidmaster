"""FOREVER-STUENDLICH (Auftrag Supervisor 18.12.2026 05:20, Entscheid des Nutzers 05:18: "ich will, dass die Messungen stündlich wiederholt
werden, und es muss abgeklärt werden, wie wir die Daten verwenden dürfen"), ab Bot 1.5.214.

Was:   Alle 15 Minuten fragt der Bot die Forever-Auktionshäuser EU bei Blizzard ab (dynamic-forever-eu, Rulesets – Werkzeug W4-FOREVER,
       blizzard_alle.py). Mit If-Modified-Since: Blizzard antwortet 304, solange kein neuer Stand da ist; geladen wird nur ein neuer Stand
       (gemessen 18.12.: Blizzard erneuert etwa stündlich). So entsteht je Haus etwa ein Stand pro Stunde, ohne eine Stunde zu verpassen.
Speichern: NUR KENNZAHLEN, keine Rohdaten: je Haus, Art (Auktionen/Waren) und Item: Min-Stückpreis, Median-Stückpreis, Menge gesamt,
       Anzahl Angebote; dazu die Snapshot-Zeit (Last-Modified). Eine kleine gzip-CSV je Haus/Art/Stand in data/forever_ah/<Datum>/ – nur auf
       dem Server (data/ wird vom Update nie angefasst, von keiner Sicherung kopiert, nie ins Repo, nie in Discord).
Grenzen: seit 1.5.222 KEINE Altersgrenze mehr (FOREVER-AUFBEWAHRUNG1, Nutzung geklärt). Platz-Wächter nach freiem Platz auf dem Datenträger:
       unter FREI_HALT nichts mehr schreiben (nichts löschen), 1 Meldung, Entwarnung wenn wieder Platz; Vorwarnung, wenn der Platz < 30 Tage reicht.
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
from kern import BASE, cfg, log, state

REGION = "eu"
MAX_TAGE = 30                       # nur noch für die Verzug-Tagesdateien (reine Zählung)
# FOREVER-AUFBEWAHRUNG1 (Entscheid Nutzer 22.12. 06:07, ab 1.5.222): Kennzahlen-Dateien werden NICHT mehr nach Alter gelöscht.
# Statt der 30-Tage- und der 2-GB-Grenze gilt eine Grenze nach FREIEM PLATZ auf dem Datenträger des Ordners:
#   frei < FREI_HALT          -> keine neuen Dateien, 1 Meldung, nichts wird gelöscht; weiter, sobald wieder Platz da ist (nie Absturz bei voller Platte)
#   Vorrat < FREI_WARN_TAGE   -> 1 Vorwarnung "reicht noch etwa N Tage" (N = (frei − FREI_HALT) / mittlere MB je vollem Tag im Ordner)
FREI_HALT = 6 * 1024 ** 3           # unter der Warnschwelle des Platten-Wächters (8 GB): erst warnt der Wächter, dann hält Forever-AH an
FREI_WARN_TAGE = 30
FEHLER_GRENZE = 3
ORDNER_NAME = os.path.join("data", "forever_ah")
# FOREVER-ORDNER1 (Supervisor 19.12. 08:26): Kennzahlen-Dateien in einen eigenen Ordner ausserhalb /opt/raidmaster, den der Runner (Gruppe gsrunner)
# lesen darf: Eigentümer raidmaster, Gruppe gsrunner, 2750 (setgid -> neue Dateien bekommen Gruppe gsrunner), Dateien 640. Legt Homezugriff an.
# Einstellung "forever_ordner" in der Bot-Einstellung (nur gelesen), Standard /var/lib/gs-forever. Fehlt der Ordner oder ist er nicht beschreibbar:
# Rückfall data/forever_ah + 1 Meldung. ID-Liste (data/forever_ah_ids) und Verzug (data/forever_ah/verzug) bleiben in data/ – nicht für den Job.
# Beim Wechsel werden die vorhandenen Kennzahlen-Dateien aus data/forever_ah in den neuen Ordner übernommen (neu geschrieben, damit sie Gruppe und
# Rechte des Ordners bekommen, dann alt gelöscht). Der Platz-Wächter gilt für den benutzten Ordner; im alten werden nur .tmp und leere Ordner aufgeräumt.
ORDNER_STANDARD = "/var/lib/gs-forever"
DATEI_RECHTE = 0o640
_DATEI_RE = re.compile(r"^(\d{8}T\d{6}Z)-(\w+)-([aw])\.csv\.gz$")
ARTEN = (("a", "Auktionen", ""), ("w", "Waren", "/commodities"))

# ---- FOREVER-PREIS1 Teil A (Bot, Freigabe Supervisor 18.12. 23:31, Plan RaidMaster 2026-12-18-2323) ------------------------------------
# Zusätzliche Kennzahlen je Item, als NEUE SPALTEN HINTEN in derselben CSV (die ersten 5 Spalten bleiben gleich, alte Leser unverändert):
#   median_stueck  unterer mengengewichteter Median: kleinster Stückpreis, bei dem die kumulierte Stückzahl >= ceil(T/2) erreicht (T = Stück mit Preis)
#   p15            dasselbe innerhalb der günstigsten k = ceil(0,15 × T) Stück (mindestens 1): Stückpreis an Stelle ceil(k/2)
#   weg_q          Stück verschwundener Angebote, deren Restlaufzeit-Klasse im Vorstand nicht ablaufen KONNTE: Untergrenze der Klasse > echter
#                  Abstand der zwei Stände (Bedingung 9, Supervisor 19.12. 01:00) – also verkauft ODER abgebrochen                    (SCHÄTZUNG)
#   weg_ablauf_q   Stück verschwundener Angebote der übrigen Klassen (Ablauf möglich)                                                  (SCHÄTZUNG)
#   teil_q         Mengenabnahme bei gleicher Angebots-id (Teilverkauf, v. a. Waren)                                                  (SCHÄTZUNG)
#   menge_ohne_sk  Stück ohne Sofortkauf (in "menge" enthalten, NICHT in min/median/median_stueck/p15)
# Klassen-Untergrenzen (warcraft.wiki.gg GetAuctionItemTimeLeft / C_AuctionHouse.GetTimeLeftBandInfo; wowprogramming): SHORT < 30 Min.,
#   MEDIUM 30 Min.–2 Std., LONG 2–12 Std., VERY_LONG > 12 Std. -> Untergrenzen 0 / 30 Min. / 2 Std. / 12 Std.
#   Bei 1 Std. Abstand zählen LONG + VERY_LONG, bei 2 Std. (Stand ausgefallen) ebenfalls (2 Std. > 1:59:37), ab 12 Std. keine Klasse mehr.
# Der Abstand steht im Kopf jeder Datei (vorstand=, abstand_s=, zaehlt=), damit Teil B je Stunde umrechnen kann. Ein Paar mit grossem Abstand
#   wird NICHT verworfen (Bedingung 9). Leer (nicht 0) sind weg_q/weg_ablauf_q/teil_q nur ohne Vorstand (erster Stand, ID-Liste fehlt/kaputt)
#   oder wenn keine Klasse zählen kann (Abstand >= 12 Std.; dann auch teil_q leer, Paar nicht vergleichbar).
# Items, die im Vorstand standen und jetzt ganz fehlen, bekommen eine Zeile mit menge 0 und ihren weg-Werten.
# ID-Liste des letzten Stands je Haus/Art: data/forever_ah_ids/<haus>-<a|w>.ids.gz – id, Item, Menge, Restlaufzeit-Klasse, Stückpreis (ab 1.5.223),
#   bei jedem neuen Stand ersetzt (= immer nur der letzte Stand); älter als 13 Std. löscht jeder Lauf (danach zählt keine Klasse mehr).
IDS_NAME = os.path.join("data", "forever_ah_ids")
IDS_MAX_ALTER = 13 * 3600
SPEICHER_GRENZE_MB = 300
TEIL_A_PAUSE_S = 24 * 3600
TL_CODE = {"SHORT": 1, "MEDIUM": 2, "LONG": 3, "VERY_LONG": 4}
KLASSE_MIN_S = {0: 0, 1: 0, 2: 30 * 60, 3: 2 * 3600, 4: 12 * 3600}       # Code -> Untergrenze Restzeit in s (0 = unbekannt: zählt nie)
KLASSE_NAME = {1: "SHORT", 2: "MEDIUM", 3: "LONG", 4: "VERY_LONG"}
SPALTEN_A = "median_stueck;p15;weg_q;weg_ablauf_q;teil_q;menge_ohne_sk;weg_min;weg_median_stueck;weg_max"
# DC-WEGPREIS1 (1.5.223): weg_min / weg_median_stueck / weg_max = Stückpreise (Kupfer) der in weg_q gezählten Angebote mit Sofortkauf
#   (verschwunden, Restlaufzeit-Klasse konnte nicht ablaufen – "wahrscheinlich verkauft", SCHÄTZUNG). weg_median_stueck = unterer
#   mengengewichteter Median (wie median_stueck). Leer, wenn weg_q leer ist oder keines dieser Angebote einen Sofortkauf hatte.


def zaehlende_klassen(abstand_s: float) -> set:
    """Klassen-Codes, deren Untergrenze > Abstand ist (können zwischen den Ständen nicht abgelaufen sein)."""
    return {c for c, u in KLASSE_MIN_S.items() if c and u > abstand_s}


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


ID_FORMAT = 2               # DC-WEGPREIS1 (1.5.223): + Stückpreis je Angebot; Item/Menge/Preis als 4-Byte-Zahl (vorher 8) -> 21 statt 25 Byte
_U32 = 2 ** 32 - 1


class IdListe:
    """Kompakte ID-Liste eines Stands (array statt dict): id (8 Byte), Item (4), Menge (4), Restlaufzeit-Klasse (1), Stückpreis in Kupfer (4,
    0 = kein Sofortkauf; über 4'294'967'295 Kupfer = 429'496 Gold wird auf diesen Wert begrenzt) = 21 Byte je Angebot."""

    def __init__(self):
        self.id, self.item, self.q = array.array("Q"), array.array("I"), array.array("I")
        self.tl, self.p = array.array("B"), array.array("I")

    def add(self, aid, item, q, tl, preis=None):
        if isinstance(aid, int) and aid >= 0 and isinstance(item, int) and 0 <= item <= _U32:
            self.id.append(aid)
            self.item.append(item)
            self.q.append(max(0, min(q, _U32)))
            self.tl.append(TL_CODE.get(tl, 0))
            self.p.append(max(0, min(preis, _U32)) if isinstance(preis, int) else 0)

    def _arrays(self):
        return (self.id, self.item, self.q, self.tl, self.p)

    def sortiert(self) -> "IdListe":
        idx = sorted(range(len(self.id)), key=self.id.__getitem__)
        o = IdListe()
        for quelle, ziel in zip(self._arrays(), o._arrays()):
            ziel.extend(quelle[i] for i in idx)
        return o

    def __len__(self):
        return len(self.id)


def ids_schreiben(ordner: str, haus, art: str, snap: datetime, ids: IdListe) -> int:
    os.makedirs(ordner, exist_ok=True)
    pfad = os.path.join(ordner, f"{haus}-{art}.ids.gz")
    kopf = json.dumps({"v": ID_FORMAT, "haus": str(haus), "art": art, "snap": _stempel(snap), "n": len(ids),
                       "isz": [a.itemsize for a in ids._arrays()]}) + "\n"
    tmp = pfad + ".tmp"
    with gzip.open(tmp, "wb", compresslevel=6) as f:
        f.write(kopf.encode())
        for a in ids._arrays():
            f.write(a.tobytes())
    os.replace(tmp, pfad)
    return os.path.getsize(pfad)


def ids_lesen(ordner: str, haus, art: str):
    """(snap, IdListe sortiert) oder (None, None) bei fehlender/kaputter Datei oder ALTEM Format (v1 ohne Preise, bis 1.5.222):
    dann gibt es für genau einen Stand keinen Vorstand (weg-Spalten leer), danach wieder."""
    pfad = os.path.join(ordner, f"{haus}-{art}.ids.gz")
    try:
        with gzip.open(pfad, "rb") as f:
            kopf = json.loads(f.readline().decode())
            rest = f.read()
        ids = IdListe()
        n, pos = kopf["n"], 0
        if kopf.get("v") != ID_FORMAT or len(kopf.get("isz", [])) != len(ids._arrays()):
            return None, None
        for a, sz in zip(ids._arrays(), kopf["isz"]):
            if a.itemsize != sz:
                return None, None
            a.frombytes(rest[pos:pos + n * sz])
            pos += n * sz
        if kopf.get("haus") != str(haus) or kopf.get("art") != art or len(ids.p) != n or pos != len(rest):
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


def absatz(vor: IdListe, jetzt: IdListe, zaehlt: set | None = None, weg_preise: dict | None = None) -> tuple[dict, dict, dict]:
    """Beide nach id sortiert. -> (weg_q, weg_ablauf_q, teil_q) je Item. Zusammenlauf in einem Durchgang.
    zaehlt = Klassen-Codes für weg_q (Standard: alle ausser SHORT, nur für Werkzeug-Tests).
    weg_preise (DC-WEGPREIS1): wird gefüllt mit {item: [(stückpreis, stück)]} der in weg_q gezählten Angebote mit Sofortkauf."""
    if zaehlt is None:
        zaehlt = {2, 3, 4}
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
            zaehlt_weg = vor.tl[i] in zaehlt
            ziel = weg if zaehlt_weg else kurz
            ziel[it] = ziel.get(it, 0) + vor.q[i]
            if zaehlt_weg and weg_preise is not None and vor.p[i] > 0 and vor.q[i] > 0:
                weg_preise.setdefault(it, []).append((vor.p[i], vor.q[i]))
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
            extra["ids"].add(a.get("id"), iid, q, a.get("time_left"), p)
    out = {}
    for iid in angebote:
        v = preise.get(iid)
        out[iid] = (min(v) if v else None, int(statistics.median(v)) if v else None, menge[iid], angebote[iid])
    return n, out


def _stempel(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def schreiben(ordner: str, haus, art: str, snap: datetime, n: int, stats: dict, teil_a: dict | None = None,
              kopf_a: str = "") -> tuple[str, int]:
    """Eine gzip-CSV je Haus/Art/Stand, atomar (erst .tmp, dann umbenennen). Rückgabe (Pfad, Bytes).
    teil_a = {item: (median_stueck, p15, weg_q, weg_ablauf_q, teil_q, menge_ohne_sk, weg_min, weg_median_stueck, weg_max)} -> neue Spalten hinten (None = leer).
    kopf_a = Zusatz für die Kopfzeile (Vorstand, Abstand, zählende Klassen)."""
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
                  f"{kopf_a} · Daten: Blizzard Entertainment · weg_q/weg_ablauf_q/teil_q = Schätzung",
                  "item;min;median;menge;angebote;" + SPALTEN_A]
    for iid in sorted(set(stats) | set(teil_a or {})):
        mn, md, mg, an = stats.get(iid, (None, None, 0, 0))
        z = f"{iid};{f(mn)};{f(md)};{mg};{an}"
        if teil_a is not None:
            z += ";" + ";".join(f(v) for v in teil_a.get(iid, (None,) * 9))
        zeilen.append(z)
    tmp = pfad + ".tmp"
    with gzip.open(tmp, "wt", encoding="utf-8", compresslevel=6) as f:
        f.write("\n".join(zeilen) + "\n")
    os.chmod(tmp, DATEI_RECHTE)
    os.replace(tmp, pfad)
    return pfad, os.path.getsize(pfad)


def ziel_ordner(einstellung: str | None) -> tuple[str | None, str]:
    """(Ordner oder None = Rückfall, Grund). Beschreibbar heisst: Ordner vorhanden, Schreiben + Betreten erlaubt. Der Bot legt ihn NICHT an
    (Rechte und Gruppe setzt Homezugriff; ein selbst angelegter Ordner hätte die falsche Gruppe)."""
    p = einstellung or ORDNER_STANDARD
    if not os.path.isdir(p):
        return None, f"{p} fehlt"
    if not os.access(p, os.W_OK | os.X_OK):
        return None, f"{p} nicht beschreibbar"
    return p, "ok"


def uebernehmen(alt: str, neu: str) -> int:
    """Kennzahlen-Dateien aus alt in neu übernehmen (neu schreiben -> Gruppe/Rechte des neuen Ordners), dann alt löschen. Nur Dateien mit dem
    Namensmuster; Verzug und Fremdes bleiben. Rückgabe: Anzahl."""
    if not os.path.isdir(alt) or os.path.realpath(alt) == os.path.realpath(neu):
        return 0
    n = 0
    for tag in sorted(os.listdir(alt)):
        tp = os.path.join(alt, tag)
        if not os.path.isdir(tp):
            continue
        for name in sorted(os.listdir(tp)):
            if _snap_aus_name(name) is None:
                continue
            ziel_tag = os.path.join(neu, tag)
            os.makedirs(ziel_tag, exist_ok=True)
            ziel = os.path.join(ziel_tag, name)
            if not os.path.exists(ziel):
                with open(os.path.join(tp, name), "rb") as fa, open(ziel + ".tmp", "wb") as fb:
                    fb.write(fa.read())
                os.chmod(ziel + ".tmp", DATEI_RECHTE)
                os.replace(ziel + ".tmp", ziel)
            os.remove(os.path.join(tp, name))
            n += 1
        if not os.listdir(tp):
            os.rmdir(tp)
    return n


def _snap_aus_name(name: str) -> datetime | None:
    m = _DATEI_RE.match(name)
    if not m:
        return None
    return datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)


def aufraeumen(ordner: str, now: datetime, max_tage: int | None = None) -> int:
    """Löscht liegen gebliebene .tmp (> 1 Std.) und leere Tages-Ordner. Nach Alter nur, wenn max_tage gesetzt ist – für die Kennzahlen
    seit 1.5.222 NICHT mehr (FOREVER-AUFBEWAHRUNG1). Rückgabe: Anzahl gelöschter Dateien."""
    if not os.path.isdir(ordner):
        return 0
    grenze = now - timedelta(days=max_tage) if max_tage is not None else None
    weg = 0
    for tag in sorted(os.listdir(ordner)):
        tp = os.path.join(ordner, tag)
        if not os.path.isdir(tp):
            continue
        for name in os.listdir(tp):
            p = os.path.join(tp, name)
            snap = _snap_aus_name(name)
            alt_tmp = name.endswith(".tmp") and time.time() - os.path.getmtime(p) > 3600
            if (grenze is not None and snap is not None and snap < grenze) or alt_tmp:
                os.remove(p)
                weg += 1
        if not os.listdir(tp):
            os.rmdir(tp)
    return weg


def _frei(pfad: str) -> int:
    """Freie Bytes für normale Benutzer auf dem Datenträger von pfad (statvfs). Fehler -> sehr gross (nie fälschlich anhalten)."""
    try:
        st = os.statvfs(pfad)
        return st.f_bavail * st.f_frsize
    except OSError:
        return 1 << 62


def mb_je_tag(ordner: str, heute: str) -> float | None:
    """Mittlere MB je VOLLEM Tag (Tages-Ordner ausser heute). Keiner -> None."""
    if not os.path.isdir(ordner):
        return None
    summe, tage = 0, 0
    for tag in os.listdir(ordner):
        tp = os.path.join(ordner, tag)
        if not os.path.isdir(tp) or tag == heute or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", tag):
            continue
        n = groesse(tp)
        if n:
            summe += n
            tage += 1
    return summe / tage / 1024 ** 2 if tage else None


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


def teil_a_rechnen(ids_ordner: str, haus, kz: str, snap: datetime, stats: dict, extra: dict) -> tuple[dict, str, str]:
    """Neue Spalten je Item + ID-Liste ersetzen. Rückgabe ({item: 6er-Tupel}, Text fürs Protokoll, Zusatz für den Datei-Kopf)."""
    jetzt = extra["ids"].sortiert()
    extra["ids"] = None
    v_snap, vor = ids_lesen(ids_ordner, haus, kz)
    abstand = (snap - v_snap).total_seconds() if vor is not None else None
    zaehlt = zaehlende_klassen(abstand) if abstand is not None and abstand > 0 else set()
    gueltig = bool(zaehlt)
    weg_preise: dict = {}
    weg, ablauf, teil = absatz(vor, jetzt, zaehlt, weg_preise) if gueltig else ({}, {}, {})
    del vor
    ids_schreiben(ids_ordner, haus, kz, snap, jetzt)
    out = {}
    for iid in set(stats) | set(weg) | set(ablauf) | set(teil):
        ms, p15 = median_stueck_p15(extra["paare"].get(iid, []))
        wp = sorted(weg_preise.get(iid, []))
        if wp:
            wt = sum(q for _, q in wp)
            wmin, wmed, wmax = wp[0][0], _gew_median(wp, (wt + 1) // 2), wp[-1][0]
        else:
            wmin = wmed = wmax = None
        out[iid] = (ms, p15, weg.get(iid, 0) if gueltig else None, ablauf.get(iid, 0) if gueltig else None,
                    teil.get(iid, 0) if gueltig else None, extra["ohne_sk"].get(iid, 0), wmin, wmed, wmax)
    kl = ",".join(KLASSE_NAME[c] for c in sorted(zaehlt)) or "-"
    if gueltig:
        kopf = f" vorstand={_stempel(v_snap)} abstand_s={int(abstand)} zaehlt={kl}"
        txt = (f"Vorstand {_stempel(v_snap)} (Abstand {abstand / 3600:.2f} Std., zählt {kl}), weg {sum(weg.values())} St., "
               f"weg_ablauf {sum(ablauf.values())} St., teil {sum(teil.values())} St.")
    elif abstand is None:
        kopf, txt = " vorstand=- abstand_s=- zaehlt=-", "kein Vorstand (weg-Spalten leer)"
    else:
        kopf = f" vorstand={_stempel(v_snap)} abstand_s={int(abstand)} zaehlt=-"
        txt = f"Vorstand {_stempel(v_snap)}, Abstand {abstand / 3600:.2f} Std. – keine Klasse kann zählen (weg-Spalten leer)"
    return out, txt, kopf

# ---- FOREVER-VERZUG1 (Supervisor 19.12. 00:01): wie aktuell liefert Blizzard? Nur Zählung, keine Preise ---------------------------------
# Je Haus/Art: Last-Modified des neuesten Stands, Alter beim Lauf (Lauf-Zeit − Last-Modified), Stunden des UTC-Tages ohne neuen Stand.
# Tageswechsel (UTC): Tageszeile im Protokoll + data/forever_ah/verzug/<Datum>.txt (nur Zahlen, 30 Tage). Ein Stand zählt zu der Stunde seines
# Last-Modified. Abgedeckt ist der Tag ab dem ersten Lauf des Tages (Neustart/Bot-Start mitten im Tag -> "ab HH:MM").
# Meldung: ein Haus/Art, dessen letzter Stand Einträge hatte, ist beim Lauf > 3 Std. alt (1 Meldung, Entwarnung bei Erholung).
VERZUG_ORDNER = "verzug"
VERZUG_GRENZE_S = 3 * 3600


def verzug_tag_abschliessen(v: dict, ordner: str, say) -> str | None:
    """Schreibt die Tagesdatei für v["tag"] und gibt die Tageszeile zurück (None, wenn nichts zu schreiben)."""
    if not v.get("tag") or not v.get("max"):
        return None
    ab_h = int(v.get("ab", "00:00")[:2])
    stunden = 24 - ab_h
    teile = []
    zeilen = [f"# forever-ah verzug eu tag={v['tag']} abgedeckt_ab={v.get('ab', '00:00')} UTC · Daten: Blizzard Entertainment",
              "haus_art;staende;stunden_abgedeckt;stunden_ohne_stand;laengster_verzug_s"]
    for key in sorted(v["max"], key=lambda k: (len(k), k)):
        hs = {h for h in v.get("h", {}).get(key, []) if h >= ab_h}
        ohne = stunden - len(hs)
        zeilen.append(f"{key};{len(hs)};{stunden};{ohne};{int(v['max'][key])}")
        teile.append(f"{key} {len(hs)}/{stunden} (längster Verzug {v['max'][key] / 3600:.1f} Std.)")
    vo = os.path.join(ordner, VERZUG_ORDNER)
    os.makedirs(vo, exist_ok=True)
    pfad = os.path.join(vo, f"{v['tag']}.txt")
    with open(pfad + ".tmp", "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen) + "\n")
    os.replace(pfad + ".tmp", pfad)
    zeile = f"Forever-AH Tag {v['tag']} (ab {v.get('ab', '00:00')} UTC): " + ", ".join(teile)
    say(zeile)
    return zeile


def verzug_aufraeumen(ordner: str, now: datetime, max_tage: int = MAX_TAGE) -> int:
    vo = os.path.join(ordner, VERZUG_ORDNER)
    if not os.path.isdir(vo):
        return 0
    grenze = (now - timedelta(days=max_tage)).date()
    weg = 0
    for name in os.listdir(vo):
        try:
            d = datetime.strptime(name[:10], "%Y-%m-%d").date()
        except ValueError:
            continue
        if d < grenze:
            os.remove(os.path.join(vo, name))
            weg += 1
    return weg


def lauf(cid: str, sec: str, zustand: dict, base: str, now: datetime | None = None, say=print, teil_a: bool = False,
         ziel: str | None = None) -> dict:
    """Ein Lauf (läuft im Hintergrund-Thread). `zustand` = {"lm": {schlüssel: Last-Modified}, "folge": {schlüssel: Fehler in Folge}}
    wird kopiert und neu zurückgegeben. Rückgabe: {"zustand", "fehler3": [schlüssel…], "platz_voll": bool, "geschrieben", "geloescht", "bytes"}."""
    now = now or datetime.now(timezone.utc)
    z = {"lm": dict(zustand.get("lm", {})), "folge": dict(zustand.get("folge", {})),
         "verzug": json.loads(json.dumps(zustand.get("verzug", {}))), "daten": dict(zustand.get("daten", {}))}
    v = z["verzug"]
    data_ordner = os.path.join(base, ORDNER_NAME)          # Verzug (und Rückfall für die Kennzahlen)
    os.makedirs(data_ordner, exist_ok=True)
    ordner = ziel or data_ordner                            # Kennzahlen-Dateien (FOREVER-ORDNER1)
    uebernommen = uebernehmen(data_ordner, ordner) if ordner != data_ordner else 0
    if uebernommen:
        say(f"Forever-AH: {uebernommen} Kennzahlen-Dateien aus data/forever_ah in {ordner} übernommen")
    geloescht = aufraeumen(ordner, now)
    if ordner != data_ordner:
        geloescht += aufraeumen(data_ordner, now)
    ids_ordner = os.path.join(base, IDS_NAME)
    ids_aufraeumen(ids_ordner)
    heute = now.strftime("%Y-%m-%d")
    if v.get("tag") != heute:
        if v.get("tag"):
            verzug_tag_abschliessen(v, data_ordner, say)
        v.clear()
        v.update(tag=heute, ab=now.strftime("%H:%M"), h={}, max={})
    geloescht += verzug_aufraeumen(data_ordner, now)
    belegt = groesse(ordner)
    frei = _frei(ordner)
    platz_voll = frei < FREI_HALT
    mb_tag = mb_je_tag(ordner, heute)
    geschrieben = 0
    alter_jetzt = {}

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
                    z["daten"][key] = bool(m["n"])
                    snap = _lm_zeit(m["lm"]) or now
                    if snap.strftime("%Y-%m-%d") == heute:
                        hl = v["h"].setdefault(key, [])
                        if snap.hour not in hl:
                            hl.append(snap.hour)
                    ta, ta_txt, ta_kopf = None, "", ""
                    if teil_a and m.get("extra") is not None:
                        ta, ta_txt, ta_kopf = teil_a_rechnen(ids_ordner, haus, kz, snap, m["stats"], m["extra"])
                        m["extra"] = None
                        ta_txt = " · Teil A: " + ta_txt
                    if (m["n"] or ta) and not platz_voll:
                        _, b = schreiben(ordner, haus, kz, snap, m["n"] or 0, m["stats"] or {}, ta, ta_kopf)
                        kb_ds = b // 1024
                        belegt += b
                        geschrieben += 1
                        frei = _frei(ordner)
                        platz_voll = frei < FREI_HALT
                lm_z = _lm_zeit(z["lm"].get(key, ""))
                if lm_z is not None:
                    alter = max(0.0, (now - lm_z).total_seconds())
                    alter_jetzt[key] = alter
                    v["max"][key] = max(v["max"].get(key, 0), alter)
                say(f"Forever-AH Haus {haus} {art}: {m['code']}, Last-Modified {m['lm']}, "
                    f"{m['n'] if m['n'] is not None else '-'} Einträge, {len(m['stats']) if m['stats'] else '-'} Items, "
                    f"{m['kb']} KB, {m['s']:.1f} s, geschrieben {kb_ds} KB" + (ta_txt if m["neu"] else ""))
            else:
                fehlschlag(key, f"Haus {haus} {art}: Code {m['code']}" + (f", {m['fehler']}" if m["fehler"] else ""))
    fehler3 = sorted(k for k, n in z["folge"].items() if n >= FEHLER_GRENZE)
    verzug3 = {k: a for k, a in alter_jetzt.items() if a > VERZUG_GRENZE_S and z["daten"].get(k)}
    tage_rest = (max(0, frei - FREI_HALT) / 1024 ** 2 / mb_tag) if mb_tag else None
    say(f"Forever-AH Lauf: {len(hs)} Häuser, {geschrieben} Stände geschrieben, {geloescht} gelöscht (nur .tmp), Ordner {belegt / 1024 ** 2:.1f} MB, "
        f"frei {frei / 1024 ** 3:.1f} GB, " + (f"{mb_tag:.1f} MB/Tag, reicht ~{tage_rest:.0f} Tage" if mb_tag else "MB/Tag noch unbekannt")
        + (f", PLATZ: frei unter {FREI_HALT // 1024 ** 3} GB – nichts geschrieben" if platz_voll else ""))
    return {"zustand": z, "fehler3": fehler3, "platz_voll": platz_voll, "geschrieben": geschrieben, "geloescht": geloescht, "bytes": belegt,
            "verzug3": verzug3, "ordner": ordner, "uebernommen": uebernommen, "frei": frei, "mb_tag": mb_tag, "tage_rest": tage_rest}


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


def _jetzt() -> datetime:
    """Lauf-Zeit (UTC); in Tests ersetzbar."""
    return datetime.now(timezone.utc)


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
        ziel, grund = ziel_ordner(cfg.get("forever_ordner") if isinstance(cfg, dict) else None)
        res = await asyncio.to_thread(lauf, cid, sec, alt, BASE, _jetzt(), lambda t: log.info(bac.redact(t, cid, sec)), teil_a, ziel)
        await _zustand("forever_ah_ordner", f"Forever-AH: Ordner für den Job nicht nutzbar ({grund}) – Kennzahlen gehen nach data/forever_ah" if ziel is None else "",
                       "Forever-AH: Kennzahlen gehen wieder in den Ordner für den Job.")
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
        platz = (f"Forever-AH: freier Platz auf dem Server unter {FREI_HALT // 1024 ** 3} GB – es werden keine neuen Kennzahlen gespeichert "
                 "(nichts gelöscht), bis wieder Platz frei ist." if res["platz_voll"] else "")
        await _zustand("forever_ah_platz", platz, "Forever-AH-Kennzahlen: Platz wieder ok, es wird wieder gespeichert.")
        tr = res.get("tage_rest")
        bald = (f"Forever-AH: Platz für Kennzahlen reicht nur noch etwa {FREI_WARN_TAGE} Tage oder weniger"
                if tr is not None and tr < FREI_WARN_TAGE else "")        # bleibt auch bei Halt bestehen (keine falsche Entwarnung)
        await _zustand("forever_ah_platz_bald", bald, "Forever-AH: Platz für Kennzahlen reicht wieder über 30 Tage.",
                       f"Forever-AH: Platz für Kennzahlen reicht bei {res['mb_tag']:.1f} MB/Tag noch etwa {tr:.0f} Tage "
                       f"(frei {res['frei'] / 1024 ** 3:.1f} GB, Halt bei {FREI_HALT // 1024 ** 3} GB). Nichts wird gelöscht – bitte Platz schaffen oder auslagern."
                       if bald else None)
        vz = res.get("verzug3") or {}
        verzug = ("Forever-AH: Blizzard liefert seit über 3 Std. keinen neuen Stand: " + ", ".join(sorted(vz, key=lambda k: (len(k), k)))) if vz else ""
        await _zustand("forever_ah_verzug", verzug, "Forever-AH: Blizzard liefert wieder neue Stände.",
                       verzug + " (" + ", ".join(f"{k} {a / 3600:.1f} Std." for k, a in sorted(vz.items())) + ")" if vz else None)
        return "ok"


@tasks.loop(time=LAUF_ZEITEN)
async def forever_loop():
    try:
        await einmal()
    except Exception:  # noqa: BLE001
        log.exception("Forever-AH-Abfrage fehlgeschlagen")
