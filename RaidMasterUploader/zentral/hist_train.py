"""GEHIRN-HIST-TRAIN1 (Plan Bericht 2026-12-05-2140, angenommen Supervisor 05.12. 21:55 mit Auflagen; Entscheid Nutzer 21:31/21:36 "die Zukunft so
genau wie möglich prognostizieren", "intensiv"): das Training übt zusätzlich mit der AHledger-Preisgeschichte (Zweig "historie", series[] je Stunde).

Fälle (Quelle "historie"): je Item jede Stunde t der 7d-Reihe (Stundenwerte; 30d = Tageswerte, hier noch nicht – eigener Horizont später).
  Merkmale NUR aus Punkten ≤ t: min_t, m24 = Median der min in (t − 24 Std., t], m7 = Median der min in (t − 7 Tage, t], Menge_t.
  Fenster gefüllt wie GEHIRN-VERLAUF1 (erster Punkt ≤ t − 24 Std. UND ≥ 12 Werte im 24-Std.-Fenster). Ziel = min des Punkts nächst t + 24 Std.
  (± 1 Std.); + 48/+ 72 Std. berichtet. Rauschboden = Median der Nachbarpunkte des Ziels (± 2 Std., ohne das Ziel selbst).
  QUELLEN NIE GEMISCHT: Merkmale und Ziel eines Falls immer aus derselben Quelle (Geschichte-min = Minimum der Stunde, Verlauf = Momentaufnahme).
Modell 3: AHledger-Teil = w1·min + w2·m24 + w3·m7 (w ≥ 0, Summe 1, Gitter 0,1 = 66 Wahlen); min < 1s: nur min (wie 3b); Klemme wie 3b im Gehirn.
  Allgemein + je Gruppe (Preisband × Dichte = 12): eigene Gewichte einer Gruppe nur mit ≥ GRUPPE_LERN Lern- UND ≥ GRUPPE_PRUEF Prüffällen UND auf
  ihrem Prüf-Teil besser (Median UND Mittel) als die allgemeinen Gewichte; sonst allgemein.
Tor JE QUELLE: Modell 3 geht nur in Betrieb, wenn es auf dem Prüf-Drittel der Geschichte im Median UND Mittel besser ist als die Startwerte 3b
  (0,1·min + 0,9·m24) – und auf dem Prüf-Drittel des Verlaufs ebenfalls (Verlauf entscheidet bei Widerspruch; hat der Verlauf < MIN_PRUEF Prüffälle,
  zählt er nicht – das steht dann im Ergebnis).
Messgrössen: MdAPE, Mittel, Anteil ≤ 5/10/20 % je Quelle, je Gruppe, je Horizont; Rauschboden.
"""
from __future__ import annotations

import bisect
import calendar
import gzip
import json
import time

import gehirn

H = 3600
TAG = 86400
FENSTER_MIN_WERTE = 12
MIN_PRUEF = 1000
GRUPPE_LERN, GRUPPE_PRUEF = 2000, 500
W_WAHL = tuple((round(a / 10, 1), round(b / 10, 1), round((10 - a - b) / 10, 1)) for a in range(11) for b in range(11 - a))
W_START = (gehirn.B3_MB, gehirn.B3_M24, 0.0)
# MESSAUFTRAG TRAIN-TREFFER (Supervisor 07.12. 07:02, Frage des Nutzers "liegt das Gehirn rund 88 % richtig?"): Anteil der Vorhersagen auf dem Prüf-Drittel
# innerhalb ± dieser Grenzen des echten Preises (+24 Std.), alt (Startwerte 3b) gegen gelernt (Modell 3 mit Gruppen-w wie im Gehirn). Nur messen.
TREFFER_GRENZEN = (0.05, 0.10, 0.20, 0.50)
WENIG_PREISE = 10                  # "Items mit < 10 Preisen" = weniger als 10 Punkte in der 7d-Geschichte
ZWEIG_HIST = "historie"


def gruppe(mb: float, menge) -> str:
    band = "<1s" if mb < 100 else "1s-1g" if mb < 10_000 else "1g-10g" if mb < 100_000 else ">10g"
    dichte = "mittel" if menge is None else "duenn" if menge <= 3 else "dicht" if menge >= 50 else "mittel"
    return f"{band}|{dichte}"


