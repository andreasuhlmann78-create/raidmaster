"""
RaidMaster-Bot – Start-Wächter des Starters (BOT-UPDATE1 f, ab Bot 1.5.226).

Anlass 29.12.2026: Nach einem kaputten Update startete der Bot 5 Std. 24 Min. lang immer wieder neu, ohne dass es jemand merkte –
der Starter (launcher.py) hat keine Discord-Verbindung, und der Bot selbst kam nie bis "bereit".

Der Starter ruft hier auf:
- vor jedem Start start_vermerken(): zählt die Starts der letzten 15 Min. (data/launcher_starts.json) und löscht data/bereit;
  mehr als 2 Starts in 15 Min. -> Alarm.
- 5 Min. nach einem Start ohne data/bereit -> Alarm (der Bot schreibt data/bereit in on_ready über bereit_melden()).

Ein Alarm schreibt eine Zeile "alarm=…" in /var/lib/raidmaster-status/status.txt (falls der Ordner existiert) und schickt höchstens
1 Nachricht je Stunde über die Discord-REST-Schnittstelle in den Bot-Kanal. Nur Standardbibliothek (der Starter soll auch ohne
die Pakete des Bots laufen). Der Token steht nie im Protokoll. Jeder Fehler hier wird nur protokolliert – der Starter läuft immer weiter.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

FENSTER = 15 * 60          # Sekunden: Zeitraum für die Start-Zählung
MAX_STARTS = 2             # mehr als so viele Starts im Fenster -> Alarm
BEREIT_FRIST = 5 * 60      # Sekunden nach dem Start, bis data/bereit da sein muss
ALARM_ABSTAND = 60 * 60    # höchstens 1 Discord-Meldung je Stunde
STATUS_DIR = "/var/lib/raidmaster-status"
API = "https://discord.com/api/v10"


def _pfad(base: str, name: str) -> str:
    return os.path.join(base, "data", name)


def _lies(p: str, leer):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return leer


def _schreib(p: str, daten) -> None:
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(daten, f)
    os.replace(tmp, p)


def bereit_pfad(base: str) -> str:
    return _pfad(base, "bereit")


def bereit_melden(base: str) -> None:
    """Vom Bot in on_ready aufgerufen: der Starter sieht daran, dass dieser Start bis "bereit" kam."""
    try:
        os.makedirs(os.path.dirname(bereit_pfad(base)), exist_ok=True)
        with open(bereit_pfad(base), "w", encoding="utf-8") as f:
            f.write(str(int(time.time())))
    except OSError:
        pass


def ist_bereit(base: str) -> bool:
    return os.path.isfile(bereit_pfad(base))


def start_vermerken(base: str, jetzt: float | None = None) -> int:
    """Vor jedem Start: data/bereit löschen, Start vermerken. Liefert die Zahl der Starts in den letzten 15 Min. (inkl. diesem)."""
    jetzt = time.time() if jetzt is None else jetzt
    try:
        os.remove(bereit_pfad(base))
    except OSError:
        pass
    p = _pfad(base, "launcher_starts.json")
    alt = _lies(p, [])
    starts = [t for t in alt if isinstance(t, (int, float)) and 0 <= jetzt - t < FENSTER] + [jetzt]
    try:
        _schreib(p, starts)
    except OSError:
        pass
    return len(starts)


def zu_viele(anzahl: int) -> bool:
    return anzahl > MAX_STARTS


def _status_zeile(text: str, jetzt: float, folder: str) -> bool:
    if not os.path.isdir(folder):
        return False
    ziel = os.path.join(folder, "status.txt")
    try:
        with open(ziel, encoding="utf-8") as f:
            zeilen = [z for z in f.read().splitlines() if z and not z.startswith("alarm=")]
    except OSError:
        zeilen = []
    zeilen.append("alarm=" + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(jetzt)) + " " + text.replace("\n", " "))
    tmp = ziel + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("\n".join(zeilen) + "\n")
        os.chmod(tmp, 0o644)
        os.replace(tmp, ziel)
        return True
    except OSError:
        return False


def _kanal_und_token(base: str) -> tuple[str, str]:
    cfg = _lies(os.path.join(base, "config.json"), {})
    if not isinstance(cfg, dict):
        return "", ""
    kanal = str(cfg.get("botcmd_channel_id") or cfg.get("officer_channel_id") or "")
    token = str(cfg.get("token") or "")
    return kanal, token


def _senden(base: str, text: str, version: str) -> str:
    """Eine Nachricht über die REST-Schnittstelle. Liefert "" bei Erfolg, sonst eine Fehlerbeschreibung OHNE Token."""
    kanal, token = _kanal_und_token(base)
    if not kanal.isdigit() or not token:
        return "kein Bot-Kanal oder Token in der Konfiguration"
    req = urllib.request.Request(
        f"{API}/channels/{kanal}/messages",
        data=json.dumps({"content": text[:1900], "allowed_mentions": {"parse": []}}).encode("utf-8"),
        headers={"Authorization": "Bot " + token, "Content-Type": "application/json",
                 "User-Agent": f"DiscordBot (raidmaster-starter, {version})"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return "" if 200 <= r.status < 300 else f"HTTP {r.status}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001 – Netz, DNS, Zeitüberschreitung …
        return type(e).__name__


def alarm(base: str, text: str, version: str = "", jetzt: float | None = None, folder: str = STATUS_DIR,
          senden=None) -> dict:
    """Alarm: Status-Zeile immer, Discord höchstens 1× je Stunde. Wirft nie. Liefert, was geschah (für Protokoll und Tests)."""
    jetzt = time.time() if jetzt is None else jetzt
    ergebnis = {"status": False, "gesendet": False, "fehler": ""}
    try:
        ergebnis["status"] = _status_zeile(text, jetzt, folder)
        p = _pfad(base, "launcher_alarm.json")
        vorher = _lies(p, {})
        letzter = vorher.get("zeit") if isinstance(vorher, dict) else None     # None = noch nie gesendet
        if isinstance(letzter, (int, float)) and not isinstance(letzter, bool) and 0 <= jetzt - letzter < ALARM_ABSTAND:
            ergebnis["fehler"] = "Discord-Meldung ausgelassen (schon eine in der letzten Stunde)"
            return ergebnis
        fehler = (senden or _senden)(base, "🚨 Starter: " + text, version)
        if fehler:
            ergebnis["fehler"] = fehler
        else:
            ergebnis["gesendet"] = True
            try:
                _schreib(p, {"zeit": jetzt})
            except OSError:
                pass
    except Exception as e:  # noqa: BLE001 – der Starter darf nie an seinem Wächter scheitern
        ergebnis["fehler"] = type(e).__name__
    return ergebnis
