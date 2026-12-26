"""Umfassende Tests TU1–TU6 (Bot 1.5.125, auftraege/Discord/anweisung-tests-umfassend.txt).
Discord-Aufrufe sind nachgebildet (Attrappen), nichts Echtes wird ausgeführt, echte Daten bleiben unverändert.
Start: python3 -I -m unittest discover -s RaidMasterBot/tests
Zufallsdaten: fester Startwert SEED (unten), 1000 Fälle je Grundregel."""
import asyncio
import os
import random
import re
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace as N
from zoneinfo import ZoneInfo

import discord

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
# D-2 (Bot 1.5.144): auch den Test-Ordner selbst, damit die REGRESSIONEN (test_*-Module) mit "python -I <Datei>" und
# aus jedem Arbeitsordner gefunden werden – nicht nur über "unittest discover".
TESTS = os.path.dirname(os.path.abspath(__file__))
if TESTS not in sys.path:
    sys.path.insert(0, TESTS)
import member_area  # noqa: E402
import raid_ready  # noqa: E402
import raidmaster_data as rmd  # noqa: E402
import self_check  # noqa: E402
import server_setup  # noqa: E402
import updater  # noqa: E402

SEED = 4711
CASES = 1000
TZ = "Europe/Zurich"
TOKEN_RE = re.compile(r"[MN][A-Za-z\d]{23,}\.[\w-]{6}\.[\w-]{27,}|discord(app)?\.com/api/webhooks/")
PROFILE = {"name": "Testheld", "cls": "WARRIOR", "role": "tank"}


def prof(i):
    return {"name": f"Test{i}", "cls": "MAGE", "role": ("tank", "heal", "melee", "ranged")[i % 4]}


# ---------------------------------------------------------------------------------------------------------------
# Attrappen für Discord
# ---------------------------------------------------------------------------------------------------------------
class Role:
    def __init__(self, name, rid, perms=None):
        self.name, self.id = name, rid
        self.permissions = perms or discord.Permissions.none()

    def __hash__(self):
        return self.id

    def __eq__(self, o):
        return isinstance(o, Role) and o.id == self.id


class Ch:
    def __init__(self, name, cid, kind=discord.ChannelType.text, ow=None, channels=None, can_post=True):
        self.name, self.id, self.type, self.position = name, cid, kind, cid
        self.ow = dict(ow or {})
        self.channels = channels or []
        self.category_id = None
        self.can_post = can_post

    def overwrites_for(self, who):
        o = self.ow.get(who)
        return discord.PermissionOverwrite(**dict(iter(o))) if o else discord.PermissionOverwrite()

    def permissions_for(self, _):
        return discord.Permissions(view_channel=self.can_post, send_messages=self.can_post, embed_links=self.can_post)

    async def set_permissions(self, who, overwrite=None, reason=None):
        self.ow[who] = overwrite


def server(members_area=True, officer_hidden=True, bot_can_post=True, with_member_role=True, with_apply=True):
    everyone = Role("@everyone", 1)
    roles = [everyone, Role("Offizier", 2), Role("Raider", 3), Role("Gast", 4)]
    if with_member_role:
        roles.append(Role("Mitglied", 5))
    hide = {everyone: discord.PermissionOverwrite(view_channel=False)}
    off = Ch("🔒 OFFIZIERE", 50, discord.ChannelType.category, ow=hide if officer_hidden else {},
             channels=[Ch("offiziere", 51, ow=hide if officer_hidden else {})])
    add = Ch("Addon's by GoldSentinel", 60, discord.ChannelType.category, ow=hide, channels=[Ch("guildsentinel", 61, ow=hide)])
    general = Ch("💬 ALLGEMEIN", 70, discord.ChannelType.category, ow=hide if members_area else {},
                 channels=[Ch("Allgemein", 71, ow=hide if members_area else {})])
    sign = Ch("barrow-anmeldung", 81, can_post=bot_can_post)
    info = Ch("📌 INFO", 10, discord.ChannelType.category, channels=[Ch("willkommen", 11)])
    texts = [c for cat in (off, add, general, info) for c in cat.channels] + [sign]
    if with_apply:
        texts.append(Ch("bewerbung", 91))
    by_id = {c.id: c for c in texts}
    return N(default_role=everyone, roles=roles, categories=[info, off, add, general], text_channels=texts,
             me=Role("bot", 99), get_channel=by_id.get, channels=[])


CFG = {"raid_channels": {"barrow": {"signup": 81}}, "member_area": True}


