"""ARCHIV-ZENTRAL1 (Entscheid Nutzer 19.12. 10:57 "ich will den job automatisieren wie bei ahl"; Auftrag Supervisor 19.12.): das Archiv entsteht jede
Stunde auf dem Server aus den schon hochgeladenen AHSentinel.lua im PRIVATEN Daten-Repo – unabhängig vom Uploader-PC und vom /reload.

  * Dieselbe Logik wie der Uploader (archiv.py: Sprung-Leser, Whitelist, Kürzel, Vereinigung, nie löschen, Commit mit Vorgänger, Vorspulen + neuer
    Versuch) – EINE Quelle, kein zweiter Code. Uploader 2.3.47 bleibt als Rückfall; beide schreiben dieselbe Vereinigung -> gleiche Bytes, kein leerer
    Commit, keine doppelte Zeile (Schlüssel je Eintrag).
  * Quelle: Zweig main des Daten-Repos, Dateien aktuell/<Rechner>/<spiel>/<konto-xxxxxxxx>/AHSentinel.lua.gz. Nur Dateien, deren Stand (sha) seit dem
    letzten Lauf neu ist. Der Stand liegt im Archiv-Repo (server/stand.json, im SELBEN Commit wie die Tagesdateien): Pfad nur als Kürzel (sha256, 16
    Zeichen) – kein Rechnername im Archiv.
  * Schlüssel: Geheimnis ARCHIV_TOKEN + Variable ARCHIV_REPO im Job-Repo (der Nutzer fügt ihn selbst ein). Fehlt eins: Lauf grün, Zeile "Archiv aus".
    Archiv-Repo muss privat sein (sonst rot, nichts geschrieben).
  * Wächter (e): bleiben Dateien länger als HINTER_S offen (stand.json "offen_seit") -> rot (Meldung per Mail). Läuft der Ablauf gar nicht, meldet das
    nur ein Wächter von aussen (Vorschlag im Bericht).
  * Zeitlimit ZEITLIMIT_S (Workflow 10 Min.): danach keine neue Datei; Rest im nächsten Lauf (sein Stand bleibt offen).
Ausgabe: nur Zahlen und Kürzel – nie Inhalte, nie Namen, nie Schlüssel.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import archiv  # noqa: E402
import daten  # noqa: E402

STAND = "server/stand.json"
PFAD_RE = re.compile(r"^aktuell/[^/]+/([A-Za-z0-9_]+)/(konto-[0-9a-f]{8})/AHSentinel\.lua\.gz$")
ZEITLIMIT_S = 420
HINTER_S = 3 * 3600


def kuerzel(pfad: str) -> str:
    return hashlib.sha256(pfad.encode("utf-8")).hexdigest()[:16]


def lies_stand(api) -> dict:
    head = api.head("main")
    sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == STAND), None) if head else None
    if not sha:
        return {"format": 1, "dateien": {}}
    try:
        d = json.loads(api.blob_text(sha).decode("utf-8"))
    except ValueError:
        return {"format": 1, "dateien": {}}
    return d if isinstance(d, dict) and isinstance(d.get("dateien"), dict) else {"format": 1, "dateien": {}}


def run(env=None, log=print, clock=time.time, uhr=time.monotonic) -> str:
    """aus / aktuell / geschrieben / hinterher / fehler."""
    env = os.environ if env is None else env
    repo, token = (env.get("ARCHIV_REPO") or "").strip(), (env.get("ARCHIV_TOKEN") or "").strip()
    if not repo or not token:
        log("Archiv aus (ARCHIV_REPO/ARCHIV_TOKEN fehlt) – nichts zu tun.")
        return "aus"
    drepo, dtoken = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
    if not drepo or not dtoken:
        log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
        return "fehler"
    now = clock()
    dapi = daten.GitHubAPI(drepo, dtoken, timeout=60)
    aapi = daten.GitHubAPI(repo, token, timeout=60)
    if aapi.repo_info().get("private") is not True:
        log("Archiv: Archiv-Repo ist NICHT privat – nichts geschrieben.")
        return "fehler"
    head = dapi.head("main")
    quellen = sorted((e.get("path"), e.get("sha")) for e in (dapi.tree(head) if head else []) if PFAD_RE.match(e.get("path") or ""))
    stand = lies_stand(aapi)
    alt = stand["dateien"]
    offen = [(p, sha) for p, sha in quellen if alt.get(kuerzel(p)) != sha]
    log(f"Archiv: {len(quellen)} AHSentinel-Dateien im Daten-Repo, {len(offen)} neu seit dem letzten Lauf.")
    if not offen:
        return "aktuell"                                                       # ohne Änderung kein Commit

    def lader(sha):
        return lambda: gzip.decompress(dapi.blob_text(sha))
    liste = [(PFAD_RE.match(p).group(1), PFAD_RE.match(p).group(2), lader(sha)) for p, sha in offen]

    def extra(n):
        d = dict(alt)
        for p, sha in offen[:n]:
            d[kuerzel(p)] = sha
        gueltig = {kuerzel(p) for p, _s in quellen}
        d = {k: v for k, v in d.items() if k in gueltig}                      # Dateien, die es im Daten-Repo nicht mehr gibt, fallen aus dem Stand
        neu = {"format": 1, "dateien": d}
        if n < len(offen):                                                     # Rest offen: seit wann (für den Wächter), sonst kein Eintrag
            neu["offen_seit"] = int(stand.get("offen_seit") or now)
        return {STAND: _text(neu)}
    e = archiv.archivieren(aapi, liste, log, uhr, ZEITLIMIT_S, extra=extra)
    log(f"Archiv: {e['konten']} Datei(en) gelesen, {e['eintraege']} Einträge, {e['dateien_neu']} Tagesdatei(en) neu/ergänzt"
        + (f", {e['verworfen']} Werte ohne Freigabe verworfen" if e["verworfen"] else "") + (f", {e['rest']} fürs nächste Mal" if e["rest"] else "") + ".")
    if e["rest"] and now - float(stand.get("offen_seit") or now) >= HINTER_S:
        log(f"::error::Archiv liegt über {HINTER_S // 3600} Std. hinter dem Daten-Repo ({e['rest']} Datei(en) offen).")
        return "hinterher"
    return "geschrieben"


def _text(d: dict) -> bytes:
    return json.dumps(d, sort_keys=True, separators=(",", ":")).encode("utf-8")


def main(log=print, **kw) -> int:
    try:
        r = run(log=log, **kw)
    except Exception as e:  # noqa: BLE001
        log(f"::error::Archiv: Fehler ({type(e).__name__}: {str(e)[:200]}).")
        return 1
    return 1 if r in ("fehler", "hinterher") else 0


if __name__ == "__main__":
    sys.exit(main())
