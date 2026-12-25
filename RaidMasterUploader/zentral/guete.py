"""GEHIRN-GUETE1: Güte des Gehirns nach dem messen, was für die Addons zählt – NUR MESSEN, ändert nichts am Betrieb.

Fall = (t, iid, mb, m24, m7, menge, z24, z48, z72, rausch, dichte) wie hist_train.faelle. Vorhersagen kommen von aussen (Funktion f -> Kupfer).
  fehler_masse(): Median der absoluten %-Abweichung, Anteil ±10/±20 %, Anteil "zu hoch"/"zu tief" (Ziel 0 oder fehlend -> nicht gezählt).
  entscheid(): Kauf lohnt, wenn der Netto-Erlös (Vorhersage × (1 − 5 % Gebühr)) mindestens Kaufpreis × (1 + 15 % Rendite) ist (Wächter-Regel).
    Kaufpreis = minBuyout zur Vorhersagezeit (f[2]). Einzahlung nicht gerechnet: Händlerpreis ist im Fall nicht da (bei Erfolg kommt sie zurück;
    nur das Ablaufrisiko fehlt -> Gewinne eher etwas zu hoch).
  entscheid_guete(): je Fall Entscheid gegen das echte Ergebnis (Netto-Erlös mit dem echten Preis +24/+48 Std.): richtig gekauft, Fehlkauf (Verlust oder
    Rendite unter 15 %), verpasst (hätte ≥ 15 % gebracht), richtig gelassen; Gewinn/Verlust je 1 Stück in Kupfer (gekauft: 0,95 × echt − Kaufpreis).
  lage(): dicht (≥ 12 Punkte im 24-Std.-Fenster) / mittel (4–11) / duenn (1–3) wie hist_fest.LAGEN.
Alle Teilmengen summieren sich zum Gesamt (Test).
GEHIRN-GUETE2 (1): kauf_kennzahlen() (Käufe, Präzision, Median-Rendite je Kauf, Saldo, Saldo ohne je 1 % Ausreisser oben/unten) und bericht() für das Training
(je Gruppe und Vorhersage: Fehlermasse + Entscheid-Güte +24/+48 Std.; "Preis bleibt" und 7-Tage-Median als Grundlinie).
"""
from __future__ import annotations

import statistics

GEBUEHR = 0.05            # AH-Gebühr beim Verkauf (belegt, wissen/wirtschaft-forever.md)
RENDITE = 0.15            # Wächter: Mindestrendite
FELD_ZIEL = {24: 6, 48: 7, 72: 8}


def lage(f) -> str:
    d = f[10] or 0
    return "dicht" if d >= 12 else "mittel" if d >= 4 else "duenn"


def fehler_masse(paare: list[tuple[float, float]]) -> dict:
    """paare = [(Vorhersage, Ziel)]. Zählt nur Ziel > 0."""
    ok = [(v, z) for v, z in paare if z and z > 0 and v is not None]
    n = len(ok)
    if not n:
        return {"n": 0, "median_abs": None, "le10": None, "le20": None, "zu_hoch": None, "zu_tief": None}
    rel = [(v - z) / z for v, z in ok]
    ab = [abs(r) for r in rel]
    return {"n": n, "median_abs": round(statistics.median(ab), 4), "le10": round(sum(a <= 0.1 + 1e-9 for a in ab) / n, 4),
            "le20": round(sum(a <= 0.2 + 1e-9 for a in ab) / n, 4), "zu_hoch": round(sum(r > 0 for r in rel) / n, 4),
            "zu_tief": round(sum(r < 0 for r in rel) / n, 4)}


def entscheid(kaufpreis: float, vorhersage: float) -> bool:
    return kaufpreis > 0 and vorhersage is not None and vorhersage * (1 - GEBUEHR) >= kaufpreis * (1 + RENDITE)


def entscheid_guete(faelle: list, vorhersage, h: int = 24) -> dict:
    """Entscheid-Güte über die Fälle (nur mit Ziel +h Std.). Kupfer-Summen je 1 Stück."""
    k = {"n": 0, "kauf": 0, "richtig_gekauft": 0, "fehlkauf": 0, "verpasst": 0, "richtig_gelassen": 0,
         "gewinn": 0, "verlust": 0, "verpasster_gewinn": 0}
    i = FELD_ZIEL[h]
    for f in faelle:
        echt = f[i]
        if not echt or not f[2]:
            continue
        k["n"] += 1
        netto = echt * (1 - GEBUEHR) - f[2]
        lohnt_echt = echt * (1 - GEBUEHR) >= f[2] * (1 + RENDITE)
        if entscheid(f[2], vorhersage(f)):
            k["kauf"] += 1
            if lohnt_echt:
                k["richtig_gekauft"] += 1
            else:
                k["fehlkauf"] += 1
            if netto >= 0:
                k["gewinn"] += int(round(netto))
            else:
                k["verlust"] += int(round(-netto))
        elif lohnt_echt:
            k["verpasst"] += 1
            k["verpasster_gewinn"] += int(round(netto))
        else:
            k["richtig_gelassen"] += 1
    k["treffer_entscheid"] = round((k["richtig_gekauft"] + k["richtig_gelassen"]) / k["n"], 4) if k["n"] else None
    k["praezision_kauf"] = round(k["richtig_gekauft"] / k["kauf"], 4) if k["kauf"] else None
    k["saldo"] = k["gewinn"] - k["verlust"]
    return k


def je_gruppe(faelle: list, schluessel) -> dict[str, list]:
    out: dict[str, list] = {}
    for f in faelle:
        out.setdefault(schluessel(f), []).append(f)
    return out


def kauf_kennzahlen(faelle: list, vorhersage, h: int = 24) -> dict:
    """Entscheid-Güte kompakt: Käufe, Präzision, Fehlkäufe, verpasst, Median-Rendite je Kauf, Saldo und Saldo ohne je 1 % Ausreisser (Kupfer, 1 Stück je Fall)."""
    k = entscheid_guete(faelle, vorhersage, h)
    i = FELD_ZIEL[h]
    netto = sorted(f[i] * (1 - GEBUEHR) - f[2] for f in faelle if f[i] and f[2] and entscheid(f[2], vorhersage(f)))
    rend = [(f[i] * (1 - GEBUEHR) - f[2]) / f[2] for f in faelle if f[i] and f[2] and entscheid(f[2], vorhersage(f))]
    a = len(netto) // 100
    return {"n": k["n"], "kaeufe": k["kauf"], "praezision": k["praezision_kauf"], "fehlkauf": k["fehlkauf"], "verpasst": k["verpasst"],
            "rendite_median": round(statistics.median(rend), 4) if rend else None, "saldo": k["saldo"],
            "saldo_ohne_ausreisser": int(round(sum(netto[a:len(netto) - a]))) if netto else 0}


def bericht(faelle: list, vorhersagen: dict, gruppen: dict) -> dict:
    """{Gruppenart: {Gruppe: {Vorhersage: {"fehler", "e24", "e48"}}}} – gruppen = {Art: Schlüssel-Funktion oder None (= alle)}."""
    out = {}
    for art, sf in gruppen.items():
        teile = {"alle": faelle} if sf is None else je_gruppe(faelle, sf)
        out[art] = {g: {name: {"fehler": fehler_masse([(fn(f), f[6]) for f in fs]), "e24": kauf_kennzahlen(fs, fn, 24), "e48": kauf_kennzahlen(fs, fn, 48)}
                        for name, fn in vorhersagen.items()} for g, fs in sorted(teile.items())}
    return out
