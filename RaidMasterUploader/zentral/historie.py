"""AHL-HIST1 (Entscheid Nutzer 05.12. 19:12; Nutzung geklärt):
die Preisgeschichte ALLER Items unseres Markts STÜCKWEISE bei AHledger holen und privat im Daten-Repo behalten.

Quelle (belegt an ahledger.com/developers, Befund AHL-HIST1-PFAD Supervisor 05.12. 20:00):
  GET https://api.ahledger.com/v1/prices/{markt}/{itemId}?range=<r>, markt MIT PUNKTEN ("forever.pvp.horde.eu"; Schrägstriche nur in Seiten-URLs).
  range: ohne Schlüssel 7d (Stundenwerte), mit kostenlosem Schlüssel 30d (Tageswerte). Schlüssel im Kopf "Authorization: Bearer <Schlüssel>"
  (Doku), aus dem Geheimnis AHLEDGER_KEY des Job-Repos – legt der NUTZER an; erscheint nie im Protokoll, im Index oder im Repo. Nur unser Markt.
  403 (range nicht erlaubt) -> Lauf beenden, nichts gemerkt.
Tempo (Entscheid Nutzer 05.12. 19:50 "zuerst die 300 wichtigsten, danach stückweise den Rest"):
  * Jeder Lauf holt zuerst die offenen Top ERSTLAUF (300) nach Tagesumsatz (Pause ERST_PAUSE, 3 s) und danach IM SELBEN Lauf höchstens
    REST_JE_LAUF (200) weitere Items (Pause REST_PAUSE, 6 s, ≤ 10/Min.); 1 Lauf je Stunde (Auslöser: historie.yml). (Befund AHL-HIST1-TOP 05.12. 21:58:
    vorher endete ein Lauf nach den Top-Items – neu in die Top gerutschte Items erzeugten Mini-Läufe.)
  * AHL-HIST1-SCHNELL (Entscheid Nutzer 05.12. 23:42, Nachtrag Supervisor 23:55 nach der AHledger-Doku: ohne Schlüssel ab 10.12. 30/Min.):
    Rest-Pause 1,5 s (≈ 25/Min. mit Antwort), bis 600 Rest-Items (die Zeitgrenze begrenzt auf ~560). Nach 429/503 bleibt
    die Sperre "nicht_vor" UND die Pausen aller folgenden Läufe verdoppeln sich (index "pause_faktor"), je höchstens PAUSE_MAX (6 s).
  * HIST-TAKT (angenommen 06.12. 01:35, gemessen: Antwort 0,16–0,32 s): OHNE Schlüssel zählt der Takt – ein Abruf beginnt frühestens MIN_TAKT (2,2 s)
    nach dem Beginn des vorigen (Rest; die Top behalten zusätzlich 3 s Pause) -> nie mehr als 27,3/Min. MIT Schlüssel 1,5 s Pause, bis 800 je Lauf.
    Nach 429/503 gilt der Faktor (×2, höchstens 6 s) auch für den Takt.
  * Mit Schlüssel (30d) gilt jedes Item ohne 30d als offen – noch nie geholte Items bekommen also direkt 30d (nicht erst 7d).
  * HIST-SICHERN A (Bericht 06.12. 02:50, Vorschlag A): Zwischensicherungen (alle SICHERN_ALLE) schreiben NUR eine kleine Datei h/neu/<Lauf>-<n>.json.gz
    mit den neuen Antworten ({id: {range: Antwort}}) – kein Block wird dafür gelesen oder neu geschrieben. Zu Beginn JEDES Laufs werden alle h/neu/-Dateien
    in ihre Blöcke zusammengeführt (jeder berührte Block 1× lesen + 1× schreiben, die neu-Dateien im selben Commit entfernt). Leser (hist_train) lesen
    Blöcke + h/neu/ (neuere Datei gewinnt je range). Jede Sicherung meldet Dateien, MB und Sekunden.
  * MARKT-ALLIANZ1 (d) (Plan 05.12. 23:09, angenommen; Nutzer 23:42: alle vier EU-Allianz-Märkte, erst nach der Horde, einzeln je Markt): run() wählt den
    ersten Markt (unser Markt, dann maerkte.FEST), dessen Index für die range noch nicht "fertig" ist. Andere Märkte: eigener Zweig "historie-<kennung>",
    eigener Index (markt geprüft), Reihenfolge nach Tagesumsatz der Tabelle im Zweig "maerkte" (maerkte.pruefen: Kopf-Kennung = Markt). Der Zweig
    "historie" (unser Markt) bleibt unverändert und ist der einzige, den das Training (hist_train) liest.
  * HIST-VOLLGAS1 (Entscheid Nutzer 06.12. 07:38 "volles Tempo, 5 % unter max"): run() holt mit 95 % der AHledger-Grenze (rate_je_minute: ohne
    Schlüssel bis 09.12. 285/Min., ab 10.12. 28,5/Min.; mit Schlüssel 285/Min.) – anfangs PARALLEL (2) gleichzeitige Abrufe (HIST-TEMPO2: Stufen bis 16), EIN Takt ab Beginn +
    gleitendes 60-s-Fenster (nie mehr als floor(Rate) Beginne in 60 s); in PAUSE_MINUTEN (15–19 UTC jeder Stunde) keine neuen Abrufe, weil dann der
    Stunden-Job AHledger ruft (gewählt statt 280/Min.: wirkt auch ab 10.12., wo 28,5 + 5 Abrufe des Stunden-Jobs über 30 lägen). Jede 429/503: Takt ×2,
    Retry-After abwarten; 3× -> Lauf endet, ALT_DAUER (24 Std.) der alte Takt (HIST-TAKT). Zwischensicherung alle 500. Ergebnis über GITHUB_OUTPUT
    ("ergebnis=…"); historie.yml stösst NUR bei "weiter" den nächsten Lauf an (Kette ohne Pause, nie endlos).
  * HIST-KETTE (Befunde Supervisor 06.12. 10:27 MARKTWECHSEL, 07.12. 05:01 FEHLER): ist ein Markt fertig, meldet run() "weiter", solange waehle_markt()
    noch einen ANDEREN offenen Markt mit Tabelle findet ("fertig" nur, wenn keiner mehr offen ist). "3 Fehler hintereinander" beendet nur den Lauf: Ergebnis
    "weiter", der nächste Lauf wartet FEHLER_PAUSE (5 Min.) und holt mit Takt ×2; erst nach KETTE_FEHLER_MAX (3) Fehler-Abbrüchen in Folge OHNE einen
    Erfolg dazwischen "gestoppt" (Lauf rot = Meldung). Ein Lauf mit Erfolg ohne Fehler-Abbruch setzt Zähler/Pause/Faktor zurück; endet ein Lauf mit Erfolgen
    im Fehler-Abbruch, zählt er als 1. der Folge (Takt ×2 ab 1). Je Lauf Tempo-Messwerte im Protokoll; Median der
    HIST-TEMPO2: gleichzeitige Abrufe stufenweise 2 -> 4 -> 8 -> 16 (je Stufe gemessen, bei Anstieg/Timeouts/429 eine zurück), Timeout 75 s, Timeout-Items
    später erneut statt Abbruch; je Lauf "erledigt x von y, Tempo z/Min., Rest ca. n Std.".
  * AHL-HIST1-502b: bricht ein Lauf an einem Fehler ab (z. B. GitHub 5xx nach allen Wiederholungen), werden die schon geholten Items vorher gesichert.
  * Je Lauf zusätzlich höchstens MAX_DAUER Sekunden (Workflow-Grenze 25 Min.); kein Abruf beginnt an oder nach der Grenze (Pause eingerechnet).
Ablauf (eigener Ablauf historie.yml, NICHT im stündlichen Job – passt nicht in dessen 5-Min.-Rahmen):
  * Reihenfolge: Tagesumsatz absteigend (median × absatzTag der aktuellen Tabelle, Zweig "ahledger"); "offen" = für die JETZIGE range noch nicht
    geholt. Je Item wird die range gemerkt -> mit Schlüssel (30d) werden die 7d-Items später nachgeholt; die 7d-Antwort (Stundenwerte) bleibt daneben.
  * 429/503 -> Lauf sofort beenden, nächster frühestens nach max(1 Std., Retry-After) (index "nicht_vor") – nie ohne Pause wiederholen.
  * 404 -> "ohne Geschichte" (für diese range) – ABER nur, wenn in diesem Lauf schon ein Abruf mit 200 gelang; FALSCHER_PFAD × 404 ohne jeden Erfolg
    -> Abbruch "Abruf-Pfad prüfen", nichts gemerkt (Schutz hat am 05.12. 18:52 UTC richtig gegriffen).
  * Andere Status / Netzfehler / kein JSON / zu gross: Item bleibt offen; nach 3 Fehlern hintereinander Lauf beenden.
  * Fortschritt alle SICHERN_ALLE Items und am Ende gesichert -> ein abgebrochener Lauf verliert höchstens so viele Abrufe.
  * Kein tägliches Nachladen nach dem Durchgang (NACHLADEN_TAGE = 0, angenommen 19:45): der stündliche Verlauf (9 Felder) führt die Geschichte weiter.
Ablage (privat): Zweig "historie" des Daten-Repos, EIN Commit ohne Vorgänger: h/<ItemID // BLOCK>.json.gz ({id: {range: Antwort wie geliefert}})
  + index.json {format 2, nennung, markt, schema, items: {id: {range: [status, zeit, bytes]}}, fertig: {range: zeit}, nicht_vor, laeufe}.
  Nichts davon ins öffentliche Repo, keine Namen; im Protokoll nur Zahlen und die Schlüssel-NAMEN der ersten Antwort (Aufbau messen).
"""
from __future__ import annotations

