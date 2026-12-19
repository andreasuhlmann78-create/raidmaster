"""MARKT-HORDE-EU1 (Entscheid Nutzer 10.12. 19:55, Auftrag Supervisor 19:56): die drei übrigen EU-Horde-Märkte (normal, rppvp, rp) genau wie die
vier Allianz-Märkte – Tabelle (maerkte.py), Verlauf (verlauf_maerkte.py), 30-Tage-Geschichte (historie.py/hist_waechter.py, nach der Allianz).
Auftrag (b): KEINE Wirkung auf Gehirn/Training/feste Prüfmenge/Prüfsteine – belegt über die Zweige, die diese lesen ("verlauf", "historie"),
und über die Aufrufe im Code (lies_historie/lies_reihen ohne fremden Zweig). Gegenproben siehe Bericht (alte FEST-Liste, Grenze 8, Zweig-Zuordnung)."""
from __future__ import annotations

import ast
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZENTRAL = os.path.join(HERE, "zentral")
sys.path.insert(0, HERE)
sys.path.insert(0, ZENTRAL)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fremd  # noqa: E402
import hist_train  # noqa: E402
import historie  # noqa: E402
import maerkte  # noqa: E402
import verlauf  # noqa: E402
import verlauf_maerkte as vm  # noqa: E402
import waechter_training as wt  # noqa: E402
import test_hist_allianz as ta  # noqa: E402
import test_markt_allianz as tma  # noqa: E402

NORMAL_H, RPPVP_H, RP_H = "forever.normal.horde.eu", "forever.rppvp.horde.eu", "forever.rp.horde.eu"
ALLIANZ = ("forever.pvp.alliance.eu", "forever.normal.alliance.eu", "forever.rp.alliance.eu", "forever.rppvp.alliance.eu")
FREMD3 = ("forever.normal.horde.us", "forever.pvp.alliance.us", "forever.rp.horde.us")


class Liste(unittest.TestCase):
    def test_fest_allianz_dann_horde_eu(self):
        self.assertEqual(maerkte.HORDE_EU, (NORMAL_H, RPPVP_H, RP_H))                # Reihenfolge Auftrag (a): normal/rppvp/rp
        self.assertEqual(maerkte.FEST, ALLIANZ + (NORMAL_H, RPPVP_H, RP_H))          # Allianz wie bisher zuerst
        self.assertNotIn(fremd.MARKT, maerkte.FEST)                                  # unser Markt bleibt beim eigenen Schritt (fremd.py)
        self.assertEqual(len(set(maerkte.FEST)), 7)
        for k in maerkte.HORDE_EU:
            self.assertRegex(k, maerkte.KENNUNG)

    def test_grenzen_reichen_fuer_7_feste_und_3_gemeldete(self):
        self.assertGreaterEqual(maerkte.MAX_MAERKTE, len(maerkte.FEST) + 3)
        self.assertGreaterEqual(maerkte.MAX_JE_LAUF, maerkte.MAX_MAERKTE)
        self.assertLessEqual(maerkte.MAX_JE_LAUF, 30)                                # Grenze ohne Schlüssel 30/Min. (je Lauf höchstens so viele Abrufe)

    def test_eigene_zweige_nie_die_des_trainings(self):
        for k in maerkte.HORDE_EU:
            self.assertEqual(historie.zweig_fuer(k), f"historie-{k}")
            self.assertNotIn(historie.zweig_fuer(k), (historie.ZWEIG, hist_train.ZWEIG_HIST, wt.ZWEIG_HIST, verlauf.BRANCH))
            self.assertFalse(vm.pfad(k, 0).startswith(verlauf.STUNDEN))
        self.assertEqual(historie.zweig_fuer(fremd.MARKT), "historie")              # unser Markt unverändert


class Holen(tma.Basis):
    def test_alle_sieben_in_einem_lauf(self):
        self.assertEqual(self.lauf(), "geholt")
        self.assertEqual([c[0] for c in self.net.calls], list(maerkte.FEST))
        self.assertEqual({p for p in self.files(maerkte.ZWEIG) if p != maerkte.META}, {f"{k}.txt" for k in maerkte.FEST})

    def test_sieben_feste_und_drei_gemeldete_alle_geholt(self):
        self.stand({"a": {"maerkte": list(FREMD3) + [NORMAL_H, fremd.MARKT]}})       # NORMAL_H gemeldet: nicht doppelt; unser Markt nie
        self.lauf()
        self.assertEqual([c[0] for c in self.net.calls], list(maerkte.FEST) + sorted(FREMD3))
        self.assertNotIn("nur die ersten", "\n".join(self.logs))

    def test_horde_eu_wird_nie_vergessen(self):
        self.clock[0] += maerkte.VERGESSEN + 3600
        self.lauf()
        meta = json.loads(self.files(maerkte.ZWEIG)[maerkte.META])
        self.assertTrue(set(maerkte.HORDE_EU) <= set(meta["maerkte"]))


