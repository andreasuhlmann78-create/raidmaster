"""UP-AUSWERTUNG1 Teil 2: eigene Scans gegen AHledger (Plan 2030-plan-auswertung1-v2, Abschnitt 3 b1 + e, gleiche Grösse "billigstes Angebot").
Läuft im zentralen Job NACH dem Sichern des Verlaufs. Kein Abruf bei AHledger – liest nur das private Daten-Repo:
  * main: aktuell/<Rechner>/forever/<Konto>/AHSentinel.lua.gz (eigene Scans, AHSentinelDB.markets["Alle|Horde"].own über fremd.read_own_scan),
  * Zweig "verlauf": Stundendateien, index.json, auswertung/unplausibel.json.
Schreibt "auswertung/eigen.json" in den Zweig "verlauf" (ein Commit ohne Vorgänger, nur Unterschiede an GitHub).

Regeln:
  * Je Lauf höchstens MAX_JE_LAUF neue Scan-Dateien (Prüfwert noch nicht gesehen) – begrenzt Lesemenge und Minuten (eine Datei ~3–7 MB gz).
    Gleiche Scan-Zeit aus mehreren Dateien (Konten/Rechner) zählt einmal.
  * Vergleich nur mit einem Verlauf-Stand, der höchstens ABSTAND_MAX vom Scan entfernt ist (Plan: Abstand ≤ 2 Std.); sonst Zeile mit Grund.
    Unvollständige Stände (index.json "unvollstaendig", < 95 % der Items des Vorgängers – AKT-3) werden NIE genommen (Supervisor 04.12. 19:10).
  * b1 je Item = eigener price ÷ AHledger minBuyout (Stundendatei Feld minBuyout = Tabellenfeld 3). Ausgelassen: unbestätigte eigene Preise (u),
    unplausible Items des Stands (minBuyout ÷ med7 > 10 oder < 0,1; fehlt die Liste für den Stand -> Kennzeichen plausibel_geprueft = false).
  * Ausgabe nur Zahlen und Item-IDs: Median-Verhältnis (nächster Rang), Anteil innerhalb ±10 %/±25 %, Anteil Faktor > 2 (r > 2 oder r < 0,5),
    dasselbe für die Top-300 nach Umsatz (median × absatz/Tag), Median Mengenverhältnis (eigen ÷ AHledger), 10 grösste Abweichungen.
    NIE Rechner- oder Kontonamen (Scan nur über seine Zeit gekennzeichnet).
"""
from __future__ import annotations

import gzip
import json
import os
import re
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import aktivitaet  # noqa: E402
import fremd  # noqa: E402
import verlauf  # noqa: E402

DATEI = "auswertung/eigen.json"
MAX_JE_LAUF = 2
ABSTAND_MAX = 7200
TOP = 300
ZEILEN_MAX = 500


TEILSCAN_GRENZE = 0.01      # VOLLSCAN-ZU1 (Supervisor 12.12.2026 08:08): gelesen − gültig > 1 % von gelesen = Teil-Scan (AH während des Einlesens zu)
_E = re.compile(rb'\{\n((?:\["[a-z]+"\] = [^\n]*\n)*)\}')
_KV = re.compile(rb'\["([a-z]+)"\] = ([^,\n]*)')
_M1D = re.compile(rb'\["m1d"\] = \{\n((?:"[^"\n]*",?\n)*)\}')


def _block(data: bytes, start: int) -> bytes:
    """Text des Lua-Blocks, dessen "{" bei start steht (Klammern gezählt, Texte in "…" übersprungen)."""
    tiefe, i, n = 0, start, len(data)
    while i < n:
        c = data[i]
        if c == 34:                                                           # "
            i += 1
            while i < n and data[i] != 34:
                i += 2 if data[i] == 92 else 1
        elif c == 123:
            tiefe += 1
        elif c == 125:
            tiefe -= 1
            if tiefe == 0:
                return data[start:i + 1]
        i += 1
    return b""


