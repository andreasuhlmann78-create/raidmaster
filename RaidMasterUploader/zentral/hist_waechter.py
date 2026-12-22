"""AUFTRAG HIST-WAECHTER1 (Nutzer 07.12. 07:50 "voll automatisieren", Ergänzung 07:52 "voll automatisch, egal was passiert – auch wenn es 3× keine
Daten gibt"; Supervisor be4a8d85). Läuft im Job-Repo alle 30 Min. (hist_waechter.yml) und hält drei Abläufe am Laufen – ohne Zutun von Nutzer,
Supervisor oder Projekt:

  historie.yml  (Kette Preisgeschichte): soll laufen, solange waehle_markt() einen offenen Markt mit Tabelle findet. Läuft/wartet keiner und ist der
                letzte seit RUHE_KETTE (20 Min.) beendet -> anstossen. "Erfolg" = mehr Items geholt als beim letzten Blick (Summe über alle Märkte).
  ahledger.yml  (Stunden-Job): kein erfolgreicher Lauf seit 2 Std. und keiner läuft/wartet -> anstossen. "Erfolg" = ein neuer erfolgreicher Lauf.
  training.yml  (Training): dasselbe mit 5 Std.
  waechter_training.yml (Wächter-Training, WAECHTER-TRAIN1, Supervisor 44ee1bed / c0fe7b46): angestossen nur im Fenster, wenn seit Fenster-Beginn
                kein erfolgreicher Lauf da ist – ANLAUF stündlich in den 3 Stunden jedes 4-Std.-Blocks ohne Marktwert-Training (Fenster 58 Min.),
                nach "aufgeholt" ab 01, 05, 09, 13, 17, 21 UTC (2 Std. nach dem Marktwert-Training, Fenster 110 Min.). Training und Wächter-
                Training werden nie nebeneinander angestossen (läuft/wartet das andere -> nichts, nächster Wächter-Lauf).

NIE AUFGEBEN (Ergänzung 07:52): bleibt der Erfolg nach einem Anstoss aus (gestoppt, 403, 404, 429, Netzfehler, Lauf rot, ohne Ergebnis), wird weiter
angestossen mit wachsender Pause PAUSEN_MIN 5 -> 15 -> 30 -> 60 Min., danach höchstens alle 60 Min. Der Wächter selbst läuft alle 30 Min., kürzere
Pausen werden darum auf den nächsten Wächter-Lauf aufgerundet. Erfolg setzt die Stufe zurück. Die Abläufe selbst halten ihre Grenzen ein (285/Min.,
429-Regel mit nicht_vor im Index): ein zu früher Anstoss endet dort sofort "gebremst", ohne AHledger-Abruf.
RUNNER WEG: wartet ein Lauf länger als QUEUE_MAX_MIN (20 Min.) auf einen Runner -> diesen Lauf abbrechen und mit inputs.runner = "ubuntu-latest"
neu anstossen (hat der Ablauf kein solches Eingabefeld: ohne). Auch das zählt als Anstoss (gleiche Pausen-Stufen).
NIE ZWEI LÄUFE: angestossen wird nur, wenn keiner läuft oder wartet; die Abläufe haben dazu je eine concurrency-Gruppe.

ERGÄNZUNG SUPERVISOR 07:53: (a) NACHZIEHEN – sind alle Märkte fertig, hält das tägliche Nachziehen (historie.waehle_nachziehen, range 7d, Antworten werden
vereinigt) die Kette am Laufen; Erfolg = neue Abrufzeiten im Index. (b) SPEICHER – je Lauf Grösse des Daten-Repos und der Zweige historie* + grösste
Datei; Meldung ab 70 % von 5 GB (Repo) bzw. 100 MB (Datei), höchstens 1× je Tag; nie wird etwas gelöscht. (c) FORMAT – historie.py stoppt nach 3 Antworten
ohne Pflichtfelder ("format", rot) und schreibt index "format_geaendert"; der Wächter meldet "Format geändert" 1× je Ereignis.
MELDUNGEN (nie Preise, nie Namen, nie Geheimnisse) – stehen im Protokoll und in waechter.json "meldungen" (Zweig "waechter" im Daten-Repo; der Bot
kann sie von dort lesen – Auslieferung über den Bot ist Sache des Discord-Projekts):
  "Kette <Ablauf> steht seit x Std. – Grund … – Wächter versucht weiter (nächster Versuch in n Min.)"  höchstens 1× je 6 Std. und erst ab Stufe 1
  (= ein Anstoss hat nicht geholfen); "<Ablauf> läuft wieder" 1×; "Markt <Kennung> fertig" und "alle Märkte fertig" je 1×.
"""
from __future__ import annotations

