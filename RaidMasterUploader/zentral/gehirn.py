"""GEHIRN-PLUS, Cloud-Teil Stufe 1 (Plan berichte/RaidMaster/2026-12-03-2030-plan-gehirn-plus.txt, Start Supervisor 04.12. 20:12, Entscheid
"sofort umsetzen"). Läuft im zentralen Job nach Verlauf und eigenen Scans. Kein Abruf bei AHledger.

Lernquellen (Auflage 20:12):
  * eigene Scans frei: AHSentinelDB.data[id].history ({p, q, t} je Beobachtung) aus ALLEN aktuell gelieferten eigenen Forever-Scans (stand.json,
    vereinigt je Item – GEHIRN-SPRUNG1: gleiche Lage -> gleiches Ergebnis, unabhängig davon, was eigen.py schon gelesen hat),
  * AHledger NUR die jeweils aktuelle Tabelle als Merkmal (med7, med30) – NIE aufeinanderfolgende Tabellen, NIE der Zweig "verlauf".

Stufe 1 = Startpreis (Prior) je Item:
  prior = w × eigen_med + (1 − w) × ahl,   w = n / (n + k)
    eigen_med = Median der letzten EIGEN_N eigenen Preise (history, ohne unbestätigte "u"), n = Zahl dieser Preise,
    ahl = AHledger med7 (Tabellenfeld 5), sonst med30 (Feld 6); unplausible Items (minBuyout ÷ med7 > 10 oder < 0,1) ohne AHledger-Anteil.
  k wird je Lauf aus K_WAHL gewählt – das k mit dem kleinsten Fehler im Prüfstein.
Prüfstein (Treffergüte, gleiche Fälle für alt und neu):
  Fall = Item mit ≥ MIN_HIST eigenen Preisen, dessen LETZTE eigene Beobachtung höchstens PRUEF_ABSTAND von der AHledger-Tabelle entfernt ist.
  Ziel = letzter eigener Preis; Vorhersage aus der history DAVOR:
    alt = Median der letzten EIGEN_N Preise davor (Verdacht: entspricht dem heutigen Gehirn – mit AHS abgleichen),
    neu = Prior mit derselben history davor + aktueller Tabelle.
  Fehler = |Vorhersage − Ziel| ÷ Ziel; Kennzahl Median (MdAPE) und Mittel (gekappt bei 100 %).
  "an" nur, wenn neu im Median UND im Mittel mindestens VERBESSERUNG besser ist und ≥ MIN_FAELLE Fälle – sonst "an = false" mit Grund (Plan 2 (3)).
Ausgabe (Zweig "verlauf", privat): auswertung/Param.lua (AHSentinelParamDB, Format 1, ≤ MAX_ITEMS Items, ≤ MAX_BYTES) und auswertung/gehirn.json
(Stand, Prüfstein, Merkmale des Laufs). Neu gerechnet nur, wenn sich Scan oder Tabellenstand geändert haben. Gruppen (Absatz, Tages-/Wochengang,
Elastizität) folgen in Stufe 2 – das Feld "gruppen" bleibt bis dahin leer. Uploader legt die Datei erst in Stufe 2 ins Spiel (mit AHS abgestimmt).
"""
from __future__ import annotations

import gzip
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import aktivitaet  # noqa: E402
import eigen  # noqa: E402
import fremd  # noqa: E402
import verlauf  # noqa: E402

PARAM = "auswertung/Param.lua"
META = "auswertung/gehirn.json"
EIGEN_N = 10
K_WAHL = (0.25, 0.5, 1, 2, 5, 10, 20)
MIN_HIST = 4
PRUEF_ABSTAND = 6 * 3600
MIN_FAELLE = 200
VERBESSERUNG = 0.02
MAX_ITEMS = 3000
MAX_BYTES = 150 * 1024
GUELTIG = 86400
NENNUNG = "Prices from AHledger (ahledger.com)"

_H = re.compile(rb'\n\[(\d+)\] = \{\n\["history"\] = \{\n((?:\{\n(?:\["[a-z]+"\] = [^\n]*\n)*\},?\n)*)\}')
_E = re.compile(rb'\{\n((?:\["[a-z]+"\] = [^\n]*\n)*)\}')
_KV = re.compile(rb'\["([a-z]+)"\] = ([^,\n]*)')


