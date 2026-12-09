"""Hochgeladene AHSentinel-Daten (Hauptzweig des privaten Daten-Repos, aktuell/<Rechner>/forever/<Konto>/AHSentinel.lua.gz) lesen – NUR LESEN, NIE NAMEN
in der Ausgabe (Rechner/Konto werden nur gezählt).

HAENDLERPREIS1 (Supervisor 08.12. 04:35, ARBEIT-1150 Punkt 5): AHSentinelDB.vendorPrices = { [itemID] = Kupfer je Stück, … } – exakte Händlerpreise für die
Einzahlung (wirtschaft-forever.md: Händlerpreis × Menge × 5 % je 2 Std., 24 Std. = 60 %, Minimum 1c je Auktion).
WAECHTER-ECHT1 (AHS ab 0.65.621, Forecast.lua Fc:SaveEcht): AHSentinelDB.waechterEcht = { v = 1, t = <Zeit>, n = <Anzahl>, f = "<Felder>", s = { "<Zeile>", … } }
mit f = "t;id;q;pr;mv;hp;src;weg;rq;net;tage;abgl" (Kaufzeit, Item, Menge, Kaufpreis je Stück, eigener Marktwert, Händlerpreis, Quelle sniper/watcher,
Weg verkauft/entzaubert/teil/lager, Menge mit Ergebnis, Netto-Erlös je Stück, Tage bis zum letzten Ergebnis, abgelaufene Einstellungen).
Regeln: ein Block wird nur ganz übernommen (v = 1, n = Zahl der Zeilen, jede Zeile mit 12 Feldern); sonst verworfen (nie halb).
"""
from __future__ import annotations

import gzip
import re

import klassen

_VP_START = re.compile(r'\["vendorPrices"\]\s*=\s*\{')
_VP_EINTRAG = re.compile(r'\[(\d{1,7})\]\s*=\s*(\d{1,10})\s*,')
_WE_START = re.compile(r'\["waechterEcht"\]\s*=\s*\{')
_WE_S = re.compile(r'\["s"\]\s*=\s*\{')
_WE_ZAHL = re.compile(r'\["(v|t|n)"\]\s*=\s*(-?\d+)\s*,')
_WE_F = re.compile(r'\["f"\]\s*=\s*"([^"]*)"\s*,')
_WE_ZEILE = re.compile(r'"([^"]*)"\s*,')
ECHT_FELDER = "t;id;q;pr;mv;hp;src;weg;rq;net;tage;abgl"


def ist_upload(pfad: str) -> bool:
    p = pfad.split("/")
    return len(p) == 5 and p[0] == "aktuell" and p[2] == "forever" and p[4] == "AHSentinel.lua.gz"


def haendlerpreise(text: str) -> dict[int, int] | None:
    """{Item: Kupfer je Stück} aus vendorPrices; None ohne gültigen Block (etwas anderes als [Zahl] = Zahl, -> ganz verwerfen)."""
    m = _VP_START.search(text)
    if not m:
        return None
    inhalt = klassen._block(text, m.end())
    if inhalt is None:
        return None
    if _VP_EINTRAG.sub("", inhalt).strip():
        return None
    return {int(i): int(v) for i, v in _VP_EINTRAG.findall(inhalt)}


def waechter_echt(text: str) -> tuple[int, list[dict]] | None:
    """(t, [Zeile als dict]) aus waechterEcht; None ohne gültigen Block."""
    m = _WE_START.search(text)
    if not m:
        return None
    inhalt = klassen._block(text, m.end())
    if inhalt is None:
        return None
    ms = _WE_S.search(inhalt)
    if not ms:
        return None
    s_inhalt = klassen._block(inhalt, ms.end())
    if s_inhalt is None or _WE_ZEILE.sub("", s_inhalt).strip():
        return None
    aussen = inhalt[:ms.start()] + inhalt[ms.end() + len(s_inhalt) + 1:]
    zahlen = {k: int(v) for k, v in _WE_ZAHL.findall(aussen)}
    f = _WE_F.search(aussen)
    if zahlen.get("v") != 1 or "t" not in zahlen or not f or f.group(1) != ECHT_FELDER:
        return None
    felder = ECHT_FELDER.split(";")
    zeilen = []
    for z in _WE_ZEILE.findall(s_inhalt):
        teile = z.split(";")
        if len(teile) != len(felder):
            return None
        zeilen.append(dict(zip(felder, teile)))
    if "n" in zahlen and zahlen["n"] != len(zeilen):
        return None
    return zahlen["t"], zeilen


