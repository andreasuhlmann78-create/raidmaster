"""AHL-ABSATZ-FILTER1 Weg 3 – ABSATZ-SCHIEDSRICHTER (Entscheid Nutzer 08.12.2026 11:25, Supervisor 11:27; ARBEIT-1150 Punkt 3). NUR MESSEN: nichts hiervon fliesst
ins Gehirn, in die Parameterdatei oder in eine Empfehlung (Schutz: Prüfstein AHledger UND Prüfstein im Spiel müssen gleich gut bleiben – Regel E).

Wahrheit = echte Ergebnisse des Nutzers aus dem Upload (AHSentinelDB.saleObs.res, SaleOutcome.lua G10: je Brief "t;o;n;g;d;u" mit o = v verkauft / a abgelaufen /
b abgebrochen, n Stück, g Abstand zum günstigsten fremden Angebot beim Einstellen in %, d = Sekunden Einstellen -> Brief gelesen (nur verkauft), u Stückpreis).
Abgebrochene (b) zählen nicht (kein Ausgang des Marktes).
Vorhersage KURZ VOR DEM EINSTELLEN, zwei Quellen:
  * AHledger: Absatz/Tag (absatzx10 ÷ 10) des Verlauf-Stands ≤ 2 Std. vor dem Einstellen (Zweig "verlauf"),
  * eigen: AHS-eigene Messung (VS:MeasuredRate) = AHledger-Absatz ÷ Verhältnis aus AHSentinelDB.ahlAbsatzFilter.items ("JJJJMMTT:Verhältnis", Weg 1)
    vom Tag des Einstellens oder dem Tag davor; ohne Verhältnis kein eigener Wert (Fall zählt dann nur bei AHledger).
  P(verkauft in der Laufzeit L) = P(Poisson(Absatz × L/24) ≥ k), k = Stück vor uns + unsere Stück: vor uns 0, wenn wir am/unter dem günstigsten standen
  (g ≤ 0), sonst die Menge des Stands (obere Grenze – Verdacht, zu messen). L = Laufzeit der Seller-Einstellung des Items (Dauer-Stufe 1/2/3 = 2/8/24 Std.,
  A.DURATION_HOURS; ohne Einstellung 24).
Einstell-Zeit: verkauft = t − d (exakt: d zählt ab dem Einstellen); abgelaufen = t − L (Brief gelesen ≥ Ablauf – Verdacht: früher eingestellt als angenommen).
Kennzahlen je Quelle (nur Fälle, die BEIDE Quellen haben, und dazu AHledger allein über alle): Brier-Wert (kleiner = besser), Anteil richtig (p ≥ 0,5 -> "verkauft"),
mittleres p gegen echten Anteil. "Zeit bis Verkauf" ist mit diesen Daten NICHT messbar (d endet beim Lesen des Briefs, nicht beim Verkauf) – Messauftrag im Bericht.
Ohne Namen: Rechner/Konten nur gezählt; gleiche Brief-Zeile aus zwei Rechnern (gleiches Konto) zählt einmal.
"""
from __future__ import annotations

import math
import re

import klassen

DAUER_STUNDEN = {1: 2, 2: 8, 3: 24}                   # AHS A.DURATION_HOURS
STAND_VOR_MAX = 2 * 3600                              # Verlauf-Stand höchstens 2 Std. vor dem Einstellen
_RES = re.compile(r'\["res"\]\s*=\s*\{')
_SALEOBS = re.compile(r'\n\["saleObs"\]\s*=\s*\{')
_SELLER = re.compile(r'\n\["seller"\]\s*=\s*\{')
_ITEMS = re.compile(r'\["items"\]\s*=\s*\{')
_FILTER = re.compile(r'\n\["ahlAbsatzFilter"\]\s*=\s*\{')
_EINTRAG = re.compile(r'\[(\d{1,7})\]\s*=\s*\{')
_ZEILE = re.compile(r'"(\d+);([vab]);(\d+);(-?\d*);(\d*);(\d*)"')
_DAUER = re.compile(r'\["duration"\]\s*=\s*(\d)')
_FILTER_ITEM = re.compile(r'\[(\d{1,7})\]\s*=\s*"([\d:.,]*)"')


