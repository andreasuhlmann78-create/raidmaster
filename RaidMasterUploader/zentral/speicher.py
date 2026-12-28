"""CGROUP-GRENZE1 (Supervisor 28.12.2026, aus RUNNER-ABBRUCH1): Speichergrenze der EIGENEN Steuergruppe (cgroup) und Budget für die Adressraum-Grenze.

Bisher las zentral.cgroup_grenze_mb() nur die Wurzel /sys/fs/cgroup/memory.max – unter cgroup v2 gibt es dort keine Datei, die Grenze des Dienstes
(z. B. MemoryMax=1200M des Runners) steht in der Steuergruppe des Prozesses. Folge: "keine Grenze", Budget aus dem freien Speicher (1470/1555 MB)
-> der Kernel beendet den Ablauf (Killed, 137) statt eines sauberen MemoryError.

cgroup_grenze_mb(): eigene Steuergruppe aus /proc/self/cgroup, dann die Grenze dieser Gruppe und ALLER Eltern bis zur Wurzel; die kleinste gilt.
  v2: Zeile "0::<pfad>" -> <wurzel><pfad>/memory.max, "max" = keine Grenze auf dieser Ebene.
  v1: Zeile "<n>:...memory...:<pfad>" -> <wurzel>/memory<pfad>/memory.limit_in_bytes (≥ 2^60 = keine Grenze).
  Fehlt /proc/self/cgroup: wie bisher die Wurzel-Dateien. Fehlende/kaputte Dateien = keine Grenze auf dieser Ebene.
budget_kb(): min(Anteil × frei, Grenze − RSS − Reserve) – bei Grenze; sonst Anteil × frei. Nie unter 0.
"""
from __future__ import annotations

import os

WURZEL = "/sys/fs/cgroup"
PROC = "/proc/self/cgroup"
RESERVE_MB = 128          # Reserve unter der Grenze der Steuergruppe (Python-Laufzeit, Puffer, andere Prozesse der Gruppe)
UNBEGRENZT = 1 << 60


def kb(datei: str, feld: str) -> int | None:
    try:
        with open(datei, encoding="ascii") as f:
            for zeile in f:
                if zeile.startswith(feld + ":"):
                    return int(zeile.split()[1])
    except (OSError, ValueError, IndexError):
        return None
    return None


def _wert(datei: str) -> int | None:
    """Grenze in Byte aus einer cgroup-Datei; None = keine Grenze, fehlt oder unlesbar."""
    try:
        with open(datei, encoding="ascii") as f:
            w = f.read().strip()
    except OSError:
        return None
    if w.isdigit() and int(w) < UNBEGRENZT:
        return int(w)
    return None


def _ebenen(basis: str, pfad: str) -> list[str]:
    """basis + pfad und alle Eltern bis basis (einschliesslich)."""
    teile = [t for t in pfad.strip("/").split("/") if t and t not in (".", "..")]
    return [os.path.join(basis, *teile[:k]) for k in range(len(teile), -1, -1)]


def eigene_gruppe(proc: str = PROC) -> dict:
    """{"v2": pfad|None, "v1": pfad|None} aus /proc/self/cgroup; {} wenn unlesbar."""
    try:
        with open(proc, encoding="utf-8") as f:
            zeilen = f.read().splitlines()
    except OSError:
        return {}
    out = {"v2": None, "v1": None}
    for z in zeilen:
        teile = z.split(":", 2)
        if len(teile) != 3:
            continue
        nr, ctrl, pfad = teile
        if nr == "0" and ctrl == "":
            out["v2"] = pfad or "/"
        elif "memory" in ctrl.split(","):
            out["v1"] = pfad or "/"
    return out


def grenze(wurzel: str = WURZEL, proc: str = PROC) -> tuple[int | None, str]:
    """(Grenze in Byte oder None, Quelle für das Protokoll)."""
    g = eigene_gruppe(proc)
    kand: list[tuple[int, str]] = []
    if g:
        if g.get("v1") is not None:
            for d in _ebenen(os.path.join(wurzel, "memory"), g["v1"]):
                w = _wert(os.path.join(d, "memory.limit_in_bytes"))
                if w is not None:
                    kand.append((w, "v1"))
        if g.get("v2") is not None:
            for d in _ebenen(wurzel, g["v2"]):
                w = _wert(os.path.join(d, "memory.max"))
                if w is not None:
                    kand.append((w, "v2"))
    else:                                                                       # wie bis 28.12.: nur die Wurzel-Dateien
        for datei, art in ((os.path.join(wurzel, "memory.max"), "v2"), (os.path.join(wurzel, "memory", "memory.limit_in_bytes"), "v1")):
            w = _wert(datei)
            if w is not None:
                kand.append((w, art))
    if not kand:
        return None, "keine"
    w, art = min(kand)
    return w, art


def cgroup_grenze_mb(wurzel: str = WURZEL, proc: str = PROC) -> int | None:
    w, _q = grenze(wurzel, proc)
    return None if w is None else w // 2**20


def budget_kb(frei_kb: int, rss_kb: int, grenze_mb: int | None, anteil: float, reserve_mb: int = RESERVE_MB) -> int:
    b = int(frei_kb * anteil)
    if grenze_mb is not None:
        b = min(b, grenze_mb * 1024 - rss_kb - reserve_mb * 1024)
    return max(0, b)
