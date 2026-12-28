"""BOT-RUNNER1 Frische-Alarm (Entscheid des Nutzers 06.12.2026 00:20, ab Bot 1.5.205): Meldung in #bot-befehle, wenn der letzte
ERFOLGREICHE Lauf des stündlichen Jobs im privaten Job-Repo älter als 2 Std. ist – höchstens 1 Meldung je Ausfall, Entwarnung bei Erholung.

Grund: Läuft der Job auf dem selbst betriebenen Runner und der Runner ist weg, wartet der Job still in der Warteschlange – der Anstoss von
cron-job.org meldet trotzdem "204". Nur dieser Alarm merkt es.

- Abfrage alle 15 Min.: GET /repos/<repo>/actions/workflows/<workflow>/runs?status=success&per_page=1 -> updated_at des neuesten Laufs.
  repo = config "jobrepo" (Standard andreasuhlmann78-create/goldsentinel-ahledger), workflow = config "jobrepo_workflow" (Standard ahledger.yml).
- Zugang: fein begrenzter Lese-Schlüssel (nur dieses Repo, Actions: Read, Metadata: Read). Der NUTZER trägt ihn auf dem Server ein –
  mit "sudo bash runner_einrichten.sh --frische-schluessel" (verdeckt) -> Datei frische_token.txt neben bot.py (nur der Bot liest, 600).
  Der Bot liest ihn bei jeder Abfrage frisch (kein Neustart nötig) und schreibt ihn nirgends hin. Fehlt er: nichts tun (eine Protokollzeile je Start).
- 401/403/404: einmal in #bot-befehle melden und nicht wiederholen, bis ein ANDERER Schlüssel eingetragen ist (wie D-CI2).
- Netzfehler/5xx: nur Protokoll; ein Ausfall von GitHub selbst löst keinen Alarm aus (kein Ergebnis = keine Aussage).
- state.json "frische_alarm": {"aktiv": bool, "letzter_ok": ISO-Zeit, "fehler": {"status", "token": SHA-256-Anfang}, "ablauf_gemeldet": Datum}.

Ab 1.5.206 (Befund Einrichtung 06.12. 01:19: beide Lese-Schlüssel laufen am 05.01.2027 ab):
- Ablauf-Warnung: GitHub sendet bei fein begrenzten Schlüsseln den Kopf "github-authentication-token-expiration". 7 Tage vorher (und erneut
  1 Tag vorher) 1 Meldung in #bot-befehle: Lese-Schlüssel frische-alarm UND sicherung-lesen erneuern (beide wurden gleichzeitig erzeugt).
- Wächter-Meldungen aus dem Job-Repo: siehe Abschnitt WAECHTER-MELDUNGEN unten (ab 1.5.210).
- Sicherungs-Wächter (sicherung_check, täglich): liest /var/lib/gs-sicherung/sicherung.txt (schreibt gs-sicherung). fehler > 0 oder letzter Lauf
  älter als 26 Std. -> 1 Meldung je neuem Zustand, Entwarnung bei Erholung. Sonst nur eine Protokollzeile.

Ab 1.5.208 (Auftrag "Runner beobachten", Supervisor 06.12. 01:35: Speicher-Spitze je Runner gegen die Grenzen, Bot unbeeinträchtigt):
- runner_check (alle 6 Std. mit dem Sicherungs-Wächter): "systemctl show" (ohne Rechte) für gs-runner-stunde, gs-runner-lang und raidmaster:
  ActiveState, MemoryCurrent, MemoryPeak, MemoryMax, NRestarts. Protokollzeile mit allen Werten (für die Berichte). Meldung in #bot-befehle nur bei
  neuem Zustand: Runner nicht "active" oder Spitze ≥ 90 % der Grenze (Hinweis: die Spitze zählt auch Datei-Zwischenspeicher mit, den der Kern vor
  einem Abbruch freigibt – Verdacht, zu messen, nicht sicher ein Problem). Ohne Runner (nicht eingerichtet) still.

Ab 1.5.209 (gemessen 07.12. 07:10 UTC): MemoryPeak lag bei beiden Runnern GENAU auf der Grenze (400/1200 MB), aber nur durch den
Datei-Zwischenspeicher: memory.stat anon 60/156 MB, file 125/200 MB, memory.events oom_kill 0 (max-Ereignisse 9'387/409 = Kern hat Zwischenspeicher
freigegeben). Die Spitze taugt also nicht als Alarm. Neu je Runner aus /sys/fs/cgroup/system.slice/<dienst>/: anon (echter Speicher) und oom_kill.
Meldung bei: nicht "active", NEUEN oom_kill (Zähler gestiegen) oder anon ≥ 90 % der Grenze. Spitze nur noch im Protokoll.
"""
from __future__ import annotations

