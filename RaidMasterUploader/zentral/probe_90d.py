"""VERLAUF-TAGE1 Probe 90d: prüfen, ob AHledger mit unserem Schlüssel range=90d liefert. Genau EIN Abruf, nur lesen.

Von Hand (Job-Repo, workflow_dispatch). Nutzung geklärt. Ablauf:
  * Ohne Schlüssel (Geheimnis AHLEDGER_KEY) kein Abruf – 90d ist ohne Schlüssel nicht vorgesehen.
  * Nie in den Minuten 15–19 UTC einer Stunde (dann ruft der Stunden-Job AHledger): beginnt der Lauf dort, wartet er bis Minute 20.
  * GET https://api.ahledger.com/v1/prices/<markt>/<item>?range=90d mit "Authorization: Bearer <Schlüssel>" (wie historie.py), Wartezeit 75 s.
  * Ablage privat im Daten-Repo, Zweig "probe" (ein Commit ohne Vorgänger, bisherige Dateien bleiben): probe/90d-<markt>-<item>-<Zeit>.json
    {status, zeit, markt, item, bytes, punkte, erster, letzter, abstand_s, schluessel_felder} und bei 200 die Antwort wie geliefert
    probe/90d-<markt>-<item>-<Zeit>.antwort.json.gz. NICHTS davon geht in den Verlauf.
  * Protokoll nur Zahlen und Feldnamen – nie der Schlüssel, nie Item-Namen.
Ergebnis "200 mit Tagespunkten ab vor 04.11." belegt, dass der Nachtrag 04.–19.11. mit 90d geht (eigener Auftrag danach).
"""
from __future__ import annotations

import calendar
import gzip
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import historie  # noqa: E402

ZWEIG = "probe"
RANGE = "90d"
MARKT_RE = re.compile(r"^forever\.[a-z]+\.(alliance|horde)\.eu$")
STANDARD_MARKT = "forever.normal.horde.eu"     # der Markt, dem am meisten Tage fehlen (04.–19.11.)
STANDARD_ITEM = 2589                           # Item mit langer Reihe in allen Märkten (Messung 23.12.)
SPERRE = range(15, 20)                         # Minuten der Stunde, in denen der Stunden-Job AHledger ruft


def _t(s) -> int | None:
    try:
        return calendar.timegm(time.strptime(str(s)[:19], "%Y-%m-%dT%H:%M:%S"))
    except ValueError:
        return None


def auswerten(status: int, body: bytes) -> dict:
    """Kennzahlen einer Antwort: Punkte, erster/letzter Zeitpunkt, Abstand der Punkte, Feldnamen (ohne Werte)."""
    out = {"status": status, "bytes": len(body), "punkte": 0, "erster": None, "letzter": None, "abstand_s": None, "schluessel_felder": []}
    if status != 200:
        return out
    try:
        d = json.loads(body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        out["fehler"] = "kein JSON"
        return out
    out["schluessel_felder"] = sorted(d) if isinstance(d, dict) else []
    s = d.get("series") if isinstance(d, dict) else None
    zeiten = sorted(t for t in (_t(x.get("t")) for x in (s or []) if isinstance(x, dict)) if t is not None)
    if zeiten:
        out.update(punkte=len(zeiten), erster=zeiten[0], letzter=zeiten[-1])
        abst = sorted(b - a for a, b in zip(zeiten, zeiten[1:]))
        out["abstand_s"] = abst[len(abst) // 2] if abst else None
        out["range"] = d.get("range")
    return out


def run(env=None, get=None, sleep=time.sleep, clock=time.time, log=print, api=None) -> str:
    env = os.environ if env is None else env
    key = (env.get("AHLEDGER_KEY") or "").strip()
    if not key:
        log("Probe 90d: Schlüssel fehlt – kein Abruf.")
        return "fehler"
    markt = (env.get("PROBE_MARKT") or STANDARD_MARKT).strip()
    try:
        item = int((env.get("PROBE_ITEM") or str(STANDARD_ITEM)).strip())
    except ValueError:
        log("Probe 90d: Item keine Zahl – kein Abruf.")
        return "fehler"
    if not MARKT_RE.match(markt) or item <= 0:
        log("Probe 90d: Markt oder Item ungültig – kein Abruf.")
        return "fehler"
    if api is None:
        repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
        if not repo or not token:
            log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
            return "fehler"
        api = daten.GitHubAPI(repo, token)
    minute = int(clock() // 60) % 60
    if minute in SPERRE:
        warte = (20 - minute) * 60 - int(clock()) % 60
        log(f"Probe 90d: Minute {minute} – warte {warte} s (Stunden-Job ruft AHledger).")
        sleep(warte)
    import zentral
    kopf = {"User-Agent": f"RaidMasterUploader/{zentral.uploader_version()} (AHSentinel; Preisgeschichte, Probe)", "Accept": "application/json",
            "Authorization": f"Bearer {key}"}
    url = historie.API.format(markt=markt, iid=item, range=RANGE)
    t0 = int(clock())
    try:
        status, _h, body = (get or historie.http_get_hist)(url, kopf)
    except Exception as e:  # noqa: BLE001 – Netzfehler: nichts gemerkt
        log(f"Probe 90d: Abruf fehlgeschlagen ({type(e).__name__}) – nichts abgelegt.")
        return "fehler"
    body = body or b""
    erg = auswerten(int(status), body)
    erg.update(zeit=t0, markt=markt, item=item, range_gefragt=RANGE)
    name = f"probe/90d-{markt}-{item}-{t0}"
    dateien = {f"{name}.json": json.dumps(erg, sort_keys=True, indent=1).encode("utf-8")}
    if int(status) == 200:
        dateien[f"{name}.antwort.json.gz"] = gzip.compress(body, mtime=0)
    head = api.head(ZWEIG)
    files = {e.get("path"): e.get("sha") for e in api.tree(head)} if head else {}
    entries = dict(files)
    for p, d in dateien.items():
        entries[p] = api.blob(d)
    base = api.tree_of.get(head) if head else None
    tree = api.make_tree(entries, base=base, old=files if base else None)
    commit = api.commit("Probe 90d (ohne Vorgänger)", tree)
    if head:
        api.set_ref(ZWEIG, commit)
    elif not api.create_ref(ZWEIG, commit):
        api.set_ref(ZWEIG, commit)
    tag = (lambda t: time.strftime("%d.%m.%Y", time.gmtime(t)) if t else "-")
    log(f"Probe 90d: HTTP {status}, {erg['bytes']} Bytes, {erg['punkte']} Punkte, erster {tag(erg['erster'])}, letzter {tag(erg['letzter'])}, "
        f"Abstand {erg['abstand_s']} s, range {erg.get('range')}, Felder {','.join(erg['schluessel_felder'])}. Abgelegt im Zweig \"{ZWEIG}\".")
    return "fertig" if int(status) in (200, 403, 404) else "fehler"


if __name__ == "__main__":
    sys.exit(0 if run() == "fertig" else 1)
