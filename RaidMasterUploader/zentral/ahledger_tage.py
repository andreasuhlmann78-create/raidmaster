"""VERLAUF-TAGE1 Schritt 2: AHledger-Tageswerte aus den GESPEICHERTEN 30d-Antworten als eigene Tageswerte ablegen – alle Märkte.

Einmalig/wiederholbar von Hand (Job-Repo, workflow_dispatch). KEIN Abruf bei AHledger: gelesen werden nur die gespeicherten Antworten (range "30d",
"series" = Tagespunkte) in den Zweigen "historie" (unser Markt) und "historie-<kennung>" (weitere Märkte) des privaten Daten-Repos.

Bedeutung der Felder (Messung 23.12., Bericht verlauf-tage1-messung, gegen AHledgers eigene Stundenpunkte, 51 914 Item-Tage):
  min               = Minimum der stündlichen min (99,4 %)                       – belegt
  median_ahl        = überwiegend MITTEL der Stunden-Mediane (65,5 %)            – nicht unser med_median
  p25_ahl, p75_ahl  = Bedeutung nicht belegt (weder Mittel noch Median der Stundenwerte)
  menge_mittel      = Mittel der stündlichen quantity (90,0 %)                   – belegt
  auktionen_mittel  = Mittel der stündlichen auctions (93,5 %)                   – belegt
Die Werte stehen UNVERÄNDERT unter diesen EIGENEN Namen (keine unserer Spalten), Quelle "a".

Ablage (eigener Ordner, kein bisheriger Leser – Gehirn, Training, Schiedsrichter, Verdichten lesen nur "verlauf/" bzw. "<kennung>/stunden/"):
  unser Markt:   Zweig "verlauf",         verlauf-ahledger-tage/<JJJJ-MM-TT>.csv.gz
  andere Märkte: Zweig "verlauf-maerkte", <kennung>/ahledger-tage/<JJJJ-MM-TT>.csv.gz
  Kopf: GSVERLAUF1-AHLTAG|<Tag>|<Items>|id:min:median_ahl:p25_ahl:p75_ahl:menge_mittel:auktionen_mittel|quelle=a|abruf=<JJJJ-MM-TT>
Regeln: nur Tage VOR dem Abruftag des Items (der Abruftag ist unvollständig; Abruftag aus index.json, sonst der letzte Punkt der Reihe);
nie etwas überschreiben (gibt es die Datei des Tages schon, bleibt sie); unsere Stunden und Tageswerte werden nie berührt – wo es sie gibt, liegt der
AHledger-Tag nur daneben (Vergleich). Ein Commit ohne Vorgänger je Zweig. Protokoll: je Markt Tage neu/vorhanden, Items, KB – nur Zahlen.
"""
from __future__ import annotations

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
WEITERE = ("forever.normal.alliance.eu", "forever.pvp.alliance.eu", "forever.rp.alliance.eu", "forever.rppvp.alliance.eu",
           "forever.normal.horde.eu", "forever.rp.horde.eu", "forever.rppvp.horde.eu")
RANGE = "30d"
ORDNER = "verlauf-ahledger-tage/"
FELDER = "id:min:median_ahl:p25_ahl:p75_ahl:menge_mittel:auktionen_mittel"
SCHLUESSEL = ("min", "median", "p25", "p75", "quantity", "auctions")
KOPF = f"{verlauf.KOPF}-AHLTAG"


def hist_zweig(markt: str) -> str:
    return "historie" if markt == UNSER else f"historie-{markt}"


def ziel_zweig(markt: str) -> str:
    return "verlauf" if markt == UNSER else verlauf_maerkte.ZWEIG


def tag_pfad(markt: str, tag: str) -> str:
    return f"{ORDNER}{tag}.csv.gz" if markt == UNSER else f"{markt}/ahledger-tage/{tag}.csv.gz"


def _zahl(v):
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None


def tage_aus_historie(api, markt: str, log=print) -> tuple[dict[str, dict[int, tuple]], dict[str, str]]:
    """({Tag: {Item: (min, median, p25, p75, quantity, auctions)}}, {Tag: Abruftag}) aus den gespeicherten 30d-Reihen; nur Tage vor dem Abruftag."""
    head = api.head(hist_zweig(markt))
    if not head:
        return {}, {}
    eintraege = api.tree(head)
    files = {e.get("path"): e.get("sha") for e in eintraege}
    abruf: dict[str, int] = {}
    if files.get("index.json"):
        try:
            idx = json.loads(api.blob_text(files["index.json"]).decode("utf-8"))
            for iid, r in (idx.get("items") or {}).items():
                v = (r or {}).get(RANGE) if isinstance(r, dict) else None
                if isinstance(v, list) and len(v) > 1 and isinstance(v[1], (int, float)):
                    abruf[str(iid)] = int(v[1])
        except (ValueError, AttributeError):
            log(f"AHledger-Tage {markt}: index.json unlesbar – Abruftag aus der Reihe.")
    reihen: dict[str, list] = {}
    for p in sorted(x for x in files if x and x.startswith("h/") and x.endswith(".json.gz")):   # h/neu/ nach den Blöcken -> neuere gewinnt
        try:
            block = json.loads(gzip.decompress(api.blob_text(files[p])).decode("utf-8"))
        except (ValueError, OSError) as err:
            log(f"AHledger-Tage {markt}: {p} unlesbar ({type(err).__name__}) – übersprungen.")
            continue
        for iid, ranges in block.items():
            s = ((ranges or {}).get(RANGE) or {}).get("series") if isinstance(ranges, dict) else None
            if isinstance(s, list) and s:
                reihen[str(iid)] = s
    out: dict[str, dict[int, tuple]] = {}
    abruf_tag: dict[str, str] = {}
    for iid, s in reihen.items():
        try:
            item = int(iid)
        except ValueError:
            continue
        punkte = [x for x in s if isinstance(x, dict) and isinstance(x.get("t"), str) and len(x["t"]) >= 10]
        if not punkte:
            continue
        grenze = time.strftime("%Y-%m-%d", time.gmtime(abruf[iid])) if iid in abruf else max(x["t"][:10] for x in punkte)
        for x in punkte:
            tag = x["t"][:10]
            if tag >= grenze:
                continue                                                  # Abruftag (unvollständig) und später nie
            werte = tuple(_zahl(x.get(k)) for k in SCHLUESSEL)
            if all(w is None for w in werte):
                continue
            out.setdefault(tag, {})[item] = werte
            abruf_tag[tag] = max(abruf_tag.get(tag, ""), grenze)
    return out, abruf_tag


