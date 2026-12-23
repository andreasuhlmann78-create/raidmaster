"""FOREVER-VOLL1-ALT (zentral/voll_alt.py): unvollständige Blizzard-Stände verschieben (nie löschen), Probelauf ohne Schreiben. Gegenproben."""
from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verlauf  # noqa: E402
import verlauf_maerkte as vm  # noqa: E402
import voll_alt  # noqa: E402
import test_forever_maerkte as tfm  # noqa: E402

H = 3600
T0 = tfm.H0


def items(n):
    return {i: (30, 25, 5, None, None, None, None, None) for i in range(1000, 1000 + n)}


class Basis(tfm.Basis):
    def unser(self, zahlen, extra=None):
        d, st = {}, []
        for j, n in enumerate(zahlen):
            t = T0 + j * H + 120
            d[verlauf.pfad(t)] = verlauf.stunden_datei(t, items(n), "forever")
            st.append([t, "forever", t + 600, n])
        for t, von in (extra or []):
            st.append([t, von, t, 5])
        st.sort(key=lambda s: s[0])
        d[verlauf.INDEX] = json.dumps({"format": 1, "staende": st, "luecken": verlauf.luecken([s[0] for s in st])}).encode()
        self.zweig(verlauf.BRANCH, d)

    def markt(self, k, zahlen, mit=None):
        d = dict(mit or {})
        st, bt = [], {}
        for j, n in enumerate(zahlen):
            t = T0 + j * H + 120
            data = verlauf.stunden_datei(t, items(n), f"forever:{k}")
            d[vm.pfad(k, t)] = data
            st.append([t, n, len(data), "forever"])
            tag = "2026-12-22"
            bt[tag] = bt.get(tag, 0) + len(data)
        d[vm.index_pfad(k)] = json.dumps({"format": 1, "markt": k, "staende": st, "bytes_tag": bt,
                                          "luecken": verlauf.luecken([s[0] for s in st])}).encode()
        return d

    def files(self, zweig):
        h = self.api.head(zweig)
        return {e["path"]: e["sha"] for e in self.api.tree(h)} if h else {}

    def lauf(self, ja=False):
        return voll_alt.run(env={"AUSFUEHREN": "ja"} if ja else {}, log=self.out.append, api=self.api)


class Unser(Basis):
    def test_probelauf_schreibt_nichts(self):
        self.unser([100] * 7 + [19, 100])
        vor = self.files(verlauf.BRANCH)
        c = len(self.gh.commits)
        self.assertEqual(self.lauf(), "fertig")
        self.assertEqual((self.files(verlauf.BRANCH), len(self.gh.commits)), (vor, c))
        self.assertIn("gesamt 1 würden verschoben (Probelauf)", self.out[-1])

    def test_verschieben_byte_gleich_index_liste(self):
        self.unser([100] * 7 + [19, 100])
        t = T0 + 7 * H + 120
        vor = self.files(verlauf.BRANCH)
        self.assertEqual(self.lauf(True), "fertig")
        f = self.files(verlauf.BRANCH)
        ziel = "verlauf-unvollstaendig/" + verlauf.pfad(t)[len("verlauf/"):]
        self.assertNotIn(verlauf.pfad(t), f)
        self.assertEqual(f[ziel], vor[verlauf.pfad(t)])                             # derselbe Blob
        idx = json.loads(self.api.blob_text(f[verlauf.INDEX]))
        self.assertNotIn(t, [s[0] for s in idx["staende"]])
        self.assertEqual((len(idx["staende"]), idx["luecken_zahl"]), (8, 1))
        liste = json.loads(self.api.blob_text(f["verlauf-unvollstaendig/liste.json"]))
        self.assertEqual([(x["stand"], x["grund"], x["nach"]) for x in liste], [(t, "19 Items < 85 % von 100", ziel)])
        self.assertEqual(len(f), len(vor) + 1)                                      # nur liste.json dazu, nichts gelöscht
        self.assertIn("Stunde danach LEER (Lücke)", "\n".join(self.out))
        self.assertIn("verschoben 1, ausgefallene Stunden vorher 0, nachher 1", "\n".join(self.out))
        c = len(self.gh.commits)
        self.lauf(True)                                                            # zweiter Lauf: nichts mehr
        self.assertEqual(len(self.gh.commits), c)

    def test_stunde_mit_historie_gemeldet_und_nur_blizzard_geprueft(self):
        t = T0 + 7 * H + 120
        self.unser([100] * 7 + [19], extra=[(t + 600, verlauf.HISTORIE_VON), (T0 + 3 * H + 1800, "zentral")])
        self.lauf()
        self.assertIn("Stunde danach mit Stand (nachgetragen-historie)", "\n".join(self.out))
        self.assertIn("verschoben 1,", "\n".join(self.out))                         # kleine Zentral/Historie-Einträge zählen nie als Blizzard
        self.assertNotIn("Datei fehlt", "\n".join(self.out))

    def test_zu_wenig_vergleich_und_vollstaendig(self):
        self.unser([100] * 5 + [19, 85, 100])
        self.lauf()
        self.assertIn("gesamt 0", self.out[-1])

    def test_ziel_vorhanden_nichts_geaendert(self):
        self.unser([100] * 7 + [19])
        t = T0 + 7 * H + 120
        f = self.files(verlauf.BRANCH)
        d = {p: self.api.blob_text(s) for p, s in f.items()}
        d["verlauf-unvollstaendig/" + verlauf.pfad(t)[len("verlauf/"):]] = b"alt"
        self.zweig(verlauf.BRANCH, d)
        vor = self.files(verlauf.BRANCH)
        self.assertEqual(self.lauf(True), "fehler")
        self.assertEqual(self.files(verlauf.BRANCH), vor)


