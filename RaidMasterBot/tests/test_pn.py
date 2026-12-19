"""T-PN: /pn – Privatnachricht der Gildenleitung über den Bot (ab Bot 1.5.133)."""
import asyncio
import os
import sys
import types
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import pn  # noqa: E402


class PnText(unittest.TestCase):
    def test_vorlage_uploader(self):
        t = pn.vorlage("uploader")
        self.assertIn("RaidMasterUploader.zip", t)
        self.assertIn("Autostart-einrichten.bat", t)
        self.assertIn("Nie weitergeben", t)
        self.assertLessEqual(len(t), pn.MAX_LEN)
        self.assertNotIn("discord.com/api/webhooks", t)                  # nie ein geheimer Link in der Vorlage

    def test_unbekannte_vorlage_leer(self):
        self.assertEqual(pn.vorlage("gibtsnicht"), "")
        self.assertEqual(pn.vorlage(None), "")

    def test_nachricht(self):
        m = pn.nachricht("Chef", "Hallo", "Alpine Vanguard")
        self.assertTrue(m.startswith("✉️ Nachricht von **Chef** (Gildenleitung Alpine Vanguard):"))
        self.assertTrue(m.endswith("Hallo"))
        self.assertIsNone(pn.nachricht("Chef", "   "))                  # leer -> nichts schicken
        self.assertLessEqual(len(pn.nachricht("Chef", "x" * 5000)), 2000)

    def test_log_ohne_inhalt(self):
        line = pn.log_line(123, "geheimer Text")
        self.assertNotIn("geheim", line)
        self.assertIn("123", line)


class Member:
    def __init__(self, mid=5, bot=False, forbid=False):
        self.id, self.bot, self.display_name, self.mention = mid, bot, "Empfaenger", f"<@{mid}>"
        self.forbid, self.sent = forbid, []

    async def send(self, text, **kw):
        if self.forbid:
            import discord
            raise discord.Forbidden(types.SimpleNamespace(status=403, reason="x"), "dm closed")
        self.sent.append((text, kw))


class Response:
    def __init__(self):
        self.messages, self.modal = [], None

    async def send_message(self, text, **kw):
        self.messages.append(text)

    async def send_modal(self, modal):
        self.modal = modal


class Inter:
    def __init__(self, admin=True):
        self.user = types.SimpleNamespace(display_name="Chef", admin=admin)
        self.response = Response()


class PnAblauf(unittest.TestCase):
    """Mit dem echten bot.py (tests/bot_harness.py)."""
    @classmethod
    def setUpClass(cls):
        from bot_harness import load_bot
        cls.bot, _ = load_bot()
        cls.m = sys.modules["pn_bot"]          # D-3 Schritt 6: /pn steht in pn_bot.py – dort patchen und aufrufen
        cls.orig = cls.m.is_creator
        cls.m.is_creator = lambda u: getattr(u, "admin", False)

    @classmethod
    def tearDownClass(cls):
        cls.m.is_creator = cls.orig

    def run_cmd(self, inter, member, vorlage=None):
        return asyncio.run(self.m.pn_cmd.callback(inter, member, vorlage))

    def test_nur_gildenleitung(self):
        i, m = Inter(admin=False), Member()
        self.run_cmd(i, m)
        self.assertIsNone(i.response.modal)
        self.assertIn("Nur für", i.response.messages[0])
        self.assertEqual(m.sent, [])

    def test_nie_an_bots(self):
        i = Inter()
        self.run_cmd(i, Member(bot=True))
        self.assertIsNone(i.response.modal)

    def test_vorlage_im_formular_und_senden(self):
        i, m = Inter(), Member()
        self.run_cmd(i, m, types.SimpleNamespace(value="uploader"))
        modal = i.response.modal
        self.assertIsNotNone(modal)
        self.assertEqual(modal.text.default, pn.vorlage("uploader"))
        modal.text._value = modal.text.default                           # wie abgeschickt
        i2 = Inter()
        with self.assertLogs("raidmaster", level="INFO") as cm:
            asyncio.run(modal.on_submit(i2))
        self.assertEqual(len(m.sent), 1)
        self.assertIn("Autostart-einrichten.bat", m.sent[0][0])
        self.assertTrue(i2.response.messages[0].startswith("✅"))
        self.assertFalse(any("Autostart" in r for r in cm.output))      # Inhalt nie im Protokoll

    def test_leer_und_gesperrt(self):
        i, m = Inter(), Member()
        self.run_cmd(i, m)
        modal = i.response.modal
        modal.text._value = "   "
        i2 = Inter()
        asyncio.run(modal.on_submit(i2))
        self.assertEqual(m.sent, [])
        self.assertIn("Leere Nachricht", i2.response.messages[0])
        m2 = Member(forbid=True)
        i3 = Inter()
        self.run_cmd(i3, m2)
        i3.response.modal.text._value = "Hallo"
        i4 = Inter()
        asyncio.run(i3.response.modal.on_submit(i4))
        self.assertIn("keine Privatnachrichten", i4.response.messages[0])