def lies_history(data: bytes) -> dict[int, list[tuple[int, int]]]:
    """{id: [(t, p), …] aufsteigend nach t} aus AHSentinelDB.data[id].history. Ohne unbestätigte Einträge (u = true/1) und ohne p ≤ 0."""
    data = data.replace(b"\r\n", b"\n")
    i = data.find(b'["data"] = {')
    if i < 0:
        return {}
    out: dict[int, list[tuple[int, int]]] = {}
    for m in _H.finditer(data, i):
        rows = []
        for e in _E.findall(m.group(2)):
            kv = dict(_KV.findall(e))
            if kv.get(b"u", b"").strip() in (b"true", b"1"):
                continue
            try:
                t, p = int(kv[b"t"]), int(kv[b"p"])
            except (KeyError, ValueError):
                continue
            if p > 0:
                rows.append((t, p))
        if rows:
            out[int(m.group(1))] = sorted(rows)
    return out


def _median(v: list[int]) -> float:
    s = sorted(v)
    n = len(s)
    return float(s[n // 2]) if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def ahl_wert(t: tuple | None, unpl: set, iid: int) -> int | None:
    """AHledger-Merkmal aus der AKTUELLEN Tabelle (Positionen: t[3] = med7, t[4] = med30); unplausibel -> None."""
    if not t or iid in unpl:
        return None
    for v in (t[3], t[4]):
        if v and v > 0:
            return int(v)
    return None


def prior(preise: list[int], ahl: int | None, k: float) -> tuple[float | None, float]:
    """(Prior, w) aus den eigenen Preisen (alt -> neu) und dem AHledger-Merkmal."""
    eig = preise[-EIGEN_N:]
    if not eig and ahl is None:
        return None, 0.0
    if not eig:
        return float(ahl), 0.0
    em = _median(eig)
    if ahl is None:
        return em, 1.0
    n = len(eig)
    w = n / (n + k)
    return w * em + (1 - w) * ahl, w


def pruefstein(hist: dict, table: dict, stand: int, unpl: set) -> dict:
    """Fälle (gleich für alt/neu und jedes k) und Fehler je k; Auswahl des besten k."""
    faelle = []
    for iid, rows in hist.items():
        if len(rows) < MIN_HIST or abs(rows[-1][0] - stand) > PRUEF_ABSTAND:
            continue
        ahl = ahl_wert(table.get(iid), unpl, iid)
        if ahl is None:
            continue
        faelle.append((iid, [p for _t, p in rows[:-1]], rows[-1][1], ahl))
    if not faelle:
        return {"faelle": 0}

    def fehler(vor):
        e = [min(1.0, abs(v - z) / z) for v, z in vor]
        return round(_median(e), 4), round(sum(e) / len(e), 4)

    alt = fehler([(_median(vorher[-EIGEN_N:]), z) for _i, vorher, z, _a in faelle])
    je_k = {}
    for k in K_WAHL:
        je_k[k] = fehler([(prior(vorher, a, k)[0], z) for _i, vorher, z, a in faelle])
    best = min(K_WAHL, key=lambda k: (je_k[k][1], je_k[k][0], k))
    return {"faelle": len(faelle), "alt_median": alt[0], "alt_mittel": alt[1], "k": best, "neu_median": je_k[best][0],
            "neu_mittel": je_k[best][1], "je_k": {str(k): list(v) for k, v in je_k.items()}}


def entscheid(p: dict) -> tuple[bool, str]:
    if p.get("faelle", 0) < MIN_FAELLE:
        return False, f"zu wenige Fälle ({p.get('faelle', 0)} < {MIN_FAELLE}) – Scan und Tabelle ≤ {PRUEF_ABSTAND // 3600} Std. auseinander nötig"
    besser_med = p["neu_median"] <= p["alt_median"] * (1 - VERBESSERUNG)
    besser_mit = p["neu_mittel"] <= p["alt_mittel"] * (1 - VERBESSERUNG)
    if besser_med and besser_mit:
        return True, "neu messbar besser"
    return False, f"neu nicht messbar besser (Median {p['neu_median']} gegen {p['alt_median']}, Mittel {p['neu_mittel']} gegen {p['alt_mittel']})"


def param_lua(stand: int, items: dict, an: bool, grund: str, p: dict) -> str:
    def num(x):
        return "nil" if x is None else (str(int(round(x))) if isinstance(x, (int, float)) and float(x).is_integer() else f"{x:.4g}")
    zeilen = ["-- Erzeugt von RaidMasterUploader/zentral/gehirn.py (GEHIRN-PLUS Stufe 1). Nicht von Hand ändern.",
              "AHSentinelParamDB = {", "\tformat = 1,", f"\tstand = {int(stand)},", f"\tgueltig_bis = {int(stand) + GUELTIG},",
              '\tquelle = "Cloud-Auswertung (eigene Scans + aktuelle AHledger-Tabelle)",', f'\tmarkt = "{fremd.MARKT}",',
              f'\tnennung = "{NENNUNG}",',
              '\tfelder = { "prior", "w", "n", "status" },',
              '\t-- items[id] = { prior (Kupfer), w (Anteil eigener Preise), n (Zahl eigener Preise), status: "e" nur eigene, "m" gemischt, "a" nur AHledger = unsicher }',
              f"\tan = {'true' if an else 'false'},", f'\tgrund = "{grund}",', f"\tk = {num(p.get('k'))},",
              f"\tpruefung = {{ faelle = {int(p.get('faelle', 0))}, preis_mdape_alt = {num(p.get('alt_median'))}, "
              f"preis_mdape_neu = {num(p.get('neu_median'))}, preis_mape_alt = {num(p.get('alt_mittel'))}, preis_mape_neu = {num(p.get('neu_mittel'))} }},",
              "\tgruppen = {},", "\titems = {"]
    for iid in sorted(items):
        pr, w, n = items[iid]
        status = "e" if w >= 1 else ("a" if n == 0 else "m")
        zeilen.append(f'\t\t[{iid}] = {{ {int(round(pr))}, {w:.2f}, {n}, "{status}" }},')     # GEHIRN-SPRUNG1: kompakt, 3'000 passen in 150 KB
    zeilen += ["\t},", "}", ""]
    return "\n".join(zeilen)


MAX_SCANS = 8                       # höchstens so viele aktuelle eigene Scans je Lauf lesen (je ~3–7 MB gz)


def aktuelle_scans(api, mfiles: dict) -> list[str]:
    """GEHIRN-SPRUNG1: ALLE aktuell gelieferten eigenen Forever-Scans laut stand.json (je Rechner/Konto die zuletzt gelieferte Datei) –
    unabhängig davon, was eigen.py schon gelesen hat. Sortierte Prüfwerte (gleiche Lage = gleiche Liste). Fehlt stand.json: alle Forever-Scans
    im Baum. Höchstens MAX_SCANS (die zuletzt gelieferten)."""
    kand: dict[str, int] = {}
    if mfiles.get("stand.json"):
        try:
            doc = json.loads(api.blob_text(mfiles["stand.json"]).decode("utf-8"))
        except ValueError:
            doc = {}
        for v in doc.values():
            if not isinstance(v, dict):
                continue
            for rel, x in (v.get("dateien") or {}).items():
                teile = rel.split("/")
                if len(teile) == 3 and teile[0] == "forever" and teile[2] == "AHSentinel.lua.gz" and isinstance(x, dict) and x.get("sha"):
                    kand[x["sha"]] = max(kand.get(x["sha"], 0), int(v.get("zeit") or 0))
    vorhanden = {sha for p, sha in mfiles.items() if eigen.ist_scan(p or "")}
    kand = {s: z for s, z in kand.items() if s in vorhanden} or {s: 0 for s in vorhanden}
    return sorted(sorted(kand, key=lambda s: (-kand[s], s))[:MAX_SCANS])


def zusammen(hists: list[dict]) -> dict[int, list[tuple[int, int]]]:
    """Histories mehrerer Scans (Rechner/Konten, gleicher Markt) vereinigen: je Item alle (t, p) einmal, sortiert. Reihenfolge egal."""
    out: dict[int, set] = {}
    for h in hists:
        for iid, rows in h.items():
            out.setdefault(iid, set()).update(rows)
    return {iid: sorted(v) for iid, v in out.items()}


class Gehirn:
    def __init__(self, api, log=print, clock=time.time):
        self.api, self.log, self.clock = api, log, clock

    def lauf(self) -> str:
        """Rückgabe: nichts / kein_scan / keine_tabelle / gerechnet."""
        vhead = self.api.head(verlauf.BRANCH)
        main = self.api.head("main")
        if not vhead or not main:
            return "nichts"
        vfiles = {e.get("path"): e.get("sha") for e in self.api.tree(vhead)}
        mfiles = {e.get("path"): e.get("sha") for e in self.api.tree(main)}
        scan_shas = aktuelle_scans(self.api, mfiles)
        if not scan_shas:
            return "kein_scan"
        meta_t, tsha = fremd.Shared(self.api, "gehirn").read()
        if not tsha:
            return "keine_tabelle"
        stand, table = fremd.parse_table(self.api.blob_text(tsha), self.clock())
        alt = json.loads(self.api.blob_text(vfiles[META]).decode("utf-8")) if vfiles.get(META) else {}
        if alt.get("scan_shas") == scan_shas and alt.get("tabelle_stand") == stand:
            return "nichts"                                                   # gleiche Lage -> nichts neu (GEHIRN-SPRUNG1)
        hist = zusammen([lies_history(gzip.decompress(self.api.blob_text(sha))) for sha in scan_shas])
        unpl = set(aktivitaet.unplausibel(table))
        p = pruefstein(hist, table, stand, unpl)
        an, grund = entscheid(p)
        k = p.get("k") or K_WAHL[len(K_WAHL) // 2]
        wichtig = sorted(set(hist) | set(table), key=lambda i: (-((table.get(i) or (0,) * 8)[0] or 0) * ((table.get(i) or (0,) * 8)[7] or 0),
                                                              -len(hist.get(i, ())), i))
        items = {}
        for iid in wichtig:
            pr, w = prior([q for _t, q in hist.get(iid, [])], ahl_wert(table.get(iid), unpl, iid), k)
            if pr is not None and pr > 0:
                items[iid] = (pr, w, min(len(hist.get(iid, [])), EIGEN_N))
            if len(items) >= MAX_ITEMS:
                break
        text = param_lua(stand, items, an, grund, p)
        while len(text.encode("utf-8")) > MAX_BYTES and items:                 # Grenze hart: unwichtigste zuerst weg
            for iid in list(items)[-max(1, len(items) // 20):]:
                items.pop(iid)
            text = param_lua(stand, items, an, grund, p)
        meta = {"format": 1, "scan_shas": scan_shas, "scans": len(scan_shas), "history_neueste": max((r[-1][0] for r in hist.values()), default=0),
                "tabelle_stand": stand, "gerechnet": int(self.clock()),
                "items": len(items), "bytes": len(text.encode("utf-8")), "an": an, "grund": grund, "pruefung": p,
                "lernquellen": "eigene Scans (history) + AHledger aktuelle Tabelle (med7/med30); kein Verlauf"}
        entries = dict(vfiles)
        entries[PARAM] = self.api.blob(text.encode("utf-8"))
        entries[META] = self.api.blob(json.dumps(meta, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        base = self.api.tree_of.get(vhead)
        tree = self.api.make_tree(entries, base=base, old=vfiles if base else None)
        self.api.set_ref(verlauf.BRANCH, self.api.commit("Gehirn: Parameter (ohne Vorgänger)", tree))
        self.log(f"Gehirn: Parameter für {len(items)} Items ({meta['bytes']} Byte), k {k}; Prüfstein {p.get('faelle', 0)} Fälle, "
                 f"MdAPE alt {p.get('alt_median')} / neu {p.get('neu_median')}; an = {'ja' if an else 'nein'} ({grund}).")
        return "gerechnet"
