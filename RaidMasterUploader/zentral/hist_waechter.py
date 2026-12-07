"""AUFTRAG HIST-WAECHTER1 (Nutzer 07.12. 07:50 "voll automatisieren", Ergänzung 07:52 "voll automatisch, egal was passiert – auch wenn es 3× keine
Daten gibt"; Supervisor be4a8d85). Läuft im Job-Repo alle 30 Min. (hist_waechter.yml) und hält drei Abläufe am Laufen – ohne Zutun von Nutzer,
Supervisor oder Projekt:

  historie.yml  (Kette Preisgeschichte): soll laufen, solange waehle_markt() einen offenen Markt mit Tabelle findet. Läuft/wartet keiner und ist der
                letzte seit RUHE_KETTE (20 Min.) beendet -> anstossen. "Erfolg" = mehr Items geholt als beim letzten Blick (Summe über alle Märkte).
  ahledger.yml  (Stunden-Job): kein erfolgreicher Lauf seit 2 Std. und keiner läuft/wartet -> anstossen. "Erfolg" = ein neuer erfolgreicher Lauf.
  training.yml  (Training): dasselbe mit 5 Std.

NIE AUFGEBEN (Ergänzung 07:52): bleibt der Erfolg nach einem Anstoss aus (gestoppt, 403, 404, 429, Netzfehler, Lauf rot, ohne Ergebnis), wird weiter
angestossen mit wachsender Pause PAUSEN_MIN 5 -> 15 -> 30 -> 60 Min., danach höchstens alle 60 Min. Der Wächter selbst läuft alle 30 Min., kürzere
Pausen werden darum auf den nächsten Wächter-Lauf aufgerundet. Erfolg setzt die Stufe zurück. Die Abläufe selbst halten ihre Grenzen ein (285/Min.,
429-Regel mit nicht_vor im Index): ein zu früher Anstoss endet dort sofort "gebremst", ohne AHledger-Abruf.
RUNNER WEG: wartet ein Lauf länger als QUEUE_MAX_MIN (20 Min.) auf einen Runner -> diesen Lauf abbrechen und mit inputs.runner = "ubuntu-latest"
neu anstossen (hat der Ablauf kein solches Eingabefeld: ohne). Auch das zählt als Anstoss (gleiche Pausen-Stufen).
NIE ZWEI LÄUFE: angestossen wird nur, wenn keiner läuft oder wartet; die Abläufe haben dazu je eine concurrency-Gruppe.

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
            "training.yml": {"art": "takt", "name": "Training", "max_alter": 5 * 3600}}
WARTEND = ("queued", "waiting", "pending", "requested")


def iso(t: str | None) -> int:
    if not t:
        return 0
    return calendar.timegm(time.strptime(t[:19], "%Y-%m-%dT%H:%M:%S"))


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
            return _anstoss(a, st, jetzt, "Lauf wartet > 20 Min. auf einen Runner", meld, ("ausweichen", alt[0].get("id")))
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


def kette_lage(api, rng: str, now: float, log) -> tuple[bool, int, list[str]]:
    """(ein Markt offen, Summe geholter Items aller Märkte für rng, fertige Märkte)."""
    import maerkte
    import fremd
    summe, fertig = 0, []
    for m in (fremd.MARKT,) + tuple(maerkte.FEST):
        head = api.head(historie.zweig_fuer(m))
        sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == historie.INDEX), None) if head else None
        try:
            idx = json.loads(api.blob_text(sha).decode("utf-8")) if sha else {}
        except ValueError:
            idx = {}
        summe += sum(1 for v in (idx.get("items") or {}).values() if isinstance(v, dict) and v.get(rng))
        if (idx.get("fertig") or {}).get(rng):
            fertig.append(m)
    markt, _ = historie.waehle_markt(api, rng, now, log)
    return markt is not None, summe, fertig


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
                soll, summe, fertig = kette_lage(api, rng, jetzt, lambda *_: None)
                erfolg = summe > int(st.get("fortschritt") or 0)
                st["fortschritt"] = summe
                for m in fertig:
                    if m not in z["maerkte_fertig"]:
                        z["maerkte_fertig"].append(m)
                        neu_meld.append(f"Markt {m} fertig (Preisgeschichte {rng}).")
                if not soll and fertig and not st.get("alle_fertig_gemeldet"):
                    neu_meld.append(f"Alle Märkte fertig (Preisgeschichte {rng}).")
                    st["alle_fertig_gemeldet"] = 1
                elif soll:
                    st["alle_fertig_gemeldet"] = 0
                grund = ""
            else:
                ok = job.letzter_erfolg(datei)
                erfolg = ok > int(st.get("letzter_erfolg") or 0) and bool(st.get("letzter_erfolg"))
                st["letzter_erfolg"] = ok
                soll = jetzt - ok > a["max_alter"]
                grund = f"letzter erfolgreicher Lauf vor {std(jetzt - ok)} Std." if ok else "kein erfolgreicher Lauf gefunden"
            (aktion, run_id), meld = entscheide(datei, runs, jetzt, st, soll, erfolg, grund)
            if aktion == "ausweichen":
                job.abbrechen(run_id)
                job.anstossen(datei, ref, runner="ubuntu-latest")
            elif aktion == "anstossen":
                job.anstossen(datei, ref)
            erg[datei] = aktion
            neu_meld += meld
            log(f"Wächter {a['name']}: {aktion}" + (f" (Stufe {st.get('stufe', 0)}, Grund: {st.get('grund')})" if aktion != "nichts" else ""))
        except Exception as e:  # noqa: BLE001 – ein Ablauf darf die anderen nie aufhalten
            erg[datei] = "fehler"
            log(f"Wächter {a['name']}: Fehler ({type(e).__name__}: {str(e)[:200]}) – nächster Versuch beim nächsten Wächter-Lauf.")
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
