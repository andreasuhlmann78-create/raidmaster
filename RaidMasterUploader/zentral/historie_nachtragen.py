"""VERLAUF-HISTORIE1: Lücken im Preisverlauf aus der gespeicherten AHledger-Historie füllen – alle Märkte.

Einmalig/wiederholbar von Hand (Job-Repo, workflow_dispatch). KEIN Abruf bei AHledger: gelesen werden nur die gespeicherten Antworten in den Zweigen
"historie" (unser Markt) und "historie-<kennung>" (weitere Märkte) des privaten Daten-Repos.

  * Quelle je Stunde: die 7d-Reihe ("series", Stundenwerte) aller Items – je Item min (tiefster Preis der Stunde) und quantity. median bleibt LEER
    (Historie-median ist kein Stand-Median, Messung 22.12.: 56 % gleich), med7/med30/tief30/hoch30/Absatz leer. Keine Rundung, keine Glättung.
  * Nur ECHTE Lücken: eine UTC-Stunde bekommt einen Historie-Stand nur, wenn sie noch GAR keinen Stand hat (Zentral, Uploader, forever,
    nachgetragen-forever, nachgetragen, Historie). Rang: Blizzard/Zentral/Uploader vor Historie; nie etwas überschreiben.
  * Art "nachgetragen-historie" (index "von" bzw. 4. Feld, Kopf "von=…") und EIGENER Ordner:
      unser Markt:   Zweig "verlauf",         verlauf-historie/<JJJJ-MM-TT>/<HHMM>.csv.gz, index verlauf/index.json
      andere Märkte: Zweig "verlauf-maerkte", <kennung>/historie/<JJJJ-MM-TT>/<HHMM>.csv.gz, index <kennung>/index.json
    Bisherige Leser (Gehirn, Training, Schiedsrichter, eigene Scans, Aktivität) lesen nur die Stundenordner und zählen Historie-Stände damit NICHT mit;
    die Ausfall-Stunden ("luecken") im Index zählen sie als belegt. Wer sie nutzen will, liest den Historie-Ordner ausdrücklich.
  * Was keine Quelle hat, bleibt Lücke im index.json. Ein Commit ohne Vorgänger je Zweig (nur Unterschiede an GitHub).
  * Protokoll: je Markt und Tag ausgefallene Stunden vorher/nachher, Stände, Items – nur Zahlen.
"""
from __future__ import annotations

import calendar
import gzip
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte  # noqa: E402

UNSER = "forever.pvp.horde.eu"
VON = verlauf.HISTORIE_VON
WEITERE = ("forever.normal.alliance.eu", "forever.pvp.alliance.eu", "forever.rp.alliance.eu", "forever.rppvp.alliance.eu",
           "forever.normal.horde.eu", "forever.rp.horde.eu", "forever.rppvp.horde.eu")


def hist_zweig(markt: str) -> str:
    return "historie" if markt == UNSER else f"historie-{markt}"


def tag_pfad(markt: str, stunde: int) -> str:
    """Historie-Tageswerte des Tages (nach 30 Tagen verdichtet, VERLAUF-DB1 b) – gibt es ihn, wird der Tag nie mehr angefasst."""
    tag = time.strftime("%Y-%m-%d", time.gmtime(stunde))
    return f"{verlauf.HISTORIE_TAGE}{tag}.csv.gz" if markt == UNSER else verlauf_maerkte.historie_tag_pfad(markt, tag)


def ziel_pfad(markt: str, stunde: int) -> str:
    teil = time.strftime("%Y-%m-%d/%H%M", time.gmtime(stunde)) + ".csv.gz"
    return verlauf.HISTORIE + teil if markt == UNSER else f"{markt}/historie/{teil}"


def stunden_aus_historie(api, markt: str, log=print) -> dict[int, dict[int, tuple]]:
    """{Stundenbeginn: {Item: (median None, min, menge, None×5)}} aus den 7d-Reihen (Positionen wie fremd.parse_table)."""
    head = api.head(hist_zweig(markt))
    if not head:
        return {}
    out: dict[int, dict[int, tuple]] = {}
    for e in api.tree(head):
        p = e.get("path") or ""
        if not (p.startswith("h/") and p.endswith(".json.gz")):
            continue
        try:
            block = json.loads(gzip.decompress(api.blob_text(e["sha"])).decode("utf-8"))
        except (ValueError, OSError) as err:
            log(f"Historie {markt}: {p} unlesbar ({type(err).__name__}) – übersprungen.")
            continue
        for iid, ranges in block.items():
            for x in ((ranges or {}).get("7d") or {}).get("series") or []:
                try:
                    t = calendar.timegm(time.strptime(str(x["t"])[:19], "%Y-%m-%dT%H:%M:%S"))
                except (KeyError, ValueError):
                    continue
                if t % 3600:
                    continue                                          # nur volle Stunden (Stundenwerte)
                mn, q = x.get("min"), x.get("quantity")
                mn = mn if isinstance(mn, int) and not isinstance(mn, bool) and mn > 0 else None
                q = q if isinstance(q, int) and not isinstance(q, bool) and q >= 0 else None
                if mn is None and q is None:
                    continue
                out.setdefault(t, {})[int(iid)] = (None, mn, q, None, None, None, None, None)
    return out