import hashlib
import io
import os
import re
import zipfile
from datetime import datetime, timezone

from discord.ext import tasks

from kern import BASE, cfg, log, state

API = "https://api.github.com"
GRENZE_STD = 2.0
TOKEN_DATEI = "frische_token.txt"
STD_REPO = "andreasuhlmann78-create/goldsentinel-ahledger"
STD_WORKFLOW = "ahledger.yml"

_missing_told = False


def read_token(base: str | None = None) -> str:
    try:
        with open(os.path.join(base or BASE, TOKEN_DATEI), "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def token_id(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()[:12]


async def _get(url: str, token: str) -> tuple[int, dict, dict]:
    """Ein Aufruf; (HTTP-Status, JSON, Kopfzeilen). In Tests ersetzt."""
    import aiohttp
    headers = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "RaidMasterBot"}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as session:
        async with session.get(url, headers=headers) as resp:
            try:
                data = await resp.json(content_type=None)
            except Exception:  # noqa: BLE001
                data = {}
            return resp.status, data if isinstance(data, dict) else {}, dict(resp.headers)


async def _melden(text: str):
    from grund import post_bot_log
    await post_bot_log(text)


def _parse(ts: str) -> datetime | None:
    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except ValueError:
        return None


def _zeit(d: datetime) -> str:
    from zoneinfo import ZoneInfo
    return d.astimezone(ZoneInfo("Europe/Zurich")).strftime("%d.%m. %H:%M")


async def check(now: datetime | None = None) -> str:
    """Eine Prüfung. Liefert "kein_token", "gesperrt", "netz", "fehler_<status>", "kein_lauf", "ok", "alarm", "entwarnung", "alarm_laeuft"."""
    global _missing_told
    now = now or datetime.now(timezone.utc)
    token = read_token()
    if not token:
        if not _missing_told:
            _missing_told = True
            log.info("Frische-Alarm: kein Lese-Schlüssel (%s) – Prüfung ruht", TOKEN_DATEI)
        return "kein_token"
    st = state.data.setdefault("frische_alarm", {})
    bad = st.get("fehler") or {}
    if bad.get("token") == token_id(token):
        return "gesperrt"
    repo = (cfg.get("jobrepo") or STD_REPO).strip()
    wf = (cfg.get("jobrepo_workflow") or STD_WORKFLOW).strip()
    url = f"{API}/repos/{repo}/actions/workflows/{wf}/runs?status=success&per_page=1"
    try:
        status, data, headers = await _get(url, token)
    except Exception as e:  # noqa: BLE001
        log.warning("Frische-Alarm: GitHub nicht erreichbar (%s)", type(e).__name__)
        return "netz"
    if status in (401, 403, 404):
        st["fehler"] = {"status": status, "token": token_id(token)}
        state.save()
        await _melden(f"⚠️ Frische-Alarm: GitHub lehnt die Abfrage ab (Antwort {status}). Bitte den Lese-Schlüssel prüfen "
                      f"(nur das Job-Repo, Actions: Read). Bis ein anderer Schlüssel eingetragen ist, frage ich nicht mehr.")
        return f"fehler_{status}"
    if status != 200:
        log.warning("Frische-Alarm: GitHub antwortet %d", status)
        return f"fehler_{status}"
    await ablauf_check(headers, now)
    runs = data.get("workflow_runs") or []
    last = _parse(runs[0].get("updated_at")) if runs else None
    if last is None:
        log.warning("Frische-Alarm: kein erfolgreicher Lauf gefunden")
        return "kein_lauf"
    st["letzter_ok"] = last.isoformat()
    alt = (now - last).total_seconds() / 3600
    if alt > GRENZE_STD:
        if st.get("aktiv"):
            state.save()
            return "alarm_laeuft"
        st["aktiv"] = True
        state.save()
        await _melden(f"⚠️ AHledger-Stundenlauf: letzter erfolgreicher Lauf vor {alt:.1f} Std. ({_zeit(last)}). Läuft der Runner auf dem "
                      f"Bot-Server? Rückfall: Variable RUNNER_STUNDE im Job-Repo löschen -> Lauf wieder bei GitHub.")
        return "alarm"
    if st.get("aktiv"):
        st["aktiv"] = False
        state.save()
        await _melden(f"✅ AHledger-Stundenlauf wieder ok (letzter erfolgreicher Lauf {_zeit(last)}).")
        return "entwarnung"
    state.save()
    return "ok"