import calendar
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import historie  # noqa: E402

API = "https://api.github.com"
ZWEIG, DATEI = "waechter", "waechter.json"
PAUSEN_MIN = (5, 15, 30, 60)          # danach immer 60
RUHE_KETTE = 20 * 60
QUEUE_MAX_MIN = 20
MELDE_ABSTAND = 6 * 3600
MELDUNGEN_MAX = 50
ABLAEUFE = {"historie.yml": {"art": "kette", "name": "Preisgeschichte"},
            "ahledger.yml": {"art": "takt", "name": "Stunden-Job", "max_alter": 2 * 3600},
            "training.yml": {"art": "takt", "name": "Training", "max_alter": 5 * 3600, "nicht_neben": "waechter_training.yml"},
            # AUFTRAG WAECHTER-TRAIN1 (Anstoss 44ee1bed, Takt Nutzer 00:25–00:27 / Supervisor c0fe7b46). Marktwert-Training unverändert 03:41, 07:41, …
            # UTC (Stunden ≡ 3 mod 4). ANLAUF: in den drei übrigen Stunden jedes 4-Std.-Blocks je 1× Wächter-Training (Fenster FENSTER_MIN_ANLAUF);
            # nach "aufgeholt" (modus "wechsel" in waechter_training.json): 1:1 alle 2 Std. -> 01, 05, 09, 13, 17, 21 UTC (Fenster FENSTER_MIN).
            # Nie neben dem Marktwert-Training (und umgekehrt); läuft/wartet ein Lauf, fällt der Anstoss aus (kein Stau).
            "waechter_training.yml": {"art": "fenster", "name": "Wächter-Training", "nicht_neben": "training.yml",
                                      "stunden": (1, 5, 9, 13, 17, 21), "stunden_anlauf": tuple(h for h in range(24) if h % 4 != 3)}}
FENSTER_MIN = 110                     # Wechsel: spätester Anstoss 02:50 (bei 01) + timeout 30 Min. -> fertig vor dem Marktwert-Training 03:41
FENSTER_MIN_ANLAUF = 58               # Anlauf: spätester Anstoss 02:58 (bei 02) + timeout 30 Min. -> fertig vor 03:41; nie in die nächste Stunde
ZWEIG_WT, DATEI_WT = "waechter-training", "waechter_training.json"


def wt_modus(api) -> str:
    """"anlauf" (Standard, auch ohne/unlesbare Datei) oder "wechsel" – aus dem Ergebnis des Wächter-Trainings (nur lesen)."""
    try:
        head = api.head(ZWEIG_WT)
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == DATEI_WT), None) if head else None
        d = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
    except (ValueError, AttributeError):
        d = {}
    return "wechsel" if isinstance(d, dict) and d.get("modus") == "wechsel" else "anlauf"
WARTEND = ("queued", "waiting", "pending", "requested")


def iso(t: str | None) -> int:
    if not t:
        return 0
    return calendar.timegm(time.strptime(t[:19], "%Y-%m-%dT%H:%M:%S"))


def fenster_beginn(jetzt: int, stunden) -> int:
    """Beginn (volle Stunde UTC) des letzten Fensters ≤ jetzt."""
    t = jetzt - jetzt % 3600
    for _ in range(25):
        if time.gmtime(t).tm_hour in stunden:
            return t
        t -= 3600
    return 0


