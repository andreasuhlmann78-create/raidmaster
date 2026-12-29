"""T-BOT-RUNNER1-SICHERUNG (06.12.2026): sicherung_einrichten.sh – erzeugtes Sicherungs-Skript in einer Sandbox (file://-Repos statt GitHub):
raidmaster unverschlüsselt 3 Stände, private Repos verschlüsselt 7 Stände, bundle verify, Wiederherstellen mit dem privaten Schlüssel,
Lese-Schlüssel nie auf der Befehlszeile, Passwort nie gespeichert. Braucht bash, git, age (sonst übersprungen)."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

SKRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "sicherung_einrichten.sh")
REPOS = ("raidmaster", "goldsentinel-daten", "goldsentinel-ahledger")


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True, **kw)


class Sicherung(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SKRIPT, encoding="utf-8") as f:
            cls.s = f.read()

    def test_statisch(self):
        self.assertIn('REPOS=("raidmaster:3:nein" "goldsentinel-daten:7:ja" "goldsentinel-ahledger:7:ja")', self.s)
        self.assertIn('age -p -a -o "$KDIR/privat.age"', self.s)               # privater Teil nur mit Passwort
        self.assertIn('shred -u "$SICH_TMP/id"', self.s)
        self.assertIn("mktemp -d /dev/shm/", self.s)                        # unverschlüsselt nur im Arbeitsspeicher
        self.assertIn("GIT_CONFIG_VALUE_0", self.s)                         # Schlüssel über die Umgebung
        self.assertNotRegex(self.s, r'git[^\n]*-c\s+"?http\.extraHeader')   # nie auf der Befehlszeile
        self.assertEqual(len(re.findall(r"read -rsp", self.s)), 2)          # Einrichten + --neuer-schluessel
        self.assertIn('mv "$SDIR/lese_token.alt" "$SDIR/lese_token"', self.s)   # misslingt der Test: alter Schlüssel zurück
        self.assertIn("grep -q '^fehler=0$'", self.s)
        self.assertNotRegex(self.s, r"passphrase|PASSWORT=")                # Passwort wird nie in eine Variable/Datei gelegt
        self.assertIn("InaccessiblePaths=/opt/raidmaster", self.s)
        self.assertIn("pack.threads=1 -c pack.windowMemory=256m gc --prune=now", self.s)    # SICHERUNG-GC1: Spiegel aufräumen, wenig Speicher
        self.assertLess(self.s.index("bundle verify"), self.s.index("windowMemory=256m gc --prune=now"))       # erst sichern, dann aufräumen
        if shutil.which("bash"):
            self.assertEqual(subprocess.run(["bash", "-n", SKRIPT]).returncode, 0)

    def test_T_BOT_RUNNER1_SICHERUNG_sandbox(self):
        for t in ("bash", "git", "age", "age-keygen"):
            if not shutil.which(t):
                self.skipTest(f"{t} fehlt")
        T = tempfile.mkdtemp()
        try:
            src, home, status, out = (os.path.join(T, x) for x in ("src", "home/sicherung", "status", "out"))
            for d in (src, os.path.join(home, "schluessel"), status, out):
                os.makedirs(d)
            env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
            for r in REPOS:
                sh(f"git init -q --bare -b main {r}.git && git clone -q {r}.git w-{r} && cd w-{r} && echo {r} > a && git add a "
                   f"&& git commit -qm x && git push -q origin HEAD:main", cwd=src, env=env)
            sh(f"age-keygen -o {T}/id && age-keygen -y {T}/id > {home}/schluessel/oeffentlich.txt")
            with open(os.path.join(home, "lese_token"), "w") as f:
                f.write("github_pat_SANDBOX\n")
            body = re.search(r"^write_job\(\) \{.*?^\}", self.s, re.S | re.M).group(0)
            body = body.replace("/usr/local/sbin/gs-sicherung", f"{out}/gs-sicherung").replace("/etc/systemd/system/", f"{out}/")
            dbdir = os.path.join(T, "preisdb")
            os.makedirs(dbdir)
            import sqlite3
            con = sqlite3.connect(os.path.join(dbdir, "preise.sqlite"))
            con.execute("PRAGMA journal_mode=WAL")
            con.execute("CREATE TABLE p (m TEXT, i INT, t INT, v INT, PRIMARY KEY (m, i, t)) WITHOUT ROWID")
            con.executemany("INSERT INTO p VALUES (?,?,?,?)", [("forever", i, 1, i * 7) for i in range(5000)])
            con.commit()                                                        # WAL offen lassen (wie im Betrieb)
            prog = (f'RUSER=x; SDIR={home}; KDIR={home}/schluessel; OWNER=o; MIN_FREE_GB=1; STATUS_DIR={status}; DB_DIR={dbdir}; DB_KEEP=7; GC_TIMEOUT=120\n'
                    f'REPOS=("raidmaster:3:nein" "goldsentinel-daten:7:ja" "goldsentinel-ahledger:7:ja")\n{body}\nwrite_job\n')
            subprocess.run(["bash"], input=prog, text=True, check=True)
            job = os.path.join(out, "gs-sicherung")
            text = open(job).read()
            self.assertIn('url="https://github.com/$OWNER/$name.git"', text)
            text = text.replace('url="https://github.com/$OWNER/$name.git"', f'url="file://{src}/$name.git"')
            text = text.replace("stamp=$(date -u +%Y%m%d-%H%M)", "stamp=${TEST_STAMP}")
            open(job, "w").write(text)
            for i in range(1, 10):
                sh(f"cd w-goldsentinel-daten && echo {i} >> a && git commit -qam {i} && git push -q origin HEAD:main", cwd=src, env=env)
                sh(f"bash {job}", env=dict(env, TEST_STAMP=f"20261201-00{i:02d}"))
            st = os.path.join(home, "staende")
            self.assertEqual(sorted(os.listdir(os.path.join(st, "raidmaster"))),
                             [f"raidmaster-20261201-00{i:02d}.bundle" for i in (7, 8, 9)])
            daten = sorted(os.listdir(os.path.join(st, "goldsentinel-daten")))
            self.assertEqual(daten, [f"goldsentinel-daten-20261201-00{i:02d}.bundle.age" for i in range(3, 10)])
            with open(os.path.join(st, "goldsentinel-daten", daten[-1]), "rb") as f:
                self.assertTrue(f.read(40).startswith(b"age-encryption.org/v1"))          # wirklich verschlüsselt
            sh(f"age -d -i {T}/id -o {T}/r.bundle {st}/goldsentinel-daten/{daten[-1]} && git clone -q -b main {T}/r.bundle {T}/wieder")
            self.assertEqual(open(f"{T}/wieder/a").read().split(), ["goldsentinel-daten"] + [str(i) for i in range(1, 10)])
            s = open(os.path.join(status, "sicherung.txt")).read()
            self.assertIn("ok=4\nfehler=0", s)                                   # 3 Repos + Preis-DB
            self.assertIn("preisdb: ok", s)
            dbst = sorted(os.listdir(os.path.join(st, "preisdb")))
            self.assertEqual(len(dbst), 7)
            sh(f"age -d -i {T}/id {st}/preisdb/{dbst[-1]} | gunzip > {T}/w.sqlite")
            w = sqlite3.connect(f"{T}/w.sqlite")
            self.assertEqual(w.execute("select count(*), sum(v) from p").fetchone(), (5000, 7 * sum(range(5000))))
            self.assertEqual(w.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            w.close()
            con.close()
            self.assertNotIn("SANDBOX", s)
            # SICHERUNG-GC1: nach 9 Läufen hat jeder Spiegel keine losen Objekte und genau 1 Pack (früher: 1 Pack je Nacht dazu)
            self.assertEqual(s.count("Spiegel aufgeräumt"), 3, s)
            for r in REPOS:
                co = dict(z.split(": ") for z in sh(f"git -C {home}/spiegel/{r}.git count-objects -v").stdout.splitlines())
                self.assertEqual((co["count"], co["packs"]), ("0", "1"), r)
            # Aufräumen scheitert -> Stand trotzdem gesichert, fehler=0, Hinweis in der Status-Zeile
            open(job, "w").write(text.replace("gc --prune=now --quiet", "gc --gibt-es-nicht"))
            sh(f"cd w-goldsentinel-daten && echo 10 >> a && git commit -qam 10 && git push -q origin HEAD:main", cwd=src, env=env)
            r = subprocess.run(["bash", job], env=dict(env, TEST_STAMP="20261201-0010"), capture_output=True, text=True)
            self.assertEqual(r.returncode, 0)
            s = open(os.path.join(status, "sicherung.txt")).read()
            self.assertIn("ok=4\nfehler=0", s)
            self.assertEqual(s.count("Spiegel aufräumen FEHLGESCHLAGEN"), 3, s)
            self.assertIn("goldsentinel-daten-20261201-0010.bundle.age", os.listdir(os.path.join(st, "goldsentinel-daten")))
        finally:
            shutil.rmtree(T, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
