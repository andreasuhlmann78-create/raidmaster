"""UP-FREMD-ZENTRAL (Entscheid des Nutzers 03.12.2026 19:28): AHledger-Tabelle stündlich 24/7 aus GitHub Actions in den Zweig "ahledger" des
PRIVATEN Daten-Repos – im selben Format wie die Uploader ab 2.3.35 (ahledger.txt + fremd.json, EIN Commit ohne Vorgänger, von = "zentral").

Läuft in GitHub Actions (Python-Bordmittel). Nutzt fremd.py und daten.py des Uploaders unverändert (eine Quelle für Prüfungen und Teilen):
  * dieselben Regeln wie ein Uploader im Teilen-Modus (Fremd._tick_shared): Tabelle < 1 Std. -> nichts; Abruf eines anderen < 1 Std. oder Retry-After
    -> nichts; "holt gerade" eines anderen < 5 Min. -> nichts; sonst Vermerk, Nachlesen, Abruf mit If-None-Match aus fremd.json; 304 -> nur Vermerk neu;
    gültige Tabelle (parse_table: Kopf, Markt, Zeit, Anzahl, 9 Felder) -> teilen; ungültige -> NICHT geteilt.
  * User-Agent wie der Uploader: "RaidMasterUploader/<Version> (AHSentinel)". Kein Schlüssel.
  * Ausgabe ins Actions-Protokoll: nur Ergebnis, Status, Zahl der Items – NIE die Tabelle (keine Artefakte, keine Logs mit Inhalt).
MARKT-ALLE S2c (maerkte.py): danach weitere gemeldete Forever-Märkte in den Zweig "maerkte" (je Markt ≤ 1 Abruf/Std.).
MARKT-ALLIANZ1: dazu immer die vier EU-Allianz-Märkte (maerkte.FEST); ihr Verlauf vor und nach dem Abruf in den Zweig "verlauf-maerkte".
UP-FREMD-VERLAUF (verlauf.py): vor und nach dem Schritt wird der Stand im Zweig "ahledger" in den Zweig "verlauf" gesichert (kein Abruf).
Umgebung: DATEN_REPO / DATEN_TOKEN (eigenes Job-Repo mit Schlüssel) oder GITHUB_REPOSITORY / GITHUB_TOKEN (Workflow im Daten-Repo).
"""
from __future__ import annotations

import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UPLOADER = os.path.dirname(HERE)
sys.path.insert(0, UPLOADER)
import daten  # noqa: E402
import fremd  # noqa: E402
import verlauf  # noqa: E402
import eigen  # noqa: E402
import gehirn  # noqa: E402
import maerkte  # noqa: E402
import verlauf_maerkte  # noqa: E402
import preisdb  # noqa: E402


def uploader_version() -> str:
    with open(os.path.join(UPLOADER, "uploader.py"), encoding="utf-8") as f:
        m = re.search(r'^VERSION = "([0-9.]+)"', f.read(), re.M)
    return m.group(1) if m else "0"


# AHL-MAIL1 (Entscheid des Nutzers 16.12.2026 04:50): eine verworfene AHledger-Lieferung ist eine WARNUNG (Lauf grün, keine Mail). ERNST (rot -> Mail):
# eigener Fehler (Ausnahme, Schreiben/Push), AHledger sperrt (401/403), VERWORFEN_ROT verworfene Lieferungen in Folge oder letzte gute Tabelle älter als ALT_ROT.
VERWORFEN_ROT = 3
ALT_ROT = 6 * 3600
ERNST_HTTP = ("401", "403")


# GEHIRN-SPEICHER1 (Supervisor 17.12. 09:20): Der Job lief auf dem Runner "stunde" mit exit 137 (Speicher) ab. Je Lauf: freier Speicher, Grenze der
# Steuergruppe (cgroup) und Spitze je Schritt ins Protokoll; das Gehirn (letzter Schritt, nach dem Ablegen der Tabelle) bekommt eine eigene Grenze
# für den Adressraum (jetzt + GEHIRN_ANTEIL × frei). Wird sie erreicht -> MemoryError -> "speicher", rot mit Meldung, statt "Killed".
GEHIRN_ANTEIL = 0.5