def _median(v):
    return gehirn._median(v)


def vorhersage3(mb: float, m24: float, m7: float | None, w: tuple) -> float:
    if mb < gehirn.B3_UNTER:
        return float(mb)
    return w[0] * mb + w[1] * m24 + w[2] * (m7 if m7 else m24)


def kennz(es: list[float]) -> dict:
    if not es:
        return {"n": 0, "median": None, "mittel": None, "le5": None, "le10": None, "le20": None}
    n = len(es)
    return {"n": n, "median": round(_median(es), 4), "mittel": round(sum(es) / n, 4), "le5": round(sum(e <= 0.05 for e in es) / n, 4),
            "le10": round(sum(e <= 0.10 for e in es) / n, 4), "le20": round(sum(e <= 0.20 for e in es) / n, 4)}


def _fehler(v, z):
    return min(1.0, abs(v - z) / z)


def besser(a: dict, b: dict) -> bool:
    return bool(a["n"] and b["n"] and a["median"] < b["median"] and a["mittel"] < b["mittel"])


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Fälle aus der Geschichte
# ---------------------------------------------------------------------------------------------------------------------------------------------
def reihe_aus_antwort(obj: dict) -> list[tuple[int, int, int | None]]:
    """[(t, min, quantity)] der 7d-Stundenreihe einer gespeicherten Antwort (zeitlich sortiert, min > 0)."""
    out = []
    for x in (obj or {}).get("series") or []:
        try:
            t = calendar.timegm(time.strptime(str(x["t"])[:19], "%Y-%m-%dT%H:%M:%S"))
        except (KeyError, ValueError):
            continue
        m = x.get("min")
        if isinstance(m, (int, float)) and m > 0:
            q = x.get("quantity")
            out.append((t, int(m), int(q) if isinstance(q, (int, float)) else None))
    out.sort()
    return out


def _nah(ts: list[int], ziel: int, tol: int = H):
    k = bisect.bisect_left(ts, ziel - tol)
    best = None
    for q in range(k, min(k + 4, len(ts))):
        if abs(ts[q] - ziel) <= tol and (best is None or abs(ts[q] - ziel) < abs(ts[best] - ziel)):
            best = q
    return best


def faelle_aus_reihe(iid: int, r: list[tuple], min_werte: int | None = None) -> list[tuple]:
    """Fälle (t, iid, mb, m24, m7, menge, z24, z48, z72, rausch, dichte) – Merkmale nur aus Punkten ≤ t, Ziel aus derselben Reihe.
    dichte = Punkte in (t − 24 Std., t] (GEHIRN-LERNSTRATEGIE1 A, Entscheid 08:19: alle Items, Ergebnis je Lage); min_werte None = FENSTER_MIN_WERTE."""
    mw = FENSTER_MIN_WERTE if min_werte is None else min_werte
    ts = [x[0] for x in r]
    mins = [x[1] for x in r]
    out = []
    for j, (t, mb, menge) in enumerate(r):
        lo24 = bisect.bisect_right(ts, t - 24 * H)
        if ts[0] > t - 24 * H or j + 1 - lo24 < mw:
            continue
        q = _nah(ts, t + 24 * H)
        if q is None:
            continue
        lo7 = bisect.bisect_right(ts, t - 7 * TAG)
        m24 = _median(mins[lo24:j + 1])
        m7 = _median(mins[lo7:j + 1])
        z48, z72 = _nah(ts, t + 48 * H), _nah(ts, t + 72 * H)
        nb = [mins[i] for i in range(max(0, q - 3), min(len(ts), q + 4)) if i != q and abs(ts[i] - ts[q]) <= 2 * H]
        out.append((t, iid, mb, m24, m7, menge, mins[q], mins[z48] if z48 is not None else None, mins[z72] if z72 is not None else None,
                    _median(nb) if nb else None, j + 1 - lo24))
    return out