class UploaderFuer(unittest.TestCase):
    """T-UP-FUER (1.5.134): /uploader fuer:@Mitglied – Dateien direkt an das Mitglied, eigener #sync-daten."""
    @classmethod
    def setUpClass(cls):
        from bot_harness import load_bot
        cls.bot, _ = load_bot()
        cls.m = sys.modules["uploader_bot"]    # D-3 Schritt 9: /uploader steht in uploader_bot.py – dort patchen

    def setUp(self):
        b = self.bot
        self.saved = {k: getattr(self.m, k) for k in ("is_admin", "channel_by_id", "ensure_fresh_uploader",
                                                   "uploader_package", "save_config")}
        self.saved_setup = (b.uploader_setup.setup_uploader_hooks, b.uploader_setup.setup_sync,
                            b.uploader_setup.uploader_config)
        import discord
        self.sync_for = []
        TC = type("TC", (discord.TextChannel,), {
            "__init__": lambda self: None,
            "guild": types.SimpleNamespace(me=1),
            "permissions_for": lambda self, me: types.SimpleNamespace(manage_webhooks=True)})
        ch = TC()

        async def by_id(cid):
            return ch

        async def hooks(*a, **k):
            return "D", "T", []

        async def sync(guild, user, cfg, reason=""):
            self.sync_for.append(user.id)
            return {"sync": user.id}, []

        async def fresh():
            return "2.3.7", "2.3.7"
        self.m.is_admin = lambda u: getattr(u, "admin", False)
        self.m.channel_by_id = by_id
        self.m.ensure_fresh_uploader = fresh
        self.m.uploader_package = lambda: None
        self.m.save_config = lambda: None
        b.uploader_setup.setup_uploader_hooks = hooks
        b.uploader_setup.setup_sync = sync
        b.uploader_setup.uploader_config = lambda d, t, uid: {"d": d}
        self._user = b.bot._connection.user if hasattr(b.bot, "_connection") else None
        b.bot._connection.user = types.SimpleNamespace(id=1)

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(self.m, k, v)
        (self.bot.uploader_setup.setup_uploader_hooks, self.bot.uploader_setup.setup_sync,
         self.bot.uploader_setup.uploader_config) = self.saved_setup
        self.bot.bot._connection.user = self._user

    def inter(self, admin=True, uid=1000):
        sent = []

        class R:
            async def send_message(self_, t, **kw):
                sent.append(t)

            async def defer(self_, **kw):
                pass

        class F:
            async def send(self_, t, **kw):
                sent.append(t)
        user = Member(uid)
        user.admin, user.display_name = admin, "Chef"
        return types.SimpleNamespace(user=user, response=R(), followup=F()), sent

    def test_an_mitglied_mit_eigenem_sync(self):
        i, sent = self.inter()
        m = Member(5)
        asyncio.run(self.m.uploader_cmd.callback(i, False, m))
        self.assertEqual(self.sync_for, [5])                       # eigener Kanal für das Mitglied
        self.assertEqual(len(m.sent), 1)
        names = [f.filename for f in m.sent[0][1]["files"]]
        self.assertEqual(names, ["uploader_config.json", "sync_config.json"])
        self.assertIn("Chef", m.sent[0][0])
        self.assertEqual(i.user.sent, [])                          # nichts an den Absender
        self.assertIn("Direktnachricht", sent[-1])

    def test_pn_gesperrt_nichts_umleiten(self):
        i, sent = self.inter()
        m = Member(5, forbid=True)
        asyncio.run(self.m.uploader_cmd.callback(i, False, m))
        self.assertIn("Nichts geschickt", sent[-1])
        self.assertFalse(any("uploader_config" in str(x) for x in sent[:-1]))

    def test_nur_gildenleitung_und_nie_bots(self):
        i, sent = self.inter(admin=False)
        m = Member(5)
        asyncio.run(self.m.uploader_cmd.callback(i, False, m))
        self.assertEqual(m.sent, [])
        i, sent = self.inter()
        b = Member(6, bot=True)
        asyncio.run(self.m.uploader_cmd.callback(i, False, b))
        self.assertEqual(b.sent, [])
        self.assertEqual(self.sync_for, [])

    def test_ohne_fuer_wie_bisher(self):
        i, sent = self.inter()
        asyncio.run(self.m.uploader_cmd.callback(i, False, None))
        self.assertEqual(self.sync_for, [1000])
        self.assertEqual(len(i.user.sent), 1)


ROLLEN_ID = {"offizier": 501, "mitglied": 502}           # SICHER1 (1.5.220): Offiziersrolle zählt über ihre ID


class Rolle:
    def __init__(self, name):
        self.name = name
        self.id = ROLLEN_ID.get(name.lower(), 900)


