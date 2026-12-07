"""T-BEGRUESSUNG (ab Bot 1.5.211, Wunsch Nutzer 07.12. 18:03): eingetragene Person (VIP) persönlich, bis 31.12. jedes neue Mitglied kurz, je Person 1×, nie Bots,
Nennung nur des Mitglieds, nachholen beim Start nur für VIP seit der Anfrage, fremder Server nie."""
import asyncio
import os
import sys
import unittest
from datetime import datetime, timezone

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)


class Ch:
    def __init__(self, name):
        self.name, self.sent = name, []
        self.mention = f"<#{name}>"

    async def send(self, text, allowed_mentions=None):
        self.sent.append((text, allowed_mentions))


class Guild:
    def __init__(self, gid, chans, members=()):
        self.id, self.text_channels, self.members, self.name = gid, chans, list(members), "Alpine Vanguard"


class Member:
    def __init__(self, mid, name, guild, bot=False, joined=None):
        self.id, self.name, self.guild, self.bot, self.joined_at = mid, name, guild, bot, joined
        self.mention = f"<@{mid}>"


def run(c):
    return asyncio.run(c)


class Begruessung(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from bot_harness import load_bot
        load_bot()
        cls.m = sys.modules["begruessung_bot"]

    def setUp(self):
        m = self.m
        self.saved_cfg = dict(m.cfg)
        m.cfg["guild_id"], m.cfg["guild_name"] = 77, "Alpine Vanguard"
        self.saved_state = m.state.data.pop("begruessung", None)
        m.state.data["begruessung"] = {"vip": ["gruppe_test_1"]}
        self.saved_save = m.state.save
        m.state.save = lambda: None
        self.allg, self.bew = Ch("allgemein"), Ch("bewerbung")
        self.g = Guild(77, [Ch("willkommen"), self.allg, self.bew])

    def tearDown(self):
        m = self.m
        m.cfg.clear()
        m.cfg.update(self.saved_cfg)
        m.state.data.pop("begruessung", None)
        if self.saved_state is not None:
            m.state.data["begruessung"] = self.saved_state
        m.state.save = self.saved_save

    def test_T_BEGRUESSUNG(self):
        now = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)
        mel = Member(1, "gruppe_test_1", self.g)
        self.assertTrue(run(self.m.greet(mel, now)))
        text, am = self.allg.sent[-1]
        self.assertIn("Hallo <@1>, schön, dass ihr da seid", text)
        self.assertIn("<#bewerbung>", text)
        self.assertFalse(am.everyone)
        self.assertFalse(run(self.m.greet(mel, now)))                              # nur 1×
        freund = Member(2, "irgendwer", self.g)
        self.assertTrue(run(self.m.greet(freund, now)))
        self.assertIn("Hallo <@2>, willkommen bei **Alpine Vanguard**", self.allg.sent[-1][0])
        self.assertIn("Kommst du mit einer Gruppe?", self.allg.sent[-1][0])
        self.assertFalse(run(self.m.greet(Member(3, "botty", self.g, bot=True), now)))
        spaet = datetime(2027, 1, 2, tzinfo=timezone.utc)
        self.assertFalse(run(self.m.greet(Member(4, "spaeter", self.g), spaet)))   # nach dem Fenster: still
        self.assertTrue(run(self.m.greet(Member(5, "Gruppe_Test_1", self.g), spaet)))   # VIP immer (Gross/Klein egal)
        fremd = Guild(99, [Ch("allgemein")])
        self.assertFalse(run(self.m.greet(Member(6, "x", fremd), now)))
        self.assertEqual(len(self.allg.sent), 3)

    def test_ohne_vip_liste_nur_kurz(self):
        self.m.state.data["begruessung"] = {}
        now = datetime(2026, 12, 8, tzinfo=timezone.utc)
        self.assertEqual(self.m.should_greet(Member(1, "gruppe_test_1", self.g), now), "neu")
        self.g.members = [Member(1, "gruppe_test_1", self.g, joined=now)]
        self.assertEqual(run(self.m.catch_up(self.g, now)), 0)

    def test_kein_spielername_im_code(self):
        with open(os.path.join(HERE, "..", "begruessung_bot.py"), encoding="utf-8") as f:
            code = f.read()
        self.assertNotIn("VIP = {", code)                                            # öffentliches Repo: Namen nur in state.json
        self.assertIn('state.data.get("begruessung") or {}).get("vip")', code)

    def test_ohne_allgemein_in_willkommen(self):
        will = Ch("willkommen")
        g = Guild(77, [will])
        self.assertTrue(run(self.m.greet(Member(9, "neu", g), datetime(2026, 12, 8, tzinfo=timezone.utc))))
        self.assertIn("#bewerbung", will.sent[0][0])
        self.assertFalse(run(self.m.greet(Member(10, "neu2", Guild(77, [])), datetime(2026, 12, 8, tzinfo=timezone.utc))))

    def test_nachholen_nur_vip_seit_anfrage(self):
        now = datetime(2026, 12, 8, tzinfo=timezone.utc)
        self.g.members = [Member(1, "gruppe_test_1", self.g, joined=datetime(2026, 12, 7, 17, 0, tzinfo=timezone.utc)),
                          Member(2, "andere", self.g, joined=datetime(2026, 12, 7, 17, 0, tzinfo=timezone.utc))]
        self.assertEqual(run(self.m.catch_up(self.g, now)), 1)
        self.assertEqual(run(self.m.catch_up(self.g, now)), 0)                     # schon gegrüsst
        self.m.state.data["begruessung"] = {"vip": ["gruppe_test_1"]}
        self.g.members = [Member(1, "gruppe_test_1", self.g, joined=datetime(2026, 12, 1, tzinfo=timezone.utc))]
        self.assertEqual(run(self.m.catch_up(self.g, now)), 0)                     # vor der Anfrage beigetreten: nicht nachholen


if __name__ == "__main__":
    unittest.main()