def lies_historie(api, log=print, min_werte: int | None = None, zweig: str | None = None, behalten=None) -> tuple[list[tuple], dict]:
    """Alle Fälle der Geschichte (7d) + Zahlen zum Lesen. Liest den Zweig "historie" (oder zweig, z. B. einen Allianz-Markt) nur.
    min_werte: Mindestzahl Punkte im 24-Std.-Fenster (None = FENSTER_MIN_WERTE; 1 = alle Items, Entscheid 08:19)."""
    mw = FENSTER_MIN_WERTE if min_werte is None else min_werte
    head = api.head(zweig or ZWEIG_HIST)
    if not head:
        return [], {"items": 0, "bloecke": 0}
    files = {e.get("path"): e.get("sha") for e in api.tree(head)}
    faelle, items, bloecke = [], 0, 0
    preise: dict[int, int] = {}                                            # TRAIN-TREFFER: Punkte je Item (nur für die Messung, nicht gespeichert)
    import historie as hi
    # Auflage (2) 04:55 + HIST-VOLLGAS1 Speicher: Block für Block. Ältere gemischte neu-Dateien (klein) zuerst; neu-Dateien JE BLOCK nur zusammen mit
    # ihrem Block. Reihenfolge je Item: Block, dann neu-Dateien nach Zeit (neuere gewinnt).
    neu = sorted((x for x in files if x and x.startswith(hi.NEU) and x.endswith(".json.gz")), key=hi.neu_schluessel)
    neu7: dict[str, dict] = {}
    je_block: dict[str, list[str]] = {}

    def lies(p):
        nonlocal bloecke
        try:
            d = json.loads(gzip.decompress(api.blob_text(files[p])).decode("utf-8"))
        except (ValueError, OSError) as e:
            log(f"Training: Geschichte {p} unlesbar ({type(e).__name__}) – ausgelassen.")
            return None
        bloecke += 1
        return d
    for p in neu:
        b = hi.neu_block(p)
        if b:
            je_block.setdefault(b, []).append(p)
            continue
        for iid, v in (lies(p) or {}).items():
            if isinstance(v, dict) and v.get("7d") is not None:
                neu7[iid] = hi.vereine(neu7.get(iid), v["7d"])                   # NACHZIEHEN: vereinigt wie beim Zusammenführen

    def nimm(iid, a7):
        nonlocal items
        r = reihe_aus_antwort(a7)
        preise[int(iid)] = len(r)
        if len(r) >= mw:
            items += 1
            fs = faelle_aus_reihe(int(iid), r, mw)
            faelle.extend(fs if behalten is None else [f for f in fs if behalten(f[0])])   # TRAIN-SPEICHER: beim Lesen ausdünnen, je Item
    vorhanden = {x for x in files if x and x.startswith("h/") and not x.startswith(hi.NEU) and x.endswith(".json.gz")}
    for p in sorted(vorhanden | set(je_block) | {hi.block_pfad(int(i)) for i in neu7}):
        eintraege: dict[str, dict] = {}
        if p in vorhanden:
            for iid, v in (lies(p) or {}).items():
                eintraege[iid] = (v or {}).get("7d")
        for iid in [i for i in neu7 if hi.block_pfad(int(i)) == p]:
            eintraege[iid] = hi.vereine(eintraege.get(iid), neu7.pop(iid))
        for q in je_block.get(p, []):
            for iid, v in (lies(q) or {}).items():
                if isinstance(v, dict) and v.get("7d") is not None:
                    eintraege[iid] = hi.vereine(eintraege.get(iid), v["7d"])
        for iid, a7 in eintraege.items():
            nimm(iid, a7)
        del eintraege
    faelle.sort()
    return faelle, {"items": items, "bloecke": bloecke, "preise_je_item": preise}


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Lernen und Prüfen
# ---------------------------------------------------------------------------------------------------------------------------------------------
def _mittel_je_w(fs: list[tuple]) -> dict[tuple, float]:
    """Mittlerer Fehler je Gewicht (für die Wahl auf dem Lern-Teil; schnell: nur Mittel, Median erst für die Gewinner)."""
    out = {}
    if not fs:
        return out
    teil = [(f[2], f[3], f[4] if f[4] else f[3], f[6]) for f in fs]
    unter = [(mb, z) for mb, _m24, _m7, z in teil if mb < gehirn.B3_UNTER]
    rest = [x for x in teil if x[0] >= gehirn.B3_UNTER]
    fix = sum(min(1.0, abs(mb - z) / z) for mb, z in unter)
    n = len(teil)
    for w in W_WAHL:
        a, b, c = w
        s = fix
        for mb, m24, m7, z in rest:
            v = a * mb + b * m24 + c * m7
            e = abs(v - z) / z
            s += e if e < 1.0 else 1.0
        out[w] = s / n
    return out


