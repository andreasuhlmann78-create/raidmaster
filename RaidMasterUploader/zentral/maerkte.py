"""MARKT-ALLE S2c (Plan 05.12. 12:45, angenommen 13:45; Freigabe nach AHS S2a 16:40): der Zentral-Job holt zusätzlich die AHledger-Tabellen der
WEITEREN Forever-Märkte, die unsere Rechner in stand.json melden (Uploader ab 2.3.41: stand[<Rechner>]["maerkte"], nur Kennungen).

Regeln (Abruf-Regeln + Plan):
  * Nur die VEREINIGUNG der gemeldeten Kennungen, nur Forever (genau 4 Teile "forever.<regelsatz>.<fraktion>.<region>", nur a–z/0–9, kein "?").
    forever.pvp.horde.eu holt weiterhin der bestehende Schritt (fremd.py, Zweig "ahledger", Verlauf) – hier ausgelassen.
  * Je Markt höchstens 1 Abruf je Stunde (Abstand ≥ fremd.INTERVALL wie der bestehende Schritt), mit If-None-Match (ETag); 304 = nur Zeit neu.
  * Leere Tabelle oder 404 (Markt ohne Daten / unbekannt) -> nächster Versuch frühestens nach 24 Std. (statt /v1/markets: 0 zusätzliche Abrufe).
  * 429/503 -> Markt wartet max(1 Std., Retry-After); die übrigen Märkte DIESES Laufs werden nicht mehr geholt (gebremst = Pause für alle).
  * Höchstens MAX_JE_LAUF Abrufe je Lauf, PAUSE Sek. dazwischen (Grenze ohne Schlüssel ab 10.12.: 30/Min.). Kein Schlüssel, User-Agent wie Uploader.
  * Gültig nur, was fremd.parse_table besteht (gleiche Regeln wie für unseren Markt; nur die Kopf-Kennung ist die des jeweiligen Markts).
Ablage (privat, nur neueste Tabelle, KEIN Verlauf): eigener Zweig "maerkte" des Daten-Repos, EIN Commit ohne Vorgänger: <kennung>.txt je Markt +
  maerkte.json {"format": 1, "nennung", "maerkte": {kennung: {stand, geholt, abruf, etag, status, items, bytes, gemeldet, naechster}}}.
  Eigener Zweig statt "ahledger": Uploader bis 2.3.41 ersetzen "ahledger" beim Teilen durch einen Commit mit NUR ahledger.txt + fremd.json – weitere
  Dateien dort gingen verloren; und der Verlauf (verlauf.py) sichert "ahledger" – Verlauf gilt nur für forever.pvp.horde.eu (Entscheid 04.12. 19:28).
  Ein Markt, den 7–8 Tage kein Rechner mehr meldet ("gemeldet" wird täglich erneuert), fällt aus der Ablage. Geschrieben wird nur, wenn sich etwas geändert hat.
Ausgabe ins Actions-Protokoll: nur Kennung, Status, Zahl der Items – nie Tabelleninhalt, nie Namen.
MARKT-ALLIANZ1 (Entscheid Nutzer 05.12. 23:07/23:42, Plan 23:09 angenommen 23:30): die vier EU-Allianz-Märkte (FEST) werden IMMER geholt, auch ohne
  gemeldete Figur; sie stehen vorne in der Liste, gelten damit jeden Lauf als gemeldet und fallen nie aus der Ablage. Ihren Verlauf legt verlauf_maerkte.py ab (eigener Zweig).
MARKT-HORDE-EU1 (Entscheid Nutzer 10.12. 19:55, Auftrag Supervisor 19:56): die drei übrigen EU-Horde-Märkte genau wie die Allianz-Märkte – FEST = ALLIANZ, dann
  HORDE_EU (normal, rppvp, rp). Damit gelten Tabelle, Verlauf (verlauf_maerkte.py) und 30-Tage-Geschichte (historie.py, hist_waechter.py: unser Markt, dann FEST)
  auch für sie. Unser Markt forever.pvp.horde.eu bleibt allein in den Zweigen "ahledger", "verlauf" und "historie" – nur diese liest das Training/Gehirn.
  MAX_MAERKTE/MAX_JE_LAUF = 7 feste + 3 gemeldete (Gilde erwartet 1–3); 10 Abrufe mit PAUSE 3 s liegen unter der Grenze ohne Schlüssel (30/Min.).
"""
from __future__ import annotations

import json
import re
import time

import fremd

