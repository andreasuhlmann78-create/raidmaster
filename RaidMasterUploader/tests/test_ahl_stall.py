"""AHL-STALL1 (Supervisor 17.12.2026 04:30): AHledger liefert seit 14.12. ~18:30 UTC 11 statt 9 Felder je Zeile (10 Kaufpreis, 11 Marktpreis;
Doku: "nach Position lesen, weitere Felder ignorieren"). parse_table lehnte jede Zeile ab ("Zeile 2 ungültig") -> keine neue Tabelle, Gehirn-Parameter
abgelaufen.
(1) Grund des letzten Abrufs im Vermerk + Protokoll, (2) ≥ 9 Felder lesen, geteilt/abgelegt mit 9 Feldern (alte Uploader lesen genau 9),
(3) rot, wenn die Daten der Horde-Tabelle älter als 6 Std. sind, (4) Gehirn legt keine schon abgelaufene Datei ab (rot)."""
from __future__ import annotations

import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "zentral"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daten  # noqa: E402
import fremd  # noqa: E402
import gehirn  # noqa: E402
import maerkte  # noqa: E402
import zentral  # noqa: E402
import test_gehirn  # noqa: E402  (Hilfen; Klassen nicht importieren, sonst sammelt pytest deren Tests doppelt)
import test_maerkte  # noqa: E402
import test_zentral  # noqa: E402
from test_daten import TOKEN  # noqa: E402
from test_fremd_teil import AHledger, T0, table  # noqa: E402

ELF = "35:13999:11999:15:7853:2622:99:18025:86:12774:11999"     # Form wie AHledger seit 14.12. (Zahlen erfunden)


def elf(body: bytes, crlf=False) -> bytes:
    """Tabelle im neuen Format: jede Zeile + Kaufpreis + Marktpreis (abwechselnd leer, wie bei AHledger, wenn gleich dem Wert davor)."""
    z = body.decode().rstrip("\n").split("\n")
    rows = [r + (":19:18" if n % 2 else "::") for n, r in enumerate(z[1:])]
    nl = "\r\n" if crlf else "\n"
    return (nl.join([z[0]] + rows) + nl).encode()


def alt_parse(body: bytes) -> int:
    """Prüfregel der Uploader bis 2.3.45: genau 9 Felder je Zeile. Liefert die Zahl gelesener Zeilen oder wirft ValueError."""
    lines = body.decode("ascii").replace("\r\n", "\n").rstrip("\n").split("\n")
    for i, r in enumerate(lines[1:], 2):
        if len(r.split(":")) != 9:
            raise ValueError(f"Zeile {i} ungültig")
    return len(lines) - 1


class Format(unittest.TestCase):
    def test_elf_felder_gelesen_wie_neun(self):
        b9, b11 = table(T0), elf(table(T0))
        self.assertEqual(fremd.parse_table(b11, T0), fremd.parse_table(b9, T0))
        self.assertEqual(fremd.parse_table(f"AHL1|forever/pvp/horde/eu|{T0}|1\n{ELF}\n".encode(), T0)[1][35],
                         (13999, 11999, 15, 7853, 2622, 99, 18025, 86))

    def test_weiter_streng(self):
        for zeile in ("35:1:2:3:4:5:6:7", "35:1:2:3:4:5:6:7:8:x", "35:1:2:3:4:5:6:7:8:-1", "35:1:2:3:4:5:6:7:8:1.5"):
            with self.assertRaises(ValueError, msg=zeile):
                fremd.parse_table(f"AHL1|forever/pvp/horde/eu|{T0}|1\n{zeile}\n".encode(), T0)

    def test_neun_felder_fuer_alte_uploader(self):
        for crlf in (False, True):
            b = elf(table(T0, n=4), crlf)
            n = fremd.neun_felder(b)
            self.assertEqual(alt_parse(n), 4)
            with self.assertRaises(ValueError):
                alt_parse(b)                                                # Gegenprobe: so scheiterten die alten Uploader
            self.assertEqual(fremd.parse_table(n, T0), fremd.parse_table(b, T0))
            self.assertEqual(n.count(b"\r\n"), 5 if crlf else 0)           # Zeilenenden unverändert
        self.assertEqual(fremd.neun_felder(table(T0)), table(T0))           # altes Format bleibt Byte für Byte gleich


