"""AHL-HIST1 (Entscheid Nutzer 05.12. 19:12, Zusicherung AHledger 19:03 – Nutzung bezahlt, behalten fürs Training erlaubt):
die 30-Tage-Preisgeschichte ALLER Items unseres Markts STÜCKWEISE bei AHledger holen und privat im Daten-Repo behalten.

Quelle: GET https://api.ahledger.com/v1/prices/forever/pvp/horde/eu/{itemId}?range=30d – heute ohne Schlüssel (ab 10.12. braucht 30d einen kostenlosen
  Schlüssel; den legt der Nutzer selbst als Geheimnis an – hier NICHT eingebaut, bis Kopfname und Grenzen an der Doku belegt sind). Nur unser Markt.
Ablauf (eigener Ablauf historie.yml, NICHT im stündlichen Job – 400 Abrufe × 3 s passen nicht in dessen 5-Min.-Rahmen):
  * Reihenfolge: Tagesumsatz absteigend (median × absatzTag der aktuellen Tabelle, Zweig "ahledger"), schon geholte Items ausgelassen.
  * Je Lauf höchstens MAX_JE_LAUF Abrufe und MAX_DAUER Sekunden, PAUSE Sek. zwischen zwei Abrufen (< 30/Min., Grenze ohne Schlüssel).
  * 429/503 -> Lauf sofort beenden, nächster Lauf frühestens nach max(1 Std., Retry-After) (index "nicht_vor") – nie ohne Pause wiederholen.
  * 404 -> Item hat keine Geschichte (status 404, kein neuer Versuch) – ABER nur, wenn in diesem Lauf schon ein Abruf mit 200 gelang; die ersten
    404 eines Laufs ohne jeden Erfolg werden NICHT gemerkt und nach FALSCHER_PFAD Fällen bricht der Lauf ab (sonst würde ein falscher Pfad alle Items
    als "ohne Geschichte" sperren).
  * Andere Status / Netzfehler: Item bleibt offen; nach 3 Fehlern hintereinander Lauf beenden.
  * Fortschritt wird alle SICHERN_ALLE Items und am Ende gesichert -> ein abgebrochener Lauf verliert höchstens so viele Abrufe.
  * Nach dem ersten Durchgang wird NICHT täglich nachgeladen (NACHLADEN_TAGE = 0): der stündliche Verlauf (ab Fassung 2 mit allen 9 Feldern) führt
    die Geschichte ohnehin weiter; tägliches Nachladen aller ~7'000 Items kostete ~350 Actions-Minuten je Tag (GitHub Free, privates Job-Repo).
Ablage (privat): Zweig "historie" des Daten-Repos, EIN Commit ohne Vorgänger: h/<Block>.json.gz (Block = ItemID // BLOCK; {id: Antwort wie geliefert,
  als JSON}) + index.json {format, nennung, markt, schema, items: {id: [status, geholt, bytes]}, fertig, nicht_vor, laeufe}.
  Nichts davon ins öffentliche Repo, keine Namen; im Protokoll nur Zahlen und die Schlüssel-NAMEN der ersten Antwort (Aufbau messen).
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
import fremd  # noqa: E402

API = "https://api.ahledger.com/v1/prices/forever/pvp/horde/eu/{iid}?range=30d"
ZWEIG = "historie"
INDEX = "index.json"
BLOCK = 1000
MAX_JE_LAUF = 400
MAX_DAUER = 22 * 60                # Sekunden; Workflow-Grenze 25 Min.
PAUSE = 3.0
MAX_ANTWORT = 2 * 1024 * 1024
SICHERN_ALLE = 100
FALSCHER_PFAD = 5
NACHLADEN_TAGE = 0                 # 0 = kein tägliches Nachladen (Begründung oben)


def block_pfad(iid: int) -> str:
    return f"h/{iid // BLOCK:04d}.json.gz"


def reihenfolge(table: dict) -> list[int]:
    """Items der aktuellen Tabelle nach Tagesumsatz absteigend (median × absatz_x10), gleiche -> kleinere ID zuerst."""
    def umsatz(t):
        return (t[0] or 0) * (t[7] or 0)
    return sorted(table, key=lambda i: (-umsatz(table[i]), i))


def schluessel(obj, tiefe: int = 2) -> list[str]:
    """Nur die Schlüssel-NAMEN der Antwort (bis Tiefe 2) – zum Messen des Aufbaus, ohne Werte."""
    out: list[str] = []

    def geh(o, pre, t):
        if isinstance(o, dict):
            for k in sorted(o):
                out.append(pre + str(k))
                if t > 1:
                    geh(o[k], pre + str(k) + ".", t - 1)
        elif isinstance(o, list) and o:
            geh(o[0], pre + "[]", t)
    geh(obj, "", tiefe)
    return out[:60]


class Historie:
    def __init__(self, api, get, version: str, sleep=time.sleep, clock=time.time, log=print):
        self.api, self.get, self.sleep, self.clock, self.log = api, get, sleep, clock, log
        self.ua = f"RaidMasterUploader/{version} (AHSentinel; Preisgeschichte)"

    def _lesen(self):
        head = self.api.head(ZWEIG)
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)} if head else {}
        index = {"format": 1, "nennung": fremd.NENNUNG, "markt": fremd.MARKT, "items": {}, "laeufe": 0}
        if files.get(INDEX):
            try:
                index = json.loads(self.api.blob_text(files[INDEX]).decode("utf-8"))
            except ValueError:
                self.log("Historie: index.json unlesbar – Stand aus den Blöcken unbekannt, beginne den Index neu (Blöcke bleiben).")
        return head, files, index

    def _sichern(self, head, files, index, bloecke: dict) -> tuple[str, dict]:
        entries = dict(files)
        for p, inhalt in bloecke.items():
            entries[p] = self.api.blob(gzip.compress(json.dumps(inhalt, sort_keys=True, separators=(",", ":")).encode("utf-8"), mtime=0))
        entries[INDEX] = self.api.blob(json.dumps(index, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        base = self.api.tree_of.get(head) if head else None
        tree = self.api.make_tree(entries, base=base, old=files if base else None)
        commit = self.api.commit("AHledger-Preisgeschichte 30 Tage (privat, fürs Training)", tree)
        if head:
            self.api.set_ref(ZWEIG, commit)
        elif not self.api.create_ref(ZWEIG, commit):
            self.api.set_ref(ZWEIG, commit)
        neu_head = self.api.head(ZWEIG)
        return neu_head, {e.get("path"): e.get("sha") for e in self.api.tree(neu_head)}

    def lauf(self) -> str:
        t0 = self.clock()
        head, files, index = self._lesen()
        if t0 < float(index.get("nicht_vor") or 0):
            self.log(f"Historie: gebremst bis {time.strftime('%d.%m. %H:%M', time.gmtime(index['nicht_vor']))} UTC – 0 Abrufe.")
            return "gebremst"
        _meta, tsha = fremd.Shared(self.api, "historie").read()
        if not tsha:
            self.log("Historie: keine aktuelle Tabelle im Zweig \"ahledger\" – Reihenfolge unbekannt, 0 Abrufe.")
            return "keine_tabelle"
        _stand, table = fremd.parse_table(self.api.blob_text(tsha), t0)
        items = index.setdefault("items", {})
        offen = [i for i in reihenfolge(table) if str(i) not in items]
        if not offen:
            index["fertig"] = index.get("fertig") or int(t0)
            self.log(f"Historie: alle {len(items)} Items geholt (fertig {time.strftime('%d.%m. %H:%M', time.gmtime(index['fertig']))} UTC) – 0 Abrufe.")
            return "fertig"
        bloecke: dict[str, dict] = {}
        abrufe = ok = 0
        erfolg = False
        ohne_erfolg_404 = fehler_folge = 0
        grund = "Grenze je Lauf"
        for iid in offen[:MAX_JE_LAUF]:
            if self.clock() - t0 + (PAUSE if abrufe else 0) >= MAX_DAUER:      # kein Abruf beginnt an oder nach der Zeitgrenze
                grund = "Zeitgrenze"
                break
            if abrufe:
                self.sleep(PAUSE)
            t = self.clock()
            abrufe += 1
            try:
                st, h, body = self.get(API.format(iid=iid), {"User-Agent": self.ua, "Accept": "application/json"})
            except Exception as e:  # noqa: BLE001
                fehler_folge += 1
                self.log(f"Historie: Item {iid}: kein Netz ({fremd.net_reason(e)}).")
                if fehler_folge >= 3:
                    grund = "3 Fehler hintereinander"
                    break
                continue
            if st in (429, 503):
                warte = max(3600, fremd.retry_after(h, t))
                index["nicht_vor"] = int(t + warte)
                grund = f"HTTP {st}, Pause {warte // 60} Min."
                break
            if st == 404:
                if erfolg:
                    items[str(iid)] = [404, int(t), 0]
                else:
                    ohne_erfolg_404 += 1
                    if ohne_erfolg_404 >= FALSCHER_PFAD:
                        grund = f"{FALSCHER_PFAD}× 404 ohne einen Erfolg – Abruf-Pfad prüfen (Verdacht), nichts gesperrt"
                        break
                continue
            if st != 200 or not body or len(body) > MAX_ANTWORT:
                fehler_folge += 1
                self.log(f"Historie: Item {iid}: {'HTTP ' + str(st) if st != 200 else 'Antwort leer oder zu gross'}.")
                if fehler_folge >= 3:
                    grund = "3 Fehler hintereinander"
                    break
                continue
            try:
                obj = json.loads(body.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                fehler_folge += 1
                self.log(f"Historie: Item {iid}: kein JSON.")
                if fehler_folge >= 3:
                    grund = "3 Fehler hintereinander"
                    break
                continue
            fehler_folge = 0
            erfolg = True
            if not index.get("schema"):
                index["schema"] = schluessel(obj)
                self.log("Historie: Aufbau der Antwort (nur Schlüssel): " + ", ".join(index["schema"]) + ".")
            p = block_pfad(iid)
            if p not in bloecke:
                bloecke[p] = {}
                if files.get(p):
                    try:
                        bloecke[p] = json.loads(gzip.decompress(self.api.blob_text(files[p])).decode("utf-8"))
                    except (ValueError, OSError):
                        self.log(f"Historie: {p} unlesbar – Block neu begonnen.")
            bloecke[p][str(iid)] = obj
            items[str(iid)] = [200, int(t), len(body)]
            ok += 1
            if ok % SICHERN_ALLE == 0:
                head, files = self._sichern(head, files, index, bloecke)
                bloecke = {}
        index["laeufe"] = int(index.get("laeufe") or 0) + 1
        rest = len([i for i in offen if str(i) not in items])
        if rest == 0:
            index["fertig"] = int(self.clock())
        if abrufe:
            self._sichern(head, files, index, bloecke)
        geholt = sum(1 for v in items.values() if v[0] == 200)
        self.log(f"Historie: {abrufe} Abrufe ({ok} mit Geschichte), Ende: {grund if rest else 'alle geholt'}; gesamt {geholt} Items mit Geschichte, "
                 f"{sum(1 for v in items.values() if v[0] == 404)} ohne, noch offen {rest}; Dauer {self.clock() - t0:.0f} s.")
        return "fertig" if rest == 0 else ("gebremst" if index.get("nicht_vor", 0) > t0 else "weiter")


def run(env=None, get=None, sleep=time.sleep, clock=time.time, log=print) -> str:
    import zentral
    env = os.environ if env is None else env
    repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
    if not repo or not token:
        log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
        return "fehler"
    api = daten.GitHubAPI(repo, token)
    return Historie(api, get or zentral.http_get, zentral.uploader_version(), sleep=sleep, clock=clock, log=log).lauf()


if __name__ == "__main__":
    sys.exit(1 if run() == "fehler" else 0)
