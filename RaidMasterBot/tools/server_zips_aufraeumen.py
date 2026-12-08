"""Alte Addon-ZIPs auf dem BOT-SERVER (Bericht 2026-12-07-0810 Vorschlag, ARBEIT-1150 08.12.2026): Liste mit Grösse + Vorschlag.
LÖSCHEN NUR NACH BESTÄTIGUNG DES NUTZERS (--ausfuehren). Standard ist der Trockenlauf (zeigt nur an).

Gemessen 07.12.: /opt/raidmaster/announce 2,4 GB (561 ZIPs), /opt/raidmaster/addon 1,6 GB. Ursache: Der Server behält jede je geladene ZIP;
im Repo gilt seit DC-ANN2 "je Addon 3 neueste + stabile" (announce/), und download/ enthält nur die aktuellen Addon-ZIPs.

Regeln (nur ZIP-Dateien; .md, Discord-Beiträge, Uploader, alles andere bleibt):
  announce/  ZIP entfernen, wenn sie im Repo (main) unter announce/ NICHT mehr liegt UND announce_aufraeumen.plan() sie auch auf dem Server
             entfernen würde (je Addon 3 neueste + Versionen, die im Repo unter download/ liegen). Beide Bedingungen = doppelte Sicherung.
  addon/     ZIP <Addon>-<Version>.zip entfernen, wenn sie im Repo unter download/ NICHT liegt und es auf dem Server je Addon schon 3 neuere gibt.
             Nie: RaidMasterUploader*.zip, Namen ohne Version, die neueste Version je Addon (find_addon_package nimmt immer die neueste).
Repo-Liste: GitHub-API git/trees/main?recursive=1 (öffentliches Repo, kein Schlüssel). Ohne Antwort: Abbruch, nichts gelöscht.

Aufruf (auf dem Server):  sudo /opt/raidmaster/.venv/bin/python /opt/raidmaster/tools/server_zips_aufraeumen.py [--ausfuehren]
Ausgabe: je Ordner behalten/entfernen (Anzahl, MB), danach jede zu entfernende Datei mit Grösse.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import announce_aufraeumen as aa  # noqa: E402

REPO_TREE = "https://api.github.com/repos/andreasuhlmann78-create/raidmaster/git/trees/main?recursive=1"
BASE = "/opt/raidmaster"
KEEP_ADDON = 3


def repo_names(tree: dict) -> tuple[set[str], set[str]]:
    """(Dateinamen unter announce/, Dateinamen unter download/) aus der git/trees-Antwort."""
    ann, dl = set(), set()
    for e in tree.get("tree", []):
        p = e.get("path", "")
        if e.get("type") != "blob":
            continue
        if p.startswith("announce/") and p.count("/") == 1:
            ann.add(p.split("/", 1)[1])
        elif p.startswith("download/") and p.count("/") == 1:
            dl.add(p.split("/", 1)[1])
    return ann, dl


def plan_announce(server_names: list[str], repo_ann: set[str], repo_dl: set[str]) -> list[str]:
    _, remove = aa.plan(server_names, sorted(repo_dl))
    return sorted(n for n in remove if n not in repo_ann)


def plan_addon(server_names: list[str], repo_dl: set[str], keep: int = KEEP_ADDON) -> list[str]:
    by: dict[str, list[tuple[tuple, str]]] = {}
    for n in server_names:
        if not n.lower().endswith(".zip") or n.lower().startswith("raidmasteruploader"):
            continue
        m = aa.DL_ZIP.match(n)
        if not m:
            continue
        by.setdefault(m.group(1).lower(), []).append((aa.vkey(m.group(2)), n))
    out = []
    for items in by.values():
        items.sort(reverse=True)
        for i, (_, n) in enumerate(items):
            if i >= keep and n not in repo_dl:
                out.append(n)
    return sorted(out)


def fetch_tree() -> dict:
    req = urllib.request.Request(REPO_TREE, headers={"User-Agent": "RaidMasterBot", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("truncated"):
        raise RuntimeError("Repo-Liste unvollständig (truncated) – Abbruch, nichts gelöscht")
    return data


def main(argv: list[str], base: str = BASE, tree: dict | None = None) -> int:
    run = "--ausfuehren" in argv
    try:
        tree = tree if tree is not None else fetch_tree()
    except Exception as e:  # noqa: BLE001
        print(f"ABBRUCH: Repo-Liste nicht geholt ({type(e).__name__}: {e}) – nichts gelöscht")
        return 2
    repo_ann, repo_dl = repo_names(tree)
    if not repo_ann or not repo_dl:
        print("ABBRUCH: Repo-Liste leer – nichts gelöscht")
        return 2
    print(("AUSGEFÜHRT" if run else "TROCKENLAUF (nichts gelöscht)") + f" – Repo: announce {len(repo_ann)} Dateien, download {len(repo_dl)} Dateien")
    total = 0
    for sub, planner in (("announce", lambda names: plan_announce(names, repo_ann, repo_dl)),
                         ("addon", lambda names: plan_addon(names, repo_dl))):
        d = os.path.join(base, sub)
        names = sorted(os.listdir(d)) if os.path.isdir(d) else []
        zips = [n for n in names if n.lower().endswith(".zip")]
        remove = planner(names)
        size = {n: os.path.getsize(os.path.join(d, n)) for n in zips}
        gone = sum(size[n] for n in remove)
        total += gone
        print(f"{sub}/: ZIPs {len(zips)} ({sum(size.values()) / 1e6:.0f} MB) -> behalten {len(zips) - len(remove)}, "
              f"entfernen {len(remove)} ({gone / 1e6:.0f} MB)")
        for n in remove:
            print(f"  - {n}  ({size[n] / 1e6:.1f} MB)")
            if run:
                os.remove(os.path.join(d, n))
    print(f"Summe frei: {total / 1e9:.2f} GB" + ("" if run else " (nach --ausfuehren)"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
