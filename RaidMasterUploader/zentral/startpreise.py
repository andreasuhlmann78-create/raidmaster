"""STARTPREISE1 (Entscheid Nutzer 05.12. 22:17 "für alle, die unser Addon sonst noch brauchen" + 22:21 Nutzung geklärt; Plan Bericht 2026-12-05-2225,
angenommen Supervisor 22:55 mit Ergänzung "items_anzahl" + Anzahl je Quelle im Kopf).

Jeder neue AHSentinel-Nutzer hat ab dem ersten Start Marktwerte – ohne Uploader, ohne eigenen Scan. Die Datei AHSentinel_Start.lua erzeugt der stündliche
Gehirn-Lauf (gehirn.Gehirn -> Zweig "verlauf", auswertung/Start.lua, privat). Die RaidMaster-Sitzung prüft sie mit diesem Werkzeug und legt sie öffentlich
nach raidmaster/startpreise/AHSentinel_Start.lua; die AHS-Sitzung kopiert sie bei jeder Veröffentlichung UNVERÄNDERT ins Zip.

Inhalt: je Item NUR der Wert, den das Gehirn im Betrieb liefert (eigene Scans + AHledger-Teil mit allen Stufen), und die Quelle "e"/"m"/"a" – keine Namen,
keine Gewichte, keine Prüfzahlen. Nennung "Prices from AHledger (ahledger.com)" bleibt.

Prüfung (pruefen) – sonst wird NICHT veröffentlicht:
  * jede Zeile ist entweder eine erlaubte Kopfzeile (feste Liste unten) oder eine Item-Zeile [<ID>]={<Kupfer>,"e|m|a"},
  * format 1, markt forever.pvp.horde.eu, items_anzahl = Zeilen, anzahl_e/m/a = Zeilen je Quelle,
  * Stand höchstens MAX_ALTER (26 Std.) alt und nicht in der Zukunft, roh ≤ MAX_ROH, im Zip ≤ MAX_ZIP.

Aufruf (RaidMaster-Sitzung): python3 zentral/startpreise.py <Start.lua aus dem privaten Zweig> <Ziel startpreise/AHSentinel_Start.lua>
"""
from __future__ import annotations

import io
import os
import re
import sys
import time
import zipfile

MARKT = "forever.pvp.horde.eu"
NENNUNG = "Prices from AHledger (ahledger.com)"
DATEI = "auswertung/Start.lua"
MAX_ROH = 200 * 1024
MAX_ZIP = 150 * 1024
MAX_ALTER = 26 * 3600
ITEM_RE = re.compile(r'^\[(\d{1,7})\]=\{(\d{1,10}),"([ema])"\},$')
KOPF = [
    re.compile(r"^-- Erzeugt von GoldSentinel \(RaidMaster-Uploader, zentral/gehirn\.py\)\. Startpreise für AHSentinel\. Nicht von Hand ändern\.$"),
    re.compile(r"^AHSentinelStartDB = \{$"),
    re.compile(r"^\tformat = 1,$"),
    re.compile(r'^\tmarkt = "forever\.pvp\.horde\.eu",$'),
    re.compile(r"^\tstand = (\d{10}),$"),
    re.compile(r"^\terzeugt = (\d{10}),$"),
    re.compile(r'^\tquelle = "GoldSentinel-Gehirn \(eigene Scans \+ AHledger\)",$'),
    re.compile(r'^\tnennung = "Prices from AHledger \(ahledger\.com\)",$'),
    re.compile(r"^\titems_anzahl = (\d{1,6}), anzahl_e = (\d{1,6}), anzahl_m = (\d{1,6}), anzahl_a = (\d{1,6}),$"),
    re.compile(r'^\tfelder = \{ "wert", "quelle" \},$'),
    re.compile(r'^\t-- items\[id\] = \{ wert \(Kupfer\), quelle: "e" nur eigene Scans, "m" gemischt, "a" nur AHledger \}$'),
    re.compile(r"^\titems = \{$"),
]
ENDE = ["\t},", "}"]


MENGE_OHNE_BELEG = 2


def ohne_beleg(t) -> bool:
    """BEFUND START-AUSREISSER (Supervisor 07.12. 10:57): Ein Item gehört NICHT in die Startdatei, wenn sein Wert keinen Beleg im Markt hat – AHledger meldet
    in 30 Tagen KEINEN Verkauf (absatz_x10 genau 0; unbekannt = behalten) UND höchstens MENGE_OHNE_BELEG Stück im Angebot. Dann ist der Wert nur der
    Angebotspreis eines einzelnen Verkäufers (Beleg Item 1728: 1 Angebot 12'000 g, 0 Verkäufe in 30 Tagen, eigene Scans dasselbe Angebot).
    t = Tabellenzeile wie fremd.parse_table (median, minBuyout, menge, med7, med30, tief30, hoch30, absatz_x10) oder None (Item nicht in der Tabelle)."""
    return bool(t) and len(t) > 7 and t[7] == 0 and (t[2] or 0) <= MENGE_OHNE_BELEG