def _ablauf(headers: dict) -> datetime | None:
    """Ablaufzeit aus "github-authentication-token-expiration" (z. B. "2027-01-05 00:00:00 UTC" oder "… +0100")."""
    v = next((val for k, val in (headers or {}).items() if str(k).lower() == "github-authentication-token-expiration"), None)
    if not v:
        return None
    v = str(v).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S %Z", "%Y-%m-%d %H:%M:%S %z"):
        try:
            d = datetime.strptime(v, fmt)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


async def ablauf_check(headers: dict, now: datetime) -> str:
    """7 Tage und 1 Tag vor Ablauf je 1 Meldung. Liefert "keine_angabe", "ok", "gemeldet_7", "gemeldet_1", "schon_gemeldet"."""
    end = _ablauf(headers)
    if end is None:
        return "keine_angabe"
    st = state.data.setdefault("frische_alarm", {})
    tage = (end - now).total_seconds() / 86400
    stufe = "1" if tage <= 1 else "7" if tage <= 7 else None
    if stufe is None:
        return "ok"
    key = f"{end.date().isoformat()}/{stufe}"
    if st.get("ablauf_gemeldet") == key:
        return "schon_gemeldet"
    st["ablauf_gemeldet"] = key
    state.save()
    await _melden(f"🔑 Die Lese-Schlüssel „frische-alarm“ und „sicherung-lesen“ laufen am {_zeit(end)} ab (noch {max(0.0, tage):.0f} Tage). "
                  f"Bitte in GitHub neu erzeugen und auf dem Server eintragen (runner_einrichten.sh --frische-schluessel; für die Sicherung "
                  f"lese_token wie bei der Einrichtung). Sonst ruhen Alarm und Sicherung der privaten Repos.")
    return f"gemeldet_{stufe}"


SICHERUNG_DATEI = "/var/lib/gs-sicherung/sicherung.txt"
SICHERUNG_MAX_STD = 26


def _read_sicherung(path: str) -> dict | None:
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return None
    out = {"zeilen": []}
    for ln in lines:
        k, sep, v = ln.partition("=")
        if sep and k in ("zeit", "ok", "fehler"):
            out[k] = v.strip()
        elif ln.strip():
            out["zeilen"].append(ln.strip())
    return out


