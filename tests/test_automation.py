import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
TOOLS = KIT / "skills/engineering/scripts"


class Automation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def cli(self, *args, code=0, timeout=10):
        result = subprocess.run([sys.executable, "-B", str(TOOLS / "kit.py"), *args],
                                cwd=self.root, capture_output=True, text=True, timeout=timeout)
        self.assertEqual(result.returncode, code, result)
        return json.loads(result.stdout if code == 0 else result.stderr)

    def test_scoped_duplicates(self):
        folder = self.root / "art"
        folder.mkdir()
        for path in (folder / "a.png", folder / "b.png", self.root / "ignored.png"):
            path.write_bytes(b"match")
        meta = folder / "a.png.meta"
        meta.write_bytes(b"guid: unchanged")
        data = self.cli("route", "verify", "duplicate assets", "--path", "art", "--path", "art/a.png")
        report = data["executed"]["inventory"]
        self.assertEqual(report["examples"], [["art/a.png", "art/b.png"]])
        self.assertEqual(report["files"], 3)
        self.assertEqual(meta.read_bytes(), b"guid: unchanged")
        data = self.cli("route", "verify", "asset sizes", "--path", "art")
        self.assertNotIn("duplicate_groups", data["executed"]["inventory"])
        self.assertEqual(self.cli("route", "summarize", "assets", "--path", "art")["executed"], {})
        self.cli("inventory", "--path", "..", code=2)

    def test_report_selection(self):
        (self.root / "run.log").write_text("ERROR private details")
        data = self.cli("route", "investigate", "crash", "--path", "run.log")
        self.assertEqual(data["executed"]["log"]["event_mentions"], {"error":1})
        self.assertNotIn("private details", str(data))
        path = self.root / "report.xml"
        path.write_text('<testsuite><testcase/><testcase><failure/></testcase></testsuite>')
        data = self.cli("route", "verify", "tests", "--log", "report.xml")
        self.assertEqual(data["executed"]["log"]["outcomes"], {"passed":1, "failure":1})
        path.write_text('<test-run><test-case result="Failed"/></test-run>')
        self.assertEqual(self.cli("log", "report.xml")["outcomes"], {"failed":1})
        for xml in ("<broken", "<!DOCTYPE test><testsuite/>", "<testsuite/>"):
            path.write_text(xml)
            self.cli("log", "report.xml", code=2)

    def test_no_execution_from_project(self):
        (self.root / "package.json").write_text(json.dumps({
            "dependencies":{"react":"*"}, "scripts":{"test":"echo unwanted > ran"}}))
        result = self.cli("route", "verify", "dependency upgrade", "--path", ".")
        self.assertEqual(result["components"][0]["dependencies"]["package.json"], ["react"])
        self.assertFalse((self.root / "ran").exists())
        self.assertEqual(result["executed"], {})

    def test_unity_requires_explicit_preparation(self):
        (self.root / "Assets/Scripts").mkdir(parents=True)
        (self.root / "ProjectSettings").mkdir()
        (self.root / "Assets/Scripts/A.cs").write_text("")
        data = self.cli("route", "fix", "Unity crash", "--path", "Assets/Scripts/A.cs")
        self.assertEqual(data["executed"], {})
        data = self.cli("route", "verify", "assets", "--path", "Assets/Scripts/A.cs",
                        "--unity-editor", sys.executable, code=2)
        self.assertIn("WebKitAssetProbe", data["error"])

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_vite_launcher(self):
        for script in (TOOLS / "check-changed.mjs", KIT / "scripts/check-changed.mjs"):
            result = subprocess.run(["node", str(script), "--help"], capture_output=True,
                                    cwd=self.root, timeout=10, check=True)
            self.assertIn(b"--base", result.stdout)

    @unittest.skipUnless(os.getenv("WEBKIT_UNITY_EDITOR"), "optional trusted Unity Editor")
    def test_editor_preserves_fixture(self):
        (self.root / "Assets/Editor").mkdir(parents=True)
        (self.root / "ProjectSettings").mkdir()
        (self.root / "Packages").mkdir()
        (self.root / "Packages/manifest.json").write_text('{"dependencies":{}}')
        version = os.environ["WEBKIT_UNITY_VERSION"]
        (self.root / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: " + version + "\n")
        shutil.copy(TOOLS / "WebKitAssetProbe.cs", self.root / "Assets/Editor")
        asset = self.root / "Assets/sample.txt"
        asset.write_bytes(b"fixture")
        guid = "0b19598a590f4f078f423d292b76aaef"
        meta = asset.with_suffix(".txt.meta")
        original = ("fileFormatVersion: 2\nguid: " + guid + "\nTextScriptImporter:\n"
                    "  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n").encode()
        meta.write_bytes(original)
        result = self.cli("--timeout", "150", "route", "verify", "asset", "--path", "Assets/sample.txt",
                          "--unity-editor", os.environ["WEBKIT_UNITY_EDITOR"], timeout=165)
        self.assertEqual(result["executed"]["unity"]["guid"], guid)
        self.assertEqual(asset.read_bytes(), b"fixture")
        self.assertEqual(meta.read_bytes(), original)
