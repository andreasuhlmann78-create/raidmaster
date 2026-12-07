"""Begrüssung neuer Mitglieder (Wunsch des Nutzers 07.12.2026 18:03, ab Bot 1.5.211):
"wenn er im Discord joint und seine Freunde, dann empfange ihn mit dem DC-Bot und sage ihm hallo".

Anlass: Gilden-Anfrage per Direktnachricht am 07.12. (eine Gruppe; Einladungslink geschickt). Die Mitspieler kennen wir nicht beim Discord-Namen.
- Persönlich begrüsst wird, wer in der Liste "begruessung"/"vip" steht. Die Liste liegt NUR auf dem Server (state.json) – das Repo ist öffentlich,
  Spielernamen gehören nicht hinein. Eintragen: /begruessung-vip name:<Discord-Name> (Gildenchef/Offiziere, Antwort nur für den Aufrufer).
- Bis zum Ende des Zeitfensters (GRUPPE_BIS) bekommt JEDES neue Mitglied eine kurze Begrüssung – so werden die Mitspieler sicher empfangen, ohne sie
  beim Namen kennen zu müssen. Danach wieder still (wie vorher).
- Kanal #allgemein (sonst #willkommen); Nennung nur des Mitglieds; je Person höchstens 1× (state "begruessung"/"gegruesst"); nie Bots, keine
  Rollen, keine PN, nur der eigene Server.
- Ist eine eingetragene Person schon beigetreten (nach GRUPPE_SEIT), holt der Bot die Begrüssung 1× nach: beim Start und direkt beim Eintragen.
Hinweis: Die geplante Aufgabe "Discord und Zenial Betreuung" begrüsst neue Mitglieder ebenfalls (als Nutzer).
"""
from __future__ import annotations

from datetime import datetime, timezone

import discord

import grund
from grund import bot_guild, is_creator
from kern import cfg, log, state

bot = grund.bot
assert bot is not None, "begruessung_bot erst nach grund.bot = bot importieren"

GRUPPE_SEIT = datetime(2026, 12, 7, 11, 0, tzinfo=timezone.utc)      # Gilden-Anfrage mit Charakter-Liste (07.12. 10:52 UTC)
GRUPPE_BIS = datetime(2026, 12, 31, 23, 0, tzinfo=timezone.utc)


def _st() -> dict:
    return state.data.setdefault("begruessung", {})


def vip_names() -> set[str]:
    return {str(n).lower() for n in (state.data.get("begruessung") or {}).get("vip") or []}


def _channel(guild, name: str):
    return discord.utils.get(guild.text_channels, name=name)


def text_for(member, guild, vip: bool) -> str:
    bew = _channel(guild, "bewerbung")
    bew_s = bew.mention if bew else "#bewerbung"
    gname = cfg.get("guild_name") or guild.name
    if vip:
        return (f"👋 Hallo {member.mention}, schön, dass ihr da seid – willkommen bei **{gname}**! "
                f"Schreib kurz in {bew_s}, wer alles mitkommt (Charaktere mit Klasse und Stufe) – einer der Gründer meldet sich dann im Spiel "
                f"bei euch. Fragen gern hier oder per Direktnachricht an Rokan.")
    return (f"👋 Hallo {member.mention}, willkommen bei **{gname}**! Schön, dass du da bist. Schreib kurz in {bew_s}, wer du bist "
            f"(Charakter, Klasse, Stufe) – einer der Gründer meldet sich dann im Spiel. Kommst du mit einer Gruppe? Dann schreib gern dazu, mit wem.")


def should_greet(member, now: datetime) -> str | None:
    """"vip", "neu" oder None (nicht grüssen)."""
    if getattr(member, "bot", False):
        return None
    if member.id in set((state.data.get("begruessung") or {}).get("gegruesst") or []):
        return None
    if str(getattr(member, "name", "")).lower() in vip_names():
        return "vip"
    if now <= GRUPPE_BIS:
        return "neu"
    return None


async def greet(member, now: datetime | None = None) -> bool:
    now = now or datetime.now(timezone.utc)
    if not cfg.get("guild_id") or member.guild.id != int(cfg["guild_id"]):
        return False
    art = should_greet(member, now)
    if not art:
        return False
    guild = member.guild
    ch = _channel(guild, "allgemein") or _channel(guild, "willkommen")
    if ch is None:
        log.warning("Begrüssung: weder #allgemein noch #willkommen gefunden")
        return False
    try:
        await ch.send(text_for(member, guild, art == "vip"),
                      allowed_mentions=discord.AllowedMentions(users=[member], roles=False, everyone=False))
    except discord.HTTPException as e:
        log.warning("Begrüssung nicht gesendet: %s", e)
        return False
    _st().setdefault("gegruesst", []).append(member.id)
    state.save()
    log.info("Begrüssung (%s) in #%s gesendet", art, ch.name)
    return True


async def catch_up(guild, now: datetime | None = None) -> int:
    """Eingetragene Personen, die seit GRUPPE_SEIT schon beigetreten und noch nicht gegrüsst sind, 1× nachholen."""
    now = now or datetime.now(timezone.utc)
    vips, n = vip_names(), 0
    if not vips or guild is None:
        return 0
    for m in getattr(guild, "members", []) or []:
        if str(getattr(m, "name", "")).lower() in vips and getattr(m, "joined_at", None) and m.joined_at >= GRUPPE_SEIT:
            if await greet(m, now):
                n += 1
    return n


@bot.tree.command(name="begruessung-vip", description="Person persönlich begrüssen, sobald sie dem Server beitritt (Discord-Name)")
async def begruessung_vip_cmd(inter: discord.Interaction, name: str):
    if not is_creator(inter.user):
        await inter.response.send_message("Das dürfen nur der Gildenchef und die Offiziere.", ephemeral=True)
        return
    n = name.strip().lstrip("@").lower()
    if not n or len(n) > 40:
        await inter.response.send_message("Bitte den Discord-Namen angeben (z. B. so, wie er in der Direktnachricht steht).", ephemeral=True)
        return
    st = _st()
    lst = st.setdefault("vip", [])
    if n not in lst:
        lst.append(n)
    state.save()
    nach = await catch_up(bot_guild())
    await inter.response.send_message(
        f"Eingetragen. Der Bot begrüsst diese Person persönlich, sobald sie beitritt"
        + (" – sie war schon da und wurde eben begrüsst." if nach else ".")
        + f" Bis {GRUPPE_BIS.strftime('%d.%m.%Y')} bekommt ausserdem jedes neue Mitglied eine kurze Begrüssung.", ephemeral=True)