async def sicherung_check(now: datetime | None = None, path: str = SICHERUNG_DATEI) -> str:
    """Liefert "keine_datei", "ok", "meldung", "schon_gemeldet", "entwarnung"."""
    now = now or datetime.now(timezone.utc)
    info = _read_sicherung(path)
    if info is None:
        return "keine_datei"                                    # Sicherung nicht eingerichtet -> nichts melden
    st = state.data.setdefault("sicherung_waechter", {})
    problem = ""
    try:
        zeit = datetime.strptime(info.get("zeit", ""), "%Y%m%d-%H%M").replace(tzinfo=timezone.utc)
    except ValueError:
        zeit = None
    fehler = info.get("fehler", "")
    if fehler.startswith("platte"):
        problem = f"Platte fast voll ({fehler})"
    elif zeit is None:
        problem = "Status-Datei ohne gültige Zeit"
    elif (now - zeit).total_seconds() / 3600 > SICHERUNG_MAX_STD:
        problem = f"letzte Sicherung {_zeit(zeit)} – älter als {SICHERUNG_MAX_STD} Std."
    elif fehler not in ("", "0"):
        problem = f"{fehler} Fehler: " + "; ".join(z for z in info["zeilen"] if "ok " not in z)
    log.info("Sicherung: %s", problem or f"ok ({_zeit(zeit)}; " + "; ".join(info["zeilen"]) + ")")
    if problem:
        if st.get("problem") == problem:
            return "schon_gemeldet"
        st["problem"] = problem
        state.save()
        await _melden(f"⚠️ Sicherung auf dem Bot-Server: {problem}. Prüfen: sudo bash /opt/raidmaster/tools/sicherung_einrichten.sh --status")
        return "meldung"
    if st.get("problem"):
        st["problem"] = ""
        state.save()
        await _melden(f"✅ Sicherung wieder ok ({_zeit(zeit)}).")
        return "entwarnung"
    return "ok"


RUNNER_UNITS = ("gs-runner-stunde.service", "gs-runner-lang.service")
CGROUP = "/sys/fs/cgroup/system.slice"


def _cgroup(unit: str, root: str = CGROUP) -> dict:
    """anon (Byte) aus memory.stat und oom_kill aus memory.events; fehlt etwas: Schlüssel fehlt. In Tests ersetzt."""
    out = {}
    for fname, keys in (("memory.stat", ("anon", "file")), ("memory.events", ("oom_kill",))):
        try:
            with open(os.path.join(root, unit, fname), "r", encoding="utf-8") as f:
                for ln in f:
                    k, _, v = ln.partition(" ")
                    if k in keys:
                        out[k] = int(v)
        except (OSError, ValueError):
            pass
    return out
BOT_UNIT = "raidmaster.service"
SPITZE_ANTEIL = 0.9