ZWEIG = "maerkte"
META = "maerkte.json"
KENNUNG = re.compile(r"^forever\.[a-z0-9]{1,20}\.[a-z0-9]{1,20}\.[a-z0-9]{1,20}$")
ALLIANZ = ("forever.pvp.alliance.eu", "forever.normal.alliance.eu", "forever.rp.alliance.eu", "forever.rppvp.alliance.eu")  # MARKT-ALLIANZ1
HORDE_EU = ("forever.normal.horde.eu", "forever.rppvp.horde.eu", "forever.rp.horde.eu")  # MARKT-HORDE-EU1 (Reihenfolge wie Auftrag (a))
FEST = ALLIANZ + HORDE_EU          # immer geholt, vor den gemeldeten; unser Markt (fremd.MARKT) ist nie darin
GEMELDET_PLATZ = 3                 # Gilde erwartet 1–3 weitere gemeldete Märkte
MAX_MAERKTE = len(FEST) + GEMELDET_PLATZ    # mehr -> die ersten (FEST, dann sortiert), Rest im Protokoll genannt
MAX_JE_LAUF = MAX_MAERKTE
PAUSE = 3.0
LEER_WARTEN = 86400                # leer/404: höchstens 1× am Tag nachsehen
VERGESSEN = 7 * 86400              # 7 Tage nicht mehr gemeldet -> aus der Ablage


def gemeldet(stand_doc: dict) -> list[str]:
    """Sortierte Vereinigung der gemeldeten Forever-Kennungen aus stand.json – ohne unseren Markt (holt der bestehende Schritt)."""
    out = set()
    for v in (stand_doc or {}).values():
        if isinstance(v, dict) and isinstance(v.get("maerkte"), list):
            out.update(k for k in v["maerkte"] if isinstance(k, str) and KENNUNG.match(k))
    out.discard(fremd.MARKT)
    return sorted(out)


def pruefen(body: bytes, markt: str, now: float) -> tuple[int, dict]:
    """fremd.parse_table für einen beliebigen Markt: Kopf-Kennung muss <markt> (mit /) sein; der Rest wird mit denselben Regeln geprüft."""
    kopf, nl, rest = body.partition(b"\n")
    teile = kopf.rstrip(b"\r").split(b"|")
    if len(teile) != 4 or teile[0] != b"AHL1":
        raise ValueError("Kopfzeile ungültig")
    if teile[1] != markt.replace(".", "/").encode("ascii"):
        raise ValueError(f"anderer Markt ({teile[1][:40].decode('ascii', 'replace')})")
    teile[1] = fremd.KOPF_MARKT.encode("ascii")                    # nur die Kennung tauschen – Zeit, Anzahl, Zeilen prüft parse_table
    return fremd.parse_table(b"|".join(teile) + nl + rest, now)