def pause(stufe: int) -> int:
    return PAUSEN_MIN[min(max(stufe, 0), len(PAUSEN_MIN) - 1)] * 60


def std(sek: float) -> str:
    return f"{sek / 3600:.1f}".replace(".", ",")


def entscheide(datei: str, runs: list[dict], jetzt: int, st: dict, soll: bool, erfolg: bool, grund: str = "") -> tuple[tuple, list[str]]:
    """Reine Entscheidung je Ablauf. runs: neueste zuerst ({id, status, conclusion, created_at, updated_at}). st: Zustand dieses Ablaufs (wird geändert).
    soll: der Ablauf sollte jetzt laufen (Kette: Markt offen; Takt: letzter Erfolg zu alt). erfolg: seit dem letzten Blick Fortschritt.
    Rückgabe ((Aktion, Lauf-Id oder None), Meldungen); Aktion "nichts" | "anstossen" | "ausweichen"."""
    a = ABLAEUFE[datei]
    meld: list[str] = []
    if erfolg:
        if st.get("steht_seit") and st.get("gemeldet"):
            meld.append(f"{a['name']} läuft wieder.")
        st.update({"stufe": 0, "letzter_anstoss": 0, "steht_seit": 0, "gemeldet": 0, "grund": ""})
    offen = [r for r in runs if r.get("status") != "completed"]
    if offen:
        alt = [r for r in offen if r.get("status") in WARTEND and jetzt - iso(r.get("created_at")) > QUEUE_MAX_MIN * 60]
        if alt and soll and jetzt - int(st.get("letzter_anstoss") or 0) >= pause(int(st.get("stufe") or 0)):
            # ALLE wartenden Läufe abbrechen (nicht nur den neuesten): ein älterer wartender Lauf hält sonst die concurrency-Gruppe, der neue
            # Lauf auf ubuntu-latest bleibt "pending" dahinter (Befund 22.12., Server weg: 05:16 queued blockierte den Ausweich-Lauf 06:38).
            ids = [r.get("id") for r in offen if r.get("status") in WARTEND]
            return _anstoss(a, st, jetzt, "Lauf wartet > 20 Min. auf einen Runner", meld, ("ausweichen", ids))
        return ("nichts", None), meld
    if not soll:
        if st.get("steht_seit"):
            st.update({"stufe": 0, "letzter_anstoss": 0, "steht_seit": 0, "gemeldet": 0, "grund": ""})
        return ("nichts", None), meld
    fertig = [r for r in runs if r.get("status") == "completed"]
    ende = iso(fertig[0].get("updated_at")) if fertig else 0
    if a["art"] == "kette" and ende and jetzt - ende < RUHE_KETTE:
        return ("nichts", None), meld
    if st.get("letzter_anstoss") and jetzt - int(st["letzter_anstoss"]) < pause(int(st.get("stufe") or 0)):
        return ("nichts", None), meld                                    # Pause der Stufe noch nicht um
    g = grund or (f"letzter Lauf {fertig[0].get('conclusion') or 'ohne Ergebnis'}" if fertig else "kein Lauf gefunden")
    return _anstoss(a, st, jetzt, g, meld, ("anstossen", None), seit=ende or jetzt)


def _anstoss(a, st, jetzt, grund, meld, aktion, seit=None):
    if st.get("letzter_anstoss"):                                         # der letzte Anstoss brachte keinen Erfolg -> nächste Stufe
        st["stufe"] = int(st.get("stufe") or 0) + 1
    st["letzter_anstoss"] = jetzt
    st["steht_seit"] = int(st.get("steht_seit") or seit or jetzt)
    st["grund"] = grund
    if int(st.get("stufe") or 0) >= 1 and jetzt - int(st.get("gemeldet") or 0) >= MELDE_ABSTAND:
        meld.append(f"{'Kette ' if a['art'] == 'kette' else ''}{a['name']} steht seit {std(jetzt - st['steht_seit'])} Std. – Grund: {grund} – Wächter versucht weiter "
                    f"(nächster Versuch in {pause(st['stufe']) // 60} Min.).")
        st["gemeldet"] = jetzt
    return aktion, meld


