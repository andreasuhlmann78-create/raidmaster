"""GEHIRN-LERNSTRATEGIE1 Schritt B (Entscheid Nutzer 07.12. 07:39, Auftrag Supervisor 820524d5): Live-Prüfstein über AHledger.

Im stündlichen Gehirn-Lauf wird höchstens alle 6 Std. (wie das Journal) je Item die Vorhersage gemerkt, die das Gehirn gerade ausliefert (Prior der
Startpreise, "neu"), dazu als Vergleich "alt" = der AHledger-Wert zur Vorhersagezeit (minBuyout, sonst med7/med30 – "der Preis bleibt, wie er ist").
Nach 24 Std. wird gegen den AHledger-minBuyout des Verlauf-Stunden-Stands geprüft, der am nächsten an Vorhersage + 24 Std. liegt (± 90 Min.).
Fehler |V − Z| ÷ Z, gekappt bei 1 (wie Training und Prüfstein im Spiel).

Getrennt nach Lage zur Vorhersagezeit (Bericht C 07.12. 07:42: die Lücke Training/Live kommt aus der Itemauswahl):
  mit_e0  = AHledger-Wert da, 0 eigene Stundenwerte in 14 Tagen
  mit_e15 = AHledger-Wert da, 1–5 eigene Stundenwerte (= die Items des Prüfsteins im Spiel)
  mit_e6  = AHledger-Wert da, > 5 eigene Stundenwerte
  ohne    = kein brauchbarer AHledger-minBuyout zur Vorhersagezeit (fehlt oder unplausibel)
Der Prüfstein "im Spiel" (eigene Scans, gehirn.messen) bleibt getrennt.

Speicher begrenzt: offene Runden höchstens bis Vorhersage + 24 Std. + 3 Std., je Runde höchstens MAX_ITEMS Items; gemessene Runden nur als Häufigkeiten
der Fehler in 0,1-%-Stufen (Promille, ganzzahlig gerundet) und nur TAGE Tage. Daraus Median und Anteile ±5/10/20/50 % (Grenzen auf 0,1 Punkte genau).
"""
from __future__ import annotations

import calendar
import time

DATEI = "auswertung/gehirn-ahl-journal.json.gz"
ZIEL = 24 * 3600
TOL = 90 * 60
ABSTAND = 6 * 3600
OFFEN_BIS = ZIEL + 3 * 3600          # danach kommt kein passender Stand mehr -> Runde weg (gezählt als "ohne_ziel_stand")
TAGE = 7
MAX_ITEMS = 9000
KATEGORIEN = ("mit_e0", "mit_e15", "mit_e6", "ohne")
GRENZEN = (50, 100, 200, 500)         # Promille: ±5/10/20/50 %
WENIG = 5


def leer() -> dict:
    return {"format": 1, "runden": {}, "gemessen": {}, "ohne_ziel_stand": 0}


def kategorie(t, unplausibel: bool, n: int) -> str:
    mit = bool(t and t[1] and t[1] > 0 and not unplausibel)
    if not mit:
        return "ohne"
    return "mit_e0" if n == 0 else "mit_e15" if n <= WENIG else "mit_e6"


def runde(alle: dict, table: dict, unpl: set, ahl_wert) -> dict[str, list]:
    """{id: [neu, alt oder None, Kategorie]} – alle = {id: (prior, w, n)} aus dem Gehirn-Lauf (Reihenfolge = Wichtigkeit), höchstens MAX_ITEMS."""
    out = {}
    for iid, (pr, _w, n) in list(alle.items())[:MAX_ITEMS]:
        t = table.get(iid)
        a = ahl_wert(t, unpl, iid)
        out[str(iid)] = [int(round(pr)), None if a is None else int(a), kategorie(t, iid in unpl, n)]
    return out


def staende(vfiles: dict, praefix: str) -> list[tuple[int, str]]:
    """[(Zeit, Pfad)] der Verlauf-Stundendateien, sortiert (Zeit aus dem Pfad, Minute genau)."""
    out = []
    for p in vfiles:
        if p and p.startswith(praefix) and p.endswith(".csv.gz"):
            try:
                out.append((calendar.timegm(time.strptime(p[len(praefix):-7], "%Y-%m-%d/%H%M")), p))
            except ValueError:
                continue
    return sorted(out)


def _fehler_pm(v: float, z: float) -> int:
    return int(round(min(1.0, abs(v - z) / z) * 1000))


