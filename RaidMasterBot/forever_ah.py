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

import asyncio
import gzip
import http.client
import json
import os
import re
import statistics
import time
from datetime import datetime, timedelta, timezone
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


def kennzahlen(eintraege) -> tuple[int, dict]:
    """(Anzahl Einträge, {item: (min, median, menge, angebote)}). min/median None, wenn kein Angebot einen Stückpreis hat
    (Auktion ohne Sofortkauf). Median je Angebot (ungewichtet), ganzzahlig abgerundet."""
    preise: dict[int, list[int]] = {}
    menge: dict[int, int] = {}
    angebote: dict[int, int] = {}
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
    out = {}
    for iid in angebote:
        v = preise.get(iid)
        out[iid] = (min(v) if v else None, int(statistics.median(v)) if v else None, menge[iid], angebote[iid])
    return n, out


def _stempel(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def schreiben(ordner: str, haus, art: str, snap: datetime, n: int, stats: dict) -> tuple[str, int]:
    """Eine gzip-CSV je Haus/Art/Stand, atomar (erst .tmp, dann umbenennen). Rückgabe (Pfad, Bytes)."""
    tag = os.path.join(ordner, snap.astimezone(timezone.utc).strftime("%Y-%m-%d"))
    os.makedirs(tag, exist_ok=True)
    pfad = os.path.join(tag, f"{_stempel(snap)}-{haus}-{art}.csv.gz")
    zeilen = [f"# forever-ah eu haus={haus} art={art} snapshot={_stempel(snap)} eintraege={n} items={len(stats)}",
              "item;min;median;menge;angebote"]
    for iid in sorted(stats):
        mn, md, mg, an = stats[iid]
        zeilen.append(f"{iid};{'' if mn is None else mn};{'' if md is None else md};{mg};{an}")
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


def abruf(tok: str, rid, haus, suffix: str, lm_alt: str) -> dict:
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
        try:
            n, stats = kennzahlen(ba.iter_eintraege(chunks()))
            fehler = None
        except (ba.FormatFehler, OSError, TimeoutError, http.client.HTTPException) as e:   # IncompleteRead ist kein OSError (Supervisor 05:37)
            n, stats, fehler = None, None, str(e)[:120]
        return {"code": r.status, "lm": lm, "neu": fehler is None, "n": n, "stats": stats, "kb": size[0] // 1024,
                "s": time.time() - t0, "fehler": fehler}


def lauf(cid: str, sec: str, zustand: dict, base: str, now: datetime | None = None, say=print) -> dict:
    """Ein Lauf (läuft im Hintergrund-Thread). `zustand` = {"lm": {schlüssel: Last-Modified}, "folge": {schlüssel: Fehler in Folge}}
    wird kopiert und neu zurückgegeben. Rückgabe: {"zustand", "fehler3": [schlüssel…], "platz_voll": bool, "geschrieben", "geloescht", "bytes"}."""
    now = now or datetime.now(timezone.utc)
    z = {"lm": dict(zustand.get("lm", {})), "folge": dict(zustand.get("folge", {}))}
    ordner = os.path.join(base, ORDNER_NAME)
    os.makedirs(ordner, exist_ok=True)
    geloescht = aufraeumen(ordner, now)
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
            m = abruf(tok, rid, haus, suffix, z["lm"].get(key, ""))
            kb_ds = 0
            if m["code"] in (200, 304) and not m["fehler"]:
                z["folge"][key] = 0
                if m["neu"]:
                    z["lm"][key] = m["lm"]
                    snap = _lm_zeit(m["lm"]) or now
                    if m["n"] and not platz_voll:
                        _, b = schreiben(ordner, haus, kz, snap, m["n"], m["stats"])
                        kb_ds = b // 1024
                        belegt += b
                        geschrieben += 1
                        platz_voll = belegt > MAX_BYTES
                say(f"Forever-AH Haus {haus} {art}: {m['code']}, Last-Modified {m['lm']}, "
                    f"{m['n'] if m['n'] is not None else '-'} Einträge, {len(m['stats']) if m['stats'] else '-'} Items, "
                    f"{m['kb']} KB, {m['s']:.1f} s, geschrieben {kb_ds} KB")
            else:
                fehlschlag(key, f"Haus {haus} {art}: Code {m['code']}" + (f", {m['fehler']}" if m["fehler"] else ""))
    fehler3 = sorted(k for k, v in z["folge"].items() if v >= FEHLER_GRENZE)
    say(f"Forever-AH Lauf: {len(hs)} Häuser, {geschrieben} Stände geschrieben, {geloescht} alte gelöscht, Ordner {belegt / 1024 ** 2:.1f} MB"
        + (", PLATZ VOLL – nichts geschrieben" if platz_voll else ""))
    return {"zustand": z, "fehler3": fehler3, "platz_voll": platz_voll, "geschrieben": geschrieben, "geloescht": geloescht, "bytes": belegt}


# ------------------------------------------------------------------ Bot-Teil (asynchron) ------------------------------------------------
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
        res = await asyncio.to_thread(lauf, cid, sec, alt, BASE, None, lambda t: log.info(bac.redact(t, cid, sec)))
        state.data["forever_ah"] = res["zustand"]
        state.save()
        problem = ("Forever-AH-Abfrage bei Blizzard: " + ", ".join(res["fehler3"]) + f" – {FEHLER_GRENZE}× oder öfter in Folge fehlerhaft "
                   "(Bot-Protokoll: Zeilen 'Forever-AH')") if res["fehler3"] else ""
        await _zustand("forever_ah", problem, "Forever-AH-Abfrage wieder ok.")
        platz = (f"Forever-AH-Kennzahlen auf dem Server über {MAX_BYTES // 1024 ** 3} GB – es wird nichts mehr gespeichert, bis Platz frei ist."
                 if res["platz_voll"] else "")
        await _zustand("forever_ah_platz", platz, "Forever-AH-Kennzahlen: Platz wieder ok, es wird wieder gespeichert.")
        return "ok"


@tasks.loop(minutes=15)
async def forever_loop():
    try:
        await einmal()
    except Exception:  # noqa: BLE001
        log.exception("Forever-AH-Abfrage fehlgeschlagen")
