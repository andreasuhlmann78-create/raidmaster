"""AUFTRAG WAECHTER-TRAIN1 (Entscheid Nutzer 08.12. 00:19/00:22, Supervisor 45e2b356, Takt d51a41a7, Anstoss 44ee1bed): ZWEITER, eigener Trainingslauf
(waechter_training.yml), der die Frage des Wächters lernt: "lohnt sich ein Kauf zu diesem Preis?". Das Marktwert-Training (training.py, hist_train.py,
hist_fest.py) bleibt unverändert – dieses Modul liest nur und schreibt NUR den eigenen Zweig "waechter-training" (waechter_training.json).

FALL (je Item der Preisgeschichte, Zweig "historie" = nur unser Markt Horde, je Stunde t der 7d-Reihe):
  Angebot p = billigstes Angebot (min) bei t. Wert W = Median der min-Preise in (t − 24 Std., t) OHNE den Punkt bei t (das Angebot selbst zieht den Wert
  nicht nach unten; nur Daten vor t). q = p / W. Nur gefülltes Fenster (erster Punkt ≤ t − 24 Std., ≥ 1 Wert davor).
  Gemeinsame Schranken der heutigen Wächter-Regel (Watcher.lua, mit Gehirn-Wert): p ≥ 1s (BRAIN_MIN_PRICE), q ≥ 10 % (BRAIN_MIN_PCT); nur q ≤ 1.
AUSGANG (Kauf bei t, Einstellen ab t + 1 Std. zum Preis s = W, Auktionen à 24 Std., X Tage, Startwert 3 je Warengruppe):
  Verkauf belegt in Stunde u, wenn das billigste Angebot bei u ≥ s ist (unsere Auktion wäre die billigste) UND es bis zur nächsten Stunde verschwindet
  (min steigt, oder min gleich und Menge sinkt) – die Käufer nahmen das Billigste; unseres wäre zuerst weg gewesen. Verdacht, zu messen: ein Verschwinden
  kann auch Ablauf/Abbruch sein (zu optimistisch); das gekaufte Angebot p bleibt in der Geschichte stehen, wenn es niemand kaufte (zu vorsichtig).
  Erlös je Wert g = 0,95 − Einzahlung × verlorene Auktionen (verkauft) bzw. 0,95 × min(Ende)/W − Einzahlung × X (nicht verkauft, Bewertung zum Markt am
  Ende). Gewinn = g × W − p, Rendite = Gewinn / p. "ja" = verkauft UND Gewinn ≥ Mindestgewinn × p; "nein" = sonst; "unbekannt" = kein Verkauf belegt UND
  die Reihe deckt die X Tage nicht (letzter Punkt vor t + X − 2 Std. oder < 50 % der Stunden) – zählt nirgends als nein.
  Einzahlung: Händlerpreis × 5 % je 2 Std. (wirtschaft-forever.md) – der Händlerpreis fehlt im Job-Repo, darum EINZAHLUNG_JE_W (Anteil vom Wert je
  verlorener 24-Std.-Auktion) – Verdacht, zu messen (Messauftrag: Händlerpreis je Item aus AHS).
LERNEN (Lern-Teil): je Warengruppe (klassen.json) × Lage (dicht/mittel/duenn wie hist_fest) × Band (Wert 1s–1g / 1g–10g / > 10g) die mittlere Rendite
  je Zwanzigstel von q. Gemessen 08.12.: der Erlös hängt stark von q ab (Angebote weit unter dem Wert verkaufen sich zu W seltener – a 0,57–0,75 bei
  q < 0,5 gegen 0,89 bei q > 0,9), darum je Zwanzigstel statt eines Mittels je Zelle. q* = höchste Grenze, bis zu der jedes belegte Zwanzigstel
  (≥ BIN_MIN_N Fälle) die Erwartung ≥ Mindestgewinn hat, mit Sicherheitsmarge (untere Vertrauensgrenze Z); q_punkt dasselbe ohne Marge;
  Marge = q_punkt − q*; Trefferquote = Anteil "ja" der Lern-Fälle mit q ≤ q*. Zu wenig Fälle (< ZELLE_MIN_N) -> Lage×Band, Band, alle.
PRÜFEN (fest, PRUEFMENGE_W Version 1): Prüf-Items (feste Hälfte nach Item-Nummer) mit t im Prüf-Fenster; Lern-Fälle nur von den ANDEREN Items, mit Beginn
  vor dem Prüf-Fenster oder ab Fenster-Ende + X (siehe teil()). Heute: Kauf wenn q ≤ 0,50 (db.threshold 50). Gelernt: q ≤
  min(q*, 0,50) – ZWISCHENREGEL (Supervisor 00:23): das Gehirn darf die Kaufgrenze nur SENKEN ("betrieb"). KANDIDAT (Entscheid Nutzer 08.12. 01:04):
  q* ohne Deckel, eigene Kennzahlen und Regel E gegen heute – nur Testumgebung, nicht im Spiel. Kennzahlen: Anteil Käufe "ja", Anteil mit Gewinn > 0,
  Gewinn je eingesetztem Gold, verpasste Schnäppchen (Käufe "ja" von heute, die gelernt ausfallen). Übernahme wie Regel E: Anteil "ja" UND Gewinn je Gold
  je ≥ E_BESSER besser, und keine Gruppe (≥ E_GRUPPE_N heutige Käufe) im Gewinn je Gold mehr als E_GRUPPE_SCHLECHTER schlechter.
"""
from __future__ import annotations

import bisect
import calendar
import gzip
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import hist_train as ht  # noqa: E402
import historie as hi  # noqa: E402
import training  # noqa: E402
import schiedsrichter  # noqa: E402
import upload  # noqa: E402  (nur die Speichergrenze wie TRAIN-SPEICHER und das Lesen von klassen.json; nichts davon wird geändert)