def messen(aj: dict, st: list[tuple[int, str]], lade, jetzt: int) -> list[str]:
    """Reife Runden gegen den Stand bei Vorhersage + 24 Std. (± TOL) prüfen; lade(pfad) -> {id: (minBuyout, …)}. Ändert aj; Rückgabe: gemessene Runden."""
    fertig = []
    for s_txt in sorted(aj["runden"], key=int):
        s = int(s_txt)
        ziel = s + ZIEL
        if jetzt < ziel + TOL:                                             # ein näherer Stand kann noch kommen -> erst nach ziel + TOL messen
            continue
        kand = [(abs(t - ziel), t, p) for t, p in st if abs(t - ziel) <= TOL]
        if not kand:
            if jetzt > s + OFFEN_BIS:
                del aj["runden"][s_txt]
                aj["ohne_ziel_stand"] = int(aj.get("ohne_ziel_stand") or 0) + 1
            continue
        _d, t_ziel, p = min(kand)
        tab = lade(p)
        h: dict[str, dict[str, dict[str, int]]] = {k: {"neu": {}, "alt": {}} for k in KATEGORIEN}
        ohne_z = 0
        for iid_txt, (neu, alt, kat) in aj["runden"][s_txt].items():
            z = (tab.get(int(iid_txt)) or (None,))[0]
            if not z or z <= 0:
                ohne_z += 1
                continue
            e = str(_fehler_pm(neu, z))
            h[kat]["neu"][e] = h[kat]["neu"].get(e, 0) + 1
            if alt:
                e = str(_fehler_pm(alt, z))
                h[kat]["alt"][e] = h[kat]["alt"].get(e, 0) + 1
        aj["gemessen"][s_txt] = {"ziel_stand": t_ziel, "ohne_ziel_preis": ohne_z, "h": h}
        del aj["runden"][s_txt]
        fertig.append(s_txt)
    for s_txt in [s for s in aj["gemessen"] if int(s) < jetzt - TAGE * 86400]:
        del aj["gemessen"][s_txt]
    return fertig


def _summe(hs: list[dict]) -> dict[int, int]:
    out: dict[int, int] = {}
    for x in hs:
        for k, v in x.items():
            out[int(k)] = out.get(int(k), 0) + int(v)
    return out


def kennzahlen(h: dict[int, int]) -> dict:
    """n, Median (Anteil, wie gehirn._median: Mittel der beiden mittleren bei gerader Zahl), Anteile ≤ 5/10/20/50 %."""
    n = sum(h.values())
    if not n:
        return {"n": 0, "median": None, "le5": None, "le10": None, "le20": None, "le50": None}
    ks = sorted(h)

    def kte(k):                                                        # k-tes Element (0-basiert) der sortierten Fehler
        c = 0
        for x in ks:
            c += h[x]
            if k < c:
                return x
        return ks[-1]
    med = kte(n // 2) if n % 2 else (kte(n // 2 - 1) + kte(n // 2)) / 2
    out = {"n": n, "median": round(med / 1000, 4)}
    for g in GRENZEN:
        out[f"le{g // 10}"] = round(sum(v for k, v in h.items() if k <= g) / n, 4)
    return out


def auswerten(aj: dict, von: int | None = None, bis: int | None = None) -> dict:
    """Je Kategorie und "alle": neu und alt (alt nur, wo ein AHledger-Wert zur Vorhersage da war). Optional nur Runden mit von ≤ Stand < bis."""
    runden = [(int(s), g) for s, g in aj.get("gemessen", {}).items() if (von is None or int(s) >= von) and (bis is None or int(s) < bis)]
    out = {"runden": len(runden)}
    for k in KATEGORIEN + ("alle",):
        ks = KATEGORIEN if k == "alle" else (k,)
        out[k] = {w: kennzahlen(_summe([g["h"][x][w] for _s, g in runden for x in ks])) for w in ("neu", "alt")}
    return out


def je_tag(aj: dict) -> dict[str, dict]:
    """Lernkurve: je UTC-Tag der Vorhersage (alle Kategorien) n, Median neu/alt, ±10/±20 neu."""
    tage = sorted({time.strftime("%Y-%m-%d", time.gmtime(int(s))) for s in aj.get("gemessen", {})})
    out = {}
    for d in tage:
        a = calendar.timegm(time.strptime(d, "%Y-%m-%d"))
        e = auswerten(aj, a, a + 86400)["alle"]
        out[d] = {"n": e["neu"]["n"], "neu_median": e["neu"]["median"], "alt_median": e["alt"]["median"], "neu_le10": e["neu"]["le10"],
                  "neu_le20": e["neu"]["le20"]}
    return out


def zeile(a: dict, offen: int, ohne_ziel: int) -> str:
    def pz(x):
        return "–" if x is None else f"{x * 100:.1f}"

    def teil(k):
        n, al = a[k]["neu"], a[k]["alt"]
        return (f"{n['n']} Fälle, MdAPE alt {pz(al['median'])} / neu {pz(n['median'])} %, ±10 % {pz(al['le10'])} -> {pz(n['le10'])}, "
                f"±20 % {pz(al['le20'])} -> {pz(n['le20'])}")
    return (f"Prüfstein AHledger ({TAGE} Tage, {a['runden']} Runden gemessen, {offen} offen, {ohne_ziel} ohne Ziel-Stand): alle {teil('alle')}; "
            + "; ".join(f"{k} {a[k]['neu']['n']}: neu {pz(a[k]['neu']['median'])} %" for k in KATEGORIEN) + ".")
