"""ARCHIV-UPLOADER1 (Uploader 2.3.47; Plan berichte/RaidMaster/2026-12-19-1008, angenommen Supervisor 19.12. 10:20) – dient AHSentinel DATEN-ARCHIV1.

Der Uploader sichert die Buchungs-Listen aus AHSentinel.lua dauerhaft in ein EIGENES PRIVATES Repo (Archiv), damit nichts verloren geht, wenn das
Addon alte Einträge kappt: AHSentinelDB.ledger.entries, AHSentinelDB.books.log, AHSentinelDB.deLog.

Regeln:
  * Schlüssel: archiv_config.json neben dem Uploader {"repo": "<Besitzer>/<Name>", "token": "…"} – nur über Archiv-einrichten.bat (prüft VOR dem
    Speichern: Form, Zugriff, privat, Schreiben). uploader_config.json und daten_config.json bleiben unberührt. Ohne Datei: still aus, EIN Hinweis je Start.
  * Ohne Namen – WHITELIST: je Liste nur die Felder in FELDER; alles andere entfällt und wird nur GEZÄHLT. ledger.player und ledger.name sind nie dabei.
    Arten: z = Zahl (wahr/falsch -> 1/0), k = Kürzel ^[a-z0-9_]{1,12}$, s = Zahlenkette ^[0-9:#.-]{1,40}$, h = eigene Figur -> 8 Zeichen
    sha256(Konto + "|" + Wert), t = Tabelle NUR aus Zahlen und Kürzel-Schlüsseln (Auflage 1), Form {1,{11137,2}} bzw. {amount=880,qty=88}.
    Ein Wert, der seiner Art nicht genügt, entfällt (gezählt) – nie ein Text im Archiv.
  * Ohne Doppelte, nie löschen: Schlüssel je Eintrag (n, wenn AHS ihn liefert; sonst wie Plan AHS 2 + Vorkommen bei gleichem Schlüssel in der Datei).
    Je Tag (UTC aus t) eine Datei <spiel>/<konto>/<liste>/<JJJJ-MM>/<JJJJ-MM-TT>.csv.gz; Mischen = Vereinigung, gleicher Schlüssel -> neuerer Stand.
    Kappung im Addon löscht im Archiv nie. Gleiche Eingabe -> gleiche Bytes -> kein Commit.
  * Ein Commit je Lauf MIT Vorgänger (Verlauf bleibt), Zweig nur vorspulen (force=False). Scheitert das (zweiter Rechner war schneller): neu lesen, neu
    mischen, höchstens VERSUCHE Mal; sonst nächster Lauf.
  * Nie den Daten-Upload verzögern (Auflage 2): eigener Faden, höchstens ein Lauf gleichzeitig, ZEITLIMIT je Lauf (keine neue Datei danach), Netz-Zeitlimit;
    je Konto höchstens 1 Lauf je MIN_ABSTAND und nur, wenn die Datei sich geändert hat und STABLE_SECONDS ruht. Zustand in archiv_state.json (nur dieser Faden).
  * Lesen per "Sprung": nur die drei Listen werden gelesen (der Rest der Datei nur übersprungen); unsicher -> Abbruch, nichts geschrieben.
Protokoll: nur Zahlen und Kürzel, nie Inhalte, nie der Schlüssel.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import threading
import time

import daten
import svfilter

CONFIG = "archiv_config.json"
STATE = "archiv_state.json"
KOPF = "GSARCHIV1"
ADDON = "AHSentinel"
MIN_ABSTAND = 3600                 # je Konto höchstens 1 Lauf je Stunde (Plan 6: Git-Verlauf ~45 MB/Jahr je Konto)
ZEITLIMIT = 120                    # Sekunden je Lauf; danach beginnt keine neue Datei
NETZ_TIMEOUT = 30
VERSUCHE = 3
WURZEL = "AHSentinelDB"
LISTEN = {"ledger": ("ledger", "entries"), "books": ("books", "log"), "deLog": ("deLog",)}
KUERZEL = re.compile(r"^[a-z0-9_]{1,12}$")
KETTE = re.compile(r"^[0-9:#.-]{1,40}$")
MAX_TIEFE = 3
FELDNAME = re.compile(r"^[a-z][A-Za-z0-9_]{0,15}$")
FELDER = {
    "ledger": {"t": "z", "n": "z", "kind": "k", "itemID": "z", "qty": "z", "amount": "z", "src": "k", "auctions": "z", "hours": "z",
               "cut": "z", "refund": "z", "approx": "z", "mail": "z", "pred": "z", "predH": "z", "predP": "z", "dev": "z", "dev2": "z",
               "oldDev": "z", "grp": "z", "eventAmount": "z", "aid": "z", "pm1Unsure": "z", "mailT": "z", "mailAmt": "z", "mailQty": "z",
               "inv": "t", "old": "t", "old2": "t", "old3": "t", "old5": "t", "oldST": "t"},
    "books": {"t": "z", "n": "z", "k": "k", "a": "z", "id": "z", "q": "z", "cost": "z", "gross": "z", "rev": "z", "fee": "z", "free": "z",
              "st": "k", "bt": "k", "tm": "z", "tmx": "z", "ti": "z", "sk": "s", "hb": "z", "src": "k", "why": "k", "xwhy": "k", "via": "k",
              "undone": "z", "back": "z", "amount": "z", "dq": "z", "dv": "z", "ex": "z", "amt": "z", "ev": "z", "dl": "z", "m1": "z", "dr": "z",
              "mailed": "z", "old": "z", "dk": "z", "dn": "z", "lk": "z", "r": "t", "m": "t", "fs": "t", "ch": "h"},
    "deLog": {"t": "z", "n": "z", "itemID": "z", "b": "z", "bk": "z", "paid": "z", "rejected": "k", "loot": "t"},
}
SCHLUESSEL = {"ledger": ("kind", "t", "itemID", "qty", "amount"), "deLog": ("t", "itemID", "b")}


class ArchivFehler(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Lesen per Sprung
# ---------------------------------------------------------------------------------------------------------------------------------------------

_TOK = re.compile(r'"(?:[^"\\\n]|\\.|\\\n)*"|--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[.*?\]\2\]|[{}]|\[\s*"((?:[^"\\\n]|\\.)*)"\s*\]\s*=', re.S)
_START = re.compile(r"^" + WURZEL + r"\s*=\s*\{", re.M)


def spannen(text: str, gesucht=("ledger", "books", "deLog")) -> dict[str, tuple[int, int]]:
    """Text-Spannen der Tabellen gesucht[i] auf Ebene 1 von AHSentinelDB – nur Zeichenketten, Kommentare und Klammern werden beachtet (re in C).
    Doppelter Schlüssel, zwei AHSentinelDB oder fehlendes Ende -> ArchivFehler (nie halb lesen)."""
    starts = list(_START.finditer(text))
    if len(starts) != 1:
        raise ArchivFehler(f"{WURZEL} {len(starts)}× gefunden")
    tiefe, key, out = 1, None, {}
    for x in _TOK.finditer(text, starts[0].end()):
        s = x.group(0)
        if s == "{":
            if tiefe == 1 and key in gesucht:
                if key in out:
                    raise ArchivFehler(f"{key} doppelt")
                out[key] = [x.start(), None]
            tiefe += 1
        elif s == "}":
            tiefe -= 1
            if tiefe == 1 and key in out and out[key][1] is None:
                out[key][1] = x.end()
            if tiefe == 0:
                return {k: (a, b) for k, (a, b) in out.items()}
        elif x.group(3) is not None and tiefe == 1:
            key = x.group(3)
    raise ArchivFehler("Ende von AHSentinelDB fehlt")


def _py(node, tiefe=0):
    """svfilter-Knoten -> Python: Atom -> Wert; Tabelle -> Liste [(Schlüssel, Wert)] (Reihenfolge der Datei)."""
    if node[0] == "atom":
        return node[3]
    if tiefe > 50:
        raise ArchivFehler("zu tief verschachtelt")
    return [((k[1] if isinstance(k, tuple) else k), _py(v, tiefe + 1)) for k, v in node[3]]


def listen(text: str) -> dict[str, list[dict]]:
    """{liste: [Eintrag als {Feld: Wert}]} – nur die drei Listen; jede Spanne muss vom Lua-Leser GANZ und genau gelesen werden."""
    out = {}
    for name, (a, b) in spannen(text).items():
        r = svfilter._Reader(text[a:b])
        try:
            node = r.value()
            r.skip()
        except svfilter.FilterError as e:
            raise ArchivFehler(f"{name} nicht sicher lesbar ({e})") from e
        if r.i != b - a:
            raise ArchivFehler(f"{name}: Spanne nicht genau gelesen")
        for teil in LISTEN[name][1:]:
            node = svfilter._get(node, teil)
            if node is None:
                break
        if node is None or node[0] != "table":
            continue
        out[name] = [dict(_py(e)) if e[0] == "table" else {} for _k, e in node[3]]
    return out


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Whitelist und Form
# ---------------------------------------------------------------------------------------------------------------------------------------------

def zahl(v) -> str | None:
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if v != v or v in (float("inf"), float("-inf")):
            return None
        return str(int(v)) if v == int(v) and abs(v) < 1e15 else repr(v)
    return None


def tabelle(v, tiefe=1) -> str | None:
    """Nur Zahlen, Kürzel-Schlüssel und verschachtelte Tabellen bis MAX_TIEFE: {1,{11137,2}} / {amount=880,qty=88}. Sonst None (ganzes Feld entfällt)."""
    if not isinstance(v, list) or tiefe > MAX_TIEFE:
        return None
    teile, folge = [], 1
    for k, w in v:
        if isinstance(w, list):
            s = tabelle(w, tiefe + 1)
        else:
            s = zahl(w)
        if s is None:
            return None
        if k == folge and isinstance(k, int):
            teile.append(s)
            folge += 1
        elif isinstance(k, str) and FELDNAME.match(k):                    # Feldname wie amount/deposit – Namen (Grossbuchstabe vorn) nie
            teile.append(f"{k}={s}")
        elif zahl(k) is not None and not isinstance(k, bool):
            teile.append(f"[{zahl(k)}]={s}")
        else:
            return None
    return "{" + ",".join(teile) + "}"


def figur(konto: str, wert: str) -> str:
    return hashlib.sha256(f"{konto}|{wert}".encode("utf-8")).hexdigest()[:8]


def form(liste: str, e: dict, konto: str, zaehler: dict) -> dict[str, str]:
    """Eintrag -> {Feld: Text} nur mit erlaubten, geprüften Werten. zaehler["verworfen"] zählt alles, was entfällt (ohne Inhalt)."""
    erlaubt = FELDER[liste]
    out = {}
    for f, v in e.items():
        art = erlaubt.get(f) if isinstance(f, str) else None
        s = None
        if art == "z":
            s = zahl(v)
        elif art == "k":
            s = v if isinstance(v, str) and KUERZEL.match(v) else None
        elif art == "s":
            s = v if isinstance(v, str) and KETTE.match(v) else None
        elif art == "h":
            s = figur(konto, v) if isinstance(v, str) and v else None
        elif art == "t":
            s = tabelle(v)
        if s is None:
            zaehler["verworfen"] = zaehler.get("verworfen", 0) + 1
            continue
        out[f] = s
    return out


def schluessel_roh(liste: str, z: dict[str, str]) -> str:
    if "n" in z:
        return "n" + z["n"]
    if liste == "books":
        teile = ("k", "a", "t", "id", "q") if "a" in z else ("k", "t", "id", "q", "rev")
    else:
        teile = SCHLUESSEL[liste]
    return "|".join(z.get(f, "") for f in teile)


def zeilen_je_tag(liste: str, eintraege: list[dict], konto: str, zaehler: dict) -> dict[str, dict[str, dict[str, str]]]:
    """{Tag: {Schlüssel: Felder}}; gleicher Schlüssel mehrfach in der Datei -> #1, #2 … in Dateireihenfolge (Plan 3)."""
    out: dict[str, dict[str, dict[str, str]]] = {}
    gesehen: dict[str, int] = {}
    for e in eintraege:
        z = form(liste, e, konto, zaehler)
        t = z.get("t")
        if t is None or not re.match(r"^-?\d+$", t):
            zaehler["ohne_t"] = zaehler.get("ohne_t", 0) + 1
            continue
        k = schluessel_roh(liste, z)
        nr = gesehen.get(k, 0)
        gesehen[k] = nr + 1
        if nr:
            k = f"{k}#{nr}"
        tag = time.strftime("%Y-%m-%d", time.gmtime(int(t)))
        out.setdefault(tag, {})[k] = z
    return out