ZWEIG, DATEI = "waechter-training", "waechter_training.json"
ZWEIG_HIST = "historie"
H, TAG = 3600, 86400
GEBUEHR = 0.05                         # AH-Gebühr beim Verkauf (wirtschaft-forever.md, belegt)
MINDESTGEWINN = 0.20                   # AHS Seller:MinProfitPct (Einstellung "Mindestrendite", Standard 20 %)
SCHWELLE_HEUTE = 0.50                  # AHS Watcher: db.threshold Standard 50 (Preis ≤ Wert × 50 %)
MIN_PCT = 0.10                         # AHS Watcher: BRAIN_MIN_PCT
MIN_PREIS = 100                        # AHS Watcher: BRAIN_MIN_PRICE (1s)
TAGE_START = 3                         # X Tage (Startwert, je Warengruppe änderbar in TAGE_JE_KLASSE)
TAGE_JE_KLASSE: dict[str, int] = {}
EINZAHLUNG_JE_W = 0.10                 # nur noch Rückfall für Items OHNE Händlerpreis (Verdacht): Einzahlung je verlorener 24-Std.-Auktion als Anteil vom Wert
EINZAHLUNG_24H = 0.60                  # HAENDLERPREIS1 (belegt, wirtschaft-forever.md): Händlerpreis × 5 % je 2 Std. -> 24 Std. = 60 %, Minimum 1c je Auktion
DECKUNG = 0.5                          # "nein" nur, wenn ≥ 50 % der Stunden der X Tage Punkte haben und die Reihe bis t + X − 2 Std. reicht
Z = 1.645                              # Sicherheitsmarge: einseitig 95 %
ZELLE_MIN_N = 200                      # entschiedene Lern-Fälle je Zelle, sonst nächste Ebene
E_BESSER, E_GRUPPE_SCHLECHTER, E_GRUPPE_N = 0.002, 0.005, 500
LAGEN = (("dicht", 12, 10 ** 9), ("mittel", 4, 11), ("duenn", 1, 3))
PRUEFMENGE_W = {"version": 1,
                "von": calendar.timegm((2026, 12, 2, 0, 0, 0)),     # 02.12.2026 00:00 UTC
                "bis": calendar.timegm((2026, 12, 4, 0, 0, 0)),     # 04.12.2026 00:00 UTC (Ausgänge bis 07.12. 00:00 in den Daten)
                "teil": 2}                                           # Prüf-Items: (Item × 2654435761) mod 2^32 mod 2 == 0


def band(w: float) -> str:
    return "<1s" if w < 100 else "1s-1g" if w < 10_000 else "1g-10g" if w < 100_000 else ">10g"


def lage(dichte: int) -> str:
    return next((n for n, lo, hi_ in LAGEN if lo <= dichte <= hi_), "duenn")


def pruef_item(iid: int, pm: dict = PRUEFMENGE_W) -> bool:
    return ((iid * 2654435761) % 2 ** 32) % pm["teil"] == 0


def teil(iid: int, t: int, tage: int, pm: dict = PRUEFMENGE_W) -> str | None:
    """"pruef" | "lern" | None. Prüf-Items nur im Prüf-Fenster; Lern-Items nur mit Beginn VOR dem Prüf-Fenster oder ab Fenster-Ende + X Tage.
    Streng getrennt wäre zusätzlich "Ausgang vor dem Prüf-Fenster" (t + X ≤ von) – mit heute 8 Tagen Stundenreihe bliebe dann kein Lern-Fall
    (gemessen 08.12.: 4'886 entschiedene, nur aus den ersten Stunden). Darum: nach Item getrennt (keine Reihe eines Prüf-Items im Lernen) und
    zeitlich nach Beginn; Rest-Verdacht: marktweite Bewegungen im Prüf-Fenster wirken auf die Ausgänge beider Teile (im Bericht genannt)."""
    if pruef_item(iid, pm):
        return "pruef" if pm["von"] <= t < pm["bis"] else None
    if t < pm["von"] or t >= pm["bis"] + tage * TAG:
        return "lern"
    return None