class GitHubJob:
    """Job-Repo über die GitHub-API (GITHUB_TOKEN mit actions: write). get/post austauschbar für Tests."""

    def __init__(self, repo: str, token: str, opener=None):
        self.repo, self.token = repo, token
        self.open = opener or urllib.request.urlopen

    def _req(self, method: str, pfad: str, body: dict | None = None):
        req = urllib.request.Request(API + pfad, method=method, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json",
                                              "X-GitHub-Api-Version": "2022-11-28"})
        with self.open(req, timeout=30) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}

    def runs(self, datei: str) -> list[dict]:
        return (self._req("GET", f"/repos/{self.repo}/actions/workflows/{datei}/runs?per_page=10") or {}).get("workflow_runs") or []

    def letzter_erfolg(self, datei: str) -> int:
        r = (self._req("GET", f"/repos/{self.repo}/actions/workflows/{datei}/runs?status=success&per_page=1") or {}).get("workflow_runs") or []
        return iso(r[0].get("updated_at")) if r else 0

    def anstossen(self, datei: str, ref: str, runner: str | None = None):
        body = {"ref": ref}
        if runner:
            try:
                return self._req("POST", f"/repos/{self.repo}/actions/workflows/{datei}/dispatches", dict(body, inputs={"runner": runner}))
            except urllib.error.HTTPError as e:
                if e.code != 422:                                         # 422 = Ablauf kennt kein Eingabefeld "runner" -> ohne
                    raise
        return self._req("POST", f"/repos/{self.repo}/actions/workflows/{datei}/dispatches", body)

    def abbrechen(self, run_id) -> None:
        try:
            self._req("POST", f"/repos/{self.repo}/actions/runs/{run_id}/cancel")
        except urllib.error.HTTPError as e:
            if e.code != 409:                                             # 409 = schon fertig
                raise


def kette_lage(api, rng: str, now: float, log) -> dict:
    """Lage der Preisgeschichte über alle Märkte: haupt = ein Markt für rng offen; nachziehen = ein Markt fällig zum täglichen Nachziehen (a);
    fortschritt = Summe der Abrufzeiten aller Index-Einträge (steigt bei JEDEM neuen Abruf, auch beim Nachziehen); fertig = Märkte mit rng fertig;
    format = [(Markt, Zeit, fehlende Felder)] aus index "format_geaendert" (c)."""
    import maerkte
    import fremd
    summe, fertig, fmt = 0, [], []
    for m in (fremd.MARKT,) + tuple(maerkte.FEST):
        head = api.head(historie.zweig_fuer(m))
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == historie.INDEX), None) if head else None
        try:
            idx = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
        except ValueError:
            idx = {}
        for v in (idx.get("items") or {}).values():
            if isinstance(v, dict):
                summe += sum(int(e[1]) for e in v.values() if isinstance(e, list) and len(e) > 1 and isinstance(e[1], (int, float)))
        if (idx.get("fertig") or {}).get(rng):
            fertig.append(m)
        f = idx.get("format_geaendert")
        if isinstance(f, dict):
            fmt.append((m, int(f.get("zeit") or 0), list(f.get("fehlend") or [])))
    markt, _ = historie.waehle_markt(api, rng, now, log)
    nz = historie.waehle_nachziehen(api, now, log) if markt is None else None
    return {"haupt": markt is not None, "nachziehen": nz is not None, "fortschritt": summe, "fertig": fertig, "format": fmt}


SPEICHER_REPO_KB = 5 * 1024 * 1024    # (b) GitHub empfiehlt ein Repo unter ~5 GB
SPEICHER_DATEI = 100 * 1024 * 1024    # (b) harte Grenze je Datei 100 MB
SPEICHER_ANTEIL = 0.7