class ImZentral(unittest.TestCase):
    setUp, tearDown, kopf = test_zentral.Zentral.setUp, test_zentral.Zentral.tearDown, test_zentral.Zentral.kopf
    haupt, zeilen, kaputt = test_zentral.Zentral.haupt, test_zentral.Zentral.zeilen, test_zentral.Zentral.kaputt

    def neues_format(self):
        self.net.__class__ = type("Elf", (AHledger,), {"__call__": lambda s, u, h: (lambda r: (r[0], r[1], elf(r[2]) if r[2] else r[2]))(
            AHledger.__call__(s, u, h))})

    def tabelle_geteilt(self) -> bytes:
        _c, files = self.kopf()
        return self.gh.blobs[files[fremd.SHARE_TABLE]]

    def test_neues_format_wird_geteilt_mit_neun_feldern(self):
        self.neues_format()
        self.assertEqual(self.haupt(), 0)
        self.assertIn("Ergebnis ok", self.out[0])
        geteilt = self.tabelle_geteilt()
        self.assertEqual(geteilt, table(int(self.clock[0]) - 60))           # genau wie früher -> alte Uploader lesen sie
        self.assertEqual(alt_parse(geteilt), 3)

    def test_gegenprobe_alte_regel_haette_verworfen(self):
        alt = fremd.parse_table
        fremd.parse_table = lambda body, now, kopf_markt=fremd.KOPF_MARKT: (
            alt(body, now, kopf_markt) if alt_parse(body) else None)
        try:
            self.neues_format()
            self.haupt()
            self.assertIn("Ergebnis verworfen", self.out[0])
        finally:
            fremd.parse_table = alt

    def test_grund_des_letzten_abrufs_im_vermerk_und_protokoll(self):
        self.haupt()
        self.clock[0] += 3600
        self.kaputt()
        self.haupt()
        meta, _ = fremd.Shared(daten.GitHubAPI(self.gh.repo, TOKEN), "x").read()
        self.assertEqual((meta["abruf_ergebnis"], meta["abruf_von"]), ("Tabelle verworfen (Kopfzeile ungültig)", fremd.ZENTRAL))
        self.clock[0] += 1800                                               # innerhalb der Stunde: wartet, sagt warum
        self.haupt()
        self.assertIn("Ergebnis wartet", self.out[0])
        self.assertTrue(any(re.search(r"letzter Abruf \d\d\.\d\d\. \d\d:\d\d UTC – Tabelle verworfen \(Kopfzeile ungültig\); Tabelle 1\.5 Std\. alt", z)
                            for z in self.out), self.out)
        self.assertNotIn("kaputt", "\n".join(self.out))

    def test_daten_alt_trotz_304_rot(self):
        self.haupt()                                                        # Stand T0 - 60
        stand = int(self.clock[0]) - 60
        self.net.__class__ = type("Alt", (AHledger,), {"__call__": lambda s, u, h: (s.calls.append((s.clock[0], h)) or
                                                                                   (304, {}, b"") if h.get("If-None-Match") else
                                                                                   (200, {"ETag": '"e1"'}, table(stand)))})
        codes = []
        for _ in range(6):
            self.clock[0] += 3600
            codes.append(self.haupt())
            self.assertIn("Ergebnis 304", self.out[0])
        self.assertEqual(codes, [0, 0, 0, 0, 0, 1])                          # 6 Std. + 60 s > 6 Std.
        self.assertIn("::error::Horde-Tabelle: Daten von AHledger 6.0 Std. alt (Grenze 6 Std.)", self.out)

    def test_gehirn_abgelaufen_rot(self):
        self.assertEqual(zentral.ausgang("ok", {"gehirn": "abgelaufen"})[0], 1)
        self.assertEqual(zentral.ausgang("ok", {"gehirn": "nichts"})[0], 0)


class ImGehirn(unittest.TestCase):
    setUp, tearDown, lage, zweig, lauf = (test_gehirn.ImJob.setUp, test_gehirn.ImJob.tearDown, test_gehirn.ImJob.lage, test_gehirn.ImJob.zweig,
                                          test_gehirn.ImJob.lauf)

    def test_keine_abgelaufene_datei(self):
        t = T0 - T0 % 3600
        self.lage({8: [(t - 3600, 500)]}, {7: (1, 1000, 9, 1500, 1500, 10)}, t)
        vorher = self.gh.refs.get("verlauf")
        self.assertEqual(self.lauf(t + gehirn.GUELTIG), "abgelaufen")       # genau abgelaufen -> nichts ablegen
        self.assertEqual(self.gh.refs.get("verlauf"), vorher)
        self.assertTrue(any("Parameter wären schon abgelaufen" in z for z in self.out))

    def test_gegenprobe_noch_gueltig_wird_gerechnet(self):
        t = T0 - T0 % 3600
        self.lage({8: [(t - 3600, 500)]}, {7: (1, 1000, 9, 1500, 1500, 10)}, t)
        self.assertEqual(self.lauf(t + gehirn.GUELTIG - 1), "gerechnet")
        self.assertIn(f"gueltig_bis = {t + gehirn.GUELTIG}", self.zweig()[gehirn.PARAM].decode())


class InMaerkten(unittest.TestCase):
    setUp, tearDown, lauf, zweig = test_maerkte.ImJob.setUp, test_maerkte.ImJob.tearDown, test_maerkte.ImJob.lauf, test_maerkte.ImJob.zweig
    stand = test_maerkte.ImJob.stand

    def test_allianz_neues_format_abgelegt_mit_neun_feldern(self):
        rp = test_maerkte.RP
        b = test_maerkte.tabelle(rp, int(self.clock[0]) - 60, n=5)
        self.net.antwort[rp] = (200, {"ETag": '"neu"'}, elf(b))
        self.assertEqual(self.lauf(), "geholt")
        meta, tab = self.zweig()
        self.assertEqual(tab[f"{rp}.txt"], b)
        self.assertEqual((meta["maerkte"][rp]["status"], meta["maerkte"][rp]["items"], meta["maerkte"][rp]["bytes"]), ("ok", 5, len(b)))


if __name__ == "__main__":
    unittest.main()