def teilscans(data: bytes) -> tuple[set[int], int]:
    """VOLLSCAN-ZU1: Zeiten der Vollscans, die AHSentinel als Teil-Scan gespeichert hat (AH während des Einlesens geschlossen).
    Erkennung: fullScan.m1d-Zeile "gelesen;gültig;…" mit gelesen − gültig > TEILSCAN_GRENZE · gelesen. Zuordnung zur Scan-Zeit über scanLog
    (Eintrag mit replicate und entries = gültig, eindeutig). Rückgabe (Zeiten, nicht zuordenbare Teil-Scans). Ohne m1d/scanLog: (leer, 0)."""
    data = data.replace(b"\r\n", b"\n")
    m = _M1D.search(data)
    if not m:
        return set(), 0
    teil = []
    for z in re.findall(rb'"([^"\n]*)"', m.group(1)):
        f = z.split(b";")
        try:
            gelesen, gueltig = int(f[0]), int(f[1])
        except (IndexError, ValueError):
            continue
        if gelesen > 0 and gelesen - gueltig > TEILSCAN_GRENZE * gelesen:
            teil.append(gueltig)
    if not teil:
        return set(), 0
    je_gueltig: dict[int, list[int]] = {}
    i = data.find(b'["scanLog"] = {')
    if i >= 0:
        for e in _E.findall(_block(data, data.index(b"{", i))):
            kv = dict(_KV.findall(e))
            try:
                if kv.get(b"replicate", b"").strip() == b"true":
                    je_gueltig.setdefault(int(kv[b"entries"]), []).append(int(kv[b"t"]))
            except (KeyError, ValueError):
                continue
    zeiten, offen = set(), 0
    for g in teil:
        ts = je_gueltig.get(g) or []
        if len(ts) == 1:
            zeiten.add(ts[0])
        else:
            offen += 1
    return zeiten, offen


def ist_scan(path: str) -> bool:
    p = path.split("/")
    return len(p) == 5 and p[0] == "aktuell" and p[2] == "forever" and p[4] == "AHSentinel.lua.gz"


def _kennzahlen(paare: list[tuple[int, float]]) -> dict:
    if not paare:
        return {"n": 0}
    r = sorted(x for _i, x in paare)
    n = len(r)
    return {"n": n, "median_verh": round(fremd._quantile(r, 0.5), 3),
            "anteil_10": round(sum(1 for x in r if abs(x - 1) <= 0.10) / n, 4),
            "anteil_25": round(sum(1 for x in r if abs(x - 1) <= 0.25) / n, 4),
            "anteil_faktor2": round(sum(1 for x in r if x > 2 or x < 0.5) / n, 4)}


def b1(scan_t: int, own: tuple, stand: int, rows: dict, unpl: set | None) -> dict:
    """own wie fremd.read_own_scan: (t, price, qty, unbestätigt); rows wie verlauf.lies_stunde: {id: (minBuyout, median, menge, absatzx10)}."""
    _t, price, qty, unconf = own
    z = {"scan": int(scan_t), "stand": int(stand), "abstand_min": round((stand - scan_t) / 60), "scan_items": len(price),
         "plausibel_geprueft": unpl is not None}
    paare, umsatz, menge = [], {}, []
    aus_u = aus_p = 0
    for iid, (mb, med, m, ax) in rows.items():
        p = price.get(iid)
        if not mb or mb <= 0 or not p or p <= 0:
            continue
        if iid in unconf:
            aus_u += 1
            continue
        if unpl is not None and iid in unpl:
            aus_p += 1
            continue
        paare.append((iid, p / mb))
        umsatz[iid] = (med or 0) * (ax or 0) / 10
        q = qty.get(iid)
        if q and m:
            menge.append(q / m)
    z.update({"gemeinsam": len(paare), "ausgelassen_u": aus_u, "ausgelassen_unplausibel": aus_p, "alle": _kennzahlen(paare)})
    top = set(sorted(umsatz, key=lambda i: (-umsatz[i], i))[:TOP])
    z["top300"] = _kennzahlen([x for x in paare if x[0] in top])
    z["mengen_verh_median"] = round(fremd._quantile(sorted(menge), 0.5), 3) if menge else None
    gross = sorted(paare, key=lambda x: (-abs(x[1] - 1), x[0]))[:10]
    z["groesste"] = [[iid, round(r, 3)] for iid, r in gross]
    return z


