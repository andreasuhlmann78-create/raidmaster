"""SCHUTZ-M7-1 (Supervisor 11.12.2026 18:41 auf Bericht RM 1827): jedes Modell-3-Gewicht mit m7-Anteil > 0 gilt im Gehirn als "Preis bleibt" [1, 0, 0];
Gewichte ohne m7 bleiben; das Training kann den Schutz nicht überschreiben."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import gehirn  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402


class Schutz(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        self.gh.refs["main"] = "0" * 40
        self.logs: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def training(self, w, gruppen=None, lagen=None, klassen=None):
        d = {"format": 1, "gerechnet": 1000, "uebernommen": False,
             "modell3": {"uebernommen": True, "m7": {"5": 3000, "6": 3000}, "m7_stand": 990,
                         "betrieb": {"w": w, "gruppen": gruppen or {}, "lagen": lagen or {}, "klassen": klassen or {}},
                         "klasse_je_item": {"5": "de", "6": "gear2"}}}
        self.gh.refs[gehirn.TRAINING_ZWEIG] = self.api.commit("t", self.api.make_tree({gehirn.TRAINING_DATEI: self.api.blob(json.dumps(d).encode())}))
        return gehirn.training_werte(self.api, 1060, log=self.logs.append)

    def test_heutiger_betrieb(self):
        # genau der Betrieb vom 11.12. (training.json): allgemein [0,1, 0, 0,9], Lagen duenn/mittel, Gruppe 1s-1g|mittel [0,3, 0, 0,7]
        par, von = self.training([0.1, 0.0, 0.9], gruppen={"1s-1g|duenn": [0.4, 0.6, 0.0], "1s-1g|mittel": [0.3, 0.0, 0.7]},
                                 lagen={"duenn": [0.1, 0.9, 0.0], "mittel": [1.0, 0.0, 0.0]}, klassen={"de": [0.1, 0.9, 0.0]})
        self.assertEqual(par["w"], [1.0, 0.0, 0.0])
        self.assertEqual(par["gruppen"], {"1s-1g|duenn": [0.4, 0.6, 0.0], "1s-1g|mittel": [1.0, 0.0, 0.0]})
        self.assertEqual(par["lagen"], {"duenn": [0.1, 0.9, 0.0], "mittel": [1.0, 0.0, 0.0]})          # ohne m7: unverändert
        self.assertEqual(par["klassen"], {"de": [0.1, 0.9, 0.0]})
        self.assertIn("Schutz m7 (2)", von)
        self.assertTrue(any(x.startswith("Gehirn: SCHUTZ-M7-1 aktiv – 2 Gewicht(e)") for x in self.logs))

    def test_training_kann_nicht_ueberschreiben(self):
        # ein neuer Trainings-Kandidat mit noch mehr m7, auch in Lage und Klasse -> überall Preis bleibt
        par, _ = self.training([0.0, 0.0, 1.0], lagen={"duenn": [0.0, 0.5, 0.5]}, klassen={"gear2": [0.2, 0.0, 0.8]})
        self.assertEqual((par["w"], par["lagen"]["duenn"], par["klassen"]["gear2"]), ([1.0, 0.0, 0.0],) * 3)

    def test_dichtes_item_gleich_minbuyout(self):
        par, _ = self.training([0.1, 0.0, 0.9], klassen={"de": [0.1, 0.9, 0.0]})
        t = (1000, 1000, 50, None, 1100, 1100, 800, 1300)                                                   # minBuyout 1000, m7 3000
        self.assertEqual(gehirn.ahl_3b(t, set(), 6, 2000, dict(par, dichte={6: 20})), 1000)                # dicht: = minBuyout
        self.assertEqual(gehirn.ahl_3b(t, set(), 6, 2000, dict(par, dichte={6: 2})), 1000)                 # Lagen nicht im Training: allgemein
        self.assertEqual(gehirn.ahl_3b(t, set(), 5, 2000, dict(par, dichte={5: 20})), 1900)                # Warengruppe de ohne m7: unverändert
        alt = gehirn.SCHUTZ_M7
        gehirn.SCHUTZ_M7 = False                                                                            # Gegenprobe ohne Schutz: m7 wirkt
        try:
            par2, _ = self.training([0.1, 0.0, 0.9])
            self.assertEqual(gehirn.ahl_3b(t, set(), 6, 2000, dict(par2, dichte={6: 20})), 2800)             # 0,1 × 1000 + 0,9 × 3000
        finally:
            gehirn.SCHUTZ_M7 = alt

    def test_ohne_m7_nichts_ersetzt(self):
        par, von = self.training([0.1, 0.9, 0.0])
        self.assertEqual(par["w"], [0.1, 0.9, 0.0])
        self.assertNotIn("Schutz m7", von)
        self.assertTrue(any("aktiv – 0 Gewicht(e)" in x for x in self.logs))


if __name__ == "__main__":
    unittest.main()