def _teil(text: str, start_re, innen_re):
    m = start_re.search(text)
    if not m:
        return None
    aussen = klassen._block(text, m.end())
    if aussen is None:
        return None
    mi = innen_re.search(aussen)
    return klassen._block(aussen, mi.end()) if mi else None


def _je_item(inhalt: str):
    """[(Item, Inhalt des Unterblocks)] einer Tabelle { [id] = { … }, … } (nur eine Ebene)."""
    pos = 0
    while True:
        m = _EINTRAG.search(inhalt, pos)
        if not m:
            return
        b = klassen._block(inhalt, m.end())
        if b is None:
            return
        yield int(m.group(1)), b
        pos = m.end() + len(b) + 1


def ergebnisse(text: str) -> list[tuple]:
    """[(Item, t, o, n, g|None, d|None, u|None)] aus saleObs.res."""
    res = _teil(text, _SALEOBS, _RES)
    out = []
    for iid, b in _je_item(res or ""):
        for t, o, n, g, d, u in _ZEILE.findall(b):
            out.append((iid, int(t), o, int(n), int(g) if g else None, int(d) if d else None, int(u) if u else None))
    return out


def dauern(text: str) -> dict[int, int]:
    """{Item: Laufzeit in Stunden} aus seller.items[..].duration."""
    items = _teil(text, _SELLER, _ITEMS)
    out = {}
    for iid, b in _je_item(items or ""):
        m = _DAUER.search(b)
        if m and int(m.group(1)) in DAUER_STUNDEN:
            out[iid] = DAUER_STUNDEN[int(m.group(1))]
    return out


def verhaeltnisse(text: str) -> dict[int, dict[int, float]]:
    """{Item: {JJJJMMTT: AHledger/eigen}} aus ahlAbsatzFilter.items."""
    items = _teil(text, _FILTER, _ITEMS)
    out: dict[int, dict[int, float]] = {}
    for iid, s in _FILTER_ITEM.findall(items or ""):
        for teil in s.split(","):
            if ":" in teil:
                tag, r = teil.split(":", 1)
                try:
                    out.setdefault(int(iid), {})[int(tag)] = float(r)
                except ValueError:
                    pass
    return out


def p_verkauft(absatz_tag: float, k: int, stunden: float) -> float:
    """P(Poisson(absatz_tag × stunden/24) ≥ k)."""
    m = max(0.0, absatz_tag) * stunden / 24
    if k <= 0:
        return 1.0
    summe, term = 0.0, math.exp(-m)
    for i in range(k):
        if i:
            term *= m / i
        summe += term
    return min(1.0, max(0.0, 1.0 - summe))


def _tag(t: int) -> int:
    import time
    g = time.gmtime(t)
    return g.tm_year * 10000 + g.tm_mon * 100 + g.tm_mday


class Sammlung:
    """Je Upload-Text nimm(text) (Text wird nicht behalten): Fälle [(Item, Einstellzeit, verkauft 0/1, Stück, g, L)] ohne Doppelte + Verhältnisse."""

    def __init__(self):
        self.gesehen: set = set()
        self.faelle: list[tuple] = []
        self.verh: dict[int, dict[int, float]] = {}

    def nimm(self, text: str):
        dauer = dauern(text)
        for iid, v in verhaeltnisse(text).items():
            self.verh.setdefault(iid, {}).update(v)
        for e in ergebnisse(text):
            if e in self.gesehen:
                continue
            self.gesehen.add(e)
            iid, t, o, n, g, d, _u = e
            if o == "b":
                continue
            L = dauer.get(iid, 24)
            if o == "v":
                if d is None:
                    continue
                self.faelle.append((iid, t - d, 1, n, g, L))
            else:
                self.faelle.append((iid, t - L * 3600, 0, n, g, L))


def faelle(uploads: list[str]) -> tuple[list[tuple], dict[int, dict[int, float]]]:
    s = Sammlung()
    for text in uploads:
        s.nimm(text)
    return s.faelle, s.verh