import calendar
import concurrent.futures
import gzip
import json
import math
import os
import sys
import time
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import fremd  # noqa: E402

API = "https://api.ahledger.com/v1/prices/{markt}/{iid}?range={range}"
RANGE_OHNE, RANGE_MIT = "7d", "30d"
# HIST-WAECHTER1 (a) NACHZIEHEN (Supervisor 07.12. 07:53): ist ein Markt für 7d "fertig" und das älter als NACHZIEH_ALTER, gilt er wieder als offen für
# einen Nachzieh-Lauf mit range 7d (Stundenwerte): offen sind alle Items, deren 7d-Abruf VOR diesem "fertig" lag. Die neue Antwort wird mit der alten
# VEREINIGT (Stundenpunkte nach Zeit, neuere gewinnt) – nie ersetzt, so wächst die Geschichte Tag für Tag (nichts wird gelöscht).
NACHZIEH_RANGE = RANGE_OHNE
NACHZIEH_ALTER = 24 * 3600
# HIST-WAECHTER1 (c) FORMAT: fehlen in FORMAT_FOLGE Antworten hintereinander Pflichtfelder (series, series[].t, series[].min), endet der Lauf mit
# "format" (rot), nichts davon wird gespeichert, die alten Daten bleiben; index "format_geaendert" meldet der Wächter. Neue Felder: nur gemeldet.
FORMAT_FOLGE = 3
RANGES = ("24h", "7d", "30d", "90d")
ZWEIG = "historie"
INDEX = "index.json"
BLOCK = 1000
ERSTLAUF, ERST_PAUSE = 300, 3.0
REST_JE_LAUF, REST_PAUSE = 600, 1.5    # AHL-HIST1-SCHNELL (Nutzer 05.12. 23:42, Nachtrag Supervisor 23:55): vorher 200 / 6 s; ~2,4 s je Item mit Antwort ≈ 25/Min.
PAUSE_MAX = 6.0                    # nach 429/503: Pausen der folgenden Läufe ×2 (index "pause_faktor"), höchstens bis 6 s
MIN_TAKT = 2.2                     # HIST-TAKT (Bericht 0051, angenommen 06.12. 01:35): OHNE Schlüssel beginnt ein Abruf frühestens 2,2 s nach dem BEGINN
                                   # des vorigen (≤ 27,3/Min. auch bei Antwortzeit 0; AHledger ohne Schlüssel ab 10.12. 30/Min.) – gilt immer ohne Schlüssel
REST_JE_LAUF_MIT = 800             # mit Schlüssel (300/Min.): 1,5 s Pause, bis 800 je Lauf (Zeitgrenze ~795 bei 0,16 s Antwort)
MAX_DAUER = 22 * 60                # Sekunden; Workflow-Grenze 25 Min.
MAX_ANTWORT = 2 * 1024 * 1024
SICHERN_ALLE = 100
# HIST-VOLLGAS1 (Entscheid Nutzer 06.12. 07:38 "volles Tempo, 5 % unter max"; Grenzen laut AHledger-Doku, Supervisor 05.12. 23:55):
VOLL_ANTEIL = 0.95
GRENZE_OHNE_ALT, GRENZE_OHNE_NEU, GRENZE_MIT = 300, 30, 300   # Abrufe je Minute; ohne Schlüssel ab NEU_AB nur noch 30
NEU_AB = calendar.timegm((2026, 12, 10, 0, 0, 0))             # 10.12.2026 00:00 UTC
PARALLEL = 2                       # erste Stufe (HIST-TEMPO2: STUFEN bis 16; 1 = ohne Threads/Stufen), EIN gemeinsamer Takt + gleitendes 60-s-Fenster
PAUSE_MINUTEN = (15, 20)           # [15, 20) jeder Stunde (UTC): keine neuen Abrufe – der Stunden-Job (:17) ruft dann AHledger (zählt mit)
SICHERN_ALLE_VOLL = 500
REST_JE_LAUF_VOLL = 20000          # praktisch unbegrenzt – die Zeitgrenze MAX_DAUER begrenzt
VOLL_429_MAX = 3                   # 3× 429/503 in einem Lauf -> Lauf endet, danach ALT_DAUER lang der alte Takt (HIST-TAKT)
ALT_DAUER = 24 * 3600              # keine Sperre ohne Zeitlimit (Oberste Direktive)
# HIST-KETTE-FEHLER (Supervisor 07.12. 05:01): "3 Fehler hintereinander" beendet nur den LAUF, nicht die Kette – nächster Lauf nach FEHLER_PAUSE mit Takt ×2
# (index "takt_faktor", höchstens TAKT_FAKTOR_MAX); erst nach KETTE_FEHLER_MAX solchen Abbrüchen IN FOLGE stoppt die Kette (Ergebnis "gestoppt", Lauf rot).
# Ein Lauf mit mindestens einem Erfolg setzt die Folge zurück (ohne Fehler-Abbruch auf 0, mit Fehler-Abbruch auf 1) – keine Bremse ohne Ende.
KETTE_FEHLER_MAX = 3
FEHLER_PAUSE = 300                 # Sekunden (5 Min.), am Anfang des nächsten Laufs abgewartet
TAKT_FAKTOR_MAX = 8.0
# AUFTRAG HIST-TEMPO2 (Nutzer 07.12. 05:14 "die fehlenden Daten so bald wie möglich holen"; ersetzt "Antwort > 1,5 s -> 1 Abruf"): Engpass ist die
# Antwortzeit (30d: Median 18 s), nicht die Grenze 285/Min. Gleichzeitige Abrufe stufenweise STUFEN (2 -> 4 -> 8 -> 16), Takt + 60-s-Fenster bleiben.
# Je Stufe STUFE_PROBE Antworten messen (nur Abrufe, die IN dieser Stufe begannen): Median, Timeouts, 429/503. Median > STUFE_ANSTIEG × Median der Stufe
# darunter UND > STUFE_MEDIAN_MIN (2 s; Befund HIST-TEMPO2-STUFE: 0,26 -> 0,48 s ist Rauschen, keine Überlast) ODER Timeouts gehäuft (≥ 2 und ≥ 10 %) ODER ≥ 2× 429/503 -> eine Stufe zurück und für den Rest des Laufs nicht mehr höher; sonst eine Stufe hoch.
# Die erreichte Stufe steht im Index ("parallel") und ist der Start des nächsten Laufs (nach Fehler-Abbruch eine Stufe tiefer); jeder Lauf prüft 1× höher.
STUFEN = (2, 4, 8, 16)
STUFE_PROBE = 24
STUFE_ANSTIEG = 1.5
STUFE_MEDIAN_MIN = 2.0             # Befund HIST-TEMPO2-STUFE (Supervisor 07.12. 06:42): "langsamer" erst ab Median > 2 s – darunter ist +50 % Rauschen
# Timeouts (HIST-TEMPO2 (3)): Wartezeit je Abruf HIST_TIMEOUT (≥ 60 s verlangt, 30d-Median 18 s). Ein Timeout-Item kommt nach TIMEOUT_NOCHMAL_NACH weiteren
# Abrufen noch 1× dran (sonst im nächsten Lauf); Timeouts zählen NICHT in "3 Fehler hintereinander". Erst max(TIMEOUT_FOLGE_MIN, 2 × Stufe) Timeouts
# hintereinander (ohne eine Antwort dazwischen = Netz weg) gelten als Fehler-Abbruch (HIST-KETTE-FEHLER: Pause, Kette geht weiter).
HIST_TIMEOUT = 75
TIMEOUT_NOCHMAL_NACH = 50
TIMEOUT_FOLGE_MIN = 3


