"""T-BOT-RUNNER1 (06.12.2026): runner_einrichten.sh – Syntax, angenommene Grenzen, Prüfsumme, Schlüssel nie gespeichert/angezeigt,
Abschottung vom Bot, Prüfmodus ändert nichts. Start: python3 -I -m unittest discover -s RaidMasterBot/tests"""
import os
import re
import shutil
import subprocess
import unittest

SKRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "runner_einrichten.sh")


class Runner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SKRIPT, encoding="utf-8") as f:
            cls.s = f.read()

    def test_syntax(self):
        if not shutil.which("bash"):
            self.skipTest("bash fehlt")
        self.assertEqual(subprocess.run(["bash", "-n", SKRIPT]).returncode, 0)

    def test_T_BOT_RUNNER1_grenzen_wie_angenommen(self):
        self.assertIn('RUNNERS=("stunde:gs-stunde:400M:50%:no" "lang:gs-lang:1200M:100%:yes")', self.s)
        for z in ("CPUWeight=20", "Nice=10", "TasksMax=200", "MemoryMax=${mem}", "CPUQuota=${cpu}", "Restart=always", "OOMPolicy=continue"):
            self.assertIn(z, self.s)

    def test_abschottung_und_rechte(self):
        self.assertIn("InaccessiblePaths=${BOT_DIR}", self.s)
        self.assertIn("NoNewPrivileges=${nnp}", self.s)
        self.assertIn('chmod 750 "$BOT_DIR"', self.s)
        self.assertIn('chmod 600 "$BOT_DIR/daten_config.json"', self.s)
        self.assertIn("--shell /usr/sbin/nologin", self.s)
        self.assertNotRegex(self.s, r"usermod[^\n]*sudo|/etc/sudoers[^.]")                # keine Gruppe sudo, sudoers nur über .d
        self.assertIn('REPO_URL="https://github.com/andreasuhlmann78-create/goldsentinel-ahledger"', self.s)   # nur das private Repo

    def test_pruefsumme_und_version(self):
        self.assertRegex(self.s, r'RUNNER_SHA256="[0-9a-f]{64}"')
        self.assertIn('sha256sum -c -', self.s)
        self.assertIn("Prüfsumme stimmt nicht", self.s)

    def test_schluessel_nie_gespeichert_oder_angezeigt(self):
        self.assertEqual(len(re.findall(r"read -rsp", self.s)), 3)          # Anmelden, Entfernen, Frische – verdeckt
        self.assertNotRegex(self.s, r'(echo|say)[^\n]*\$token')
        writes = re.findall(r'[^\n]*\$token[^\n]*>[^\n]*', self.s)
        self.assertEqual(writes, ['    ( umask 077; printf \'%s\\n\' "$token" > "$BOT_DIR/frische_token.txt" )'])   # einzige Datei
        self.assertIn('chmod 600 "$BOT_DIR/frische_token.txt"', self.s)
        self.assertGreaterEqual(self.s.count('token=""'), 4)               # nach Gebrauch geleert

    def test_neustart_regel_genau_ein_befehl(self):
        self.assertIn('NEUSTART_REGEL="${RUSER} ALL=(root) NOPASSWD: /usr/bin/systemctl restart ${BOT_UNIT}"', self.s)
        self.assertIn('BOT_UNIT="raidmaster.service"', self.s)
        self.assertIn('visudo -cf "${SUDOERS}.neu"', self.s)
        self.assertIn('chmod 440 "${SUDOERS}.neu"', self.s)
        self.assertEqual(self.s.count("NOPASSWD"), 1)
        self.assertNotRegex(self.s, r"NOPASSWD:\s*ALL")

    def test_entfernen_braucht_bestaetigung(self):
        self.assertIn('[ "$ok" = "ENTFERNEN" ] || fail', self.s)

    def test_hilfe_und_unbekannte_option(self):
        if not shutil.which("bash"):
            self.skipTest("bash fehlt")
        h = subprocess.run(["bash", SKRIPT, "--hilfe"], capture_output=True, text=True)
        self.assertEqual(h.returncode, 0)
        self.assertIn("--pruefen", h.stdout)
        u = subprocess.run(["bash", SKRIPT, "--xyz"], capture_output=True, text=True)
        self.assertEqual(u.returncode, 1)
        self.assertIn("ABBRUCH", u.stderr)


class NeustartWorkflow(unittest.TestCase):
    def test_T_BOT_RUNNER1_NEUSTART_vorlage(self):
        p = os.path.join(os.path.dirname(SKRIPT), "jobrepo", "bot-neustart.yml")
        with open(p, encoding="utf-8") as f:
            text = f.read()
        try:
            import yaml
        except ImportError:
            self.skipTest("pyyaml fehlt")
        y = yaml.safe_load(text)
        self.assertEqual(list(y[True].keys()), ["workflow_dispatch"])           # nur von Hand ("on" liest yaml als True)
        self.assertEqual(y["permissions"], {})
        job = y["jobs"]["neustart"]
        self.assertEqual(job["runs-on"], ["self-hosted", "gs-stunde"])
        run = job["steps"][0]["run"]
        self.assertIn("sudo -n /usr/bin/systemctl restart raidmaster.service", run)   # genau der erlaubte Befehl
        self.assertEqual(run.count("sudo "), 1)
        self.assertIn("/var/lib/raidmaster-status/status.txt", run)
        if shutil.which("bash"):
            self.assertEqual(subprocess.run(["bash", "-n"], input=run, text=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