# ---------------------------------------------------------------------------------------------------------------
# TU1 Lagen-Katalog: jede Lage durch die betroffenen Funktionen, Erwartung als Tabelle
# ---------------------------------------------------------------------------------------------------------------
class TU1Lagen(unittest.TestCase):
    def test_lagen_tabelle(self):
        empty = N(categories=[], channels=[], roles=[], default_role=Role("@everyone", 1), text_channels=[],
                  voice_channels=[], members=[], member_count=0, owner_id=0)
        table = [
            ("Server ohne Kategorien: Mitglieder-Bereich", lambda: member_area.plan_items(empty), []),
            ("Server ohne Kategorien: Bewerbung nach oben", lambda: asyncio.run(server_setup.place_first(empty, "x")), []),
            ("Ohne DISBOARD-Rolle", lambda: asyncio.run(server_setup.drop_disboard_manage_channels(empty)), []),
            ("Unbekannter Kanal anlegen", lambda: asyncio.run(server_setup.ensure_channel_if_missing(
                empty, server_setup.GENERAL, "gibtsnicht", "t")), (None, [])),
            ("Raid-Kanäle fehlen in config", lambda: server_setup.pool_from_channel(N(id=1, category_id=2, guild=None), {}), None),
            ("Mitgliederliste fehlt (Intent aus)", lambda: member_area.members_complete(N(member_count=5, members=[])), False),
            ("Kein raidReady im Upload", lambda: raid_ready.parse(None), None),
            ("Willkommen ohne Kanäle unter 2000", lambda: len(server_setup.welcome_text("x" * 100, {}, None)) < 2000, True),
            ("Selbstprüfung: alles gut", lambda: self_check.check(server(), CFG), []),
        ]
        for name, fn, want in table:
            with self.subTest(lage=name):
                self.assertEqual(fn(), want)

    def test_selbstpruefung_findet_fehllagen(self):
        cases = [
            ("Offiziere für alle sichtbar", server(officer_hidden=False), "OFFIZIERE"),
            ("Bot darf nicht posten", server(bot_can_post=False), "Bot darf nicht posten"),
            ("Rolle Mitglied fehlt", server(with_member_role=False), "Rolle Mitglied fehlt"),
            ("#bewerbung fehlt", server(with_apply=False), "#bewerbung fehlt"),
            ("Mitglieder-Bereich offen", server(members_area=False), "Mitglieder-Bereich"),
        ]
        for name, g, word in cases:
            with self.subTest(lage=name):
                found = self_check.check(g, CFG)
                self.assertTrue(any(word in v for v in found), found)

    def test_raid_mit_0_und_40_anmeldungen(self):
        with tempfile.TemporaryDirectory() as d:
            book = rmd.RaidBook(d)
            start = datetime.now(ZoneInfo(TZ)) + timedelta(days=1)
            r0 = book.create("Leer", start, "", 40, 1, 81)
            self.assertEqual(sum(book.count_status(r0, s) for s in ("an", "ersatz", "vielleicht", "ab")), 0)
            self.assertTrue(rmd.raid_fields(r0))
            r = book.create("Voll", start, "", 40, 1, 81)
            for i in range(40):
                self.assertEqual(book.signup(r, 1000 + i, "an", prof(i), 1), "an")
            self.assertEqual(book.signup(r, 2000, "an", prof(41), 1), "ersatz")      # 41. Spieler -> Ersatzbank
            self.assertEqual(book.count_status(r, "an"), 40)

    def test_sommer_und_winterzeit(self):
        zone = ZoneInfo(TZ)
        now = datetime(2026, 1, 1, tzinfo=zone)
        for d, t in (("29.03.2026", "02:30"), ("25.10.2026", "02:30"), ("29.03.2026", "20:00"), ("25.10.2026", "20:00")):
            with self.subTest(d=d, t=t):
                dt = rmd.parse_datetime(d, t, TZ, now)
                self.assertEqual((dt.day, dt.month, dt.year), tuple(int(x) for x in d.split(".")))
        sommer = rmd.parse_datetime("01.07.2026", "20:00", TZ, now)
        winter = rmd.parse_datetime("01.12.2026", "20:00", TZ, now)
        self.assertEqual(sommer.utcoffset(), timedelta(hours=2))
        self.assertEqual(winter.utcoffset(), timedelta(hours=1))

    def test_ankuendigung_absatz_ueber_1900(self):
        head = "**GuildSentinel 1.2.3**\n"
        self.assertEqual(server_setup.update_head(head + "x" * 2500), ("guildsentinel", (1, 2, 3, 0)))


