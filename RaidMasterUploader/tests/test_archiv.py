"""ARCHIV-UPLOADER1 (Uploader 2.3.47): Sprung-Leser, Whitelist (auch verschachtelt), Doppelte/Zustandswechsel/Kappung, zwei Rechner, ohne Schlüssel,
eigener Faden (nie den Daten-Upload aufhalten), Einrichten. Testdaten erfunden; "Bob"/"Realm" stehen für Namen, die nie ins Archiv dürfen."""
from __future__ import annotations

import gzip
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import archiv  # noqa: E402
import daten  # noqa: E402
import svfilter  # noqa: E402
from test_daten import TOKEN, FakeGitHub, Resp  # noqa: E402

T = 1797840000                     # 2026-12-21 08:00 UTC
KONTO = "konto-1234abcd"


class GH(FakeGitHub):
    """Wie GitHub: Zweig setzen mit force=False nur, wenn der neue Stand den alten als Vorfahren hat (vorspulen); vor_patch = anderer Rechner."""

    vor_patch = None

    def _antwort(self, req, timeout=None, context=None):
        m = re.search(r"/git/refs/heads/([\w.-]+)$", req.full_url)
        if m and req.get_method() == "PATCH" and json.loads(req.data)["force"] is False:
            self.calls.append(("PATCH", req.full_url, {}))
            if self.vor_patch:
                f, self.vor_patch = self.vor_patch, None
                f()
            sha, alt = json.loads(req.data)["sha"], self.refs.get(m.group(1))
            vorfahren, offen = set(), [sha]
            while offen:
                c = offen.pop()
                if c not in vorfahren:
                    vorfahren.add(c)
                    offen += self.commits.get(c, {}).get("parents") or []
            if alt not in vorfahren:
                raise self.err422(req.full_url, "Update is not a fast forward")
            self.refs[m.group(1)] = sha
            return Resp({"object": {"sha": sha}})
        return super()._antwort(req, timeout, context)


def lua(v, tiefe=1) -> str:
    """Python -> Lua wie WoW es schreibt (["schluessel"] = …, Listen mit -- [n] Kommentaren)."""
    ein = "\t" * tiefe
    if isinstance(v, dict):
        return "{\n" + "".join(f'{ein}["{k}"] = {lua(w, tiefe + 1)},\n' for k, w in v.items()) + "\t" * (tiefe - 1) + "}"
    if isinstance(v, list):
        return "{\n" + "".join(f"{ein}{lua(w, tiefe + 1)}, -- [{i}]\n" for i, w in enumerate(v, 1)) + "\t" * (tiefe - 1) + "}"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    return repr(v)


def ahs(ledger=None, books=None, delog=None, vorne="") -> str:
    db = {"settings": {"text": 'Klammer } und { und "Zitat" -- kein Kommentar', "lang": "x" * 50},
          "ledger": {"entries": ledger or [], "max": 5000},
          "marketData": {"123": {"p": [1, 2, 3], "note": "]] [[ ]=]"}},
          "books": {"log": books or [], "v": 2},
          "deLog": delog or []}
    return (vorne + "-- Kommentar ganz vorn { {\nAHSentinelDB = " + lua(db) + "\nAHSentinelMerge = {\n\t[\"x\"] = \"}}}\",\n}\n")


LEDGER = [{"t": T, "kind": "buy", "itemID": 2589, "qty": 20, "amount": 400, "src": "sniper", "player": "Bob", "name": "Leinenstoff"},
          {"t": T + 5, "kind": "sale", "itemID": 4306, "qty": 5, "amount": 900, "src": "mail", "cut": 45, "mail": True,
           "inv": {"price": 69, "deposit": 296}, "player": "Bob-Realm"}]
BOOKS = [{"t": T + 10, "k": "sale", "a": 777, "id": 4306, "q": 5, "rev": 855, "st": "p", "ch": "Bob-Realm", "sk": "4306:5:0#1",
          "r": [[2771, 1, 89]], "why": "Bob-Realm", "foo": "Bob"}]
DELOG = [{"t": T + 20, "itemID": 10001, "b": 3, "loot": [[11137, 2], [11083, 1]]}]


