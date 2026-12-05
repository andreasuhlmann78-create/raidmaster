"""UP-FREMD-ZENTRAL (Entscheid des Nutzers 03.12.2026 19:28): AHledger-Tabelle stündlich 24/7 aus GitHub Actions in den Zweig "ahledger" des
PRIVATEN Daten-Repos – im selben Format wie die Uploader ab 2.3.35 (ahledger.txt + fremd.json, EIN Commit ohne Vorgänger, von = "zentral").

Läuft in GitHub Actions (Python-Bordmittel). Nutzt fremd.py und daten.py des Uploaders unverändert (eine Quelle für Prüfungen und Teilen):
  * dieselben Regeln wie ein Uploader im Teilen-Modus (Fremd._tick_shared): Tabelle < 1 Std. -> nichts; Abruf eines anderen < 1 Std. oder Retry-After
    -> nichts; "holt gerade" eines anderen < 5 Min. -> nichts; sonst Vermerk, Nachlesen, Abruf mit If-None-Match aus fremd.json; 304 -> nur Vermerk neu;
    gültige Tabelle (parse_table: Kopf, Markt, Zeit, Anzahl, 9 Felder) -> teilen; ungültige -> NICHT geteilt.
  * User-Agent wie der Uploader: "RaidMasterUploader/<Version> (AHSentinel)". Kein Schlüssel.
  * Ausgabe ins Actions-Protokoll: nur Ergebnis, Status, Zahl der Items – NIE die Tabelle (keine Artefakte, keine Logs mit Inhalt).
MARKT-ALLE S2c (maerkte.py): danach weitere gemeldete Forever-Märkte in den Zweig "maerkte" (je Markt ≤ 1 Abruf/Std.).
MARKT-ALLIANZ1: dazu immer die vier EU-Allianz-Märkte (maerkte.FEST); ihr Verlauf vor und nach dem Abruf in den Zweig "verlauf-maerkte".
UP-FREMD-VERLAUF (verlauf.py): vor und nach dem Schritt wird der Stand im Zweig "ahledger" in den Zweig "verlauf" gesichert (kein Abruf).
Umgebung: DATEN_REPO / DATEN_TOKEN (eigenes Job-Repo mit Schlüssel) oder GITHUB_REPOSITORY / GITHUB_TOKEN (Workflow im Daten-Repo).
"""
from __future__ import annotations

import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UPLOADER = os.path.dirname(HERE)
sys.path.insert(0, UPLOADER)
import daten  # noqa: E402
import fremd  # noqa: E402
import verlauf  # noqa: E402
import eigen  # noqa: E402
import gehirn  # noqa: E402
import maerkte  # noqa: E402
import verlauf_maerkte  # noqa: E402


def uploader_version() -> str:
    with open(os.path.join(UPLOADER, "uploader.py"), encoding="utf-8") as f:
        m = re.search(r'^VERSION = "([0-9.]+)"', f.read(), re.M)
    return m.group(1) if m else "0"


def http_get(url: str, headers: dict):
    """(Status, Kopf, Inhalt) – Zertifikat geprüft; HTTP-Fehler als Status (429/503 mit Retry-After)."""
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60, context=ssl.create_default_context()) as r:
            return r.status, dict(r.headers), r.read(fremd.MAX_BYTES + 1)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), b""


