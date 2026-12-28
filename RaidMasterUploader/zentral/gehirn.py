"""GEHIRN-PLUS, Cloud-Teil (Plan berichte/RaidMaster/2026-12-03-2030-plan-gehirn-plus.txt). Stufe 2 = Plan P1–P5 (Bericht 2026-12-05-0650,
angenommen Supervisor 05.12. 07:05; Antworten AHS F1–F3 berichte/AHSentinel/2026-12-05-0728-antwort-raidmaster-f1-f3.txt).
Läuft im zentralen Job nach Verlauf und eigenen Scans. Kein Abruf bei AHledger.

Lernquellen (Auflage Nutzer/Supervisor 04.12. 20:12, eingehalten und getestet):
  * eigene Scans frei: AHSentinelDB.data[id].history ({p, q, t}) aus ALLEN aktuell gelieferten eigenen Forever-Scans (stand.json, vereinigt je Item –
    GEHIRN-SPRUNG1: gleiche Lage -> gleiches Ergebnis),
  * AHledger: die aktuelle Tabelle als Merkmal; seit Stufe 3b (Entscheid Nutzer 05.12. 19:03 – Nutzung geklärt, Verlauf darf ins Gehirn) zusätzlich
    der Median des minBuyout der letzten 24 Std. aus dem Zweig "verlauf" – NUR Stände ≤ Zeit der Vorhersage.
  Die Vorhersagen, die dieser Lauf mit der aktuellen Tabelle macht, werden gespeichert und erst ≥ 24 Std. SPÄTER an den dann eigenen Preisen gemessen
  (Vorhersage-Journal, wie Fc-Journal in AHS) – so kommt nie eine spätere Tabelle in eine frühere Vorhersage.

P1 Merkmal gleiche Grösse: AHledger minBuyout (Tabellenfeld 3 = t[1]) – unser history-Preis p ist der günstigste Stückpreis. Ist minBuyout fehlend oder
   unplausibel (minBuyout ÷ med7 > 10 oder < 0,1): med7 (Feld 5), sonst med30 (Feld 6).
P2 Ehrliches Ziel: eigener Preis 24–72 Std. NACH der Vorhersage (erste eigene Beobachtung in diesem Fenster), nur Items mit ≤ 5 eigenen
   Stundenwerten in 14 Tagen zur Vorhersagezeit (dort wirkt der Prior). "alt" = GENAU A:GetMarketValue (AHS F1, AHAnalyzerPro.lua:2389): 14 Tage,
   je Stunde ein Wert (Median der Stunde), mindestens 3 Stundenwerte sonst keiner, Mondpreise (> 3× Median) raus, Lockangebote (Menge ≤ 2 und
   < 0,6× Median, nur wenn ≥ 3 bleiben) raus, gewichteter Median mit Halbwertszeit 3 Tage.
   Genau nach AHS-Antwort (a)/(b) 05.12. 07:59 (AHAnalyzerPro.lua 0.65.571): Mondpreis = Schnapszahl (A:IsOddPrice) UND > 3× Median der Stundenwerte
   OHNE Schnapszahlen; Menge eines Stundenwerts = Menge der Beobachtung mit dem Median-Preis (unbekannt = 99); Lockprüfung gegen den Median der nach dem
   Mondschritt verbliebenen Stundenwerte.
   an = ja nur, wenn neu auf diesem Ziel bei Items mit 3–5 Stundenwerten (dort gibt es "alt") im Median UND im Mittel ≥ 2 % besser ist und ≥ 200 Fälle.
   Items mit 0–2 Stundenwerten: alt liefert nichts -> nur Fehler von neu als Abdeckung gemeldet.
P3 Gewicht nach Menge UND Alter: w = n/(n + k) × 0,5^(Alter/h), n = Stundenwerte in 14 Tagen, Alter = Stand − neuester eigener Preis; (k, h) aus
   K_WAHL × H_WAHL – das Paar mit dem kleinsten mittleren Fehler auf den gereiften Vorhersagen; ohne gereifte Fälle K_START/H_START.
   Eigener Anteil: Marktwert wie "alt" (≥ 3 Stundenwerte), sonst Median der vorhandenen Stundenwerte.
P4 Gruppen-k: braucht Klasse/Unterklasse/Qualität je Item (Fc:Group, AHS F2) – liegt in der Cloud nicht vor (weder Tabelle noch history). Offen.
P5 Lernen nur eigene Scans + aktuelle Tabelle; Klick-Wege nie (AHS-Grenze). (Seit 3b: + Verlauf 24 Std., siehe oben.)
STUFE 3c (Entscheid Nutzer 05.12. 18:59: 24 Std. nach 3b in Betrieb; Startwerte Supervisor 18:59/19:30): AUFKAUF/SPITZE – gegen den Verlauf-Stand
   ~24 Std. vorher (± 1 Std.): Menge −65 % oder mehr UND minBuyout +20 % oder mehr -> der AHledger-Teil folgt NICHT dem Angebot, sondern nimmt med7
   (fehlt med7: den 24-Std.-Median). Nur der AHledger-Teil wird ersetzt; der eigene Anteil (eigene Scans) bleibt. Schatten-Messung "Stufe 3c: hilft/schadet"
   auf den betroffenen Fällen (mit 3c gegen nur 3b). Supervisor-Messung 19:30 (802 Fälle) ohne Nutzen -> wird gemessen, nicht abgeschaltet (17:34).
STUFE 3b (GEHIRN-BESSER1, Entscheid Nutzer 05.12. 18:59 "sofort in Betrieb"; Startwerte Supervisor 05.12. 19:30, mit dem Verlauf belegt: Prüf-Drittel
   41'881 Fälle, Mischung MdAPE 12,08 % / Mittel 24,15 % gegen nur minBuyout 12,69 % / 25,65 %):
   AHledger-Teil = 0,1 × minBuyout + 0,9 × Median(minBuyout der Verlauf-Stände der letzten 24 Std.); minBuyout < 1s (100 Kupfer): nur minBuyout
   (dort war die Mischung schlechter); geklemmt auf [tief30 × 0,75, hoch30 × 1,25] (Startwert aus markt-strategie.md: Tagesschwankung 25 %).
   Dünner Markt (menge < absatzTag): k halbiert (eigene Werte zählen mehr; Entscheid 18:59). Fehlt der 24-Std.-Median: wie Stufe 2.
   Schatten-Messung (Pflicht 18:59 (3)): der Prüfstein rechnet jeden Fall mit und ohne 3b und meldet "3b hilft / schadet (x gegen y)" – schaltet nie ab.

Ausgabe (Zweig "verlauf", privat): auswertung/Param.lua (AHSentinelParamDB Format 1, kompakt items[id] = { prior, w, n, status }, felder-Liste;
AHS 0.65.572 liest beide Formen), auswertung/gehirn.json (Prüfstein, Merkmale) und auswertung/gehirn-journal.json.gz (gespeicherte Vorhersagen).
"""
from __future__ import annotations

import calendar
import gzip
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import aktivitaet  # noqa: E402
import eigen  # noqa: E402
import fremd  # noqa: E402
import verlauf  # noqa: E402

PARAM = "auswertung/Param.lua"
META = "auswertung/gehirn.json"
JOURNAL = "auswertung/gehirn-journal.json.gz"
TAG = 86400
STUNDE = 3600
# A:GetMarketValue (AHS F1)
MARKET_DAYS = 14
MIN_STUNDEN = 3
HALBWERT_MARKT = 3 * TAG
MOND = 3.0
GOLDGRENZE = 2_147_483_647                    # STARTPREISE2: höchster Goldbetrag in WoW Classic (2^31 − 1 Kupfer = 214 748 g) – teurer ist nie kaufbar
UNBEKANNT_MENGE = -1                         # history ohne q -> Menge unbekannt (zählt als 99, nie Lockangebot)
BAIT_QTY = 2
BAIT_FACTOR = 0.6
# P2/P3
ZIEL_VON, ZIEL_BIS = 24 * STUNDE, 72 * STUNDE
WENIG = 5                                    # nur Items mit ≤ 5 eigenen Stundenwerten werden vorhergesagt/geprüft
JOURNAL_ABSTAND = 6 * STUNDE                 # höchstens alle 6 Std. eine Vorhersage-Runde speichern
# GEHIRN-GEDAECHTNIS1 (Nutzer 17.12.2026 04:53): Runden werden NUR ergänzt. Bis 17.12. fiel jede Runde nach 84 Std. weg (JOURNAL_ALTER), obwohl
# messen() jeden Lauf ALLE Fälle neu zählt -> die Prüfung kannte nur die letzten 3,5 Tage, und ohne neue Tabelle (14.–17.12.) schrumpfte sie auf 4 Runden.
# Einzige Kürzung: Runden älter als JOURNAL_HALTE (feste Regel, Zahl im Protokoll). Gemessen 17.12.: eigene history reicht 33–41 Tage zurück,
# 33 Runden = 6,1 MB gz / 17 MB JSON, messen 1,8 s.
JOURNAL_HALTE = 14 * TAG
# GEHIRN-SPEICHER1 (Supervisor 17.12. 09:20): Das ganze Journal als EINE Datei (33 Runden = 113 MB Python-Objekte) liess den Job auf dem Runner
# "stunde" mit exit 137 abbrechen. Jetzt EINE Datei je Runde: auswertung/gehirn-journal/<stand>.json.gz. messen() liest Runde für Runde und gibt sie
# wieder frei; hochgeladen wird nur die neue Runde; zurückgeholte und behaltene Runden werden nur mit ihrem Prüfwert (sha) weitergereicht.
JOURNAL_ORDNER = "auswertung/gehirn-journal/"
GEDAECHTNIS_ZWEIG = "sicherung-gehirn-journal-2026-12-17-runden"   # dieselben 33 Runden 05.–14.12., je Runde eine Datei; einmal je Stand eingespielt


