"""UP-FREMD-VERLAUF, einmaliges Nachtragen (Auftrag Supervisor 04.12. 07:05): alte AHledger-Stände aus dem Zweig "verlauf-import" des PRIVATEN
Daten-Repos in den Zweig "verlauf" legen. Lauf NUR EINMAL von Hand (Job-Repo, Vorlage einspielen.yml, workflow_dispatch).

  * Liest nur das Daten-Repo – kein Abruf bei AHledger.
  * Je Datei "ahledger-<Unixzeit>.txt": fremd.parse_table (gleiche Prüfungen wie beim Teilen), dann verlauf.Verlauf.ablegen mit von = "nachgetragen".
    Gleiche Regeln: eine Datei je Stand, nie etwas überschreiben (vorhanden -> übersprungen), Index und Lücken neu.
  * Ungültige Tabelle oder Zeit im Namen passt nicht zum Kopf -> NICHT abgelegt, Meldung, Zweig "verlauf-import" bleibt stehen (Code 1).
  * Nur wenn alle Dateien abgelegt oder schon vorhanden sind: Zweig "verlauf-import" löschen.
  * Protokoll: nur Zeiten und Zahlen, nie Tabelleninhalt.
VERLAUF-FOREVER1 Teil C: auch "forever-<Unixzeit>.txt" (Export der Forever-Rohstände, forever/verlauf_export.py im Job-Repo; geprüft mit
fremd.forever_parse). Diese werden NUR in UTC-Stunden ohne jeden Stand abgelegt (von = "nachgetragen-forever"), Stunden mit Stand -> "vorhanden".
Am Ende: ausgefallene Stunden je Tag vorher/nachher (nur Zahlen).
FOREVER-MAERKTE1 (23.12.): auch "maerkte/<kennung>/forever-<Unixzeit>.txt" (Export der Forever-Rohstände des zugeordneten Hauses) für die festen
Märkte (maerkte.FEST): Kopf-Kennung muss <kennung> sein; abgelegt im Zweig "verlauf-maerkte" NUR in UTC-Stunden ohne Stand (Historie zählt nicht),
von = "nachgetragen-forever", EIN Commit je Markt; ausgefallene Stunden je Markt und Tag vorher/nachher.
FOREVER-VOLL1 (23.12.): Forever-Rohstände mit weniger als 85 % der Items des Medians der übrigen Rohstände desselben Markts im Abstand ≤ 24 Std.
(ab 6 Vergleichen) gelten als unvollständig und werden nicht nachgetragen (kein Fehler; Zahl im Protokoll).
"""
from __future__ import annotations

import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import fremd  # noqa: E402
import maerkte  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte  # noqa: E402

IMPORT = "verlauf-import"
VON = "nachgetragen"
VON_FOREVER = "nachgetragen-forever"
NAME_RE = re.compile(r"^ahledger-(\d{10})\.txt$")
NAME_FOREVER_RE = re.compile(r"^forever-(\d{10})\.txt$")
NAME_MARKT_RE = re.compile(r"^maerkte/([a-z0-9.]{1,80})/forever-(\d{10})\.txt$")


def _tage(luecken: list) -> dict[str, int]:
    out: dict[str, int] = {}
    for t in luecken or []:
        tag = time.strftime("%Y-%m-%d", time.gmtime(int(t)))
        out[tag] = out.get(tag, 0) + 1
    return out


def luecken_je_tag(api) -> dict[str, int]:
    """{JJJJ-MM-TT: ausgefallene Stunden} aus verlauf/index.json."""
    _h, _f, idx = verlauf.Verlauf(api)._index()
    out: dict[str, int] = {}
    for t in idx.get("luecken") or []:
        tag = time.strftime("%Y-%m-%d", time.gmtime(int(t)))
        out[tag] = out.get(tag, 0) + 1
    return out


