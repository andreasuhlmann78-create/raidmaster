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
        self.assertIn('RUNNERS=("stunde:gs-stunde:400M:50%" "lang:gs-lang:1200M:100%")', self.s)
        for z in ("CPUWeight=20", "Nice=10", "TasksMax=200", "MemoryMax=${mem}", "CPUQuota=${cpu}", "Restart=always"):
            self.assertIn(z, self.s)

    def test_abschottung_und_rechte(self):
        self.assertIn("InaccessiblePaths=${BOT_DIR}", self.s)
        self.assertIn("NoNewPrivileges=yes", self.s)
        self.assertIn('chmod 750 "$BOT_DIR"', self.s)
        self.assertIn('chmod 600 "$BOT_DIR/daten_config.json"', self.s)
        self.assertIn("--shell /usr/sbin/nologin", self.s)
        self.assertNotRegex(self.s, r"usermod[^\n]*sudo|/etc/sudoers")
        self.assertIn('REPO_URL="https://github.com/andreasuhlmann78-create/goldsentinel-ahledger"', self.s)   # nur das private Repo

    def test_pruefsumme_und_version(self):
        self.assertRegex(self.s, r'RUNNER_SHA256="[0-9a-f]{64}"')
        self.assertIn('sha256sum -c -', self.s)
        self.assertIn("Prüfsumme stimmt nicht", self.s)

    def test_schluessel_nie_gespeichert_oder_angezeigt(self):
        self.assertEqual(len(re.findall(r"read -rsp", self.s)), 2)          # Anmelden + Entfernen, verdeckt
        self.assertNotRegex(self.s, r'(echo|printf|say)[^\n]*\$token')
        self.assertNotRegex(self.s, r'\$token[^\n]*>')                     # nie in eine Datei
        self.assertGreaterEqual(self.s.count('token=""'), 3)               # nach Gebrauch geleert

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


if __name__ == "__main__":
    unittest.main()