class Eigen:
    def __init__(self, api, log=print, tmpdir: str | None = None):
        self.api, self.log, self.tmpdir = api, log, tmpdir
        self._teil: set = set()

    def lauf(self) -> str:
        """Rückgabe: nichts (keine neuen Scans) / kein_verlauf / gerechnet."""
        main = self.api.head("main")
        vhead = self.api.head(verlauf.BRANCH)
        if not main or not vhead:
            return "kein_verlauf" if main else "nichts"
        scans = {e.get("path"): e.get("sha") for e in self.api.tree(main) if ist_scan(e.get("path") or "")}
        vfiles = {e.get("path"): e.get("sha") for e in self.api.tree(vhead)}
        doc = {"format": 1, "gesehen": {}, "zeilen": []}
        if vfiles.get(DATEI):
            try:
                doc = json.loads(self.api.blob_text(vfiles[DATEI]).decode("utf-8"))
            except ValueError:
                self.log("Eigene Scans: eigen.json unlesbar – neu begonnen.")
        aktuell = set(scans.values())
        doc["gesehen"] = {s: t for s, t in doc.get("gesehen", {}).items() if s in aktuell}   # nur Prüfwerte, die es noch gibt
        neu = sorted(aktuell - set(doc["gesehen"]))
        if not neu:
            return "nichts"
        idx = json.loads(self.api.blob_text(vfiles[verlauf.INDEX]).decode("utf-8")) if vfiles.get(verlauf.INDEX) else {}
        unvollstaendig = {int(x) for x in idx.get("unvollstaendig") or []}           # AKT-3 (Abnahme 19:10): nie gegen Teil-Stände vergleichen
        staende = sorted({int(x[0]) for x in idx.get("staende") or []} - unvollstaendig)
        unpl_doc = {}
        if vfiles.get(aktivitaet.UNPLAUSIBEL):
            unpl_doc = json.loads(self.api.blob_text(vfiles[aktivitaet.UNPLAUSIBEL]).decode("utf-8")).get("staende", {})
        bekannt = {int(z["scan"]) for z in doc.get("zeilen", [])}
        neue_zeilen = 0
        for sha in neu[:MAX_JE_LAUF]:
            own = self._lesen(sha)
            doc["gesehen"][sha] = int(own[0]) if own else 0
            if not own or int(own[0]) in bekannt:
                continue
            t = int(own[0])
            bekannt.add(t)
            if t in self._teil:                                               # VOLLSCAN-ZU1: Teil-Scan nie gegen AHledger vergleichen
                doc["zeilen"].append({"scan": t, "stand": None, "grund": "Teil-Scan (VOLLSCAN-ZU1)"})
                neue_zeilen += 1
                continue
            nah = [s for s in staende if abs(s - t) <= ABSTAND_MAX and vfiles.get(verlauf.pfad(s))]
            if not nah:
                doc["zeilen"].append({"scan": t, "stand": None, "grund": "kein Verlauf-Stand ≤ 2 Std."})
                neue_zeilen += 1
                continue
            s = min(nah, key=lambda x: (abs(x - t), x))
            _st, rows = verlauf.lies_stunde(self.api.blob_text(vfiles[verlauf.pfad(s)]))
            unpl = set(unpl_doc[str(s)]) if str(s) in unpl_doc else None
            z = b1(t, own, s, rows, unpl)
            doc["zeilen"].append(z)
            neue_zeilen += 1
            a = z["alle"]
            self.log(f"Eigene Scans: Scan {time.strftime('%d.%m. %H:%M', time.gmtime(t))} UTC gegen Stand {z['abstand_min']:+d} Min.: "
                     f"gemeinsam {z['gemeinsam']}, Median eigen÷AHledger {a.get('median_verh')}, ±10 % {a.get('anteil_10')}, "
                     f"Faktor > 2 {a.get('anteil_faktor2')}, unplausibel ausgelassen {z['ausgelassen_unplausibel']}")
        doc["zeilen"] = sorted(doc["zeilen"], key=lambda z: z["scan"])[-ZEILEN_MAX:]
        rest = len(neu) - min(len(neu), MAX_JE_LAUF)
        self.log(f"Eigene Scans: {min(len(neu), MAX_JE_LAUF)} Datei(en) gelesen, {neue_zeilen} neue Zeile(n), noch {rest} ungelesen.")
        self._schreiben(vhead, vfiles, doc)
        return "gerechnet"

    def _lesen(self, sha: str):
        data = gzip.decompress(self.api.blob_text(sha))
        self._teil = teilscans(data)[0]
        fd, path = tempfile.mkstemp(suffix=".lua", dir=self.tmpdir)
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(data)
            return fremd.read_own_scan(path)
        finally:
            os.remove(path)

    def _schreiben(self, vhead: str, vfiles: dict, doc: dict):
        entries = dict(vfiles)
        entries[DATEI] = self.api.blob(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        base = self.api.tree_of.get(vhead)
        tree = self.api.make_tree(entries, base=base, old=vfiles if base else None)
        commit = self.api.commit("Auswertung: eigene Scans (ohne Vorgänger)", tree)
        self.api.set_ref(verlauf.BRANCH, commit)