# ---------------------------------------------------------------------------------------------------------------
# TU2 Abläufe wie ein Spieler (mit Neustart mitten drin)
# ---------------------------------------------------------------------------------------------------------------
class TU2Ablaeufe(unittest.TestCase):
    def test_erstellen_anmelden_abmelden_neustart(self):
        with tempfile.TemporaryDirectory() as d:
            book = rmd.RaidBook(d)
            start = datetime.now(ZoneInfo(TZ)) + timedelta(days=2)
            r = book.create("Ablauf", start, "", 0, 1, 81)
            book.signup(r, 11, "an", prof(1), 1)
            book.signup(r, 12, "vielleicht", prof(2), 2)
            book2 = rmd.RaidBook(d)                                   # Bot-Neustart mitten in der Anmeldung
            r2 = book2.get(r["id"])
            self.assertEqual(r2["signups"]["11"]["status"], "an")
            book2.signup(r2, 11, "ab", prof(1), 3)
            book2.signup(r2, 12, "an", prof(2), 4)
            book3 = rmd.RaidBook(d)
            r3 = book3.get(r["id"])
            self.assertEqual({k: v["status"] for k, v in r3["signups"].items()}, {"11": "ab", "12": "an"})
            self.assertEqual(len(book3.open_raids()), 1)

    def test_raid_ohne_nachricht_bleibt_nicht(self):
        # Ablauf wie raid_create bei gescheitertem Posten (Befund R1): anlegen, Posten scheitert, wieder entfernen
        with tempfile.TemporaryDirectory() as d:
            book = rmd.RaidBook(d)
            r = book.create("Weg", datetime.now(ZoneInfo(TZ)) + timedelta(days=1), "", 0, 1, 81)
            book.raids.data["raids"].pop(str(r["id"]), None)
            book.save()
            self.assertIsNone(rmd.RaidBook(d).get(r["id"]))

    def test_neue_version_ein_post_alte_weg(self):
        bot = 7
        t0 = datetime(2026, 11, 13, 8, 0)
        msgs = [N(id=1, author_id=bot, content="**GuildSentinel 0.9.27**\nalt", has_files=False, created_at=t0),
                N(id=2, author_id=bot, content="", has_files=True, created_at=t0 + timedelta(seconds=1)),
                N(id=3, author_id=bot, content="**GuildSentinel 0.9.28**\nneu", has_files=False,
                  created_at=t0 + timedelta(hours=1))]
        self.assertEqual(server_setup.plan_update_cleanup(msgs, bot), [1])          # Datei und neuster Text bleiben


# ---------------------------------------------------------------------------------------------------------------
# TU3 Standardwerte: leer bzw. ab Werk -> was der Spieler meint
# ---------------------------------------------------------------------------------------------------------------
class TU3Standardwerte(unittest.TestCase):
    STANDARDS = [
        ("Raid-Modus ohne Angabe", "dkp"),
        ("Raidgrösse ohne Angabe (0 = unbegrenzt)", 0),
        ("Raid ohne raid-Angabe in #barrow-anmeldung", "barrow"),
        ("Raid ohne raid-Angabe in fremdem Kanal", "mc"),
        ("Datum ohne Jahr, schon vorbei", "nächstes Jahr"),
        ("Uhrzeit '20' ohne Minuten", "20:00"),
        ("/mitgliederbereich einrichten ohne bestaetigen", "nur Vorschau"),
    ]

    def test_raid_standard(self):
        with tempfile.TemporaryDirectory() as d:
            r = rmd.RaidBook(d).create("Std", datetime.now(ZoneInfo(TZ)) + timedelta(days=1), "", 0, 1, 81)
            self.assertEqual((r["mode"], r["max"]), ("dkp", 0))
            r = rmd.RaidBook(d).create("Std", datetime.now(ZoneInfo(TZ)) + timedelta(days=1), "", None, 1, 81, mode="quatsch")
            self.assertEqual((r["mode"], r["max"]), ("dkp", 0))

    def test_raid_aus_kanal_standard(self):
        rc = {"barrow": {"signup": 81}}
        self.assertEqual(server_setup.pool_from_channel(N(id=81, category_id=None, guild=None), rc) or "mc", "barrow")
        self.assertEqual(server_setup.pool_from_channel(N(id=5, category_id=None, guild=None), rc) or "mc", "mc")

    def test_datum_uhrzeit_standard(self):
        zone = ZoneInfo(TZ)
        now = datetime(2026, 11, 13, 9, 0, tzinfo=zone)
        self.assertEqual(rmd.parse_datetime("01.11.", "20", TZ, now).year, 2027)
        self.assertEqual(rmd.parse_datetime("20.11.", "20", TZ, now).strftime("%Y %H:%M"), "2026 20:00")

    def test_einrichten_standard_ist_vorschau(self):
        import bot_quelle                      # D-3 Schritt 17: member_area_cmd steht in mitglieder_bot.py
        src = bot_quelle.funktion("member_area_cmd")
        self.assertIn("bestaetigen: bool = False", src[src.index("async def member_area_cmd("):][:200])


