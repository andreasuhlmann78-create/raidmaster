"""T-SICHER-UMZUG1-BOT (ab Bot 1.5.220): #testberichte-Aufräumen liest abgeholt.json zuerst aus dem privaten Betriebs-Repo
(Einstellung betrieb_repo + betrieb_token.txt), sonst – nur lesen – aus dem öffentlichen. Schlüssel nie im Protokoll."""
import asyncio
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

TOK = "github_pat_TESTNURFUERTESTS_betrieb_0000"


class Resp:
    def __init__(self, status, text):
        self.status, self._t = status, text

    async def text(self):
        return self._t

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class Sitzung:
    antworten: dict = {}
    abrufe: list = []

    def __init__(self, *a, **k):
        pass

    def get(self, url, headers=None):
        Sitzung.abrufe.append((url, dict(headers or {})))
        return Resp(*Sitzung.antworten.get(url, (404, "")))

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class Umzug(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from bot_harness import load_bot
        load_bot()
        cls.tb = sys.modules["tb_aufraeumen"]
        cls.bb = sys.modules["betrieb_bot"]

    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir)

    def token(self, text=TOK):
        with open(os.path.join(self.dir, "betrieb_token.txt"), "w") as f:
            f.write(text)

    def test_quellen(self):
        tb = self.tb
        pub = "https://raw.githubusercontent.com/a/pub/HEAD/testberichte/abgeholt.json"
        self.assertEqual(tb.quellen({"update_repo": "a/pub"}, self.dir), [(pub, {})])                     # ohne Einrichtung: wie bisher
        self.assertEqual(len(tb.quellen({"update_repo": "a/pub", "betrieb_repo": "a/priv"}, self.dir)), 1)  # Repo ohne Schlüssel: nur öffentlich
        self.token()
        q = tb.quellen({"update_repo": "a/pub", "betrieb_repo": "a/priv"}, self.dir)
        self.assertEqual([u for u, _ in q], ["https://api.github.com/repos/a/priv/contents/testberichte/abgeholt.json", pub])
        self.assertEqual(q[0][1]["Authorization"], "Bearer " + TOK)
        self.assertEqual(q[0][1]["Accept"], "application/vnd.github.raw")
        self.assertEqual(len(tb.quellen({"betrieb_repo": "a/priv/../x"}, self.dir)), 0)                    # kein gültiger Name
        self.token("zwei teile")
        self.assertEqual(len(tb.quellen({"update_repo": "a/pub", "betrieb_repo": "a/priv"}, self.dir)), 1)  # kaputter Schlüssel: nicht benutzt

    def lauf(self, antworten, cfg):
        bb = self.bb
        import aiohttp
        Sitzung.antworten, Sitzung.abrufe = antworten, []
        gel = []

        async def cleanup(guild, ids, done):
            gel.append(list(ids))
            return 0, None
        saved = (aiohttp.ClientSession, bb.tb_aufraeumen.cleanup, bb.bot_guild, bb.BASE, dict(bb.cfg))
        aiohttp.ClientSession, bb.tb_aufraeumen.cleanup, bb.bot_guild, bb.BASE = Sitzung, cleanup, (lambda: object()), self.dir
        bb.cfg.clear()
        bb.cfg.update(cfg)
        try:
            with self.assertLogs("raidmaster", level="DEBUG") as cm:
                bb.log.debug("x")
                asyncio.run(bb.tb_cleanup_loop.coro())
        finally:
            aiohttp.ClientSession, bb.tb_aufraeumen.cleanup, bb.bot_guild, bb.BASE, alt = saved
            bb.cfg.clear()
            bb.cfg.update(alt)
        self.assertNotIn(TOK, "\n".join(cm.output))
        return gel, [u for u, _ in Sitzung.abrufe]

    def test_T_SICHER_UMZUG1_BOT_privat_zuerst_dann_oeffentlich(self):
        self.token()
        cfg = {"update_repo": "a/pub", "betrieb_repo": "a/priv"}
        priv = "https://api.github.com/repos/a/priv/contents/testberichte/abgeholt.json"
        pub = "https://raw.githubusercontent.com/a/pub/HEAD/testberichte/abgeholt.json"
        # nach dem Umzug: privat vorhanden -> nur privat gelesen
        gel, abrufe = self.lauf({priv: (200, '{"ids": ["123456789012345678"]}'), pub: (200, '{"ids": ["999999999999999999"]}')}, cfg)
        self.assertEqual((gel, abrufe), ([["123456789012345678"]], [priv]))
        # vor dem Umzug: privat fehlt (404) -> öffentlich (Rückfall, nur lesen)
        gel, abrufe = self.lauf({pub: (200, '{"ids": ["999999999999999999"]}')}, cfg)
        self.assertEqual((gel, abrufe), ([["999999999999999999"]], [priv, pub]))
        # nirgends: nichts gelöscht
        gel, abrufe = self.lauf({}, cfg)
        self.assertEqual(gel, [])

    def test_T_TB_QUELLE_protokoll(self):
        """ab 1.5.221: eine Zeile, aus welcher Quelle gelesen wurde (nur Art + Code), beim ersten Lauf und bei jedem Wechsel."""
        bb = self.bb
        self.token()
        cfg = {"update_repo": "a/pub", "betrieb_repo": "a/priv"}
        priv = "https://api.github.com/repos/a/priv/contents/testberichte/abgeholt.json"
        pub = "https://raw.githubusercontent.com/a/pub/HEAD/testberichte/abgeholt.json"
        bb._TB_QUELLE["letzte"] = None
        zeilen = []
        orig = (bb.log.info, bb.log.warning)
        bb.log.info = lambda t, *a: zeilen.append(("info", t % a if a else t))
        bb.log.warning = lambda t, *a: zeilen.append(("warn", t % a if a else t))
        try:
            self.lauf({priv: (200, '{"ids": []}')}, cfg)
            self.lauf({priv: (200, '{"ids": []}')}, cfg)                                  # gleich -> keine zweite Zeile
            self.lauf({pub: (200, '{"ids": []}')}, cfg)                                   # privat 404 -> Rückfall
            self.lauf({}, cfg)
        finally:
            bb.log.info, bb.log.warning = orig
        self.assertEqual(zeilen, [
            ("info", "#testberichte aufräumen: Liste aus dem Betriebs-Repo (privat 200)"),
            ("info", "#testberichte aufräumen: Liste aus dem öffentlichen Repo (privat 404, öffentlich 200)"),
            ("warn", "#testberichte aufräumen: keine Liste lesbar (privat 404, öffentlich 404)")])
        for _, t in zeilen:
            self.assertNotIn(TOK, t)
            self.assertNotIn("a/priv", t)

    def test_ohne_einrichtung_wie_bisher(self):
        pub = "https://raw.githubusercontent.com/a/pub/HEAD/testberichte/abgeholt.json"
        gel, abrufe = self.lauf({pub: (200, '{"ids": ["123456789012345678"]}')}, {"update_repo": "a/pub"})
        self.assertEqual((gel, abrufe), ([["123456789012345678"]], [pub]))

    def test_gitignore(self):
        with open(os.path.join(HERE, "..", "..", ".gitignore"), encoding="utf-8") as f:
            g = f.read().splitlines()
        self.assertIn("RaidMasterBot/betrieb_token.txt", g)
        self.assertIn("RaidMasterBot/frische_token.txt", g)


if __name__ == "__main__":
    unittest.main()