def ausgang(ts: list[int], mins: list[int], mengen: list, j: int, s: float, tage: int, dep: float = EINZAHLUNG_JE_W) -> tuple[str, float | None]:
    """("verkauft" | "nicht" | "unbekannt", g = Erlös je Wert oder None). Nur Punkte nach j (Zukunft); s = Verkaufspreis (= W).
    Stunden mit min ≤ p (= mins[j]) zählen weder als Beleg noch zur Deckung: dort steht womöglich noch das Angebot, das wir gekauft hätten (oder ein
    noch billigeres) – was ohne es das Billigste wäre, zeigt die Reihe nicht."""
    t, p = ts[j], mins[j]
    start, ende = t + H, t + tage * TAG
    k = bisect.bisect_left(ts, start, lo=j + 1)
    n_std = 0
    while k < len(ts) and ts[k] <= ende:
        if mins[k] <= p:
            k += 1
            continue
        n_std += 1
        if k + 1 < len(ts) and ts[k + 1] - ts[k] <= 2 * H and mins[k] >= s:
            weg = mins[k + 1] > mins[k] or (mins[k + 1] == mins[k] and mengen[k] is not None and mengen[k + 1] is not None
                                             and mengen[k + 1] < mengen[k])
            if weg:
                verloren = max(0, (ts[k + 1] - start) // TAG)
                return "verkauft", (1 - GEBUEHR) - dep * min(verloren, tage)
        k += 1
    letzter = bisect.bisect_right(ts, ende) - 1
    if letzter <= j or ts[letzter] < ende - 2 * H or n_std < DECKUNG * tage * 24:
        return "unbekannt", None
    return "nicht", (1 - GEBUEHR) * mins[letzter] / s - dep * tage


def einzahlung_je_w(w: float, hp: int | None, dep: float | None = None) -> float:
    """Einzahlung je verlorener 24-Std.-Auktion (1 Stück) als Anteil vom Wert W: exakt aus dem Händlerpreis (HAENDLERPREIS1: max(1c, 60 % × Händlerpreis));
    ohne Händlerpreis EINZAHLUNG_JE_W; dep (Zahl) erzwingt einen festen Anteil (nur für die Empfindlichkeits-Messung)."""
    if dep is not None:
        return dep
    if hp is None:
        return EINZAHLUNG_JE_W
    return max(1, math.floor(EINZAHLUNG_24H * hp)) / w


def faelle_item(iid: int, r: list[tuple], kl: str, dep: float | None = None, pm: dict = PRUEFMENGE_W, hp: int | None = None):
    """Fälle eines Items: (teil, zelle, q, p, W, ausgang, g). Nur Kauf-Kandidaten (p ≥ 1s, 10 % ≤ q ≤ 1). hp = Händlerpreis (Kupfer je Stück) oder None."""
    tage = TAGE_JE_KLASSE.get(kl, TAGE_START)
    ts = [x[0] for x in r]
    mins = [x[1] for x in r]
    mengen = [x[2] for x in r]
    out = []
    for j in range(1, len(ts)):
        t, p = ts[j], mins[j]
        if p < MIN_PREIS or ts[0] > t - 24 * H:
            continue
        lo = bisect.bisect_right(ts, t - 24 * H)
        if lo >= j:
            continue
        w = ht._median(mins[lo:j])
        if not w or p > w or p < MIN_PCT * w:
            continue
        tl = teil(iid, t, tage, pm)
        if tl is None:
            continue
        a, g = ausgang(ts, mins, mengen, j, w, tage, einzahlung_je_w(w, hp, dep))
        out.append((tl, (kl, lage(j + 1 - lo), band(w)), p / w, p, w, a, g))
    return out


def echt_vergleich(r: list[tuple], zeilen: list[tuple[int, dict]], tage: int, hp: int | None, dep: float | None = None) -> list[tuple[str, str]]:
    """WAECHTER-ECHT1: je echtem Kauf (t_upload, Zeile) (wirklich, Stellvertreter). Wirklich: "entzaubert" (nicht vergleichbar), "verkauft ≤ X T." /
    "verkauft > X T." / "verkauft (Zeit unbekannt)" (weg verkauft/teil), "nicht verkauft" (lager, Kauf ≥ X Tage vor dem Upload), "offen" (lager, jünger).
    Stellvertreter: Ausgang wie im Training ab der ersten Stunde der Reihe ≤ 1 Std. nach dem Kauf, s = W; "ohne Reihe", wenn dort kein Fall möglich ist."""
    ts = [x[0] for x in r]
    mins = [x[1] for x in r]
    mengen = [x[2] for x in r]
    out = []
    for tu, z in zeilen:
        try:
            tk = int(z["t"])
        except (TypeError, ValueError):
            continue
        weg = z.get("weg")
        if weg == "entzaubert":
            wirk = "entzaubert"
        elif weg in ("verkauft", "teil"):
            try:
                d = float(z.get("tage") or "")
                wirk = f"verkauft ≤ {tage} T." if d <= tage else f"verkauft > {tage} T."
            except ValueError:
                wirk = "verkauft (Zeit unbekannt)"
        elif str(z.get("abgl") or "0") in ("", "0"):
            wirk = "lager, nie abgelaufen"                         # nicht belegt eingestellt (z. B. zum Entzaubern gekauft) – nicht vergleichbar
        else:
            wirk = "nicht verkauft" if tu - tk >= tage * TAG else "offen"
        j = bisect.bisect_left(ts, tk)
        stv = "ohne Reihe"
        if j < len(ts) and ts[j] - tk <= H and ts[0] <= ts[j] - 24 * H:
            lo = bisect.bisect_right(ts, ts[j] - 24 * H)
            if lo < j:
                w = ht._median(mins[lo:j])
                if w:
                    stv = ausgang(ts, mins, mengen, j, w, tage, einzahlung_je_w(w, hp, dep))[0]
        out.append((wirk, stv))
    return out


def ist_ja(a: str, g: float | None, q: float) -> bool:
    return a == "verkauft" and g is not None and g >= (1 + MINDESTGEWINN) * q - 1e-12


def lies_reihen(api, je_item, log=print, zweig: str = ZWEIG_HIST) -> dict:
    """Wie hist_train.lies_historie (Blöcke + neu-Dateien vereinigt, Block für Block), aber je Item die Reihe (t, min, Menge) an je_item(iid, r)
    statt Fällen des Marktwert-Trainings (hist_train bleibt unverändert, Pin 7de47e97)."""
    head = api.head(zweig)
    if not head:
        return {"items": 0, "bloecke": 0}
    files = {e.get("path"): e.get("sha") for e in api.tree(head)}
    zahl = {"items": 0, "bloecke": 0}

    def lies(p):
        try:
            d = json.loads(gzip.decompress(api.blob_text(files[p])).decode("utf-8"))
        except (ValueError, OSError) as e:
            log(f"Wächter-Training: Geschichte {p} unlesbar ({type(e).__name__}) – ausgelassen.")
            return None
        zahl["bloecke"] += 1
        return d
    neu = sorted((x for x in files if x and x.startswith(hi.NEU) and x.endswith(".json.gz")), key=hi.neu_schluessel)
    neu7: dict[str, dict] = {}
    je_block: dict[str, list[str]] = {}
    for p in neu:
        b = hi.neu_block(p)
        if b:
            je_block.setdefault(b, []).append(p)
            continue
        for iid, v in (lies(p) or {}).items():
            if isinstance(v, dict) and v.get("7d") is not None:
                neu7[iid] = hi.vereine(neu7.get(iid), v["7d"])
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
            try:
                r = ht.reihe_aus_antwort(a7)
            except (TypeError, AttributeError):
                continue
            if len(r) >= 2:
                zahl["items"] += 1
                je_item(int(iid), r)
        del eintraege
    return zahl


class Sammler:
    """Nur Summen (kein Fall bleibt im Speicher): Lernen je (Zelle, Zwanzigstel von q) = [n, Σr, Σr², ja, verkauft] mit r = Rendite;
    Prüfen je (Zelle, Hundertstel von q) = [ja, nein, unbekannt, Gewinn>0, Σp, ΣGewinn, entschieden]."""

    def __init__(self):
        self.lern: dict[tuple, list] = {}
        self.pruef: dict[tuple, list] = {}
        self.zahl = {"lern": 0, "pruef": 0, "lern_unbekannt": 0, "pruef_unbekannt": 0}

    def nimm(self, f):
        tl, zelle, q, p, w, a, g = f
        if a == "unbekannt":
            self.zahl[tl + "_unbekannt"] += 1
            if tl == "pruef":
                self.pruef.setdefault((zelle, math.ceil(q * 100 - 1e-9)), [0, 0, 0, 0, 0, 0.0, 0])[2] += 1
            return
        self.zahl[tl] += 1
        gewinn = g * w - p
        ja = ist_ja(a, g, q)
        if tl == "lern":
            r = gewinn / p
            b = self.lern.setdefault((zelle, math.ceil(q * 20 - 1e-9)), [0, 0.0, 0.0, 0, 0])
            b[0] += 1
            b[1] += r
            b[2] += r * r
            b[3] += ja
            b[4] += a == "verkauft"
            return
        b = self.pruef.setdefault((zelle, math.ceil(q * 100 - 1e-9)), [0, 0, 0, 0, 0, 0.0, 0])
        b[0] += ja
        b[1] += not ja
        b[3] += gewinn > 0
        b[4] += p
        b[5] += gewinn
        b[6] += 1


BIN_MIN_N = 100                        # entschiedene Lern-Fälle je Zwanzigstel von q, damit es zählt


def _plus(a: list, b: list) -> list:
    return [x + y for x, y in zip(a, b)]


def _unten(b: list, z: float) -> float:
    n, sr, sr2 = b[0], b[1], b[2]
    m = sr / n
    sd = math.sqrt(max(0.0, sr2 / n - m * m)) * math.sqrt(n / (n - 1)) if n > 1 else 0.0
    return m - z * sd / math.sqrt(n)


def q_stern(bins: dict[int, list], z: float = Z) -> float | None:
    """Höchste Grenze L (Zwanzigstel), bis zu der JEDES belegte Zwanzigstel (≥ BIN_MIN_N) die Erwartung (untere Grenze mit z) ≥ Mindestgewinn hat:
    L = Untergrenze des ersten belegten Zwanzigstels, das sie verfehlt, sonst Obergrenze des höchsten belegten. None = nicht belegt: kein Zwanzigstel
    belegt, oder schon das unterste belegte verfehlt sie und liegt über der heutigen Schwelle (dann sagen die Daten nichts über q ≤ Schwelle – ohne
    diese Regel stünde dort q* = 0,95 aus einem einzigen Zwanzigstel 0,95–1,00, gemessen 08.12. bei cloth/leather/metal)."""
    belegt = [k for k in sorted(bins) if bins[k][0] >= BIN_MIN_N]
    if not belegt:
        return None
    for i, k in enumerate(belegt):
        if _unten(bins[k], z) < MINDESTGEWINN:
            if i == 0 and (k - 1) / 20 > SCHWELLE_HEUTE + 1e-9:
                return None
            return round((k - 1) / 20, 2)
    return round(belegt[-1] / 20, 2)


def zelle_werte(bins: dict[int, list]) -> dict:
    """Kennzahlen einer Zelle aus ihren Zwanzigsteln."""
    alles = [0, 0.0, 0.0, 0, 0]
    for b in bins.values():
        alles = _plus(alles, b)
    qs, qp = q_stern(bins), q_stern(bins, 0.0)
    unter = [0, 0.0, 0.0, 0, 0]
    for k, b in bins.items():
        if qs is not None and k / 20 <= qs + 1e-9:
            unter = _plus(unter, b)
    return {"n": alles[0], "verkauft": round(alles[4] / alles[0], 4) if alles[0] else None, "q_stern": qs, "q_punkt": qp,
            "marge": round(qp - qs, 2) if qs is not None and qp is not None else None,
            "treffer": round(unter[3] / unter[0], 4) if unter[0] else None, "n_kauf": unter[0],
            "rendite": {f"{(k - 1) / 20:.2f}-{k / 20:.2f}": [b[0], round(b[1] / b[0], 3)] for k, b in sorted(bins.items()) if b[0]}}


def lernen(lern: dict[tuple, list]) -> dict:
    """q* je Zelle (Warengruppe|Lage|Band); eine Zelle mit < ZELLE_MIN_N entschiedenen Lern-Fällen oder ohne belegtes Zwanzigstel nimmt die nächste
    Ebene (Lage×Band, dann Band, dann alle); ohne jede belegte Ebene bleibt die heutige Schwelle."""
    ebenen: dict[str, dict[str, dict[int, list]]] = {"alle": {}, "band": {}, "lage_band": {}, "zelle": {}}
    for ((kl, lg, bd), k), b in lern.items():
        for name, key in (("alle", "*"), ("band", bd), ("lage_band", f"{lg}|{bd}"), ("zelle", f"{kl}|{lg}|{bd}")):
            d = ebenen[name].setdefault(key, {})
            d[k] = _plus(d.get(k, [0, 0.0, 0.0, 0, 0]), b)
    werte = {}
    for name, d in ebenen.items():
        werte[name] = {}
        for key, bins in sorted(d.items()):
            w = zelle_werte(bins)
            if w["q_stern"] is not None and w["n"] >= (ZELLE_MIN_N if name != "alle" else 1):
                werte[name][key] = w
    return {"zellen": werte.pop("zelle"), "ebenen": werte}


def grenze(gelernt: dict, zelle: tuple, deckel: bool = True) -> float:
    """Kaufgrenze q der gelernten Regel für eine Zelle – nie über der heutigen (Zwischenregel Supervisor 00:23: nur senken).
    deckel=False nur für die Auskunft "was brächte Anheben" im Bericht."""
    z = quelle(gelernt, zelle)[1]
    if z is None:
        return SCHWELLE_HEUTE
    return min(SCHWELLE_HEUTE, z["q_stern"]) if deckel else z["q_stern"]


def quelle(gelernt: dict, zelle: tuple) -> tuple[str, dict | None]:
    kl, lg, bd = zelle
    for name, d, key in (("zelle", gelernt["zellen"], f"{kl}|{lg}|{bd}"), ("lage_band", gelernt["ebenen"]["lage_band"], f"{lg}|{bd}"),
                         ("band", gelernt["ebenen"]["band"], bd), ("alle", gelernt["ebenen"]["alle"], "*")):
        if key in d:
            return name, d[key]
    return "heute", None


def kennzahlen(pruef: dict, regel) -> dict:
    """regel(zelle) -> Grenze q; gekauft wird ein Prüf-Fall, wenn q ≤ Grenze (in Hundertsteln: Hundertstel ≤ floor(Grenze × 100))."""
    k = {"kaeufe": 0, "ja": 0, "plus": 0, "gold": 0, "gewinn": 0.0, "unbekannt": 0}
    for (zelle, h), b in pruef.items():
        if h < MIN_PCT * 100 or h > math.floor(regel(zelle) * 100 + 1e-9):
            continue
        k["kaeufe"] += b[6]
        k["ja"] += b[0]
        k["plus"] += b[3]
        k["gold"] += b[4]
        k["gewinn"] += b[5]
        k["unbekannt"] += b[2]
    k["anteil_ja"] = round(k["ja"] / k["kaeufe"], 4) if k["kaeufe"] else None
    k["anteil_plus"] = round(k["plus"] / k["kaeufe"], 4) if k["kaeufe"] else None
    k["je_gold"] = round(k["gewinn"] / k["gold"], 4) if k["gold"] else None
    k["gewinn"] = round(k["gewinn"])
    return k


def messen(pruef: dict, gelernt: dict) -> dict:
    heute = kennzahlen(pruef, lambda z: SCHWELLE_HEUTE)
    neu = kennzahlen(pruef, lambda z: grenze(gelernt, z))
    frei = kennzahlen(pruef, lambda z: grenze(gelernt, z, deckel=False))       # KANDIDAT ohne Deckel (Entscheid 01:04: nur Testumgebung, nie "betrieb")
    verpasst = {"ja": heute["ja"] - neu["ja"], "gewinn": heute["gewinn"] - neu["gewinn"], "kaeufe": heute["kaeufe"] - neu["kaeufe"]}
    gruppen = {}
    for art, idx in (("klasse", 0), ("lage", 1), ("band", 2)):
        for wert in sorted({z[idx] for z, _h in pruef}):
            teil_ = {k: v for k, v in pruef.items() if k[0][idx] == wert}
            gh = kennzahlen(teil_, lambda z: SCHWELLE_HEUTE)
            gn = kennzahlen(teil_, lambda z: grenze(gelernt, z))
            gf = kennzahlen(teil_, lambda z: grenze(gelernt, z, deckel=False))
            gruppen[f"{art}:{wert}"] = {"heute": {k: gh[k] for k in ("kaeufe", "anteil_ja", "je_gold", "gewinn")},
                                        "gelernt": {k: gn[k] for k in ("kaeufe", "anteil_ja", "je_gold", "gewinn")},
                                        "kandidat": {k: gf[k] for k in ("kaeufe", "anteil_ja", "je_gold", "gewinn")}}
    return {"heute": heute, "gelernt": neu, "verpasst": verpasst, "gruppen": gruppen, "ohne_deckel": frei}


def kandidat(gelernt: dict, m: dict) -> dict:
    """ENTSCHEID NUTZER 08.12. 01:04 ("damit der Wächter nicht ganz so streng ist … in der Testumgebung, im Spiel noch nicht"): q* je Zelle OHNE Deckel
    (darf über 0,50 liegen) mit Kennzahlen gegen heute auf der Prüfmenge und dem Ergebnis der Regel E. Nur Auskunft/Testumgebung – AHS bindet nichts an;
    "betrieb" bleibt ≤ 0,50 (nur senken), bis der Nutzer nach WAECHTER-ECHT1 und HAENDLERPREIS1 über das Spiel entscheidet."""
    frei = {"heute": m["heute"], "gelernt": m["ohne_deckel"],
            "gruppen": {g: {"heute": v["heute"], "gelernt": v["kandidat"]} for g, v in m["gruppen"].items()}}
    besser, grund = regel_e(frei)
    k = m["ohne_deckel"]
    return {"zellen": {z: v["q_stern"] for z, v in sorted(gelernt["zellen"].items())},
            "lage_band": {z: v["q_stern"] for z, v in sorted(gelernt["ebenen"]["lage_band"].items())},
            "band": {z: v["q_stern"] for z, v in sorted(gelernt["ebenen"]["band"].items())},
            "alle": gelernt["ebenen"]["alle"]["*"]["q_stern"] if "*" in gelernt["ebenen"]["alle"] else None,
            "kennzahlen": k, "heute": m["heute"], "besser_regel_e": besser, "grund": grund,
            "mehr": {"kaeufe": k["kaeufe"] - m["heute"]["kaeufe"], "ja": k["ja"] - m["heute"]["ja"], "gewinn": k["gewinn"] - m["heute"]["gewinn"]},
            "im_spiel": False}


def regel_e(m: dict) -> tuple[bool, str]:
    h, n = m["heute"], m["gelernt"]
    if not h["kaeufe"] or not n["kaeufe"]:
        return False, "zu wenig Käufe in der Prüfmenge"
    if n["anteil_ja"] < h["anteil_ja"] + E_BESSER:
        return False, f"Anteil 'ja' nicht ≥ {E_BESSER * 100:.1f} Punkte besser"
    if n["je_gold"] < h["je_gold"] + E_BESSER:
        return False, f"Gewinn je Gold nicht ≥ {E_BESSER * 100:.1f} Punkte besser"
    for g, v in m["gruppen"].items():
        if v["heute"]["kaeufe"] >= E_GRUPPE_N and (v["gelernt"]["je_gold"] is None
                                                    or v["gelernt"]["je_gold"] < v["heute"]["je_gold"] - E_GRUPPE_SCHLECHTER):
            return False, f"Gruppe {g} im Gewinn je Gold mehr als {E_GRUPPE_SCHLECHTER * 100:.1f} Punkte schlechter"
    return True, "besser in Anteil 'ja' und Gewinn je Gold, keine Gruppe schlechter"


def klassen_lesen(api, log) -> dict[int, str]:
    """{Item: Warengruppe} aus training/klassen.json (nur lesen; schreibt nur das Marktwert-Training)."""
    import klassen
    try:
        head = api.head(training.ZWEIG)
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == training.KLASSEN_DATEI), None) if head else None
        doc = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
    except (ValueError, AttributeError):
        doc = {}
    kl = {int(i): k for i, k in (doc.get("items") or {}).items() if k in klassen.KLASSEN} if isinstance(doc, dict) else {}
    log(f"Wächter-Training: Warengruppen für {len(kl)} Items (klassen.json des Marktwert-Trainings), übrige 'ohne'.")
    return kl


