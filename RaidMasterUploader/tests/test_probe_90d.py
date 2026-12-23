"""VERLAUF-TAGE1 Probe 90d (zentral/probe_90d.py): genau ein Abruf, Schlüssel nie im Protokoll/Repo, Ablage nur im Zweig "probe". Gegenproben."""
from __future__ import annotations

import gzip
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_90d as pr  # noqa: E402
import test_forever_maerkte as tfm  # noqa: E402

KEY = "geheim-123-SCHLUESSEL"
T = 1797897600 + 30 * 60                                              # 22.12. 00:30 UTC


def antwort(tage=95):
    s = [{"t": f"2026-{m:02d}-{d:02d}T00:00:00.000Z", "min": 1} for m, d in
         [(9 + (i + 19) // 30, (i + 19) % 30 + 1) for i in range(tage)]]
    return json.dumps({"range": "90d", "series": s, "item": {"id": 2589, "name": "Name"}, "market": "x"}).encode()


class Probe(tfm.Basis):
    def setUp(self):
        super().setUp()
        self.calls = []
        self.schlaf = []

    def get(self, status=200, body=None):
        def g(url, kopf):
            self.calls.append((url, dict(kopf)))
            return status, {}, antwort() if body is None else body
        return g

    def lauf(self, env=None, status=200, body=None, t=T):
        e = {"AHLEDGER_KEY": KEY}
        e.update(env or {})
        return pr.run(env=e, get=self.get(status, body), sleep=self.schlaf.append, clock=lambda: t, log=self.out.append, api=self.api)

    def probe_dateien(self):
        h = self.api.head(pr.ZWEIG)
        return {e["path"]: self.api.blob_text(e["sha"]) for e in self.api.tree(h)} if h else {}

    def test_ein_abruf_90d_mit_schluessel(self):
        self.assertEqual(self.lauf(), "fertig")
        self.assertEqual(len(self.calls), 1)
        url, kopf = self.calls[0]
        self.assertEqual(url, "https://api.ahledger.com/v1/prices/forever.normal.horde.eu/2589?range=90d")
        self.assertEqual(kopf["Authorization"], f"Bearer {KEY}")
        self.assertEqual(sorted(kopf), ["Accept", "Authorization", "User-Agent"])
        f = self.probe_dateien()
        meta = json.loads(f[f"probe/90d-forever.normal.horde.eu-2589-{T}.json"])
        self.assertEqual((meta["status"], meta["punkte"], meta["abstand_s"], meta["range"]), (200, 95, 86400, "90d"))
        self.assertEqual(gzip.decompress(f[f"probe/90d-forever.normal.horde.eu-2589-{T}.antwort.json.gz"]), antwort())
        self.assertEqual(sorted(f), sorted([f"probe/90d-forever.normal.horde.eu-2589-{T}.json", f"probe/90d-forever.normal.horde.eu-2589-{T}.antwort.json.gz"]))
        for z in ("verlauf", "verlauf-maerkte"):
            self.assertIsNone(self.api.head(z))                                   # nichts in den Verlauf
        log = "\n".join(self.out)
        self.assertIn("HTTP 200", log)
        self.assertIn("95 Punkte", log)
        self.assertNotIn(KEY, log + "".join(d.decode("latin-1") for d in f.values()))   # Schlüssel nie im Protokoll oder Repo
        self.assertNotIn("Name", log)                                            # keine Item-Namen im Protokoll

    def test_403_nur_vermerk(self):
        self.assertEqual(self.lauf(status=403, body=b""), "fertig")
        f = self.probe_dateien()
        self.assertEqual(len(f), 1)
        self.assertEqual(json.loads(next(iter(f.values())))["status"], 403)

    def test_ohne_schluessel_kein_abruf(self):
        self.assertEqual(pr.run(env={"AHLEDGER_KEY": "  "}, get=self.get(), clock=lambda: T, log=self.out.append, api=self.api), "fehler")
        self.assertEqual(self.calls, [])
        self.assertIsNone(self.api.head(pr.ZWEIG))

    def test_ungueltige_eingaben_kein_abruf(self):
        for env in ({"PROBE_MARKT": "forever.pvp.horde.eu/../x"}, {"PROBE_ITEM": "abc"}, {"PROBE_ITEM": "0"}, {"PROBE_MARKT": "us.x"}):
            self.assertEqual(self.lauf(env), "fehler")
        self.assertEqual(self.calls, [])

    def test_sperrminuten_warten(self):
        self.lauf(t=T - 30 * 60 + 17 * 60 + 10)                                    # 00:17:10 -> warten bis 00:20
        self.assertEqual(self.schlaf, [170])
        self.lauf(t=T - 30 * 60 + 20 * 60)                                         # 00:20 -> sofort
        self.assertEqual(self.schlaf, [170])
        self.lauf(t=T - 30 * 60 + 14 * 60 + 59)                                    # 00:14:59 -> sofort
        self.assertEqual(self.schlaf, [170])

    def test_netzfehler_nichts_abgelegt(self):
        def kaputt(url, kopf):
            raise OSError("weg")
        self.assertEqual(pr.run(env={"AHLEDGER_KEY": KEY}, get=kaputt, sleep=lambda s: None, clock=lambda: T, log=self.out.append, api=self.api), "fehler")
        self.assertIsNone(self.api.head(pr.ZWEIG))

    def test_500_fehler_aber_vermerkt(self):
        self.assertEqual(self.lauf(status=500, body=b"x"), "fehler")
        self.assertEqual(len(self.probe_dateien()), 1)

    def test_kein_json(self):
        self.assertEqual(self.lauf(body=b"<html>"), "fertig")
        meta = json.loads(next(v for k, v in self.probe_dateien().items() if k.endswith(".json")))
        self.assertEqual((meta["punkte"], meta["fehler"]), (0, "kein JSON"))

    def test_bisherige_probe_dateien_bleiben(self):
        self.lauf(t=T)
        self.lauf(t=T + 3600)
        self.assertEqual(len(self.probe_dateien()), 4)


if __name__ == "__main__":
    unittest.main()