def _systemctl_show(unit: str) -> dict:
    """systemctl show (ohne Rechte). In Tests ersetzt."""
    import subprocess
    try:
        out = subprocess.run(["systemctl", "show", unit, "-p", "LoadState", "-p", "ActiveState", "-p", "MemoryCurrent",
                              "-p", "MemoryPeak", "-p", "MemoryMax", "-p", "NRestarts"],
                             capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return {}
    return dict(ln.split("=", 1) for ln in out.splitlines() if "=" in ln)


def _mb(v: str | None) -> int | None:
    try:
        n = int(str(v))
    except (TypeError, ValueError):
        return None                                   # "[not set]", "infinity", leer
    return None if n >= 2 ** 62 else n // (1024 * 1024)


async def runner_check() -> str:
    """Liefert "keine_runner", "ok", "meldung", "schon_gemeldet", "entwarnung"."""
    import asyncio
    infos = {u: await asyncio.to_thread(_systemctl_show, u) for u in RUNNER_UNITS + (BOT_UNIT,)}
    cg = {u: await asyncio.to_thread(_cgroup, u) for u in infos}
    runner = {u: i for u, i in infos.items() if u in RUNNER_UNITS and i.get("LoadState") == "loaded"}
    if not runner:
        if not any(infos.values()):
            log.warning("Runner-Wächter: systemctl show liefert nichts (Verdacht: im Bot-Dienst nicht erlaubt) – Wächter ruht")
        return "keine_runner"
    st = state.data.setdefault("runner_waechter", {})
    kills = st.setdefault("oom_kill", {})
    # RUNNER-ABBRUCH1 (1.5.224): Ein Abbruch wegen der Speichergrenze kann den ganzen Runner-Dienst beenden (systemd OOMPolicy=stop);
    # Restart=always startet ihn 30 s später mit NEUER Steuergruppe – deren oom_kill-Zähler steht wieder auf 0, der Abbruch wäre unsichtbar.
    # Deshalb zusätzlich die Neustarts des Dienstes (systemd NRestarts, zählt bis zum nächsten Server-Neustart) vergleichen.
    neustarts = st.setdefault("neustarts", {})
    teile, probleme, keys = [], [], []          # keys = gleichbleibender Zustand (ohne schwankende Zahlen) gegen Wiederholungen
    for u, i in infos.items():
        name = u.replace(".service", "").replace("gs-runner-", "")
        cur, peak, lim = _mb(i.get("MemoryCurrent")), _mb(i.get("MemoryPeak")), _mb(i.get("MemoryMax"))
        c = cg.get(u) or {}
        anon = c["anon"] // (1024 * 1024) if "anon" in c else None
        oom = c.get("oom_kill")
        teile.append(f"{name} {i.get('ActiveState', '?')} jetzt {cur if cur is not None else '?'} MB (davon echt "
                     f"{anon if anon is not None else '?'} MB) · Spitze {peak if peak is not None else '?'} MB · Grenze "
                     f"{lim if lim is not None else 'keine'} · oom_kill {oom if oom is not None else '?'} · Neustarts {i.get('NRestarts', '?')}")
        if u in runner:
            if i.get("ActiveState") != "active":
                probleme.append(f"Runner {name} ist {i.get('ActiveState', '?')}")
                keys.append(f"{name}:{i.get('ActiveState', '?')}")
            if oom is not None:
                vorher = kills.get(u)
                if vorher is not None and oom > vorher:
                    probleme.append(f"Runner {name}: {oom - vorher} Abbruch/Abbrüche wegen Speichergrenze (oom_kill)")
                    keys.append(f"{name}:oom{oom}")
                kills[u] = oom
            try:
                nr = int(i.get("NRestarts", ""))
            except ValueError:
                nr = None
            if nr is not None:
                vorher = neustarts.get(u)
                if vorher is not None and nr > vorher:
                    probleme.append(f"Runner {name}: {nr - vorher} Neustart(s) des Dienstes seit der letzten Prüfung "
                                    "(oft nach Abbruch wegen Speichergrenze – Dienst-Protokoll ansehen)")
                    keys.append(f"{name}:neustart{nr}")
                neustarts[u] = nr
            if anon is not None and lim and anon >= SPITZE_ANTEIL * lim:
                probleme.append(f"Runner {name}: echter Speicher {anon} MB von {lim} MB")
                keys.append(f"{name}:speicher")
    log.info("Runner: %s", " | ".join(teile))
    problem = "; ".join(probleme)
    key = "; ".join(keys)
    if problem:
        if st.get("problem") == key:
            return "schon_gemeldet"
        st["problem"] = key
        state.save()
        await _melden(f"⚠️ Runner auf dem Bot-Server: {problem}. Prüfen: sudo bash /opt/raidmaster/tools/runner_einrichten.sh --status")
        return "meldung"
    if st.get("problem"):
        st["problem"] = ""
        state.save()
        await _melden("✅ Runner auf dem Bot-Server wieder ok.")
        return "entwarnung"
    state.save()                                        # oom_kill-Zähler merken
    return "ok"


@tasks.loop(hours=6)
async def sicherung_loop():
    try:
        await sicherung_check()
    except Exception:  # noqa: BLE001
        log.exception("Sicherungs-Wächter fehlgeschlagen")
    try:
        await runner_check()
    except Exception:  # noqa: BLE001
        log.exception("Runner-Wächter fehlgeschlagen")


# ---------------------------------------------------------------------------------------------------------------------------------------
# WAECHTER-MELDUNGEN (Auftrag Supervisor 07.12.2026 08:15, ab Bot 1.5.210): Der Wächter im Job-Repo (hist_waechter.yml, stündlich) schreibt Zeilen
# "MELDUNG: …" ins Lauf-Protokoll (nie Preise, Namen, Geheimnisse – hist_waechter.py). Der Bot liest mit dem Frische-Schlüssel (actions:read) die
# letzten abgeschlossenen Läufe, holt deren Protokoll (ZIP) und postet jede MELDUNG-Zeile 1× in #bot-befehle. Gemerkt: Lauf-IDs (state
# "waechter_meldungen": {"gesehen": [ids], "seit": ISO}). Erster Start: nur Läufe der letzten 2 Std. (keine Flut alter Meldungen).
# Höchstens 10 Zeilen je Prüfung (Rest als "… und N weitere"). Protokoll-Download: Weiterleitung OHNE Schlüssel holen (fremder Speicher-Host).
WAECHTER_WORKFLOW = "hist_waechter.yml"
WAECHTER_MAX_POST = 10
WAECHTER_ERSTSTART_STD = 2
_TS = re.compile(r"^\ufeff?\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z\s?")


def parse_meldungen(zip_bytes: bytes) -> list[str]:
    """Alle Zeilen "MELDUNG: …" aus einem Lauf-Protokoll (ZIP mit Textdateien je Schritt), ohne Zeitstempel, ohne Doppelte, in Reihenfolge."""
    out: list[str] = []
    try:
        zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except zipfile.BadZipFile:
        return out
    names = sorted(n for n in zf.namelist() if n.endswith(".txt"))
    # GitHub legt den ganzen Job zusätzlich als <n>_<job>.txt auf der obersten Ebene ab: Doppelte über den Text entfernen
    for n in names:
        for raw in zf.read(n).decode("utf-8", "replace").splitlines():
            ln = _TS.sub("", raw).strip()
            if ln.startswith("MELDUNG: "):
                text = ln[len("MELDUNG: "):].strip()
                if text and text not in out:
                    out.append(text)
    return out


async def _get_logs(url: str, token: str) -> tuple[int, bytes]:
    """Protokoll-ZIP holen: erster Aufruf mit Schlüssel ohne Weiterleitung, die Weiterleitung ohne Schlüssel. In Tests ersetzt."""
    import aiohttp
    headers = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "RaidMasterBot"}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60)) as session:
        async with session.get(url, headers=headers, allow_redirects=False) as resp:
            if resp.status in (301, 302, 303, 307, 308) and resp.headers.get("Location"):
                loc = resp.headers["Location"]
            else:
                return resp.status, b""
        async with session.get(loc, headers={"User-Agent": "RaidMasterBot"}) as resp2:
            if resp2.status != 200:
                return resp2.status, b""
            data = await resp2.content.read(20 * 1024 * 1024)        # Wächter-Protokolle sind klein; Obergrenze 20 MB
            return 200, data


