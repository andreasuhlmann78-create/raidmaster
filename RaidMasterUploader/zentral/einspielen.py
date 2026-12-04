"""UP-FREMD-VERLAUF, einmaliges Nachtragen (Auftrag Supervisor 04.12. 07:05): alte AHledger-Stände aus dem Zweig "verlauf-import" des PRIVATEN
Daten-Repos in den Zweig "verlauf" legen. Lauf NUR EINMAL von Hand (Job-Repo, Vorlage einspielen.yml, workflow_dispatch).

  * Liest nur das Daten-Repo – kein Abruf bei AHledger.
  * Je Datei "ahledger-<Unixzeit>.txt": fremd.parse_table (gleiche Prüfungen wie beim Teilen), dann verlauf.Verlauf.ablegen mit von = "nachgetragen".
    Gleiche Regeln: eine Datei je Stand, nie etwas überschreiben (vorhanden -> übersprungen), Index und Lücken neu.
  * Ungültige Tabelle oder Zeit im Namen passt nicht zum Kopf -> NICHT abgelegt, Meldung, Zweig "verlauf-import" bleibt stehen (Code 1).
  * Nur wenn alle Dateien abgelegt oder schon vorhanden sind: Zweig "verlauf-import" löschen.
  * Protokoll: nur Zeiten und Zahlen, nie Tabelleninhalt.
"""
from __future__ import annotations

import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import fremd  # noqa: E402
import verlauf  # noqa: E402

IMPORT = "verlauf-import"
VON = "nachgetragen"
NAME_RE = re.compile(r"^ahledger-(\d{10})\.txt$")


def run(env=None, clock=time.time, log=print, api=None) -> str:
    """Rückgabe: fertig (alles abgelegt, Zweig gelöscht) / leer (kein Zweig) / fehler (mindestens eine Datei nicht abgelegt)."""
    env = os.environ if env is None else env
    if api is None:
        repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
        if not repo or not token:
            log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
            return "fehler"
        api = daten.GitHubAPI(repo, token)
    head = api.head(IMPORT)
    if not head:
        log(f"Nachtragen: Zweig \"{IMPORT}\" fehlt – nichts zu tun.")
        return "leer"
    files = {e.get("path"): e.get("sha") for e in api.tree(head)}
    vl = verlauf.Verlauf(api, log=log, clock=clock)
    zahl = {"gesichert": 0, "vorhanden": 0, "fehler": 0}
    for name in sorted(files):
        m = NAME_RE.match(name)
        if not m:
            log(f"Nachtragen: {name} – Name passt nicht (ahledger-<Unixzeit>.txt), übersprungen.")
            zahl["fehler"] += 1
            continue
        try:
            stand, items = fremd.parse_table(api.blob_text(files[name]), clock())
        except ValueError as e:
            log(f"Nachtragen: {name} verworfen ({e}).")
            zahl["fehler"] += 1
            continue
        if stand != int(m.group(1)):
            log(f"Nachtragen: {name} – Zeit im Namen ≠ Zeit im Kopf ({stand}), nicht abgelegt.")
            zahl["fehler"] += 1
            continue
        r = vl.ablegen(stand, items, VON)
        zahl[r] += 1
    log(f"Nachtragen: Dateien {len(files)}; abgelegt {zahl['gesichert']}, schon vorhanden {zahl['vorhanden']}, Fehler {zahl['fehler']}.")
    if zahl["fehler"] or not files:
        log(f"Nachtragen: Zweig \"{IMPORT}\" bleibt stehen (Fehler oder leer) – bitte melden.")
        return "fehler"
    api._req("DELETE", f"/repos/{api.repo}/git/refs/heads/{IMPORT}")
    log(f"Nachtragen: Zweig \"{IMPORT}\" gelöscht.")
    return "fertig"


if __name__ == "__main__":
    sys.exit(0 if run() in ("fertig", "leer") else 1)
