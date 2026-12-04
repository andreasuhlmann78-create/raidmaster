"""MARKT-ALLE, Messung vor dem Bau (Auftrag 04.12. 16:57): welche AHledger-Märkte haben Daten, wie gross ist die Preistabelle, wie lange dauert der
Abruf, wie alt ist der Stand. Läuft EINMAL von Hand im Job-Repo (Vorlage maerkte-messen.yml) – nie im Uploader, nie stündlich.

Abrufe (alle gezählt und im Protokoll): 1× GET /v1/markets + je Markt 1× GET /v1/pricetable/{markt}; höchstens MAX_TABELLEN (40).
forever.pvp.horde.eu wird NICHT geholt (MM-DOPPEL, holt der Job stündlich). Start zur Minute 10–25 wird abgelehnt (kein Abruf).
Pause PAUSE Sek. zwischen zwei Abrufen (Grenze ohne Schlüssel ab 10.12.: 30/Min.). Ohne API-Schlüssel (Bedingung AHledger), User-Agent mit App
und Version. Bei 429/503: Retry-After ≤ 120 Sek. -> abwarten, dann EIN neuer Versuch; Retry-After > 120 Sek., fehlend oder erneut 429/503 ->
KEIN weiterer Versuch, Markt "gebremst" (MM-RETRY).
Gespeichert wird NICHTS (keine Tabelle, kein Verlauf); ausgegeben werden nur Zahlen je Markt: Status, Bytes, Zeilen, Dauer, Alter des Stands.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))

API = "https://api.ahledger.com/v1"
PAUSE = 3.0
MAX_TABELLEN = 40
RETRY_MAX = 120                   # MM-RETRY: Retry-After darüber -> KEIN zweiter Versuch, Markt "gebremst" (Retry-After beachten)
AUSLASSEN = {"forever.pvp.horde.eu"}   # MM-DOPPEL: holt der Job ohnehin stündlich (:16) – Grösse aus dem Zweig "ahledger"
SPERR_MINUTEN = range(10, 26)     # MM-DOPPEL: nicht zur Minute 10–25 laufen (Nähe zum stündlichen Abruf :16)


def _get(url: str, ua: str, timeout: int = 60):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Encoding": "identity"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), b""


def markt_ids(body: bytes) -> list[str]:
    """Markt-Kennungen aus /v1/markets (Form laut Doku: forever.<regelsatz>.<fraktion>.<region>). Robust gegen Liste oder {"markets": [...]}."""
    data = json.loads(body.decode("utf-8"))
    rows = data.get("markets", data) if isinstance(data, dict) else data
    out = []
    for r in rows or []:
        mid = r if isinstance(r, str) else (r.get("id") or r.get("market") or r.get("slug") or "")
        mid = str(mid).replace("/", ".")
        if mid.count(".") == 3:
            out.append(mid)
    return sorted(set(out))


def kopf(body: bytes, mid: str) -> tuple[int, int]:
    """(Stand, Datenzeilen) – Kopf "AHL1|<markt mit />|<Unixzeit>|<Zeilen>" wie fremd.parse_table, aber für JEDEN Markt; Zeilenzahl nachgezählt."""
    lines = body.decode("ascii", "replace").strip("\n").split("\n")
    f = lines[0].split("|")
    if len(f) != 4 or f[0] != "AHL1" or f[1] != mid.replace(".", "/"):
        raise ValueError("Kopfzeile ungültig")
    if int(f[3]) != len(lines) - 1:
        raise ValueError(f"Zeilenzahl {int(f[3])} ≠ {len(lines) - 1}")
    return int(f[2]), len(lines) - 1


def run(get=_get, sleep=time.sleep, clock=time.time, log=print, version="messung") -> dict:
    ua = f"RaidMasterUploader/{version} (AHSentinel; Messung Märkte)"
    abrufe = 0
    t0 = clock()
    if int(t0 // 60) % 60 in SPERR_MINUTEN:
        log(f"Märkte: Start zur Minute {int(t0 // 60) % 60} abgelehnt (10–25 = Nähe zum stündlichen Abruf) – 0 Abrufe. Später erneut starten.")
        return {"abrufe": 0, "maerkte": {}, "abgelehnt": True}
    st, _h, body = get(f"{API}/markets", ua)
    abrufe += 1
    if st != 200:
        log(f"Märkte: /v1/markets antwortet {st} – Abbruch (1 Abruf).")
        return {"abrufe": abrufe, "maerkte": {}}
    ids = markt_ids(body)
    log(f"Märkte: {len(ids)} Kennungen in /v1/markets ({len(body)} Byte, {clock() - t0:.1f} s).")
    erg = {}
    for mid in ids[:MAX_TABELLEN]:
        if mid in AUSLASSEN:
            erg[mid] = {"status": "ausgelassen"}
            log(f"Märkte: {mid}: ausgelassen (holt der Job stündlich – Grösse aus dem Zweig \"ahledger\").")
            continue
        sleep(PAUSE)
        t1 = clock()
        st, h, body = get(f"{API}/pricetable/{mid}", ua)
        abrufe += 1
        gebremst = False
        if st in (429, 503):
            try:
                warte = int(str(h.get("Retry-After") or "").strip())
            except ValueError:
                warte = -1                                                     # fehlend/Datum -> nicht raten, nicht wiederholen
            if 0 <= warte <= RETRY_MAX:
                sleep(warte)
                t1 = clock()
                st, h, body = get(f"{API}/pricetable/{mid}", ua)
                abrufe += 1
            gebremst = st in (429, 503)
        z = {"status": st, "bytes": len(body), "sek": round(clock() - t1, 2)}
        if gebremst:
            z["gebremst"] = True
        if st == 200:
            try:
                stand, zeilen = kopf(body, mid)
                z.update({"zeilen": zeilen, "alter_min": round((clock() - stand) / 60)})
            except ValueError as e:
                z["fehler"] = str(e)[:80]
        erg[mid] = z
        log(f"Märkte: {mid}: Status {st}, {z['bytes']} Byte, {z.get('zeilen', '-')} Zeilen, {z['sek']} s, Alter {z.get('alter_min', '-')} Min.")
    mit = [m for m, z in erg.items() if z.get("zeilen")]
    log(f"Märkte: Abrufe {abrufe}; mit Daten {len(mit)}; Summe {sum(erg[m]['bytes'] for m in mit)} Byte; "
        f"Dauer gesamt {clock() - t0:.0f} s.")
    return {"abrufe": abrufe, "maerkte": erg}


if __name__ == "__main__":
    r = run(version=os.environ.get("UPLOADER_VERSION", "messung"))
    sys.exit(0 if r["maerkte"] or r.get("abgelehnt") else 1)