def rate_je_minute(now: float, mit_schluessel: bool) -> float:
    """95 % der erlaubten Grenze: mit Schlüssel 285/Min.; ohne Schlüssel bis 09.12. 23:59:59 UTC 285/Min., ab 10.12. 28,5/Min."""
    grenze = GRENZE_MIT if mit_schluessel else (GRENZE_OHNE_ALT if now < NEU_AB else GRENZE_OHNE_NEU)
    return grenze * VOLL_ANTEIL


_SSL = None


def http_get_hist(url: str, headers: dict):
    """Wie zentral.http_get (Zertifikat geprüft, HTTP-Fehler als Status), aber Wartezeit HIST_TIMEOUT und EIN gemeinsamer SSL-Kontext (nicht je Abruf
    neu geladen). Nur für die Preisgeschichte – der stündliche Job bleibt bei zentral.http_get."""
    import ssl
    import urllib.error
    import urllib.request
    global _SSL
    if _SSL is None:
        _SSL = ssl.create_default_context()
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=HIST_TIMEOUT, context=_SSL) as r:
            return r.status, dict(r.headers), r.read(MAX_ANTWORT + 1)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), b""


def ist_timeout(e: BaseException) -> bool:
    """Zeitüberschreitung (auch in urllib.error.URLError verpackt)."""
    import socket
    if isinstance(e, (TimeoutError, socket.timeout)):
        return True
    r = getattr(e, "reason", None)
    return isinstance(r, (TimeoutError, socket.timeout)) or "timed out" in str(e).lower()


def vereine(alt, neu):
    """NACHZIEHEN: zwei gespeicherte Antworten DERSELBEN range zu einer – Punkte der "series" nach "t" vereinigt (neuere Antwort gewinnt bei gleichem t),
    alle übrigen Felder aus der neueren. Ohne zwei series-Listen: die neuere unverändert."""
    if not isinstance(alt, dict) or not isinstance(neu, dict):
        return neu
    sa, sn = alt.get("series"), neu.get("series")
    if not isinstance(sa, list) or not isinstance(sn, list):
        return neu
    m = {}
    for x in sa + sn:
        if isinstance(x, dict) and x.get("t") is not None:
            m[str(x["t"])] = x
    out = dict(neu)
    out["series"] = [m[k] for k in sorted(m)]
    return out


def format_fehlt(obj) -> list[str]:
    """HIST-WAECHTER1 (c): fehlende Pflichtfelder einer 200-Antwort (leer = in Ordnung; leere series ist erlaubt)."""
    if not isinstance(obj, dict):
        return ["Antwort ist kein Objekt"]
    ser = obj.get("series")
    if not isinstance(ser, list):
        return ["series"]
    fehlt = []
    for feld in ("t", "min"):
        if any(not isinstance(x, dict) or feld not in x for x in ser):
            fehlt.append(f"series[].{feld}")
    return fehlt


def waehle_nachziehen(api, now: float, log=print) -> str | None:
    """NACHZIEHEN: erster Markt (Reihenfolge wie waehle_markt), dessen 7d "fertig" älter als NACHZIEH_ALTER ist und der eine gültige Tabelle hat."""
    import maerkte
    for m in (fremd.MARKT,) + tuple(maerkte.FEST):
        head = api.head(zweig_fuer(m))
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == INDEX), None) if head else None
        try:
            idx = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
        except ValueError:
            idx = {}
        f = (idx.get("fertig") or {}).get(NACHZIEH_RANGE)
        if f and now - float(f) >= NACHZIEH_ALTER and tabelle_lesen(api, m, now, log):
            return m
    return None


class _Sofort:
    """Ausführer ohne Threads (Tests, PARALLEL=1): führt sofort aus und gibt eine erledigte Zukunft zurück."""

    def submit(self, fn, *a):
        f = concurrent.futures.Future()
        try:
            f.set_result(fn(*a))
        except BaseException as e:  # noqa: BLE001
            f.set_exception(e)
        return f

    def shutdown(self, wait=True):
        pass
FALSCHER_PFAD = 5
NACHLADEN_TAGE = 0                 # 0 = kein tägliches Nachladen (Begründung oben)


NEU = "h/neu/"                     # HIST-SICHERN A: Zwischensicherungen nur anhängen (eine kleine Datei je Sicherung), Blöcke 1× je Lauf zusammengeführt


def zweig_fuer(markt: str) -> str:
    """Unser Markt: "historie" (wie bisher, liest hist_train); jeder andere: "historie-<kennung>"."""
    return ZWEIG if markt == fremd.MARKT else f"{ZWEIG}-{markt}"


def tabelle_lesen(api, markt: str, now: float, log=None):
    """(stand, {id: Zeile}) der aktuellen Tabelle des Markts oder None: unser Markt aus dem Zweig "ahledger", jeder andere aus dem Zweig "maerkte"
    (maerkte.pruefen: Kopf-Kennung = Markt). Verworfene Tabelle -> None (mit Meldung)."""
    if markt == fremd.MARKT:
        _meta, tsha = fremd.Shared(api, "historie").read()
        return fremd.parse_table(api.blob_text(tsha), now) if tsha else None
    import maerkte
    head = api.head(maerkte.ZWEIG)
    sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == f"{markt}.txt"), None) if head else None
    if not sha:
        return None
    try:
        return maerkte.pruefen(api.blob_text(sha), markt, now)
    except ValueError as e:
        if log:
            log(f"Historie: Tabelle {markt} verworfen ({e}).")
        return None


def waehle_markt(api, rng: str, now: float | None = None, log=print) -> tuple[str | None, list[str]]:
    """MARKT-ALLIANZ1 (d): EINZELN nacheinander – zuerst unser Markt, dann maerkte.FEST in fester Reihenfolge; der erste, dessen Index für rng noch nicht
    "fertig" meldet UND der eine gültige Tabelle hat. Auflage 06.12. 06:45 (Kette darf nicht hängen): ein Markt ohne gültige Tabelle (leer, 404, verworfen)
    wird übersprungen. Rückgabe (Markt oder None, übersprungene Märkte); None mit übersprungenen = keine Tabelle, None ohne = alle fertig."""
    import maerkte
    now = time.time() if now is None else now
    uebersprungen = []
    for m in (fremd.MARKT,) + tuple(maerkte.FEST):
        head = api.head(zweig_fuer(m))
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == INDEX), None) if head else None
        try:
            idx = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
        except ValueError:
            idx = {}
        if (idx.get("fertig") or {}).get(rng):
            continue
        if not tabelle_lesen(api, m, now, log):
            uebersprungen.append(m)
            log(f"Historie: {m} übersprungen: keine Tabelle.")
            continue
        return m, uebersprungen
    return None, uebersprungen


def neu_block(pfad: str) -> str | None:
    """HIST-VOLLGAS1 Speicher: neu-Dateien je Block ("h/neu/<Start>-<n>-<NNNN>.json.gz") -> Block-Pfad; ältere gemischte ("h/neu/<Start>-<n>.json.gz")
    -> None."""
    teile = pfad[len(NEU):-len(".json.gz")].split("-")
    return f"h/{teile[2]}.json.gz" if len(teile) == 3 and teile[2].isdigit() else None


def neu_schluessel(pfad: str) -> tuple:
    """Zeitliche Reihenfolge der neu-Dateien: (Lauf-Start, Nummer, Block)."""
    teile = pfad[len(NEU):-len(".json.gz")].split("-")
    return tuple(int(x) if x.isdigit() else 0 for x in teile) + (0,) * (3 - len(teile))


def neu_dateien(t0: float, nr: int, teil: dict) -> dict:
    """Eine Zwischensicherung als neu-Dateien JE BLOCK (Zusammenführen und Leser brauchen so nie alle Antworten gleichzeitig im Speicher)."""
    out: dict[str, dict] = {}
    for iid, ranges in teil.items():
        out.setdefault(f"{NEU}{int(t0)}-{nr:03d}-{int(iid) // BLOCK:04d}.json.gz", {})[iid] = ranges
    return out


def block_pfad(iid: int) -> str:
    return f"h/{iid // BLOCK:04d}.json.gz"


