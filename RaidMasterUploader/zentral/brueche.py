"""GEHIRN-KRAEUTER1 B/C: Strukturbrüche (öffentliche Hotfixes) im Training berücksichtigen und neue Brüche je Warengruppe MELDEN.

B (angenommen Supervisor 24.12. 19:43): Liste zentral/strukturbrueche.json (nur öffentliche Hotfix-Angaben, keine Namen). Je Bruch: Zeit "ab", Warengruppe,
  je Item belegte Liste "items" (Stufe < 0,85) und "ausgenommen" (in der Gruppe, aber ohne belegte Stufe – nie pauschal mitgezogen).
  Im Training (hist_fest):
  * Fälle eines betroffenen Items mit Vorhersagezeit in [ab; ab + 7 Tage) werden nicht gelernt (ihr 7-Tage-Median reicht über den Bruch); Zahl berichtet.
  * Die Gewichte der Warengruppe wählen auf den Fällen der Gruppe, bei betroffenen Items nur ab "ab + 24 Std." (24-Std.-Median ganz nach dem Bruch);
    dazu zur Wahl die auf diesen Fällen gelernten Gewichte. KLASSE_KLEIN gilt weiter (zu wenige Fälle -> Startwerte).
C (angenommen, nur melden): erkennen() je Warengruppe – Anteil der Items, deren Median minBuyout der letzten 3 Tage unter 0,7× oder über 1,4× der 7 Tage
  davor liegt; Meldung ab 60 % der Items (mit ≥ 5 Items). Nutzt nichts im Betrieb.
"""
from __future__ import annotations

import calendar
import json
import os
import statistics
import time

DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strukturbrueche.json")
FENSTER = 7 * 86400          # Fälle [ab; ab + 7 Tage) nicht lernen
NACH = 86400                 # Warengruppen-Gewichte nur aus Fällen ab ab + 24 Std.
C_KURZ, C_LANG = 3, 7        # Tage: letzte 3 gegen die 7 davor
C_RUNTER, C_HOCH = 0.7, 1.4
C_ANTEIL, C_MIN_ITEMS = 0.6, 5


def _zeit(s: str) -> int:
    return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))


def laden(pfad: str = DATEI, log=print) -> list[dict]:
    """[{ab, klasse, items:set, ...}] – fehlt die Datei oder ist sie ungültig: [] (Training wie bisher) mit Meldung."""
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
        out = []
        for b in d.get("brueche") or []:
            items = {int(i) for i in b["items"]}
            aus = {int(i) for i in (b.get("ausgenommen") or {})}
            if items & aus:
                raise ValueError("Item zugleich betroffen und ausgenommen")
            out.append({"ab": _zeit(b["ab"]), "klasse": str(b["klasse"]), "items": items, "ausgenommen": aus, "grund": str(b.get("grund") or "")})
        return out
    except FileNotFoundError:
        return []
    except (ValueError, KeyError, TypeError) as e:
        log(f"Training: Strukturbrüche ungültig ({type(e).__name__}: {str(e)[:120]}) – ohne Brüche.")
        return []


def im_fenster(f, brueche: list[dict]) -> bool:
    """Fall eines betroffenen Items mit Vorhersagezeit in [ab; ab + FENSTER)?"""
    return any(f[1] in b["items"] and b["ab"] <= f[0] < b["ab"] + FENSTER for b in brueche)


def klassen_ab(brueche: list[dict]) -> dict[str, dict[int, int]]:
    """{Warengruppe: {Item: Zeit, ab der seine Fälle für die Gruppen-Gewichte zählen}} – je Item der späteste Bruch + NACH."""
    out: dict[str, dict[int, int]] = {}
    for b in brueche:
        for i in b["items"]:
            g = out.setdefault(b["klasse"], {})
            g[i] = max(g.get(i, 0), b["ab"] + NACH)
    return out


def erkennen(faelle: list, kl: dict[int, str], jetzt: float) -> list[dict]:
    """C (nur melden): je Warengruppe die Items mit Stufe (Median mb letzte C_KURZ Tage / C_LANG Tage davor) unter C_RUNTER oder über C_HOCH."""
    t1 = jetzt - C_KURZ * 86400
    t0 = t1 - C_LANG * 86400
    kurz: dict[int, list] = {}
    lang: dict[int, list] = {}
    for f in faelle:
        if f[1] in kl and f[2]:
            if t1 <= f[0] < jetzt:
                kurz.setdefault(f[1], []).append(f[2])
            elif t0 <= f[0] < t1:
                lang.setdefault(f[1], []).append(f[2])
    je: dict[str, list] = {}
    for i in kurz.keys() & lang.keys():
        r = statistics.median(kurz[i]) / statistics.median(lang[i])
        je.setdefault(kl[i], []).append(r)
    out = []
    for c, rs in sorted(je.items()):
        runter = sum(r < C_RUNTER for r in rs)
        hoch = sum(r > C_HOCH for r in rs)
        for richtung, n in (("runter", runter), ("hoch", hoch)):
            if len(rs) >= C_MIN_ITEMS and n >= C_ANTEIL * len(rs):
                out.append({"klasse": c, "richtung": richtung, "items": n, "von": len(rs), "stufe_median": round(statistics.median(rs), 3)})
    return out