def _je_tag(luecken: list) -> dict[str, int]:
    d: dict[str, int] = {}
    for t in luecken:
        k = time.strftime("%Y-%m-%d", time.gmtime(int(t)))
        d[k] = d.get(k, 0) + 1
    return d


def markt_nachtragen(api, markt: str, jetzt: float, log=print) -> dict:
    """Einen Markt füllen. Rückgabe {"neu": Stände, "items": Summe Items, "vorher": {Tag: Lücken}, "nachher": {…}}."""
    stunden = stunden_aus_historie(api, markt, log)
    zweig = verlauf.BRANCH if markt == UNSER else verlauf_maerkte.ZWEIG
    ipfad = verlauf.INDEX if markt == UNSER else verlauf_maerkte.index_pfad(markt)
    head = api.head(zweig)
    files = {e.get("path"): e.get("sha") for e in api.tree(head)} if head else {}
    if not files.get(ipfad):
        log(f"Historie {markt}: kein Verlauf-Index – nichts nachgetragen (erst ein Stand muss da sein).")
        return {"neu": 0, "items": 0, "vorher": {}, "nachher": {}}
    index = json.loads(api.blob_text(files[ipfad]).decode("utf-8"))
    belegt = {int(s[0]) // 3600 for s in index.get("staende") or []}
    vorher = _je_tag(index.get("luecken") or [])
    entries = dict(files)
    neu = items = 0
    for t in sorted(stunden):
        if t // 3600 in belegt or t > jetzt:
            continue
        p = ziel_pfad(markt, t)
        if p in files or tag_pfad(markt, t) in files:
            continue
        rows = stunden[t]
        datei = verlauf.stunden_datei(t, rows, VON)
        entries[p] = api.blob(datei)
        eintrag = [t, VON, 0, len(rows)] if markt == UNSER else [t, len(rows), len(datei), VON]
        index["staende"].append(eintrag)
        neu += 1
        items += len(rows)
    if not neu:
        log(f"Historie {markt}: keine Lücke mit Historie-Stunde – nichts geschrieben.")
        return {"neu": 0, "items": 0, "vorher": vorher, "nachher": vorher}
    index["staende"].sort(key=lambda s: s[0])
    lk = verlauf.luecken([int(s[0]) for s in index["staende"]])
    index["luecken"], index["luecken_zahl"] = lk, len(lk)
    entries[ipfad] = api.blob(json.dumps(index, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    base = api.tree_of.get(head) if head else None
    tree = api.make_tree(entries, base=base, old=files if base else None)
    commit = api.commit(f"Verlauf: {neu} Historie-Stände {markt} nachgetragen (ohne Vorgänger)", tree)
    api.set_ref(zweig, commit)
    nachher = _je_tag(lk)
    for tag in sorted(set(vorher) | set(nachher)):
        if vorher.get(tag, 0) != nachher.get(tag, 0):
            log(f"Historie {markt}: ausgefallene Stunden {tag}: vorher {vorher.get(tag, 0)}, nachher {nachher.get(tag, 0)}.")
    log(f"Historie {markt}: {neu} Stände nachgetragen ({items} Item-Zeilen); ausgefallene Stunden vorher {sum(vorher.values())}, nachher {len(lk)}.")
    return {"neu": neu, "items": items, "vorher": vorher, "nachher": nachher}


def run(env=None, clock=time.time, log=print, api=None, maerkte_liste=None) -> str:
    env = os.environ if env is None else env
    if api is None:
        repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
        if not repo or not token:
            log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
            return "fehler"
        api = daten.GitHubAPI(repo, token)
    fehler = 0
    for m in maerkte_liste or ((UNSER,) + WEITERE):
        try:
            markt_nachtragen(api, m, clock(), log)
        except Exception as e:  # noqa: BLE001 – ein Markt hält die anderen nie auf
            fehler += 1
            log(f"Historie {m}: Fehler ({type(e).__name__}: {str(e)[:200]}) – Markt übersprungen.")
    return "fehler" if fehler else "fertig"


if __name__ == "__main__":
    sys.exit(0 if run() == "fertig" else 1)
