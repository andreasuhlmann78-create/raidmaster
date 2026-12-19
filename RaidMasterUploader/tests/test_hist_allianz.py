"""MARKT-ALLIANZ1 (d): Preisgeschichte der Allianz-Märkte – erst nach unserem Markt, einzeln je Markt, eigener Zweig/Index, nie gemischt."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fremd  # noqa: E402
import hist_train  # noqa: E402
import historie  # noqa: E402
import maerkte  # noqa: E402
import test_historie as th  # noqa: E402

PVP, NORMAL = "forever.pvp.alliance.eu", "forever.normal.alliance.eu"


def tab(markt: str, n: int = 50) -> bytes:
    return th.tabelle(n).replace(b"forever/pvp/horde/eu", markt.replace(".", "/").encode())


class Allianz(unittest.TestCase):
    tearDown, sleep, stunde = th.Ablauf.tearDown, th.Ablauf.sleep, th.Ablauf.stunde

    def setUp(self):
        th.Ablauf.setUp(self)
        alt, historie.PARALLEL = historie.PARALLEL, 1                                  # run() holt voll; ohne Threads (Nachbau-Uhr) -> stabil
        self.addCleanup(setattr, historie, "PARALLEL", alt)

    def maerkte_zweig(self, inhalt: dict):
        self.gh.refs[maerkte.ZWEIG] = self.api.commit("M", self.api.make_tree({f"{k}.txt": self.api.blob(v) for k, v in inhalt.items()}))

    def index_fertig(self, markt, rng="7d", wann=None):
        """fertig "jetzt" (frisch, kein Nachziehen) – wann=… für ältere Stände (HIST-WAECHTER1 (a))."""
        idx = {"format": 2, "markt": markt, "items": {}, "fertig": {rng: int(self.clock[0] if wann is None else wann)}, "nicht_vor": 0, "laeufe": 1,
               "nennung": fremd.NENNUNG}
        self.gh.refs[historie.zweig_fuer(markt)] = self.api.commit("I", self.api.make_tree({historie.INDEX: self.api.blob(json.dumps(idx).encode())}))

    def lauf(self, markt):
        return historie.Historie(self.api, self.net, "2.3.44", sleep=self.sleep, clock=lambda: self.clock[0], log=self.logs.append,
                                 markt=markt).lauf()

    def waehle(self, rng="7d"):
        return historie.waehle_markt(self.api, rng, self.clock[0], self.logs.append)

    def test_reihenfolge_erst_horde_dann_fest_einzeln(self):
        self.maerkte_zweig({m: tab(m) for m in maerkte.FEST})
        self.assertEqual(self.waehle(), (fremd.MARKT, []))                              # Horde nicht fertig
        self.index_fertig(fremd.MARKT)
        self.assertEqual(self.waehle(), (maerkte.FEST[0], []))
        self.index_fertig(maerkte.FEST[0])
        self.assertEqual(self.waehle(), (maerkte.FEST[1], []))
        for m in maerkte.FEST:
            self.index_fertig(m)
        self.assertEqual(self.waehle(), (None, []))
        self.assertEqual(self.waehle("30d"), (fremd.MARKT, []))                          # andere range: wieder von vorn

    def test_markt_ohne_tabelle_wird_uebersprungen(self):
        """Auflage 06:45: Kette darf nicht hängen – pvp ohne Tabelle, normal mit verworfener (fremder) Tabelle, rp gültig -> rp."""
        self.index_fertig(fremd.MARKT)
        self.maerkte_zweig({NORMAL: tab(PVP), "forever.rp.alliance.eu": tab("forever.rp.alliance.eu")})
        self.assertEqual(self.waehle(), ("forever.rp.alliance.eu", [PVP, NORMAL]))
        self.assertIn(f"Historie: {PVP} übersprungen: keine Tabelle.", self.logs)
        self.assertIn(f"Historie: {NORMAL} übersprungen: keine Tabelle.", self.logs)

    def test_kein_markt_mit_tabelle(self):
        import zentral
        self.index_fertig(fremd.MARKT)
        orig = zentral.uploader_version
        zentral.uploader_version = lambda: "2.3.44"
        try:
            r = historie.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": th.TOKEN}, get=self.net, sleep=self.sleep,
                             clock=lambda: self.clock[0], log=self.logs.append)
        finally:
            zentral.uploader_version = orig
        self.assertEqual((r, self.net.calls), ("keine_tabelle", []))
        self.assertIn(f"kein offener Markt mit gültiger Tabelle ({len(maerkte.FEST)} übersprungen)", "\n".join(self.logs))   # 4 Allianz + 3 Horde EU

    def test_eigener_zweig_eigene_urls_horde_unberuehrt(self):
        self.maerkte_zweig({PVP: tab(PVP)})
        horde_vorher = self.gh.refs.get(historie.ZWEIG)
        self.lauf(PVP)
        self.assertTrue(self.net.calls)
        self.assertTrue(all(f"/v1/prices/{PVP}/" in c[2] for c in self.net.calls))       # nur Allianz-Adressen
        self.assertEqual(self.gh.refs.get(historie.ZWEIG), horde_vorher)                 # Zweig "historie" unverändert
        c = self.gh.commits[self.gh.refs[f"historie-{PVP}"]]
        idx = json.loads(self.gh.blobs[self.gh.trees[c["tree"]][historie.INDEX]])
        self.assertEqual(idx["markt"], PVP)
        f, z = hist_train.lies_historie(self.api, log=self.logs.append)                  # Training liest nur "historie" -> nichts von der Allianz
        self.assertEqual((f, z["items"]), ([], 0))

    def test_fremder_index_im_zweig_bricht_ab(self):
        self.index_fertig(NORMAL)
        self.gh.refs[historie.zweig_fuer(PVP)] = self.gh.refs[historie.zweig_fuer(NORMAL)]  # Index von NORMAL im PVP-Zweig
        self.maerkte_zweig({PVP: tab(PVP)})
        with self.assertRaises(ValueError):
            self.lauf(PVP)
        self.assertEqual(self.net.calls, [])

    def test_tabelle_falscher_markt_verworfen(self):
        self.maerkte_zweig({PVP: tab(NORMAL)})                                           # unter PVP liegt eine NORMAL-Tabelle
        self.assertEqual(self.lauf(PVP), "keine_tabelle")
        self.assertEqual(self.net.calls, [])
        self.assertIn(f"Tabelle {PVP} verworfen (anderer Markt", "\n".join(self.logs))

    def test_ohne_tabelle(self):
        self.assertEqual(self.lauf(PVP), "keine_tabelle")
        self.assertEqual(self.net.calls, [])

    def test_run_waehlt_nach_horde_die_allianz(self):
        import zentral
        self.index_fertig(fremd.MARKT)
        self.maerkte_zweig({maerkte.FEST[0]: tab(maerkte.FEST[0])})
        orig = zentral.uploader_version
        zentral.uploader_version = lambda: "2.3.44"
        try:
            historie.run(env={"DATEN_REPO": self.gh.repo, "DATEN_TOKEN": th.TOKEN}, get=self.net, sleep=self.sleep,
                         clock=lambda: self.clock[0], log=self.logs.append)
        finally:
            zentral.uploader_version = orig
        self.assertIn(f"Historie: Markt {maerkte.FEST[0]} (unser Markt ist fertig).", self.logs)
        self.assertTrue(all(f"/v1/prices/{maerkte.FEST[0]}/" in c[2] for c in self.net.calls))


if __name__ == "__main__":
    unittest.main()