def waehle(fs: list[tuple]) -> tuple:
    m = _mittel_je_w(fs)
    return min(m, key=lambda w: (round(m[w], 9), -w[2], -w[1], w)) if m else W_START


def mess(fs: list[tuple], w: tuple, hz_index: int = 6) -> dict:
    return kennz([_fehler(vorhersage3(f[2], f[3], f[4], w), f[hz_index]) for f in fs if f[hz_index]])


def trainieren3(faelle: list[tuple]) -> dict:
    """Zeitlich geteilt (ältere 2/3 | jüngstes 1/3), allgemeine + Gruppen-Gewichte, Tor gegen die Startwerte, Horizonte, Rauschboden."""
    n = len(faelle)
    cut = (2 * n) // 3
    lern, pruef = faelle[:cut], faelle[cut:]
    erg = {"faelle": n, "lern": len(lern), "pruef": len(pruef), "lern_bis": lern[-1][0] if lern else None, "pruef_ab": pruef[0][0] if pruef else None,
           "w_start": list(W_START)}
    if not lern or len(pruef) < MIN_PRUEF:
        erg.update({"besser": False, "grund": f"zu wenige Fälle (Prüf {len(pruef)} < {MIN_PRUEF})"})
        return erg
    w = waehle(lern)
    p_start, p_w = mess(pruef, W_START), mess(pruef, w)
    erg.update({"w": list(w), "pruef_start": p_start, "pruef_w": p_w, "pruef_nur_min": mess(pruef, (1.0, 0.0, 0.0)), "besser": besser(p_w, p_start),
                "rauschboden": kennz([_fehler(f[9], f[6]) for f in pruef if f[9]]),
                "horizonte": {"24": p_w, "48": mess(pruef, w, 7), "72": mess(pruef, w, 8)}})
    gruppen = {}
    lern_g, pruef_g = {}, {}
    for f in lern:
        lern_g.setdefault(gruppe(f[2], f[5]), []).append(f)
    for f in pruef:
        pruef_g.setdefault(gruppe(f[2], f[5]), []).append(f)
    for g in sorted(set(lern_g) | set(pruef_g)):
        fl, fp = lern_g.get(g, []), pruef_g.get(g, [])
        z = {"lern": len(fl), "pruef": len(fp), "pruef_allg": mess(fp, w), "pruef_start": mess(fp, W_START)}
        if len(fl) >= GRUPPE_LERN and len(fp) >= GRUPPE_PRUEF:
            wg = waehle(fl)
            z["w"] = list(wg)
            z["pruef_w"] = mess(fp, wg)
            z["genutzt"] = besser(z["pruef_w"], z["pruef_allg"])
        else:
            z["genutzt"] = False
            z["grund"] = f"zu wenige Fälle (Lernen {len(fl)} < {GRUPPE_LERN} oder Prüfen {len(fp)} < {GRUPPE_PRUEF}) -> allgemein"
        gruppen[g] = z
    erg["gruppen"] = gruppen
    erg["grund"] = (f"Modell 3 auf dem Prüf-Drittel besser als die Startwerte (Median {p_w['median']} gegen {p_start['median']}, Mittel {p_w['mittel']} "
                    f"gegen {p_start['mittel']})" if erg["besser"] else
                    f"Modell 3 nicht besser als die Startwerte (Median {p_w['median']} gegen {p_start['median']}, Mittel {p_w['mittel']} gegen {p_start['mittel']})")
    return erg