async def waechter_check(now: datetime | None = None) -> str:
    """Liefert "kein_token", "gesperrt", "fehler_<status>", "netz", "keine_neuen" oder "gepostet_<n>"."""
    now = now or datetime.now(timezone.utc)
    token = read_token()
    if not token:
        return "kein_token"
    bad = (state.data.get("frische_alarm") or {}).get("fehler") or {}
    if bad.get("token") == token_id(token):
        return "gesperrt"                                   # Ablehnung meldet schon der Frische-Alarm (1×)
    repo = (cfg.get("jobrepo") or STD_REPO).strip()
    url = f"{API}/repos/{repo}/actions/workflows/{WAECHTER_WORKFLOW}/runs?status=completed&per_page=10"
    try:
        status, data, _h = await _get(url, token)
    except Exception as e:  # noqa: BLE001
        log.warning("Wächter-Meldungen: GitHub nicht erreichbar (%s)", type(e).__name__)
        return "netz"
    if status != 200:
        log.warning("Wächter-Meldungen: GitHub antwortet %d", status)
        return f"fehler_{status}"
    st = state.data.setdefault("waechter_meldungen", {})
    erst = "gesehen" not in st
    seen = set(st.setdefault("gesehen", []))
    runs = sorted(data.get("workflow_runs") or [], key=lambda r: r.get("id") or 0)
    texts: list[str] = []
    neu_ids: list[int] = []
    for r in runs:
        rid = r.get("id")
        if not rid or rid in seen:
            continue
        t = _parse(r.get("updated_at"))
        if erst and (t is None or (now - t).total_seconds() > WAECHTER_ERSTSTART_STD * 3600):
            neu_ids.append(rid)                             # erster Start: alte Läufe nur merken, nicht posten
            continue
        try:
            code, blob = await _get_logs(f"{API}/repos/{repo}/actions/runs/{rid}/logs", token)
        except Exception as e:  # noqa: BLE001
            log.warning("Wächter-Meldungen: Protokoll %s nicht geholt (%s) – nächster Versuch in 15 Min.", rid, type(e).__name__)
            break                                           # nicht als gesehen merken -> wird erneut versucht
        if code != 200:
            if code == 410 or code == 404:                  # Protokoll gelöscht/abgelaufen: nichts mehr zu holen
                neu_ids.append(rid)
                continue
            log.warning("Wächter-Meldungen: Protokoll %s -> %d – nächster Versuch in 15 Min.", rid, code)
            break
        texts += [x for x in parse_meldungen(blob) if x not in texts]
        neu_ids.append(rid)
    if neu_ids:
        st["gesehen"] = (st["gesehen"] + neu_ids)[-100:]
        state.save()
    if not texts:
        return "keine_neuen"
    for x in texts[:WAECHTER_MAX_POST]:
        await _melden("🛡️ Wächter (Job-Repo): " + x[:1800])
    if len(texts) > WAECHTER_MAX_POST:
        await _melden(f"🛡️ Wächter (Job-Repo): … und {len(texts) - WAECHTER_MAX_POST} weitere Meldungen (Lauf-Protokolle von {WAECHTER_WORKFLOW}).")
    return f"gepostet_{len(texts)}"