# ---------------------------------------------------------------------------------------------------------------
# TU4 Grundregeln mit Zufallsdaten (fester Startwert, 1000 Fälle)
# ---------------------------------------------------------------------------------------------------------------
class TU4Grundregeln(unittest.TestCase):
    def test_jede_anmeldung_genau_einmal_und_max(self):
        rnd = random.Random(SEED)
        with tempfile.TemporaryDirectory() as d:
            book = rmd.RaidBook(d)
            book.raids.save = lambda: None                      # in Portionen ohne Plattenzugriff (schnell)
            start = datetime.now(ZoneInfo(TZ)) + timedelta(days=1)
            t0 = time.perf_counter()
            for case in range(CASES):
                mx = rnd.choice((0, 5, 10, 20, 40))
                r = book.create(f"Fall{case}", start, "", mx, 1, 81)
                users = [rnd.randrange(1, 60) for _ in range(rnd.randrange(0, 80))]
                for i, u in enumerate(users):
                    book.signup(r, u, rnd.choice(("an", "ersatz", "vielleicht", "ab")), prof(u), i)
                total = sum(book.count_status(r, s) for s in ("an", "ersatz", "vielleicht", "ab"))
                self.assertEqual(total, len(set(users)), f"Fall {case} (Startwert {SEED})")
                if mx:
                    self.assertLessEqual(book.count_status(r, "an"), mx, f"Fall {case} (Startwert {SEED})")
            per_case = (time.perf_counter() - t0) / CASES * 1000
            self.assertLess(per_case, 8, f"{per_case:.2f} ms je Fall")

    def test_aufraeumen_loescht_nie_neuste_datei_oder_fremde(self):
        rnd = random.Random(SEED + 1)
        bot = 7
        names = ("GuildSentinel", "AHSentinel", "RaidMaster", "LevelPilot")
        for case in range(CASES):
            t0 = datetime(2026, 11, 1)
            msgs = []
            for i in range(rnd.randrange(1, 12)):
                author = bot if rnd.random() < 0.85 else 8
                kind = rnd.random()
                if kind < 0.6:
                    content = f"**{rnd.choice(names)} {rnd.randrange(0, 3)}.{rnd.randrange(0, 10)}.{rnd.randrange(0, 30)}**\nText"
                else:
                    content = "Fortsetzung"
                msgs.append(N(id=i + 1, author_id=author, content=content, has_files=rnd.random() < 0.2,
                              created_at=t0 + timedelta(seconds=rnd.randrange(0, 600))))
            out = set(server_setup.plan_update_cleanup(msgs, bot))
            newest = {}
            for m in msgs:
                h = server_setup.update_head(m.content) if m.author_id == bot else None
                if h and (h[0] not in newest or h[1] > newest[h[0]]):
                    newest[h[0]] = h[1]
            for m in msgs:
                h = server_setup.update_head(m.content) if m.author_id == bot else None
                msg = f"Fall {case} (Startwert {SEED + 1}), Nachricht {m.id}"
                if m.id in out:
                    self.assertEqual(m.author_id, bot, msg)                  # nie fremde Nachrichten
                    self.assertFalse(m.has_files, msg)                       # nie Dateien
                if h and h[1] == newest[h[0]]:
                    self.assertNotIn(m.id, out, msg)                         # neuster Update-Text bleibt
            self.assertEqual(len(out), len(set(out)))

    def test_ankuendigung_mit_beitrag_bleibt_live(self):
        rnd = random.Random(SEED + 2)
        for case in range(CASES):
            files = [f"kanal__reihe-1.{rnd.randrange(0, 5)}.md" for _ in range(rnd.randrange(1, 6))]
            rec = {f: {"ids": [1]} for f in files if rnd.random() < 0.5}
            live = updater.announce_live(files, set(files), rec, lambda fn: ("kanal__reihe",
                                                                              (1, int(fn.split(".")[1]))))
            for f in rec:
                self.assertIn(f, live, f"Fall {case} (Startwert {SEED + 2})")

    def test_nie_token_oder_webhook_in_texten(self):
        rnd = random.Random(SEED + 3)
        for case in range(CASES):
            rr = raid_ready.parse({"raidReady": {"raid": rnd.choice(("onyxia", "mc", "x")), "phase": "aufbau",
                                                 "aktiv": rnd.randrange(0, 41), "groesse": rnd.choice((10, 20, 40)),
                                                 "tanks": 1, "tanksSoll": 4, "heiler": 2, "heilerSoll": 8,
                                                 "wochen": rnd.choice((None, 1, 3)), "vorschlag": "raid"}})
            texts = [raid_ready.weekly_text(rr), raid_ready.suggestion_text(rr) or "",
                     member_area.apply_card_text("Alpine Vanguard"),
                     server_setup.welcome_text("Alpine Vanguard", {}, None)]
            for t in texts:
                self.assertIsNone(TOKEN_RE.search(t), f"Fall {case}")
                self.assertLess(len(t), 2000)


