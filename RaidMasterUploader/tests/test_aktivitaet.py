"""UP-AUSWERTUNG1 erster Teil: Aktivitätsindex und Zu-/Abgänge je Stand (zentral/aktivitaet.py, über verlauf.Verlauf.ablegen)."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aktivitaet  # noqa: E402
import daten  # noqa: E402
import verlauf  # noqa: E402
from test_daten import TOKEN, FakeGitHub  # noqa: E402
from test_fremd_teil import T0  # noqa: E402


def items(d):
    """{id: (median, minBuyout, menge, absatzx10)} -> Form von fremd.parse_table (8 Werte nach Position)."""
    return {i: (med, mb, m, 0, 0, 0, 0, ax) for i, (med, mb, m, ax) in d.items()}


A = {1: (100, 90, 10, 50), 2: (2000, 1500, 4, 300), 3: (50, 40, 0, 20)}       # Stand 1
B = {1: (100, 90, 7, 50), 2: (2000, 1500, 9, 300), 4: (10, 10, 3, None)}      # Stand 2 (2 Std. später): 3 fehlt, 4 neu


class Rechnung(unittest.TestCase):
    def test_summen_von_hand(self):
        s = aktivitaet.summen({i: (mb, med, m, ax) for i, (med, mb, m, ax) in A.items()})
        # menge 10+4+0 = 14; mit Menge 2; absatz 5+30+2 = 37/Tag; umsatz 5×100 + 30×2000 + 2×50 = 60'600 Kupfer = 6 Gold (gerundet)
        self.assertEqual((s["items"], s["mit_menge"], s["menge"], s["absatz_tag"], s["umsatz_tag_g"]), (3, 2, 14, 37.0, 6))
        # Absatz > Angebot: Item 2: 30 > 4×1, ×2 (8), ×5 (20) -> ja; Item 1: 5 > 10? nein; Item 3 ohne Menge zählt nicht -> 1 von 2
        self.assertEqual(s["absatz_gt_angebot"], {"x1": 0.5, "x2": 0.5, "x5": 0.5})

    def test_zu_abgaenge_von_hand(self):
        a = {i: (mb, med, m, ax) for i, (med, mb, m, ax) in A.items()}
        b = {i: (mb, med, m, ax) for i, (med, mb, m, ax) in B.items()}
        z = aktivitaet.zeile(T0 + 7200, b, T0, a)
        # AKT-3: nur Items in BEIDEN Ständen (1 und 2): Item 1: 10 -> 7 = Abgang 3; Item 2: 4 -> 9 = Zugang 5; 3 und 4 zählen nicht
        self.assertEqual((z["zugang"], z["abgang"], z["dt_min"], z["gemeinsam_items"]), (5, 3, 120, 2))
        self.assertEqual((z["zugang_h"], z["abgang_h"]), (2, 2))                  # 5/2 = 2,5 -> 2 (gerade), 3/2 = 1,5 -> 2
        self.assertNotIn("unvollstaendig", z)                                     # 3 Items gegen 3 Items
        # absatz B: 5 + 30 + 0 (leer) = 35/Tag -> erwartet in 2 Std. 35×2/24 = 2,9167; Abgang 3 -> 1,029
        self.assertEqual(z["abgang_zu_absatz"], 1.029)
        self.assertFalse(z["lang"])

    def test_erster_stand_ohne_vergleich(self):
        z = aktivitaet.zeile(T0, {1: (1, 1, 1, 10)}, None, None)
        self.assertIsNone(z["vor"])
        self.assertNotIn("zugang", z)


class ImVerlauf(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.gh.refs["main"] = "0" * 40
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.out = []
        self.vl = verlauf.Verlauf(daten.GitHubAPI(self.gh.repo, TOKEN), log=self.out.append, clock=lambda: T0 + 86400)

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig

    def doc(self):
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        return json.loads(self.gh.blobs[self.gh.trees[c["tree"]][aktivitaet.DATEI]])

    def test_zeilen_und_nachtragen_rechnet_nachfolger_neu(self):
        self.vl.ablegen(T0, items(A), "zentral")
        self.vl.ablegen(T0 + 4 * 3600, items(B), "zentral")                    # 4 Std. -> "lang"
        z = {x["stand"]: x for x in self.doc()["staende"]}
        self.assertEqual(z[T0 + 4 * 3600]["vor"], T0)
        self.assertTrue(z[T0 + 4 * 3600]["lang"])
        mitte = {1: (100, 90, 9, 50), 2: (2000, 1500, 4, 300), 3: (50, 40, 0, 20)}
        self.vl.ablegen(T0 + 7200, items(mitte), "nachgetragen")               # dazwischen nachgetragen
        z = {x["stand"]: x for x in self.doc()["staende"]}
        self.assertEqual([x["stand"] for x in self.doc()["staende"]], [T0, T0 + 7200, T0 + 4 * 3600])
        self.assertEqual((z[T0 + 7200]["vor"], z[T0 + 7200]["zugang"], z[T0 + 7200]["abgang"]), (T0, 0, 1))       # 10 -> 9
        self.assertEqual((z[T0 + 4 * 3600]["vor"], z[T0 + 4 * 3600]["zugang"], z[T0 + 4 * 3600]["abgang"]), (T0 + 7200, 5, 2))  # 9->7, 4->9
        self.assertFalse(z[T0 + 4 * 3600]["lang"])
        self.assertIn("Aktivität: Zugänge", "\n".join(self.out))

    def test_kein_item_und_kein_name_in_der_datei(self):
        self.vl.ablegen(T0, items(A), "Rechnername")
        text = json.dumps(self.doc())
        self.assertNotIn("Rechnername", text)
        self.assertNotIn('"1"', text)                                           # keine Item-Listen

    def test_akt1_fehler_in_der_auswertung_stand_trotzdem_gesichert(self):
        self.vl.ablegen(T0, items(A), "zentral")
        vorher = self.doc()
        orig = aktivitaet.zeile
        aktivitaet.zeile = lambda *a, **k: (_ for _ in ()).throw(KeyError("kaputt"))
        try:
            self.assertEqual(self.vl.ablegen(T0 + 3600, items(B), "zentral"), "gesichert")
        finally:
            aktivitaet.zeile = orig
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        self.assertIn(verlauf.pfad(T0 + 3600), self.gh.trees[c["tree"]])                    # Stand im Zweig
        self.assertEqual(self.doc(), vorher)                                                 # aktivitaet.json unverändert
        self.assertIn("Aktivität: Fehler (KeyError: 'kaputt') – Stand trotzdem gesichert.", self.out)
        self.assertIn("Verlauf: Stand", "\n".join(self.out))

    def test_akt1_ohne_alte_datei_bleibt_ohne(self):
        orig = aktivitaet.zeile
        aktivitaet.zeile = lambda *a, **k: (_ for _ in ()).throw(ValueError("x"))
        try:
            self.assertEqual(self.vl.ablegen(T0, items(A), "zentral"), "gesichert")
        finally:
            aktivitaet.zeile = orig
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        self.assertNotIn(aktivitaet.DATEI, self.gh.trees[c["tree"]])

    def test_akt2_alte_staende_ohne_zeile_nachgerechnet(self):
        orig = aktivitaet.zeile
        aktivitaet.zeile = lambda *a, **k: (_ for _ in ()).throw(ValueError("vor dem Einsatz"))
        try:                                                                                 # wie die 7 nachgetragenen Stände: ohne Zeilen
            self.vl.ablegen(T0, items(A), "nachgetragen")
            self.vl.ablegen(T0 + 3600, items(B), "nachgetragen")
        finally:
            aktivitaet.zeile = orig
        drei = {1: (100, 90, 1, 50), 2: (2000, 1500, 9, 300), 4: (10, 10, 3, None)}
        self.vl.ablegen(T0 + 7200, items(drei), "zentral")
        z = {x["stand"]: x for x in self.doc()["staende"]}
        self.assertEqual(sorted(z), [T0, T0 + 3600, T0 + 7200])
        self.assertIsNone(z[T0]["vor"])
        self.assertEqual((z[T0 + 3600]["vor"], z[T0 + 3600]["zugang"], z[T0 + 3600]["abgang"]), (T0, 5, 3))   # wie test_zu_abgaenge_von_hand
        self.assertEqual((z[T0 + 7200]["vor"], z[T0 + 7200]["zugang"], z[T0 + 7200]["abgang"]), (T0 + 3600, 0, 6))
        self.assertIn("Aktivität: 2 Stand/Stände ohne Zeile nachgerechnet.", self.out)
        self.vl.ablegen(T0 + 10800, items(drei), "zentral")                                  # danach nichts mehr nachzurechnen
        self.assertEqual(sum("nachgerechnet" in x for x in self.out), 1)

    # -- AKT-3: unvollständige Stände -------------------------------------------------------------------------------------------------------
    def voll(self, n, menge=10):
        return items({i: (100, 90, menge, 10) for i in range(1, n + 1)})

    def test_akt3_unvollstaendig_markiert_und_nicht_vorgaenger(self):
        self.vl.ablegen(T0, self.voll(100, 10), "zentral")
        self.vl.ablegen(T0 + 3600, self.voll(90, 10), "zentral")            # 90 % < 95 % -> unvollständig (wie 6'303 statt ~7'000)
        self.vl.ablegen(T0 + 7200, self.voll(100, 12), "zentral")           # wieder vollständig
        z = {x["stand"]: x for x in self.doc()["staende"]}
        self.assertTrue(z[T0 + 3600]["unvollstaendig"])
        self.assertEqual((z[T0 + 3600]["zugang"], z[T0 + 3600]["abgang"], z[T0 + 3600]["gemeinsam_items"]), (0, 0, 90))  # fehlende ≠ Abgang
        self.assertEqual(z[T0 + 7200]["vor"], T0)                           # gegen den letzten VOLLSTÄNDIGEN
        self.assertEqual((z[T0 + 7200]["zugang"], z[T0 + 7200]["abgang"], z[T0 + 7200]["dt_min"]), (200, 0, 120))   # 100 × (12 − 10)
        self.assertNotIn("unvollstaendig", z[T0 + 7200])
        c = self.gh.commits[self.gh.refs[verlauf.BRANCH]]
        idx = json.loads(self.gh.blobs[self.gh.trees[c["tree"]][verlauf.INDEX]])
        self.assertEqual(idx["unvollstaendig"], [T0 + 3600])
        self.assertIn("Aktivität: Stand unvollständig (90 Items, Vorgänger 100) – zählt nicht als Vorgänger.", self.out)

    def test_akt3_grenze_95_prozent(self):
        self.vl.ablegen(T0, self.voll(100), "zentral")
        self.vl.ablegen(T0 + 3600, self.voll(95), "zentral")                # genau 95 % = vollständig
        self.vl.ablegen(T0 + 7200, self.voll(90), "zentral")                # 90 < 95 % von 95 (90,25) -> unvollständig
        z = {x["stand"]: x for x in self.doc()["staende"]}
        self.assertNotIn("unvollstaendig", z[T0 + 3600])
        self.assertTrue(z[T0 + 7200]["unvollstaendig"])

    def test_akt3_nachgetragener_unvollstaendiger_stand_aendert_nachfolger_nicht(self):
        self.vl.ablegen(T0, self.voll(100, 10), "zentral")
        self.vl.ablegen(T0 + 7200, self.voll(100, 13), "zentral")
        self.vl.ablegen(T0 + 3600, self.voll(50, 1), "nachgetragen")        # unvollständig dazwischen
        z = {x["stand"]: x for x in self.doc()["staende"]}
        self.assertTrue(z[T0 + 3600]["unvollstaendig"])
        self.assertEqual((z[T0 + 7200]["vor"], z[T0 + 7200]["zugang"]), (T0, 300))   # weiter gegen T0, nicht gegen den Lückenstand


if __name__ == "__main__":
    unittest.main()