def run(env=None, clock=time.time, log=print, api=None) -> str:
    """Rückgabe: fertig (alles abgelegt, Zweig gelöscht) / leer (kein Zweig) / fehler (mindestens eine Datei nicht abgelegt)."""
    env = os.environ if env is None else env
    if api is None:
        repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
        if not repo or not token:
            log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
            return "fehler"
        api = daten.GitHubAPI(repo, token)
    head = api.head(IMPORT)
    if not head:
        log(f"Nachtragen: Zweig \"{IMPORT}\" fehlt – nichts zu tun.")
        return "leer"
    files = {e.get("path"): e.get("sha") for e in api.tree(head)}
    vl = verlauf.Verlauf(api, log=log, clock=clock)
    zahl = {"gesichert": 0, "vorhanden": 0, "fehler": 0, "unvollstaendig": 0}
    vorher = luecken_je_tag(api)
    fz: dict[int, int] = {}                                               # FOREVER-VOLL1: Item-Zahl je Rohstand unseres Markts (Kopf "GSF1|…|<n>")
    for name in files:
        mf0 = NAME_FOREVER_RE.match(name)
        if mf0:
            try:
                kopf = api.blob_text(files[name]).split(b"\n", 2)[1].decode("ascii").split("|")
                fz[int(mf0.group(1))] = int(kopf[3])
            except (IndexError, ValueError, UnicodeDecodeError):
                pass                                                      # kaputte Datei: unten mit Grund verworfen
    je_markt: dict[str, list] = {}
    for name in sorted(files):
        m = NAME_RE.match(name)
        mf = NAME_FOREVER_RE.match(name)
        mm = NAME_MARKT_RE.match(name)
        if mm:
            k = mm.group(1)
            if k not in maerkte.FEST:
                log(f"Nachtragen: {name} – kein fester Markt, nicht abgelegt.")
                zahl["fehler"] += 1
                continue
            try:
                stand, items = verlauf_maerkte.forever_pruefen(api.blob_text(files[name]), k, clock())
            except (ValueError, UnicodeDecodeError) as e:
                log(f"Nachtragen: {name} verworfen ({e}).")
                zahl["fehler"] += 1
                continue
            if stand != int(mm.group(2)):
                log(f"Nachtragen: {name} – Zeit im Namen ≠ Zeit im Kopf ({stand}), nicht abgelegt.")
                zahl["fehler"] += 1
                continue
            je_markt.setdefault(k, []).append((stand, {i: t[:7] + (None,) for i, t in items.items()}))   # Absatz leer (nicht abgeglichen)
            continue
        if not m and not mf:
            log(f"Nachtragen: {name} – Name passt nicht (ahledger-<Unixzeit>.txt / forever-<Unixzeit>.txt), übersprungen.")
            zahl["fehler"] += 1
            continue
        if mf:
            try:
                stand, items = fremd.forever_parse(api.blob_text(files[name]), clock())
            except (ValueError, UnicodeDecodeError) as e:
                log(f"Nachtragen: {name} verworfen ({e}).")
                zahl["fehler"] += 1
                continue
            if stand != int(mf.group(1)):
                log(f"Nachtragen: {name} – Zeit im Namen ≠ Zeit im Kopf ({stand}), nicht abgelegt.")
                zahl["fehler"] += 1
                continue
            g = verlauf.unvollstaendig(len(items), [n for t2, n in fz.items() if t2 != stand and abs(t2 - stand) <= 86400])
            if g:
                log(f"Nachtragen: {name} unvollständig ({g}) – nicht abgelegt.")
                zahl["unvollstaendig"] += 1
                continue
            if vl._stunde_hat(stand, ohne_historie=True):               # nur Stunden ohne Stand füllen (Historie hat niedrigeren Rang), nie überschreiben
                zahl["vorhanden"] += 1
                continue
            zahl[vl.ablegen(stand, items, VON_FOREVER)] += 1
            continue
        try:
            stand, items = fremd.parse_table(api.blob_text(files[name]), clock())
        except ValueError as e:
            log(f"Nachtragen: {name} verworfen ({e}).")
            zahl["fehler"] += 1
            continue
        if stand != int(m.group(1)):
            log(f"Nachtragen: {name} – Zeit im Namen ≠ Zeit im Kopf ({stand}), nicht abgelegt.")
            zahl["fehler"] += 1
            continue
        r = vl.ablegen(stand, items, VON)
        zahl[r] += 1
    vm = verlauf_maerkte.VerlaufMaerkte(api, log=lambda x: None, clock=clock)   # je Stand keine Zeile; Zahlen je Markt unten
    for k in sorted(je_markt):
        try:
            r = vm.nachtragen(k, je_markt[k])
        except Exception as e:  # noqa: BLE001 – ein Markt hält die anderen nie auf
            log(f"Nachtragen {k}: Fehler ({type(e).__name__}: {str(e)[:200]}) – Markt nicht nachgetragen.")
            zahl["fehler"] += len(je_markt[k])
            continue
        zahl["gesichert"] += r["gesichert"]
        zahl["vorhanden"] += r["vorhanden"]
        zahl["unvollstaendig"] += r.get("unvollstaendig", 0)
        tv, tn = _tage(r["vorher"]), _tage(r["nachher"])
        for tag in sorted(set(tv) | set(tn)):
            if tv.get(tag, 0) != tn.get(tag, 0):
                log(f"Nachtragen {k}: ausgefallene Stunden {tag}: vorher {tv.get(tag, 0)}, nachher {tn.get(tag, 0)}.")
        log(f"Nachtragen {k}: Dateien {len(je_markt[k])}; abgelegt {r['gesichert']}, schon vorhanden {r['vorhanden']}, unvollständig {r.get('unvollstaendig', 0)}; "
            f"ausgefallene Stunden vorher {len(r['vorher'])}, nachher {len(r['nachher'])}.")
    log(f"Nachtragen: Dateien {len(files)}; abgelegt {zahl['gesichert']}, schon vorhanden {zahl['vorhanden']}, unvollständig {zahl['unvollstaendig']}, "
        f"Fehler {zahl['fehler']}.")
    nachher = luecken_je_tag(api)
    for tag in sorted(set(vorher) | set(nachher)):
        if vorher.get(tag, 0) != nachher.get(tag, 0):
            log(f"Nachtragen: ausgefallene Stunden {tag}: vorher {vorher.get(tag, 0)}, nachher {nachher.get(tag, 0)}.")
    log(f"Nachtragen: ausgefallene Stunden gesamt vorher {sum(vorher.values())}, nachher {sum(nachher.values())}.")
    if zahl["fehler"] or not files:
        log(f"Nachtragen: Zweig \"{IMPORT}\" bleibt stehen (Fehler oder leer) – bitte melden.")
        return "fehler"
    api._req("DELETE", f"/repos/{api.repo}/git/refs/heads/{IMPORT}")
    log(f"Nachtragen: Zweig \"{IMPORT}\" gelöscht.")
    return "fertig"


if __name__ == "__main__":
    sys.exit(0 if run() in ("fertig", "leer") else 1)