def stand_leser(api, log=print, cache_max: int = 60):
    """stand_fuer(t) über den Zweig "verlauf": neuester Stand ≤ t (Stundendateien verlauf/JJJJ-MM-TT/HHMM.csv.gz); liest nur, was gebraucht wird."""
    import bisect
    import calendar
    import time as _time
    import verlauf
    head = api.head("verlauf")
    files = {e.get("path"): e.get("sha") for e in (api.tree(head) if head else [])}
    staende = []
    for p in files:
        if p and p.startswith(verlauf.STUNDEN) and p.endswith(".csv.gz") and p.count("/") == 2:
            try:
                staende.append((calendar.timegm(_time.strptime(p[len(verlauf.STUNDEN):-7], "%Y-%m-%d/%H%M")), p))
            except ValueError:
                pass
    staende.sort()
    ts = [x[0] for x in staende]
    cache: dict[str, tuple] = {}

    def stand_fuer(t):
        i = bisect.bisect_right(ts, t) - 1
        if i < 0:
            return None
        p = staende[i][1]
        if p not in cache:
            if len(cache) >= cache_max:
                cache.pop(next(iter(cache)))
            try:
                cache[p] = verlauf.lies_stunde(api.blob_text(files[p]))
            except ValueError:
                cache[p] = None
        return cache[p]
    return stand_fuer


def bewerten(fs: list[tuple], verh: dict, stand_fuer) -> dict:
    """stand_fuer(t) -> (Stand, {Item: (minBuyout, median, menge, absatzx10)}) des neuesten Verlauf-Stands ≤ t (oder None).
    Ergebnis ohne Namen: Fälle, Kennzahlen je Quelle."""
    zeilen = []
    ohne_stand = ohne_absatz = 0
    for iid, t0, ja, n, g, L in fs:
        st = stand_fuer(t0)
        if not st or t0 - st[0] > STAND_VOR_MAX or iid not in st[1]:
            ohne_stand += 1
            continue
        mb, _med, menge, a10 = st[1][iid]
        if a10 is None:
            ohne_absatz += 1
            continue
        k = n + (0 if (g is not None and g <= 0) else int(menge or 0))
        p_ahl = p_verkauft(a10 / 10, k, L)
        r = (verh.get(iid) or {})
        rv = r.get(_tag(t0)) or r.get(_tag(t0 - 86400))
        p_eig = p_verkauft(a10 / 10 / rv, k, L) if rv and rv > 0 else None
        zeilen.append((ja, p_ahl, p_eig))

    def kz(paare):
        if not paare:
            return {"n": 0}
        n = len(paare)
        return {"n": n, "brier": round(sum((p - y) ** 2 for y, p in paare) / n, 4), "richtig": round(sum((p >= 0.5) == (y == 1) for y, p in paare) / n, 4),
                "p_mittel": round(sum(p for _y, p in paare) / n, 4), "echt": round(sum(y for y, _p in paare) / n, 4)}
    beide = [z for z in zeilen if z[2] is not None]
    return {"faelle": len(fs), "ohne_stand": ohne_stand, "ohne_absatz": ohne_absatz, "bewertet": len(zeilen),
            "ahledger_alle": kz([(y, pa) for y, pa, _pe in zeilen]),
            "ahledger": kz([(y, pa) for y, pa, _pe in beide]), "eigen": kz([(y, pe) for y, _pa, pe in beide])}


def zeile(e: dict) -> str:
    def k(x):
        return "–" if not x.get("n") else f"Brier {x['brier']:.3f}, richtig {x['richtig'] * 100:.0f} %".replace(".", ",", 1)
    return (f"Absatz-Schiedsrichter: {e['faelle']} Fälle ({e['bewertet']} mit Verlauf-Stand), beide Quellen {e['ahledger'].get('n', 0)}: AHledger {k(e['ahledger'])} / "
            f"eigen {k(e['eigen'])}; AHledger über alle {e['ahledger_alle'].get('n', 0)}: {k(e['ahledger_alle'])} – nur Messung, nicht im Gehirn.")