class Basis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.gh = GH()
        self.orig = daten.urllib.request.urlopen
        daten.urllib.request.urlopen = self.gh
        self.api = daten.GitHubAPI(self.gh.repo, TOKEN)
        tree = self.api.make_tree({"LIESMICH.md": self.api.blob(b"Archiv\n")})
        self.gh.refs["main"] = self.api.commit("start", tree)
        self.logs: list[str] = []

    def tearDown(self):
        daten.urllib.request.urlopen = self.orig
        shutil.rmtree(self.tmp)

    def datei(self, text: str, name="AHSentinel.lua") -> str:
        p = os.path.join(self.tmp, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def archiv(self, text: str, konto=KONTO):
        return archiv.archivieren(self.api, [("forever", konto, self.datei(text))], self.logs.append)

    def files(self) -> dict[str, bytes]:
        return {p: gzip.decompress(self.gh.blobs[s]) if p.endswith(".gz") else self.gh.blobs[s]
                for p, s in self.gh.trees[self.gh.commits[self.gh.refs["main"]]["tree"]].items()}


class Lesen(unittest.TestCase):
    def test_sprung_gleich_volles_lesen(self):
        text = ahs(LEDGER, BOOKS, DELOG)
        voll = svfilter._Reader(text).chunk()["AHSentinelDB"]
        erwartet = {}
        for name, pfad in archiv.LISTEN.items():
            n = voll
            for t in pfad:
                n = svfilter._get(n, t)
            erwartet[name] = [dict(archiv._py(e)) for _k, e in n[3]]
        self.assertEqual(archiv.listen(text), erwartet)
        self.assertEqual(archiv.listen(text)["ledger"][0]["player"], "Bob")         # gelesen wird alles – die Whitelist entscheidet danach

    def test_unsicher_abbruch(self):
        with self.assertRaises(archiv.ArchivFehler):
            archiv.listen(ahs() + "\nAHSentinelDB = {}\n")                         # zweimal zugewiesen
        with self.assertRaises(archiv.ArchivFehler):
            archiv.listen(ahs().replace('["deLog"]', '["ledger"]'))                 # doppelter Schlüssel
        with self.assertRaises(archiv.ArchivFehler):
            archiv.listen("AHSentinelDB = {\n\t[\"ledger\"] = {\n")                 # Ende fehlt
        with self.assertRaises(archiv.ArchivFehler):
            archiv.listen(ahs(LEDGER).replace('"sniper"', 'sniper'))                # kein gültiger Lua-Wert in der Spanne

    def test_fehlende_liste(self):
        self.assertEqual(archiv.listen("AHSentinelDB = {\n\t[\"settings\"] = {},\n}\n"), {})


class Namen(Basis):
    def test_kein_name_im_archiv_auch_verschachtelt(self):
        led = LEDGER + [{"t": T + 7, "kind": "buy", "itemID": 1, "qty": 1, "amount": 1, "src": "Bob", "inv": {"Bob": 5},
                         "old": {"amount": "Bob"}, "neu": "kurz"}]
        dl = DELOG + [{"t": T + 21, "itemID": 2, "loot": [["Bob", 1]]}]
        e = self.archiv(ahs(led, BOOKS, dl))
        text = "\n".join(v.decode("ascii") for v in self.files().values())
        for wort in ("Bob", "Realm", "Leinenstoff", "bob"):
            self.assertNotIn(wort, text)
        self.assertEqual(e["verworfen"], 2 + 1 + 4 + 2 + 1)                         # player+name, player, src/inv/old/neu, why/foo, loot
        self.assertNotIn("kurz", text)                                               # unbekanntes Feld fällt weg, auch wenn es wie ein Kürzel aussieht
        ch = archiv.figur(KONTO, "Bob-Realm")
        books = self.files()[f"forever/{KONTO}/books/2026-12/2026-12-21.csv.gz"].decode().split("\n")
        self.assertEqual(books[0], f"{archiv.KOPF}|books|key;" + ";".join(archiv.FELDER["books"]) + "|1")
        zeile = dict(zip(books[0].split("|")[2].split(";"), books[1].split(";")))
        self.assertEqual((zeile["ch"], zeile["sk"], zeile["r"], zeile["why"]), (ch, "4306:5:0#1", "{{2771,1,89}}", ""))
        delog = self.files()[f"forever/{KONTO}/deLog/2026-12/2026-12-21.csv.gz"].decode().split("\n")
        zeile = dict(zip(delog[0].split("|")[2].split(";"), delog[1].split(";")))
        self.assertEqual(zeile["loot"], "{{11137,2},{11083,1}}")                    # Auflage 1: nur Zahlen (itemID, Menge)
        led_z = self.files()[f"forever/{KONTO}/ledger/2026-12/2026-12-21.csv.gz"].decode().split("\n")
        felder = led_z[0].split("|")[2].split(";")
        z2 = dict(zip(felder, next(z for z in led_z[1:] if z.startswith("sale|")).split(";")))
        self.assertEqual((z2["inv"], z2["mail"], z2["cut"]), ("{price=69,deposit=296}", "1", "45"))

    def test_tabellen_form(self):
        self.assertEqual(archiv.tabelle([(1, [(1, 11137), (2, 2)])]), "{{11137,2}}")
        self.assertEqual(archiv.tabelle([("amount", 880), ("qty", 88.0)]), "{amount=880,qty=88}")
        self.assertEqual(archiv.tabelle([(1, 1.5), (3, 2)]), "{1.5,[3]=2}")
        self.assertIsNone(archiv.tabelle([("Bob", 1)]))                               # Name als Schlüssel -> ganzes Feld weg
        self.assertIsNone(archiv.tabelle([(1, "x")]))                                 # Text als Wert -> weg
        self.assertIsNone(archiv.tabelle([(1, [(1, [(1, [(1, 1)])])])]))             # zu tief


class Doppelte(Basis):
    def test_zweimal_derselbe_upload_kein_commit(self):
        self.archiv(ahs(LEDGER, BOOKS, DELOG))
        kopf = self.gh.refs["main"]
        e = self.archiv(ahs(LEDGER, BOOKS, DELOG))
        self.assertEqual((self.gh.refs["main"], e["dateien_neu"]), (kopf, 0))

    def test_zustandswechsel_ersetzt_kappung_behaelt(self):
        self.archiv(ahs(LEDGER, BOOKS, DELOG))
        b2 = [dict(BOOKS[0], st="c", tm=T + 99)]                                       # selber Schlüssel k|a|t|id|q
        self.archiv(ahs([], b2, []))                                                   # Addon hat ledger/deLog gekappt
        f = self.files()
        books = f[f"forever/{KONTO}/books/2026-12/2026-12-21.csv.gz"].decode().split("\n")
        self.assertEqual(books[0].split("|")[3], "1")
        self.assertIn(";c;", books[1])
        self.assertEqual(len(f[f"forever/{KONTO}/ledger/2026-12/2026-12-21.csv.gz"].decode().strip().split("\n")), 3)   # bleibt
        c = self.gh.commits[self.gh.refs["main"]]
        self.assertTrue(c["parents"])                                                  # mit Vorgänger: Verlauf bleibt

    def test_gleiche_werte_gleiche_sekunde_beide(self):
        self.archiv(ahs([LEDGER[0], dict(LEDGER[0])]))
        led = self.files()[f"forever/{KONTO}/ledger/2026-12/2026-12-21.csv.gz"].decode().strip().split("\n")
        self.assertEqual([z.split(";")[0] for z in led[1:]], ["buy|1797840000|2589|20|400", "buy|1797840000|2589|20|400#1"])

    def test_kennung_n_wenn_vorhanden(self):
        self.archiv(ahs([dict(LEDGER[0], n=17)]))
        led = self.files()[f"forever/{KONTO}/ledger/2026-12/2026-12-21.csv.gz"].decode().strip().split("\n")
        self.assertEqual(led[1].split(";")[0], "n17")

    def test_tagesdateien_nach_utc(self):
        self.archiv(ahs([dict(LEDGER[0], t=T - 8 * 3600 - 1)]))                       # 20.12. 23:59:59 UTC
        self.assertIn(f"forever/{KONTO}/ledger/2026-12/2026-12-20.csv.gz", self.files())

    def test_alte_datei_andere_felder_nach_namen(self):
        p = f"forever/{KONTO}/ledger/2026-12/2026-12-21.csv.gz"
        alt = gzip.compress(f"{archiv.KOPF}|ledger|key;t;amount|1\nx;{T};5\n".encode(), mtime=0)
        tree = self.api.make_tree({p: self.api.blob(alt), "LIESMICH.md": self.api.blob(b"Archiv\n")})
        c = self.gh.commits
        self.gh.refs["main"] = self.api.commit("alt", tree)
        self.archiv(ahs([LEDGER[0]]))
        z = archiv.lies_datei(gzip.compress(self.files()[p], mtime=0), "ledger")
        self.assertEqual(z["x"], {"t": str(T), "amount": "5"})
        self.assertEqual(len(z), 2)
        self.assertTrue(c)


class ZweiRechner(Basis):
    def test_anderer_rechner_dazwischen_nichts_verloren(self):
        def anderer():
            a2 = daten.GitHubAPI(self.gh.repo, TOKEN)
            archiv.archivieren(a2, [("forever", KONTO, self.datei(ahs([LEDGER[1]]), "b.lua"))], lambda *_: None)
        self.gh.vor_patch = anderer
        e = self.archiv(ahs([LEDGER[0]]))
        led = self.files()[f"forever/{KONTO}/ledger/2026-12/2026-12-21.csv.gz"].decode().strip().split("\n")
        self.assertEqual(len(led), 3)                                                 # beide Einträge
        self.assertIn("Zweig hat sich bewegt – Versuch 2", "\n".join(self.logs))
        self.assertTrue(e["commit"])

    def test_immer_bewegt_nach_versuchen_fehler(self):
        n = [0]

        def immer():
            n[0] += 1
            tree = self.api.make_tree({"LIESMICH.md": self.api.blob(f"x{n[0]}".encode())})
            self.gh.refs["main"] = self.api.commit("x", tree)
            self.gh.vor_patch = immer
        self.gh.vor_patch = immer
        with self.assertRaises(daten.GitHubError):
            self.archiv(ahs([LEDGER[0]]))
        self.assertEqual(n[0], archiv.VERSUCHE)


class ImUploader(Basis):
    def konto_ordner(self, text):
        acc = os.path.join(self.tmp, "WTF", "Account", "MEINKONTO")
        os.makedirs(os.path.join(acc, "SavedVariables"), exist_ok=True)
        p = os.path.join(acc, "SavedVariables", "AHSentinel.lua")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        alt = time.time() - 60
        os.utime(p, (alt, alt))
        return acc

    def test_ohne_schluessel_still_ein_hinweis(self):
        a = archiv.Archiv(self.tmp, {"forever/x": self.konto_ordner(ahs(LEDGER))}, self.logs.append, faden=False)
        self.assertFalse(a.tick())
        self.assertFalse(a.tick())
        self.assertEqual(self.logs, ["Archiv: aus (freiwillig: Archiv-einrichten.bat)."])

    def test_lauf_einmal_je_stunde_und_nur_bei_aenderung(self):
        archiv.save_config(self.tmp, self.gh.repo, TOKEN)
        acc = self.konto_ordner(ahs(LEDGER))
        a = archiv.Archiv(self.tmp, {"forever/x": acc}, self.logs.append, faden=False)
        self.assertTrue(a.tick())
        self.assertEqual(a.ergebnis["dateien_neu"], 1)
        self.assertNotIn("MEINKONTO", json.dumps(self.files().keys().__repr__()))   # Konto nur als Kürzel
        self.assertFalse(a.tick())                                                    # unverändert
        self.konto_ordner(ahs(LEDGER + [dict(LEDGER[0], t=T + 1)]))
        self.assertFalse(a.tick())                                                    # geändert, aber < 1 Std.
        self.assertTrue(a.tick(time.time() + archiv.MIN_ABSTAND + 1))
        self.assertNotIn(TOKEN, "\n".join(self.logs))

    def test_nicht_privat_nichts_geschrieben(self):
        archiv.save_config(self.tmp, self.gh.repo, TOKEN)
        self.gh.private = False
        kopf = self.gh.refs["main"]
        a = archiv.Archiv(self.tmp, {"forever/x": self.konto_ordner(ahs(LEDGER))}, self.logs.append, faden=False)
        a.tick()
        self.assertEqual(self.gh.refs["main"], kopf)
        self.assertIn("nicht privat", self.logs[-1])

    def test_faden_haelt_den_takt_nie_auf(self):
        archiv.save_config(self.tmp, self.gh.repo, TOKEN)
        frei = threading.Event()

        class Langsam(daten.GitHubAPI):
            def repo_info(self):
                frei.wait(5)
                return super().repo_info()
        a = archiv.Archiv(self.tmp, {"forever/x": self.konto_ordner(ahs(LEDGER))}, self.logs.append, api_cls=Langsam)
        t0 = time.monotonic()
        self.assertTrue(a.tick())
        self.assertFalse(a.tick())                                                    # ein Lauf gleichzeitig
        self.assertLess(time.monotonic() - t0, 0.5)                                   # Haupttakt kehrt sofort zurück
        frei.set()
        a.thread.join(5)
        self.assertEqual(a.ergebnis["dateien_neu"], 1)

    def test_fehler_stoppt_nichts_meldung_hoechstens_stuendlich(self):
        archiv.save_config(self.tmp, self.gh.repo, TOKEN)
        self.gh.online = False
        acc = self.konto_ordner(ahs(LEDGER))
        a = archiv.Archiv(self.tmp, {"forever/x": acc}, self.logs.append, faden=False)
        now = time.time()
        a.tick(now)
        a.tick(now + 10)
        self.assertEqual(sum(1 for z in self.logs if z.startswith("Archiv: nicht geschrieben")), 1)

    def test_zeitlimit_rest_fuers_naechste_mal(self):
        uhr = [0.0]

        def u():
            uhr[0] += archiv.ZEITLIMIT
            return uhr[0]
        p1, p2 = self.datei(ahs(LEDGER), "1.lua"), self.datei(ahs(LEDGER), "2.lua")
        e = archiv.archivieren(self.api, [("forever", "konto-aaaaaaaa", p1), ("forever", "konto-bbbbbbbb", p2)], self.logs.append, uhr=u)
        self.assertEqual((e["konten"], e["rest"]), (0, 2))


class Einrichten(Basis):
    def frage(self, *antworten):
        it = iter(antworten)
        return lambda _p: next(it)

    def test_erst_pruefen_dann_speichern(self):
        self.gh.private = False
        ok = archiv.einrichten(self.tmp, ask=self.frage(self.gh.repo), ask_secret=self.frage(TOKEN), log=self.logs.append)
        self.assertFalse(ok)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, archiv.CONFIG)))
        self.gh.private = True
        self.assertTrue(archiv.einrichten(self.tmp, ask=self.frage(self.gh.repo), ask_secret=self.frage(TOKEN), log=self.logs.append))
        self.assertEqual(archiv.read_config(self.tmp)[0], {"repo": self.gh.repo, "token": TOKEN})
        self.assertNotIn(TOKEN, "\n".join(self.logs))

    def test_tauschen_enter_bricht_ab_alter_bleibt(self):
        archiv.save_config(self.tmp, self.gh.repo, TOKEN)
        self.assertFalse(archiv.einrichten(self.tmp, ask=self.frage(), ask_secret=self.frage(""), log=self.logs.append))
        self.assertEqual(archiv.read_config(self.tmp)[0]["token"], TOKEN)
        self.assertIn("Abgebrochen", self.logs[-1])

    def test_kaputte_datei_hinweis(self):
        with open(os.path.join(self.tmp, archiv.CONFIG), "w") as f:
            f.write("{kaputt")
        self.assertEqual(archiv.read_config(self.tmp), (None, f"{archiv.CONFIG} nicht lesbar (JSONDecodeError)"))


class Uploader(unittest.TestCase):
    def test_version_und_bat(self):
        import uploader
        self.assertGreaterEqual(tuple(map(int, uploader.VERSION.split("."))), (2, 3, 47))
        bat = open(os.path.join(HERE, "Archiv-einrichten.bat"), "rb").read()
        self.assertIn(b"--archiv-einrichten", bat)
        self.assertIn(b"\r\n", bat)

    def test_ohne_archiv_modul_laeuft_der_uploader(self):
        import uploader
        alt = uploader.archiv
        uploader.archiv = None
        try:
            logs = []
            orig, uploader.log = uploader.log, logs.append
            try:
                self.assertIsNone(uploader.make_archiv("x"))
            finally:
                uploader.log = orig
            self.assertIn("archiv.py fehlt", logs[0])
        finally:
            uploader.archiv = alt


if __name__ == "__main__":
    unittest.main()