class Maerkte:
    def __init__(self, api, get, version: str, sleep=time.sleep, clock=time.time, log=print):
        self.api, self.get, self.sleep, self.clock, self.log = api, get, sleep, clock, log
        self.ua = f"RaidMasterUploader/{version} (AHSentinel)"

    def _lesen(self) -> tuple[dict, dict]:
        """(Meta, {pfad: sha}) aus dem Zweig "maerkte" – leer, wenn es ihn noch nicht gibt."""
        head = self.api.head(ZWEIG)
        if not head:
            return {}, {}
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)}
        meta = {}
        if files.get(META):
            try:
                meta = json.loads(self.api.blob_text(files[META]).decode("utf-8"))
            except ValueError:
                meta = {}
        return (meta if isinstance(meta, dict) else {}), files

    def _stand_json(self) -> dict:
        head = self.api.head("main")
        if not head:
            return {}
        sha = next((e.get("sha") for e in self.api.tree(head) if e.get("path") == "stand.json"), None)
        if not sha:
            return {}
        try:
            d = json.loads(self.api.blob_text(sha).decode("utf-8"))
        except ValueError:
            return {}
        return d if isinstance(d, dict) else {}

    def lauf(self) -> str:
        now = self.clock()
        alle = list(FEST) + [k for k in gemeldet(self._stand_json()) if k not in FEST]   # FEST zuerst (MARKT-ALLIANZ1)
        if len(alle) > MAX_MAERKTE:
            self.log(f"Märkte: {len(alle)} gemeldet – nur die ersten {MAX_MAERKTE} (ohne: {', '.join(alle[MAX_MAERKTE:])}).")
            alle = alle[:MAX_MAERKTE]
        meta, files = self._lesen()
        alt = meta.get("maerkte") if isinstance(meta.get("maerkte"), dict) else {}
        m = {k: dict(v) for k, v in alt.items() if isinstance(v, dict) and KENNUNG.match(k)}
        neu_tab: dict[str, bytes] = {}
        if not alle and not files:
            return "nichts"                                           # kein weiterer Markt gemeldet, nichts abgelegt -> kein Zweig
        for k in alle:                                                # "gemeldet" höchstens 1× am Tag neu (sonst jede Stunde ein Commit)
            z = m.setdefault(k, {})
            if not 0 <= now - float(z.get("gemeldet") or 0) < 86400:
                z["gemeldet"] = int(now)
        for k in [k for k, v in m.items() if now - float(v.get("gemeldet") or 0) >= VERGESSEN]:
            del m[k]
            self.log(f"Märkte: {k} seit 7 Tagen nicht mehr gemeldet – aus der Ablage entfernt.")
        abrufe, gebremst = 0, False
        for k in alle:
            z = m[k]
            if gebremst or abrufe >= MAX_JE_LAUF:
                continue
            t = self.clock()
            if t < float(z.get("naechster") or 0) or 0 <= t - float(z.get("abruf") or 0) < fremd.INTERVALL:
                continue
            if abrufe:
                self.sleep(PAUSE)
            t = self.clock()
            headers = {"User-Agent": self.ua, "Accept": "text/plain"}
            if z.get("etag") and files.get(f"{k}.txt"):
                headers["If-None-Match"] = z["etag"]
            z["abruf"] = int(t)
            abrufe += 1
            try:
                st, h, body = self.get(f"https://api.ahledger.com/v1/pricetable/{k}", headers)
            except Exception as e:  # noqa: BLE001 – Netz: AHledger hat nichts erhalten; nächster Lauf darf wieder
                z["status"] = f"kein Netz ({fremd.net_reason(e)})"
                z["abruf"] = 0
                self.log(f"Märkte: {k}: {z['status']}.")
                continue
            if st == 304:
                z.update(status="unverändert (304)", geholt=int(t))
            elif st in (429, 503):
                z.update(status=f"HTTP {st}", naechster=int(t + max(fremd.INTERVALL, fremd.retry_after(h, t))))
                gebremst = True
            elif st == 404:
                z.update(status="HTTP 404", naechster=int(t + LEER_WARTEN))
            elif st != 200:
                z["status"] = f"HTTP {st}"
            else:
                try:
                    stand, items = pruefen(body, k, t)
                except ValueError as e:
                    z["status"] = f"verworfen ({e})"
                    if str(e) == "leere Tabelle":
                        z["naechster"] = int(t + LEER_WARTEN)
                else:
                    body = fremd.neun_felder(body)                             # AHL-STALL1: abgelegt wie bisher mit 9 Feldern
                    neu_tab[k] = body
                    z.update(status="ok", stand=int(stand), geholt=int(t), etag=fremd.header(h, "ETag"), items=len(items),
                             bytes=len(body))
                    z.pop("naechster", None)
            self.log(f"Märkte: {k}: {z['status']}" + (f", {z.get('items')} Items" if z["status"] == "ok" else "") + ".")
        doc = {"format": 1, "nennung": fremd.NENNUNG, "maerkte": m}
        eintraege = {f"{k}.txt": files[f"{k}.txt"] for k in m if files.get(f"{k}.txt") and k not in neu_tab}
        if doc == meta and not neu_tab and set(eintraege) == {p for p in files if p != META}:
            self.log(f"Märkte: {len(alle)} gemeldet, {abrufe} Abrufe, nichts Neues.")
            return "nichts" if not alle else "aktuell"
        for k, body in neu_tab.items():
            eintraege[f"{k}.txt"] = self.api.blob(body)
        eintraege[META] = self.api.blob(json.dumps(doc, sort_keys=True).encode("utf-8"))
        commit = self.api.commit("AHledger-Tabellen weiterer Märkte (nur die neuesten, ohne Verlauf)", self.api.make_tree(eintraege))
        if self.api.head(ZWEIG):
            self.api.set_ref(ZWEIG, commit)
        elif not self.api.create_ref(ZWEIG, commit):
            self.api.set_ref(ZWEIG, commit)
        self.log(f"Märkte: {len(alle)} gemeldet, {abrufe} Abrufe, {len(neu_tab)} neue Tabellen abgelegt.")
        return "gebremst" if gebremst else ("geholt" if neu_tab else "gespeichert")