def _kb(datei: str, feld: str) -> int | None:
    try:
        with open(datei, encoding="ascii") as f:
            for zeile in f:
                if zeile.startswith(feld + ":"):
                    return int(zeile.split()[1])
    except (OSError, ValueError, IndexError):
        return None
    return None


def cgroup_grenze_mb() -> int | None:
    """Speichergrenze der eigenen Steuergruppe (cgroup v2 memory.max bzw. v1 limit_in_bytes), MB; None = keine/unbekannt."""
    for datei in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
        try:
            with open(datei, encoding="ascii") as f:
                w = f.read().strip()
        except OSError:
            continue
        if w.isdigit() and int(w) < 1 << 60:
            return int(w) // 2**20
        return None
    return None


def spitze_mb() -> int:
    try:
        import resource
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
    except (ImportError, OSError):
        return 0


def speicher_zeile(wo: str) -> str:
    frei = _kb("/proc/meminfo", "MemAvailable")
    cg = cgroup_grenze_mb()
    return (f"Speicher {wo}: frei {frei // 1024 if frei is not None else '?'} MB, Grenze Steuergruppe {f'{cg} MB' if cg is not None else 'keine'}, "
            f"Spitze bisher {spitze_mb()} MB.")


def gehirn_grenze(log) -> tuple | None:
    """Adressraum-Grenze fürs Gehirn setzen; Rückgabe: alte Grenze (zum Zurücksetzen) oder None (nicht setzbar)."""
    try:
        import resource
    except ImportError:
        return None
    frei, jetzt = _kb("/proc/meminfo", "MemAvailable"), _kb("/proc/self/status", "VmSize")
    if frei is None or jetzt is None:
        return None
    cg = cgroup_grenze_mb()
    budget_kb = int(frei * GEHIRN_ANTEIL)
    if cg is not None:
        budget_kb = min(budget_kb, int(max(0, cg * 1024 - (_kb("/proc/self/status", "VmRSS") or 0)) * GEHIRN_ANTEIL))
    alt = resource.getrlimit(resource.RLIMIT_AS)
    try:
        neu = (jetzt + budget_kb) * 1024
        if alt[1] != resource.RLIM_INFINITY:
            neu = min(neu, alt[1])                                            # nie über der harten Grenze (sonst ValueError)
        if alt[0] != resource.RLIM_INFINITY:
            neu = min(neu, alt[0])                                            # eine schon engere Grenze bleibt
        resource.setrlimit(resource.RLIMIT_AS, (neu, alt[1]))
    except (ValueError, OSError) as e:
        log(f"Gehirn: Speicher-Grenze nicht setzbar ({type(e).__name__}) – ohne Grenze.")
        return None
    log(f"Gehirn: Speicher-Grenze {max(0, neu // 1024 - jetzt) // 1024} MB zusätzlich ({int(GEHIRN_ANTEIL * 100)} % des freien"
        + (", begrenzt durch bestehende Grenze" if neu < (jetzt + budget_kb) * 1024 else "") + ").")
    return alt


