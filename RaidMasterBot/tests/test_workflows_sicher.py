"""T-SICHER1-WORKFLOWS (ab 19.12.2026, SICHER1 Punkte 4/5/6 + SICHER-UMZUG1 4a) – Workflows des öffentlichen Repos:
- jede "uses:" auf eine 40-stellige Commit-SHA festgelegt (kein beweglicher Tag);
- jedes "pip install" nur mit --require-hashes aus einer Datei in .github/abhaengigkeiten/ (exakte Versionen mit Prüfsummen);
- keine Workflow-Eingabe (github.event.inputs / head_commit) direkt in einem run:-Skript, nur über env:;
- markt-bericht.yml / testberichte.yml: mit Variable BETRIEB_REPO Stand privat holen, NUR privat speichern; ohne wie bisher öffentlich.
  Die beiden Speicher-Schritte werden hier mit echten Git-Ordnern nachgespielt."""
import glob
import os
import re
import shutil
import subprocess
import tempfile
import unittest

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WF = sorted(glob.glob(os.path.join(ROOT, ".github", "workflows", "*.yml")))


def schritte(p):
    d = yaml.safe_load(open(p, encoding="utf-8"))
    for job in d["jobs"].values():
        yield from job.get("steps", [])


class Workflows(unittest.TestCase):
    def test_T_SICHER1_WORKFLOWS_sha_und_hashes(self):
        self.assertGreaterEqual(len(WF), 9)
        for p in WF:
            for st in schritte(p):
                if "uses" in st:
                    self.assertRegex(st["uses"], r"^[\w.-]+/[\w.-]+@[0-9a-f]{40}$", f"{os.path.basename(p)}: {st['uses']}")
                run = st.get("run", "")
                for m in re.finditer(r"pip install([^\n]*)", run):
                    args = m.group(1)
                    self.assertIn("--require-hashes", args, f"{os.path.basename(p)}: pip install{args}")
                    datei = re.search(r"-r (\S+)", args).group(1)
                    self.assertTrue(datei.startswith(".github/abhaengigkeiten/"), datei)
                    with open(os.path.join(ROOT, datei), encoding="utf-8") as f:
                        txt = f.read()
                    pakete = re.findall(r"^([A-Za-z0-9_.-]+)==([^\s\\]+)", txt, re.M)
                    self.assertTrue(pakete, datei)
                    for block in re.split(r"\n(?=[A-Za-z0-9_.-]+==)", txt.split("\n", 0)[0]):
                        if re.match(r"[A-Za-z0-9_.-]+==", block):
                            self.assertIn("--hash=sha256:", block, f"{datei}: {block[:40]}")
                self.assertNotRegex(run, r"\$\{\{\s*github\.event\.(inputs|head_commit|pull_request|issue|comment)",
                                    f"{os.path.basename(p)}: Eingabe direkt im Skript")

    def test_warten_nur_ganze_zahl(self):
        p = os.path.join(ROOT, ".github", "workflows", "discord-check.yml")
        st = next(s for s in schritte(p) if "WARTEN" in s.get("env", {}))
        skript = st["run"].replace("${{ github.event_name }}", "workflow_dispatch").replace("sleep $(( M * 60 ))", "echo M=$M")
        for eingabe, soll in (("5", "M=5"), ("0", "M=0"), ("120", "M=90"), ("5; rm -rf /", "M=0"), ("$(id)", "M=0"), ("", "M=0")):
            out = subprocess.run(["bash", "-c", skript], env={"WARTEN": eingabe, "MSG": "", "PATH": os.environ["PATH"]},
                                 capture_output=True, text=True)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn(soll, out.stdout, eingabe)


@unittest.skipUnless(shutil.which("git") and shutil.which("rsync"), "git/rsync fehlt")
class BetriebsRepo(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def sh(self, cmd, cwd):
        r = subprocess.run(["bash", "-ec", cmd], cwd=cwd, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r.stdout

    def step(self, wf, name):
        return next(s for s in schritte(os.path.join(ROOT, ".github", "workflows", wf)) if s.get("name") == name)

    def test_T_SICHER_UMZUG1_WORKFLOW_privat(self):
        for wf, pfad in (("testberichte.yml", "testberichte/"), ("markt-bericht.yml", "testberichte/markt/")):
            with self.subTest(wf=wf):
                d = tempfile.mkdtemp(dir=self.dir)
                remote = os.path.join(d, "betrieb.git")
                self.sh(f"git init -q --bare -b main {remote}", d)
                self.sh(f"git clone -q {remote} seed && cd seed && mkdir -p {pfad} && echo alt > {pfad}alt.json && "
                        "git add . && git commit -qm start && git push -q origin main", d)
                ws = os.path.join(d, "ws")
                os.makedirs(os.path.join(ws, "testberichte"))
                open(os.path.join(ws, "testberichte", "LIESMICH.md"), "w").write("Zeiger")
                self.sh(f"git clone -q {remote} betrieb", ws)
                holen = self.step(wf, "Bisherigen Stand aus dem Betriebs-Repo übernehmen")
                self.assertEqual(holen["if"], "${{ vars.BETRIEB_REPO != '' }}")
                self.sh(holen["run"], ws)
                self.assertTrue(os.path.exists(os.path.join(ws, pfad, "alt.json")))           # Stand von privat geholt
                open(os.path.join(ws, pfad, "neu.json"), "w").write("neu")                    # das Skript schreibt etwas Neues
                priv = self.step(wf, "Speichern (privat, Betriebs-Repo)")
                pub = self.step(wf, "Speichern (öffentlich, bis zum Umzug)")
                self.assertEqual(priv["if"], "${{ vars.BETRIEB_REPO != '' }}")
                self.assertEqual(pub["if"], "${{ vars.BETRIEB_REPO == '' }}")
                self.sh(priv["run"], ws)
                dateien = self.sh(f"git clone -q {remote} pruef && cd pruef && git ls-files", d).split()
                self.assertIn(pfad + "neu.json", dateien)
                self.assertIn(pfad + "alt.json", dateien)
                self.assertNotIn("testberichte/LIESMICH.md", dateien)                       # Zeiger bleibt öffentlich
                self.sh(priv["run"], ws)                                                    # nichts Neues -> kein leerer Commit, kein Fehler
                self.assertEqual(self.sh("git log --oneline | wc -l", os.path.join(ws, "betrieb")).strip(), "2")


if __name__ == "__main__":
    unittest.main()