def zeile(m: dict) -> str:
    def k(x):
        return (f"{x['kaeufe']} Käufe, ja {x['anteil_ja'] * 100:.1f} %, Gewinn>0 {x['anteil_plus'] * 100:.1f} %, Gewinn je Gold "
                f"{x['je_gold'] * 100:.1f} %, Gewinn {x['gewinn']}c") if x["kaeufe"] else "keine Käufe"
    v = m["verpasst"]
    return (f"Wächter-Training Prüfmenge: heute ({SCHWELLE_HEUTE * 100:.0f} %) {k(m['heute'])}; gelernt {k(m['gelernt'])}; verpasste Schnäppchen "
            f"{v['ja']} Käufe 'ja' ({v['gewinn']}c Gewinn, {v['kaeufe']} Käufe weniger). Kandidat ohne Deckel (nur Testumgebung, nicht im Spiel): "
            f"{k(m['ohne_deckel'])}.")


def betrieb_aus(gelernt: dict) -> dict:
    """Grenzen für AHS (nur bei Übernahme): immer ≤ SCHWELLE_HEUTE – Zwischenregel "nur senken" gilt im Spiel weiter (Entscheid 01:04)."""
    def g(v):
        return min(SCHWELLE_HEUTE, v["q_stern"])
    return {"schwelle_heute": SCHWELLE_HEUTE, "zellen": {k: g(v) for k, v in gelernt["zellen"].items()},
            "lage_band": {k: g(v) for k, v in gelernt["ebenen"]["lage_band"].items()},
            "band": {k: g(v) for k, v in gelernt["ebenen"]["band"].items()},
            "alle": g(gelernt["ebenen"]["alle"]["*"]) if "*" in gelernt["ebenen"]["alle"] else SCHWELLE_HEUTE}