def datei_text(liste: str, zeilen: dict[str, dict[str, str]]) -> bytes:
    felder = list(FELDER[liste])
    kopf = f"{KOPF}|{liste}|key;{';'.join(felder)}|{len(zeilen)}"
    rows = [";".join([k] + [zeilen[k].get(f, "") for f in felder]) for k in sorted(zeilen)]
    return gzip.compress(("\n".join([kopf] + rows) + "\n").encode("ascii"), mtime=0)


def lies_datei(data: bytes, liste: str) -> dict[str, dict[str, str]]:
    """Archiv-Tagesdatei -> {Schlüssel: Felder}; Felder nach Namen (auch wenn eine ältere Version andere Felder hatte)."""
    text = gzip.decompress(data).decode("ascii").split("\n")
    kopf = text[0].split("|")
    if len(kopf) != 4 or kopf[0] != KOPF or kopf[1] != liste:
        raise ArchivFehler("Kopf der Archiv-Datei ungültig")
    felder = kopf[2].split(";")
    out = {}
    for row in text[1:]:
        if row:
            w = row.split(";")
            if len(w) != len(felder):
                raise ArchivFehler("Zeile der Archiv-Datei ungültig")
            out[w[0]] = {f: x for f, x in zip(felder[1:], w[1:]) if x != ""}
    if len(out) != int(kopf[3]):
        raise ArchivFehler("Zeilenzahl der Archiv-Datei falsch")
    return out


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Schlüssel-Datei
# ---------------------------------------------------------------------------------------------------------------------------------------------

