import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts/kit.py"


@unittest.skipUnless(shutil.which("git"), "requires Git")
class Handoff(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.workspace = Path(temp.name)
        self.repo = self.workspace / "client"
        self.repo.mkdir()
        self.git("init")
        self.code = self.repo / "code.txt"
        self.code.write_text("original")
        self.git("add", ".")
        self.git("commit", "-m", "initial")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false", *args], cwd=self.repo, capture_output=True,
                       check=True, timeout=5)

    def cli(self, *args, code=0, workspace=False):
        result = subprocess.run([sys.executable, "-B", str(CLI), *args],
                                cwd=self.workspace if workspace else self.repo,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result)
        return json.loads(result.stderr if code else result.stdout)

    def save(self, action, agent="Codex", task="T12345 fix", code=0):
        return self.cli("handoff", action, "--agent", agent, "--task", task,
                        "--progress", "partial", "--next", "verify regression", code=code)

    def test_interruption(self):
        self.code.write_text("pre-existing user change")
        self.save("start")
        self.code.write_text("updated again")
        self.git("add", "code.txt")
        (self.repo / "new file").write_text("private fixture")
        report = self.cli("route", "fix", "resume", "--path", "client", workspace=True)["handoffs"][0]
        self.assertEqual(report["preexisting"], ["code.txt"])
        self.assertEqual(report["since_checkpoint"]["paths"], ["code.txt", "new file"])
        self.assertEqual(report["checkpoint"]["agent"], "Codex")
        self.assertNotIn("private fixture", next((self.repo / ".git").glob("webkit-handoff-*.json")).read_text())
        self.save("save", "Antigravity")
        self.code.unlink()
        report = self.cli("handoff", "list", workspace=True)["handoffs"][0]
        self.assertEqual(report["since_checkpoint"]["paths"], ["code.txt"])
        self.assertEqual(report["checkpoint"]["agents"], ["Codex", "Antigravity"])
        self.save("finish", "Claude")
        self.assertEqual(self.cli("handoff", "list", workspace=True)["handoffs"], [])

    def test_isolation(self):
        self.assertEqual(self.cli("handoff")["attribution"], "unknown")
        self.save("start")
        self.save("start", code=2)
        self.save("save", task="other", code=2)
        self.code.write_text("second")
        self.git("commit", "-am", "second")
        report = self.cli("handoff")
        self.assertTrue(report["head_changed"])
        self.assertEqual(report["committed_since_start"]["paths"], ["code.txt"])
        self.git("switch", "-c", "other")
        self.assertEqual(self.cli("route", "implement", "x")["handoffs"], [])