def tag_datei(tag: str, items: dict[int, tuple], abruf: str) -> bytes:
    zeilen = [f"{KOPF}|{tag}|{len(items)}|{FELDER}|quelle=a|abruf={abruf}"]
    for iid in sorted(items):
        zeilen.append(":".join([str(iid)] + ["" if w is None else str(w) for w in items[iid]]))
    return gzip.compress(("\n".join(zeilen) + "\n").encode("ascii"), mtime=0)


def lies_tag(data: bytes) -> tuple[str, dict[int, tuple]]:
    z = gzip.decompress(data).decode("ascii").split("\n")
    kopf = z[0].split("|")
    if len(kopf) < 6 or kopf[0] != KOPF or kopf[3] != FELDER or kopf[4] != "quelle=a":
        raise ValueError("Kopf der AHledger-Tageswerte ungültig")
    items = {}
    for r in z[1:]:
        if r:
            f = r.split(":")
            items[int(f[0])] = tuple(int(v) if v else None for v in f[1:])
    if len(items) != int(kopf[2]):
        raise ValueError("Item-Zahl passt nicht zum Kopf")
    return kopf[1], items


def zweig_ablegen(api, zweig: str, neu: dict[str, bytes], log=print) -> tuple[int, int]:
    """Dateien {Pfad: Inhalt} in den Zweig legen, vorhandene nie überschreiben. EIN Commit ohne Vorgänger. Rückgabe (neu, vorhanden)."""
    head = api.head(zweig)
    files = {e.get("path"): e.get("sha") for e in api.tree(head)} if head else {}
    entries = dict(files)
    n = vorhanden = 0
    for p, data in sorted(neu.items()):
        if p in files:
            vorhanden += 1
            continue
        entries[p] = api.blob(data)
        n += 1
    if n:
        base = api.tree_of.get(head) if head else None
        tree = api.make_tree(entries, base=base, old=files if base else None)
        commit = api.commit(f"AHledger-Tageswerte: {n} Tag-Dateien (ohne Vorgänger)", tree)
        if head:
            api.set_ref(zweig, commit)
        elif not api.create_ref(zweig, commit):
            api.set_ref(zweig, commit)
    return n, vorhanden


def run(env=None, clock=time.time, log=print, api=None, maerkte_liste=None) -> str:
    env = os.environ if env is None else env
    if api is None:
        repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
        if not repo or not token:
            log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
            return "fehler"
        api = daten.GitHubAPI(repo, token)
    fehler = 0
    je_zweig: dict[str, dict[str, bytes]] = {}
    zahl: dict[str, tuple[int, int, int]] = {}
    for m in maerkte_liste or ((UNSER,) + WEITERE):
        try:
            tage, abruf = tage_aus_historie(api, m, log)
        except Exception as e:  # noqa: BLE001 – ein Markt hält die anderen nie auf
            fehler += 1
            log(f"AHledger-Tage {m}: Fehler ({type(e).__name__}: {str(e)[:200]}) – Markt übersprungen.")
            continue
        dateien = {tag_pfad(m, tag): tag_datei(tag, items, abruf[tag]) for tag, items in tage.items()}
        je_zweig.setdefault(ziel_zweig(m), {}).update(dateien)
        zahl[m] = (len(tage), sum(len(i) for i in tage.values()), sum(len(d) for d in dateien.values()) // 1024)
        if tage:
            log(f"AHledger-Tage {m}: {len(tage)} Tage {min(tage)} bis {max(tage)}, {zahl[m][1]} Item-Tage, {zahl[m][2]} KB.")
        else:
            log(f"AHledger-Tage {m}: keine gespeicherten 30d-Reihen.")
    for zweig, dateien in sorted(je_zweig.items()):
        try:
            n, vorhanden = zweig_ablegen(api, zweig, dateien, log)
            log(f"AHledger-Tage Zweig {zweig}: {n} Tag-Dateien neu, {vorhanden} schon vorhanden (nicht überschrieben).")
        except Exception as e:  # noqa: BLE001
            fehler += 1
            log(f"AHledger-Tage Zweig {zweig}: Fehler ({type(e).__name__}: {str(e)[:200]}).")
    return "fehler" if fehler else "fertig"


if __name__ == "__main__":
    sys.exit(0 if run() == "fertig" else 1)