def read_config(here: str) -> tuple[dict | None, str | None]:
    p = os.path.join(here, CONFIG)
    if not os.path.exists(p):
        return None, None
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError) as e:
        return None, f"{CONFIG} nicht lesbar ({type(e).__name__})"
    if not isinstance(d, dict) or not daten.REPO_RE.match(str(d.get("repo") or "")) or not isinstance(d.get("token"), str) or not d["token"]:
        return None, f"{CONFIG} nicht lesbar (erwartet {{\"repo\": …, \"token\": …}})"
    return {"repo": d["repo"], "token": d["token"]}, None


def save_config(here: str, repo: str, token: str):
    p = os.path.join(here, CONFIG)
    tmp = p + ".neu"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"repo": repo, "token": token}, f)
    os.replace(tmp, p)
    daten.nur_ich(p)                                          # SICHER1: nur für das eigene Konto


def einrichten(here: str, ask=input, ask_secret=None, log=print, api_cls=None) -> bool:
    """Archiv-einrichten.bat: erstes Einrichten ODER Schlüssel tauschen. Prüft VOR dem Speichern Form, Zugriff, privat und Schreiben (ein Blob).
    Der alte Eintrag bleibt, bis der neue geprüft ist. Der Schlüssel erscheint nie im Protokoll."""
    ask_secret = ask_secret or daten.read_secret
    api_cls = api_cls or daten.GitHubAPI
    conf, problem = read_config(here)
    if problem:
        log(f"Hinweis: {problem} – wird beim erfolgreichen Speichern ersetzt.")
    log("Archiv für AHSentinel (Buchungen dauerhaft sichern) – einrichten bzw. Schlüssel tauschen")
    if conf:
        log(f"Repo: {conf['repo']}")
        try:
            alt = api_cls(conf["repo"], conf["token"], timeout=60)
            alt.repo_info()
            log("Jetziger Schlüssel: " + daten.ablauf_zeile(alt.ablauf))
        except daten.GitHubError as e:
            log(f"Jetziger Schlüssel: nicht mehr gültig oder nicht erreichbar ({e}).")
        repo = conf["repo"]
    else:
        log("Vorher auf github.com: das PRIVATE Archiv-Repo und einen Fine-grained-Token NUR für dieses Repo mit 'Contents: Read and write'.")
        repo = ask("Archiv-Repo (Besitzer/Name): ").strip()
        if not daten.REPO_RE.match(repo):
            log("Das ist kein Repo-Name in der Form Besitzer/Name – nichts gespeichert.")
            return False
    neu = ask_secret("Schlüssel einfügen (Rechtsklick oder Strg+V, Enter; nur Enter = abbrechen): ").strip()
    if not neu:
        log("Abgebrochen – nichts geändert.")
        return False
    problem = daten.token_problem(neu)
    if problem:
        log(f"{problem} – nichts geändert.")
        return False
    api = api_cls(repo, neu, timeout=60)
    try:
        info = api.repo_info()
        if info.get("private") is not True:
            log(f"{repo} ist NICHT privat – aus Sicherheitsgründen nichts gespeichert.")
            return False
        if not api.blob(daten.TAUSCH_TEST):
            raise daten.GitHubError("Schreib-Test ohne Antwort")
    except daten.GitHubError as e:
        log(f"Prüfung fehlgeschlagen: {e} – nichts geändert.")
        return False
    try:
        save_config(here, repo, neu)
    except OSError as e:
        log(f"Speichern fehlgeschlagen ({type(e).__name__}) – nichts geändert.")
        return False
    if read_config(here)[0] != {"repo": repo, "token": neu}:
        log("Gespeicherte Datei nicht lesbar – bitte erneut ausführen.")
        return False
    log("Gespeichert in archiv_config.json (geprüft: Zugriff, privat, Schreiben). " + daten.ablauf_zeile(api.ablauf))
    return True


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Ein Lauf
# ---------------------------------------------------------------------------------------------------------------------------------------------