def reihenfolge(table: dict) -> list[int]:
    """Items der aktuellen Tabelle nach Tagesumsatz absteigend (median × absatz_x10), gleiche -> kleinere ID zuerst."""
    def umsatz(t):
        return (t[0] or 0) * (t[7] or 0)
    return sorted(table, key=lambda i: (-umsatz(table[i]), i))


def schluessel(obj, tiefe: int = 2) -> list[str]:
    """Nur die Schlüssel-NAMEN der Antwort (bis Tiefe 2) – zum Messen des Aufbaus, ohne Werte."""
    out: list[str] = []

    def geh(o, pre, t):
        if isinstance(o, dict):
            for k in sorted(o):
                out.append(pre + str(k))
                if t > 1:
                    geh(o[k], pre + str(k) + ".", t - 1)
        elif isinstance(o, list) and o:
            geh(o[0], pre + "[]", t)
    geh(obj, "", tiefe)
    return out[:60]


def _je_range(v, standard: str) -> dict:
    """Index-/Block-Eintrag eines Items als {range: …}; ältere Form (ohne range) gilt als <standard>."""
    if isinstance(v, dict) and v and set(v) <= set(RANGES):
        return dict(v)
    return {standard: v}


class Historie:
    def __init__(self, api, get, version: str, sleep=time.sleep, clock=time.time, log=print, schluessel_wert: str | None = None,
                 markt: str | None = None, voll: bool = False, ausfuehrer=None, nachziehen: bool = False):
        self.api, self.get, self.sleep, self.clock, self.log = api, get, sleep, clock, log
        self.voll = voll                                                 # HIST-VOLLGAS1: run() setzt True; ohne -> bisheriger Takt (HIST-TAKT)
        self.ausfuehrer = ausfuehrer
        self.markt = markt or fremd.MARKT                                  # MARKT-ALLIANZ1 (d): je Markt eigener Zweig und Index, nie gemischt
        self.zweig = zweig_fuer(self.markt)
        self.ua = f"RaidMasterUploader/{version} (AHSentinel; Preisgeschichte)"
        self._key = (schluessel_wert or "").strip() or None
        self.range = RANGE_MIT if self._key else RANGE_OHNE
        self.nachziehen = nachziehen                                       # HIST-WAECHTER1 (a): range 7d, offen = vor dem letzten "fertig" geholt
        if nachziehen:
            self.range = NACHZIEH_RANGE

    def _kopf(self) -> dict:
        k = {"User-Agent": self.ua, "Accept": "application/json"}
        if self._key:
            k["Authorization"] = f"Bearer {self._key}"
        return k

    def _lesen(self):
        head = self.api.head(self.zweig)
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)} if head else {}
        index = {}
        if files.get(INDEX):
            try:
                index = json.loads(self.api.blob_text(files[INDEX]).decode("utf-8"))
            except ValueError:
                self.log("Historie: index.json unlesbar – beginne den Index neu (Blöcke bleiben).")
        if index.get("format") != 2:                                    # Fassung 1 (c1283f7c) kannte keine range: gilt als 30d
            index = {"format": 2, "nennung": fremd.NENNUNG, "markt": self.markt, "schema": index.get("schema"),
                     "items": {i: _je_range(v, RANGE_MIT) for i, v in (index.get("items") or {}).items()},
                     "fertig": {}, "nicht_vor": index.get("nicht_vor") or 0, "laeufe": int(index.get("laeufe") or 0)}
        if index.get("markt") != self.markt:                             # nie Märkte mischen
            raise ValueError(f"Index im Zweig {self.zweig} nennt einen anderen Markt")
        return head, files, index

    def _tabelle(self, t0: float):
        """Aktuelle Tabelle des Markts (tabelle_lesen)."""
        return tabelle_lesen(self.api, self.markt, t0, self.log)

    def _sichern(self, head, files, index, bloecke: dict, entfernen=(), verschieben=None) -> tuple[str, dict]:
        """bloecke: {Pfad: Inhalt} (Blöcke oder h/neu/-Dateien) schreiben, entfernen: Pfade aus dem Baum nehmen, verschieben: {neuer Pfad: Prüfwert}
        (bestehender Inhalt unverändert unter neuem Pfad); dazu index.json. Ein Commit."""
        t_an = self.clock()
        entries = {p: s for p, s in files.items() if p not in set(entfernen)}
        entries.update(verschieben or {})
        groesse = 0
        for p, inhalt in bloecke.items():
            roh = gzip.compress(json.dumps(inhalt, sort_keys=True, separators=(",", ":")).encode("utf-8"), mtime=0)
            groesse += len(roh)
            entries[p] = self.api.blob(roh)
        entries[INDEX] = self.api.blob(json.dumps(index, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        base = self.api.tree_of.get(head) if head else None
        tree = self.api.make_tree(entries, base=base, old=files if base else None)
        commit = self.api.commit("AHledger-Preisgeschichte (privat, fürs Training)", tree)
        if head:
            self.api.set_ref(self.zweig, commit)
        elif not self.api.create_ref(self.zweig, commit):
            self.api.set_ref(self.zweig, commit)
        neu_head = self.api.head(self.zweig)
        neu_files = {e.get("path"): e.get("sha") for e in self.api.tree(neu_head)}
        self.log(f"Historie: Sicherung – {len(bloecke)} Datei(en), {len(entfernen)} entfernt, {groesse / 1048576:.2f} MB, {self.clock() - t_an:.0f} s.")
        return neu_head, neu_files

    def _zusammenfuehren(self, head, files, index) -> tuple[str, dict]:
        """HIST-SICHERN A: alle h/neu/-Dateien (älteste zuerst) in ihre Blöcke; jeder Block 1× gelesen + 1× geschrieben; ein Commit.
        Eine unlesbare neu-Datei bleibt liegen (nichts verloren); ein GitHub-Fehler bricht ab, BEVOR etwas entfernt wird.
        Auflage (1) Prüfung 04:55: ein UNLESBARER Block wird NIE überschrieben: er wird unverändert nach kaputt/ verschoben (bleibt zur Untersuchung, liegt
        ausserhalb h/, Leser sehen ihn nicht), seine Items, die NICHT in einer neu-Datei stehen, werden im Index wieder "offen" (neu geholt). Die neu-Dateien,
        die Items dieses Blocks enthalten, bleiben liegen und werden beim nächsten Lauf in den dann neuen Block geführt.
        HIST-VOLLGAS1 Speicher: Block für Block – nur dieser Block und SEINE neu-Dateien im Speicher; der fertige Block geht sofort als Datei hoch.
        Ältere gemischte neu-Dateien (ohne Block im Namen) werden ganz gelesen (klein, aus Läufen vor VOLLGAS1)."""
        neu = sorted((p for p in files if p.startswith(NEU) and p.endswith(".json.gz")), key=neu_schluessel)
        if not neu:
            return head, files
        gemischt: dict[str, dict] = {}
        je_block: dict[str, list[str]] = {}
        for q in neu:
            b = neu_block(q)
            if b:
                je_block.setdefault(b, []).append(q)
                continue
            try:
                gemischt[q] = json.loads(gzip.decompress(self.api.blob_text(files[q])).decode("utf-8"))
            except (ValueError, OSError):
                self.log(f"Historie: {q} unlesbar – bleibt liegen.")
                continue
            for i in gemischt[q]:
                je_block.setdefault(block_pfad(int(i)), [])
        if not je_block:
            return head, files
        fertige: dict[str, str] = {}                                       # Block -> Prüfwert der neuen Datei
        kaputt: list[str] = []
        ok_q, schlecht_q = set(), set()
        groesse = 0
        for p in sorted(je_block):
            quellen = sorted([(neu_schluessel(q), q) for q in je_block[p]]
                             + [(neu_schluessel(q), q) for q, t in gemischt.items() if any(block_pfad(int(i)) == p for i in t)])
            teile = []
            for _k, q in quellen:
                if q in gemischt:
                    teile.append((q, {i: v for i, v in gemischt[q].items() if block_pfad(int(i)) == p}))
                    continue
                try:
                    teile.append((q, json.loads(gzip.decompress(self.api.blob_text(files[q])).decode("utf-8"))))
                except (ValueError, OSError):
                    self.log(f"Historie: {q} unlesbar – bleibt liegen.")
                    schlecht_q.add(q)
            block = {}
            if files.get(p):
                roh = self.api.blob_text(files[p])                    # GitHub-Fehler -> Abbruch vor jeder Änderung
                try:
                    block = json.loads(gzip.decompress(roh).decode("utf-8"))
                except (ValueError, OSError):
                    kaputt.append(p)
                    in_neu = {i for _q, t in teile for i in t}
                    lo = int(p[2:6]) * BLOCK
                    wieder = [i for i in index["items"] if lo <= int(i) < lo + BLOCK and i not in in_neu]
                    for i in wieder:
                        del index["items"][i]
                    schlecht_q.update(q for _q, q in quellen)
                    self.log(f"Historie: {p} unlesbar – NICHT überschrieben, nach kaputt/ verschoben; {len(wieder)} Item(s) wieder offen.")
                    continue
            for q, t in teile:
                for iid, ranges in t.items():
                    eintrag = _je_range(block[iid], RANGE_MIT) if iid in block else {}
                    for rr, v in ranges.items():                          # NACHZIEHEN: vereinigen statt ersetzen (nichts geht verloren)
                        eintrag[rr] = vereine(eintrag.get(rr), v)
                    block[iid] = eintrag
                ok_q.add(q)
            roh = gzip.compress(json.dumps(block, sort_keys=True, separators=(",", ":")).encode("utf-8"), mtime=0)
            groesse += len(roh)
            fertige[p] = self.api.blob(roh)
            del block, teile
        entfernen = sorted(ok_q - schlecht_q) + kaputt
        verschieben = dict(fertige)
        for p in kaputt:
            verschieben[f"kaputt/{p.replace('/', '_')}-{int(self.clock())}"] = files[p]
        n_q = len(ok_q - schlecht_q)
        self.log(f"Historie: {n_q} Zwischensicherung(en) in {len(fertige)} Block/Blöcke zusammengeführt ({groesse / 1048576:.2f} MB)"
                 + (f"; {len(schlecht_q)} bleiben (unlesbar/kaputter Block)" if schlecht_q else "") + ".")
        return self._sichern(head, files, index, {}, entfernen=entfernen, verschieben=verschieben)

    def lauf(self) -> str:
        t0 = self.clock()
        r = self.range
        head, files, index = self._lesen()
        head, files = self._zusammenfuehren(head, files, index)           # HIST-SICHERN A: Zwischensicherungen des letzten Laufs (auch nach Abbruch)
        if t0 < float(index.get("nicht_vor") or 0):
            self.log(f"Historie: gebremst bis {time.strftime('%d.%m. %H:%M', time.gmtime(index['nicht_vor']))} UTC – 0 Abrufe.")
            return "gebremst"
        tab = self._tabelle(t0)
        if not tab:
            self.log(f"Historie: keine aktuelle Tabelle für {self.markt} – Reihenfolge unbekannt, 0 Abrufe.")
            return "keine_tabelle"
        _stand, table = tab
        items = index["items"]
        alle = reihenfolge(table)

        stichtag = int((index.get("fertig") or {}).get(r) or 0) if self.nachziehen else 0

        def ist_offen(i):
            e = items.get(str(i), {}).get(r)
            return e is None or (bool(stichtag) and int(e[1]) <= stichtag)   # gleiche Sekunde wie "fertig" = noch vor dem Stichtag
        offen = [i for i in alle if ist_offen(i)]
        if not offen:
            index["fertig"][r] = int(t0) if self.nachziehen else (index["fertig"].get(r) or int(t0))
            self._sichern(head, files, index, {})                          # HIST-KETTE-MARKTWECHSEL: "fertig" muss im Index stehen, sonst wählt run() ihn wieder
            self.log(f"Historie: alle {len(alle)} Items mit range {r} geholt – 0 Abrufe.")
            return "fertig"
        if self.voll and t0 < float(index.get("alt_bis") or 0):
            self.log(f"Historie: alter Takt bis {time.strftime('%d.%m. %H:%M', time.gmtime(index['alt_bis']))} UTC (nach 3× 429).")
        elif self.voll:
            return self._lauf_voll(t0, r, head, files, index, alle, ist_offen)
        # Befund AHL-HIST1-TOP (Supervisor 05.12. 21:58): zuerst die offenen Top ERSTLAUF (Pause ERST_PAUSE), danach IM SELBEN Lauf der Rest
        # (Pause REST_PAUSE) bis REST_JE_LAUF Rest-Items / Zeitgrenze – sonst erzeugen neu in die Top gerutschte Items Mini-Läufe.
        top_offen = [i for i in alle[:ERSTLAUF] if ist_offen(i)]
        rest_offen = [i for i in alle[ERSTLAUF:] if ist_offen(i)]
        faktor = max(1.0, float(index.get("pause_faktor") or 1))
        erst_p, rest_p = min(ERST_PAUSE * faktor, PAUSE_MAX), min(REST_PAUSE * faktor, PAUSE_MAX)
        takt = 0.0 if self._key else min(MIN_TAKT * faktor, PAUSE_MAX)      # HIST-TAKT: ohne Schlüssel Takt statt Rest-Pause
        if takt:
            rest_p = 0.0
        grenze = REST_JE_LAUF_MIT if self._key else REST_JE_LAUF
        wahl = [(i, erst_p) for i in top_offen] + [(i, rest_p) for i in rest_offen[:grenze]]
        art = f"Top {ERSTLAUF}: {len(top_offen)} offen, Rest bis {grenze}"
        letzter_beginn = None
        teil: dict[str, dict] = {}                                         # HIST-SICHERN A: {id: {range: Antwort}} seit der letzten Sicherung
        nr = [0]

        def neu_datei() -> dict:
            if not teil:
                return {}
            nr[0] += 1
            return neu_dateien(t0, nr[0], teil)
        abrufe = ok = 0
        erfolg = False
        ohne_erfolg_404 = fehler_folge = 0
        grund = "Grenze je Lauf"
        zeiten: list[float] = []                                           # Antwortzeiten (Messung AHL-HIST1-SCHNELL)
        status_zahl = {429: 0, 403: 0, 503: 0}

        def fehler(text):
            nonlocal fehler_folge
            fehler_folge += 1
            self.log(f"Historie: Item {iid}: {text}.")
            return fehler_folge >= 3

        try:
            for iid, pause in wahl:
                if abrufe:                                                  # warten = Pause, ohne Schlüssel mindestens bis zum Takt
                    pause = max(pause, letzter_beginn + takt - self.clock()) if takt else pause
                if self.clock() - t0 + (pause if abrufe else 0) >= MAX_DAUER:      # kein Abruf beginnt an oder nach der Zeitgrenze
                    grund = "Zeitgrenze"
                    break
                if abrufe and pause > 0:
                    self.sleep(pause)
                t = self.clock()
                letzter_beginn = t
                abrufe += 1
                try:
                    st, h, body = self.get(API.format(markt=self.markt, iid=iid, range=r), self._kopf())
                    zeiten.append(self.clock() - t)
                    if st in status_zahl:
                        status_zahl[st] += 1
                except Exception as e:  # noqa: BLE001
                    if fehler(f"kein Netz ({fremd.net_reason(e)})"):
                        grund = "3 Fehler hintereinander"
                        break
                    continue
                if st in (429, 503):
                    warte = max(3600, fremd.retry_after(h, t))
                    index["nicht_vor"] = int(t + warte)
                    if min(ERST_PAUSE, REST_PAUSE) * faktor < PAUSE_MAX:              # folgende Läufe langsamer (nie schneller nach 429)
                        index["pause_faktor"] = faktor * 2
                    grund = f"HTTP {st}, Pause {warte // 60} Min."
                    break
                if st == 403:
                    grund = f"HTTP 403 – range {r} nicht erlaubt ({'Schlüssel prüfen' if self._key else 'ohne Schlüssel'}), nichts gemerkt"
                    break
                if st == 404:
                    if erfolg:
                        items.setdefault(str(iid), {})[r] = [404, int(t), 0]
                    else:
                        ohne_erfolg_404 += 1
                        if ohne_erfolg_404 >= FALSCHER_PFAD:
                            grund = f"{FALSCHER_PFAD}× 404 ohne einen Erfolg – Abruf-Pfad prüfen (Verdacht), nichts gesperrt"
                            break
                    continue
                if st != 200 or not body or len(body) > MAX_ANTWORT:
                    if fehler(f"HTTP {st}" if st != 200 else "Antwort leer oder zu gross"):
                        grund = "3 Fehler hintereinander"
                        break
                    continue
                try:
                    obj = json.loads(body.decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    if fehler("kein JSON"):
                        grund = "3 Fehler hintereinander"
                        break
                    continue
                fehler_folge = 0
                erfolg = True
                if not index.get("schema"):
                    index["schema"] = schluessel(obj)
                    self.log("Historie: Aufbau der Antwort (nur Schlüssel): " + ", ".join(index["schema"]) + ".")
                teil.setdefault(str(iid), {})[r] = obj                    # HIST-SICHERN A: nur sammeln, kein Block lesen
                items.setdefault(str(iid), {})[r] = [200, int(t), len(body)]
                ok += 1
                if ok % SICHERN_ALLE == 0:
                    head, files = self._sichern(head, files, index, neu_datei())
                    teil = {}
        except Exception as e:  # noqa: BLE001 – AHL-HIST1-502b: Geholtes nicht verlieren, dann den Fehler weitergeben
            if abrufe:
                try:
                    n_teil = len(teil)
                    self._sichern(head, files, index, neu_datei())
                    self.log(f"Historie: Lauf bricht ab ({type(e).__name__}) – {n_teil} geholte Item(s) vorher gesichert.")
                except Exception as e2:  # noqa: BLE001
                    self.log(f"Historie: Sichern vor dem Abbruch scheiterte ({type(e2).__name__}: {str(e2)[:200]}).")
            raise
        index["laeufe"] = int(index.get("laeufe") or 0) + 1
        rest = len([i for i in alle if ist_offen(i)])
        if rest == 0:
            index["fertig"][r] = int(self.clock())
        if abrufe:
            self._sichern(head, files, index, neu_datei())
        mit = sum(1 for v in items.values() if (v.get(r) or [0])[0] == 200)
        ohne = sum(1 for v in items.values() if (v.get(r) or [0])[0] == 404)
        med = sorted(zeiten)[len(zeiten) // 2] if zeiten else 0.0
        tempo = f"Pausen {erst_p:g} s / Takt {takt:g} s" if takt else f"Pausen {erst_p:g}/{rest_p:g} s"
        self.log(f"Historie ({art}, range {r}, {tempo}): {abrufe} Abrufe ({ok} mit Geschichte), Ende: "
                 f"{grund if rest else 'alle geholt'}; gesamt {mit} mit Geschichte, {ohne} ohne, noch offen {rest}; Dauer {self.clock() - t0:.0f} s; "
                 f"Antwortzeit Median {med:.2f} s; 429: {status_zahl[429]}, 503: {status_zahl[503]}, 403: {status_zahl[403]}.")
        return "fertig" if rest == 0 else ("gebremst" if index.get("nicht_vor", 0) > t0 else "weiter")

    def _lauf_voll(self, t0, r, head, files, index, alle, ist_offen) -> str:
        """HIST-VOLLGAS1 (1): 95 % der AHledger-Grenze. Ein gemeinsamer Takt (60/Rate ab BEGINN des vorigen Abrufs) UND ein gleitendes 60-s-Fenster
        (nie mehr als floor(Rate) Beginne in 60 s) für höchstens PARALLEL gleichzeitige Abrufe. Keine neuen Abrufe in PAUSE_MINUTEN (Stunden-Job).
        Jede 429/503: Takt ×2 für den Rest des Laufs, Retry-After abwarten; VOLL_429_MAX -> Lauf endet, danach ALT_DAUER der alte Takt.
        Zwischensicherung alle SICHERN_ALLE_VOLL (nur anhängen, h/neu/). Ergebnis-Behandlung wie im alten Weg (403, 404, Fehlerfolge, JSON)."""
        rate = rate_je_minute(t0, bool(self._key))
        faktor = min(max(1.0, float(index.get("takt_faktor") or 1)), TAKT_FAKTOR_MAX)     # HIST-KETTE-FEHLER: nach Fehler-Abbruch Takt ×2
        takt = 60.0 / rate * faktor
        fenster_max = int(rate)
        zeit_pause = zeit_takt = zeit_sichern = 0.0                       # TEMPO: Messung je Lauf
        pause_bis = float(index.get("pause_bis") or 0)
        jetzt0 = self.clock()
        if pause_bis > jetzt0:
            w = min(pause_bis - jetzt0, FEHLER_PAUSE + 60)                # Schutz gegen einen falschen Wert im Index
            self.log(f"Historie: Pause nach Fehler-Abbruch ({int(index.get('fehler_abbrueche') or 0)}. in Folge) – warte {w:.0f} s, Takt ×{faktor:g}.")
            self.sleep(w)
            zeit_pause += w
        top_offen = [i for i in alle[:ERSTLAUF] if ist_offen(i)]
        rest_offen = [i for i in alle[ERSTLAUF:] if ist_offen(i)]
        wahl = top_offen + rest_offen[:REST_JE_LAUF_VOLL]
        art = f"voll {rate:g}/Min., Takt {takt:.4f} s, parallel {PARALLEL}, Top {ERSTLAUF}: {len(top_offen)} offen"
        if faktor > 1:
            art += f", Takt ×{faktor:g} nach Fehler-Abbruch"
        items = index["items"]
        teil: dict[str, dict] = {}
        nr = [0]

        def neu_datei() -> dict:
            if not teil:
                return {}
            nr[0] += 1
            return neu_dateien(t0, nr[0], teil)
        beginne: deque = deque()
        letzter = None
        nicht_vor_intern = 0.0
        abrufe = ok = 0
        erfolg = False
        ohne_erfolg_404 = fehler_folge = n429 = 0
        grund = "Grenze je Lauf"
        zeiten: list[float] = []
        status_zahl = {429: 0, 403: 0, 503: 0}
        stop = False
        halt = False                                                       # True -> Kette NICHT weiter (403, 404, 429-Grenze)
        fehler_abbruch = False                                             # HIST-KETTE-FEHLER: Lauf endet, Kette geht nach Pause weiter
        format_folge, format_stop, neue_felder_gemeldet = 0, False, False  # HIST-WAECHTER1 (c)
        stufen = tuple(x for x in STUFEN if x >= PARALLEL) if PARALLEL > 1 else (1,)   # HIST-TEMPO2
        gemerkt = int(index.get("parallel") or 0)
        i0 = max([k for k, x in enumerate(stufen) if x <= gemerkt] or [0])
        S = {"i": i0, "ober": len(stufen) - 1, "n": 0, "z": [], "to": 0, "q": 0, "med": {}, "fenster": 0}
        spitze = 0
        wechsel: list[str] = []
        je_minute: dict[int, list[float]] = {}
        n_timeout = timeout_folge = n_nochmal = 0
        nochmal: deque = deque()                                           # (Item, Abrufe beim Timeout)
        nochmal_ids: set = set()
        ex = self.ausfuehrer or (concurrent.futures.ThreadPoolExecutor(max_workers=max(stufen)) if max(stufen) > 1 else _Sofort())
        laufend: dict = {}
        it = iter(wahl)

        def abruf(iid):
            a = self.clock()
            st, h, body = self.get(API.format(markt=self.markt, iid=iid, range=r), self._kopf())
            return st, h, body, self.clock() - a

        def naechstes():
            nonlocal n_nochmal
            if nochmal and abrufe - nochmal[0][1] >= TIMEOUT_NOCHMAL_NACH:
                n_nochmal += 1
                return nochmal.popleft()[0]
            x = next(it, None)
            if x is None and nochmal:
                n_nochmal += 1
                return nochmal.popleft()[0]
            return x

        def stufe_messen(tag, e, st, dauer):
            """HIST-TEMPO2 (2): nur Antworten, deren Abruf in der JETZIGEN Stufe begann; nach STUFE_PROBE entscheiden."""
            i = S["i"]
            if tag != stufen[i] or len(stufen) == 1:
                return
            S["n"] += 1
            if e is not None:
                S["to"] += 1 if ist_timeout(e) else 0
            else:
                S["z"].append(dauer)
                S["q"] += 1 if st in (429, 503) else 0
            if S["n"] < STUFE_PROBE:
                return
            z = sorted(S["z"])
            med = z[len(z) // 2] if z else float("inf")
            S["med"][stufen[i]] = med
            unten = S["med"].get(stufen[i - 1]) if i > 0 else None
            gehaeuft = (S["to"] >= 2 and S["to"] * 10 >= S["n"]) or S["q"] >= 2
            langsam = unten is not None and med > unten * STUFE_ANSTIEG and med > STUFE_MEDIAN_MIN
            S["fenster"] += 1
            if (gehaeuft or langsam) and i > 0:
                S["i"] = S["ober"] = i - 1
                was = "zurück"
            elif not gehaeuft and i < S["ober"]:
                S["i"] = i + 1
                was = "hoch"
            else:
                was = ""
            if was:
                text = (f"Stufe {stufen[i]}: {S['n']} Antworten, Median {med:.2f} s" + (f" (Stufe {stufen[i - 1]}: {unten:.2f} s)" if unten is not None else "")
                        + f", Timeouts {S['to']}, 429/503 {S['q']} -> {was} auf {stufen[S['i']]} gleichzeitig")
                wechsel.append(f"Abruf {abrufe}: {text}")
                self.log(f"Historie: {text}.")
            S["n"], S["z"], S["to"], S["q"] = 0, [], 0, 0

        def frueheste(jetzt: float) -> tuple[float, float]:
            """(frühester Beginn, Anteil davon durch die Stunden-Job-Pause)."""
            t = jetzt
            if letzter is not None:
                t = max(t, letzter + takt)
            while beginne and beginne[0] <= t - 60:
                beginne.popleft()
            if len(beginne) >= fenster_max:
                t = max(t, beginne[len(beginne) - fenster_max] + 60 + 1e-6)
            t = max(t, nicht_vor_intern)
            m = time.gmtime(t).tm_min
            if PAUSE_MINUTEN[0] <= m < PAUSE_MINUTEN[1]:
                p = (int(t) // 3600) * 3600 + PAUSE_MINUTEN[1] * 60
                return p, p - t
            return t, 0.0

        try:
            while True:
                while not stop and len(laufend) < stufen[S["i"]]:
                    iid = naechstes()
                    if iid is None:
                        break
                    jetzt = self.clock()
                    t, p_anteil = frueheste(jetzt)
                    if t - t0 >= MAX_DAUER:                              # kein Abruf beginnt an oder nach der Zeitgrenze
                        grund, stop = "Zeitgrenze", True
                        break
                    if t > jetzt:
                        self.sleep(t - jetzt)
                        zeit_pause += min(p_anteil, t - jetzt)
                        zeit_takt += t - jetzt - min(p_anteil, t - jetzt)
                    t = self.clock()
                    letzter = t
                    beginne.append(t)
                    abrufe += 1
                    laufend[ex.submit(abruf, iid)] = (iid, t, stufen[S["i"]])
                    spitze = max(spitze, len(laufend))
                if not laufend:
                    break
                fertig_f, _ = concurrent.futures.wait(list(laufend), return_when=concurrent.futures.FIRST_COMPLETED)
                for fut in sorted(fertig_f, key=lambda f: laufend[f][1]):
                    iid, t, tag = laufend.pop(fut)
                    fe = fut.exception()
                    if fe is not None and not isinstance(fe, Exception):
                        raise fe                                                   # z. B. KeyboardInterrupt: nicht verschlucken
                    if fe is None:
                        st, h, body, dauer = fut.result()
                    else:
                        st = h = body = dauer = None
                    stufe_messen(tag, fe, st, dauer)
                    if fe is None:
                        timeout_folge = 0                                          # eine Antwort kam: das Netz ist da
                        zeiten.append(dauer)
                        je_minute.setdefault(int((t - t0) // 60), []).append(dauer)
                        if st in status_zahl:
                            status_zahl[st] += 1
                    elif ist_timeout(fe):                                          # HIST-TEMPO2 (3): später erneut, nicht "3 Fehler"
                        n_timeout += 1
                        timeout_folge += 1
                        neu_dran = iid not in nochmal_ids
                        if neu_dran:
                            nochmal_ids.add(iid)
                            nochmal.append((iid, abrufe))
                        self.log(f"Historie: Item {iid}: Zeitüberschreitung ({HIST_TIMEOUT} s) – " +
                                 ("kommt später noch 1× dran." if neu_dran else "bleibt offen (nächster Lauf)."))
                        if timeout_folge >= max(TIMEOUT_FOLGE_MIN, 2 * stufen[S["i"]]):
                            grund, stop, fehler_abbruch = f"{timeout_folge} Zeitüberschreitungen hintereinander", True, True
                        continue
                    else:
                        e = fe
                        fehler_folge += 1
                        self.log(f"Historie: Item {iid}: kein Netz ({fremd.net_reason(e)}).")
                        if fehler_folge >= 3:
                            grund, stop, fehler_abbruch = "3 Fehler hintereinander", True, True
                        continue
                    if st in (429, 503):
                        n429 += 1
                        warte = fremd.retry_after(h, t)
                        nicht_vor_intern = max(nicht_vor_intern, t + warte)
                        if n429 >= VOLL_429_MAX:
                            index["alt_bis"] = int(t + ALT_DAUER)
                            if warte:
                                index["nicht_vor"] = int(t + warte)
                            grund, stop = (f"{VOLL_429_MAX}× HTTP 429/503 – nächste Läufe alter Takt ({MIN_TAKT:g} s) bis "
                                           f"{time.strftime('%d.%m. %H:%M', time.gmtime(index['alt_bis']))} UTC"), True
                            halt = True
                        else:
                            takt *= 2                                     # nie schneller nach 429
                            self.log(f"Historie: HTTP {st} ({n429}.) – Takt jetzt {takt:.4f} s" + (f", warte {warte:.0f} s" if warte else "") + ".")
                        continue
                    if st == 403:
                        grund, stop, halt = f"HTTP 403 – range {r} nicht erlaubt ({'Schlüssel prüfen' if self._key else 'ohne Schlüssel'}), nichts gemerkt", True, True
                        continue
                    if st == 404:
                        if erfolg:
                            items.setdefault(str(iid), {})[r] = [404, int(t), 0]
                        else:
                            ohne_erfolg_404 += 1
                            if ohne_erfolg_404 >= FALSCHER_PFAD:
                                grund, stop, halt = f"{FALSCHER_PFAD}× 404 ohne einen Erfolg – Abruf-Pfad prüfen (Verdacht), nichts gesperrt", True, True
                        continue
                    obj = None
                    if st == 200 and body and len(body) <= MAX_ANTWORT:
                        try:
                            obj = json.loads(body.decode("utf-8"))
                        except (ValueError, UnicodeDecodeError):
                            obj = None
                    if obj is None:
                        fehler_folge += 1
                        self.log(f"Historie: Item {iid}: {('HTTP ' + str(st)) if st != 200 else 'Antwort leer, zu gross oder kein JSON'}.")
                        if fehler_folge >= 3:
                            grund, stop, fehler_abbruch = "3 Fehler hintereinander", True, True
                        continue
                    fehlt = format_fehlt(obj)                                   # HIST-WAECHTER1 (c)
                    if fehlt:
                        format_folge += 1
                        self.log(f"Historie: Item {iid}: Antwort ohne {', '.join(fehlt)} – nicht gespeichert (alte Daten bleiben).")
                        if format_folge >= FORMAT_FOLGE:
                            index["format_geaendert"] = {"zeit": int(t), "fehlend": fehlt, "schluessel": schluessel(obj)[:40]}
                            grund, stop, halt, format_stop = f"FORMAT GEÄNDERT – {FORMAT_FOLGE}× ohne {', '.join(fehlt)}; nichts davon gespeichert", True, True, True
                        continue
                    format_folge = 0
                    index.pop("format_geaendert", None)
                    fehler_folge = 0
                    erfolg = True
                    if not index.get("schema"):
                        index["schema"] = schluessel(obj)
                        self.log("Historie: Aufbau der Antwort (nur Schlüssel): " + ", ".join(index["schema"]) + ".")
                    elif not neue_felder_gemeldet:
                        neu_f = sorted(set(schluessel(obj)) - set(index["schema"]))
                        if neu_f:
                            neue_felder_gemeldet = True
                            index["schema_neu"] = {"zeit": int(t), "felder": neu_f[:40]}
                            self.log("Historie: neue Felder in der Antwort (nur gemeldet): " + ", ".join(neu_f[:40]) + ".")
                    teil.setdefault(str(iid), {})[r] = obj
                    items.setdefault(str(iid), {})[r] = [200, int(t), len(body)]
                    ok += 1
                    if ok % SICHERN_ALLE_VOLL == 0:
                        a_s = self.clock()
                        head, files = self._sichern(head, files, index, neu_datei())
                        zeit_sichern += self.clock() - a_s
                        teil = {}
        except Exception as e:  # noqa: BLE001 – wie 502b: Geholtes nicht verlieren
            if abrufe:
                try:
                    n_teil = len(teil)
                    self._sichern(head, files, index, neu_datei())
                    self.log(f"Historie: Lauf bricht ab ({type(e).__name__}) – {n_teil} geholte Item(s) vorher gesichert.")
                except Exception as e2:  # noqa: BLE001
                    self.log(f"Historie: Sichern vor dem Abbruch scheiterte ({type(e2).__name__}: {str(e2)[:200]}).")
            raise
        finally:
            ex.shutdown(wait=True)
        index["laeufe"] = int(index.get("laeufe") or 0) + 1
        rest = len([i for i in alle if ist_offen(i)])
        if rest == 0:
            index["fertig"][r] = int(self.clock())
        kette = ""
        gestoppt = False
        stufe_ende = stufen[max(S["i"] - 1, 0)] if fehler_abbruch else stufen[S["i"]]   # HIST-TEMPO2: nach Fehler-Abbruch eine Stufe tiefer starten
        if len(stufen) > 1:
            index["parallel"] = stufe_ende
        if fehler_abbruch and rest:                                        # HIST-KETTE-FEHLER
            n = (0 if ok else int(index.get("fehler_abbrueche") or 0)) + 1   # Lauf mit Erfolgen: die Folge beginnt neu (er war nicht aussichtslos)
            if n >= KETTE_FEHLER_MAX:
                index["fehler_abbrueche"], index["takt_faktor"], index["pause_bis"] = 0, 1, 0   # von Hand neu angestossen: wieder volle Versuche
                index["kette_gestoppt"] = int(self.clock())
                gestoppt = True
                kette = f" KETTE GESTOPPT: {n} Fehler-Abbrüche in Folge – Netz/AHledger prüfen, dann von Hand anstossen."
            else:
                index["fehler_abbrueche"] = n
                index["takt_faktor"] = min((1.0 if ok else faktor) * 2, TAKT_FAKTOR_MAX)
                index["pause_bis"] = int(math.ceil(self.clock() + FEHLER_PAUSE))   # aufgerundet: nie kürzer als 5 Min.
                kette = (f" Fehler-Abbruch {n}/{KETTE_FEHLER_MAX} in Folge – Kette geht weiter: nächster Lauf nach {FEHLER_PAUSE // 60} Min. Pause, "
                         f"Takt ×{index['takt_faktor']:g}.")
        elif ok and (index.get("fehler_abbrueche") or float(index.get("takt_faktor") or 1) != 1 or index.get("pause_bis")):
            index["fehler_abbrueche"], index["takt_faktor"], index["pause_bis"] = 0, 1, 0
            kette = " Fehlerfolge zurückgesetzt (Takt wieder ×1)."
        if abrufe:
            a_s = self.clock()
            self._sichern(head, files, index, neu_datei())
            zeit_sichern += self.clock() - a_s
        mit = sum(1 for v in items.values() if (v.get(r) or [0])[0] == 200)
        ohne = sum(1 for v in items.values() if (v.get(r) or [0])[0] == 404)
        sz = sorted(zeiten)
        med = sz[len(sz) // 2] if sz else 0.0
        mittel = sum(sz) / len(sz) if sz else 0.0
        p90 = sz[min(len(sz) - 1, int(len(sz) * 0.9))] if sz else 0.0
        dauer = self.clock() - t0
        # Befund HIST-VOLLGAS1-TEMPO: Messwerte je Lauf (Ursache belegen, erst dann ändern); die Zusammenfassung bleibt die LETZTE Zeile
        netto = max(dauer - zeit_pause, 1e-9)
        tempo = ok / netto * 60
        self.log(f"Historie Fortschritt {self.markt} range {r}: erledigt {len(alle) - rest} von {len(alle)}, Tempo {tempo:.0f}/Min. (ohne Pausen), Rest ca. "
                 + (f"{rest / tempo / 60:.1f} Std." if tempo > 0 else "unbekannt (0 geholt)."))
        self.log(f"Historie Tempo: gleichzeitig Spitze {spitze}, Mittel {sum(sz) / max(dauer, 1e-9):.2f} (Summe Antwortzeiten / Dauer), Stufe Start "
                 f"{stufen[i0]} Ende {stufen[S['i']]} (nächster Lauf {stufe_ende}); Zeitüberschreitungen {n_timeout} (davon später erneut {n_nochmal}); Antwort Mittel "
                 f"{mittel:.2f} s, 90 % {p90:.2f} s, max {sz[-1] if sz else 0:.2f} s; Zeit in Sicherungen {zeit_sichern:.0f} s, in Takt/Fenster {zeit_takt:.0f} s, "
                 f"in Pausen {zeit_pause:.0f} s" + (f"; Wechsel: {'; '.join(wechsel)}" if wechsel else "") + ".")
        if je_minute:
            self.log("Historie Antwort je Minute (Minute: Abrufe/Median s): " + ", ".join(
                f"{k}: {len(v)}/{sorted(v)[len(v) // 2]:.2f}" for k, v in sorted(je_minute.items())) + ".")
        self.log(f"Historie ({art}, range {r}): {abrufe} Abrufe ({ok} mit Geschichte), Ende: {grund if rest else 'alle geholt'}; gesamt {mit} mit "
                 f"Geschichte, {ohne} ohne, noch offen {rest}; Dauer {dauer:.0f} s ({abrufe / max(dauer, 1) * 60:.0f}/Min.); Antwortzeit Median {med:.2f} s; "
                 f"429: {status_zahl[429]}, 503: {status_zahl[503]}, 403: {status_zahl[403]}.{kette}")
        if format_stop:
            return "format"
        if rest == 0:
            return "fertig"
        if gestoppt:
            return "gestoppt"
        if halt or index.get("nicht_vor", 0) > t0:
            return "gebremst"
        return "weiter"


def _ergebnis_melden(r: str):
    """HIST-VOLLGAS1 (2): Ergebnis für den Ablauf (historie.yml stösst den nächsten Lauf NUR bei "weiter" an)."""
    pfad = os.environ.get("GITHUB_OUTPUT")
    if pfad:
        with open(pfad, "a", encoding="utf-8") as f:
            f.write(f"ergebnis={r}\n")


def run(env=None, get=None, sleep=time.sleep, clock=time.time, log=print) -> str:
    import zentral
    env = os.environ if env is None else env
    repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
    if not repo or not token:
        log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
        return "fehler"
    api = daten.GitHubAPI(repo, token)
    key = env.get("AHLEDGER_KEY")
    rng = RANGE_MIT if (key or "").strip() else RANGE_OHNE
    markt, uebersprungen = waehle_markt(api, rng, clock(), log)
    nachziehen = False
    if markt is None:
        markt = waehle_nachziehen(api, clock(), log)                       # HIST-WAECHTER1 (a): alle fertig -> täglich nachziehen
        nachziehen = markt is not None
        if not nachziehen:
            if uebersprungen:
                log(f"Historie: kein offener Markt mit gültiger Tabelle ({len(uebersprungen)} übersprungen) – 0 Abrufe.")
                return "keine_tabelle"
            log("Historie: alle Märkte für diese range fertig und nachgezogen – 0 Abrufe.")
            return "fertig"
        log(f"Historie: Nachziehen {markt} (range {NACHZIEH_RANGE}, Items vor dem letzten Fertig).")
    elif markt != fremd.MARKT:
        log(f"Historie: Markt {markt} (unser Markt ist fertig).")
    erg = Historie(api, get or http_get_hist, zentral.uploader_version(), sleep=sleep, clock=clock, log=log,
                   schluessel_wert=key, markt=markt, voll=True, nachziehen=nachziehen).lauf()
    import preisdb                                                         # PREIS-DB1 Stufe 1: gesicherte Blöcke dieses Markts nachtragen; stoppt nie
    preisdb.nach_lauf(api, env, log=log, kennungen=(markt,), quellen=("hist",), clock=clock, aufrufer="historie")
    if erg == "fertig":                                                    # Befund HIST-KETTE-MARKTWECHSEL: "fertig" nur, wenn KEIN Markt mehr offen ist
        naechster, _ = waehle_markt(api, rng, clock(), log)
        if naechster is None:
            naechster = waehle_nachziehen(api, clock(), log)
            if naechster == markt and nachziehen:
                naechster = None                                           # derselbe Markt eben nachgezogen (fertig jetzt frisch) – Schutz
        if naechster and naechster != markt:
            log(f"Historie: {markt} fertig – nächster offener Markt {naechster}, Kette geht weiter.")
            return "weiter"
        if naechster == markt:
            log(f"Historie: {markt} meldet fertig, steht im Index aber noch offen – Kette hält (Verdacht, zu prüfen).")
    return erg


if __name__ == "__main__":
    try:
        ergebnis = run()
    except Exception:
        _ergebnis_melden("fehler")
        raise
    _ergebnis_melden(ergebnis)
    sys.exit(1 if ergebnis in ("fehler", "gestoppt", "format") else 0)         # "gestoppt" (3 Fehler-Abbrüche in Folge): Lauf rot = Meldung