def run(env=None, get=None, sleep=time.sleep, clock=time.time, log=print, api=None, info=None) -> str:
    """info (dict, optional) bekommt "verlauf": Ergebnisse der Verlaufs-Sicherung vor und nach dem Schritt (UP-FREMD-VERLAUF)."""
    env = os.environ if env is None else env
    repo = env.get("DATEN_REPO") or env.get("GITHUB_REPOSITORY") or ""
    token = env.get("DATEN_TOKEN") or env.get("GITHUB_TOKEN") or ""
    if api is None:
        if not repo or not token:
            log("Fehler: DATEN_REPO/GITHUB_REPOSITORY und DATEN_TOKEN/GITHUB_TOKEN fehlen.")
            return "fehler"
        api = daten.GitHubAPI(repo, token)
    info = {} if info is None else info
    vl = verlauf.Verlauf(api, log=log, clock=clock)

    def sichern():
        # UP-FREMD-VERLAUF: nur lesen + in den Zweig "verlauf" schreiben, nie ein Abruf bei AHledger. Ein Fehler hier stoppt den Abruf nicht.
        try:
            r = vl.sichern()
        except Exception as e:  # noqa: BLE001
            log(f"Verlauf: Fehler ({type(e).__name__}: {str(e)[:200]}) – Stand nicht gesichert.")
            r = "fehler"
        info.setdefault("verlauf", []).append(r)

    sichern()                                         # Stand eines Uploaders (Reserve) sichern, bevor ein neuer Abruf ihn ersetzt
    st: dict = {}
    lines: list[str] = []
    f = fremd.Fremd({"fremdpreise": True}, st, lambda: None, lines.append, uploader_version(), None, None,
                    get=get or http_get, clock=clock, shared=fremd.Shared(api, fremd.ZENTRAL, sleep=sleep))
    f._say_once = lambda *a, **k: None                # kein AddOns-Ordner in Actions – Hinweis unnötig
    res = f._tick_shared(clock())
    s = st.get("fremd") or {}
    log(f"AHledger zentral: Ergebnis {res}; Status {s.get('status') or '-'}; Items {s.get('items') or '-'}; Weg {s.get('weg') or '-'}")
    for line in lines:                                # nur Zählwerte/Gründe, nie Tabelleninhalt
        log(line.split(" Abgleich:")[0])
    sichern()                                         # eigener neuer Stand (bei 304/aktuell: nichts Neues -> nichts geschrieben)

    def sichern_maerkte():
        # MARKT-ALLIANZ1: Verlauf der festen Märkte – nur lesen (Zweig "maerkte") + eigener Zweig; ein Fehler stoppt nichts. VOR dem Abruf (ein
        # Stand, dessen Sichern im letzten Lauf scheiterte, wird sonst von maerkte.py ersetzt) und DANACH (eigener neuer Stand).
        try:
            r = verlauf_maerkte.VerlaufMaerkte(api, log=log, clock=clock).sichern()
        except Exception as e:  # noqa: BLE001
            log(f"Verlauf Märkte: Fehler ({type(e).__name__}: {str(e)[:200]}) – unser Markt und Verlauf nicht betroffen.")
            r = "fehler"
        info.setdefault("verlauf_maerkte", []).append(r)

    sichern_maerkte()
    try:                                              # MARKT-ALLE S2c: weitere gemeldete Forever-Märkte (eigener Zweig "maerkte") – stoppt nichts
        info["maerkte"] = maerkte.Maerkte(api, get or http_get, uploader_version(), sleep=sleep, clock=clock, log=log).lauf()
    except Exception as e:  # noqa: BLE001
        log(f"Märkte: Fehler ({type(e).__name__}: {str(e)[:200]}) – unser Markt, Verlauf und Auswertung nicht betroffen.")
        info["maerkte"] = "fehler"
    sichern_maerkte()                                 # MARKT-ALLIANZ1: neue Stände der festen Märkte (eigener Zweig "verlauf-maerkte")
    try:                                              # UP-AUSWERTUNG1 Teil 2: eigene Scans gegen AHledger – nie ein Abruf, stoppt nichts
        info["eigen"] = eigen.Eigen(api, log=log).lauf()
    except Exception as e:  # noqa: BLE001
        log(f"Eigene Scans: Fehler ({type(e).__name__}: {str(e)[:200]}) – Abruf und Verlauf nicht betroffen.")
        info["eigen"] = "fehler"
    try:                                              # GEHIRN-PLUS Stufe 1: Parameter aus eigenen Scans + aktueller Tabelle – stoppt nichts
        info["gehirn"] = gehirn.Gehirn(api, log=log, clock=clock).lauf()
    except Exception as e:  # noqa: BLE001
        log(f"Gehirn: Fehler ({type(e).__name__}: {str(e)[:200]}) – Abruf, Verlauf und Auswertung nicht betroffen.")
        info["gehirn"] = "fehler"
    return res


if __name__ == "__main__":
    i: dict = {}
    r = run(info=i)
    sys.exit(1 if r in ("fehler", "verworfen") or "fehler" in i.get("verlauf", []) or "fehler" in i.get("verlauf_maerkte", []) or "fehler" in (i.get("eigen"), i.get("gehirn"), i.get("maerkte")) else 0)