def verworfen_zaehlen(sh, res: str, now: float) -> dict:
    """Zähler im Vermerk des Zweigs "ahledger" (verworfen_folge, verworfen_zuletzt) und Alter der letzten guten Tabelle ("geholt").
    Der Zähler gilt nur, solange seit dem letzten Verwerfen keine gute Tabelle kam (geholt ≤ verworfen_zuletzt); eine gute Tabelle eines Uploaders
    schreibt einen neuen Vermerk ohne Zähler. Schreibt nur bei res == "verworfen" (ein Commit). {"folge": n, "alter_s": s|None}"""
    meta, tsha = sh.read()
    geholt = float(meta.get("geholt") or 0)
    folge = 0
    if res == "verworfen":
        if int(meta.get("verworfen_folge") or 0) > 0 and float(meta.get("verworfen_zuletzt") or 0) >= geholt:
            folge = int(meta["verworfen_folge"])
        folge += 1
        sh.write(dict(meta, verworfen_folge=folge, verworfen_zuletzt=int(now)), table_sha=tsha)
    stand = float(meta.get("stand") or 0)
    return {"folge": folge, "alter_s": int(now - geholt) if tsha and geholt else None,
            "stand_alter_s": int(now - stand) if tsha and stand else None,                    # AHL-STALL1: Alter der Daten selbst
            "letzter": str(meta.get("abruf_ergebnis") or ""), "abruf": int(meta.get("abruf") or 0)}


def ausgang(r: str, i: dict) -> tuple[int, list[str]]:
    """AHL-MAIL1: (Exit-Code, Zeilen fürs Protokoll im GitHub-Format). 0 = grün (auch bei Warnung), 1 = rot (Mail an den Nutzer)."""
    ernst = []
    if r == "fehler":
        ernst.append("AHledger zentral: eigener Fehler")
    if r in ERNST_HTTP:
        ernst.append(f"AHledger antwortet {r} (gesperrt?)")
    for teil in ("verlauf", "verlauf_maerkte"):
        if "fehler" in i.get(teil, []):
            ernst.append(f"{teil}: Fehler")
    for teil in ("eigen", "gehirn", "maerkte"):
        if i.get(teil) == "fehler":
            ernst.append(f"{teil}: Fehler")
    if i.get("gehirn") == "speicher":                                        # GEHIRN-SPEICHER1
        ernst.append("Gehirn: Speicher-Grenze erreicht – Parameter nicht neu (Tabelle abgelegt)")
    a = i.get("ahl") or {}
    folge, alter = int(a.get("folge") or 0), a.get("alter_s")
    if folge >= VERWORFEN_ROT:
        ernst.append(f"AHledger-Lieferung {folge}× in Folge verworfen – Preisquelle weg")
    if alter is not None and alter > ALT_ROT:
        ernst.append(f"letzte gute AHledger-Tabelle {alter / 3600:.1f} Std. alt (Grenze {ALT_ROT // 3600} Std.)")
    st_alter = a.get("stand_alter_s")
    if st_alter is not None and st_alter > ALT_ROT and not (alter is not None and alter > ALT_ROT):
        ernst.append(f"Horde-Tabelle: Daten von AHledger {st_alter / 3600:.1f} Std. alt (Grenze {ALT_ROT // 3600} Std.)")
    if i.get("gehirn") == "abgelaufen":
        ernst.append("Gehirn: AHledger-Tabelle zu alt – Parameter wären schon abgelaufen, nichts ins Spiel gelegt")
    if i.get("gehirn") in ("journal_unlesbar", "journal_verlust"):           # GEHIRN-GEDAECHTNIS1
        ernst.append(f"Gehirn: {i['gehirn'].replace('_', ' ')} – nichts geschrieben, altes Journal bleibt")
    if ernst and a.get("letzter"):
        ernst.append(f"letzter Abruf {time.strftime('%d.%m. %H:%M', time.gmtime(a.get('abruf') or 0))} UTC: {a['letzter']}")
    zeilen = [f"::error::{e}" for e in ernst]
    if r == "verworfen" and folge < VERWORFEN_ROT:
        zeilen.append(f"::warning::AHledger-Lieferung verworfen ({folge}× in Folge, rot ab {VERWORFEN_ROT}×)"
                      + (f"; letzte gute Tabelle {alter / 3600:.1f} Std. alt" if alter is not None else "") + " – nichts geschrieben, Lauf grün.")
    return (1 if ernst else 0), zeilen


