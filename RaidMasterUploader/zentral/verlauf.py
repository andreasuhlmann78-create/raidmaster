"""UP-FREMD-VERLAUF (Entscheid des Nutzers 03.12.2026 19:41, Vorrang laut Supervisor 04.12. 06:40): Preisverlauf aus den AHledger-Tabellen im
PRIVATEN Daten-Repo, Zweig "verlauf". Läuft nur im zentralen Job (GitHub Actions), nie im Uploader, nie in raidmaster/Discord.

Regeln (Plan berichte/RaidMaster/2026-12-03-2005 Teil A + Fassung 2 Abschnitt 0, angenommen):
  * KEIN Abruf bei AHledger: gelesen wird nur die geteilte Tabelle im Zweig "ahledger" – egal, wer sie geholt hat (zentral ODER ein Uploader
    als Reserve; Hinweis Supervisor 06:40: jeder neue Stand = 1 Datei). zentral.run sichert VOR und NACH dem eigenen Schritt, damit ein Stand
    eines Uploaders nicht vom nächsten zentralen Abruf überschrieben wird, bevor er gesichert ist.
  * Je AHledger-Stand EINE Datei "verlauf/<JJJJ-MM-TT>/<HHMM>.csv.gz" (UTC-Zeit des Stands aus dem Tabellenkopf), einmal geschrieben, nie
    geändert. Gleicher Stand (304, "aktuell") -> nichts geschrieben.
    Inhalt: Kopf "GSVERLAUF1|<Stand>|<Zeilen>|id:minBuyout:median:menge:absatzx10|von=<von>", danach je Item eine Zeile. Die Felder kommen
    nach POSITION aus fremd.parse_table (Tabellenfeld 2 = median, Feld 3 = minBuyout, Feld 4 = menge, Feld 9 = absatz×10) – Hinweis 03.12. 21:05.
  * Zweig "verlauf": jeder Lauf ein Commit OHNE Vorgänger; bestehende Dateien bleiben per Prüfwert im Baum (nur Unterschiede an GitHub).
  * "verlauf/index.json": alle Stände (Zeit, von, Items) und die ausgefallenen Stunden (UTC-Stunden ohne Stand zwischen erstem und neuestem
    Stand – Auflage Zeitplan 05:20: "jede ausgefallene Stunde zählen").
  * Älter als 30 Tage (gemessen am neuesten Stand): die Stundendateien eines Tages werden zu "verlauf-tage/<JJJJ-MM-TT>.csv.gz" verdichtet
    (je Item: Median/Min/Max minBuyout, Median/Q25/Q75 median, letzte Menge, Mittel absatz×10, Zahl Stände) und danach aus dem Baum entfernt.
  * Ausgabe ins Protokoll: nur Zeiten und Zahlen, nie Tabelleninhalt.

VERLAUF-FOREVER1 (unser Markt): je UTC-Stunde zuerst der Forever-Stand (eigene Preistabelle, Daten-Repo-Zweig "forever", von = "forever"), die
Zentral-Tabelle nur, wenn Forever für diese Stunde fehlt. Weil der Forever-Stand einer Stunde erst nach dem Stunden-Job ankommt, WARTET ein neuer
Zentral-Stand ("verlauf-wartend/" im Zweig "verlauf"), solange Forever frisch ist: abgelegt wird er, wenn Forever seine Stunde übersprungen hat oder
nach WARTEN_MAX_S; verworfen, sobald die Stunde einen Forever-Stand hat. Forever aus/fehlt/älter als FOREVER_FRISCH_S -> Zentral sofort wie bisher.
Feldabbildung nach Position wie fremd.parse_table (Forever: Marktpreis = median_stueck; Absatz leer, da noch nicht abgeglichen). Nie etwas überschreiben.
VERLAUF-DB1 (Aufbewahrung Forever-Daten): Blizzard-Stände (von "forever", "nachgetragen-forever") gehen wie Zentral-Stände in die dauerhaften
Tageswerte. Je Tageswert wird die Quelle vermerkt (letzte Spalte "quelle": f = nur Forever-Stände, z = nur Zentral-Stände, g = gemischt) und im Kopf
die Zahl der Stände je Art ("quelle=f<n>,z<m>").
"""
from __future__ import annotations

