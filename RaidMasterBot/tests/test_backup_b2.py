"""T-B2-BACKUP (ab Bot 1.5.209): Code-Sicherungen ohne announce/ (gemessen 07.12.: 5 × 2,4 GB = 9,3 GB). Zurückspielen behält announce/,
stellt den Code wieder her; alte Sicherungen MIT announce/ (vor 1.5.209) werden weiter vollständig zurückgespielt; nur 5 Sicherungen."""
import os
import shutil
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import updater  # noqa: E402


def write(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


class B2(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp()
        write(os.path.join(self.base, "bot.py"), "alt")
        write(os.path.join(self.base, "announce", "x__a-1.A.zip"), "zip1")
        write(os.path.join(self.base, "announce", "x__a-1.md"), "md1")
        write(os.path.join(self.base, "config.json"), "{}")
        write(os.path.join(self.base, "data", "state.json"), "{}")

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def test_T_B2_BACKUP_ohne_announce_und_zurueckspielen(self):
        bk = updater.backup_current(self.base)
        self.assertTrue(os.path.isfile(os.path.join(bk, "bot.py")))
        self.assertFalse(os.path.exists(os.path.join(bk, "announce")))            # nicht mehr mitkopiert
        self.assertFalse(os.path.exists(os.path.join(bk, "config.json")))         # KEEP wie bisher
        write(os.path.join(self.base, "bot.py"), "neu")
        write(os.path.join(self.base, "neu.py"), "x")
        write(os.path.join(self.base, "announce", "x__a-2.A.zip"), "zip2")
        updater.restore(self.base, bk)
        self.assertEqual(read(os.path.join(self.base, "bot.py")), "alt")
        self.assertFalse(os.path.exists(os.path.join(self.base, "neu.py")))
        self.assertEqual(sorted(os.listdir(os.path.join(self.base, "announce"))), ["x__a-1.A.zip", "x__a-1.md", "x__a-2.A.zip"])
        self.assertEqual(read(os.path.join(self.base, "config.json")), "{}")

    def test_alte_sicherung_mit_announce_vollstaendig(self):
        old = os.path.join(self.base, "backup", "code-20261201-000000")
        write(os.path.join(old, "bot.py"), "uralt")
        write(os.path.join(old, "announce", "x__a-0.md"), "md0")
        updater.restore(self.base, old)
        self.assertEqual(read(os.path.join(self.base, "bot.py")), "uralt")
        self.assertEqual(os.listdir(os.path.join(self.base, "announce")), ["x__a-0.md"])   # wie früher: Stand der Sicherung

    def test_nur_fuenf_sicherungen(self):
        made = []
        for i in range(7):
            made.append(updater.backup_current(self.base))
            time.sleep(1.01)
        left = sorted(d for d in os.listdir(os.path.join(self.base, "backup")) if d.startswith("code-"))
        self.assertEqual(left, sorted(os.path.basename(m) for m in made[-5:]))


if __name__ == "__main__":
    unittest.main()