def speicher(api) -> dict:
    """HIST-WAECHTER1 (b): Grösse des Daten-Repos (GitHub "size", KB) und je Zweig historie* (Summe der Dateien, Bytes) + grösste Datei."""
    import maerkte
    import fremd
    out = {"repo_kb": int((api.repo_info() or {}).get("size") or 0), "zweige": {}, "groesste": ["", 0]}
    for m in (fremd.MARKT,) + tuple(maerkte.FEST):
        z = historie.zweig_fuer(m)
        head = api.head(z)
        if not head:
            continue
        ents = api.tree(head)
        out["zweige"][z] = sum(int(e.get("size") or 0) for e in ents)
        for e in ents:
            if int(e.get("size") or 0) > out["groesste"][1]:
                out["groesste"] = [f"{z}:{e.get('path')}", int(e.get("size") or 0)]
    return out


def speicher_meldung(sp: dict) -> str:
    teile = []
    if sp["repo_kb"] >= SPEICHER_ANTEIL * SPEICHER_REPO_KB:
        teile.append(f"Daten-Repo {sp['repo_kb'] / 1048576:.2f} GB (≥ 70 % von 5 GB)")
    if sp["groesste"][1] >= SPEICHER_ANTEIL * SPEICHER_DATEI:
        teile.append(f"Datei {sp['groesste'][0]} {sp['groesste'][1] / 1048576:.1f} MB (≥ 70 % von 100 MB)")
    if not teile:
        return ""
    return ("Speicher: " + "; ".join(teile) + " – bitte verdichten planen (Vorschlag im Bericht); der Wächter löscht nie etwas.")


SCHLUESSEL_AKTIV_TAGE = 60          # nur Rechner, die in den letzten 60 Tagen geliefert haben


def schluessel_meldungen(api, jetzt: int, gemeldet: list) -> list[str]:
    """UPLOADER-SCHLÜSSEL (Plan 07.12. 09:06, angenommen 08.12. 11:50: Bot-Warnung über den Lese-Weg wie die Wächter-Meldungen, KEIN zusätzlicher
    Lese-Schlüssel): stand.json im Hauptzweig des Daten-Repos lesen; je Ablauftag (Uploader ab 2.3.45 schreibt "schluessel_ablauf" je Rechner) bei
    ≤ 30 / ≤ 7 Tagen bzw. abgelaufen EINE Meldung je Tag+Schwelle (gemeldet: Liste "JJJJ-MM-TT|Schwelle", wird ergänzt). Nie Rechner-Namen: nur Datum
    und Anzahl Rechner. Heute = Datum UTC."""
    head = api.head("main")
    sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == "stand.json"), None) if head else None
    stand = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
    je_tag: dict[str, int] = {}
    for v in (stand.values() if isinstance(stand, dict) else []):
        if isinstance(v, dict) and jetzt - int(v.get("zeit") or 0) <= SCHLUESSEL_AKTIV_TAGE * 86400:
            tag = daten.ablauf_tag(v.get("schluessel_ablauf"))
            if tag:
                je_tag[tag] = je_tag.get(tag, 0) + 1
    heute = time.strftime("%Y-%m-%d", time.gmtime(jetzt))
    out = []
    for tag, n in sorted(je_tag.items()):
        m = daten.ablauf_meldung(tag, heute)
        if not m or f"{tag}|{m[0]}" in gemeldet:
            continue
        gemeldet.append(f"{tag}|{m[0]}")
        wer = "1 Rechner" if n == 1 else f"{n} Rechner"
        out.append(m[1].replace("Prüfung: WARNUNG – der Schlüssel fürs Daten-Repo", f"Schlüssel fürs Daten-Repo ({wer})")
                   .replace("Neuen Schlüssel", "Am betroffenen Rechner neuen Schlüssel"))
    return out


