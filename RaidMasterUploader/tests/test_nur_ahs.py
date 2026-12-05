"""UP-NUR-AHS1 (Uploader 2.3.40): neue WoW-Spielversion (z. B. MoP Classic _classic_) neben den bekannten wird ohne Neustart gefunden –
auch wenn dort nur AHSentinel.lua liegt (keine RaidMaster.lua). Und find_roots braucht RaidMaster.lua nie."""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import sync  # noqa: E402


class NeueOrdner(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.wow = os.path.join(self.tmp, "World of Warcraft")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def konto(self, flavor, konto="KONTO1", datei="AHSentinel.lua", basis=None):
        d = os.path.join(basis or self.wow, flavor, "WTF", "Account", konto, "SavedVariables") if flavor else \
            os.path.join(basis, "WTF", "Account", konto, "SavedVariables")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, datei), "w") as f:
            f.write("x = 1\n")
        return os.path.dirname(d)

    def test_mop_neben_anniversary_nur_ahsentinel(self):
        self.konto("_anniversary_", datei="RaidMaster.lua")
        known = sync.find_roots([self.tmp])
        self.assertEqual(list(known), ["_anniversary_/KONTO1"])
        self.assertEqual(sync.new_roots(known), {})
        acc = self.konto("_classic_")                                   # MoP Classic neu installiert, nur AHSentinel gemessen
        neu = sync.new_roots(known)
        self.assertEqual(neu, {"_classic_/KONTO1": os.path.normpath(acc)})
        known.update(neu)
        self.assertEqual(sync.new_roots(known), {})                     # danach nichts mehr neu

    def test_zweites_konto_in_bekannter_version(self):
        self.konto("_retail_", datei="GuildSentinel.lua")
        known = sync.find_roots([self.tmp])
        self.konto("_retail_", konto="KONTO2")
        self.assertEqual(list(sync.new_roots(known)), ["_retail_/KONTO2"])

    def test_forever_ohne_spielversion_ordner(self):
        forever = os.path.join(self.tmp, "WoW Forever")
        self.konto(None, basis=forever, datei="RaidMaster.lua")
        known = sync.find_roots([self.tmp])
        self.assertEqual(list(known), ["WoW_Forever/KONTO1"])
        self.konto(None, basis=forever, konto="KONTO2")
        self.assertEqual(list(sync.new_roots(known)), ["WoW_Forever/KONTO2"])

    def test_find_roots_ohne_raidmaster(self):
        self.konto("_classic_era_", datei="AHSentinel.lua")
        self.assertEqual(list(sync.find_roots([self.tmp])), ["_classic_era_/KONTO1"])

    def test_ordner_ohne_savedvariables_zaehlt_nicht(self):
        self.konto("_anniversary_")
        known = sync.find_roots([self.tmp])
        os.makedirs(os.path.join(self.wow, "_ptr_", "WTF", "Account", "KONTO1"))   # noch nie eingeloggt -> kein SavedVariables
        self.assertEqual(sync.new_roots(known), {})


if __name__ == "__main__":
    unittest.main()
