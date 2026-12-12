"""VOLLSCAN-ZU1 (Supervisor 12.12.2026 08:08): Teil-Scans (AH während des Einlesens geschlossen) gelten nicht als Markt.
Erkennung über fullScan.m1d "gelesen;gültig;…" (gelesen − gültig > 1 % von gelesen), Zuordnung zur Scan-Zeit über scanLog (entries = gültig).
Gehirn: history-Einträge dieser Scan-Zeit fallen weg. Eigene Scans (eigen.py): kein Vergleich gegen AHledger, Zeile mit Grund."""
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
import eigen  # noqa: E402
import fremd  # noqa: E402
import gehirn  # noqa: E402
import verlauf  # noqa: E402
import test_eigen  # noqa: E402  (Hilfen; Klassen nicht importieren, sonst sammelt pytest deren Tests doppelt)
from test_eigen import tab  # noqa: E402
from test_fremd import sv_text  # noqa: E402
from test_fremd_teil import T0  # noqa: E402
from test_gehirn import H, sv, tabelle  # noqa: E402
import test_gehirn  # noqa: E402


def marke(m1d: list[str], log: list[tuple[int, int]], crlf=True) -> bytes:
    """fullScan.m1d und scanLog wie in AHSentinel.lua (0.65.652): m1d-Zeilen "gelesen;gültig;…", scanLog-Einträge (t, entries) mit replicate."""
    z = ['["fullScan"] = {', '["m1d"] = {'] + [f'"{x}",' for x in m1d] + ["},", '["lastGood"] = 1,', "},", '["scanLog"] = {']
    for t, n in log:
        z += ["{", '["items"] = 7061,', '["replicate"] = true,', '["k"] = "forever",', '["duration"] = 38.1,', f'["t"] = {t},', f'["entries"] = {n},', "},"]
    z += ["},"]
    return ("\r\n" if crlf else "\n").join(z).encode() + (b"\r\n" if crlf else b"\n")


def mit_marke(text: bytes, m: bytes) -> bytes:
    """Marke vor den data-Block setzen (wie im Spiel: andere Schlüssel derselben Tabelle)."""
    assert b'["data"] = {' in text
    return text.replace(b'["data"] = {', m + b'["data"] = {', 1)


class Erkennung(unittest.TestCase):
    def test_echter_fall_12_12(self):
        m = marke(["267908;267900;2468;1.4;2186;7248;22346;0", "253846;193717;1847;2.0;1649;7061;17293;0"],
                  [(1797057181, 267900), (1797059092, 193717)])
        self.assertEqual(eigen.teilscans(m), ({1797059092}, 0))

    def test_grenze_genau_1_prozent(self):
        # 10000 gelesen: 100 ungültig = genau 1 % -> vollständig; 101 -> Teil-Scan
        m = marke(["10000;9900;1;1;1;1;1;0", "10000;9899;1;1;1;1;1;0"], [(100, 9900), (200, 9899)])
        self.assertEqual(eigen.teilscans(m), ({200}, 0))

    def test_nicht_zuordenbar_bleibt_drin(self):
        m = marke(["10000;5000;1;1;1;1;1;0", "8000;4000;1;1;1;1;1;0"], [(100, 5000), (150, 5000)])   # 5000 zweimal, 4000 fehlt
        self.assertEqual(eigen.teilscans(m), (set(), 2))

    def test_ohne_marke_und_lf(self):
        self.assertEqual(eigen.teilscans(sv({1: [(T0, 100)]})), (set(), 0))
        m = marke(["10000;5000;1;1;1;1;1;0"], [(100, 5000)], crlf=False)
        self.assertEqual(eigen.teilscans(m), ({100}, 0))

    def test_klammern_in_texten_stoeren_nicht(self):
        m = marke(["10000;5000;1;1;1;1;1;0"], [(50, 1), (100, 5000)]).replace(b'["k"] = "forever"', b'["k"] = "for}}ever"', 1)
        self.assertEqual(eigen.teilscans(m), ({100}, 0))                      # "}}" im Text beendet den scanLog-Block nicht

    def test_nur_vollscans_mit_replicate(self):
        m = marke(["10000;5000;1;1;1;1;1;0"], [(50, 5000), (100, 5000)]).replace(b'["replicate"] = true', b'["replicate"] = false', 1)
        self.assertEqual(eigen.teilscans(m), ({100}, 0))                      # Seiten-Scan (ohne replicate) mit gleicher Zahl zählt nicht

    def test_lies_history_ohne(self):
        data = sv({1: [(T0, 100), (T0 + H, 300)], 2: [(T0 + H, 50)]})
        self.assertEqual(gehirn.lies_history(data, {T0 + H}), {1: [(T0, 100, 5)]})
        self.assertEqual(gehirn.lies_history(data), {1: [(T0, 100, 5), (T0 + H, 300, 5)], 2: [(T0 + H, 50, 5)]})