import calendar
import gzip
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import fremd  # noqa: E402
sys.path.insert(0, HERE)
import aktivitaet  # noqa: E402

BRANCH = "verlauf"
INDEX = "verlauf/index.json"
STUNDEN = "verlauf/"
TAGE = "verlauf-tage/"
KOPF = "GSVERLAUF1"
FELDER = "id:minBuyout:median:menge:absatzx10"
FELDER9 = FELDER + ":med7:med30:tief30:hoch30"   # AHL-HIST1/Supervisor 05.12. 19:30: ab Fassung 2 ALLE Felder (Nutzer 19:03); neue Werte HINTEN
TAGE_FELDER = "id:mb_median:mb_min:mb_max:med_median:med_q25:med_q75:menge_letzt:absatzx10_mittel:n"
# FOREVER-VOLL1 (23.12.): zweites Netz gegen unvollständige Blizzard-Stände (das erste: forever.py je Art). Gemessen an 600+ Blizzard-Ständen aller 8 Märkte:
# unvollständig 19 % bzw. 70–82 % der Items, vollständig >= 90 % des Medians der Blizzard-Stände der 24 Std. davor.
VOLL_ANTEIL = 0.85
VOLL_VERGLEICH = 6
TAGE_FELDER_Q = TAGE_FELDER + ":quelle"   # VERLAUF-DB1: mit Quelle je Tageswert; seit FOREVER-MAERKTE1 auch die weiteren Märkte
STUNDEN_TAGE = 30                    # so viele Tage bleiben die Stundendateien (danach Tageswerte)
WARTEND = "verlauf-wartend/"
HISTORIE = "verlauf-historie/"       # VERLAUF-HISTORIE1: nachgetragene Stände aus der AHledger-Historie – EIGENER Ordner, damit kein bisheriger Leser
                                     # (Gehirn, Training, Schiedsrichter, eigen, Aktivität: alle lesen nur "verlauf/") sie ungewollt mitzählt
HISTORIE_VON = "nachgetragen-historie"
HISTORIE_TAGE = "verlauf-historie-tage/"   # VERLAUF-DB1 b): Historie-Stände nach 30 Tagen als EIGENE Tageswerte (Quelle h), getrennt wie die Stunden
FOREVER_FRISCH_S = 3 * 3600          # Forever gilt als laufend, solange sein neuester Stand höchstens so alt ist
WARTEN_MAX_S = 3 * 3600              # spätestens dann wird ein wartender Zentral-Stand abgelegt
WARN_BYTES = 150 * 1024 * 1024       # Plan A4: darüber Meldung (Verdichtung auf Wochen erst bei Bedarf bauen)


def _z(v) -> str:
    return "" if v is None else str(int(v))


def pfad(stand: int) -> str:
    return STUNDEN + time.strftime("%Y-%m-%d/%H%M", time.gmtime(stand)) + ".csv.gz"


def stunden_datei(stand: int, items: dict, von: str) -> bytes:
    """items wie fremd.parse_table: {id: (median, minBuyout, menge, med7, med30, tief30, hoch30, absatz_x10)} – Positionen, nicht Namen."""
    lines = [f"{KOPF}|{stand}|{len(items)}|{FELDER9}|von={von}"]
    for iid in sorted(items):
        t = items[iid]
        lines.append(f"{iid}:{_z(t[1])}:{_z(t[0])}:{_z(t[2])}:{_z(t[7])}:{_z(t[3])}:{_z(t[4])}:{_z(t[5])}:{_z(t[6])}")
    return gzip.compress(("\n".join(lines) + "\n").encode("ascii"), mtime=0)


def lies_stunde(data: bytes, voll: bool = False) -> tuple[int, dict[int, tuple]]:
    """(Stand, {id: (minBuyout, median, menge, absatzx10)}) aus einer Stundendatei (alte mit 5 oder neue mit 9 Feldern).
    voll=True: (minBuyout, median, menge, absatzx10, med7, med30, tief30, hoch30) – bei alten Dateien die letzten 4 None."""
    text = gzip.decompress(data).decode("ascii").split("\n")
    kopf = text[0].split("|")
    if kopf[0] != KOPF or kopf[3] not in (FELDER, FELDER9):
        raise ValueError("Kopf der Stundendatei ungültig")
    n = kopf[3].count(":")
    out = {}
    for row in text[1:]:
        if row:
            f = row.split(":")
            if len(f) != n + 1:
                raise ValueError("Zeile der Stundendatei ungültig")
            t = tuple(int(x) if x != "" else None for x in f[1:])
            out[int(f[0])] = (t + (None,) * (8 - len(t))) if voll else t[:4]
    if len(out) != int(kopf[2]):
        raise ValueError("Zeilenzahl der Stundendatei falsch")
    return int(kopf[1]), out