# FOREVER-WACHE1 (Teil Bot ohne neuen Kanal): der Bot postet schon die MELDUNG-Zeilen dieses Wächters. Darum prüft er hier von aussen:
# (1) letzter abgeschlossener Lauf von forever.yml rot -> 1 Meldung je rote Folge, Entwarnung beim ersten grünen;
# (2) forever.json im Daten-Repo (Zweig forever) älter als FOREVER_ALT_S oder fehlt -> 1 Meldung je Zustand, Entwarnung bei frischem Stand.
# Nur Zeiten – nie Preise, Namen, Geheimnisse. Ein Fehler hier hält nichts anderes auf.
FOREVER_WORKFLOW = "forever.yml"
FOREVER_ZWEIG, FOREVER_META = "forever", "forever.json"
FOREVER_ALT_S = 3 * 3600


def _uhr(t: int) -> str:
    return time.strftime("%d.%m. %H:%M UTC", time.gmtime(t))


def forever_meldungen(job, api, jetzt: int, st: dict) -> list[str]:
    out: list[str] = []
    fertig = [r for r in job.runs(FOREVER_WORKFLOW) if r.get("status") == "completed"]
    if fertig:
        r = max(fertig, key=lambda x: (iso(x.get("updated_at")), x.get("id") or 0))
        if r.get("conclusion") == "failure":
            if not st.get("rot_seit"):
                st["rot_seit"] = iso(r.get("updated_at"))
                out.append(f"Forever-Preis: Lauf {_uhr(st['rot_seit'])} rot – Grund steht im Lauf-Protokoll (Schritt Wache); "
                           "die Uploader nehmen bei veralteter Tabelle die Zentral-Tabelle.")
        elif r.get("conclusion") == "success" and st.get("rot_seit"):
            out.append(f"Forever-Preis: wieder grün ({_uhr(iso(r.get('updated_at')))}), rot seit {_uhr(int(st['rot_seit']))}.")
            st["rot_seit"] = 0
    stand = 0
    head = api.head(FOREVER_ZWEIG)
    if head:
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == FOREVER_META), None)
        try:
            v = json.loads(api.blob_text(sha).decode("utf-8")).get("stand") if sha else 0
            stand = v if isinstance(v, int) and not isinstance(v, bool) and v > 0 else 0
        except (ValueError, AttributeError, UnicodeDecodeError):
            stand = 0
    alt = jetzt - stand > FOREVER_ALT_S
    if alt and not st.get("alt_gemeldet"):
        st["alt_gemeldet"] = 1
        out.append(f"Forever-Preis: Tabelle für die Uploader {'seit ' + _uhr(stand) + ' ohne neuen Stand (vor ' + std(jetzt - stand) + ' Std.)' if stand else 'fehlt oder unlesbar'}"
                   " – die Uploader nehmen die Zentral-Tabelle.")
    elif not alt and st.get("alt_gemeldet"):
        st["alt_gemeldet"] = 0
        out.append(f"Forever-Preis: Tabelle für die Uploader wieder frisch (Stand {_uhr(stand)}).")
    st["stand"] = stand
    return out


def lies_zustand(api) -> tuple[dict, str | None]:
    head = api.head(ZWEIG)
    if not head:
        return {"format": 1, "ablaeufe": {}, "meldungen": [], "maerkte_fertig": []}, None
    sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == DATEI), None)
    try:
        z = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
    except ValueError:
        z = {}
    z.setdefault("format", 1)
    z.setdefault("ablaeufe", {})
    z.setdefault("meldungen", [])
    z.setdefault("maerkte_fertig", [])
    return z, head


def schreibe_zustand(api, z: dict, head: str | None):
    commit = api.commit("Wächter: Zustand (ohne Vorgänger)", api.make_tree({DATEI: api.blob(json.dumps(z, sort_keys=True, indent=1,
                                                                                                         ensure_ascii=False).encode("utf-8"))}))
    if head:
        api.set_ref(ZWEIG, commit)
    elif not api.create_ref(ZWEIG, commit):
        api.set_ref(ZWEIG, commit)