class Maerkte(Basis):
    def test_markt_verschoben_bytes_tag_und_andere_unberuehrt(self):
        d = self.markt(tfm.NH, [100] * 7 + [19])
        d.update(self.markt(tfm.RA, [100] * 8))
        self.zweig(vm.ZWEIG, d)
        vor = self.files(vm.ZWEIG)
        idx0 = json.loads(self.api.blob_text(vor[vm.index_pfad(tfm.NH)]))
        self.assertEqual(self.lauf(True), "fertig")
        f = self.files(vm.ZWEIG)
        t = T0 + 7 * H + 120
        ziel = f"{tfm.NH}/unvollstaendig/" + vm.pfad(tfm.NH, t)[len(f"{tfm.NH}/stunden/"):]
        self.assertEqual(f[ziel], vor[vm.pfad(tfm.NH, t)])
        self.assertNotIn(vm.pfad(tfm.NH, t), f)
        idx = json.loads(self.api.blob_text(f[vm.index_pfad(tfm.NH)]))
        weg = [s for s in idx0["staende"] if s[0] == t][0]
        self.assertEqual(idx["bytes_tag"]["2026-12-22"], idx0["bytes_tag"]["2026-12-22"] - weg[2])
        self.assertEqual(f[vm.index_pfad(tfm.RA)], vor[vm.index_pfad(tfm.RA)])     # anderer Markt unberührt
        self.assertTrue(f"{tfm.NH}/unvollstaendig/liste.json" in f)

    def test_ein_markt_fehler_haelt_andere_nicht_auf(self):
        d = self.markt(tfm.NH, [100] * 7 + [19])
        d.update(self.markt(tfm.RA, [100] * 7 + [19]))
        d[vm.index_pfad(tfm.NH)] = b"{kaputt"
        self.zweig(vm.ZWEIG, d)
        self.assertEqual(self.lauf(True), "fehler")
        f = self.files(vm.ZWEIG)
        self.assertNotIn(vm.pfad(tfm.RA, T0 + 7 * H + 120), f)                       # RA trotzdem verschoben
        self.assertIn(vm.pfad(tfm.NH, T0 + 7 * H + 120), f)

    def test_datei_fehlt_tag_verdichtet(self):
        d = self.markt(tfm.NH, [100] * 7 + [19])
        del d[vm.pfad(tfm.NH, T0 + 7 * H + 120)]
        self.zweig(vm.ZWEIG, d)
        self.lauf(True)
        self.assertIn("Datei fehlt (Tag verdichtet?), nicht angefasst", "\n".join(self.out))
        self.assertIn("gesamt 0 verschoben", self.out[-1])


if __name__ == "__main__":
    unittest.main()
