"""FOREVER-VOLL1-ALT: die vor FOREVER-VOLL1 abgelegten UNVOLLSTÄNDIGEN Blizzard-Stände aus dem Verlauf nehmen – verschieben, nie löschen.

Einmalig von Hand (Job-Repo, workflow_dispatch). Standard ist der PROBELAUF (nichts geschrieben); nur mit AUSFUEHREN=ja wird verschoben.
Erkennung wie das zweite Netz (verlauf.unvollstaendig): Blizzard-Stand (forever/nachgetragen-forever) mit weniger als 85 % der Items des Medians der
Blizzard-Stände der 24 Std. davor (ab 6). Vergleich aus dem Index VOR dem Verschieben (so wie das Netz es zur Zeit des Stands gesehen hätte).
  unser Markt:   Zweig "verlauf",         verlauf/<Tag>/<HHMM>.csv.gz        -> verlauf-unvollstaendig/<Tag>/<HHMM>.csv.gz
  andere Märkte: Zweig "verlauf-maerkte", <k>/stunden/<Tag>/<HHMM>.csv.gz    -> <k>/unvollstaendig/<Tag>/<HHMM>.csv.gz
Der Index-Eintrag wird entfernt (Lücken neu gezählt, bytes_tag der Märkte abgezogen) und mit Grund in <Ordner>/liste.json festgehalten.
Inhalt jeder Datei bleibt Byte-gleich (gleicher Blob). Kein Leser liest die neuen Ordner (Gehirn, Training, Verdichten: nur "verlauf/" bzw.
"<k>/stunden/"). Ein Commit ohne Vorgänger je Zweig. Schon verdichtete Tage werden nicht angefasst (gemeldet).
Messung je verschobener Stunde (nur Protokoll): hat die Stunde danach noch einen Stand (welche Quelle)? Hat sie einen Historie-Stand?
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte as vm  # noqa: E402
import maerkte  # noqa: E402

UNSER_ORDNER = "verlauf-unvollstaendig/"
BLIZZARD = ("forever", "nachgetragen-forever")


def _zeit(t: int) -> str:
    return time.strftime("%d.%m. %H:%M", time.gmtime(int(t)))


def finden(staende: list, von_von, zahl_von) -> list[tuple[int, str, list]]:
    """[(Stand, Grund, Eintrag)] der unvollständigen Blizzard-Stände. von_von(s)/zahl_von(s): Quelle bzw. Item-Zahl eines Index-Eintrags."""
    bl = [(int(s[0]), int(zahl_von(s) or 0), s) for s in staende if von_von(s) in BLIZZARD]
    out = []
    for t, n, s in bl:
        g = verlauf.unvollstaendig(n, [m for t2, m, _ in bl if t - 86400 <= t2 < t])
        if g:
            out.append((t, g, s))
    return out


def _stunde_quellen(staende: list, t: int, von_von) -> list[str]:
    h = int(t) // 3600
    return sorted({str(von_von(s)) for s in staende if int(s[0]) // 3600 == h and int(s[0]) != int(t)})


def _markt(api, k, files, entries, log, idx_pfad, stunden_pfad, ziel_pfad, liste_pfad, von_von, zahl_von, bytes_tag: bool) -> dict:
    index = json.loads(api.blob_text(files[idx_pfad]).decode("utf-8"))
    staende = list(index.get("staende") or [])
    gefunden = finden(staende, von_von, zahl_von)
    vorher = len(index.get("luecken") or verlauf.luecken([int(s[0]) for s in staende]))
    weg, nicht = [], []
    for t, g, s in gefunden:
        q = stunden_pfad(t)
        if q not in files:
            nicht.append(t)
            log(f"Unvollständig {k}: Stand {_zeit(t)} UTC ({g}) – Datei fehlt (Tag verdichtet?), nicht angefasst.")
            continue
        weg.append((t, g, s, q))
    rest = [s for s in staende if not any(s is w[2] for w in weg)]
    nachher_lk = verlauf.luecken([int(s[0]) for s in rest]) if rest else []
    for t, g, s, q in weg:
        andere = _stunde_quellen(rest, t, von_von)
        log(f"Unvollständig {k}: Stand {_zeit(t)} UTC ({g}) -> verschoben; Stunde danach "
            + (f"mit Stand ({', '.join(andere)})" if andere else "LEER (Lücke)") + ".")
    log(f"Unvollständig {k}: verschoben {len(weg)}, ausgefallene Stunden vorher {vorher}, nachher {len(nachher_lk)}.")
    if not weg:
        return {"verschoben": 0, "vorher": vorher, "nachher": vorher}
    liste = []
    if files.get(liste_pfad):
        liste = json.loads(api.blob_text(files[liste_pfad]).decode("utf-8"))
    for t, g, s, q in weg:
        z = ziel_pfad(t)
        if z in files:
            raise ValueError(f"Ziel {z} gibt es schon – nichts überschrieben")
        entries[z] = files[q]                                             # derselbe Blob: Inhalt Byte-gleich
        entries.pop(q, None)
        liste.append({"stand": t, "grund": g, "eintrag": s, "von": q, "nach": z})
        if bytes_tag:
            tag = time.strftime("%Y-%m-%d", time.gmtime(t))
            bt = index.setdefault("bytes_tag", {})
            if tag in bt:
                bt[tag] = max(0, int(bt[tag]) - int(s[2] or 0))
    index["staende"] = rest
    index["luecken"] = nachher_lk
    index["luecken_zahl"] = len(nachher_lk)
    entries[idx_pfad] = api.blob(json.dumps(index, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    entries[liste_pfad] = api.blob(json.dumps(sorted(liste, key=lambda x: x["stand"]), sort_keys=True, indent=1).encode("utf-8"))
    return {"verschoben": len(weg), "vorher": vorher, "nachher": len(nachher_lk)}


def _commit(api, zweig, head, files, entries, text):
    base = api.tree_of.get(head) if head else None
    tree = api.make_tree(entries, base=base, old=files if base else None)
    api.set_ref(zweig, api.commit(f"{text} (ohne Vorgänger)", tree))


def run(env=None, log=print, api=None) -> str:
    env = os.environ if env is None else env
    ausfuehren = (env.get("AUSFUEHREN") or "").strip().lower() == "ja"
    if api is None:
        repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
        if not repo or not token:
            log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
            return "fehler"
        api = daten.GitHubAPI(repo, token)
    log("Unvollständige Stände: " + ("AUSFÜHREN – wird verschoben." if ausfuehren else "PROBELAUF – nichts wird geschrieben."))
    gesamt, fehler = 0, 0
    # unser Markt
    head = api.head(verlauf.BRANCH)
    if head:
        files = {e.get("path"): e.get("sha") for e in api.tree(head)}
        entries = dict(files)
        if files.get(verlauf.INDEX):
            try:
                r = _markt(api, "unser Markt", files, entries, log, verlauf.INDEX, verlauf.pfad,
                           lambda t: UNSER_ORDNER + verlauf.pfad(t)[len(verlauf.STUNDEN):], UNSER_ORDNER + "liste.json",
                           lambda s: s[1], lambda s: s[3] if len(s) > 3 else 0, False)
                gesamt += r["verschoben"]
                if ausfuehren and entries != files:
                    _commit(api, verlauf.BRANCH, head, files, entries, f"Verlauf: {r['verschoben']} unvollständige Stände verschoben")
            except Exception as e:  # noqa: BLE001
                fehler += 1
                log(f"Unvollständig unser Markt: Fehler ({type(e).__name__}: {str(e)[:200]}) – nichts geändert.")
    # weitere Märkte
    head = api.head(vm.ZWEIG)
    if head:
        files = {e.get("path"): e.get("sha") for e in api.tree(head)}
        entries = dict(files)
        n = 0
        for k in maerkte.FEST:
            if not files.get(vm.index_pfad(k)):
                continue
            probe = dict(entries)
            try:
                r = _markt(api, k, files, probe, log, vm.index_pfad(k), (lambda t, k=k: vm.pfad(k, t)),
                           (lambda t, k=k: f"{k}/unvollstaendig/" + vm.pfad(k, t)[len(f"{k}/stunden/"):]), f"{k}/unvollstaendig/liste.json",
                           lambda s: s[3] if len(s) > 3 else "ahledger", lambda s: s[1], True)
                entries = probe                                           # nur bei Erfolg übernehmen – ein Markt hält die anderen nie auf
                n += r["verschoben"]
            except Exception as e:  # noqa: BLE001
                fehler += 1
                log(f"Unvollständig {k}: Fehler ({type(e).__name__}: {str(e)[:200]}) – Markt nicht geändert.")
        gesamt += n
        if ausfuehren and entries != files:
            _commit(api, vm.ZWEIG, head, files, entries, f"Verlauf weiterer Märkte: {n} unvollständige Stände verschoben")
    log(f"Unvollständige Stände: gesamt {gesamt} " + ("verschoben." if ausfuehren else "würden verschoben (Probelauf).") + (f" Fehler {fehler}." if fehler else ""))
    return "fehler" if fehler else "fertig"


if __name__ == "__main__":
    sys.exit(0 if run() == "fertig" else 1)