def klassen_messen(faelle: list[tuple], m3: dict, kl: dict[int, str]) -> dict:
    """ITEM-KLASSE (Plan 0335, angenommen 06.12. 04:45) – NUR MESSEN: je Item-Klasse eigene w auf dem Lern-Teil, Prüfung auf dem Prüf-Drittel gegen die
    bisher genutzte Vorhersage des Items (Gruppen-w Band×Dichte, wenn genutzt, sonst allgemein). "genutzt" nur bei Lernen ≥ GRUPPE_LERN, Prüfen ≥
    GRUPPE_PRUEF und besser in Median UND Mittel. Fälle ohne Klasse zählen nicht. Ändert nichts am Gehirn."""
    if not kl or not m3.get("w"):
        return {"klassen": len(set(kl.values())) if kl else 0, "items_mit_klasse": len(kl or {}), "gemessen": False}
    n = len(faelle)
    cut = (2 * n) // 3
    w = tuple(m3["w"])
    gw = {g: tuple(z["w"]) for g, z in (m3.get("gruppen") or {}).items() if z.get("genutzt") and z.get("w")}

    def bisher(f):
        return gw.get(gruppe(f[2], f[5]), w)
    lern, pruef = {}, {}
    for k, f in enumerate(faelle):
        c = kl.get(f[1])
        if c:
            (lern if k < cut else pruef).setdefault(c, []).append(f)
    out = {}
    for c in sorted(set(lern) | set(pruef)):
        fl, fp = lern.get(c, []), pruef.get(c, [])
        z = {"lern": len(fl), "pruef": len(fp),
             "pruef_bisher": kennz([_fehler(vorhersage3(f[2], f[3], f[4], bisher(f)), f[6]) for f in fp if f[6]])}
        if len(fl) >= GRUPPE_LERN and len(fp) >= GRUPPE_PRUEF:
            wc = waehle(fl)
            z["w"] = list(wc)
            z["pruef_w"] = mess(fp, wc)
            z["genutzt"] = besser(z["pruef_w"], z["pruef_bisher"])
        else:
            z["genutzt"] = False
            z["grund"] = f"zu wenige Fälle (Lernen {len(fl)} < {GRUPPE_LERN} oder Prüfen {len(fp)} < {GRUPPE_PRUEF})"
        out[c] = z
    return {"klassen": len(set(kl.values())), "items_mit_klasse": len(kl), "gemessen": True, "je_klasse": out}


def anteile(es: list[float]) -> dict:
    """TRAIN-TREFFER: Anteil der Fehler ≤ jeder Grenze (Schlüssel "5", "10", "20", "50"; 4 Stellen). Grenze eingeschlossen (Rundungsrest 1e-9)."""
    n = len(es)
    out = {"n": n}
    for g in TREFFER_GRENZEN:
        out[str(round(g * 100))] = round(sum(1 for e in es if e <= g + 1e-9) / n, 4) if n else None
    return out