# ---------------------------------------------------------------------------------------------------------------------------------------
# PLATTE + PREIS-DB (PREIS-DB1 Server-Teil g, ARBEIT-1150 08.12.2026, ab Bot 1.5.212) – alle 15 Min. mit dem Frische-Alarm, ohne Netz:
# - Platte: freier Platz auf "/" < PLATTE_MIN_GB -> 1 Meldung je Zustand, Entwarnung bei Erholung (Lehre DC-UPL1: volle Platte legte den Bot lahm).
# - Preis-DB: /var/lib/gs-preisdb/status.txt (schreibt der Runner-Job von RaidMaster; Format "schluessel=wert" je Zeile: zeit=<UTC ISO>,
#   groesse_mb=<Zahl>, integrity=ok|<Text>, weitere Zeilen frei, z. B. zeilen_<markt>=<Zahl>). Meldung bei: letzte Schreibzeit > PREISDB_MAX_STD,
#   integrity ≠ ok, Grösse > PREISDB_MAX_MB. Fehlt die Datei (DB noch nicht eingerichtet): still.
PLATTE_MIN_GB = 8
PREISDB_STATUS = "/var/lib/gs-preisdb/status.txt"
PREISDB_MAX_STD = 3
PREISDB_MAX_MB = 6144


def _read_kv(path: str) -> dict | None:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return {k.strip(): v.strip() for k, sep, v in (ln.partition("=") for ln in f.read().splitlines()) if sep}
    except OSError:
        return None