def archivieren(api, dateien: list[tuple], log=print, uhr=time.monotonic, zeitlimit: float = ZEITLIMIT, extra=None) -> dict:
    """dateien = [(spiel, konto, Quelle)], Quelle = Pfad der AHSentinel.lua ODER Funktion, die ihre Bytes liefert (ARCHIV-ZENTRAL1: Server liest aus dem
    Daten-Repo – dieselbe Logik, kein zweiter Code). Ein Commit mit allen geänderten Tagesdateien (mit Vorgänger, nur vorspulen).
    extra(n) -> {Pfad: Bytes}: weitere Dateien für DENSELBEN Commit (Server: Stand der schon gelesenen Quellen; n = Zahl der gelesenen), nur wenn anders.
    Rückgabe Zahlen: konten, eintraege, dateien_neu, verworfen, ohne_t, rest, commit."""
    start = uhr()
    erg = {"konten": 0, "eintraege": 0, "dateien_neu": 0, "verworfen": 0, "ohne_t": 0, "rest": 0, "commit": ""}
    neu_je_pfad: dict[str, dict[str, dict[str, str]]] = {}
    for spiel, konto, pfad in dateien:
        if uhr() - start >= zeitlimit:
            erg["rest"] += 1
            continue
        if callable(pfad):
            text = pfad().decode("utf-8", errors="surrogateescape")
        else:
            with open(pfad, "rb") as f:
                text = f.read().decode("utf-8", errors="surrogateescape")
        ls = listen(text)
        del text
        erg["konten"] += 1
        zaehler: dict = {}
        for liste, eintraege in ls.items():
            erg["eintraege"] += len(eintraege)
            for tag, z in zeilen_je_tag(liste, eintraege, konto, zaehler).items():
                p = f"{spiel}/{konto}/{liste}/{tag[:7]}/{tag}.csv.gz"
                neu_je_pfad.setdefault(p, {}).update(z)
        erg["verworfen"] += zaehler.get("verworfen", 0)
        erg["ohne_t"] += zaehler.get("ohne_t", 0)
    zusatz = extra(erg["konten"]) if extra else {}
    if not neu_je_pfad and not zusatz:
        return erg
    for versuch in range(1, VERSUCHE + 1):
        head = api.head("main")
        if not head:
            raise ArchivFehler("Archiv-Repo ohne Zweig main (leer) – zuerst eine Datei (z. B. README) anlegen")
        alt = {e.get("path"): e.get("sha") for e in api.tree(head)}
        base = api.tree_of.get(head) if hasattr(api, "tree_of") else None
        eintraege = dict(alt)
        geaendert = 0
        for p, z in sorted(neu_je_pfad.items()):
            liste = p.split("/")[2]
            gemischt = lies_datei(api.blob_text(alt[p]), liste) if p in alt else {}
            vorher = dict(gemischt)
            gemischt.update(z)                                         # gleicher Schlüssel -> neuerer Stand; nichts fällt weg
            if p in alt and gemischt == vorher:
                continue
            eintraege[p] = api.blob(datei_text(liste, gemischt))
            if eintraege[p] != alt.get(p):
                geaendert += 1
        zusatz_neu = 0
        for p, data in sorted(zusatz.items()):
            sha = api.blob(data)
            if sha != alt.get(p):
                eintraege[p] = sha
                zusatz_neu += 1
        if not geaendert and not zusatz_neu:
            return erg
        tree = api.make_tree(eintraege, base=base, old=alt) if base else api.make_tree(eintraege)
        res = api._req_5xx("POST", f"/repos/{api.repo}/git/commits",
                           {"message": f"Archiv: {geaendert} Tagesdatei(en)" + (" + Stand" if zusatz_neu else ""), "tree": tree,
                            "parents": [head]})
        c = str((res or {}).get("sha") or "")
        try:
            api._req("PATCH", f"/repos/{api.repo}/git/refs/heads/main", {"sha": c, "force": False})
        except daten.GitHubError as e:
            if e.code == 422 and versuch < VERSUCHE:                 # nicht vorspulbar: anderer Rechner war schneller -> neu lesen, neu mischen
                log(f"Archiv: Zweig hat sich bewegt – Versuch {versuch + 1} von {VERSUCHE}.")
                continue
            raise
        erg["dateien_neu"], erg["commit"] = geaendert, c
        return erg
    return erg


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Im Uploader: eigener Faden (Auflage 2)
# ---------------------------------------------------------------------------------------------------------------------------------------------

