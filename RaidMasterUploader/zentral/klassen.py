"""ITEM-KLASSE (VORRANG GEHIRN Punkt 6, Plan berichte/RaidMaster/2026-12-06-0350): Warengruppe je Item aus den eigenen Scans lesen.
AHSentinel (ab 0.65.586, Forecast.lua Fc:SaveGroups) schreibt beim Abmelden:
    AHSentinelDB.fcGroups = { v = 1, t = <Zeit>, n = <Anzahl>, s = { metal = "2770,2771,…", herb = "…", … } }
In der SavedVariables-Datei steht das als ["fcGroups"] = { ["n"] = …, ["s"] = { ["metal"] = "…", … }, ["t"] = …, ["v"] = 1, } (Reihenfolge beliebig).
Regeln: nur v = 1; nur die festen Klassen (KLASSEN, wie Fc.GROUP_KEYS); IDs nur Ziffern (1–7 Stellen); sonst wird der ganze Block verworfen (nie halb).
Mehrere Scans: je Item gilt der Scan mit dem neuesten t; unterschiedliche Klassen für dasselbe Item werden gezählt (sollte nie vorkommen – Item-Klassen
ändern sich nie). Ausgabe: nur IDs und Klassen, keine Namen.
"""
from __future__ import annotations

import re

KLASSEN = ("misc", "gear2", "gear3", "consum", "de", "cloth", "leather", "metal", "herb")
_START = re.compile(r'\["fcGroups"\]\s*=\s*\{')
_ZAHL = re.compile(r'\["(v|t|n)"\]\s*=\s*(-?\d+)\s*,')
_EINTRAG = re.compile(r'\["([A-Za-z0-9_]+)"\]\s*=\s*"([^"]*)"\s*,')
_S = re.compile(r'\["s"\]\s*=\s*\{')
_IDS = re.compile(r"^\d{1,7}(,\d{1,7})*$")


def _block(text: str, start: int) -> str | None:
    """Inhalt zwischen der öffnenden Klammer bei start-1 und der passenden schliessenden (Zeichenketten enthalten nur Ziffern/Kommas)."""
    tiefe = 1
    for i in range(start, len(text)):
        c = text[i]
        if c == "{":
            tiefe += 1
        elif c == "}":
            tiefe -= 1
            if tiefe == 0:
                return text[start:i]
    return None


def lies(text: str) -> tuple[int, dict[int, str]] | None:
    """(t, {id: klasse}) aus einer AHSentinel.lua – None, wenn kein gültiger fcGroups-Block da ist."""
    m = _START.search(text)
    if not m:
        return None
    inhalt = _block(text, m.end())
    if inhalt is None:
        return None
    ms = _S.search(inhalt)
    if not ms:
        return None
    s_inhalt = _block(inhalt, ms.end())
    if s_inhalt is None:
        return None
    aussen = inhalt[:ms.start()] + inhalt[ms.end() + len(s_inhalt) + 1:]
    zahlen = {k: int(v) for k, v in _ZAHL.findall(aussen)}
    if zahlen.get("v") != 1 or "t" not in zahlen:
        return None
    out: dict[int, str] = {}
    rest = _EINTRAG.sub("", s_inhalt)
    if rest.strip():                                                   # etwas anderes als ["klasse"] = "ids", -> ganz verwerfen
        return None
    for klasse, ids in _EINTRAG.findall(s_inhalt):
        if klasse not in KLASSEN or (ids and not _IDS.match(ids)):
            return None
        for x in ids.split(",") if ids else []:
            out[int(x)] = klasse
    if "n" in zahlen and zahlen["n"] != len(out):
        return None                                                    # Anzahl stimmt nicht -> abgeschnitten/kaputt
    return zahlen["t"], out


def vereinige(teile: list[tuple[int, dict[int, str]]]) -> tuple[dict[int, str], int]:
    """Mehrere Scans: je Item die Klasse aus dem Teil mit dem neuesten t. Rückgabe ({id: klasse}, Zahl der Widersprüche)."""
    out: dict[int, str] = {}
    zeit: dict[int, int] = {}
    widerspruch = set()
    for t, m in teile:
        for iid, k in m.items():
            if iid in out and out[iid] != k:
                widerspruch.add(iid)
            if iid not in out or t >= zeit[iid]:
                out[iid], zeit[iid] = k, t
    return out, len(widerspruch)