def rechnen(api, kl: dict[int, str], log=print, dep: float | None = None, pm: dict = PRUEFMENGE_W, up: dict | None = None) -> dict:
    """up = upload.lies(): {"haendler": {Item: Kupfer}, "echt": [(t_upload, Zeile)]} (None = ohne Händlerpreise, ohne Gegenprobe)."""
    sm = Sammler()
    haendler = (up or {}).get("haendler") or {}
    echt_je: dict[int, list] = {}
    for tu, z in (up or {}).get("echt") or []:
        if str(z.get("id", "")).isdigit():
            echt_je.setdefault(int(z["id"]), []).append((tu, z))
    hp_zahl = {"faelle_mit": 0, "faelle_ohne": 0}
    vergleich: dict[str, int] = {}

    def je_item(iid, r):
        hp = haendler.get(iid)
        kl_ = kl.get(iid, "ohne")
        ff = faelle_item(iid, r, kl_, dep, pm, hp)
        hp_zahl["faelle_mit" if hp is not None else "faelle_ohne"] += len(ff)
        for f in ff:
            sm.nimm(f)
        for wirk, stv in echt_vergleich(r, echt_je.pop(iid, []), TAGE_JE_KLASSE.get(kl_, TAGE_START), hp, dep):
            vergleich[f"{wirk}|{stv}"] = vergleich.get(f"{wirk}|{stv}", 0) + 1
    zahl = lies_reihen(api, je_item, log)
    for rest in echt_je.values():                                        # Käufe von Items ohne Preisgeschichte
        for wirk, stv in echt_vergleich([], rest, TAGE_START, None):
            vergleich[f"{wirk}|{stv}"] = vergleich.get(f"{wirk}|{stv}", 0) + 1
    gelernt = lernen(sm.lern)
    m = messen(sm.pruef, gelernt)
    ok, grund = regel_e(m)
    betrieb = betrieb_aus(gelernt) if ok else None
    echt = (up or {}).get("echt") or []
    return {"format": 1, "zahl": dict(sm.zahl, items=zahl["items"], bloecke=zahl["bloecke"]), "gelernt": gelernt, "messung": m,
            "uebernommen": ok, "grund": grund, "betrieb": betrieb, "kandidat": kandidat(gelernt, m),
            "einzahlung": {"art": "fest" if dep is not None else "haendlerpreis", "items_mit_haendlerpreis": len(haendler), **hp_zahl},
            "echt": {"kaeufe": len(echt), "vergleich": dict(sorted(vergleich.items()))}}


