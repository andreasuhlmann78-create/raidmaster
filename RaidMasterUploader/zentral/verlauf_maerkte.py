"""MARKT-ALLIANZ1 (Entscheid Nutzer 05.12. 23:07/23:42, Plan berichte/RaidMaster/2026-12-05-2309, angenommen 23:30): Preisverlauf der festen
weiteren Märkte (maerkte.FEST, die vier EU-Allianz-Märkte) – GETRENNT von unserem Markt, nie gemischt.

Regeln:
  * KEIN Abruf bei AHledger: gelesen wird nur die neueste Tabelle je Markt im Zweig "maerkte" (holt maerkte.py, ≤ 1 Abruf/Std. je Markt).
  * Eigener Zweig "verlauf-maerkte" (NICHT "verlauf": der bleibt nur forever.pvp.horde.eu; Training/Gehirn lesen ihn unverändert).
    Je Markt eigener Ordner: <kennung>/stunden/<JJJJ-MM-TT>/<HHMM>.csv.gz (Format wie verlauf.py, 9 Felder), <kennung>/index.json,
    <kennung>/tage/<JJJJ-MM-TT>.csv.gz (nach 30 Tagen verdichtet wie verlauf.py).
  * Kennung doppelt gesichert: Tabelle muss maerkte.pruefen(body, kennung) bestehen (Kopf-Kennung = Markt), und die Stundendatei trägt
    "von=ahledger:<kennung>" im Kopf – lies() verwirft eine Datei, deren Kopf-Kennung nicht zum Ordner passt.
  * Je Stand EINE Datei, einmal geschrieben, nie geändert; gleicher Stand -> nichts geschrieben. Ein Commit ohne Vorgänger je Lauf (nur bei Neuem).
  * index.json je Markt: Stände [Zeit, Items, Bytes], ausgefallene Stunden, Bytes je Tag ("bytes_tag", Messung Plan c).
  * Ausgabe ins Protokoll: nur Kennung, Zeiten, Zahlen – nie Tabelleninhalt.
"""
from __future__ import annotations

import gzip
import json
import time

import maerkte
import verlauf

ZWEIG = "verlauf-maerkte"
VON = "ahledger:"


def pfad(kennung: str, stand: int) -> str:
    return f"{kennung}/stunden/" + time.strftime("%Y-%m-%d/%H%M", time.gmtime(stand)) + ".csv.gz"


def index_pfad(kennung: str) -> str:
    return f"{kennung}/index.json"


def tag_pfad(kennung: str, tag: str) -> str:
    return f"{kennung}/tage/{tag}.csv.gz"


def historie_tag_pfad(kennung: str, tag: str) -> str:
    """VERLAUF-DB1 b): Tageswerte der nachgetragenen Historie-Stände (Quelle h), getrennt von den übrigen Tageswerten."""
    return f"{kennung}/historie-tage/{tag}.csv.gz"


def lies(data: bytes, kennung: str, voll: bool = False) -> tuple[int, dict]:
    """Stundendatei eines festen Markts lesen; Kopf-Kennung MUSS <kennung> sein (sonst ValueError – nie Märkte mischen)."""
    kopf = gzip.decompress(data).split(b"\n", 1)[0].decode("ascii").split("|")
    if len(kopf) != 5 or kopf[4] != f"von={VON}{kennung}":
        raise ValueError("Stundendatei gehört zu einem anderen Markt")
    return verlauf.lies_stunde(data, voll)


