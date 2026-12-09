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

PRÜFSTEIN-BAND (Bericht RM 09.12. 12:50 Punkt 2d, freigegeben Supervisor 14:10 – NUR MESSUNG, keine Wirkung auf Werte): je gemessener Runde zusätzlich
  "hb"   Häufigkeiten je Lage × Preisband (Wert zur Vorhersagezeit: alt, sonst neu; <1s / 1s-1g / 1g-10g / >10g), neu und alt, in 1-%-Stufen (10 Promille),
  "pm10" je Lage × Preisband: verloren (alt in ±10 %, neu nicht) / gewonnen (neu in ±10 %, alt nicht),
  "oa"   Lage "ohne" getrennt nach Art zur Vorhersagezeit: z = keine AHledger-Zeile, u = minBuyout unplausibel, m = Zeile ohne minBuyout (? = ältere Runde).
  Die Art wird beim Merken als 4. Feld der Runde gespeichert (ältere Runden: 3 Felder -> "?").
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


BAENDER = ("<1s", "1s-1g", "1g-10g", ">10g")


def band(w) -> str:
    return "<1s" if w < 100 else "1s-1g" if w < 10_000 else "1g-10g" if w < 100_000 else ">10g"


def art_ohne(t, unplausibel: bool) -> str:
    """PRÜFSTEIN-BAND: warum "ohne"? z = keine Zeile, u = unplausibel, m = Zeile ohne minBuyout; "" bei "mit"."""
    if not t:
        return "z"
    if t[1] and t[1] > 0:
        return "u" if unplausibel else ""
    return "m"


def runde(alle: dict, table: dict, unpl: set, ahl_wert) -> dict[str, list]:
    """{id: [neu, alt oder None, Kategorie, Art "ohne"]} – alle = {id: (prior, w, n)} aus dem Gehirn-Lauf (Reihenfolge = Wichtigkeit), höchstens MAX_ITEMS."""
    out = {}
    for iid, (pr, _w, n) in list(alle.items())[:MAX_ITEMS]:
        t = table.get(iid)
        a = ahl_wert(t, unpl, iid)
        kat = kategorie(t, iid in unpl, n)
        out[str(iid)] = [int(round(pr)), None if a is None else int(a), kat, art_ohne(t, iid in unpl) if kat == "ohne" else ""]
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


def _stufe10(pm: int) -> int:
    """PRÜFSTEIN-BAND: Promille auf 1-%-Stufen AUFgerundet (≤ 10 % bleibt ≤ 100 Promille, > 10 % bleibt > 100) – kleiner Speicher, Grenzen exakt."""
    return -(-pm // 10) * 10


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
        hb: dict[str, dict] = {}
        pm10: dict[str, dict] = {}
        oa: dict[str, dict[str, int]] = {}
        ohne_z = 0
        for iid_txt, zeile_ in aj["runden"][s_txt].items():
            neu, alt, kat = zeile_[:3]
            art = zeile_[3] if len(zeile_) > 3 else "?"
            z = (tab.get(int(iid_txt)) or (None,))[0]
            if not z or z <= 0:
                ohne_z += 1
                continue
            fn = _fehler_pm(neu, z)
            e = str(fn)
            h[kat]["neu"][e] = h[kat]["neu"].get(e, 0) + 1
            fa = None
            if alt:
                fa = _fehler_pm(alt, z)
                e = str(fa)
                h[kat]["alt"][e] = h[kat]["alt"].get(e, 0) + 1
            # PRÜFSTEIN-BAND (nur Messung): 1-%-Stufen je Lage × Preisband, ±10 % verloren/gewonnen, Art bei "ohne"
            b = hb.setdefault(kat, {}).setdefault(band(alt or neu), {"neu": {}, "alt": {}})
            e10 = str(_stufe10(fn))
            b["neu"][e10] = b["neu"].get(e10, 0) + 1
            if fa is not None:
                e10 = str(_stufe10(fa))
                b["alt"][e10] = b["alt"].get(e10, 0) + 1
                v = pm10.setdefault(kat, {}).setdefault(band(alt), {"verloren": 0, "gewonnen": 0})
                if fa <= 100 < fn:
                    v["verloren"] += 1
                elif fn <= 100 < fa:
                    v["gewonnen"] += 1
            if kat == "ohne":
                e10 = str(_stufe10(fn))
                oa.setdefault(art or "?", {})[e10] = oa.setdefault(art or "?", {}).get(e10, 0) + 1
        aj["gemessen"][s_txt] = {"ziel_stand": t_ziel, "ohne_ziel_preis": ohne_z, "h": h, "hb": hb, "pm10": pm10, "oa": oa}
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


def je_band(aj: dict) -> dict:
    """PRÜFSTEIN-BAND: über alle gemessenen Runden mit den neuen Feldern: je Lage × Band n, Median neu/alt, ±10 neu/alt, verloren/gewonnen;
    "ohne" je Art n und Median neu. Mediane auf 1 % genau (Stufen), ±10 % exakt."""
    rs = [g for g in aj.get("gemessen", {}).values() if "hb" in g]
    out: dict = {"runden": len(rs), "lagen": {}, "ohne_art": {}}
    for kat in KATEGORIEN:
        for b in BAENDER:
            neu = _summe([g["hb"].get(kat, {}).get(b, {}).get("neu", {}) for g in rs])
            alt = _summe([g["hb"].get(kat, {}).get(b, {}).get("alt", {}) for g in rs])
            if not neu:
                continue
            kn, ka = kennzahlen(neu), kennzahlen(alt)
            out["lagen"].setdefault(kat, {})[b] = {
                "n": kn["n"], "neu_median": kn["median"], "alt_median": ka["median"], "neu_le10": kn["le10"], "alt_le10": ka["le10"],
                "verloren": sum(g.get("pm10", {}).get(kat, {}).get(b, {}).get("verloren", 0) for g in rs),
                "gewonnen": sum(g.get("pm10", {}).get(kat, {}).get(b, {}).get("gewonnen", 0) for g in rs)}
    for art in ("z", "u", "m", "?"):
        hs = _summe([g.get("oa", {}).get(art, {}) for g in rs])
        if hs:
            k = kennzahlen(hs)
            out["ohne_art"][art] = {"n": k["n"], "neu_median": k["median"], "neu_le10": k["le10"]}
    return out


def zeile_band(jb: dict) -> str:
    """Eine Protokollzeile: mit_e6 je Band (MdAPE neu/alt, ±10 % verloren/gewonnen) und "ohne" je Art."""
    def pz(x):
        return "–" if x is None else f"{x * 100:.0f}"
    m6 = jb["lagen"].get("mit_e6", {})
    teile = [f"{b} {v['n']}: {pz(v['neu_median'])}/{pz(v['alt_median'])} %, ±10 % −{v['verloren']}/+{v['gewonnen']}" for b, v in m6.items()]
    namen = {"z": "keine Zeile", "u": "unplausibel", "m": "ohne minBuyout", "?": "alt"}
    oa = [f"{namen[a]} {v['n']}: {pz(v['neu_median'])} %" for a, v in jb["ohne_art"].items()]
    return (f"Prüfstein je Preisband ({jb['runden']} Runden, nur Messung): mit_e6 neu/alt " + ("; ".join(teile) or "–")
            + " | ohne: " + ("; ".join(oa) or "–") + ".")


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