# TAKT (Nutzer 00:25–00:27, Supervisor c0fe7b46): ANLAUF stündlich – in jedem 4-Std.-Block 1× Marktwert (wie bisher) und 3× Wächter-Training; sobald das
# Wächter-Training "aufgeholt" hat, 1:1 alle 2 Std. im Wechsel. Den Takt wählt der Wächter (hist_waechter.py) nach "modus" in dieser Datei.
# AUFGEHOLT (Entscheid Nutzer 08.12. 01:04, Frage 8b: auch OHNE Übernahme): die letzten zwei Läufe hintereinander mit einer Änderung < AUFGEHOLT_PP bei
# Anteil "ja" UND Gewinn je Gold des KANDIDATEN (ohne Deckel – das ist, was jetzt gelernt wird; mit Deckel ist die gelernte Regel heute = die heutige und
# wäre immer "ruhig") auf der Prüfmenge gegen ihren Vorgänger. Bleibt danach gesetzt (kein Zurückschalten). erste_uebernahme wird nur noch berichtet.
AUFGEHOLT_PP = 0.01
VERLAUF_MAX = 10


def lies_alt(api) -> dict:
    """Vorige Ergebnis-Datei (nur ihr Takt-Teil wird weitergeführt); {} ohne oder unlesbar."""
    try:
        head = api.head(ZWEIG)
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == DATEI), None) if head else None
        d = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
    except (ValueError, AttributeError):
        d = {}
    return d if isinstance(d, dict) and d.get("format") == 1 else {}