def lies(api, log=print, je_text=None) -> dict:
    """Alle Forever-Uploads im Hauptzweig: {"haendler": {Item: Kupfer}, "echt": [(t_upload, Zeile)], "zahl": {...}} – ohne Namen. Händlerpreise:
    je Item der höchste Wert aller Uploads (Widersprüche werden gezählt); Item mit 0 überall = 0 (Einzahlung dann 1c)."""
    head = api.head("main")
    zahl = {"uploads": 0, "mit_haendler": 0, "mit_echt": 0, "widersprueche": 0}
    haendler: dict[int, int] = {}
    echt: list[tuple[int, dict]] = []
    if not head:
        return {"haendler": haendler, "echt": echt, "zahl": zahl}
    for e in sorted(api.tree(head), key=lambda x: x.get("path") or ""):
        if not ist_upload(e.get("path") or "") or not e.get("sha"):
            continue
        zahl["uploads"] += 1
        try:
            text = gzip.decompress(api.blob_text(e["sha"])).decode("utf-8", errors="replace")
        except (OSError, ValueError) as x:
            log(f"Upload unlesbar ({type(x).__name__}) – ausgelassen.")
            continue
        if je_text is not None:                          # AHL-ABSATZ-FILTER1 Weg 3: Schiedsrichter sammelt aus demselben Text (kein zweites Lesen)
            je_text(text)
        vp = haendlerpreise(text)
        if vp:
            zahl["mit_haendler"] += 1
            for i, v in vp.items():                      # Widerspruch (gemessen 08.12.: 34 Items, z. B. 0 gegen 13 oder 345 gegen 703): der HÖHERE Wert
                if i in haendler and haendler[i] != v:       # gilt – höhere Einzahlung ist die vorsichtige Seite; 0 heisst "unbekannt"
                    zahl["widersprueche"] += 1
                haendler[i] = max(v, haendler.get(i, 0))
        we = waechter_echt(text)
        if we:
            zahl["mit_echt"] += 1
            nth: dict[tuple, int] = {}
            for z in we[1]:                                  # gleiche Sekunde, gleicher Preis = mehrere echte Käufe (einzelne Auktionen) -> n-te Wiederholung
                k = (z["t"], z["id"], z["q"], z["pr"], z["src"])
                nth[k] = nth.get(k, 0) + 1
                echt.append((we[0], k + (nth[k],), z))
        del text
    # Dasselbe Konto auf zwei Rechnern liefert dieselben Käufe: je Kauf (t, id, q, pr, src, n-te Wiederholung) nur die Zeile aus dem neuesten Upload
    neu: dict[tuple, tuple[int, dict]] = {}
    for tu, k, z in echt:
        if k not in neu or tu > neu[k][0]:
            neu[k] = (tu, z)
    zahl["doppelt"] = len(echt) - len(neu)
    echt = sorted(neu.values(), key=lambda x: (x[1]["t"], x[1]["id"]))
    log(f"Uploads: {zahl['uploads']} Forever-Dateien, Händlerpreise aus {zahl['mit_haendler']} ({len(haendler)} Items, {zahl['widersprueche']} Widersprüche), "
        f"waechterEcht aus {zahl['mit_echt']} ({len(echt)} Käufe, {zahl['doppelt']} doppelte weggelassen).")
    return {"haendler": haendler, "echt": echt, "zahl": zahl}
