"""T-SICHER1-ROLLE (ab Bot 1.5.220): Bot-Adminrechte über die ROLLEN-ID der Offiziersrolle, nicht über den Namen."""
import os
import sys
import types
import unittest
from unittest import mock

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

N = types.SimpleNamespace


class OffizierRolle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from bot_harness import load_bot
        load_bot()
        cls.o = sys.modules.get("offizier_rolle") or __import__("offizier_rolle")
        cls.grund = sys.modules["grund"]
        import discord
        cls.discord = discord

    def setUp(self):
        st = self.o.state.data
        self.alt = {k: st.pop(k, None) for k in (self.o.STATE_KEY, self.o.MELDUNG_KEY)}
        self.alt_cfg = self.o.cfg.pop("officer_role_id", None)
        self.meldungen = []
        self.p = mock.patch.object(self.o, "_melden", side_effect=lambda t, a: self._melden(t, a))
        self.p.start()
        self.orig_melden = None

    def _melden(self, text, art):
        if self.o.state.data.get(self.o.MELDUNG_KEY) == art:
            return
        self.o.state.data[self.o.MELDUNG_KEY] = art
        self.meldungen.append(text)

    def tearDown(self):
        self.p.stop()
        st = self.o.state.data
        for k, v in self.alt.items():
            st.pop(k, None)
            if v is not None:
                st[k] = v
        self.o.cfg.pop("officer_role_id", None)
        if self.alt_cfg is not None:
            self.o.cfg["officer_role_id"] = self.alt_cfg

    def member(self, guild, *rollen, uid=7):
        m = mock.MagicMock(spec=self.discord.Member)
        m.id, m.guild, m.roles, m.nick, m.global_name, m.name = uid, guild, list(rollen), None, None, f"m{uid}"
        return m

    def test_T_SICHER1_ROLLE_id_statt_name(self):
        off = N(id=501, name="Offizier")
        g = N(roles=[off, N(id=502, name="Mitglied")], owner_id=1)
        echt = self.member(g, off)
        self.assertTrue(self.grund.is_admin(echt))
        self.assertEqual(self.o.state.data[self.o.STATE_KEY], 501)
        self.assertEqual(len(self.meldungen), 1)
        # zweite Rolle gleichen Namens: keine Rechte
        falsch = N(id=666, name="offizier")
        g.roles.append(falsch)
        zweite = self.member(g, falsch, uid=8)
        self.assertFalse(self.grund.is_admin(zweite))
        self.assertTrue(any(r.name.lower() == "offizier" for r in zweite.roles))
        self.assertTrue(self.grund.is_admin(echt))
        # festgelegte Rolle umbenannt: Rechte bleiben (ID)
        off.name = "Gildenrat"
        self.assertTrue(self.grund.is_admin(echt))
        self.assertFalse(self.grund.is_admin(zweite))

    def test_mehrere_ohne_festlegung_keiner_und_eine_meldung(self):
        a, b = N(id=501, name="Offizier"), N(id=666, name="OFFIZIER")
        g = N(roles=[a, b], owner_id=1)
        self.assertIsNone(self.o.rolle_id(g))
        self.assertIsNone(self.o.rolle_id(g))
        self.assertEqual(len(self.meldungen), 1)
        self.assertIn("2 Rollen heissen", self.meldungen[0])
        self.assertFalse(self.grund.is_admin(self.member(g, a)))
        besitzer = self.member(g, uid=1)
        self.assertTrue(self.grund.is_admin(besitzer))                                    # Server-Besitzer bleibt Notzugang
        self.assertEqual(self.o.ist_offizier(self.member(g, a)), False)

    def test_geloescht_neu_festlegen_und_einstellung(self):
        alt, neu = N(id=501, name="Offizier"), N(id=777, name="Offizier")
        g = N(roles=[alt], owner_id=1)
        self.assertEqual(self.o.rolle_id(g), 501)
        g.roles = [neu]                                                                   # alte Rolle gelöscht, neue angelegt
        self.assertEqual(self.o.rolle_id(g), 777)
        g.roles = []                                                                      # keine mehr
        self.assertIsNone(self.o.rolle_id(g))
        self.assertNotIn(self.o.STATE_KEY, self.o.state.data)
        self.o.cfg["officer_role_id"] = "888"                                             # Einstellung hat Vorrang
        g.roles = [neu, N(id=888, name="Leitung")]
        self.assertEqual(self.o.rolle_id(g), 888)

    def test_festlegen_durch_einrichtung(self):
        bot_rolle, fremd = N(id=501, name="Offizier"), N(id=666, name="Offizier")
        g = N(roles=[bot_rolle, fremd], owner_id=1)
        bot_rolle.guild = g
        self.o.festlegen(bot_rolle)                                                       # server_setup: die vom Bot geführte Rolle
        self.assertEqual(self.o.rolle_id(g), 501)                                         # trotz zweiter Rolle gleichen Namens
        self.o.festlegen(N(id=999, name="Offizier", guild=g))                             # gültige Festlegung wird nicht überschrieben
        self.assertEqual(self.o.rolle_id(g), 501)

    def test_pn_und_datenversand(self):
        pn = sys.modules["pn"]
        r1, r2 = N(id=501, name="Offizier"), N(id=666, name="Offizier")
        a, b = N(id=11, bot=False, roles=[r1]), N(id=12, bot=False, roles=[r2])
        self.assertEqual([m.id for m in pn.offiziere([a, b], None, 501)], [11])
        self.assertEqual(pn.offiziere([a, b], None, None), [])                            # keine Offiziersrolle -> niemand
        dv = sys.modules.get("datenversand_bot") or __import__("datenversand_bot")
        g = N(roles=[r1, r2], members=[N(id=11, bot=False, roles=[r1], display_name="a"), N(id=12, bot=False, roles=[r2], display_name="b")])
        self.assertEqual(dv.officers(g, 0, True), [])                                     # zwei gleichnamige, nichts festgelegt -> niemand
        self.o.state.data[self.o.STATE_KEY] = 501
        self.assertEqual([m.id for m in dv.officers(g, 0, True)], [11])


if __name__ == "__main__":
    unittest.main()