def takt(alt: dict, erg: dict, jetzt: int) -> dict:
    """{modus, erste_uebernahme, aufgeholt, kennzahlen_verlauf, aenderung_pp} aus dem vorigen Stand und diesem Lauf."""
    g = erg["messung"]["ohne_deckel"]
    verlauf = [x for x in (alt.get("kennzahlen_verlauf") or []) if isinstance(x, dict)]
    verlauf = (verlauf + [{"gerechnet": jetzt, "anteil_ja": g.get("anteil_ja"), "je_gold": g.get("je_gold"), "uebernommen": erg["uebernommen"]}])[-VERLAUF_MAX:]
    erste = alt.get("erste_uebernahme") or (jetzt if erg["uebernommen"] else None)

    def diff(a, b):
        if None in (a.get("anteil_ja"), b.get("anteil_ja"), a.get("je_gold"), b.get("je_gold")):
            return None
        return round(max(abs(a["anteil_ja"] - b["anteil_ja"]), abs(a["je_gold"] - b["je_gold"])), 6)   # gerundet: genau 1 Punkt ist nicht < 1
    aend = [diff(verlauf[i], verlauf[i - 1]) for i in range(max(1, len(verlauf) - 2), len(verlauf))]
    ruhig = len(aend) == 2 and all(d is not None and d < AUFGEHOLT_PP for d in aend)
    aufgeholt = alt.get("aufgeholt") or (jetzt if ruhig else None)
    return {"modus": "wechsel" if aufgeholt else "anlauf", "erste_uebernahme": erste, "aufgeholt": aufgeholt, "kennzahlen_verlauf": verlauf,
            "aenderung_pp": [None if d is None else round(d * 100, 2) for d in aend]}


def takt_zeile(t: dict) -> str:
    a = ", ".join("–" if d is None else f"{d:.2f}".replace(".", ",") for d in t["aenderung_pp"]) or "–"
    if t["modus"] == "wechsel":
        return f"Wächter-Training Takt: 1:1 alle 2 Std. im Wechsel (aufgeholt); Änderung der letzten Läufe (Punkte): {a}."
    return (f"Wächter-Training Takt: Anlauf stündlich (3 Wächter : 1 Marktwert je 4 Std.) – aufgeholt, wenn zwei Läufe hintereinander "
            f"< {AUFGEHOLT_PP * 100:.0f} Punkt Änderung beim Kandidaten (zuletzt: {a}).")


def schreiben(api, doc: dict):
    commit = api.commit("Wächter-Training (ohne Vorgänger)", api.make_tree({DATEI: api.blob(json.dumps(doc, sort_keys=True, indent=1,
                                                                                                        ensure_ascii=False).encode("utf-8"))}))
    if api.head(ZWEIG):
        api.set_ref(ZWEIG, commit)
    elif not api.create_ref(ZWEIG, commit):
        api.set_ref(ZWEIG, commit)


