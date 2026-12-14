import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "scripts"))
from install import install
sys.path.insert(0, str(KIT / "skills/engineering/scripts"))
from kit import SIGNALS, STAGES


class KitTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def write(self, name, content=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def cli(self, *args, code=0, env=None):
        result = subprocess.run([sys.executable, "-B", str(KIT / "scripts/kit.py"), *args],
                                cwd=self.root, capture_output=True, text=True, timeout=10, env=env)
        self.assertEqual(result.returncode, code, result)
        return json.loads(result.stderr if code in (2, 124) else result.stdout)

    def test_mixed(self):
        for name, deps in {"ui":["react", "react-dom"], "vue":["vue"], "angular":["@angular/core"],
                           "native":["expo", "react", "react-native"], "app":["electron"],
                           "api":["express"], "all":["react", "express"]}.items():
            self.write(name+"/package.json", json.dumps({"dependencies":dict.fromkeys(deps, "*")}))
        self.write("php/composer.json", '{"require":{"laravel/framework":"*"}}')
        self.write("dart/pubspec.yaml", "dependencies:\n  flutter:\n    sdk: flutter")
        self.write("godot/project.godot")
        self.write("engine/Game.uproject")
        self.write("unity/Assets/a")
        self.write("unity/ProjectSettings/a")
        self.write("node_modules/bad/package.json", "bad")
        data = self.cli("detect", "--details", env=dict(os.environ, PATH=""))
        rows = {r["path"]:r for r in data["components"]}
        self.assertEqual(len(rows), 12)
        for role, names in {"game":["godot","unity","engine"], "backend":["api","php"],
                            "web":["ui","vue","angular"], "mobile":["native","dart"],
                            "desktop":["app"], "full-stack":["all"]}.items():
            for name in names:
                self.assertIn(role, rows[name]["profiles"])
        self.assertEqual(rows["native"]["profiles"], ["mobile"])
        self.assertIn("node", rows["ui"]["missing"])
        self.assertEqual(rows["api"]["dependencies"]["package.json"], ["express"])
        result = self.cli("route", "$webkit-fix", "animation crash", "--path", "unity/Assets/a")
        self.assertIn("resources/profiles/game.md", result["read"])
        self.assertIn("inventory", result["tools"])
        self.assertNotIn("resources/profiles/web.md", result["read"])
        result = self.cli("route", "/webkit-specify", "api", "--path", "php", "--path", "ui")
        self.assertIn("resources/profiles/full-stack.md", result["read"])
        self.assertEqual(len(result["components"]), 2)

    def test_workspace_evidence(self):
        self.write("game/Assets/Scripts/a.cs")
        self.write("game/ProjectSettings/a")
        self.write("game/Packages/manifest.json", "{}")
        self.write("game/packages/marker")
        self.write("package.json", '{"workspaces":["apps/*"],"engines":{"node":">=20"}}')
        rows = self.cli("detect")["components"]
        self.assertEqual(rows[0]["runtime_constraints"]["node"], ">=20")
        self.assertIn("workspace", rows[0]["architecture_hints"])
        self.assertEqual(rows[1]["architecture_hints"], ["Unity scripts"])

    def test_discovery(self):
        skills = list((KIT / "skills").glob("*/SKILL.md"))
        names = {"webkit-"+name for name in STAGES} | {"engineering"}
        self.assertEqual(names, {file.parent.name for file in skills if file.parent.name in names})
        for file in skills:
            if file.parent.name not in names:
                continue
            text = file.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\nname: "+file.parent.name+"\ndescription: "))
            if (file.parent / "procedure.md").exists():
                self.assertIn("rule-router.md", text)
        self.assertEqual(len(list((KIT / "skills").glob("*/procedure.md"))), 7)
        for name in STAGES:
            self.assertEqual(self.cli("route", name, "test")["workflow"], "webkit-"+name)
        for name in SIGNALS:
            self.assertTrue((KIT / "skills/engineering/references" / (name+".md")).is_file())

    def test_bad_input(self):
        self.assertIn("warning", self.cli("detect"))
        self.cli("route", "unknown", "x", code=2)
        self.cli("detect", "--path", "..", code=2)
        self.write("package.json", "[]")
        self.cli("detect", code=2)
        self.write("package.json", "bad")
        self.cli("detect", code=2)
        self.cli("log", "missing", code=2)

    def test_files(self):
        self.write("a.png","same")
        self.write("b.png","same")
        self.write("c.png","diff")
        self.write("build/ignored.png","same")
        data = self.cli("inventory","--duplicates")
        self.assertEqual((data["asset_count"],data["examples"]), (3,[["a.png","b.png"]]))
        self.write("result.log", "ERROR private\n1 failed 3 passed")
        data = self.cli("log","result.log")
        self.assertEqual(data["test_mentions"], {"failed":1, "passed":3})
        self.assertNotIn("private",str(data))

    def test_execution(self):
        self.assertIn("preview", self.cli("test","--","missing"))
        self.cli("test","--run","--","no-such-command-xyz",code=2)
        self.assertTrue(self.cli("test","--run","--",sys.executable,"-V")["passed"])
        self.assertEqual(self.cli("test","--run","--",sys.executable,"-c","exit(7)",code=1)["exit"],7)
        self.cli("--timeout","1","test","--run","--",sys.executable,"-c","import time; time.sleep(5)",code=124)

    @unittest.skipUnless(shutil.which("git"), "git missing")
    def test_impact(self):
        def git(*args):
            subprocess.run(["git",*args], cwd=self.root, check=True, capture_output=True, timeout=5)
        git("init")
        self.write("client/project.godot")
        self.write("client/old.gd")
        git("add",".")
        git("-c","user.name=Fixture","-c","user.email=test@example.invalid","-c","commit.gpgsign=false",
            "commit","-m","fixture")
        self.assertEqual(self.cli("impact")["changed"],0)
        self.write("client/old.gd","edited")
        self.write("client/new name.gd")
        data = self.cli("impact")
        self.assertEqual(data["changed"],2)
        self.assertEqual(data["components"][0]["path"], "client")
        review = self.cli("route", "code-review", "review", "--path", "client/old.gd")
        self.assertEqual(review["executed"]["impact"], {"changed": 1, "sample": ["client/old.gd"]})

    def test_install(self):
        kit = self.root / ".agents"
        for name in ("skills","rules","adapters"):
            shutil.copytree(KIT / name, kit / name)
        self.assertEqual(len(install(kit)["create"]),8)
        self.assertFalse((self.root / ".claude").exists())
        self.write("AGENTS.md","custom")
        self.write(".claude/skills/local/SKILL.md","custom")
        try:
            self.assertEqual(len(install(kit,True)["conflicts"]),2)
        except OSError as error:
            if getattr(error,"winerror",None) == 1314:
                self.skipTest("Windows denies symlinks")
            raise
        self.assertEqual(len(install(kit,True)["current"]),6)
        self.assertEqual((self.root / "AGENTS.md").read_text(),"custom")
        self.assertEqual((self.root / ".claude/skills/local/SKILL.md").read_text(),"custom")