class ImGehirn(unittest.TestCase):
    """Wie test_gehirn.test_param_im_betrieb_mit_3b: Item 8 hat einen eigenen Wert (500, 1 Std. alt) -> 1511 "m".
    Stammt dieser Wert aus einem Teil-Scan, fällt er weg -> Item 8 wie ohne eigene Werte: 1900 "a".
    Hilfen aus test_gehirn.ImJob übernommen (nicht geerbt, sonst laufen deren Tests doppelt)."""
    setUp, tearDown, lage, zweig, lauf = test_gehirn.ImJob.setUp, test_gehirn.ImJob.tearDown, test_gehirn.ImJob.lage, test_gehirn.ImJob.zweig, test_gehirn.ImJob.lauf

    def lage_marke(self, hist, rows, stand, m: bytes):
        self.lage(hist, rows, stand)
        blob = gzip.compress(mit_marke(sv(hist), m))
        self.gh.refs["main"] = self.api.commit("Daten", self.api.make_tree({"aktuell/R/forever/K/AHSentinel.lua.gz": self.api.blob(blob)}))

    def rechnen(self, m: bytes):
        t = T0 - T0 % H
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: t + H)
        _s, items = fremd.parse_table(tabelle({7: (1, 3000, 9, 1500, 1500, 10), 8: (1, 3000, 1, 1500, 1500, 50)}, t - 2 * H), t)
        vl.ablegen(t - 2 * H, items, "zentral")
        self.lage_marke({8: [(t - H, 500)]}, {7: (1, 1000, 9, 1500, 1500, 10), 8: (1, 1000, 1, 1500, 1500, 50)}, t,
                        m.replace(b"TZEIT", str(t - H).encode()))
        self.assertEqual(self.lauf(t + 60), "gerechnet")
        z = self.zweig()
        return z[gehirn.PARAM].decode(), json.loads(z[gehirn.META]) if gehirn.META in z else {}

    def test_teilscan_faellt_weg(self):
        text, meta = self.rechnen(marke(["10000;7000;1;1;1;1;1;0"], [(0, 7000)]).replace(b'["t"] = 0', b'["t"] = TZEIT'))
        self.assertIn('[8] = { 1900, 0.00, 0, "a" }', text)
        self.assertIn("Gehirn: VOLLSCAN-ZU1 – 1 Teil-Scan(s) ausgelassen.", self.out)
        self.assertEqual((meta.get("teilscans"), meta.get("teilscans_offen")), (1, 0))

    def test_gegenprobe_vollstaendiger_scan_bleibt(self):
        text, meta = self.rechnen(marke(["10000;9950;1;1;1;1;1;0"], [(0, 9950)]).replace(b'["t"] = 0', b'["t"] = TZEIT'))
        self.assertIn('[8] = { 1511, 0.28, 1, "m" }', text)
        self.assertFalse(any("VOLLSCAN-ZU1" in x for x in self.out))
        self.assertEqual(meta.get("teilscans"), 0)


class InEigen(unittest.TestCase):
    setUp, tearDown, main, doc = test_eigen.ImJob.setUp, test_eigen.ImJob.tearDown, test_eigen.ImJob.main, test_eigen.ImJob.doc

    def test_teilscan_nicht_verglichen(self):
        vl = verlauf.Verlauf(self.api, log=self.out.append, clock=lambda: T0 + 86400)
        vl.ablegen(T0, tab({1: (100, 100, 5, 100, 10)}), "zentral")
        teil = sv_text({1: 110}, {1: 5}, T0 + 300).encode() + b"\n" + (marke(["10000;5000;1;1;1;1;1;0"], [(T0 + 300, 5000)]))
        voll = sv_text({1: 120}, {1: 5}, T0 + 600).encode() + b"\n" + (marke(["10000;9990;1;1;1;1;1;0"], [(T0 + 600, 9990)]))
        self.main({"aktuell/A/forever/k1/AHSentinel.lua.gz": teil, "aktuell/B/forever/k2/AHSentinel.lua.gz": voll})
        self.assertEqual(eigen.Eigen(self.api, log=self.out.append).lauf(), "gerechnet")
        z = {x["scan"]: x for x in self.doc()["zeilen"]}
        self.assertEqual((z[T0 + 300]["stand"], z[T0 + 300]["grund"]), (None, "Teil-Scan (VOLLSCAN-ZU1)"))
        self.assertEqual(z[T0 + 600]["alle"]["median_verh"], 1.2)                 # Gegenprobe: vollständiger Scan wird verglichen


if __name__ == "__main__":
    unittest.main()