def lauf(job: GitHubJob, api, ref: str, rng: str, jetzt: int | None = None, log=print) -> dict[str, str]:
    """Ein Wächter-Durchgang. Rückgabe {Ablauf: Aktion}. Ein Fehler bei einem Ablauf hält die anderen nicht auf."""
    jetzt = int(time.time()) if jetzt is None else int(jetzt)
    z, head = lies_zustand(api)
    neu_meld: list[str] = []
    erg = {}
    for datei, a in ABLAEUFE.items():
        st = z["ablaeufe"].setdefault(datei, {})
        try:
            runs = job.runs(datei)
            if a["art"] == "kette":
                lage = kette_lage(api, rng, jetzt, lambda *_: None)
                soll = lage["haupt"] or lage["nachziehen"]                # (a) auch das tägliche Nachziehen hält die Kette am Laufen
                erfolg = lage["fortschritt"] > int(st.get("fortschritt") or 0)
                st["fortschritt"] = lage["fortschritt"]
                for m in lage["fertig"]:
                    if m not in z["maerkte_fertig"]:
                        z["maerkte_fertig"].append(m)
                        neu_meld.append(f"Markt {m} fertig (Preisgeschichte {rng}).")
                if not lage["haupt"] and lage["fertig"] and not st.get("alle_fertig_gemeldet"):
                    neu_meld.append(f"Alle Märkte fertig (Preisgeschichte {rng}).")
                    st["alle_fertig_gemeldet"] = 1
                elif lage["haupt"]:
                    st["alle_fertig_gemeldet"] = 0
                gemeldet_f = st.setdefault("format_gemeldet", [])
                grund = ""
                for m, zt, fehlt in lage["format"]:                       # (c) 1× je Ereignis
                    grund = f"Format der AHledger-Antwort geändert (fehlt: {', '.join(fehlt)})"
                    if f"{m}|{zt}" not in gemeldet_f:
                        gemeldet_f.append(f"{m}|{zt}")
                        neu_meld.append(f"Format geändert (Preisgeschichte, Markt {m}): fehlende Felder {', '.join(fehlt)} – alte Daten bleiben, "
                                        "Läufe stoppen nach 3 solchen Antworten, bis es geklärt ist.")
                st["format_gemeldet"] = gemeldet_f[-20:]
            else:
                ok = job.letzter_erfolg(datei)
                erfolg = ok > int(st.get("letzter_erfolg") or 0) and bool(st.get("letzter_erfolg"))
                st["letzter_erfolg"] = ok
                if a["art"] == "fenster":
                    modus = wt_modus(api)
                    stunden, fmin = (a["stunden"], FENSTER_MIN) if modus == "wechsel" else (a["stunden_anlauf"], FENSTER_MIN_ANLAUF)
                    beginn = fenster_beginn(jetzt, stunden)
                    im_fenster = jetzt - beginn < fmin * 60
                    soll = im_fenster and ok < beginn
                    grund = (f"kein erfolgreicher Lauf seit Fenster-Beginn {time.strftime('%H:%M', time.gmtime(beginn))} UTC"
                             + (f" (letzter vor {std(jetzt - ok)} Std.)" if ok else ""))
                    if not im_fenster and not erfolg:                     # ausserhalb: nichts anstossen, Stufe/Meldung bleiben bis zum Erfolg
                        erg[datei] = "nichts"
                        log(f"Wächter {a['name']}: nichts (ausserhalb des Fensters, Takt {modus})")
                        continue
                else:
                    soll = jetzt - ok > a["max_alter"]
                    grund = f"letzter erfolgreicher Lauf vor {std(jetzt - ok)} Std." if ok else "kein erfolgreicher Lauf gefunden"
                neben = a.get("nicht_neben")
                if soll and neben and any(r.get("status") != "completed" for r in job.runs(neben)):
                    erg[datei] = "nichts"                                 # nie gleichzeitig mit dem anderen Training: nächster Wächter-Lauf
                    log(f"Wächter {a['name']}: nichts ({ABLAEUFE[neben]['name']} läuft oder wartet)")
                    continue
            (aktion, run_id), meld = entscheide(datei, runs, jetzt, st, soll, erfolg, grund)
            if aktion == "ausweichen":
                for rid in (run_id if isinstance(run_id, list) else [run_id]):
                    job.abbrechen(rid)
                job.anstossen(datei, ref, runner="ubuntu-latest")
            elif aktion == "anstossen":
                job.anstossen(datei, ref)
            erg[datei] = aktion
            neu_meld += meld
            log(f"Wächter {a['name']}: {aktion}" + (f" (Stufe {st.get('stufe', 0)}, Grund: {st.get('grund')})" if aktion != "nichts" else ""))
        except Exception as e:  # noqa: BLE001 – ein Ablauf darf die anderen nie aufhalten
            erg[datei] = "fehler"
            log(f"Wächter {a['name']}: Fehler ({type(e).__name__}: {str(e)[:200]}) – nächster Versuch beim nächsten Wächter-Lauf.")
    try:                                                                   # (b) Speicher je Lauf messen, Meldung höchstens 1× je Tag
        sp = speicher(api)
        z["speicher"] = sp
        log(f"Wächter Speicher: Daten-Repo {sp['repo_kb'] / 1024:.0f} MB; " + ", ".join(f"{k} {v / 1048576:.0f} MB" for k, v in sp["zweige"].items())
            + f"; grösste Datei {sp['groesste'][1] / 1048576:.1f} MB.")
        sm = speicher_meldung(sp)
        if sm and jetzt - int(z.get("speicher_gemeldet") or 0) >= 86400:
            neu_meld.append(sm)
            z["speicher_gemeldet"] = jetzt
    except Exception as e:  # noqa: BLE001
        log(f"Wächter Speicher: Fehler ({type(e).__name__}: {str(e)[:200]}).")
    try:                                                                   # UPLOADER-SCHLÜSSEL: Ablauf der Schlüssel der Rechner
        neu_meld += schluessel_meldungen(api, jetzt, z.setdefault("schluessel_gemeldet", []))
        z["schluessel_gemeldet"] = z["schluessel_gemeldet"][-50:]
    except Exception as e:  # noqa: BLE001
        log(f"Wächter Schlüssel: Fehler ({type(e).__name__}: {str(e)[:200]}).")
    try:                                                                   # FOREVER-WACHE1: Lauf rot / Uploader-Tabelle alt
        neu_meld += forever_meldungen(job, api, jetzt, z.setdefault("forever", {}))
    except Exception as e:  # noqa: BLE001
        log(f"Wächter Forever: Fehler ({type(e).__name__}: {str(e)[:200]}).")
    for m in neu_meld:
        log("MELDUNG: " + m)
        z["meldungen"].append({"zeit": jetzt, "text": m})
    z["meldungen"] = z["meldungen"][-MELDUNGEN_MAX:]
    z["gerechnet"] = jetzt
    schreibe_zustand(api, z, head)
    return erg


def run(env=None, log=print) -> str:
    env = os.environ if env is None else env
    repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
    jrepo, jtoken = env.get("GITHUB_REPOSITORY") or "", env.get("GH_TOKEN") or ""
    if not (repo and token and jrepo and jtoken):
        log("Fehler: DATEN_REPO, DATEN_TOKEN, GITHUB_REPOSITORY und GH_TOKEN nötig.")
        return "fehler"
    rng = historie.RANGE_MIT if (env.get("AHLEDGER_KEY") or "").strip() else historie.RANGE_OHNE
    erg = lauf(GitHubJob(jrepo, jtoken), daten.GitHubAPI(repo, token), env.get("REF") or "main", rng, log=log)
    return "fehler" if all(v == "fehler" for v in erg.values()) else "ok"


if __name__ == "__main__":
    sys.exit(1 if run() == "fehler" else 0)