# ---------------------------------------------------------------------------------------------------------------
# TU6 Regressionen: je Befund ein bleibender Test T-<ID>
# ---------------------------------------------------------------------------------------------------------------
REGRESSIONEN = {
    "T-N1": ("test_mitgliederbereich", "OhneKategorie", "test_kanal_ohne_kategorie_wird_erfasst"),
    "T-N2": ("test_mitgliederbereich", "AddonMigration", "test_kategorie_und_kanaele_members_botonly"),
    "T-R1": ("test_raid_post", "PostNewRaid", "test_T_R1_posten_scheitert"),
    "T-R2": ("test_mitgliederbereich", "RaidAusKanal", "test_kanal_des_topfs"),
    "T-D1": ("test_mitgliederbereich", "Disboard", "test_nur_kanaele_verwalten_weg"),
    "T-RE1": ("test_mitgliederbereich", "BotCode", "test_raid_erstellen_antwortet_vor_dem_posten"),
    "T-RE2": ("test_mitgliederbereich", "BotCode", "test_raid_aus_dem_kanal"),
    "T-BEW": ("test_mitgliederbereich", "BewerbungOben", "test_ganz_nach_oben_und_nur_einmal"),
    "T-RP-D": ("test_raid_ready", "Termine", "test_nur_montag_und_einmal_pro_woche"),
    "T-RP-D2": ("test_raid_ready", "EchteGuildSentinelDaten", "test_build_und_ony"),
    "T-RP-D3": ("test_raid_ready", "AlterStand", "test_3_10_20_tage"),
    "T-D-GS1": ("test_uploads_gs_up", "GuildSentinelUpload", "test_T_D_GS1_nur_raidfaehigkeit_angenommen"),
    "T-D-UP1": ("test_uploads_gs_up", "UploaderVersion", "test_T_D_UP1_vergleich"),
    "T-MN7": ("test_market", "StoreTest", "test_dedup_same_faction_and_time"),
    "T-MN7b": ("test_market", "BotCode", "test_T_MN7_upload_und_testberichte_lesen"),
    "T-D-MN7a": ("test_market", "BotAblauf", "test_T_D_MN7a_zwei_rechner_zwei_quellen"),
    "T-D-MN7c": ("test_market", "GrenzenTest", "test_T_D_MN7c_grenze_je_quelle_und_gesamt"),
    "T-D-MN7d": ("test_market", "HelperTest", "test_T_D_MN7d_name_und_zeitraum"),
    "T-D-MN7e": ("test_market", "BotAblauf", "test_T_D_MN7e_nachlesen_nach_start"),
    "T-D-MN7f": ("test_market", "GrenzenTest", "test_T_D_MN7f_grenze_und_kein_verlauf"),
    "T-KEEP90a": ("test_market", "Keep90Test", "test_T_KEEP90a_90_tage"),
    "T-KEEP90b": ("test_market", "Keep90Test", "test_T_KEEP90b_grenze_und_aelteste_weg"),
    "T-KEEP90c": ("test_market", "Keep90Test", "test_T_KEEP90c_messung"),
    "T-D-KERN1": ("test_market", "Kern1Test", "test_grenze_1_mb"),
    "T-D-MN7c2": ("test_market", "Keep90Test", "test_T_D_MN7c2_neue_kennung_je_paket"),
    "T-D-MN7e2": ("test_market", "BotAblauf", "test_T_D_MN7e2_nachlesen_ohne_recht"),
    "T-UP404b": ("test_bot_rechte", "BotAblauf", "test_kein_server_nur_protokoll"),
    "T-UP404c": ("test_bot_rechte", "BotAblauf", "test_einladung_meldet_befehle_an"),
    "T-UP404d": ("test_bot_rechte", "BotAblauf", "test_private_kanaele_freigeben"),
    "T-D3-LADE": ("test_lade", "Lade", "test_alle_namen_aufloesbar"),
    "T-D3-SYMBOLE": ("test_symbole", "Symbole", "test_ersatz_wenn_discord_nichts_liefert"),
    "T-UP-OFF-ABS": ("test_pn", "UploaderOffiziere", "test_absender_offizier_bekommt_nichts"),
    "T-D3-BANK": ("test_bank_bot", "Raidfaehigkeit", "test_nur_offiziere_und_je_einmal"),
    "T-D3-REGELN": ("test_regeln_bot", "Regeln", "test_dkp_regeln_einmal_dann_bearbeiten"),
    "T-D3-BEUTE": ("test_beute_bot", "Beute", "test_beutetabelle_ersetzt_alte_nachrichten"),
    "T-D3-KLASSEN": ("test_klassen_bot", "Klassen", "test_rollen_vergeben_und_falsche_entfernen"),
    "T-D3-WILLKOMMEN": ("test_willkommen_bot", "Willkommen", "test_einmal_posten_dann_nur_bei_aenderung"),
    "T-D3-GILDENNAME": ("test_gildenname_bot", "Gildenname", "test_namenspruefung"),
    "T-D3-BEFEHLSLISTE": ("test_befehlsliste_bot", "Befehlsliste", "test_mitgliederliste_nur_fuer_alle"),
    "T-CHUNK": ("test_chunk_blocks", "ChunkBlocks", "test_zu_langer_block_wird_geteilt"),
    "T-CHUNK-LISTE": ("test_befehlsliste_bot", "Befehlsliste", "test_keine_nachricht_ueber_2000"),
    "T-D3-MITGLIEDER": ("test_mitglieder_bot", "Mitglieder", "test_aufnehmen_mitglied_statt_gast"),
    "T-D3-ANKUENDIGUNG": ("test_ankuendigung_bot", "Ankuendigung", "test_versionsreihen"),
    "T-D3-NEUSTART": ("test_neustart_schleife", "Neustart", "test_restart_soon_setzt_exit_code"),
    "T-POSTLIST-FEHLER": ("test_befehlsliste_bot", "Befehlsliste", "test_abgelehnter_teil_bricht_nicht_ab"),
    "T-POSTLIST-OFFIZIERE": ("test_befehlsliste_bot", "Befehlsliste", "test_offiziersliste_ueber_post_list"),
    "T-D3-UPDATE": ("test_update_bot", "Update", "test_bot_aenderung_neustart_und_danach_nichts"),
    "T-D3-BETRIEB": ("test_betrieb_bot", "Betrieb", "test_sicherung_nur_daten_und_alte_weg"),
    "T-D3-PUG": ("test_pug_bot", "Pug", "test_ueber_pug_link_gast"),
    "T-D3-EREIGNIS": ("test_ereignis_handwerk_bot", "Ereignis", "test_anlegen_einmal_und_absage_loescht"),
    "T-D3-HANDWERK": ("test_ereignis_handwerk_bot", "Handwerk", "test_ohne_berufe_hinweis"),
    "T-D3-RAIDANZEIGE": ("test_raidanzeige_twink_bot", "Raidanzeige", "test_kaertchen"),
    "T-D3-TWINK": ("test_raidanzeige_twink_bot", "Twink", "test_nur_eigene_raids_aktualisiert"),
    "T-D3-ERSATZ": ("test_ersatz_skillung_bot", "Ersatz", "test_fragt_nicht"),
    "T-D3-SKILLUNG": ("test_ersatz_skillung_bot", "Skillung", "test_raids_und_pn_nur_bei_rollenwechsel"),
    "T-D3-DKP": ("test_dkp_tafel_bot", "Dkp", "test_tabellen_nicht_waehrend_raid_und_nur_mit_dkp_und_kanal"),
    "T-D3-TESTDATEN": ("test_dkp_tafel_bot", "Testdaten", "test_vorgemerkt_und_geteilt"),
    "T-D3-BEUTEPOST": ("test_beutepost_dkpnachricht_bot", "Beutepost", "test_tooltip_speicher_hoechstens_400"),
    "T-D3-DKPNACHRICHT": ("test_beutepost_dkpnachricht_bot", "DkpNachricht", "test_einmal_nur_an_teilnehmer"),
    "T-D3-MONATLICH": ("test_monatlich_bot", "Monatlich", "test_ablauf"),
    "T-D3-TESTMODUS": ("test_testupload_bot", "Testmodus", "test_aufraeumen"),
    "T-D3-KANALPFLEGE": ("test_kanalpflege_bot", "Kanalpflege", "test_einmal_geleert_nie_wieder"),
    "T-D3-DKPBEFEHLE": ("test_dkp_befehle_bot", "DkpBefehle", "test_nur_bei_aenderung_laden"),
    "T-D3-RAID": ("test_raid_bot", "Raid", "test_angemeldet_und_gleiche_objekte"),
    "T-D3-ANMELDUNG": ("test_anmeldung_bot", "Anmeldung", "test_verteilung"),
    "T-D3-UPLOAD": ("test_upload_bot", "Empfang", "test_echte_daten_abgelegt_und_verarbeitet"),
    "T-D3-EINRICHTEN": ("test_einrichten_bot", "Einrichten", "test_ablauf_und_bericht_in_teilen"),
    "T-D-N1": ("test_dn1", "Fehlend", "test_nur_ohne_rueckmeldung"),
    "T-D-N1-ABW": ("test_abwesenheit", "Anzeige", "test_zeile_nur_namen"),
    "T-D-N1-GRENZEN": ("test_grenzen", "Buch", "test_grenze_je_rolle"),
    "T-D-N1-W3": ("test_wiederkehrend", "Bot", "test_kein_doppel_auch_nach_neustart"),
    "T-DATENVERSAND": ("test_datenversand", "Versand", "test_liste_dann_senden"),
    "T-D-MITGL1": ("test_mitglieder_kanaele", "Kanaele", "test_anlegen_rechte_je_rolle"),
    "T-ANN-RESTORE": ("test_announce_restore", "Wiederherstellen", "test_alle_wiederhergestellt"),
    "T-D-ANN1A": ("test_announce_restore", "Wiederherstellen", "test_meldung_einmal_nie_loeschen"),
    "T-D-ANN2": ("test_announce_d_ann2", "AlteVersionen", "test_aelter_und_gleich_nie"),
    "T-D-ANN1B": ("test_announce_d_ann2", "Waechter", "test_geloescht_und_umbenannt"),
    "T-D-LOG1": ("test_announce_d_ann2", "LogTeilen", "test_post_bot_log_sendet_alle_teile"),
    "T-D-UPALT": ("test_uploader_alt", "Ablauf", "test_neue_version_je_rechner_einmal"),
    "T-D-CHK1": ("test_announce_reihe", "BotTeil", "test_vorfall_10_28_nur_neueste_freigeben"),
    "T-D-CHK1-TEIL": ("test_announce_reihe", "BotTeil", "test_abgeschnitten_vervollstaendigen"),
    "T-D-CI2": ("test_ci_anstoss", "Sperre", "test_fuenf_minuten_zusammenfassen"),
    "T-D-UPDOC2": ("test_uploader_doc", "Text", "test_einrichtungstext"),
    "T-DC-ANN1": ("test_dc_ann1", "DcAnn1", "test_eine_version_genau_ein_beitrag"),
    "T-DC-UPL1": ("test_update_gross", "Entpacken", "test_nur_noetiges_und_platzhalter"),
    "T-DC-ANN2": ("test_announce_aufraeumen", "Waechter", "test_erlaubt_nur_alte_zip"),
    "T-DC-UPL2": ("test_update_gross", "Aufraeumen", "test_nur_alte_reste"),
    "T-DC-UPL3": ("test_netz_pause", "Starter", "test_code_4_wartet_45_s_ohne_rueckbau"),
    "T-D3-BEFEHLE": ("test_befehle_liste", "BefehleListe", "test_gleiche_befehle"),
    "T-D-MN8b": ("test_market", "BotAblauf", "test_T_D_MN8b_aenderung_erst_nach_senden_merken"),
    "T-D-GS1b": ("test_market", "BotAblauf", "test_T_D_GS1b_grosse_guildsentinel_datei"),
    "T-MN8": ("test_blizzard_api_check", "MN8", "test_T_MN8_keine_geheimnisse_und_ergebnis"),
    "T-MN8b-ALLE": ("test_blizzard_alle", "Alle", "test_T_MN8b_ALLE_fraktionen_forever_und_geheimnisse"),
    "T-MN8c": ("test_market", "BotAblauf", "test_T_MN8c_monatlich_nur_neues_signal"),
    "T-FOREVER-PREIS1-A": ("test_forever_ah", "TeilA", "test_T_FOREVER_PREIS1_A_ablauf"),
    "T-FOREVER-PREIS1-LUECKE": ("test_forever_ah", "TeilA", "test_luecke_4std_nur_very_long"),
    "T-FOREVER-PREIS1-KLASSEN": ("test_forever_ah", "TeilA", "test_klassen_grenzen"),
    "T-SICHER1-ROLLE": ("test_offizier_rolle", "OffizierRolle", "test_T_SICHER1_ROLLE_id_statt_name"),
    "T-SICHER1-WORKFLOWS": ("test_workflows_sicher", "Workflows", "test_T_SICHER1_WORKFLOWS_sha_und_hashes"),
    "T-SICHER-UMZUG1-WORKFLOW": ("test_workflows_sicher", "BetriebsRepo", "test_T_SICHER_UMZUG1_WORKFLOW_privat"),
    "T-TB-QUELLE": ("test_sicher_umzug", "Umzug", "test_T_TB_QUELLE_protokoll"),
    "T-SICHER-UMZUG1-BOT": ("test_sicher_umzug", "Umzug", "test_T_SICHER_UMZUG1_BOT_privat_zuerst_dann_oeffentlich"),
    "T-DC-WEGPREIS1": ("test_forever_ah", "TeilA", "test_T_DC_WEGPREIS1_preise_der_verkauften"),
    "T-FOREVER-AUFBEWAHRUNG1": ("test_forever_ah", "Forever", "test_T_FOREVER_AUFBEWAHRUNG1_keine_altersgrenze"),
    "T-FOREVER-PLATZ-FREI": ("test_forever_ah", "Forever", "test_platz_voll"),
    "T-FOREVER-PLATZ-MELDUNG": ("test_forever_ah", "TeilA", "test_platz_meldungen_einmal"),
    "T-FOREVER-ORDNER1": ("test_forever_ah", "TeilA", "test_T_FOREVER_ORDNER1"),
    "T-FOREVER-ORDNER1-MELDUNG": ("test_forever_ah", "TeilA", "test_ordner_meldung_einmal"),
    "T-FOREVER-VERZUG1": ("test_forever_ah", "TeilA", "test_T_FOREVER_VERZUG1_tag_und_datei"),
    "T-FOREVER-VERZUG1-MELDUNG": ("test_forever_ah", "TeilA", "test_verzug_meldung_einmal"),
    "T-FOREVER-PREIS1-SPEICHER": ("test_forever_ah", "TeilA", "test_speicher_waechter"),
    "T-FOREVER-STUENDLICH": ("test_forever_ah", "Forever", "test_T_FOREVER_STUENDLICH_lauf_304_und_datei"),
    "T-FOREVER-FEHLER3": ("test_forever_ah", "Forever", "test_drei_fehler_meldung_und_entwarnung"),
    "T-W4-FOREVER-INHALT": ("test_forever_ruleset", "Inhalt", "test_vergleich"),
    "T-W4-FOREVER-ZUORDNUNG": ("test_forever_ruleset", "Zuordnung", "test_genau_und_abweichung"),
    "T-W4-FOREVER-WERKZEUG": ("test_forever_ruleset", "Ablauf", "test_ablauf_und_takt"),
    "T-W4-FOREVER-STREAM": ("test_forever_ruleset", "Zerlegen", "test_jede_stueckgroesse_gleiches_ergebnis"),
    "T-W4-MESSEN": ("test_blizzard_verdichten", "Verdichten", "test_T_W4_MESSEN_lauf"),
    "T-BOT-RUNNER1": ("test_runner_einrichten", "Runner", "test_T_BOT_RUNNER1_grenzen_wie_angenommen"),
    "T-BOT-RUNNER1-NEUSTART": ("test_runner_einrichten", "NeustartWorkflow", "test_T_BOT_RUNNER1_NEUSTART_vorlage"),
    "T-BOT-RUNNER1-FRISCHE": ("test_frische", "Frische", "test_T_BOT_RUNNER1_FRISCHE_alarm_einmal_und_entwarnung"),
    "T-BOT-RUNNER1-SICHERUNG": ("test_sicherung", "Sicherung", "test_T_BOT_RUNNER1_SICHERUNG_sandbox"),
    "T-BOT-RUNNER1-WAECHTER": ("test_frische", "Frische", "test_T_BOT_RUNNER1_SICHERUNG_waechter"),
    "T-RUNNER-WAECHTER": ("test_frische", "Frische", "test_T_RUNNER_WAECHTER"),
    "T-B2-BACKUP": ("test_backup_b2", "B2", "test_T_B2_BACKUP_ohne_announce_und_zurueckspielen"),
    "T-WAECHTER-MELDUNGEN": ("test_frische", "Frische", "test_T_WAECHTER_MELDUNGEN"),
    "T-BEGRUESSUNG": ("test_begruessung", "Begruessung", "test_T_BEGRUESSUNG"),
    "T-PLATTE-PREISDB": ("test_frische", "Frische", "test_T_PLATTE_PREISDB_WAECHTER"),
    "T-SERVER-ZIPS": ("test_server_zips", "ServerZips", "test_T_SERVER_ZIPS_trockenlauf_und_ausfuehren"),
    "T-D1-WARNUNG": ("test_mitglieder_kanaele", "Kanaele", "test_D1_warnung_nur_bei_aenderung"),
    "T-D2-UPDATE": ("test_update_bot", "Update", "test_D2_nur_melden_wenn_bot_oder_addon_sich_aendert"),
    "T-108": ("test_update_schleife", "CopyNew", "test_gleiche_version_zweimal_nichts_geaendert"),
    "T-107": ("test_neustart_schleife", "Starter", "test_schleife_bekommt_pause"),
    "T-100": ("test_update_gleichzeitig", None, None),
}


class TU6Regressionen(unittest.TestCase):
    def test_regressionen_vorhanden(self):
        import importlib
        have = 0
        for tid, (mod, cls, meth) in REGRESSIONEN.items():
            with self.subTest(befund=tid):
                m = importlib.import_module(mod)
                if cls:
                    self.assertTrue(hasattr(getattr(m, cls), meth), tid)
                have += 1
        print(f"\nRegressionen: {have} von {len(REGRESSIONEN)} vorhanden", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