class VerlaufMaerkte:
    def __init__(self, api, log=print, clock=time.time):
        self.api, self.log, self.clock = api, log, clock

    def sichern(self) -> str:
        """Neue Stände der festen Märkte aus dem Zweig "maerkte" ablegen. Rückgabe: keine/vorhanden/gesichert."""
        mhead = self.api.head(maerkte.ZWEIG)
        if not mhead:
            return "keine"
        mfiles = {e.get("path"): e.get("sha") for e in self.api.tree(mhead)}
        neu: dict[str, tuple[int, dict, int]] = {}
        for k in maerkte.FEST:
            sha = mfiles.get(f"{k}.txt")
            if not sha:
                continue
            body = self.api.blob_text(sha)
            try:
                stand, items = maerkte.pruefen(body, k, self.clock())
            except ValueError as e:
                self.log(f"Verlauf Märkte: {k}: Tabelle verworfen ({e}).")
                continue
            neu[k] = (int(stand), items, len(body))
        if not neu:
            return "keine"
        head = self.api.head(ZWEIG)
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)} if head else {}
        entries = dict(files)
        gesichert = []
        for k, (stand, items, nbytes) in neu.items():
            p = pfad(k, stand)
            tag = time.strftime("%Y-%m-%d", time.gmtime(stand))
            if p in files or tag_pfad(k, tag) in files:
                continue
            index = {"format": 1, "markt": k, "staende": [], "bytes_tag": {}}
            if files.get(index_pfad(k)):
                try:
                    index = json.loads(self.api.blob_text(files[index_pfad(k)]).decode("utf-8"))
                except ValueError:
                    self.log(f"Verlauf Märkte: {k}: index.json unlesbar – neu begonnen.")
            if index.get("markt") != k:
                raise ValueError(f"index.json von {k} nennt einen anderen Markt")
            datei = verlauf.stunden_datei(stand, items, VON + k)
            entries[p] = self.api.blob(datei)
            index["staende"] = list(index.get("staende") or [])
            index["staende"].append([stand, len(items), len(datei)])
            index["staende"].sort(key=lambda s: s[0])
            bt = index.setdefault("bytes_tag", {})
            bt[tag] = int(bt.get(tag) or 0) + len(datei)
            alle = [int(s[0]) for s in index["staende"]]
            lk = verlauf.luecken(alle)
            index["luecken_zahl"] = len(lk)
            index["luecken"] = lk
            verd = self._verdichten(k, files, entries, max(alle))
            index["verdichtet_tage"] = sorted(set(index.get("verdichtet_tage") or []) | set(verd))
            entries[index_pfad(k)] = self.api.blob(json.dumps(index, sort_keys=True, separators=(",", ":")).encode("utf-8"))
            gesichert.append(k)
            self.log(f"Verlauf Märkte: {k}: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC gesichert (Items {len(items)}, "
                     f"{len(datei) // 1024} KB); Stände {len(alle)}, ausgefallene Stunden {len(lk)}, heute {bt[tag] // 1024} KB"
                     + (f", verdichtet {len(verd)} Tag(e)" if verd else ""))
        if not gesichert:
            return "vorhanden"
        base = self.api.tree_of.get(head) if head else None
        tree = self.api.make_tree(entries, base=base, old=files if base else None)
        commit = self.api.commit(f"Verlauf weiterer Märkte: {len(gesichert)} Stand/Stände (ohne Vorgänger)", tree)
        if head:
            self.api.set_ref(ZWEIG, commit)
        elif not self.api.create_ref(ZWEIG, commit):
            self.api.set_ref(ZWEIG, commit)
        return "gesichert"

    def _verdichten(self, k: str, files: dict, entries: dict, neuester: int) -> list[str]:
        """Wie verlauf.Verlauf._verdichten, nur im Ordner des Markts <k> (andere Märkte unberührt)."""
        grenze = time.strftime("%Y-%m-%d", time.gmtime(neuester - verlauf.STUNDEN_TAGE * 86400))
        vor = f"{k}/stunden/"
        tage: dict[str, list[str]] = {}
        for f in files:
            if f.startswith(vor) and f.endswith(".csv.gz") and f[len(vor):len(vor) + 10] < grenze:
                tage.setdefault(f[len(vor):len(vor) + 10], []).append(f)
        fertig = []
        for tag, pfade in sorted(tage.items()):
            stunden = [lies(self.api.blob_text(files[q]), k) for q in sorted(pfade)]
            entries[tag_pfad(k, tag)] = self.api.blob(verlauf.tages_datei(tag, stunden))
            for q in pfade:
                entries.pop(q, None)
            fertig.append(tag)
        # VERLAUF-DB1 b): Historie-Stände (<k>/historie/) nach 30 Tagen -> eigene Tageswerte mit Quelle "h"; nie überschreiben
        hvor = f"{k}/historie/"
        htage: dict[str, list[str]] = {}
        for f in files:
            if f.startswith(hvor) and f.endswith(".csv.gz") and f[len(hvor):len(hvor) + 10] < grenze:
                htage.setdefault(f[len(hvor):len(hvor) + 10], []).append(f)
        for tag, pfade in sorted(htage.items()):
            if historie_tag_pfad(k, tag) not in files:
                stunden = [verlauf.lies_stunde(self.api.blob_text(files[q])) + ("h",) for q in sorted(pfade)]
                entries[historie_tag_pfad(k, tag)] = self.api.blob(verlauf.tages_datei(tag, stunden))
            for q in pfade:
                entries.pop(q, None)
        return fertig