def runden_pfad(t: int) -> str:
    return f"{JOURNAL_ORDNER}{int(t)}.json.gz"


def runden_im_baum(files: dict) -> dict[int, str]:
    """{Rundenzeit: sha} aller Runden-Dateien eines Baums."""
    out = {}
    for p, sha in files.items():
        if p.startswith(JOURNAL_ORDNER) and p.endswith(".json.gz"):
            try:
                out[int(p[len(JOURNAL_ORDNER):-len(".json.gz")])] = sha
            except ValueError:
                continue
    return out


class JournalUnlesbar(Exception):
    pass


def runden_lesen(api, runden: dict[int, str]):
    """Runden aufsteigend, eine nach der anderen (Speicher: immer nur eine Runde). Unlesbar -> JournalUnlesbar."""
    for t in sorted(runden):
        try:
            rows = json.loads(gzip.decompress(api.blob_text(runden[t])).decode("utf-8"))
        except (ValueError, OSError) as e:
            raise JournalUnlesbar(str(t)) from e
        if not isinstance(rows, dict):
            raise JournalUnlesbar(str(t))
        yield str(t), rows
K_WAHL = (0.5, 1, 2, 5, 10, 20)
H_WAHL = (6 * STUNDE, 24 * STUNDE, 72 * STUNDE)
K_START, H_START = 5, 24 * STUNDE
MIN_FAELLE = 200
VERBESSERUNG = 0.02
MAX_ITEMS = 3000
B3_MB, B3_M24 = 0.1, 0.9                     # Stufe 3b: Gewichte minBuyout / 24-Std.-Median (Supervisor 05.12. 19:30, Verlauf-Training)
B3_UNTER = 100                               # unter 1 Silber nur minBuyout
B3_KLEMME = (0.75, 1.25)                     # [tief30 × 0,75, hoch30 × 1,25]
B3_FENSTER = 24 * 3600
C3_MENGE, C3_PREIS = 0.65, 0.20             # Stufe 3c: Menge −65 % UND Preis +20 % gegen ~24 Std. vorher (Startwerte)
C3_TOLERANZ = 3600                           # Verlauf-Stand bei stand − 24 Std. ± 1 Std.
MAX_BYTES = 150 * 1024
GUELTIG = TAG
MAX_SCANS = 8                                # höchstens so viele aktuelle eigene Scans je Lauf lesen (je ~3–7 MB gz)
NENNUNG = "Prices from AHledger (ahledger.com)"

_H = re.compile(rb'\n\[(\d+)\] = \{\n\["history"\] = \{\n((?:\{\n(?:\["[a-z]+"\] = [^\n]*\n)*\},?\n)*)\}')
_E = re.compile(rb'\{\n((?:\["[a-z]+"\] = [^\n]*\n)*)\}')
_KV = re.compile(rb'\["([a-z]+)"\] = ([^,\n]*)')


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Eigene Daten
# ---------------------------------------------------------------------------------------------------------------------------------------------
def lies_history(data: bytes, verworfen: dict | None = None) -> dict[int, list[tuple[int, int, int]]]:
    """{id: [(t, p, q), …] aufsteigend} aus AHSentinelDB.data[id].history. Ohne unbestätigte Einträge (u = true/1) und ohne p ≤ 0; q fehlt -> -1 (unbekannt).
    STARTPREISE2: ohne p > GOLDGRENZE (Platzhalter/Mondpreise, z. B. 1e10 bei Item 2521 am 23.12.) – gezählt je Item in verworfen."""
    data = data.replace(b"\r\n", b"\n")
    i = data.find(b'["data"] = {')
    if i < 0:
        return {}
    out: dict[int, list[tuple[int, int, int]]] = {}
    for m in _H.finditer(data, i):
        rows = []
        for e in _E.findall(m.group(2)):
            kv = dict(_KV.findall(e))
            if kv.get(b"u", b"").strip() in (b"true", b"1"):
                continue
            try:
                t, p = int(kv[b"t"]), int(kv[b"p"])
                q = int(kv[b"q"]) if kv.get(b"q", b"").strip() not in (b"", b"nil") else UNBEKANNT_MENGE
            except (KeyError, ValueError):
                continue
            if p > GOLDGRENZE:
                if verworfen is not None:
                    verworfen[int(m.group(1))] = verworfen.get(int(m.group(1)), 0) + 1
                continue
            if p > 0:
                rows.append((t, p, q))
        if rows:
            out[int(m.group(1))] = sorted(rows)
    return out


def zusammen(hists: list[dict]) -> dict[int, list[tuple]]:
    """Histories mehrerer Scans (Rechner/Konten, gleicher Markt) vereinigen: je Item jede Beobachtung einmal, sortiert. Reihenfolge egal."""
    out: dict[int, set] = {}
    for h in hists:
        for iid, rows in h.items():
            out.setdefault(iid, set()).update(rows)
    return {iid: sorted(v) for iid, v in out.items()}


