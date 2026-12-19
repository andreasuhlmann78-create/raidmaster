"""Offiziersrolle über ihre ROLLEN-ID (SICHER1, ab Bot 1.5.220) – für is_admin, /uploader an_offiziere und den Datenversand.

Es zählt genau EINE Rolle, festgelegt über ihre ID:
  1. "officer_role_id" in der Bot-Einstellung (config.json), falls dort eingetragen (der Bot schreibt die Einstellung nie);
  2. sonst die im Bot-Zustand gemerkte ID (state "offizier_rolle_id");
  3. sonst wird sie EINMAL festgelegt: die vom Bot bei der Einrichtung angelegte Rolle "Offizier" (server_setup), oder – auf einem
     bestehenden Server – die eine Rolle namens "Offizier", falls es GENAU EINE gibt. Gibt es keine oder mehrere: keine Offiziersrolle
     (Server-Besitzer und Gildenchef behalten ihre Rechte), 1 Meldung in den Bot-Kanal.
Eine festgelegte ID ändert sich nur, wenn die Rolle gelöscht wurde (dann Schritt 3 erneut) oder die Einstellung sie setzt.
Umbenennen der festgelegten Rolle ändert nichts (ID bleibt); eine zweite Rolle "Offizier" bekommt keine Rechte.
"""
from __future__ import annotations

import asyncio

from kern import cfg, log, state

STATE_KEY = "offizier_rolle_id"
MELDUNG_KEY = "offizier_rolle_meldung"
NAME = "offizier"


def _melden(text: str, art: str) -> None:
    """1 Meldung je Art (gemerkt im Zustand), im Bot-Kanal, falls der Bot läuft; sonst nur ins Protokoll."""
    if state.data.get(MELDUNG_KEY) == art:
        return
    state.data[MELDUNG_KEY] = art
    state.save()
    log.warning(text)
    try:
        import grund
        loop = asyncio.get_running_loop()
        loop.create_task(grund.post_bot_log(text))
    except (RuntimeError, ImportError, AttributeError):
        pass


def festlegen(rolle) -> None:
    """Vom Bot angelegte Rolle "Offizier" als die Offiziersrolle merken (server_setup), falls noch keine gültige gemerkt ist."""
    if rolle is None or _einstellung() is not None:
        return
    alt = state.data.get(STATE_KEY)
    guild = getattr(rolle, "guild", None)
    if alt and guild is not None and any(r.id == int(alt) for r in getattr(guild, "roles", [])):
        return
    state.data[STATE_KEY] = int(rolle.id)
    state.save()
    _melden(f"🔐 Offiziersrolle festgelegt: <@&{int(rolle.id)}> (nur diese Rolle gibt Bot-Adminrechte, nicht der Name).", f"fest:{int(rolle.id)}")


def _einstellung() -> int | None:
    v = cfg.get("officer_role_id") if isinstance(cfg, dict) else None
    try:
        return int(v) if v else None
    except (TypeError, ValueError):
        return None


def rolle_id(guild) -> int | None:
    """Die ID der Offiziersrolle oder None (keine Offiziersrolle)."""
    e = _einstellung()
    if e is not None:
        return e
    if guild is None:
        return None
    rollen = list(getattr(guild, "roles", []) or [])
    alt = state.data.get(STATE_KEY)
    if alt:
        try:
            alt = int(alt)
        except (TypeError, ValueError):
            alt = None
        if alt is not None and any(r.id == alt for r in rollen):
            return alt
    kandidaten = [r for r in rollen if str(getattr(r, "name", "")).strip().lower() == NAME]
    if len(kandidaten) == 1:
        state.data[STATE_KEY] = int(kandidaten[0].id)
        state.save()
        _melden(f"🔐 Offiziersrolle festgelegt: <@&{int(kandidaten[0].id)}> (nur diese Rolle gibt Bot-Adminrechte, nicht der Name).",
                f"fest:{int(kandidaten[0].id)}")
        return int(kandidaten[0].id)
    if alt is not None:
        state.data.pop(STATE_KEY, None)
        state.save()
    art = "keine" if not kandidaten else "mehrere"
    _melden("⚠️ Offiziersrolle unklar: " + ("keine Rolle „Offizier“ gefunden" if art == "keine" else
            f"{len(kandidaten)} Rollen heissen „Offizier“") + " – bis zur Klärung hat KEINE Rolle Bot-Adminrechte "
            "(Server-Besitzer und Gildenchef weiterhin). Klären: überzählige Rolle umbenennen/löschen oder officer_role_id in der Bot-Einstellung.",
            art)
    return None


def ist_offizier(member) -> bool:
    rid = rolle_id(getattr(member, "guild", None))
    return rid is not None and any(getattr(r, "id", None) == rid for r in getattr(member, "roles", []) or [])