def treffer(faelle: list[tuple], m3: dict, kl: dict[int, str] | None = None, preise: dict[int, int] | None = None) -> dict:
    """MESSAUFTRAG TRAIN-TREFFER: auf dem Prüf-Drittel (wie trainieren3) je Fall Fehler gegen den echten Preis +24 Std. – alt = Startwerte 3b, gelernt =
    Modell 3 (Gruppen-w Band×Dichte, wenn genutzt, sonst allgemein – wie das Gehirn). Gesamt, Items mit < WENIG_PREISE Punkten, je Warengruppe (fcGroups,
    Items ohne Klasse fehlen dort). Ändert nichts am Gehirn."""
    if not m3.get("w"):
        return {"gemessen": False, "grund": m3.get("grund") or "kein Modell 3"}
    n = len(faelle)
    pruef = [f for f in faelle[(2 * n) // 3:] if f[6]]
    w = tuple(m3["w"])
    gw = {g: tuple(z["w"]) for g, z in (m3.get("gruppen") or {}).items() if z.get("genutzt") and z.get("w")}

    def paar(fs):
        return {"alt": anteile([_fehler(vorhersage3(f[2], f[3], f[4], W_START), f[6]) for f in fs]),
                "gelernt": anteile([_fehler(vorhersage3(f[2], f[3], f[4], gw.get(gruppe(f[2], f[5]), w)), f[6]) for f in fs])}
    out = {"gemessen": True, "gesamt": paar(pruef)}
    if preise is not None:
        out["wenig_preise"] = paar([f for f in pruef if preise.get(f[1], 0) < WENIG_PREISE])
    if kl:
        je: dict[str, list] = {}
        for f in pruef:
            c = kl.get(f[1])
            if c:
                je.setdefault(c, []).append(f)
        out["je_klasse"] = {c: paar(je[c]) for c in sorted(je)}
    return out


def betrieb_vorhersage(m3: dict):
    """(Vorhersage-Funktion f -> Kupfer, par) mit GENAU den Gewichten des Betriebs (gehirn.modell3_par + gehirn.w_waehlen), ohne Klemme."""
    par = dict(gehirn.B3_START)
    gehirn.modell3_par(m3, par, [], "", log=lambda x: None)

    def v(f):
        mb, m24, m7 = f[2], f[3], f[4]
        if par["unter"] and mb < gehirn.B3_UNTER:
            return float(mb)
        if not par.get("w"):
            return par["a"] * mb + (1 - par["a"]) * m24
        w = gehirn.w_waehlen(par, f[1], mb, f[5], f[10], m7)
        return w[0] * mb + w[1] * m24 + w[2] * (m7 if m7 else m24)
    return v, par


def guete_messen(faelle: list[tuple], m3: dict, kl: dict[int, str] | None = None) -> dict:
    """GEHIRN-GUETE2 (1): auf dem Prüf-Drittel (wie treffer) Fehlermasse und Entscheid-Güte je Warengruppe/Lage für Betrieb, "Preis bleibt",
    7-Tage-Median und gelernt (Messgrösse). Nur Messung."""
    import guete
    n = len(faelle)
    pruef = [f for f in faelle[(2 * n) // 3:] if f[6]]
    vb, _par = betrieb_vorhersage(m3)
    w = tuple(m3["w"]) if m3.get("w") else W_START
    gw = {g: tuple(z["w"]) for g, z in (m3.get("gruppen") or {}).items() if z.get("genutzt") and z.get("w")}
    vorh = {"betrieb": vb, "preis_bleibt": lambda f: float(f[2]), "m7": lambda f: float(f[4] or f[3]),
            "gelernt": lambda f: vorhersage3(f[2], f[3], f[4], gw.get(gruppe(f[2], f[5]), w))}
    gr = {"gesamt": None, "lage": guete.lage}
    if kl:
        gr["klasse"] = lambda f: kl.get(f[1], "ohne")
    return {"gemessen": True, "pruef": len(pruef), "regel": {"gebuehr": guete.GEBUEHR, "rendite": guete.RENDITE}, **guete.bericht(pruef, vorh, gr)}


def guete_zeilen(g: dict) -> list[str]:
    """Protokoll: eine Zeile gesamt (alle Vorhersagen), eine Zeile je Warengruppe (Betrieb gegen Preis bleibt)."""
    def pz(x):
        return "–" if x is None else f"{x * 100:.1f}"

    def gold(x):
        return f"{x / 10000:.0f}g"

    def teil(name, z):
        f, e, e48 = z["fehler"], z["e24"], z["e48"]
        return (f"{name}: Median-Fehler {pz(f['median_abs'])} %, zu hoch {pz(f['zu_hoch'])} %, Käufe {e['kaeufe']}, Präzision {pz(e['praezision'])} %, "
                f"Rendite-Median {pz(e['rendite_median'])} %, Saldo {gold(e['saldo'])} (ohne Ausreisser {gold(e['saldo_ohne_ausreisser'])}), +48 Std. {gold(e48['saldo'])}")
    a = g["gesamt"]["alle"]
    z = [f"Training Güte (Prüf-Drittel {g['pruef']} Fälle; Kauf wenn 0,95 × Vorhersage ≥ 1,15 × minBuyout; Ergebnis mit minBuyout +24 Std.): "
         + " | ".join(teil(n, a[n]) for n in ("betrieb", "preis_bleibt", "m7", "gelernt"))]
    if "klasse" in g:
        z.append("Training Güte je Warengruppe (Betrieb: Median-Fehler / zu hoch / Käufe / Präzision / Saldo +24 Std.; Preis bleibt: Median-Fehler): " + ", ".join(
            f"{c} {pz(d['betrieb']['fehler']['median_abs'])}/{pz(d['betrieb']['fehler']['zu_hoch'])}/"
            f"{d['betrieb']['e24']['kaeufe']}/{pz(d['betrieb']['e24']['praezision'])}/{gold(d['betrieb']['e24']['saldo'])}; {pz(d['preis_bleibt']['fehler']['median_abs'])}"
            for c, d in g["klasse"].items()))
    return z


def treffer_betrieb(faelle: list[tuple], m3: dict, kl: dict[int, str] | None = None) -> dict:
    """GEHIRN-KRAEUTER1 A: Treffer mit GENAU den Gewichten des Betriebs (gehirn.modell3_par: feste Menge, Lage, Warengruppe, Band×Dichte, PLAN-C1,
    SCHUTZ-M7-1; gehirn.w_waehlen). Nicht übernommen -> Startwerte. Lage aus der Dichte des Falls, m7 aus dem Fall. Gesamt und je Warengruppe."""
    n = len(faelle)
    pruef = [f for f in faelle[(2 * n) // 3:] if f[6]]
    v, par = betrieb_vorhersage(m3)
    kje = par.get("klasse_je_item") or {}
    out = {"gesamt": anteile([_fehler(v(f), f[6]) for f in pruef]), "modell3": bool(par.get("w")), "klassen_im_betrieb": sorted(set(kje.values()))}
    if kl:
        je: dict[str, list] = {}
        for f in pruef:
            c = kl.get(f[1])
            if c:
                je.setdefault(c, []).append(f)
        out["je_klasse"] = {c: anteile([_fehler(v(f), f[6]) for f in je[c]]) for c in sorted(je)}
    return out


def treffer_zeile(t: dict) -> str:
    """Eine Protokollzeile zu TRAIN-TREFFER (Prozent mit 1 Stelle)."""
    if not t.get("gemessen"):
        return f"Training Treffer: nicht gemessen ({t.get('grund')})."

    def pz(a):
        return "/".join("–" if a[str(round(g * 100))] is None else f"{a[str(round(g * 100))] * 100:.1f}" for g in TREFFER_GRENZEN) + " %"

    b = t.get("betrieb") or {}

    def ap(p, bp=None):
        return f"alt {pz(p['alt'])} -> gelernt {pz(p['gelernt'])}" + (f" -> Betrieb {pz(bp)}" if bp else "")
    g = t["gesamt"]
    z = f"Training Treffer (Prüf-Drittel, Anteil innerhalb ±5/±10/±20/±50 % des Preises +24 Std.): alle {g['alt']['n']} Fälle {ap(g, b.get('gesamt'))}"
    if "wenig_preise" in t:
        z += f"; Items mit < {WENIG_PREISE} Preisen {t['wenig_preise']['alt']['n']} Fälle {ap(t['wenig_preise'])}"
    if t.get("je_klasse"):
        bk = b.get("je_klasse") or {}
        z += "; je Warengruppe (±10 %, alt -> gelernt" + (" -> Betrieb" if bk else "") + "): " + ", ".join(
            f"{c} {p['alt']['n']}: " + ("–" if p["alt"]["10"] is None else f"{p['alt']['10'] * 100:.1f} -> {p['gelernt']['10'] * 100:.1f}"
                                         + (f" -> {bk[c]['10'] * 100:.1f}" if bk.get(c, {}).get("10") is not None else "") + " %")
            for c, p in t["je_klasse"].items())
    else:
        z += "; je Warengruppe: keine Klassen (fcGroups fehlt)"
    return z + "."


def wechsel(alt: dict | None, neu: dict) -> list[str]:
    """Auflage (2): welche Gewichte (allgemein / je Gruppe) haben sich gegenüber dem letzten Lauf geändert."""
    if not alt:
        return []
    out = []
    if alt.get("w") != neu.get("w"):
        out.append(f"allgemein {alt.get('w')} -> {neu.get('w')}")
    ag, ng = alt.get("gruppen") or {}, neu.get("gruppen") or {}
    for g in sorted(set(ag) | set(ng)):
        a = (ag.get(g) or {}).get("w") if (ag.get(g) or {}).get("genutzt") else None
        b = (ng.get(g) or {}).get("w") if (ng.get(g) or {}).get("genutzt") else None
        if a != b:
            out.append(f"{g} {a or 'allgemein'} -> {b or 'allgemein'}")
    return out


def pruef_verlauf(faelle_v: list[dict], w: tuple, gruppen: dict) -> dict:
    """Tor des Verlaufs: Modell 3 (mit Gruppen) gegen die Startwerte auf dem jüngsten Drittel der Verlauf-Fälle (Merkmale/Ziel aus dem Verlauf)."""
    pruef = faelle_v[(2 * len(faelle_v)) // 3:]
    pruef = [f for f in pruef if f.get("m7")]

    def wg(f):
        z = gruppen.get(gruppe(f["mb"], f.get("menge"))) or {}
        return tuple(z["w"]) if z.get("genutzt") else w
    neu = kennz([_fehler(vorhersage3(f["mb"], f["m24"], f["m7"], wg(f)), f["z"][24]) for f in pruef])
    start = kennz([_fehler(vorhersage3(f["mb"], f["m24"], f["m7"], W_START), f["z"][24]) for f in pruef])
    zaehlt = len(pruef) >= MIN_PRUEF
    return {"pruef": len(pruef), "neu": neu, "start": start, "zaehlt": zaehlt, "besser": besser(neu, start) if zaehlt else None}


# ---------------------------------------------------------------------------------------------------------------------------------------------
# GEHIRN-PROGNOSE1 (Plan 2140, angenommen 21:55 mit Auflage s24_null): Preisrichtung +24/+48 Std. je Gruppe, gemessen auf dem Prüf-Drittel
# ---------------------------------------------------------------------------------------------------------------------------------------------
P_SCHWELLE = 0.05                   # steigt > +5 % / fällt < −5 % / sonst gleich (gegen min_t)
P_MIN = 500                         # Gruppe wird nur geliefert mit ≥ 500 Prüffällen (+24 Std.) UND besser als "bleibt gleich"


def richtung(v: float, mb: float, schwelle: float = P_SCHWELLE) -> int:
    return 1 if v > mb * (1 + schwelle) else (-1 if v < mb * (1 - schwelle) else 0)


def prognose_messen(pruef: list[tuple], w: tuple, gruppen_w: dict) -> dict:
    """Je Gruppe: Trefferquote der Richtung des Modells (s24/s48) und von "bleibt gleich" (s24_null/s48_null), n, liefern (Auflage 21:55)."""
    roh: dict[str, dict] = {}
    for f in pruef:
        t, _iid, mb, m24, m7, menge, z24, z48 = f[:8]
        g = gruppe(mb, menge)
        wg = tuple(gruppen_w.get(g) or w)
        r = richtung(vorhersage3(mb, m24, m7, wg), mb)
        z = roh.setdefault(g, {"t24": 0, "n24": 0, "g24": 0, "t48": 0, "n48": 0, "g48": 0})
        for hz, ziel in (("24", z24), ("48", z48)):
            if ziel:
                echt = richtung(ziel, mb)
                z["n" + hz] += 1
                z["t" + hz] += (r == echt)
                z["g" + hz] += (echt == 0)
    out = {}
    for g, z in sorted(roh.items()):
        def q(a, n):
            return round(a / n, 4) if n else None
        e = {"n24": z["n24"], "s24": q(z["t24"], z["n24"]), "s24_null": q(z["g24"], z["n24"]),
             "n48": z["n48"], "s48": q(z["t48"], z["n48"]), "s48_null": q(z["g48"], z["n48"])}
        e["liefern"] = bool(e["n24"] >= P_MIN and e["s24"] is not None and e["s24"] > e["s24_null"])
        out[g] = e
    return out
