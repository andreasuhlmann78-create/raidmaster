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
- state.json "frische_alarm": {"aktiv": bool, "letzter_ok": ISO-Zeit, "fehler": {"status", "token": SHA-256-Anfang}}.
"""
from __future__ import annotations

import hashlib
import os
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


async def _get(url: str, token: str) -> tuple[int, dict]:
    """Ein Aufruf; (HTTP-Status, JSON). In Tests ersetzt."""
    import aiohttp
    headers = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "RaidMasterBot"}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as session:
        async with session.get(url, headers=headers) as resp:
            try:
                data = await resp.json(content_type=None)
            except Exception:  # noqa: BLE001
                data = {}
            return resp.status, data if isinstance(data, dict) else {}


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
        status, data = await _get(url, token)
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


@tasks.loop(minutes=15)
async def frische_loop():
    try:
        await check()
    except Exception:  # noqa: BLE001
        log.exception("Frische-Alarm fehlgeschlagen")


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
