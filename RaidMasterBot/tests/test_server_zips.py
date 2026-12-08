"""T-SERVER-ZIPS (08.12.2026): Aufräum-Liste alte ZIPs auf dem Server – Trockenlauf löscht nichts; nur ZIPs, die nicht mehr im Repo liegen;
.md/Uploader/neueste Version bleiben; ohne Repo-Liste Abbruch."""
import io
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import server_zips_aufraeumen as sz  # noqa: E402


def tree(ann, dl):
    return {"tree": [{"type": "blob", "path": "announce/" + n} for n in ann] + [{"type": "blob", "path": "download/" + n} for n in dl]
            + [{"type": "tree", "path": "announce"}, {"type": "blob", "path": "announce/sub/x.zip"}]}


class ServerZips(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.base, "announce"))
        os.makedirs(os.path.join(self.base, "addon"))
        self.ann = [f"k__ahsentinel-0.65.{v}.AHSentinel.zip" for v in (100, 200, 300, 400, 500)] + ["k__ahsentinel-0.65.500.md", "k__x.md"]
        self.add = [f"AHSentinel-0.65.{v}.zip" for v in (100, 200, 300, 400, 500)] + ["RaidMasterUploader.zip", "RaidMaster-3.3.1.zip"]
        for n in self.ann:
            open(os.path.join(self.base, "announce", n), "wb").write(b"x" * 1000)
        for n in self.add:
            open(os.path.join(self.base, "addon", n), "wb").write(b"y" * 2000)
        # Repo: announce 3 neueste + stabile 200; download nur 0.65.500 und RaidMaster 3.3.1
        self.t = tree([f"k__ahsentinel-0.65.{v}.AHSentinel.zip" for v in (200, 300, 400, 500)] + ["k__ahsentinel-0.65.500.md", "k__x.md"],
                      ["AHSentinel-0.65.500.zip", "AHSentinel-0.65.200.zip", "RaidMaster-3.3.1.zip"])

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def test_T_SERVER_ZIPS_trockenlauf_und_ausfuehren(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(sz.main([], self.base, self.t), 0)
        text = out.getvalue()
        self.assertIn("TROCKENLAUF", text)
        self.assertIn("- k__ahsentinel-0.65.100.AHSentinel.zip", text)
        self.assertIn("- AHSentinel-0.65.100.zip", text)
        self.assertEqual(len(os.listdir(os.path.join(self.base, "announce"))), 7)        # nichts gelöscht
        with redirect_stdout(io.StringIO()):
            self.assertEqual(sz.main(["--ausfuehren"], self.base, self.t), 0)
        self.assertEqual(sorted(os.listdir(os.path.join(self.base, "announce"))),
                         sorted(n for n in self.ann if "0.65.100" not in n))             # .md bleiben, nur 100 weg
        self.assertEqual(sorted(os.listdir(os.path.join(self.base, "addon"))),
                         sorted(n for n in self.add if "0.65.100" not in n))             # 3 neueste + Repo-Version 200 + Uploader + RaidMaster

    def test_im_repo_liegende_zip_bleibt_immer(self):
        self.assertEqual(sz.plan_announce(["k__a-1.A.zip"], {"k__a-1.A.zip"}, set()), [])
        self.assertEqual(sz.plan_addon(["A-1.zip", "A-2.zip", "A-3.zip", "A-4.zip"], {"A-1.zip"}), [])

    def test_ohne_repo_liste_abbruch(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(sz.main(["--ausfuehren"], self.base, {"tree": []}), 2)
        self.assertEqual(len(os.listdir(os.path.join(self.base, "addon"))), 7)
        self.assertEqual(sz.repo_names(self.t)[0] & {"x.zip"}, set())                   # Unterordner zählen nicht


if __name__ == "__main__":
    unittest.main()
