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
FOREVER-MAERKTE1 (23.12., wie VERLAUF-FOREVER1 für unseren Markt): je Markt und UTC-Stunde zuerst der Forever-Stand (eigene Preistabelle des Hauses,
Daten-Repo-Zweig "forever": maerkte/<kennung>.txt + maerkte.json von forever/teilen.py; Kopf "von=forever:<kennung>", Index 4. Feld "forever").
Ein neuer AHledger-Stand WARTET (<kennung>/wartend/<Stand>.txt.gz), solange Forever dieses Markts frisch ist: abgelegt, wenn Forever seine Stunde
übersprungen hat, nicht mehr frisch ist oder nach WARTEN_MAX_S; verworfen, sobald die Stunde einen Blizzard-Stand hat. Forever aus/fehlt/alt -> AHledger
sofort wie bisher. Nachgetragene Forever-Rohstände (einspielen.py, "nachgetragen-forever") nur in Stunden ohne Stand. Absatz der Forever-Stände leer.
Tageswerte mit Quelle je Item (f/z/g, Kopf "quelle=f<n>,z<m>") wie VERLAUF-DB1. Nie etwas überschreiben; ein Commit ohne Vorgänger je Lauf.
"""
from __future__ import annotations

import gzip
import json
import time

import fremd
import maerkte
import verlauf

ZWEIG = "verlauf-maerkte"
VON = "ahledger:"
FOREVER_VON = "forever:"                       # FOREVER-MAERKTE1: Kopf "von=forever:<kennung>"
NACH_FOREVER_VON = "nachgetragen-forever:"     # einspielen.py: Kopf "von=nachgetragen-forever:<kennung>"
BLIZZARD = ("forever", "nachgetragen-forever")  # 4. Feld im Index
FOREVER_META = "maerkte.json"                  # im Daten-Repo-Zweig fremd.FOREVER_ZWEIG (forever/teilen.py)


def pfad(kennung: str, stand: int) -> str:
    return f"{kennung}/stunden/" + time.strftime("%Y-%m-%d/%H%M", time.gmtime(stand)) + ".csv.gz"


def index_pfad(kennung: str) -> str:
    return f"{kennung}/index.json"


def tag_pfad(kennung: str, tag: str) -> str:
    return f"{kennung}/tage/{tag}.csv.gz"


def historie_tag_pfad(kennung: str, tag: str) -> str:
    """VERLAUF-DB1 b): Tageswerte der nachgetragenen Historie-Stände (Quelle h), getrennt von den übrigen Tageswerten."""
    return f"{kennung}/historie-tage/{tag}.csv.gz"


def wartend_pfad(kennung: str, stand: int) -> str:
    return f"{kennung}/wartend/{int(stand)}.txt.gz"


def forever_pfad(kennung: str) -> str:
    """Pfad der Forever-Tabelle eines weiteren Markts im Daten-Repo-Zweig "forever"."""
    return f"maerkte/{kennung}.txt"


def _von(data: bytes) -> str:
    kopf = gzip.decompress(data).split(b"\n", 1)[0].decode("ascii").split("|")
    return kopf[4] if len(kopf) == 5 else ""


def lies(data: bytes, kennung: str, voll: bool = False) -> tuple[int, dict]:
    """Stundendatei eines festen Markts lesen; Kopf-Kennung MUSS <kennung> sein (sonst ValueError – nie Märkte mischen)."""
    if _von(data) not in (f"von={v}{kennung}" for v in (VON, FOREVER_VON, NACH_FOREVER_VON)):
        raise ValueError("Stundendatei gehört zu einem anderen Markt")
    return verlauf.lies_stunde(data, voll)


def ist_blizzard(data: bytes) -> bool:
    """Stundendatei aus Blizzard-Daten (Kopf "von=forever:…" bzw. "von=nachgetragen-forever:…")?"""
    v = _von(data)
    return v.startswith(f"von={FOREVER_VON}") or v.startswith(f"von={NACH_FOREVER_VON}")


def _blizzard(eintrag) -> bool:
    return len(eintrag) > 3 and eintrag[3] in BLIZZARD


def stunde_hat(index: dict, stand: int, nur_blizzard: bool = False) -> bool:
    """Hat die UTC-Stunde von stand im Index schon einen Stand? nur_blizzard: nur Forever/nachgetragen-forever. Historie-Stände zählen nie
    (Rang: Blizzard/AHledger vor Historie)."""
    h = int(stand) // 3600
    return any(int(s[0]) // 3600 == h and (_blizzard(s) if nur_blizzard else not (len(s) > 3 and s[3] == verlauf.HISTORIE_VON))
               for s in index.get("staende") or [])


def blizzard_zahlen(index: dict, stand: int) -> list[int]:
    """Item-Zahlen der Blizzard-Stände eines Markts in [stand − 24 Std., stand) – Vergleich für FOREVER-VOLL1."""
    return [int(s[1]) for s in index.get("staende") or [] if _blizzard(s) and int(stand) - 86400 <= int(s[0]) < int(stand)]


def forever_pruefen(body: bytes, kennung: str, now: float) -> tuple[int, dict]:
    """Forever-Tabelle eines weiteren Markts (Kommentarzeile, Kopf "GSF1|<markt>|<stand>|<n>") mit denselben Prüfungen wie maerkte.pruefen."""
    text = body.decode("ascii")
    erste, _, rest = text.partition("\n")
    if not erste.startswith("#") or not rest.startswith("GSF1|"):
        raise ValueError("Forever-Kopf ungültig")
    return maerkte.pruefen(("AHL1|" + rest[5:]).encode("ascii"), kennung, now)


def forever_lesen(api, now: float, log=print) -> dict[str, tuple[int, dict]]:
    """{kennung: (Stand, Items mit leerem Absatz)} der festen Märkte aus dem Zweig "forever" – nur mit maerkte.json "aktiv", Stand im Vermerk =
    Tabelle, Kopf-Kennung = Markt. Alles andere: Markt fehlt (AHledger wie bisher)."""
    head = api.head(fremd.FOREVER_ZWEIG)
    if not head:
        return {}
    files = {e.get("path"): e.get("sha") for e in api.tree(head)}
    if not files.get(FOREVER_META):
        return {}
    try:
        mj = json.loads(api.blob_text(files[FOREVER_META]).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        log("Verlauf Märkte Forever: maerkte.json unlesbar – AHledger wie bisher.")
        return {}
    if not isinstance(mj, dict) or mj.get("aktiv") is not True or not isinstance(mj.get("maerkte"), dict):
        return {}
    out = {}
    for k in maerkte.FEST:
        e = mj["maerkte"].get(k)
        if not isinstance(e, dict) or not files.get(forever_pfad(k)):
            continue
        try:
            stand, items = forever_pruefen(api.blob_text(files[forever_pfad(k)]), k, now)
        except (ValueError, UnicodeDecodeError) as ex:
            log(f"Verlauf Märkte Forever: {k}: Tabelle verworfen ({ex}) – AHledger wie bisher.")
            continue
        if stand != e.get("stand"):
            log(f"Verlauf Märkte Forever: {k}: Stand im Vermerk passt nicht zur Tabelle – AHledger wie bisher.")
            continue
        out[k] = (stand, {i: t[:7] + (None,) for i, t in items.items()})   # Absatz noch nicht abgeglichen -> leer (wie unser Markt)
    return out


class VerlaufMaerkte:
    def __init__(self, api, log=print, clock=time.time):
        self.api, self.log, self.clock = api, log, clock

    def _zentral(self, jetzt: float) -> dict[str, tuple[int, dict, bytes]]:
        """{kennung: (Stand, Items, Tabelle)} der festen Märkte aus dem Zweig "maerkte" (geprüft)."""
        mhead = self.api.head(maerkte.ZWEIG)
        if not mhead:
            return {}
        mfiles = {e.get("path"): e.get("sha") for e in self.api.tree(mhead)}
        neu = {}
        for k in maerkte.FEST:
            sha = mfiles.get(f"{k}.txt")
            if not sha:
                continue
            body = self.api.blob_text(sha)
            try:
                stand, items = maerkte.pruefen(body, k, jetzt)
            except ValueError as e:
                self.log(f"Verlauf Märkte: {k}: Tabelle verworfen ({e}).")
                continue
            neu[k] = (int(stand), items, body)
        return neu

    def _index(self, k: str, files: dict) -> dict:
        index = {"format": 1, "markt": k, "staende": [], "bytes_tag": {}}
        if files.get(index_pfad(k)):
            try:
                index = json.loads(self.api.blob_text(files[index_pfad(k)]).decode("utf-8"))
            except ValueError:
                self.log(f"Verlauf Märkte: {k}: index.json unlesbar – neu begonnen.")
        if index.get("markt") != k:
            raise ValueError(f"index.json von {k} nennt einen anderen Markt")
        return index

    def _ablegen(self, k: str, stand: int, items: dict, art: str | None, files: dict, entries: dict, index: dict) -> bool:
        """Einen Stand in entries/index legen (art None = AHledger, sonst "forever"/"nachgetragen-forever"). False = Datei oder Tag schon da."""
        p = pfad(k, stand)
        tag = time.strftime("%Y-%m-%d", time.gmtime(stand))
        if p in entries or tag_pfad(k, tag) in files:
            return False
        datei = verlauf.stunden_datei(stand, items, (VON if art is None else f"{art}:") + k)
        entries[p] = self.api.blob(datei)
        index["staende"] = list(index.get("staende") or [])
        index["staende"].append([stand, len(items), len(datei)] + ([] if art is None else [art]))
        index["staende"].sort(key=lambda s: s[0])
        bt = index.setdefault("bytes_tag", {})
        bt[tag] = int(bt.get(tag) or 0) + len(datei)
        self.log(f"Verlauf Märkte: {k}: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC gesichert (von {art or 'ahledger'}, "
                 f"Items {len(items)}, {len(datei) // 1024} KB); heute {bt[tag] // 1024} KB")
        return True

    def _abschluss(self, k: str, files: dict, entries: dict, index: dict) -> None:
        alle = [int(s[0]) for s in index["staende"]]
        lk = verlauf.luecken(alle)
        index["luecken_zahl"] = len(lk)
        index["luecken"] = lk
        verd = self._verdichten(k, files, entries, max(alle))
        index["verdichtet_tage"] = sorted(set(index.get("verdichtet_tage") or []) | set(verd))
        entries[index_pfad(k)] = self.api.blob(json.dumps(index, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        self.log(f"Verlauf Märkte: {k}: Stände {len(alle)}, ausgefallene Stunden {len(lk)}" + (f", verdichtet {len(verd)} Tag(e)" if verd else ""))

    def _commit(self, head, files: dict, entries: dict, text: str) -> None:
        base = self.api.tree_of.get(head) if head else None
        tree = self.api.make_tree(entries, base=base, old=files if base else None)
        commit = self.api.commit(f"{text} (ohne Vorgänger)", tree)
        if head:
            self.api.set_ref(ZWEIG, commit)
        elif not self.api.create_ref(ZWEIG, commit):
            self.api.set_ref(ZWEIG, commit)

    def sichern(self) -> str:
        """Forever-Stände (Vorrang je Stunde), wartende AHledger-Stände entscheiden, neue AHledger-Stände aus dem Zweig "maerkte" ablegen oder warten
        lassen. Rückgabe: keine/vorhanden/wartet/gesichert. Ein Fehler im Forever-Teil hält AHledger nie auf."""
        jetzt = self.clock()
        try:
            fv = forever_lesen(self.api, jetzt, self.log)
        except Exception as e:  # noqa: BLE001
            self.log(f"Verlauf Märkte Forever: Fehler ({type(e).__name__}: {str(e)[:200]}) – AHledger wie bisher.")
            fv = {}
        zentral = self._zentral(jetzt)
        head = self.api.head(ZWEIG)
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)} if head else {}
        if not fv and not zentral and not any("/wartend/" in p for p in files):
            return "keine"
        entries = dict(files)
        gesichert, wartet = [], []
        for k in maerkte.FEST:
            wartende = sorted(p for p in files if p.startswith(f"{k}/wartend/") and p.endswith(".txt.gz"))
            f, z = fv.get(k), zentral.get(k)
            if not (f or z or wartende):
                continue
            index = self._index(k, files)
            neu = False
            g = f and verlauf.unvollstaendig(len(f[1]), blizzard_zahlen(index, f[0]))
            if g:                                                         # FOREVER-VOLL1: unvollständig -> wie ohne Forever (AHledger bleibt)
                self.log(f"Verlauf Märkte Forever: {k}: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(f[0]))} UTC unvollständig ({g}) – nicht abgelegt.")
                f = None
            if f and not stunde_hat(index, f[0], nur_blizzard=True):
                neu = self._ablegen(k, f[0], f[1], "forever", files, entries, index) or neu
            frisch = f is not None and jetzt - f[0] <= verlauf.FOREVER_FRISCH_S
            for p in wartende:
                try:
                    stand = int(p.rsplit("/", 1)[1][:-len(".txt.gz")])
                except ValueError:
                    entries.pop(p, None)
                    self.log(f"Verlauf Märkte: {k}: unlesbarer wartender Stand entfernt.")
                    continue
                if stunde_hat(index, stand, nur_blizzard=True):
                    entries.pop(p, None)
                    self.log(f"Verlauf Märkte: {k}: wartender Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC verworfen – Forever hat die Stunde.")
                    continue
                uebersprungen = f is not None and f[0] // 3600 > stand // 3600
                if uebersprungen or not frisch or jetzt - stand > verlauf.WARTEN_MAX_S:
                    try:
                        st2, items = maerkte.pruefen(gzip.decompress(self.api.blob_text(files[p])), k, jetzt)
                        neu = self._ablegen(k, st2, items, None, files, entries, index) or neu
                        self.log(f"Verlauf Märkte: {k}: wartender Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC abgelegt – "
                                 + ("Forever hat die Stunde übersprungen." if uebersprungen else "Forever nicht frisch." if not frisch else "Wartezeit um."))
                    except (ValueError, OSError, EOFError) as e:
                        self.log(f"Verlauf Märkte: {k}: wartender Stand verworfen ({e}).")
                    entries.pop(p, None)
            if z:
                stand, items, body = z
                if stunde_hat(index, stand, nur_blizzard=True):
                    pass                                                  # Forever hat Vorrang in dieser Stunde
                elif frisch and f[0] // 3600 <= stand // 3600:            # Forever-Stand dieser Stunde kann noch kommen -> warten
                    wp = wartend_pfad(k, stand)
                    if wp not in entries and pfad(k, stand) not in entries:
                        entries[wp] = self.api.blob(gzip.compress(body, mtime=0))
                        wartet.append(k)
                        self.log(f"Verlauf Märkte: {k}: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC wartet auf den Forever-Stand seiner Stunde.")
                else:
                    neu = self._ablegen(k, stand, items, None, files, entries, index) or neu
            if neu:
                self._abschluss(k, files, entries, index)
                gesichert.append(k)
        if entries == files:
            return "vorhanden"
        self._commit(head, files, entries, f"Verlauf weiterer Märkte: {len(gesichert)} Markt/Märkte neu, {len(wartet)} wartend")
        return "gesichert" if gesichert else "wartet" if wartet else "vorhanden"

    def nachtragen(self, k: str, staende: list[tuple[int, dict]]) -> dict:
        """einspielen.py: Forever-Rohstände eines festen Markts nachtragen – NUR in UTC-Stunden ohne Stand (Historie zählt nicht), nie überschreiben.
        EIN Commit. Rückgabe {"gesichert", "vorhanden", "vorher": [Lücken], "nachher": [Lücken]}."""
        if k not in maerkte.FEST:
            raise ValueError(f"{k} ist kein fester Markt")
        head = self.api.head(ZWEIG)
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)} if head else {}
        index = self._index(k, files)
        vorher = list(index.get("luecken") or [])
        entries = dict(files)
        zahl = {"gesichert": 0, "vorhanden": 0, "unvollstaendig": 0}
        for stand, items in sorted(staende, key=lambda x: x[0]):
            g = verlauf.unvollstaendig(len(items), [len(i) for t, i in staende if t != stand and abs(t - stand) <= 86400])   # FOREVER-VOLL1
            if g:
                zahl["unvollstaendig"] += 1
                self.log(f"Verlauf Märkte: {k}: Rohstand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC unvollständig ({g}) – nicht nachgetragen.")
            elif stunde_hat(index, stand) or not self._ablegen(k, stand, items, "nachgetragen-forever", files, entries, index):
                zahl["vorhanden"] += 1
            else:
                zahl["gesichert"] += 1
        if not zahl["gesichert"]:
            return dict(zahl, vorher=vorher, nachher=vorher)
        self._abschluss(k, files, entries, index)
        self._commit(head, files, entries, f"Verlauf weiterer Märkte: {zahl['gesichert']} Forever-Stände {k} nachgetragen")
        return dict(zahl, vorher=vorher, nachher=list(index["luecken"]))

    def _verdichten(self, k: str, files: dict, entries: dict, neuester: int) -> list[str]:
        """Wie verlauf.Verlauf._verdichten, nur im Ordner des Markts <k> (andere Märkte unberührt). FOREVER-MAERKTE1: mit Quelle je Item (f/z/g)."""
        grenze = time.strftime("%Y-%m-%d", time.gmtime(neuester - verlauf.STUNDEN_TAGE * 86400))
        vor = f"{k}/stunden/"
        tage: dict[str, list[str]] = {}
        for f in files:
            if f.startswith(vor) and f.endswith(".csv.gz") and f[len(vor):len(vor) + 10] < grenze:
                tage.setdefault(f[len(vor):len(vor) + 10], []).append(f)
        fertig = []
        for tag, pfade in sorted(tage.items()):
            stunden = []
            for q in sorted(pfade):
                data = self.api.blob_text(files[q])
                stunden.append(lies(data, k) + ("f" if ist_blizzard(data) else "z",))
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
