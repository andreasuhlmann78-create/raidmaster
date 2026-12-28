"""T-BOT-RUNNER1-FRISCHE (ab Bot 1.5.205): Frische-Alarm Stundenlauf Job-Repo – Nachbau ohne echten Aufruf.
> 2 Std. ohne erfolgreichen Lauf -> genau 1 Meldung je Ausfall, Entwarnung bei Erholung; 401/403/404 einmal melden und sperren bis anderer
Schlüssel; Netz/5xx/kein Lauf -> kein Alarm; Schlüssel frisch aus Datei, nie in Meldungen; Status-Datei für den Neustart-Knopf."""
import asyncio
import os
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

GEHEIM = "github_pat_FRISCHETEST0000000000000000"
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def run(c):
    return asyncio.run(c)


class Frische(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from bot_harness import load_bot
        load_bot()
        cls.m = sys.modules["frische_bot"]

    def setUp(self):
        m = self.m
        self.dir = tempfile.mkdtemp()
        self.saved = {k: getattr(m, k) for k in ("BASE", "_get", "_melden")}
        self.saved_save = m.state.save
        m.state.save = lambda: None
        self.saved_state = m.state.data.pop("frische_alarm", None)
        m.BASE, m._missing_told = self.dir, False
        self.calls, self.msgs, self.status, self.runs, self.headers = [], [], 200, [], {}

        async def get(url, token):
            self.calls.append((url, token))
            if isinstance(self.status, Exception):
                raise self.status
            return self.status, {"workflow_runs": self.runs}, self.headers

        async def melden(text):
            self.msgs.append(text)
        m._get, m._melden = get, melden

    def tearDown(self):
        m = self.m
        for k, v in self.saved.items():
            setattr(m, k, v)
        m.state.save = self.saved_save
        m.state.data.pop("frische_alarm", None)
        if self.saved_state is not None:
            m.state.data["frische_alarm"] = self.saved_state
        shutil.rmtree(self.dir, ignore_errors=True)

    def token(self, t=GEHEIM):
        with open(os.path.join(self.dir, "frische_token.txt"), "w", encoding="utf-8") as f:
            f.write(t + "\n")

    def last(self, hours):
        self.runs = [{"updated_at": (NOW - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")}]

    def test_ohne_schluessel_ruht(self):
        self.assertEqual(run(self.m.check(NOW)), "kein_token")
        self.assertEqual(self.calls, [])
        self.assertEqual(self.msgs, [])

    def test_T_BOT_RUNNER1_FRISCHE_alarm_einmal_und_entwarnung(self):
        self.token()
        self.last(1.5)
        self.assertEqual(run(self.m.check(NOW)), "ok")
        self.assertIn("goldsentinel-ahledger/actions/workflows/ahledger.yml/runs?status=success&per_page=1", self.calls[0][0])
        self.last(2.5)
        self.assertEqual(run(self.m.check(NOW)), "alarm")
        self.assertEqual(run(self.m.check(NOW)), "alarm_laeuft")          # nur 1 Meldung je Ausfall
        self.last(5)
        self.assertEqual(run(self.m.check(NOW)), "alarm_laeuft")
        self.assertEqual(len(self.msgs), 1)
        self.assertIn("vor 2.5 Std.", self.msgs[0])
        self.last(0.2)
        self.assertEqual(run(self.m.check(NOW)), "entwarnung")
        self.assertEqual(len(self.msgs), 2)
        self.assertIn("wieder ok", self.msgs[1])
        self.last(3)
        self.assertEqual(run(self.m.check(NOW)), "alarm")                 # neuer Ausfall -> neue Meldung
        self.assertEqual(len(self.msgs), 3)
        self.assertFalse(any(GEHEIM in x for x in self.msgs))

    def test_genau_grenze_kein_alarm(self):
        self.token()
        self.last(2.0)
        self.assertEqual(run(self.m.check(NOW)), "ok")

    def test_fehler_einmal_und_sperre_bis_anderer_schluessel(self):
        self.token()
        self.status = 403
        self.assertEqual(run(self.m.check(NOW)), "fehler_403")
        self.assertEqual(run(self.m.check(NOW)), "gesperrt")
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(len(self.msgs), 1)
        self.assertNotIn(GEHEIM, self.msgs[0])
        self.token("github_pat_ANDERER000000")
        self.status = 200
        self.last(0.5)
        self.assertEqual(run(self.m.check(NOW)), "ok")

    def test_netz_5xx_kein_lauf_kein_alarm(self):
        self.token()
        self.status = OSError("netz")
        self.assertEqual(run(self.m.check(NOW)), "netz")
        self.status = 502
        self.assertEqual(run(self.m.check(NOW)), "fehler_502")
        self.status, self.runs = 200, []
        self.assertEqual(run(self.m.check(NOW)), "kein_lauf")
        self.assertEqual(self.msgs, [])

    def test_ablauf_warnung_7_und_1_tag(self):
        self.token()
        self.last(0.5)
        self.headers = {"GitHub-Authentication-Token-Expiration": "2027-01-05 00:00:00 UTC"}
        self.assertEqual(run(self.m.check(NOW)), "ok")                     # 30 Tage vorher: nichts
        self.assertEqual(self.msgs, [])
        d7 = datetime(2026, 12, 29, 12, 0, tzinfo=timezone.utc)
        self.assertEqual(run(self.m.ablauf_check(self.headers, d7)), "gemeldet_7")
        self.assertEqual(run(self.m.ablauf_check(self.headers, d7)), "schon_gemeldet")
        d1 = datetime(2027, 1, 4, 6, 0, tzinfo=timezone.utc)
        self.assertEqual(run(self.m.ablauf_check(self.headers, d1)), "gemeldet_1")
        self.assertEqual(run(self.m.ablauf_check(self.headers, d1)), "schon_gemeldet")
        self.assertEqual(len(self.msgs), 2)
        self.assertIn("frische-alarm", self.msgs[0])
        self.assertIn("sicherung-lesen", self.msgs[0])
        self.assertNotIn(GEHEIM, "".join(self.msgs))
        neu = {"github-authentication-token-expiration": "2027-12-01 10:00:00 +0100"}      # neuer Schlüssel -> wieder ruhig
        self.assertEqual(run(self.m.ablauf_check(neu, d1)), "ok")
        self.assertEqual(run(self.m.ablauf_check({}, d1)), "keine_angabe")

    def _sich(self, text):
        p = os.path.join(self.dir, "sicherung.txt")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def test_T_BOT_RUNNER1_SICHERUNG_waechter(self):
        sc = self.m.sicherung_check
        self.assertEqual(run(sc(NOW, os.path.join(self.dir, "fehlt.txt"))), "keine_datei")
        ok = "zeit=20261206-0341\nok=3\nfehler=0\nraidmaster: ok 943 MB, 3 Stände\n"
        t = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        self.assertEqual(run(sc(t, self._sich(ok))), "ok")
        bad = "zeit=20261207-0341\nok=1\nfehler=2\nraidmaster: ok 943 MB, 3 Stände\ngoldsentinel-daten: holen fehlgeschlagen\n" \
              "goldsentinel-ahledger: holen fehlgeschlagen\n"
        t2 = datetime(2026, 12, 7, 8, 0, tzinfo=timezone.utc)
        self.assertEqual(run(sc(t2, self._sich(bad))), "meldung")
        self.assertEqual(run(sc(t2, self._sich(bad))), "schon_gemeldet")
        self.assertIn("2 Fehler: goldsentinel-daten: holen fehlgeschlagen; goldsentinel-ahledger", self.msgs[-1])
        self.assertNotIn("raidmaster: ok", self.msgs[-1])
        self.assertEqual(run(sc(t2, self._sich(ok.replace("20261206", "20261207")))), "entwarnung")
        self.assertEqual(run(sc(datetime(2026, 12, 8, 5, 0, tzinfo=timezone.utc), self._sich(ok.replace("20261206", "20261207")))), "ok")  # 25,3 Std.
        alt = datetime(2026, 12, 8, 6, 0, tzinfo=timezone.utc)                 # 26,3 Std. nach 07.12. 03:41 -> zu alt
        self.assertEqual(run(sc(alt, self._sich(ok.replace("20261206", "20261207")))), "meldung")
        self.assertIn("älter als 26 Std.", self.msgs[-1])
        self.assertEqual(run(sc(alt, self._sich("fehler=platte 3GB\n"))), "meldung")
        self.assertIn("Platte fast voll", self.msgs[-1])
        self.assertEqual(len(self.msgs), 4)

    def test_T_RUNNER_WAECHTER(self):
        m = self.m
        orig = (m._systemctl_show, m._cgroup)
        MB = 1024 * 1024
        units, cg = {}, {}
        m._systemctl_show = lambda u: dict(units.get(u, {"LoadState": "not-found"}))
        m._cgroup = lambda u, root=None: dict(cg.get(u, {}))
        m.state.data.pop("runner_waechter", None)
        try:
            self.assertEqual(run(m.runner_check()), "keine_runner")
            ok = {"LoadState": "loaded", "ActiveState": "active", "MemoryCurrent": str(390 * MB), "MemoryPeak": str(400 * MB),
                  "MemoryMax": str(400 * MB), "NRestarts": "0"}
            units = {"gs-runner-stunde.service": ok, "gs-runner-lang.service": dict(ok, MemoryMax=str(1200 * MB), MemoryPeak=str(1200 * MB)),
                     "raidmaster.service": dict(ok, MemoryMax="infinity", MemoryPeak="[not set]")}
            cg = {"gs-runner-stunde.service": {"anon": 60 * MB, "file": 125 * MB, "oom_kill": 0},
                  "gs-runner-lang.service": {"anon": 156 * MB, "oom_kill": 0}}
            with self.assertLogs(m.log, level="INFO") as cm:
                self.assertEqual(run(m.runner_check()), "ok")                    # Spitze = Grenze nur durch Zwischenspeicher -> kein Alarm
            self.assertIn("stunde active jetzt 390 MB (davon echt 60 MB) · Spitze 400 MB · Grenze 400 · oom_kill 0", cm.output[0])
            self.assertIn("raidmaster active jetzt 390 MB (davon echt ? MB) · Spitze ? MB · Grenze keine", cm.output[0])
            cg["gs-runner-stunde.service"] = {"anon": 365 * MB, "oom_kill": 0}       # echter Speicher ≥ 90 %
            self.assertEqual(run(m.runner_check()), "meldung")
            self.assertEqual(run(m.runner_check()), "schon_gemeldet")
            self.assertIn("Runner stunde: echter Speicher 365 MB von 400 MB", self.msgs[-1])
            cg["gs-runner-stunde.service"] = {"anon": 370 * MB, "oom_kill": 0}       # Zahl schwankt -> keine neue Meldung
            self.assertEqual(run(m.runner_check()), "schon_gemeldet")
            cg["gs-runner-stunde.service"] = {"anon": 60 * MB, "oom_kill": 0}
            cg["gs-runner-lang.service"] = {"anon": 156 * MB, "oom_kill": 2}          # neue Abbrüche
            self.assertEqual(run(m.runner_check()), "meldung")
            self.assertIn("Runner lang: 2 Abbruch/Abbrüche wegen Speichergrenze (oom_kill)", self.msgs[-1])
            self.assertEqual(run(m.runner_check()), "entwarnung")                   # Zähler unverändert -> wieder ok
            units["gs-runner-lang.service"] = dict(ok, ActiveState="failed")
            self.assertEqual(run(m.runner_check()), "meldung")
            self.assertIn("Runner lang ist failed", self.msgs[-1])
            units["gs-runner-lang.service"] = dict(ok, MemoryMax=str(1200 * MB))
            self.assertEqual(run(m.runner_check()), "entwarnung")
            self.assertEqual(run(m.runner_check()), "ok")
            self.assertEqual(len(self.msgs), 5)
            # RUNNER-ABBRUCH1: Dienst nach Speicher-Abbruch neu gestartet -> neue Steuergruppe, oom_kill wieder 0, aber NRestarts steigt
            units["gs-runner-stunde.service"] = dict(ok, NRestarts="2")
            cg["gs-runner-lang.service"] = {"anon": 156 * MB, "oom_kill": 0}          # Zähler zurückgesetzt -> allein kein Alarm
            self.assertEqual(run(m.runner_check()), "meldung")
            self.assertIn("Runner stunde: 2 Neustart(s) des Dienstes seit der letzten Prüfung", self.msgs[-1])
            self.assertNotIn("Runner lang", self.msgs[-1])
            self.assertEqual(run(m.runner_check()), "entwarnung")                   # keine weiteren Neustarts
            units["gs-runner-stunde.service"] = dict(ok, NRestarts="0")              # Server-Neustart setzt NRestarts zurück -> kein Alarm
            self.assertEqual(run(m.runner_check()), "ok")
            self.assertEqual(len(self.msgs), 7)
        finally:
            m._systemctl_show, m._cgroup = orig
            m.state.data.pop("runner_waechter", None)

    def test_cgroup_lesen(self):
        d = os.path.join(self.dir, "u.service")
        os.makedirs(d)
        with open(os.path.join(d, "memory.stat"), "w") as f:
            f.write("anon 62435328\nfile 130826240\nkernel 1\n")
        with open(os.path.join(d, "memory.events"), "w") as f:
            f.write("low 0\nhigh 0\nmax 9387\noom 0\noom_kill 3\n")
        self.assertEqual(self.m._cgroup("u.service", self.dir), {"anon": 62435328, "file": 130826240, "oom_kill": 3})
        self.assertEqual(self.m._cgroup("fehlt.service", self.dir), {})

    @staticmethod
    def _zip(files):
        import io as _io
        import zipfile as _zf
        b = _io.BytesIO()
        with _zf.ZipFile(b, "w") as z:
            for n, t in files.items():
                z.writestr(n, t)
        return b.getvalue()

    def test_parse_meldungen(self):
        blob = self._zip({
            "0_waechter.txt": "\ufeff2026-12-07T08:00:01.1234567Z Wächter historie.yml: nichts\n"
                              "2026-12-07T08:00:02.0000000Z MELDUNG: Kette Preisgeschichte steht seit 3 Std. – Grund x\n"
                              "2026-12-07T08:00:02.5Z MELDUNG: alle Märkte fertig\n",
            "waechter/3_Wächter laufen lassen.txt": "2026-12-07T08:00:02.0000000Z MELDUNG: Kette Preisgeschichte steht seit 3 Std. – Grund x\n"
                                                      "2026-12-07T08:00:03Z echo MELDUNG: nicht am Zeilenanfang\n"})
        self.assertEqual(self.m.parse_meldungen(blob), ["Kette Preisgeschichte steht seit 3 Std. – Grund x", "alle Märkte fertig"])
        self.assertEqual(self.m.parse_meldungen(b"kein zip"), [])

    def test_T_WAECHTER_MELDUNGEN(self):
        m = self.m
        self.token()
        orig = m._get_logs
        logs, got = {}, []

        async def get_logs(url, token):
            rid = int(url.split("/runs/")[1].split("/")[0])
            got.append(rid)
            return logs.get(rid, (200, self._zip({"a.txt": ""})))
        m._get_logs = get_logs
        m.state.data.pop("waechter_meldungen", None)
        t = lambda h: (NOW - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            self.runs = [{"id": 1, "updated_at": t(5)}, {"id": 2, "updated_at": t(1)}]
            logs[1] = (200, self._zip({"a.txt": "2026-12-07T01:00:00Z MELDUNG: alt\n"}))
            logs[2] = (200, self._zip({"a.txt": "2026-12-07T05:00:00Z MELDUNG: Markt EU-1 fertig\n"}))
            self.assertEqual(run(m.waechter_check(NOW)), "gepostet_1")          # erster Start: nur letzte 2 Std.
            self.assertEqual(got, [2])
            self.assertEqual(self.msgs, ["🛡️ Wächter (Job-Repo): Markt EU-1 fertig"])
            self.assertIn("workflows/hist_waechter.yml/runs?status=completed", self.calls[-1][0])
            self.assertEqual(run(m.waechter_check(NOW)), "keine_neuen")         # nichts doppelt
            self.runs.append({"id": 3, "updated_at": t(0.1)})
            logs[3] = (500, b"")
            self.assertEqual(run(m.waechter_check(NOW)), "keine_neuen")         # Protokoll-Fehler: nicht gemerkt
            self.assertNotIn(3, m.state.data["waechter_meldungen"]["gesehen"])
            logs[3] = (200, self._zip({"a.txt": "".join(f"2026-12-07T06:00:00Z MELDUNG: M{i}\n" for i in range(12))}))
            self.assertEqual(run(m.waechter_check(NOW)), "gepostet_12")
            self.assertEqual(len(self.msgs), 1 + 10 + 1)                       # höchstens 10 + Sammelzeile
            self.assertIn("und 2 weitere", self.msgs[-1])
            self.runs.append({"id": 4, "updated_at": t(0)})
            logs[4] = (410, b"")
            self.assertEqual(run(m.waechter_check(NOW)), "keine_neuen")         # abgelaufenes Protokoll: gemerkt, nicht wiederholt
            self.assertIn(4, m.state.data["waechter_meldungen"]["gesehen"])
            self.assertFalse(any(GEHEIM in x for x in self.msgs))
            self.status = 404
            self.assertEqual(run(m.waechter_check(NOW)), "fehler_404")
        finally:
            m._get_logs = orig
            m.state.data.pop("waechter_meldungen", None)

    def test_T_PLATTE_PREISDB_WAECHTER(self):
        m = self.m
        m.state.data.pop("server_waechter", None)
        try:
            G = 1024 ** 3
            self.assertEqual(run(m.platte_check(20 * G)), "ok")
            self.assertEqual(run(m.platte_check(int(7.5 * G))), "meldung")
            self.assertIn("nur noch 7.5 GB frei (Grenze 8 GB)", self.msgs[-1])
            self.assertEqual(run(m.platte_check(int(7.4 * G))), "schon_gemeldet")  # Zahl schwankt -> keine neue Meldung
            self.assertEqual(run(m.platte_check(9 * G)), "entwarnung")
            p = os.path.join(self.dir, "status.txt")
            self.assertEqual(run(m.preisdb_check(NOW, p)), "keine_datei")
            ok = "zeit=2026-12-06T11:30:00Z\ngroesse_mb=1900\nintegrity=ok\nzeilen_forever.pvp.horde.eu=123\n"
            with open(p, "w") as f:
                f.write(ok)
            self.assertEqual(run(m.preisdb_check(NOW, p)), "ok")
            with open(p, "w") as f:
                f.write(ok.replace("11:30", "08:30"))                                   # 3,5 Std. alt
            self.assertEqual(run(m.preisdb_check(NOW, p)), "meldung")
            self.assertIn("älter als 3 Std.", self.msgs[-1])
            self.assertEqual(run(m.preisdb_check(NOW, p)), "schon_gemeldet")
            with open(p, "w") as f:
                f.write(ok.replace("integrity=ok", "integrity=*** in database main ***").replace("1900", "7000"))
            self.assertEqual(run(m.preisdb_check(NOW, p)), "meldung")
            self.assertIn("Prüfung der DB: *** in database main ***", self.msgs[-1])
            self.assertIn("Grösse 6.8 GB", self.msgs[-1])
            with open(p, "w") as f:
                f.write(ok)
            self.assertEqual(run(m.preisdb_check(NOW, p)), "entwarnung")
            self.assertEqual(len(self.msgs), 5)
        finally:
            m.state.data.pop("server_waechter", None)

    def test_status_datei(self):
        d = os.path.join(self.dir, "status")
        self.assertFalse(self.m.write_status("1.5.205", NOW, d))            # Ordner fehlt -> nichts
        os.makedirs(d)
        self.assertTrue(self.m.write_status("1.5.205", NOW, d))
        with open(os.path.join(d, "status.txt"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "version=1.5.205\nbereit=2026-12-06T12:00:00Z\n")
        self.assertEqual(oct(os.stat(os.path.join(d, "status.txt")).st_mode & 0o777), "0o644")


if __name__ == "__main__":
    unittest.main()