def http_get(url: str, headers: dict):
    """(Status, Kopf, Inhalt) – Zertifikat geprüft; HTTP-Fehler als Status (429/503 mit Retry-After)."""
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60, context=ssl.create_default_context()) as r:
            return r.status, dict(r.headers), r.read(fremd.MAX_BYTES + 1)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), b""


def run(env=None, get=None, sleep=time.sleep, clock=time.time, log=print, api=None, info=None, grenze_setzen=True) -> str:
    """info (dict, optional) bekommt "verlauf": Ergebnisse der Verlaufs-Sicherung vor und nach dem Schritt (UP-FREMD-VERLAUF)."""
    env = os.environ if env is None else env
    repo = env.get("DATEN_REPO") or env.get("GITHUB_REPOSITORY") or ""
    token = env.get("DATEN_TOKEN") or env.get("GITHUB_TOKEN") or ""
    if api is None:
        if not repo or not token:
            log("Fehler: DATEN_REPO/GITHUB_REPOSITORY und DATEN_TOKEN/GITHUB_TOKEN fehlen.")
            return "fehler"
        api = daten.GitHubAPI(repo, token)
    info = {} if info is None else info
    vl = verlauf.Verlauf(api, log=log, clock=clock)

    def sichern():
        # UP-FREMD-VERLAUF: nur lesen + in den Zweig "verlauf" schreiben, nie ein Abruf bei AHledger. Ein Fehler hier stoppt den Abruf nicht.
        try:
            r = vl.sichern()
        except Exception as e:  # noqa: BLE001
            log(f"Verlauf: Fehler ({type(e).__name__}: {str(e)[:200]}) – Stand nicht gesichert.")
            r = "fehler"
        info.setdefault("verlauf", []).append(r)

    sichern()                                         # Stand eines Uploaders (Reserve) sichern, bevor ein neuer Abruf ihn ersetzt
    st: dict = {}
    lines: list[str] = []
    f = fremd.Fremd({"fremdpreise": True}, st, lambda: None, lines.append, uploader_version(), None, None,
                    get=get or http_get, clock=clock, shared=fremd.Shared(api, fremd.ZENTRAL, sleep=sleep))
    f._say_once = lambda *a, **k: None                # kein AddOns-Ordner in Actions – Hinweis unnötig
    res = f._tick_shared(clock())
    try:                                              # AHL-MAIL1: Zähler/Alter; ein Fehler hier ist ernst (Schreiben scheitert) -> rot
        info["ahl"] = verworfen_zaehlen(f.shared, res, clock())
    except Exception as e:  # noqa: BLE001
        log(f"AHledger zentral: Zähler nicht geschrieben ({type(e).__name__}: {str(e)[:200]}).")
        res = "fehler"
    s = st.get("fremd") or {}
    log(f"AHledger zentral: Ergebnis {res}; Status {s.get('status') or '-'}; Items {s.get('items') or '-'}; Weg {s.get('weg') or '-'}")
    ahl = info.get("ahl") or {}
    if res == "wartet" and ahl.get("letzter"):                # AHL-STALL1: warum gewartet wird und was der letzte Abruf ergab (ohne Schlüssel)
        log(f"AHledger zentral: letzter Abruf {time.strftime('%d.%m. %H:%M', time.gmtime(ahl.get('abruf') or 0))} UTC – {ahl['letzter']}; "
            f"Tabelle {(ahl.get('alter_s') or 0) / 3600:.1f} Std. alt.")
    for line in lines:                                # nur Zählwerte/Gründe, nie Tabelleninhalt
        log(line.split(" Abgleich:")[0])
    sichern()                                         # eigener neuer Stand (bei 304/aktuell: nichts Neues -> nichts geschrieben)

    def sichern_maerkte():
        # MARKT-ALLIANZ1: Verlauf der festen Märkte – nur lesen (Zweig "maerkte") + eigener Zweig; ein Fehler stoppt nichts. VOR dem Abruf (ein
        # Stand, dessen Sichern im letzten Lauf scheiterte, wird sonst von maerkte.py ersetzt) und DANACH (eigener neuer Stand).
        try:
            r = verlauf_maerkte.VerlaufMaerkte(api, log=log, clock=clock).sichern()
        except Exception as e:  # noqa: BLE001
            log(f"Verlauf Märkte: Fehler ({type(e).__name__}: {str(e)[:200]}) – unser Markt und Verlauf nicht betroffen.")
            r = "fehler"
        info.setdefault("verlauf_maerkte", []).append(r)

    sichern_maerkte()
    try:                                              # MARKT-ALLE S2c: weitere gemeldete Forever-Märkte (eigener Zweig "maerkte") – stoppt nichts
        info["maerkte"] = maerkte.Maerkte(api, get or http_get, uploader_version(), sleep=sleep, clock=clock, log=log).lauf()
    except Exception as e:  # noqa: BLE001
        log(f"Märkte: Fehler ({type(e).__name__}: {str(e)[:200]}) – unser Markt, Verlauf und Auswertung nicht betroffen.")
        info["maerkte"] = "fehler"
    sichern_maerkte()                                 # MARKT-ALLIANZ1: neue Stände der festen Märkte (eigener Zweig "verlauf-maerkte")
    try:                                              # UP-AUSWERTUNG1 Teil 2: eigene Scans gegen AHledger – nie ein Abruf, stoppt nichts
        info["eigen"] = eigen.Eigen(api, log=log).lauf()
    except Exception as e:  # noqa: BLE001
        log(f"Eigene Scans: Fehler ({type(e).__name__}: {str(e)[:200]}) – Abruf und Verlauf nicht betroffen.")
        info["eigen"] = "fehler"
    log(speicher_zeile("vor dem Gehirn"))           # GEHIRN-SPEICHER1: Tabelle, Verlauf, Märkte, eigene Scans sind hier schon abgelegt
    alt_grenze = gehirn_grenze(log) if grenze_setzen else None
    try:                                              # GEHIRN-PLUS Stufe 1: Parameter aus eigenen Scans + aktueller Tabelle – stoppt nichts
        info["gehirn"] = gehirn.Gehirn(api, log=log, clock=clock).lauf()
    except MemoryError:
        log("Gehirn: ABGEBROCHEN – Speicher-Grenze erreicht, nichts geschrieben (Tabelle und Verlauf sind schon abgelegt).")
        info["gehirn"] = "speicher"
    except Exception as e:  # noqa: BLE001
        log(f"Gehirn: Fehler ({type(e).__name__}: {str(e)[:200]}) – Abruf, Verlauf und Auswertung nicht betroffen.")
        info["gehirn"] = "fehler"
    finally:
        if alt_grenze is not None:
            import resource
            resource.setrlimit(resource.RLIMIT_AS, alt_grenze)
    log(speicher_zeile("nach dem Gehirn"))
    # PREIS-DB1 Stufe 1 (nur Schreiben): neue Stunden/Tage aller Märkte NACH den Commits in die Preis-DB – ohne Variable PREISDB nichts; stoppt nie.
    # Nach dem Gehirn und NACH dem Zurücksetzen seiner Speicher-Grenze (GEHIRN-SPEICHER1) – die Preis-DB läuft nie unter der Gehirn-Grenze.
    info["preisdb"] = preisdb.nach_lauf(api, env, log=log, quellen=("stunde", "tag"), clock=clock, aufrufer="stunde")
    return res


def main(log=print, **kw) -> int:
    """Ein Lauf + Exit-Code nach AHL-MAIL1. Ausnahmen (z. B. Push scheitert vor dem Zähler) gehen durch -> Python endet mit 1 (rot)."""
    i: dict = {}
    r = run(info=i, log=log, **kw)
    code, zeilen = ausgang(r, i)
    for z in zeilen:
        log(z)
    return code


if __name__ == "__main__":
    sys.exit(main())