def start_lua(stand: int, erzeugt: int, werte: dict[int, tuple[int, str]]) -> str:
    """werte = {id: (wert in Kupfer, "e"/"m"/"a")} -> Dateitext (IDs sortiert)."""
    n = {q: sum(1 for _w, x in werte.values() if x == q) for q in "ema"}
    zeilen = ["-- Erzeugt von GoldSentinel (RaidMaster-Uploader, zentral/gehirn.py). Startpreise für AHSentinel. Nicht von Hand ändern.",
              "AHSentinelStartDB = {", "\tformat = 1,", f'\tmarkt = "{MARKT}",', f"\tstand = {int(stand)},", f"\terzeugt = {int(erzeugt)},",
              '\tquelle = "GoldSentinel-Gehirn (eigene Scans + AHledger)",', f'\tnennung = "{NENNUNG}",',
              f"\titems_anzahl = {len(werte)}, anzahl_e = {n['e']}, anzahl_m = {n['m']}, anzahl_a = {n['a']},",
              '\tfelder = { "wert", "quelle" },',
              '\t-- items[id] = { wert (Kupfer), quelle: "e" nur eigene Scans, "m" gemischt, "a" nur AHledger }',
              "\titems = {"]
    zeilen += [f'[{iid}]={{{int(w)},"{q}"}},' for iid, (w, q) in sorted(werte.items())]
    zeilen += ENDE
    return "\n".join(zeilen) + "\n"


def zip_groesse(text: str) -> int:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("AHSentinel/AHSentinel_Start.lua", text)
    return len(b.getvalue())


def pruefen(text: str, jetzt: float) -> dict:
    """Strenge Prüfung vor der Veröffentlichung. Rückgabe {stand, items, e, m, a, roh, zip}; ValueError mit Grund."""
    roh = len(text.encode("utf-8"))
    if roh > MAX_ROH:
        raise ValueError(f"zu gross ({roh} Byte > {MAX_ROH})")
    zeilen = text.split("\n")
    if zeilen and zeilen[-1] == "":
        zeilen.pop()
    if len(zeilen) < len(KOPF) + len(ENDE):
        raise ValueError("Datei zu kurz")
    werte = {}
    for i, muster in enumerate(KOPF):
        if not muster.match(zeilen[i]):
            raise ValueError(f"Kopfzeile {i + 1} ungültig")
    stand = int(KOPF[4].match(zeilen[4]).group(1))
    anz = [int(x) for x in KOPF[8].match(zeilen[8]).groups()]
    if zeilen[-len(ENDE):] != ENDE:
        raise ValueError("Ende ungültig (abgeschnitten?)")
    for k, z in enumerate(zeilen[len(KOPF):-len(ENDE)], len(KOPF) + 1):
        m = ITEM_RE.match(z)
        if not m:
            raise ValueError(f"Zeile {k} ungültig (nur [ID]={{Kupfer,\"e|m|a\"}}, erlaubt)")
        iid = int(m.group(1))
        if iid in werte or iid <= 0 or int(m.group(2)) <= 0:
            raise ValueError(f"Zeile {k}: ID doppelt/ungültig oder Wert ≤ 0")
        werte[iid] = m.group(3)
    zaehl = [len(werte)] + [sum(1 for q in werte.values() if q == x) for x in "ema"]
    if zaehl != anz:
        raise ValueError(f"Anzahl im Kopf {anz} ≠ Zeilen {zaehl}")
    if not (0 <= jetzt - stand <= MAX_ALTER):
        raise ValueError(f"Stand {'in der Zukunft' if stand > jetzt else 'zu alt'} ({(jetzt - stand) / 3600:.1f} Std.)")
    zg = zip_groesse(text)
    if zg > MAX_ZIP:
        raise ValueError(f"im Zip zu gross ({zg} Byte > {MAX_ZIP})")
    return {"stand": stand, "items": zaehl[0], "e": zaehl[1], "m": zaehl[2], "a": zaehl[3], "roh": roh, "zip": zg}


def veroeffentlichen(quelle: str, ziel: str, jetzt: float | None = None, log=print) -> dict:
    """Prüft <quelle> und schreibt sie nur dann (Zwischendatei + Umbenennen) nach <ziel>. Fehler -> ValueError, Ziel unverändert."""
    with open(quelle, encoding="utf-8", newline="") as f:
        text = f.read()
    info = pruefen(text, time.time() if jetzt is None else jetzt)
    os.makedirs(os.path.dirname(ziel) or ".", exist_ok=True)
    tmp = ziel + ".neu"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, ziel)
    log(f"Startpreise: {info['items']} Items (e {info['e']}, m {info['m']}, a {info['a']}), Stand "
        f"{time.strftime('%d.%m. %H:%M', time.gmtime(info['stand']))} UTC, {info['roh']} Byte, im Zip {info['zip']} Byte -> {ziel}")
    return info


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Aufruf: startpreise.py <Start.lua> <Ziel>")
        sys.exit(2)
    try:
        veroeffentlichen(sys.argv[1], sys.argv[2])
    except (ValueError, OSError) as e:
        print(f"Startpreise NICHT veröffentlicht: {e}")
        sys.exit(1)