def lauf(api, clock=time.time, log=print) -> str:
    t0 = clock()
    teile: dict[str, dict] = {}                                          # WT-ZEITEN (Supervisor 16:25 "messen, nicht raten"): Laufzeit + Speicher je Teil
    marke = [t0]

    def teil_fertig(name: str):
        jetzt = clock()
        teile[name] = {"s": round(jetzt - marke[0], 1), "mb": training.speicher_spitze_mb()}
        marke[0] = jetzt
    alt = lies_alt(api)
    kl = klassen_lesen(api, log)
    teil_fertig("vorlauf")
    sr = schiedsrichter.Sammlung()
    try:
        up = upload.lies(api, lambda x: log("Wächter-Training: " + x), je_text=sr.nimm)
    except MemoryError:
        raise
    except Exception as e:  # noqa: BLE001 – ohne Uploads: Rückfall-Einzahlung, keine Gegenprobe; das Training läuft weiter
        log(f"Wächter-Training: Uploads nicht lesbar ({type(e).__name__}) – Einzahlung ohne Händlerpreise.")
        up = None
    teil_fertig("uploads")
    erg = rechnen(api, kl, log, up=up)
    teil_fertig("reihen_und_lernen")
    try:                                                                 # AHL-ABSATZ-FILTER1 Weg 3: nur messen, nie ins Gehirn
        erg["absatz_schiedsrichter"] = schiedsrichter.bewerten(sr.faelle, sr.verh, schiedsrichter.stand_leser(api, log))
        log(schiedsrichter.zeile(erg["absatz_schiedsrichter"]))
    except MemoryError:
        raise
    except Exception as e:  # noqa: BLE001 – die Messung darf das Training nie aufhalten
        log(f"Absatz-Schiedsrichter: nicht gerechnet ({type(e).__name__}).")
    teil_fertig("schiedsrichter")
    erg.update(takt(alt, erg, int(clock())))
    erg.update({"gerechnet": int(clock()), "dauer_s": round(clock() - t0, 1), "speicher_mb": training.speicher_spitze_mb(),
                "parameter": {"mindestgewinn": MINDESTGEWINN, "gebuehr": GEBUEHR, "schwelle_heute": SCHWELLE_HEUTE, "tage": TAGE_START,
                              "tage_je_klasse": TAGE_JE_KLASSE, "einzahlung_je_w": EINZAHLUNG_JE_W, "einzahlung_24h": EINZAHLUNG_24H, "z": Z, "zelle_min_n": ZELLE_MIN_N},
                "pruefmenge": PRUEFMENGE_W, "teile": teile})
    z = erg["zahl"]
    log(f"Wächter-Training: {z['items']} Items, Fälle Lern {z['lern']} (+{z['lern_unbekannt']} unbekannt), Prüf {z['pruef']} "
        f"(+{z['pruef_unbekannt']} unbekannt).")
    log(zeile(erg["messung"]))
    log(f"Wächter-Training: {'ÜBERNOMMEN' if erg['uebernommen'] else 'nicht übernommen'} – {erg['grund']}.")
    kd = erg["kandidat"]
    log(f"Wächter-Training Kandidat (Testumgebung, nicht im Spiel): q* alle {kd['alle']}, Bänder "
        + ", ".join(f"{b} {q}" for b, q in kd["band"].items()) + f"; Regel E gegen heute {'bestanden' if kd['besser_regel_e'] else 'nicht bestanden'} "
        f"({kd['grund']}); {kd['mehr']['kaeufe']:+d} Käufe, {kd['mehr']['gewinn']:+d}c Gewinn.")
    log(takt_zeile(erg))
    ez = erg["einzahlung"]
    log(f"Wächter-Training Einzahlung: aus Händlerpreisen ({ez['items_mit_haendlerpreis']} Items) – Fälle mit {ez['faelle_mit']}, ohne {ez['faelle_ohne']} "
        f"(Rückfall {EINZAHLUNG_JE_W:.2f} × Wert).")
    v = erg["echt"]["vergleich"]
    log(f"Wächter-Training Gegenprobe echte Käufe (WAECHTER-ECHT1): {erg['echt']['kaeufe']} Käufe – "
        + (", ".join(f"{k.replace('|', ' / Stellvertreter ')}: {n}" for k, n in v.items()) or "keine") + ".")
    log(f"Wächter-Training Laufzeit {erg['dauer_s']:.0f} s, Speicher-Spitze {erg['speicher_mb']} MB, Grenze {training.SPEICHER_GRENZE_MB[0] or 'keine'}.")
    log("Wächter-Training Teile: " + ", ".join(f"{n} {v['s']:.1f} s / Spitze {v['mb']} MB" for n, v in teile.items())
        + " (Spitze = bisher höchster Speicher des Laufs).")
    schreiben(api, erg)
    return "uebernommen" if erg["uebernommen"] else "gerechnet"


def run(env=None, clock=time.time, log=print, grenze_setzen=True) -> str:
    env = os.environ if env is None else env
    repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
    if not repo or not token:
        log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
        return "fehler"
    if grenze_setzen:
        training.speicher_grenze(env, log)
    try:
        return lauf(daten.GitHubAPI(repo, token), clock=clock, log=log)
    except MemoryError:
        log(f"Wächter-Training ABGEBROCHEN: Speicher knapp (Grenze {training.SPEICHER_GRENZE_MB[0]} MB, Spitze {training.speicher_spitze_mb()} MB) – "
            "nichts gespeichert, der Wächter bleibt beim letzten Stand.")
        return "speicher"


if __name__ == "__main__":
    sys.exit(1 if run() in ("fehler", "speicher") else 0)