def _median(v: list) -> float:
    s = sorted(v)
    n = len(s)
    return float(s[n // 2]) if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def ist_schnapszahl(p: float) -> bool:
    """A:IsOddPrice (AHAnalyzerPro.lua:4057–4061, AHS (a)): ab 1 Gold; Silber+Kupfer-Teil r = p mod 10'000: r ≥ 9'990 oder r = 9'900."""
    if p < 10000:
        return False
    r = int(p) % 10000
    return r >= 9990 or r == 9900


def stundenwerte(rows: list[tuple], jetzt: int) -> list[tuple[int, float, int]]:
    """A:GetMarketValue Schritt 1–2: Fenster 14 Tage bis jetzt, je Stunde EIN Wert. Genau HourFlush (AHAnalyzerPro.lua:2328–2347, AHS-Antwort 08:38):
    Preise der Stunde aufsteigend, k = floor((HN + 1) / 2), Wert = HV[k], Menge = HQ[k] – bei gerader Zahl der UNTERE der beiden mittleren, KEIN Mittel.
    Unbekannte Menge (-1) -> 99. (S3 "fremde Sync-Preise fallen weg, wenn ein eigener da ist": die history der Scans enthält nur eigene Preise.)
    Rückgabe [(t der Stunde = neueste Beobachtung darin, Wert, Menge)] aufsteigend."""
    von = jetzt - MARKET_DAYS * TAG
    stunden: dict[int, list] = {}
    for t, p, q in rows:
        if von <= t <= jetzt:
            stunden.setdefault(t // STUNDE, []).append((t, p, q))
    out = []
    for h in sorted(stunden):
        rs = stunden[h]
        nach_preis = sorted(rs, key=lambda r: (r[1], r[0]))
        mitte = nach_preis[(len(nach_preis) - 1) // 2]                      # HourFlush: k = floor((HN + 1) / 2) -> bei gerader Zahl der UNTERE
        menge = mitte[2] if mitte[2] >= 0 else 99
        out.append((max(r[0] for r in rs), float(mitte[1]), menge))
    return out


def gewichteter_median(werte: list[tuple[float, float]]) -> float:
    """[(Wert, Gewicht)] -> Wert, bei dem die halbe Gewichtssumme erreicht wird; genau auf der Hälfte: Mittel der beiden mittleren (AHS F1)."""
    s = sorted(werte)
    total = sum(g for _v, g in s)
    kum = 0.0
    for i, (v, g) in enumerate(s):
        kum += g
        if math.isclose(kum, total / 2, rel_tol=1e-12) and i + 1 < len(s):
            return (v + s[i + 1][0]) / 2
        if kum > total / 2:
            return v
    return s[-1][0]


def marktwert(rows: list[tuple], jetzt: int) -> float | None:
    """Nachbau A:GetMarketValue (AHAnalyzerPro.lua:2389, AHS F1). None = unbekannt (< 3 Stundenwerte)."""
    sw = stundenwerte(rows, jetzt)
    if len(sw) < MIN_STUNDEN:
        return None
    plain = [v for _t, v, _q in sw if not ist_schnapszahl(v)]                 # MvPlain: Median ohne Schnapszahlen
    med = _median(plain) if plain else _median([v for _t, v, _q in sw])
    ohne_mond = [x for x in sw if not (ist_schnapszahl(x[1]) and x[1] > MOND * med)]
    if ohne_mond:
        sw = ohne_mond
    all_med = _median([v for _t, v, _q in sw])                                # Lockprüfung gegen die verbliebenen Stundenwerte
    ohne_lock = [x for x in sw if not (x[2] <= BAIT_QTY and x[1] < BAIT_FACTOR * all_med)]
    if len(ohne_lock) >= 3:
        sw = ohne_lock
    neuester = max(t for t, _v, _q in sw)
    return gewichteter_median([(v, 0.5 ** ((neuester - t) / HALBWERT_MARKT)) for t, v, _q in sw])


OHNE_BELEG_STUNDEN = 2        # STARTPREISE3b (Supervisor 25.12. 16:21): höchstens so viele eigene Stundenwerte in 14 Tagen -> zu wenige
OHNE_BELEG_SPANNE = 3.0       # ... oder Spannweite max/min der Stundenwerte grösser als das -> nicht einig


def eigen_ohne_beleg(rows: list[tuple], jetzt: int, grenze: int) -> str | None:
    """STARTPREISE3/3b: Grund, warum der eigene Wert keinen Beleg hat, sonst None.
    Nur wenn JEDER Stundenwert der 14 Tage (stundenwerte, wie eigen_teil) von höchstens grenze Stück kommt (unbekannte Menge = 99 -> behalten), UND
    "wenige Stunden" (≤ OHNE_BELEG_STUNDEN Stundenwerte) oder "Spannweite" (max/min der Stundenwerte > OHNE_BELEG_SPANNE).
    Keine Stundenwerte -> None (dann gibt es auch keinen eigenen Wert)."""
    sw = stundenwerte([r for r in rows if r[0] <= jetzt], jetzt)
    if not sw or not all(0 <= q <= grenze for _t, _v, q in sw):
        return None
    if len(sw) <= OHNE_BELEG_STUNDEN:
        return "wenige Stunden"
    werte = [v for _t, v, _q in sw]
    if min(werte) <= 0 or max(werte) / min(werte) > OHNE_BELEG_SPANNE:
        return "Spannweite"
    return None


def eigen_teil(rows: list[tuple], jetzt: int) -> tuple[float | None, int, int | None]:
    """(eigener Wert, n Stundenwerte in 14 Tagen, Zeit des neuesten eigenen Preises) zur Zeit jetzt – nur Beobachtungen ≤ jetzt."""
    vorher = [r for r in rows if r[0] <= jetzt]
    sw = stundenwerte(vorher, jetzt)
    n = len(sw)
    if n == 0:
        return None, 0, (vorher[-1][0] if vorher else None)
    wert = marktwert(vorher, jetzt) if n >= MIN_STUNDEN else _median([v for _t, v, _q in sw])
    return wert, n, sw[-1][0]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# AHledger-Merkmal (P1) und Prior (P3)
# ---------------------------------------------------------------------------------------------------------------------------------------------
def ahl_wert(t: tuple | None, unpl: set, iid: int) -> int | None:
    """Aktuelle Tabelle, Positionen wie fremd.parse_table: t[1] = minBuyout (gleiche Grösse wie unser p); fehlt/unplausibel -> med7 t[3] -> med30 t[4]."""
    if not t:
        return None
    if t[1] and t[1] > 0 and iid not in unpl:
        return int(t[1])
    for v in (t[3], t[4]):
        if v and v > 0:
            return int(v)
    return None


def vor24(api, vfiles: dict, stand: int) -> dict[int, tuple]:
    """Stufe 3c: {id: (minBuyout, Menge)} aus dem Verlauf-Stand, der stand − 24 Std. am nächsten liegt (± 1 Std.); keiner -> {}."""
    ziel, best = stand - B3_FENSTER, None
    for p, sha in vfiles.items():
        if not (p and p.startswith(verlauf.STUNDEN) and p.endswith(".csv.gz")):
            continue
        try:
            t = calendar.timegm(time.strptime(p[len(verlauf.STUNDEN):-7], "%Y-%m-%d/%H%M"))
        except ValueError:
            continue
        if abs(t - ziel) <= C3_TOLERANZ and (best is None or (abs(t - ziel), t) < (abs(best[0] - ziel), best[0])):
            best = (t, sha)
    if best is None:
        return {}
    try:
        _s, rows = verlauf.lies_stunde(api.blob_text(best[1]))
    except (ValueError, OSError):
        return {}
    return {iid: (r[0], r[2]) for iid, r in rows.items()}


def aufkauf(t: tuple | list | None, vor: tuple | None, unpl: set, iid: int) -> bool:
    """Stufe 3c: Menge ≤ (1 − 65 %) × Menge vorher UND minBuyout ≥ (1 + 20 %) × minBuyout vorher (beide bekannt, > 0, minBuyout plausibel)."""
    if not t or not vor or iid in unpl:
        return False
    mb, menge = t[1], t[2]
    mb_v, menge_v = vor
    if not (mb and mb > 0 and menge is not None and mb_v and mb_v > 0 and menge_v and menge_v > 0):
        return False
    return menge <= menge_v * (1 - C3_MENGE) and mb >= mb_v * (1 + C3_PREIS)


def ahl_3c(t: tuple | None, unpl: set, iid: int, m24: int | None, par: dict | None, vor: tuple | None) -> int | None:
    """Stufe 3c: bei Aufkauf/Spitze med7 (sonst 24-Std.-Median), sonst wie 3b."""
    if aufkauf(t, vor, unpl, iid):
        if t[3] and t[3] > 0:
            return int(t[3])
        if m24:
            return int(m24)
    return ahl_3b(t, unpl, iid, m24, par)


def median24(api, vfiles: dict, stand: int) -> dict[int, int]:
    """Stufe 3b: je Item der Median der minBuyout-Werte aller Verlauf-Stundendateien mit stand − 24 Std. < Zeit ≤ stand (nie spätere Stände)."""
    return median24_und_dichte(api, vfiles, stand)[0]


def median24_und_dichte(api, vfiles: dict, stand: int) -> tuple[dict[int, int], dict[int, int]]:
    """Wie median24, dazu je Item die ANZAHL Stunden mit minBuyout im Fenster (= Dichte wie im Training: Punkte im 24-Std.-Fenster; LERNSTRATEGIE A)."""
    werte: dict[int, list[int]] = {}
    for p, sha in vfiles.items():
        if not (p and p.startswith(verlauf.STUNDEN) and p.endswith(".csv.gz")):
            continue
        try:
            t = calendar.timegm(time.strptime(p[len(verlauf.STUNDEN):-7], "%Y-%m-%d/%H%M"))
        except ValueError:
            continue
        if not stand - B3_FENSTER < t <= stand:
            continue
        try:
            _s, rows = verlauf.lies_stunde(api.blob_text(sha))
        except (ValueError, OSError):
            continue
        for iid, r in rows.items():
            if r[0] is not None and r[0] > 0:
                werte.setdefault(iid, []).append(r[0])
    return {i: int(round(_median(v))) for i, v in werte.items()}, {i: len(v) for i, v in werte.items()}


B3_START = {"a": B3_MB, "unter": True, "klemme": list(B3_KLEMME)}   # Startwerte (Supervisor 05.12. 19:30)
TRAINING_ZWEIG, TRAINING_DATEI = "training", "training.json"          # GEHIRN-VERLAUF1 (zentral/training.py, täglich)
TRAINING_ALTER = 3 * TAG                                               # älter -> Startwerte (Training ausgefallen)


SCHUTZ_M7 = True   # SCHUTZ-M7-1 (Supervisor 11.12.2026 18:41 auf Bericht RM 1827, Schutzregel Prüfstein AHledger vom 08.12. 11:25): jedes Gewicht mit
#                    m7-Anteil > 0 (Modell 3: dicht/allgemein [0,1, 0, 0,9], Gruppe 1s-1g|mittel [0,3, 0, 0,7]) gilt im Gehirn als "Preis bleibt" [1, 0, 0].
#                    Gewichte ohne m7 (duenn [0,1, 0,9, 0], mittel [1, 0, 0], Warengruppen) bleiben. Das Training kann den Schutz NICHT überschreiben (er wirkt
#                    hier beim Lesen); aufheben nur mit Code-Änderung nach Abnahme von Plan c (rollende Prüfmenge).
PREIS_BLEIBT = [1.0, 0.0, 0.0]
SPRUNG_BAENDER = ("<1s", "1s-1g", "1g-10g", ">10g")   # PLAN-C1: Bänder wie hist_train.gruppe / plan_c.BAENDER


def schutz_m7(par: dict) -> int:
    """SCHUTZ-M7-1: alle Gewichte mit m7-Anteil > 0 in par (w, gruppen, lagen, klassen) auf PREIS_BLEIBT setzen. Rückgabe: Anzahl ersetzter Gewichte."""
    n = 0
    if par.get("w") and par["w"][2] > 0:
        par["w"] = list(PREIS_BLEIBT)
        n += 1
    for teil in ("gruppen", "lagen", "klassen"):
        for k, w in list((par.get(teil) or {}).items()):
            if w[2] > 0:
                par[teil][k] = list(PREIS_BLEIBT)
                n += 1
    return n


def modell3_par(m3: dict, par: dict, von: list, wann: str = "", log=print) -> None:
    """Modell-3-Teil von training_werte (Gewichte, Gruppen, Lagen, Warengruppen, m7, PLAN-C1 Sprung, SCHUTZ-M7-1) – ändert par und von.
    Eigene Funktion, damit die Messung TRAIN-TREFFER "betrieb" genau die Werte des Betriebs nutzt (GEHIRN-KRAEUTER1). Ohne Prognose."""
    if m3.get("uebernommen"):                                              # GEHIRN-HIST-TRAIN1: Modell 3 (w1·min + w2·m24 + w3·m7, je Gruppe)
        def w_ok(w):
            return (isinstance(w, list) and len(w) == 3 and all(isinstance(x, (int, float)) and 0 <= x <= 1 for x in w)
                    and abs(sum(w) - 1) < 1e-6)
        b = m3.get("betrieb")                                              # LERNSTRATEGIE A/E: Einstellung im Betrieb laut fester Menge (Regel E)
        if isinstance(b, dict):
            w0, gr, la, kw = b.get("w"), b.get("gruppen") or {}, b.get("lagen") or {}, b.get("klassen") or {}
        else:
            w0, gr, la, kw = m3.get("w"), {g: z["w"] for g, z in (m3.get("gruppen") or {}).items() if isinstance(z, dict) and z.get("genutzt")}, {}, {}
        m7 = m3.get("m7")
        kje = m3.get("klasse_je_item") if isinstance(m3.get("klasse_je_item"), dict) else {}
        if (w_ok(w0) and isinstance(gr, dict) and isinstance(la, dict) and isinstance(kw, dict)
                and all(w_ok(w) for w in list(gr.values()) + list(la.values()) + list(kw.values())) and isinstance(m7, dict)):
            par.update({"w": [float(x) for x in w0], "gruppen": {g: [float(x) for x in w] for g, w in gr.items()},
                        "m7": {int(i): int(v) for i, v in m7.items() if str(i).isdigit() and isinstance(v, (int, float)) and v > 0},
                        "m7_stand": int(m3.get("m7_stand") or 0)})
            if la:
                par["lagen"] = {k: [float(x) for x in w] for k, w in la.items() if k in ("mittel", "duenn")}
            if kw and kje:                                                 # REGEL-E-GRUPPEN: Gewichte je Warengruppe
                par["klassen"] = {str(k): [float(x) for x in w] for k, w in kw.items()}
                par["klasse_je_item"] = {int(i): str(c) for i, c in kje.items() if str(i).isdigit() and str(c) in par["klassen"]}
            von.append(f"Modell 3 {wann} UTC" + (" (feste Menge)" if isinstance(b, dict) else ""))
        else:
            log("Gehirn: Modell-3-Werte ungültig – ohne Modell 3.")
    pc = (m3.get("plan_c") or {}).get("frei") if m3.get("uebernommen") else None   # PLAN-C1 (c): Bänder, in denen das Training "Mischung bei Sprung" freigab
    if SCHUTZ_M7 and par.get("w") and isinstance(pc, dict):
        frei = {b: float(g) for b, g in pc.items() if b in SPRUNG_BAENDER and isinstance(g, (int, float)) and 0 < g <= 1}
        if frei:
            import copy
            par["sprung"] = frei
            par["sprung_w"] = {k: copy.deepcopy(par[k]) for k in ("w", "gruppen", "lagen", "klassen") if k in par}
            log(f"Gehirn: PLAN-C1 – Mischung bei Sprung FREI (Training, auf beiden Prüfmengen besser): "
                + ", ".join(f"{b} ab |mb/m7 − 1| > {g:.0%}" for b, g in sorted(frei.items())) + "; sonst Schutz wie bisher.")
            von.append(f"Sprung frei ({len(frei)})")
    if SCHUTZ_M7 and par.get("w"):
        n = schutz_m7(par)
        log(f"Gehirn: SCHUTZ-M7-1 aktiv – {n} Gewicht(e) mit 7-Tage-Median auf \"Preis bleibt\" [1, 0, 0] gesetzt (Training kann das nicht überschreiben).")
        if n:
            von.append(f"Schutz m7 ({n})")


def training_werte(api, jetzt: float, log=print) -> tuple[dict, str]:
    """GEHIRN-VERLAUF1: (Werte, Herkunft) – die im Training ÜBERNOMMENEN Werte (Zweig "training"), wenn gültig und ≤ 3 Tage alt; sonst Startwerte."""
    try:
        head = api.head(TRAINING_ZWEIG)
        if not head:
            return dict(B3_START), "Startwerte (noch kein Training)"
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == TRAINING_DATEI), None)
        d = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
    except Exception as e:  # noqa: BLE001 – Training ist Zusatz: nie den Gehirn-Lauf stoppen
        log(f"Gehirn: Training nicht lesbar ({type(e).__name__}) – Startwerte.")
        return dict(B3_START), "Startwerte (Training nicht lesbar)"
    if d.get("format") != 1:
        return dict(B3_START), "Startwerte (Training: Format unbekannt)"
    if not 0 <= jetzt - float(d.get("gerechnet") or 0) <= TRAINING_ALTER:
        return dict(B3_START), "Startwerte (Training älter als 3 Tage)"
    wann = time.strftime('%d.%m. %H:%M', time.gmtime(d['gerechnet']))
    par, von = dict(B3_START), []
    if d.get("uebernommen"):
        g = d.get("gelernt") or {}
        a, unter, kl = g.get("a"), g.get("unter"), g.get("klemme")
        ok = (isinstance(a, (int, float)) and 0 <= a <= 1 and isinstance(unter, bool)
              and (kl is None or (isinstance(kl, list) and len(kl) == 2 and all(isinstance(x, (int, float)) for x in kl) and 0 < kl[0] <= 1 <= kl[1] <= 3)))
        if not ok:
            log("Gehirn: Training-Werte ungültig – Startwerte.")
            return dict(B3_START), "Startwerte (Training-Werte ungültig)"
        par = {"a": float(a), "unter": unter, "klemme": list(kl) if kl else None}
        von.append(f"Training {wann} UTC")
    m3 = d.get("modell3") or {}
    teil = []
    modell3_par(m3, par, teil, wann, log)
    von.extend(x for x in teil if x.startswith("Modell 3"))
    pg = (m3.get("prognose") or {}).get("gruppen") or {}                  # GEHIRN-PROGNOSE1: nur gemessene Gruppen, die "bleibt gleich" schlagen
    ok_pg = {g: z for g, z in pg.items() if isinstance(z, dict) and z.get("liefern") is True
             and all(isinstance(z.get(k), (int, float)) for k in ("s24", "s24_null", "n24")) and z["s24"] > z["s24_null"]}
    if ok_pg:
        par["prognose"] = ok_pg
        von.append(f"Prognose {len(ok_pg)} Gruppe(n)")
    if not von:
        return dict(B3_START), "Startwerte (Training: " + str(d.get("grund") or "nicht übernommen")[:120] + ")"
    von.extend(x for x in teil if not x.startswith("Modell 3"))
    return par, " + ".join(von)


def b3_kurz(par: dict) -> dict:
    """Für gehirn.json und die Prüfung "gleiche Lage": die 3b-Werte ohne die grosse m7-Tabelle (nur ihr Stand und ihre Grösse)."""
    k = {x: v for x, v in par.items() if x not in ("m7", "dichte", "klasse_je_item")}
    if "m7" in par:
        k["m7_items"] = len(par["m7"])
    return k


def w_waehlen(par: dict, iid: int, mb: float, menge, dichte: int | None, m7: float | None) -> list:
    """Modell 3: die Gewichte, die das Gehirn für dieses Item nimmt (Reihenfolge Lage > Warengruppe > Band×Dichte > allgemein; PLAN-C1 Sprung).
    Eine Stelle für ahl_3b und die Messung TRAIN-TREFFER "betrieb" (GEHIRN-KRAEUTER1), damit beide genau gleich wählen."""
    import hist_train
    la = None if dichte is None else ("duenn" if dichte <= 3 else "mittel" if dichte <= 11 else None)   # LERNSTRATEGIE A: Lage
    kc = (par.get("klasse_je_item") or {}).get(iid)                        # REGEL-E-GRUPPEN: Warengruppe des Items (nur betroffene Gruppen)
    gr = hist_train.gruppe(mb, menge)
    quelle = par
    g = (par.get("sprung") or {}).get(gr.split("|")[0])                   # PLAN-C1 (c): im freien Band bei Sprung die gelernten Gewichte (ohne Schutz)
    if g and m7 and abs(mb / m7 - 1) > g and par.get("sprung_w"):
        quelle = par["sprung_w"]
    return ((quelle.get("lagen") or {}).get(la) or (quelle.get("klassen") or {}).get(kc) or (quelle.get("gruppen") or {}).get(gr) or quelle["w"])


def ahl_3b(t: tuple | None, unpl: set, iid: int, m24: int | None, par: dict | None = None) -> int | None:
    """Stufe 3b: AHledger-Teil aus minBuyout, 24-Std.-Median und Band. Ohne 24-Std.-Median: wie Stufe 2 (ahl_wert).
    par = {"a": Anteil minBuyout, "unter": unter 1s nur minBuyout, "klemme": [unten, oben] oder None} – Vorgabe Startwerte, sonst aus dem Training."""
    par = par or B3_START
    stufe2 = ahl_wert(t, unpl, iid)
    if not t or not m24:
        return stufe2
    mb = int(t[1]) if t[1] and t[1] > 0 and iid not in unpl else None
    if mb is not None and par["unter"] and mb < B3_UNTER:
        return mb
    if mb is not None and par.get("w"):                                    # Modell 3 (GEHIRN-HIST-TRAIN1): Gewichte der Gruppe, sonst allgemein
        m7 = par.get("m7", {}).get(iid)
        w = w_waehlen(par, iid, mb, t[2], (par.get("dichte") or {}).get(iid), m7)
        v = w[0] * mb + w[1] * m24 + w[2] * (m7 if m7 else m24)
    else:
        v = par["a"] * mb + (1 - par["a"]) * m24 if mb is not None else float(m24)
    tief, hoch, kl = t[5], t[6], par["klemme"]
    if kl and tief and hoch and 0 < tief <= hoch:
        v = min(max(v, tief * kl[0]), hoch * kl[1])
    return int(round(v))


def duenn(t: tuple | list | None) -> bool:
    """Stufe 3b: dünner Markt = Menge < geschätzter Tagesabsatz (absatz_x10 ÷ 10)."""
    return bool(t) and t[2] is not None and t[7] is not None and t[2] * 10 < t[7]


def prior(eigen_wert: float | None, n: int, alter: float | None, ahl: int | None, k: float, h: float) -> tuple[float | None, float]:
    """(Prior, w) mit w = n/(n + k) × 0,5^(Alter/h). Ohne eigenen Wert: AHledger (w 0); ohne AHledger: eigen (w 1)."""
    if eigen_wert is None and ahl is None:
        return None, 0.0
    if eigen_wert is None:
        return float(ahl), 0.0
    if ahl is None:
        return float(eigen_wert), 1.0
    w = n / (n + k) * (0.5 ** (max(0.0, alter or 0.0) / h))
    return w * eigen_wert + (1 - w) * ahl, w


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Vorhersage-Journal (P2): speichern jetzt, messen ≥ 24 Std. später
# ---------------------------------------------------------------------------------------------------------------------------------------------
def runde(hist: dict, table: dict, stand: int, unpl: set, m24: dict | None = None, par: dict | None = None,
          vor: dict | None = None, alle_items: bool = False) -> dict[str, list]:
    """Vorhersage-Bausteine je Item mit ≤ WENIG Stundenwerten zur Zeit stand: [alt (Marktwert oder null), eigener Wert, n, Alter, ahl, tab].
    Gespeichert werden die BAUSTEINE (nicht der Prior), damit später jedes (k, h) auf denselben Fällen gemessen werden kann.
    GEHIRN-BESSER1 Stufe 3a: tab = ALLE 8 Werte der aktuellen AHledger-Zeile (Positionen wie fremd.parse_table, null wenn das Item fehlt) und als
    9. Wert 1 = unplausibel (aktivitaet.unplausibel) sonst 0 – damit Stufe 3b (Lage im Band, med7/med30, Menge, Absatz, Aufkauf) auf GEREIFTEN Fällen
    gemessen werden kann, bevor sie etwas ändert. Ältere Runden haben 5 Werte; messen() liest nur die ersten 5.
    Stufe 3b: 7. Wert = AHledger-Teil MIT 3b (ahl_3b) – der 5. Wert bleibt der Teil OHNE 3b (Stufe 2) für die Schatten-Messung.
    Stufe 3c: 8. Wert = AHledger-Teil MIT 3c (= im Betrieb); Schatten 3c = 8. gegen 7. Wert."""
    out = {}
    for iid in sorted(set(hist) | set(table)):
        rows = hist.get(iid, [])
        wert, n, neu = eigen_teil(rows, stand)
        if n > WENIG and not alle_items:                                  # Entscheid Nutzer 07.12. 08:19: im Betrieb ALLE Items (alle_items=True)
            continue
        ahl = ahl_wert(table.get(iid), unpl, iid)
        if wert is None and ahl is None:
            continue
        alt = marktwert([r for r in rows if r[0] <= stand], stand)
        t = table.get(iid)
        out[str(iid)] = [None if alt is None else round(alt, 2), None if wert is None else round(wert, 2), n,
                         None if neu is None else int(stand - neu), ahl,
                         None if t is None else [None if v is None else int(v) for v in t] + [1 if iid in unpl else 0],
                         ahl_3b(t, unpl, iid, (m24 or {}).get(iid), par),
                         ahl_3c(t, unpl, iid, (m24 or {}).get(iid), par, (vor or {}).get(iid))]
    return out


def ziel(rows: list[tuple], stand: int) -> int | None:
    """Erste eigene Beobachtung 24–72 Std. nach stand (P2)."""
    for t, p, _q in rows:
        if stand + ZIEL_VON <= t <= stand + ZIEL_BIS:
            return p
    return None


def messen(journal, hist: dict, jetzt: int) -> dict:
    """Alle gereiften Runden (stand + 24 Std. ≤ jetzt) gegen die eigenen Preise. Fehler |V − Z| ÷ Z, gekappt bei 1.
    Fälle A (3–5 Stundenwerte, alt vorhanden): alt und jedes (k, h); Fälle B (0–2): nur neu je (k, h)."""
    fa, fb = [], []
    alle_f: list[tuple] = []                                          # Entscheid 08:19: ALLE Items mit eigenem Ziel, je Lage
    quelle = sorted(journal.get("runden", {}).items(), key=lambda x: int(x[0])) if isinstance(journal, dict) else journal
    for s_txt, rows in quelle:                                        # GEHIRN-SPEICHER1: auch Runde für Runde (runden_lesen)
        s = int(s_txt)
        if s + ZIEL_VON > jetzt:
            continue
        for iid_txt, zeile in sorted(rows.items(), key=lambda x: int(x[0])):
            alt, wert, n, alter, ahl = zeile[:5]
            z = ziel(hist.get(int(iid_txt), []), s)
            if not z:
                continue
            hat3b = len(zeile) >= 7                                   # Stufe 3b: 7. Wert = mit 3b; ältere Runden: mit = ohne
            hat3c = len(zeile) >= 8                                   # Stufe 3c: 8. Wert = mit 3c (im Betrieb)
            ahl3b = zeile[6] if hat3b else ahl
            ahl_live = zeile[7] if hat3c else ahl3b
            halb = hat3b and duenn(zeile[5])
            f = (alt, wert, n, alter, ahl_live, z, ahl, halb, hat3b, ahl3b, hat3c)
            alle_f.append((lage(zeile), f))
            if n > WENIG:                                             # bisheriger Prüfstein (Wahl k/h, an/aus, 3b/3c) unverändert nur ≤ 5 Stundenwerte
                continue
            (fa if alt is not None else fb).append(f)

    def fehler(v, z):
        return min(1.0, abs(v - z) / z)

    def kennz(es):
        return (round(_median(es), 4), round(sum(es) / len(es), 4)) if es else (None, None)

    def vor(f, k, h, mit=True, welche="live"):
        """welche: "live" = im Betrieb (3c, sonst 3b), "3b" = nur bis 3b; mit=False = ohne 3b (Stufe 2, ohne k/2)."""
        _a, w, n, al, ah_live, _z, ah_ohne, halb, _h3, ah3b, _h3c = f
        if not mit:
            return prior(w, n, al, ah_ohne, k, h)[0]
        return prior(w, n, al, ah_live if welche == "live" else ah3b, k / 2 if halb else k, h)[0]

    erg = {"faelle": len(fa), "faelle_ohne_alt": len(fb)}
    if fa:
        erg["alt_median"], erg["alt_mittel"] = kennz([fehler(f[0], f[5]) for f in fa])
    je = {}
    for k in K_WAHL:
        for h in H_WAHL:
            ea = [fehler(vor(f, k, h), f[5]) for f in fa]
            eb = [fehler(vor(f, k, h), f[5]) for f in fb]
            je[(k, h)] = (kennz(ea), kennz(eb))
    if fa:
        best = min(je, key=lambda kh: (je[kh][0][1], je[kh][0][0], kh))
    elif fb:
        best = min(je, key=lambda kh: (je[kh][1][1], je[kh][1][0], kh))
    else:
        best = (K_START, H_START)
    erg.update({"k": best[0], "h_std": best[1] // STUNDE})
    (erg["neu_median"], erg["neu_mittel"]), (erg["neu_ohne_alt_median"], erg["neu_ohne_alt_mittel"]) = je[best]
    erg["je_kh"] = {f"{k}|{h // STUNDE}": [list(a), list(b)] for (k, h), (a, b) in je.items()}
    erg["alle"] = alle_je_lage(alle_f, lambda f: vor(f, best[0], best[1]))
    s3 = [f for f in fa + fb if f[8]]                                  # Schatten-Messung 3b: gleiche Fälle, gleiches (k, h), mit gegen ohne
    k, h = best
    mit = kennz([fehler(vor(f, k, h, True, "3b"), f[5]) for f in s3])
    ohne = kennz([fehler(vor(f, k, h, False), f[5]) for f in s3])
    erg["stufe_3b"] = {"faelle": len(s3), "mit_median": mit[0], "mit_mittel": mit[1], "ohne_median": ohne[0], "ohne_mittel": ohne[1],
                       "urteil": urteil(len(s3), mit, ohne)}
    s3c = [f for f in fa + fb if f[10] and f[4] != f[9]]               # Schatten 3c: nur die BETROFFENEN Fälle (Aufkauf erkannt), mit 3c gegen nur 3b
    mit = kennz([fehler(vor(f, k, h, True, "live"), f[5]) for f in s3c])
    ohne = kennz([fehler(vor(f, k, h, True, "3b"), f[5]) for f in s3c])
    erg["stufe_3c"] = {"faelle": len(s3c), "faelle_mit_3c_daten": sum(1 for f in fa + fb if f[10]), "mit_median": mit[0], "mit_mittel": mit[1],
                       "ohne_median": ohne[0], "ohne_mittel": ohne[1], "urteil": urteil(len(s3c), mit, ohne)}
    return erg


LAGEN = ("mit_e0", "mit_e15", "mit_e6", "ohne")                       # wie pruefstein_ahl (Bericht C): AHledger-minBuyout da? eigene Stundenwerte 0 / 1–5 / > 5


def lage(zeile: list) -> str:
    """Lage einer Journal-Zeile zur Vorhersagezeit. Mit Tabellenzeile (ab Stufe 3a): minBuyout > 0 und nicht unplausibel; ältere Zeilen: ahl vorhanden."""
    n = int(zeile[2] or 0)
    tab = zeile[5] if len(zeile) >= 6 else None
    mit = bool(tab[1] and tab[1] > 0 and not (len(tab) > 8 and tab[8])) if isinstance(tab, list) and len(tab) > 1 else zeile[4] is not None
    if not mit:
        return "ohne"
    return "mit_e0" if n == 0 else "mit_e15" if n <= WENIG else "mit_e6"


def alle_je_lage(faelle: list[tuple], vorhersage) -> dict:
    """Entscheid 08:19: Fehler der Vorhersage im Betrieb (beste k/h) gegen den eigenen Scan, je Lage und gesamt: n, Median, Mittel, ±10/±20 %."""
    def kz(es):
        if not es:
            return {"n": 0, "median": None, "mittel": None, "le10": None, "le20": None}
        return {"n": len(es), "median": round(_median(es), 4), "mittel": round(sum(es) / len(es), 4),
                "le10": round(sum(1 for e in es if e <= 0.10 + 1e-9) / len(es), 4), "le20": round(sum(1 for e in es if e <= 0.20 + 1e-9) / len(es), 4)}
    je: dict[str, list[float]] = {k: [] for k in LAGEN}
    for la, f in faelle:
        v = vorhersage(f)
        if v is None or not f[5]:
            continue
        je[la].append(min(1.0, abs(v - f[5]) / f[5]))
    out = {k: kz(v) for k, v in je.items()}
    out["gesamt"] = kz([e for v in je.values() for e in v])
    return out


def urteil(n: int, mit: tuple, ohne: tuple) -> str:
    """Schatten-Messung einer Stufe: "hilft"/"schadet" (≥ 2 % in Median UND Mittel, ≥ MIN_FAELLE), sonst "ohne klares Ergebnis"/"zu wenige Fälle"."""
    if n < MIN_FAELLE:
        return f"zu wenige Fälle ({n} < {MIN_FAELLE})"
    zahlen = f"Median {mit[0]} gegen {ohne[0]}, Mittel {mit[1]} gegen {ohne[1]}"

    def f(a, b):
        return 1.0 if a == b == 0 else (math.inf if b == 0 else round(a / b, 9))
    if f(mit[0], ohne[0]) <= 1 - VERBESSERUNG and f(mit[1], ohne[1]) <= 1 - VERBESSERUNG:
        return f"hilft ({zahlen})"
    if f(mit[0], ohne[0]) >= 1 + VERBESSERUNG and f(mit[1], ohne[1]) >= 1 + VERBESSERUNG:
        return f"schadet ({zahlen}) – bleibt an, Ursache und Korrektur im Bericht"
    return f"ohne klares Ergebnis ({zahlen})"


AN_GRUND_NUTZER = "Entscheid Nutzer 05.12."
AN_REGEL = 2                                  # GEHIRN-BESSER1 (Entscheid Nutzer 05.12. 17:34): Fassung 2 = nie automatisch aus (in gehirn.json; andere Fassung -> neu rechnen)


def entscheid(p: dict, vorher_gemessen_aus: bool = False) -> tuple[bool, str, str]:
    """GEHIRN-BESSER1 (Entscheid Nutzer 05.12. 17:34: "Das Gehirn muss sich nicht abschalten … es muss ganz einfach besser werden"): (an, modus, grund).
    IMMER an (modus "nutzer") – der Prüfstein misst weiter und MELDET nur (grund, Protokoll, gehirn.json), er schaltet nichts:
    - ≥ MIN_FAELLE gereifte Fälle und neu im Median UND Mittel ≥ 2 % schlechter als alt -> "gemessen schlechter (x gegen y)";
    - ≥ MIN_FAELLE und neu im Median UND Mittel ≥ 2 % besser -> "gemessen besser (x gegen y)";
    - sonst "Prüfstein ohne klares Ergebnis" bzw. "< MIN_FAELLE gereifte Fälle".
    vorher_gemessen_aus: wird nicht mehr verwendet (Fassung 1, GEHIRN-AN1) – nur für alte Aufrufe behalten."""
    def faktor(neu, alt):                      # neu ÷ alt, auf 9 Stellen gerundet (genau 2 % darf nicht an Rechen-Rundung scheitern)
        if alt == 0:
            return 1.0 if neu == 0 else math.inf
        return round(neu / alt, 9)

    n = p.get("faelle", 0)
    if n >= MIN_FAELLE:
        zahlen = f"Median {p['neu_median']} gegen {p['alt_median']}, Mittel {p['neu_mittel']} gegen {p['alt_mittel']}"
        f_med, f_mit = faktor(p["neu_median"], p["alt_median"]), faktor(p["neu_mittel"], p["alt_mittel"])
        if f_med >= 1 + VERBESSERUNG and f_mit >= 1 + VERBESSERUNG:
            return True, "nutzer", f"{AN_GRUND_NUTZER}; gemessen schlechter ({zahlen}) – bleibt an, muss besser werden"
        if f_med <= 1 - VERBESSERUNG and f_mit <= 1 - VERBESSERUNG:
            return True, "nutzer", f"{AN_GRUND_NUTZER}; gemessen besser ({zahlen})"
        return True, "nutzer", f"{AN_GRUND_NUTZER}; Prüfstein ohne klares Ergebnis ({zahlen})"
    return True, "nutzer", f"{AN_GRUND_NUTZER}; Prüfstein: {n} gereifte Fälle mit alt, < {MIN_FAELLE}"


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Datei fürs Spiel
# ---------------------------------------------------------------------------------------------------------------------------------------------
PROGNOSE_MAX = 1000                 # GEHIRN-PROGNOSE1: höchstens so viele Items (Umsatz-Reihenfolge wie items); bei Platznot wird zuerst DIES gekürzt


def prognose_je_item(table: dict, unpl: set, m24: dict, par: dict, reihenfolge: list) -> dict:
    """{id: (r24, r48, absatz_h)} – Richtung des AHledger-Teils (Modell 3 bzw. Startwerte, wie gemessen) gegen minBuyout jetzt, nur Gruppen, die
    geliefert werden; absatz_h = AHledger-Tagesabsatz ÷ 24 (Stück je Std., ungeprüft weitergereicht)."""
    import hist_train
    pg = par.get("prognose") or {}
    if not pg:
        return {}
    w = tuple(par.get("w") or (par.get("a", B3_MB), 1 - par.get("a", B3_MB), 0.0))
    out = {}
    for iid in reihenfolge:
        t = table.get(iid)
        if not t or not t[1] or t[1] <= 0 or iid in unpl or not m24.get(iid):
            continue
        g = hist_train.gruppe(t[1], t[2])
        if g not in pg:
            continue
        wg = tuple((par.get("gruppen") or {}).get(g) or w)
        r = hist_train.richtung(hist_train.vorhersage3(t[1], m24[iid], (par.get("m7") or {}).get(iid), wg), t[1])
        out[iid] = (r, r, None if t[7] is None else round(t[7] / 10 / 24, 2))
        if len(out) >= PROGNOSE_MAX:
            break
    return out


def kuerzen(bauen, items: dict, prog: dict, wichtig: list, grenze: int | None = None) -> str:
    """Grenze hart (MAX_BYTES): GEHIRN-PROGNOSE1 – bei Platznot ZUERST die Prognose kürzen (unwichtigste zuerst), erst danach items (wie bisher).
    Ändert items/prog an Ort und Stelle und gibt den fertigen Text zurück."""
    grenze = MAX_BYTES if grenze is None else grenze
    pos = {iid: k for k, iid in enumerate(wichtig)}
    text = bauen(items, prog)
    while len(text.encode("utf-8")) > grenze and prog:
        for iid in sorted(prog, key=lambda i: pos.get(i, len(pos)))[-max(1, len(prog) // 10):]:
            prog.pop(iid)
        text = bauen(items, prog)
    while len(text.encode("utf-8")) > grenze and items:
        for iid in list(items)[-max(1, len(items) // 20):]:
            items.pop(iid)
        text = bauen(items, prog)
    return text


def param_lua(stand: int, items: dict, an: bool, grund: str, p: dict, modus: str = "nutzer", prognose: dict | None = None,
              prognose_sicher: dict | None = None) -> str:
    def num(x):
        return "nil" if x is None else (str(int(round(x))) if isinstance(x, (int, float)) and float(x).is_integer() else f"{x:.4g}")
    zeilen = ["-- Erzeugt von RaidMasterUploader/zentral/gehirn.py (GEHIRN-PLUS Stufe 2 + GEHIRN-BESSER1 3b). Nicht von Hand ändern.",
              "AHSentinelParamDB = {", "\tformat = 1,", f"\tstand = {int(stand)},", f"\tgueltig_bis = {int(stand) + GUELTIG},",
              '\tquelle = "Cloud-Auswertung (eigene Scans + AHledger-Tabelle und -Verlauf 24 Std.)",', f'\tmarkt = "{fremd.MARKT}",',
              f'\tnennung = "{NENNUNG}",',
              '\tfelder = { "prior", "w", "n", "status" },',
              '\t-- items[id] = { prior (Kupfer), w (Anteil eigener Preise), n (eigene Stundenwerte 14 Tage), status: "e" nur eigene, "m" gemischt, '
              '"a" nur AHledger = unsicher }',
              f"\tan = {'true' if an else 'false'},", f'\tmodus = "{modus}",', f'\tgrund = "{grund}",', f"\tk = {num(p.get('k'))},", f"\th_std = {num(p.get('h_std'))},",
              f"\tpruefung = {{ faelle = {int(p.get('faelle', 0))}, preis_mdape_alt = {num(p.get('alt_median'))}, "
              f"preis_mdape_neu = {num(p.get('neu_median'))}, preis_mape_alt = {num(p.get('alt_mittel'))}, preis_mape_neu = {num(p.get('neu_mittel'))}, "
              f"faelle_ohne_alt = {int(p.get('faelle_ohne_alt', 0))}, preis_mdape_neu_ohne_alt = {num(p.get('neu_ohne_alt_median'))} }},",
              "\tgruppen = {},", "\titems = {"]
    for iid in sorted(items):
        pr, w, n = items[iid]
        status = "e" if w >= 1 else ("a" if n == 0 else "m")
        zeilen.append(f'\t\t[{iid}] = {{ {int(round(pr))}, {w:.2f}, {n}, "{status}" }},')
    zeilen.append("\t},")
    if prognose:                                                             # GEHIRN-PROGNOSE1: ZUSÄTZLICH – alte Clients lesen es nicht
        zeilen += ['\tprognose_felder = { "r24", "r48", "absatz_h" },',
                   "\t-- r = 1 steigt / 0 gleich / -1 fällt (Schwelle 5 % gegen minBuyout jetzt); absatz_h = Stück je Std. (AHledger-Schätzung ÷ 24)",
                   "\tprognose_sicher = {"]
        for g, z in sorted((prognose_sicher or {}).items()):
            zeilen.append(f'\t\t["{g}"] = {{ s24 = {z["s24"]}, s24_null = {z["s24_null"]}, s48 = {num(z.get("s48"))}, s48_null = {num(z.get("s48_null"))}, '
                          f'n = {int(z["n24"])} }},')
        zeilen += ["\t},", "\tprognose = {"]
        for iid in sorted(prognose):
            r24, r48, ab = prognose[iid]
            zeilen.append(f"\t\t[{iid}] = {{ {r24}, {r48}, {num(ab)} }},")
        zeilen.append("\t},")
    zeilen += ["}", ""]
    return "\n".join(zeilen)


def aktuelle_scans(api, mfiles: dict) -> list[str]:
    """GEHIRN-SPRUNG1: ALLE aktuell gelieferten eigenen Forever-Scans laut stand.json (je Rechner/Konto die zuletzt gelieferte Datei) –
    unabhängig davon, was eigen.py schon gelesen hat. Sortierte Prüfwerte (gleiche Lage = gleiche Liste). Fehlt stand.json: alle Forever-Scans
    im Baum. Höchstens MAX_SCANS (die zuletzt gelieferten)."""
    kand: dict[str, int] = {}
    if mfiles.get("stand.json"):
        try:
            doc = json.loads(api.blob_text(mfiles["stand.json"]).decode("utf-8"))
        except ValueError:
            doc = {}
        for v in doc.values():
            if not isinstance(v, dict):
                continue
            for rel, x in (v.get("dateien") or {}).items():
                teile = rel.split("/")
                if len(teile) == 3 and teile[0] == "forever" and teile[2] == "AHSentinel.lua.gz" and isinstance(x, dict) and x.get("sha"):
                    kand[x["sha"]] = max(kand.get(x["sha"], 0), int(v.get("zeit") or 0))
    vorhanden = {sha for p, sha in mfiles.items() if eigen.ist_scan(p or "")}
    kand = {s: z for s, z in kand.items() if s in vorhanden} or {s: 0 for s in vorhanden}
    return sorted(sorted(kand, key=lambda s: (-kand[s], s))[:MAX_SCANS])


class Gehirn:
    def __init__(self, api, log=print, clock=time.time):
        self.api, self.log, self.clock = api, log, clock

    def lauf(self) -> str:
        """Rückgabe: nichts / kein_scan / keine_tabelle / abgelaufen (AHL-STALL1) / journal_unlesbar / journal_verlust (GEHIRN-GEDAECHTNIS1;
        diese drei -> zentral rot) / gerechnet."""
        vhead = self.api.head(verlauf.BRANCH)
        main = self.api.head("main")
        if not vhead or not main:
            return "nichts"
        vfiles = {e.get("path"): e.get("sha") for e in self.api.tree(vhead)}
        mfiles = {e.get("path"): e.get("sha") for e in self.api.tree(main)}
        scan_shas = aktuelle_scans(self.api, mfiles)
        if not scan_shas:
            return "kein_scan"
        _meta, tsha = fremd.Shared(self.api, "gehirn").read()
        if not tsha:
            return "keine_tabelle"
        stand, table = fremd.parse_table(self.api.blob_text(tsha), self.clock())
        if stand + GUELTIG <= self.clock():                                   # AHL-STALL1: nie eine schon abgelaufene Datei ablegen
            self.log(f"Gehirn: AHledger-Tabelle von {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC – Parameter wären schon abgelaufen "
                     f"(gueltig_bis = Stand + {GUELTIG // 3600} Std.), nichts geschrieben.")
            return "abgelaufen"
        alt_meta = json.loads(self.api.blob_text(vfiles[META]).decode("utf-8")) if vfiles.get(META) else {}
        b3, b3_von = training_werte(self.api, self.clock(), self.log)          # GEHIRN-VERLAUF1: gelernte Werte oder Startwerte
        if (alt_meta.get("scan_shas") == scan_shas and alt_meta.get("tabelle_stand") == stand and alt_meta.get("stufe") == 4
                and alt_meta.get("an_regel") == AN_REGEL and alt_meta.get("b3_werte") == b3_kurz(b3)):
            return "nichts"                                                   # gleiche Lage -> nichts neu (GEHIRN-SPRUNG1)
        verworfen: dict[int, int] = {}
        hist = zusammen([lies_history(gzip.decompress(self.api.blob_text(sha)), verworfen) for sha in scan_shas])
        if verworfen:                                                         # STARTPREISE2: Mondpreise nie in Prior, Param.lua oder Start.lua
            gg = f"{GOLDGRENZE // 10000:,}".replace(",", " ")
            self.log(f"Gehirn: {sum(verworfen.values())} eigene Preise über der Goldgrenze ({gg} g) verworfen – Items "
                     f"{', '.join(str(i) for i in sorted(verworfen))} (nie kaufbar).")
        unpl = set(aktivitaet.unplausibel(table))
        jetzt = max(int(self.clock()), stand)
        runden = runden_im_baum(vfiles)                                       # GEHIRN-SPEICHER1: eine Datei je Runde
        neue_blobs: dict[int, str] = {}
        alt_datei = bool(vfiles.get(JOURNAL))
        if alt_datei:                                                         # Übergang: bisherige Einzeldatei in Runden-Dateien teilen
            try:
                alt = json.loads(gzip.decompress(self.api.blob_text(vfiles[JOURNAL])).decode("utf-8"))
            except (ValueError, OSError):                                     # GEHIRN-GEDAECHTNIS1: nie still neu beginnen -> rot, nichts schreiben
                self.log("Gehirn: Journal unlesbar – nichts geschrieben (altes Journal bleibt).")
                return "journal_unlesbar"
            for k, v in alt.get("runden", {}).items():
                if int(k) not in runden:
                    neue_blobs[int(k)] = self.api.blob(gzip.compress(json.dumps(v, sort_keys=True, separators=(",", ":")).encode("utf-8"), mtime=0))
                    runden[int(k)] = neue_blobs[int(k)]
            del alt
        vorher = set(runden)
        gedaechtnis = alt_meta.get("gedaechtnis")
        g_head = self.api.head(GEDAECHTNIS_ZWEIG)
        aus_sicherung = 0
        if g_head and g_head != gedaechtnis:                                  # GEHIRN-GEDAECHTNIS1: gesicherte Runden einmal zurückholen (nur sha)
            for t, sha in runden_im_baum({e.get("path"): e.get("sha") for e in self.api.tree(g_head)}).items():
                if t not in runden and jetzt - JOURNAL_HALTE <= t <= stand:
                    runden[t] = sha
                    aus_sicherung += 1
            gedaechtnis = g_head
        m24, dichte24 = median24_und_dichte(self.api, vfiles, stand)         # Stufe 3b: nur Stände ≤ stand
        if b3.get("lagen"):
            b3 = dict(b3, dichte=dichte24)                                   # LERNSTRATEGIE A: Gewichte je Lage brauchen die Dichte je Item
        v24 = vor24(self.api, vfiles, stand)                                  # Stufe 3c: Stand ~24 Std. vorher
        try:
            p = messen(runden_lesen(self.api, runden), hist, jetzt)           # zuerst messen (nur Runden VOR dieser Tabelle), Runde für Runde …
        except JournalUnlesbar as e:
            self.log(f"Gehirn: Journal-Runde {e} unlesbar – nichts geschrieben (Journal bleibt).")
            return "journal_unlesbar"
        letzte = max(runden, default=0)
        if stand - letzte >= JOURNAL_ABSTAND:                                 # … dann diese Runde speichern (höchstens alle 6 Std.)
            neu_r = runde(hist, table, stand, unpl, m24, b3, v24, alle_items=True)
            neue_blobs[stand] = self.api.blob(gzip.compress(json.dumps(neu_r, sort_keys=True, separators=(",", ":")).encode("utf-8"), mtime=0))
            runden[stand] = neue_blobs[stand]
            del neu_r
        weg = [t for t in runden if t < jetzt - JOURNAL_HALTE]               # einzige Kürzung (feste Regel)
        for t in weg:
            del runden[t]
        fehlt = vorher - set(runden) - set(weg)
        if fehlt:                                                             # darf nie sein: Runde ohne Regel verloren -> rot, nichts schreiben
            self.log(f"Gehirn: Journal würde {len(fehlt)} Runde(n) ohne Regel verlieren – nichts geschrieben.")
            return "journal_verlust"
        self.log(f"Gehirn: Journal {len(runden)} Runde(n) (vorher {len(vorher)}, aus Sicherung +{aus_sicherung}, "   # G-5: Summe geht auf
                 f"diese Runde +{1 if stand in neue_blobs else 0}, nach Regel > {JOURNAL_HALTE // TAG} Tage −{len(weg)})" + (", Einzeldatei in Runden-Dateien geteilt" if alt_datei else "") + ".")
        an, modus, grund = entscheid(p)                                       # GEHIRN-BESSER1: immer an, Prüfstein meldet nur
        if alt_meta.get("an") is False:
            self.log(f"Gehirn: Schalter wieder EIN (Entscheid Nutzer 05.12. 17:34: nie mehr automatisch aus) – {grund}.")
        k, h = p["k"], p["h_std"] * STUNDE
        wichtig = sorted(set(hist) | set(table), key=lambda i: (-((table.get(i) or (0,) * 8)[0] or 0) * ((table.get(i) or (0,) * 8)[7] or 0),
                                                              -len(hist.get(i, ())), i))
        alle = {}                                                              # STARTPREISE1: gleiche Rechnung für ALLE Items (Param nur die ersten MAX_ITEMS)
        for iid in wichtig:
            wert, n, neu = eigen_teil(hist.get(iid, []), stand)
            t = table.get(iid)
            pr, w = prior(wert, n, None if neu is None else stand - neu, ahl_3c(t, unpl, iid, m24.get(iid), b3, v24.get(iid)), k / 2 if duenn(t) else k, h)
            if pr is not None and 0 < pr <= GOLDGRENZE:                       # STARTPREISE2: zweites Netz – nie ein Wert über der Goldgrenze
                alle[iid] = (pr, w, n)
            elif pr is not None and pr > GOLDGRENZE:
                verworfen[iid] = verworfen.get(iid, 0) + 1
                self.log(f"Gehirn: Item {iid} Wert {int(pr)} über der Goldgrenze – nicht in Param.lua/Start.lua.")
        items = dict(list(alle.items())[:MAX_ITEMS])
        prog = prognose_je_item(table, unpl, m24, b3, wichtig)
        pg_sicher = {g: z for g, z in (b3.get("prognose") or {}).items()}
        text = kuerzen(lambda it, pr: param_lua(stand, it, an, grund, p, modus, pr, pg_sicher), items, prog, wichtig)
        aufk = sum(1 for i, t in table.items() if aufkauf(t, v24.get(i), unpl, i))
        meta = {"format": 1, "stufe": 4, "prognose_items": len(prog), "prognose_gruppen": sorted(pg_sicher), "stufe_3b": p.get("stufe_3b"), "stufe_3c": p.get("stufe_3c"), "median24_items": len(m24),
                "vor24_items": len(v24), "aufkauf_jetzt": aufk,
                "b3_werte": b3_kurz(b3), "b3_herkunft": b3_von, "scan_shas": scan_shas, "scans": len(scan_shas),
                "history_neueste": max((r[-1][0] for r in hist.values()), default=0), "tabelle_stand": stand, "gerechnet": int(self.clock()),
                "items": len(items), "bytes": len(text.encode("utf-8")), "an": an, "modus": modus, "an_regel": AN_REGEL, "grund": grund,
                "pruefung": p,
                "journal_runden": sorted(runden),
                "gedaechtnis": gedaechtnis, "journal_halte_tage": JOURNAL_HALTE // TAG,
                "ueber_goldgrenze": {str(i): n for i, n in sorted(verworfen.items())},
                "lernquellen": "eigene Scans (history) + AHledger aktuelle Tabelle + Verlauf 24 Std. (Stufe 3b, Entscheid 05.12. 19:03)"}
        entries = dict(vfiles)
        entries[PARAM] = self.api.blob(text.encode("utf-8"))
        try:                                                                   # STARTPREISE1: Fehler hier stoppen den Gehirn-Lauf nie
            import startpreise
            start = {iid: (int(round(pr)), "e" if w >= 1 else ("a" if n == 0 else "m")) for iid, (pr, w, n) in alle.items()
                     if not startpreise.ohne_beleg(table.get(iid))}                # START-AUSREISSER: ohne Beleg nicht in die Startdatei
            meta["start_ohne_beleg"] = len(alle) - len(start)
            gruende = {iid: g for iid in start if iid not in table             # STARTPREISE3b: ohne Tabellenzeile, nur Einzelangebote (≤ 2 Stück)
                       and (g := eigen_ohne_beleg(hist.get(iid, []), stand, startpreise.MENGE_OHNE_BELEG))}   # und wenige Stunden oder Spannweite
            ohne_eigen = sorted(gruende)
            for iid in ohne_eigen:
                start.pop(iid)
            meta["start_ohne_beleg_eigen"] = ohne_eigen
            meta["start_ohne_beleg_eigen_grund"] = {g: sum(1 for x in gruende.values() if x == g) for g in sorted(set(gruende.values()))}
            if ohne_eigen:
                self.log(f"Startpreise: {len(ohne_eigen)} Items ohne AHledger-Zeile, deren eigene Preise nur von ≤ {startpreise.MENGE_OHNE_BELEG} Stück kommen "
                         f"(wenige Stunden oder Spannweite > {OHNE_BELEG_SPANNE:g}), weggelassen: {', '.join(str(i) for i in ohne_eigen[:40])}"
                         + (" …" if len(ohne_eigen) > 40 else "") + ".")
            stext = startpreise.start_lua(stand, int(self.clock()), start)
            while len(stext.encode("utf-8")) > startpreise.MAX_ROH and start:   # Grenze hart: unwichtigste zuerst weg (Reihenfolge wichtig)
                for iid in list(start)[-max(1, len(start) // 20):]:
                    start.pop(iid)
                stext = startpreise.start_lua(stand, int(self.clock()), start)
            entries[startpreise.DATEI] = self.api.blob(stext.encode("utf-8"))
            meta["start_items"], meta["start_bytes"] = len(start), len(stext.encode("utf-8"))
            self.log(f"Startpreise: {len(start)} Items, {meta['start_ohne_beleg']} ohne Beleg weggelassen (0 Verkäufe in 30 Tagen und ≤ "
                     f"{startpreise.MENGE_OHNE_BELEG} Angebote), {meta['start_bytes']} Byte.")
        except Exception as e:  # noqa: BLE001
            self.log(f"Startpreise: Fehler ({type(e).__name__}: {str(e)[:200]}) – Gehirn-Parameter trotzdem gesichert.")
            meta["start_items"] = 0
        ahl_text = band_text = ""
        try:                                                                   # GEHIRN-LERNSTRATEGIE1 B: Prüfstein AHledger – Fehler hier stoppen nie
            import pruefstein_ahl as pa
            aj = pa.leer()
            if vfiles.get(pa.DATEI):
                try:
                    aj = json.loads(gzip.decompress(self.api.blob_text(vfiles[pa.DATEI])).decode("utf-8"))
                except (ValueError, OSError):
                    self.log("Prüfstein AHledger: Journal unlesbar – neu begonnen.")
                    aj = pa.leer()
            pa.messen(aj, pa.staende(vfiles, verlauf.STUNDEN), lambda pf: verlauf.lies_stunde(self.api.blob_text(vfiles[pf]))[1], jetzt)
            letzte_a = max([int(x) for x in aj["runden"]] + [int(x) for x in aj["gemessen"]], default=0)
            if stand - letzte_a >= pa.ABSTAND:
                aj["runden"][str(stand)] = pa.runde(alle, table, unpl, ahl_wert)
            auswertung = pa.auswerten(aj)
            jb = pa.je_band(aj)                                                # PRÜFSTEIN-BAND: nur Messung
            meta["pruefstein_ahl"] = {"gesamt": auswertung, "je_tag": pa.je_tag(aj), "offen": len(aj["runden"]),
                                      "ohne_ziel_stand": int(aj.get("ohne_ziel_stand") or 0), "je_band": jb}
            entries[pa.DATEI] = self.api.blob(gzip.compress(json.dumps(aj, sort_keys=True, separators=(",", ":")).encode("utf-8"), mtime=0))
            ahl_text = pa.zeile(auswertung, len(aj["runden"]), int(aj.get("ohne_ziel_stand") or 0))
            band_text = pa.zeile_band(jb)
        except Exception as e:  # noqa: BLE001
            self.log(f"Prüfstein AHledger: Fehler ({type(e).__name__}: {str(e)[:200]}) – Gehirn-Parameter trotzdem gesichert.")
        entries[META] = self.api.blob(json.dumps(meta, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        for pfad in [q for q in entries if q.startswith(JOURNAL_ORDNER)]:   # Runden-Dateien = genau die behaltenen Runden
            del entries[pfad]
        for t, sha in runden.items():
            entries[runden_pfad(t)] = sha
        entries.pop(JOURNAL, None)                                            # Einzeldatei ist geteilt (alle Runden stehen jetzt einzeln)
        base = self.api.tree_of.get(vhead)
        tree = self.api.make_tree(entries, base=base, old=vfiles if base else None)
        self.api.set_ref(verlauf.BRANCH, self.api.commit("Gehirn: Parameter (ohne Vorgänger)", tree))
        self.log(f"Gehirn: Parameter für {len(items)} Items ({meta['bytes']} Byte), k {k}, h {p['h_std']} Std.; Prüfstein {p.get('faelle', 0)} "
                 f"gereifte Fälle (+{p.get('faelle_ohne_alt', 0)} ohne alt), MdAPE alt {p.get('alt_median')} / neu {p.get('neu_median')}; "
                 f"Journal {len(runden)} Runde(n); an = {'ja' if an else 'nein'} ({grund}); Stufe 3b: {p['stufe_3b']['urteil']} "
                 f"({p['stufe_3b']['faelle']} Fälle), 24-Std.-Median für {len(m24)} Items; Werte 3b: a {b3['a']}, unter {b3['unter']}"
                 f"{', Modell 3 w ' + str(b3['w']) + ', eigene Gruppen ' + str(len(b3.get('gruppen') or {})) + ', m7 für ' + str(len(b3.get('m7') or {})) + ' Items' if b3.get('w') else ''}, "
                 f"Klemme {b3['klemme']} ({b3_von}); Stufe 3c: {p['stufe_3c']['urteil']} ({p['stufe_3c']['faelle']} betroffene Fälle), "
                 f"Aufkauf jetzt bei {aufk} Items (Stand ~24 Std. vorher: {len(v24)} Items).")
        al = p.get("alle") or {}
        if (al.get("gesamt") or {}).get("n"):
            def pz(x):
                return "–" if x is None else f"{x * 100:.1f}"
            self.log(f"Prüfstein im Spiel (alle Items, Entscheid 08:19): {al['gesamt']['n']} Fälle, Median {pz(al['gesamt']['median'])} %, ±10 % "
                     f"{pz(al['gesamt']['le10'])}, ±20 % {pz(al['gesamt']['le20'])}; "
                     + "; ".join(f"{k} {al[k]['n']}: {pz(al[k]['median'])} %" for k in LAGEN) + ".")
        if ahl_text:
            self.log(ahl_text)                                                 # getrennt vom Prüfstein im Spiel (eigene Scans)
        if band_text:
            self.log(band_text)                                                # PRÜFSTEIN-BAND (nur Messung)
        return "gerechnet"