async def _zustand(key: str, problem: str, ok_text: str, text: str | None = None) -> str:
    """Gemeinsame Regel: neue Probleme 1× melden, Entwarnung bei Erholung. `problem` ist der gemerkte Zustand (gleichbleibend), `text` die
    Meldung (darf Zahlen enthalten, die sich laufend ändern). Liefert "ok", "meldung", "schon_gemeldet", "entwarnung"."""
    st = state.data.setdefault("server_waechter", {})
    if problem:
        if st.get(key) == problem:
            return "schon_gemeldet"
        st[key] = problem
        state.save()
        await _melden(f"⚠️ {text or problem}")
        return "meldung"
    if st.get(key):
        st[key] = ""
        state.save()
        await _melden(f"✅ {ok_text}")
        return "entwarnung"
    return "ok"


async def platte_check(free_bytes: int | None = None) -> str:
    import shutil
    if free_bytes is None:
        try:
            free_bytes = shutil.disk_usage("/").free
        except OSError:
            return "unbekannt"
    gb = free_bytes / 1024 ** 3
    problem = "Platte fast voll" if gb < PLATTE_MIN_GB else ""          # gleichbleibender Zustand: freier Platz schwankt laufend
    text = (f"Platte des Bot-Servers fast voll: nur noch {gb:.1f} GB frei (Grenze {PLATTE_MIN_GB} GB). Prüfen: sudo du -sh /opt/raidmaster/* "
            f"/home/gsrunner/* | sort -h | tail")
    return await _zustand("platte", problem, f"Platte wieder ok ({gb:.1f} GB frei).", text)


async def preisdb_check(now: datetime | None = None, path: str = PREISDB_STATUS) -> str:
    now = now or datetime.now(timezone.utc)
    kv = _read_kv(path)
    if kv is None:
        return "keine_datei"
    probleme = []
    t = _parse(kv.get("zeit", ""))
    if t is None:
        probleme.append("Status ohne gültige Zeit")
    elif (now - t).total_seconds() / 3600 > PREISDB_MAX_STD:
        probleme.append(f"letzte Schreibzeit {_zeit(t)} (älter als {PREISDB_MAX_STD} Std.)")
    if kv.get("integrity", "") != "ok":
        probleme.append(f"Prüfung der DB: {kv.get('integrity', 'fehlt')[:100]}")
    try:
        mb = float(kv.get("groesse_mb", ""))
        if mb > PREISDB_MAX_MB:
            probleme.append(f"Grösse {mb / 1024:.1f} GB (> {PREISDB_MAX_MB / 1024:.0f} GB – Verdichtung prüfen)")
    except ValueError:
        pass
    problem = ("Preis-DB auf dem Bot-Server: " + "; ".join(probleme)) if probleme else ""
    return await _zustand("preisdb", problem, "Preis-DB wieder ok.")


@tasks.loop(minutes=15)
async def frische_loop():
    try:
        await check()
    except Exception:  # noqa: BLE001
        log.exception("Frische-Alarm fehlgeschlagen")
    try:
        await waechter_check()
    except Exception:  # noqa: BLE001
        log.exception("Wächter-Meldungen fehlgeschlagen")
    for name, fn in (("Platten-Wächter", platte_check), ("Preis-DB-Wächter", preisdb_check)):
        try:
            await fn()
        except Exception:  # noqa: BLE001
            log.exception("%s fehlgeschlagen", name)


STATUS_DIR = "/var/lib/raidmaster-status"


def write_status(version: str, now: datetime | None = None, folder: str = STATUS_DIR) -> bool:
    """BOT-RUNNER1 Neustart-Knopf: Version und "bereit"-Zeit für den Runner lesbar ablegen (der Runner sieht /opt/raidmaster nicht).
    Nur wenn der Ordner existiert (legt runner_einrichten.sh an). Keine Namen, keine Geheimnisse."""
    if not os.path.isdir(folder):
        return False
    now = now or datetime.now(timezone.utc)
    tmp = os.path.join(folder, "status.txt.tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(f"version={version}\nbereit={now.strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
        os.chmod(tmp, 0o644)
        os.replace(tmp, os.path.join(folder, "status.txt"))
        return True
    except OSError as e:
        log.warning("Status-Datei nicht geschrieben: %s", e)
        return False