class VerlaufUndZentral(tma.ImZentralLauf):
    def test_horde_eu_nur_im_eigenen_verlauf(self):
        r, info = self.run_zentral()
        self.assertEqual(r, "ok")
        self.assertEqual(self.urls, [fremd.MARKT] + list(maerkte.FEST))
        hv = self.files(verlauf.BRANCH)                                              # Gehirn, Training, Prüfsteine lesen nur "verlauf"
        self.assertFalse(any(k in p for p in hv for k in maerkte.HORDE_EU))
        stunden = [p for p in hv if p.startswith(verlauf.STUNDEN) and p.endswith(".csv.gz")]
        self.assertEqual(len(verlauf.lies_stunde(hv[stunden[0]])[1]), 4)             # unser Stand (4 Items) unverändert, nichts gemischt
        av = self.files(vm.ZWEIG)
        for k in maerkte.HORDE_EU:
            p = vm.pfad(k, tma.T0 - 600)
            self.assertIn(p, av)
            self.assertEqual(vm.lies(av[p], k)[0], tma.T0 - 600)
            with self.assertRaises(ValueError):
                vm.lies(av[p], fremd.MARKT)                                          # Datei eines EU-Horde-Markts nie als unser Markt lesbar


class Geschichte(ta.Allianz):
    def test_reihenfolge_horde_eu_nach_der_allianz(self):
        self.maerkte_zweig({m: ta.tab(m) for m in maerkte.FEST})
        self.index_fertig(fremd.MARKT)
        for m in ALLIANZ:
            self.assertEqual(self.waehle(), (m, []))
            self.index_fertig(m)
        for m in (NORMAL_H, RPPVP_H, RP_H):
            self.assertEqual(self.waehle(), (m, []))
            self.index_fertig(m)
        self.assertEqual(self.waehle(), (None, []))

    def test_horde_eu_geschichte_nie_im_training(self):
        self.maerkte_zweig({NORMAL_H: ta.tab(NORMAL_H)})
        vorher = self.gh.refs.get(historie.ZWEIG)
        self.lauf(NORMAL_H)
        self.assertTrue(self.net.calls)
        self.assertTrue(all(f"/v1/prices/{NORMAL_H}/" in c[2] for c in self.net.calls))
        self.assertEqual(self.gh.refs.get(historie.ZWEIG), vorher)                  # Zweig "historie" unverändert
        self.assertIn(f"historie-{NORMAL_H}", self.gh.refs)
        f, z = hist_train.lies_historie(self.api, log=self.logs.append)              # Training/feste Prüfmenge V1 (hist_fest über training.py)
        self.assertEqual((f, z["items"]), ([], 0))
        gesehen = []
        wt.lies_reihen(self.api, lambda iid, r: gesehen.append(iid), self.logs.append)   # Wächter-Training
        self.assertEqual(gesehen, [])


class Aufrufe(unittest.TestCase):
    """Belegt im Code: wer Geschichte oder Verlauf fürs Lernen liest, gibt nie einen anderen Zweig an (Standard "historie" bzw. "verlauf")."""

    def aufrufe(self, namen):
        out = []
        for datei in sorted(os.listdir(ZENTRAL)):
            if not datei.endswith(".py"):
                continue
            baum = ast.parse(open(os.path.join(ZENTRAL, datei), encoding="utf-8").read())
            for n in ast.walk(baum):
                if isinstance(n, ast.Call):
                    f = n.func
                    name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                    if name in namen:
                        out.append((datei, n))
        return out

    def test_lernen_liest_nur_unseren_markt(self):
        gefunden = self.aufrufe({"lies_historie", "lies_reihen"})
        self.assertTrue({d for d, _n in gefunden} >= {"training.py", "waechter_training.py"})
        for datei, n in gefunden:
            self.assertFalse(any(k.arg == "zweig" for k in n.keywords), datei)
            self.assertLessEqual(len(n.args), 3 if n.func and getattr(n.func, "attr", getattr(n.func, "id", "")) == "lies_reihen" else 2, datei)

    def test_gehirn_training_pruefstein_kennen_keine_fest_liste(self):
        for datei in ("gehirn.py", "training.py", "hist_fest.py", "hist_train.py", "pruefstein_ahl.py", "waechter_training.py", "verlauf.py"):
            text = open(os.path.join(ZENTRAL, datei), encoding="utf-8").read()
            self.assertNotIn("import maerkte", text, datei)                         # die Liste FEST ist dort nicht bekannt
            self.assertNotIn("HORDE_EU", text, datei)
            for k in maerkte.HORDE_EU:
                self.assertNotIn(k, text, datei)

    def test_feste_pruefmenge_ohne_weitere_maerkte(self):
        """hist_fest.lauf(…, allianz) misst F nur mit Fällen weiterer Märkte – der einzige Aufruf (training.py) gibt None (TRAIN-SPEICHER (2))."""
        gefunden = self.aufrufe({"lauf"})
        fest = [(d, n) for d, n in gefunden if isinstance(n.func, ast.Attribute) and getattr(n.func.value, "id", "") == "hist_fest"]
        self.assertEqual([d for d, _n in fest], ["training.py"])
        n = fest[0][1]
        weitere = n.args[3] if len(n.args) > 3 else next((k.value for k in n.keywords if k.arg == "allianz"), None)
        self.assertTrue(weitere is None or (isinstance(weitere, ast.Constant) and weitere.value is None))


if __name__ == "__main__":
    unittest.main()