class Archiv:
    def __init__(self, here: str, roots: dict, log=print, api_cls=None, clock=time.time, uhr=time.monotonic, faden: bool = True):
        self.here, self.roots, self.log, self.clock, self.uhr, self.faden = here, dict(roots), log, clock, uhr, faden
        self.api_cls = api_cls or daten.GitHubAPI
        self.laeuft = threading.Lock()
        self.thread: threading.Thread | None = None
        self.hinweis = False
        self.ergebnis: dict | None = None
        self.fehler_gemeldet = 0.0
        self.st = self._lade()

    def _lade(self) -> dict:
        try:
            with open(os.path.join(self.here, STATE), encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _speichere(self):
        p = os.path.join(self.here, STATE)
        try:
            with open(p + ".neu", "w", encoding="utf-8") as f:
                json.dump(self.st, f)
            os.replace(p + ".neu", p)
        except OSError:
            pass

    def kandidaten(self, now: float) -> list[tuple[str, str, str, list]]:
        """[(spiel, konto, Pfad, Signatur)] – geändert seit dem letzten Lauf, ≥ STABLE_SECONDS ruhig, ≥ MIN_ABSTAND seit dem letzten Lauf des Kontos."""
        out = []
        for key, acc in sorted(self.roots.items()):
            spiel = (key.split("/")[0] if key else "wow").strip("_") or "wow"
            konto = daten.konto_id(os.path.basename(os.path.normpath(acc)))
            fn = os.path.join(acc, "SavedVariables", ADDON + ".lua")
            try:
                stt = os.stat(fn)
            except OSError:
                continue
            sig = [stt.st_size, stt.st_mtime]
            z = self.st.get(f"{spiel}/{konto}") or {}
            if z.get("sig") == sig or now - stt.st_mtime < daten.STABLE_SECONDS or now - float(z.get("last") or 0) < MIN_ABSTAND:
                continue
            out.append((spiel, konto, fn, sig))
        return out

    def tick(self, now: float | None = None) -> bool:
        """Im Haupttakt des Uploaders: startet höchstens einen Lauf im Hintergrund und kehrt SOFORT zurück. True = Lauf gestartet."""
        now = self.clock() if now is None else now
        if self.thread is not None and self.thread.is_alive():
            return False
        conf, problem = read_config(self.here)
        if not conf:
            if not self.hinweis:
                self.hinweis = True
                self.log(f"Archiv: {problem} – aus." if problem else "Archiv: aus (freiwillig: Archiv-einrichten.bat).")
            return False
        k = self.kandidaten(now)
        if not k:
            return False
        if self.faden:
            self.thread = threading.Thread(target=self._lauf, args=(conf, k, now), name="archiv", daemon=True)
            self.thread.start()
        else:
            self._lauf(conf, k, now)
        return True

    def _lauf(self, conf: dict, k: list, now: float):
        if not self.laeuft.acquire(blocking=False):
            return
        try:
            api = self.api_cls(conf["repo"], conf["token"], timeout=NETZ_TIMEOUT)
            info = api.repo_info()
            if info.get("private") is not True:
                raise ArchivFehler("Archiv-Repo ist nicht privat – nichts geschrieben")
            e = archivieren(api, [(s, ko, p) for s, ko, p, _sig in k], self.log, self.uhr)
            for s, ko, _p, sig in k[:e["konten"]]:
                self.st[f"{s}/{ko}"] = {"sig": sig, "last": now}
            self._speichere()
            self.ergebnis = e
            self.log(f"Archiv: {e['konten']} Konto(en), {e['eintraege']} Einträge gelesen, {e['dateien_neu']} Tagesdatei(en) neu/ergänzt"
                     + (f", {e['verworfen']} Werte ohne Freigabe verworfen" if e["verworfen"] else "")
                     + (f", {e['ohne_t']} ohne Zeit" if e["ohne_t"] else "") + (f", {e['rest']} fürs nächste Mal" if e["rest"] else "") + ".")
            heute = time.strftime("%Y-%m-%d", time.localtime(now))
            m = daten.ablauf_meldung(api.ablauf, heute)
            if m and self.st.get("ablauf_gemeldet") != f"{heute}:{m[0]}":
                self.st["ablauf_gemeldet"] = f"{heute}:{m[0]}"
                self._speichere()
                self.log(m[1].replace("fürs Daten-Repo", "fürs Archiv-Repo").replace("Schluessel-tauschen.bat", "Archiv-einrichten.bat"))
        except Exception as e:  # noqa: BLE001 – Auflage 2: das Archiv stoppt nie den Uploader
            self.ergebnis = {"fehler": type(e).__name__}
            if now - self.fehler_gemeldet >= 3600:
                self.fehler_gemeldet = now
                self.log(f"Archiv: nicht geschrieben ({type(e).__name__}: {str(e)[:160]}) – nächster Versuch später; der Daten-Upload läuft weiter.")
        finally:
            self.laeuft.release()