BLIZZARD_VON = ("forever", "nachgetragen-forever")


def ist_blizzard(data: bytes) -> bool:
    """Stundendatei aus Blizzard-Daten? (Kopf "…|von=forever" bzw. "…|von=nachgetragen-forever")."""
    kopf = gzip.decompress(data).split(b"\n", 1)[0].decode("ascii", "replace")
    return kopf.rsplit("|von=", 1)[-1] in BLIZZARD_VON if "|von=" in kopf else False


def _median(vals: list[int]) -> int:
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2] + 1) // 2      # halbe aufrunden (nicht Banker-Rundung)


def _rang(vals: list[int], q: float) -> int:
    s = sorted(vals)
    return s[max(0, math.ceil(q * len(s)) - 1)]                      # nächster Rang wie fremd._quantile


def _art(x) -> str:
    """Quelle eines Stands für die Tageswerte: True/"f" = Blizzard (forever), False/"z" = Zentral/Uploader, "h" = AHledger-Historie."""
    return x if isinstance(x, str) else ("f" if x else "z")


def tages_datei(tag: str, stunden: list[tuple]) -> bytes:
    """Tageswerte aus allen Stundendateien eines Tages (Liste (Stand, Zeilen) oder (Stand, Zeilen, Quelle), beliebige Reihenfolge).
    Mit der Quelle (VERLAUF-DB1: bool blizzard oder "f"/"z"/"h") kommt je Item die Quelle dazu (f/z/h, mehrere = g) und im Kopf
    "quelle=f<n>,z<m>" (Historie-Tageswerte: "quelle=h<k>"); ohne Quelle genau wie bisher."""
    mit_q = bool(stunden) and all(len(x) == 3 for x in stunden)
    stunden = sorted(stunden, key=lambda x: x[0])
    ids = sorted({i for x in stunden for i in x[1]})
    if mit_q:
        zahl = {a: sum(1 for x in stunden if _art(x[2]) == a) for a in ("f", "z", "h")}
        teil = ",".join(f"{a}{n}" for a, n in zahl.items() if n or a in ("f", "z") and not zahl["h"])
        lines = [f"{KOPF}-TAG|{tag}|{len(ids)}|{TAGE_FELDER_Q}|staende={len(stunden)}|quelle={teil}"]
    else:
        lines = [f"{KOPF}-TAG|{tag}|{len(ids)}|{TAGE_FELDER}|staende={len(stunden)}"]
    for iid in ids:
        werte = [x[1][iid] for x in stunden if iid in x[1]]
        mb = [w[0] for w in werte if w[0] is not None]
        md = [w[1] for w in werte if w[1] is not None]
        menge = next((w[2] for w in reversed(werte) if w[2] is not None), None)
        ab = [w[3] for w in werte if w[3] is not None]
        lines.append(":".join([str(iid),
                               _z(_median(mb)) if mb else "", _z(min(mb)) if mb else "", _z(max(mb)) if mb else "",
                               _z(_median(md)) if md else "", _z(_rang(md, 0.25)) if md else "", _z(_rang(md, 0.75)) if md else "",
                               _z(menge), _z(round(sum(ab) / len(ab))) if ab else "", str(len(werte))]
                              + ([_quelle({_art(x[2]) for x in stunden if iid in x[1]})] if mit_q else [])))
    return gzip.compress(("\n".join(lines) + "\n").encode("ascii"), mtime=0)


def _quelle(arten: set) -> str:
    return "g" if len(arten) > 1 else next(iter(arten))