class UploaderOffiziere(UploaderFuer):
    """T-UP-OFF (1.5.135): /uploader an_offiziere:True – nur die ZIP an alle Offiziere, nie Einrichtungsdateien."""
    # die Tests von UploaderFuer laufen dort; hier nur die Attrappen übernehmen
    test_an_mitglied_mit_eigenem_sync = test_pn_gesperrt_nichts_umleiten = None
    test_nur_gildenleitung_und_nie_bots = test_ohne_fuer_wie_bisher = None

    def setUp(self):
        super().setUp()
        import tempfile
        fd, self.zip = tempfile.mkstemp(suffix=".zip")
        os.write(fd, b"PK-test")
        os.close(fd)
        self.m.uploader_package = lambda: self.zip
        self._sleep = self.bot.asyncio.sleep

        async def nosleep(_):
            return None
        self.bot.asyncio.sleep = nosleep

    def tearDown(self):
        self.bot.asyncio.sleep = self._sleep
        os.remove(self.zip)
        super().tearDown()

    def members(self):
        off1, off2, gesperrt = Member(11), Member(12), Member(13, forbid=True)
        for m in (off1, off2, gesperrt):
            m.roles = [Rolle("Offizier")]
        mitglied = Member(14)
        mitglied.roles = [Rolle("Mitglied")]
        bot = Member(15, bot=True)
        bot.roles = [Rolle("Offizier")]
        return off1, off2, gesperrt, mitglied, bot

    def test_offiziere_auswahl(self):
        off1, off2, gesperrt, mitglied, bot = self.members()
        chef = Member(1000)
        chef.roles = [Rolle("offizier")]
        got = pn.offiziere([off2, mitglied, bot, off1, chef, off1, gesperrt], ausser_id=1000)
        self.assertEqual([m.id for m in got], [11, 12, 13])       # keine Bots, nicht der Absender, nie doppelt
        self.assertEqual(pn.offiziere([], 1), [])
        self.assertEqual(pn.offiziere(None, 1), [])

    def test_an_alle_offiziere_nur_zip(self):
        off1, off2, gesperrt, mitglied, bot = self.members()
        i, sent = self.inter()
        i.guild = types.SimpleNamespace(members=[off1, off2, gesperrt, mitglied, bot, i.user], roles=[Rolle("Offizier"), Rolle("Mitglied")])
        with self.assertLogs("raidmaster", level="INFO") as cm:
            asyncio.run(self.m.uploader_cmd.callback(i, False, None, True))
        for m in (off1, off2):
            self.assertEqual(len(m.sent), 1)
            self.assertEqual(m.sent[0][1]["file"].filename, "RaidMasterUploader.zip")
            self.assertNotIn("files", m.sent[0][1])                 # keine Einrichtungsdateien
            self.assertIn("behalten", m.sent[0][0])
        self.assertEqual((mitglied.sent, bot.sent, i.user.sent), ([], [], []))
        self.assertEqual(self.sync_for, [])                         # kein #sync-daten angelegt
        self.assertIn("an 2 von 3 Offizieren", sent[-1])
        self.assertIn("<@13>", sent[-1])                            # gesperrte PN gemeldet, nicht umgeleitet
        self.assertTrue(any("2 geschickt, 1 ohne PN" in r for r in cm.output))

    def test_keine_offiziere(self):
        i, sent = self.inter()
        i.guild = types.SimpleNamespace(members=[i.user])
        asyncio.run(self.m.uploader_cmd.callback(i, False, None, True))
        self.assertIn("Keine Offiziere", sent[-1])

    def test_absender_offizier_bekommt_nichts(self):
        # D-3 Schritt 9 (1.5.154): auch der Aufruf im Bot muss den Absender ausschliessen (nicht nur pn.offiziere)
        off1 = self.members()[0]
        i, sent = self.inter()
        i.user.roles = [Rolle("Offizier")]
        i.guild = types.SimpleNamespace(members=[i.user, off1], roles=[Rolle("Offizier")])
        asyncio.run(self.m.uploader_cmd.callback(i, False, None, True))
        self.assertEqual(i.user.sent, [])
        self.assertEqual(len(off1.sent), 1)
        self.assertIn("an 1 von 1 Offizieren", sent[-1])

    def test_ohne_zip(self):
        self.m.uploader_package = lambda: None
        off1 = self.members()[0]
        i, sent = self.inter()
        i.guild = types.SimpleNamespace(members=[off1])
        asyncio.run(self.m.uploader_cmd.callback(i, False, None, True))
        self.assertEqual(off1.sent, [])
        self.assertIn("noch nicht auf dem Server", sent[-1])

    def test_nur_gildenleitung_offiziere(self):
        off1 = self.members()[0]
        i, sent = self.inter(admin=False)
        i.guild = types.SimpleNamespace(members=[off1])
        asyncio.run(self.m.uploader_cmd.callback(i, False, None, True))
        self.assertEqual(off1.sent, [])


if __name__ == "__main__":
    unittest.main()
