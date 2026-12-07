"""Plan C STARTPREISE täglich (freigegeben Supervisor 07.12. 10:57): Ablauf .github/workflows/startpreise.yml im ÖFFENTLICHEN raidmaster-Repo holt die
neueste Startdatei (auswertung/Start.lua, Zweig "verlauf") aus dem PRIVATEN Daten-Repo mit einem NUR-LESE-Schlüssel, prüft sie mit startpreise.pruefen
(gleiche Prüfung wie von Hand) und legt sie nach startpreise/AHSentinel_Start.lua – nur wenn ihr Stand NEUER ist als der veröffentlichte. Geschrieben (Commit)
wird im Ablauf mit dem kurzlebigen GITHUB_TOKEN; hier entsteht nur die Datei. Kein Schlüssel und kein Repo-Name in Dateien oder Ausgaben.

Ergebnis (stdout + GITHUB_OUTPUT "ergebnis"): neu | gleich | fehler (Prüfung gescheitert / Datei fehlt -> nichts geschrieben, Lauf rot).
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
import startpreise  # noqa: E402

ZWEIG = "verlauf"
STAND_RE = re.compile(r"^\tstand = (\d{10}),$", re.M)


def stand_aus(text: str) -> int | None:
    m = STAND_RE.search(text or "")
    return int(m.group(1)) if m else None


def holen(api) -> str | None:
    head = api.head(ZWEIG)
    if not head:
        return None
    sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == startpreise.DATEI), None)
    return api.blob_text(sha).decode("utf-8") if sha else None


def lauf(api, ziel: str, jetzt: float | None = None, log=print) -> str:
    jetzt = time.time() if jetzt is None else jetzt
    text = holen(api)
    if text is None:
        log("Startpreise: keine Startdatei im Daten-Repo – nichts geschrieben.")
        return "fehler"
    neu = stand_aus(text)
    alt = None
    if os.path.exists(ziel):
        with open(ziel, encoding="utf-8") as f:
            alt = stand_aus(f.read())
    if neu is not None and alt is not None and neu <= alt:
        log(f"Startpreise: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(neu))} UTC nicht neuer als veröffentlicht – nichts zu tun.")
        return "gleich"
    tmp = ziel + ".quelle"
    os.makedirs(os.path.dirname(ziel) or ".", exist_ok=True)
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    try:
        startpreise.veroeffentlichen(tmp, ziel, jetzt, log)          # prüft; scheitert -> ValueError, Ziel unverändert
    except ValueError as e:
        log(f"Startpreise NICHT veröffentlicht: {e}")
        return "fehler"
    finally:
        os.remove(tmp)
    return "neu"


def run(env=None, log=print) -> str:
    env = os.environ if env is None else env
    repo, token = env.get("DATEN_REPO") or "", env.get("STARTPREISE_LESEN") or ""
    if not repo or not token:
        log("Fehler: DATEN_REPO und STARTPREISE_LESEN fehlen.")
        return "fehler"
    ziel = env.get("ZIEL") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "startpreise", "AHSentinel_Start.lua")
    try:
        return lauf(daten.GitHubAPI(repo, token), ziel, log=log)
    except daten.GitHubError as e:
        log(f"Startpreise: Daten-Repo nicht lesbar ({e}) – nichts geschrieben.")
        return "fehler"


if __name__ == "__main__":
    erg = run()
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"ergebnis={erg}\n")
    sys.exit(1 if erg == "fehler" else 0)