def unvollstaendig(n: int, vergleich: list[int]) -> str | None:
    """FOREVER-VOLL1: Grund, wenn ein Blizzard-Stand mit n Items weniger als VOLL_ANTEIL des Medians der Vergleichs-Stände hat (erst ab VOLL_VERGLEICH)."""
    if len(vergleich) < VOLL_VERGLEICH:
        return None
    m = _median(sorted(vergleich))
    return f"{n} Items < {int(VOLL_ANTEIL * 100)} % von {int(m)}" if n < VOLL_ANTEIL * m else None


def luecken(staende: list[int]) -> list[int]:
    """UTC-Stunden (Beginn als Unixzeit) zwischen erstem und neuestem Stand, in denen KEIN Stand liegt."""
    if not staende:
        return []
    have = {s // 3600 for s in staende}
    return [h * 3600 for h in range(min(have), max(have) + 1) if h not in have]


class Verlauf:
    def __init__(self, api, log=print, clock=time.time):
        self.api, self.log, self.clock = api, log, clock

    def sichern(self) -> str:
        """Ein Schritt: Forever-Stand (falls neu in seiner Stunde), wartende Zentral-Stände entscheiden, dann den Stand im Zweig "ahledger".
        Rückgabe (Zentral): keine/vorhanden/gesichert/verworfen/wartet. Ein Fehler im Forever-Teil hält das Sichern der Zentral-Tabelle nie auf."""
        jetzt = self.clock()
        fv = None
        try:
            fv = self._forever(jetzt)
            g = fv and unvollstaendig(len(fv[1]), self._blizzard_zahlen(fv[0]))
            if g:
                self.log(f"Verlauf Forever: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(fv[0]))} UTC unvollständig ({g}) – nicht abgelegt, Zentral wie bisher.")
                fv = None
            if fv and not self._stunde_hat(fv[0], "forever"):
                # Absatz der Forever-Tabelle ist noch nicht abgeglichen (wie im Uploader) -> im Verlauf leer
                self.ablegen(fv[0], {i: t[:7] + (None,) for i, t in fv[1].items()}, "forever", fv[0])
        except Exception as e:  # noqa: BLE001
            self.log(f"Verlauf Forever: Fehler ({type(e).__name__}: {str(e)[:200]}) – Zentral wie bisher.")
            fv = None
        frisch = fv is not None and jetzt - fv[0] <= FOREVER_FRISCH_S
        self._wartende(fv, frisch, jetzt)
        meta, tsha = fremd.Shared(self.api, "verlauf").read()
        if not tsha:
            return "keine"
        body = self.api.blob_text(tsha)
        try:
            stand, items = fremd.parse_table(body, jetzt)
        except ValueError as e:
            self.log(f"Verlauf: geteilte Tabelle verworfen ({e}) – nichts gesichert.")
            return "verworfen"
        von, geholt = str(meta.get("von") or "?"), int(meta.get("geholt") or 0)
        if self._stunde_hat(stand, "forever"):
            return "vorhanden"                                            # Forever hat Vorrang in dieser Stunde
        if frisch and fv[0] // 3600 <= stand // 3600:                     # Forever-Stand dieser Stunde kann noch kommen -> warten
            return self._warten(stand, body, von, geholt)
        return self.ablegen(stand, items, von, geholt)

    # -- VERLAUF-FOREVER1 ---------------------------------------------------------------------------------------------------------------
    def _forever(self, jetzt: float) -> tuple[int, dict] | None:
        """(Stand, Items) aus dem Daten-Repo-Zweig "forever" – nur aktiv, richtiger Markt, Stand im Vermerk = Tabelle; sonst None."""
        head = self.api.head(fremd.FOREVER_ZWEIG)
        if not head:
            return None
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)}
        if not files.get(fremd.FOREVER_TXT) or not files.get(fremd.FOREVER_META):
            return None
        try:
            meta = json.loads(self.api.blob_text(files[fremd.FOREVER_META]).decode("utf-8"))
            if not isinstance(meta, dict) or not meta.get("aktiv") or meta.get("markt") != fremd.KOPF_MARKT:
                return None
            stand, items = fremd.forever_parse(self.api.blob_text(files[fremd.FOREVER_TXT]), jetzt)
        except (ValueError, UnicodeDecodeError) as e:
            self.log(f"Verlauf Forever: Tabelle verworfen ({e}) – Zentral wie bisher.")
            return None
        if stand != meta.get("stand"):
            self.log("Verlauf Forever: Stand im Vermerk passt nicht zur Tabelle – Zentral wie bisher.")
            return None
        return stand, items

    def _index(self) -> tuple[str | None, dict, dict]:
        head = self.api.head(BRANCH)
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)} if head else {}
        try:
            index = json.loads(self.api.blob_text(files[INDEX]).decode("utf-8")) if files.get(INDEX) else {}
        except ValueError:
            index = {}
        return head, files, index

    def _blizzard_zahlen(self, stand: int) -> list[int]:
        """Item-Zahlen der Blizzard-Stände (forever/nachgetragen-forever) in [stand − 24 Std., stand) – Vergleich für FOREVER-VOLL1."""
        _h, _f, index = self._index()
        return [int(s[3]) for s in index.get("staende") or []
                if str(s[1]).endswith("forever") and int(stand) - 86400 <= int(s[0]) < int(stand) and len(s) > 3 and s[3]]

    def _stunde_hat(self, stand: int, von: str | None = None, ohne_historie: bool = False) -> bool:
        """Hat die UTC-Stunde von stand schon einen Stand (mit dieser Art, wenn von angegeben)? Art "nachgetragen-forever" zählt als forever.
        ohne_historie: Stände "nachgetragen-historie" zählen nicht (Rang: Blizzard/Zentral/Uploader vor Historie)."""
        _h, _f, index = self._index()
        h = int(stand) // 3600
        return any(int(s[0]) // 3600 == h and (von is None or str(s[1]).endswith(von)) and not (ohne_historie and s[1] == HISTORIE_VON)
                   for s in index.get("staende") or [])

    def _baum(self, dazu: dict, weg: set, text: str):
        head, files, _i = self._index()
        entries = {k: v for k, v in files.items() if k not in weg}
        for k, data in dazu.items():
            entries[k] = self.api.blob(data)
        base = self.api.tree_of.get(head) if head else None
        tree = self.api.make_tree(entries, base=base, old=files if base else None)
        commit = self.api.commit(f"Verlauf: {text} (ohne Vorgänger)", tree)
        if head:
            self.api.set_ref(BRANCH, commit)
        elif not self.api.create_ref(BRANCH, commit):
            self.api.set_ref(BRANCH, commit)

    def _warten(self, stand: int, body: bytes, von: str, geholt: int) -> str:
        _h, files, _i = self._index()
        p = f"{WARTEND}{int(stand)}-{''.join(c for c in von if c.isalnum())[:20] or 'x'}-{int(geholt)}.txt.gz"
        if p in files or pfad(stand) in files:
            return "wartet"
        self._baum({p: gzip.compress(body, mtime=0)}, set(), f"Zentral-Stand {time.strftime('%Y-%m-%d %H:%M', time.gmtime(stand))} UTC wartet")
        self.log(f"Verlauf: Zentral-Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC wartet auf den Forever-Stand seiner Stunde.")
        return "wartet"

    def _wartende(self, fv, frisch: bool, jetzt: float) -> None:
        """Wartende Zentral-Stände entscheiden: Stunde hat Forever -> verwerfen; Forever hat die Stunde übersprungen, Forever nicht frisch
        oder älter als WARTEN_MAX_S -> ablegen (von wie beim Abruf). Sonst weiter warten."""
        _h, files, _i = self._index()
        for p in sorted(k for k in files if k.startswith(WARTEND)):
            name = p[len(WARTEND):-len(".txt.gz")]
            try:
                stand_s, von, geholt_s = name.split("-")
                stand, geholt = int(stand_s), int(geholt_s)
            except ValueError:
                self._baum({}, {p}, "unlesbarer wartender Stand entfernt")
                continue
            if self._stunde_hat(stand, "forever"):
                self._baum({}, {p}, "wartender Zentral-Stand verworfen (Forever da)")
                self.log(f"Verlauf: wartender Zentral-Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC verworfen – Forever hat die Stunde.")
                continue
            uebersprungen = fv is not None and fv[0] // 3600 > stand // 3600
            if uebersprungen or not frisch or jetzt - stand > WARTEN_MAX_S:
                try:
                    st2, items = fremd.parse_table(gzip.decompress(self.api.blob_text(files[p])), jetzt)
                    self.ablegen(st2, items, von, geholt)
                    self.log(f"Verlauf: wartender Zentral-Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC abgelegt – "
                             + ("Forever hat die Stunde übersprungen." if uebersprungen else "Forever nicht frisch." if not frisch else "Wartezeit um."))
                except ValueError as e:
                    self.log(f"Verlauf: wartender Zentral-Stand verworfen ({e}).")
                self._baum({}, {p}, "wartender Zentral-Stand erledigt")

    def ablegen(self, stand: int, items: dict, von: str, geholt: int = 0) -> str:
        """Einen geprüften Stand (fremd.parse_table) in den Zweig "verlauf" legen, falls es seine Datei noch nicht gibt.
        Rückgabe vorhanden/gesichert. Genutzt vom stündlichen Lauf (sichern) und vom einmaligen Nachtragen (einspielen.py)."""
        head = self.api.head(BRANCH)
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)} if head else {}
        p = pfad(stand)
        if p in files:
            return "vorhanden"
        if f"{TAGE}{p[len(STUNDEN):len(STUNDEN) + 10]}.csv.gz" in files:  # Tag schon verdichtet -> Tageswerte nie überschreiben
            self.log(f"Verlauf: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC zu alt (Tag schon verdichtet) – nicht abgelegt.")
            return "vorhanden"
        index = {"format": 1, "staende": []}
        if files.get(INDEX):
            try:
                index = json.loads(self.api.blob_text(files[INDEX]).decode("utf-8"))
            except ValueError:
                self.log("Verlauf: index.json unlesbar – wird aus den Dateien neu aufgebaut.")
                index = {"format": 1, "staende": []}
        bekannt = {int(s[0]) for s in index.get("staende") or []}
        # Index muss alle vorhandenen Stundendateien kennen (z. B. nach unlesbarem Index) – fehlende ohne von/geholt nachtragen
        for f in files:
            if f.startswith(STUNDEN) and f.endswith(".csv.gz"):
                t = calendar.timegm(time.strptime(f[len(STUNDEN):-7], "%Y-%m-%d/%H%M"))
                if not any(t <= s < t + 60 for s in bekannt):
                    index["staende"].append([t, "?", 0, 0])
                    bekannt.add(t)
        index["staende"].append([int(stand), von, int(geholt), len(items)])
        index["staende"].sort(key=lambda s: s[0])
        entries = dict(files)
        entries[p] = self.api.blob(stunden_datei(stand, items, von))
        try:                                                              # Befund AKT-1: die Auswertung darf das Sichern nie stoppen
            akt = self._aktivitaet(files, entries, index, stand, items)
        except Exception as e:  # noqa: BLE001
            entries.pop(aktivitaet.DATEI, None)
            if files.get(aktivitaet.DATEI):
                entries[aktivitaet.DATEI] = files[aktivitaet.DATEI]          # aktivitaet.json unverändert lassen
            self.log(f"Aktivität: Fehler ({type(e).__name__}: {str(e)[:200]}) – Stand trotzdem gesichert.")
            akt = {}
        unpl = None
        try:                                                              # Plausibilität – stoppt das Sichern ebenfalls nie
            unpl = self._unplausibel(files, entries, stand, items)
        except Exception as e:  # noqa: BLE001
            entries.pop(aktivitaet.UNPLAUSIBEL, None)
            if files.get(aktivitaet.UNPLAUSIBEL):
                entries[aktivitaet.UNPLAUSIBEL] = files[aktivitaet.UNPLAUSIBEL]
            self.log(f"Plausibilität: Fehler ({type(e).__name__}: {str(e)[:200]}) – Stand trotzdem gesichert.")
        alle = [int(s[0]) for s in index["staende"]]
        verdichtet = self._verdichten(files, entries, max(alle))          # Frist ab dem NEUESTEN Stand (Nachtragen alter Stände)
        lk = luecken(alle)
        index["luecken"] = lk
        index["luecken_zahl"] = len(lk)
        index["verdichtet_tage"] = sorted(set(index.get("verdichtet_tage") or []) | set(verdichtet))
        entries[INDEX] = self.api.blob(json.dumps(index, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        base = self.api.tree_of.get(head) if head else None
        tree = self.api.make_tree(entries, base=base, old=files if base else None)
        commit = self.api.commit(f"Verlauf: Stand {time.strftime('%Y-%m-%d %H:%M', time.gmtime(stand))} UTC (ohne Vorgänger)", tree)
        if head:
            self.api.set_ref(BRANCH, commit)
        elif not self.api.create_ref(BRANCH, commit):
            self.api.set_ref(BRANCH, commit)
        groesse = sum(int(e.get("size") or 0) for e in self.api.tree(commit))
        if unpl is not None:
            self.log(f"Plausibilität: {unpl} Item(s) mit minBuyout ÷ med7 > {aktivitaet.UNPLAUSIBEL_HOCH:g} oder < {aktivitaet.UNPLAUSIBEL_TIEF:g} "
                     "(nicht in Preis-Kennzahlen)")
        if akt.get("abgang_h") is not None:
            self.log(f"Aktivität: Zugänge {akt['zugang_h']}/Std., Abgänge {akt['abgang_h']}/Std. über {akt['dt_min']} Min., "
                     f"Abgang ÷ AHledger-Absatz {akt['abgang_zu_absatz']}, Stück im AH {akt['menge']}")
        self.log(f"Verlauf: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(stand))} UTC gesichert (von {von}, Items {len(items)}); "
                 f"Stände {len(alle)}, ausgefallene Stunden {len(lk)}" + (f", verdichtet {len(verdichtet)} Tag(e)" if verdichtet else "")
                 + f", Grösse {groesse / 1048576:.1f} MB")
        if groesse > WARN_BYTES:
            self.log(f"Verlauf: Zweig über {WARN_BYTES // 1048576} MB – Verdichtung auf Wochenwerte nötig (Plan A4).")
        return "gesichert"

    def _aktivitaet(self, files: dict, entries: dict, index: dict, stand: int, items: dict) -> dict:
        """UP-AUSWERTUNG1 (erster Teil): Zeile dieses Stands gegen den Vorgänger + Zeile des Nachfolgers neu (aktivitaet.py)."""
        neu = {iid: (t[1], t[0], t[2], t[7]) for iid, t in items.items()}   # wie lies_stunde: minBuyout, median, menge, absatzx10
        cache = {stand: neu}

        def rows(t):
            if t not in cache:
                sha = entries.get(pfad(t))
                cache[t] = lies_stunde(self.api.blob_text(sha))[1] if sha else None
            return cache[t]

        staende = sorted({int(x[0]) for x in index["staende"]})   # Historie-Stände haben keine Datei in "verlauf/" -> rows None -> keine Aktivität
        unv = {int(x) for x in index.get("unvollstaendig") or []}
        alt: dict = {}
        if files.get(aktivitaet.DATEI):
            try:
                alt = {int(z["stand"]): z for z in json.loads(self.api.blob_text(files[aktivitaet.DATEI]).decode("utf-8"))["staende"]}
            except (ValueError, KeyError, TypeError):
                self.log("Aktivität: aktivitaet.json unlesbar – neu begonnen.")

        def vorgaenger(t):
            """AKT-3: neuester VOLLSTÄNDIGE Stand vor t, dessen Stundendatei noch da ist."""
            for v in reversed([x for x in staende if x < t]):
                if v not in unv and rows(v) is not None:
                    return v
            return None

        def rechne(t):
            v = vorgaenger(t)
            vr = rows(v) if v is not None else None
            alt[t] = aktivitaet.zeile(t, rows(t), v if vr is not None else None, vr)
            if alt[t].get("unvollstaendig"):
                unv.add(t)
            else:
                unv.discard(t)

        rechne(int(stand))
        z = alt[int(stand)]
        # Nachfolger neu (ihr Vorgänger kann sich geändert haben) – bis einschliesslich des ersten vollständigen; dahinter ändert sich nichts.
        for t in [x for x in staende if x > int(stand)]:
            if rows(t) is None:
                continue
            rechne(t)
            if t not in unv:
                break
        # Befund AKT-2: Stände ohne Zeile (z. B. vor dem Einsatz von aktivitaet.py eingetragen) aus den Stundendateien nachrechnen. Stände ohne
        # Datei (Tag verdichtet) bleiben ohne Zeile – kein Lesen nötig, keine Kosten.
        nach_gerechnet = 0
        for t in staende:
            if t in alt or rows(t) is None:
                continue
            rechne(t)
            nach_gerechnet += 1
        if nach_gerechnet:
            self.log(f"Aktivität: {nach_gerechnet} Stand/Stände ohne Zeile nachgerechnet.")
        index["unvollstaendig"] = sorted(unv)
        if z.get("unvollstaendig"):
            self.log(f"Aktivität: Stand unvollständig ({z['items']} Items, Vorgänger {len(rows(z['vor']))}) – zählt nicht als Vorgänger.")
        doc = {"format": 1, "felder": "siehe zentral/aktivitaet.py", "staende": [alt[k] for k in sorted(alt)]}
        entries[aktivitaet.DATEI] = self.api.blob(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        return z

    def _unplausibel(self, files: dict, entries: dict, stand: int, items: dict) -> int:
        """IDs der unplausiblen Items dieses Stands in auswertung/unplausibel.json (neueste UNPLAUSIBEL_STAENDE Stände). Rückgabe: Anzahl."""
        ids = aktivitaet.unplausibel(items)
        doc = {"format": 1, "regel": f"minBuyout/med7 > {aktivitaet.UNPLAUSIBEL_HOCH:g} oder < {aktivitaet.UNPLAUSIBEL_TIEF:g}", "staende": {}}
        if files.get(aktivitaet.UNPLAUSIBEL):
            try:
                doc["staende"] = json.loads(self.api.blob_text(files[aktivitaet.UNPLAUSIBEL]).decode("utf-8"))["staende"]
            except (ValueError, KeyError, TypeError):
                self.log("Plausibilität: unplausibel.json unlesbar – neu begonnen.")
        doc["staende"][str(int(stand))] = ids
        for k in sorted(doc["staende"], key=int)[:-aktivitaet.UNPLAUSIBEL_STAENDE]:
            del doc["staende"][k]
        entries[aktivitaet.UNPLAUSIBEL] = self.api.blob(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        return len(ids)

    def _verdichten(self, files: dict, entries: dict, neuester: int) -> list[str]:
        """Tage, die ganz älter als STUNDEN_TAGE Tage vor dem neuesten Stand sind -> Tageswerte; Stundendateien aus dem Baum."""
        grenze = time.strftime("%Y-%m-%d", time.gmtime(neuester - STUNDEN_TAGE * 86400))
        tage: dict[str, list[str]] = {}
        for f in files:
            if f.startswith(STUNDEN) and f.endswith(".csv.gz"):
                tag = f[len(STUNDEN):len(STUNDEN) + 10]
                if tag < grenze:
                    tage.setdefault(tag, []).append(f)
        fertig = []
        for tag, pfade in sorted(tage.items()):
            stunden = []
            for q in sorted(pfade):
                data = self.api.blob_text(files[q])
                st, rows = lies_stunde(data)
                stunden.append((st, rows, ist_blizzard(data)))             # VERLAUF-DB1: alle Stände, Quelle je Tageswert vermerkt
            if stunden:
                entries[f"{TAGE}{tag}.csv.gz"] = self.api.blob(tages_datei(tag, stunden))
            for q in pfade:
                entries.pop(q, None)
            fertig.append(tag)
        # VERLAUF-DB1 b): Historie-Stände (eigener Ordner) ebenso nach STUNDEN_TAGE Tagen -> eigene Tageswerte mit Quelle "h", nie mit den übrigen gemischt
        htage: dict[str, list[str]] = {}
        for f in files:
            if f.startswith(HISTORIE) and f.endswith(".csv.gz") and f[len(HISTORIE):len(HISTORIE) + 10] < grenze:
                htage.setdefault(f[len(HISTORIE):len(HISTORIE) + 10], []).append(f)
        for tag, pfade in sorted(htage.items()):
            ziel = f"{HISTORIE_TAGE}{tag}.csv.gz"
            if ziel not in files:                                           # nie überschreiben
                stunden = [lies_stunde(self.api.blob_text(files[q])) + ("h",) for q in sorted(pfade)]
                entries[ziel] = self.api.blob(tages_datei(tag, stunden))
            for q in pfade:
                entries.pop(q, None)
        return fertig
