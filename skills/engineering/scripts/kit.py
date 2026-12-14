#!/usr/bin/env python3
"""AgentCore local router and diagnostics for WebKit workflows."""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

from components import discover
from handoff import active, checkpoint
from diagnostics import analyze, changes, inventory, run_test, scoped

KIT = Path(__file__).resolve().parents[3]
STAGES = {
    "context": "architecture", "specify": "architecture testing", "implement": "implementation testing",
    "fix": "debugging testing", "verify": "testing", "code-review": "implementation security",
    "summarize": "documentation", "investigate": "debugging", "refactor": "implementation testing",
    "design-review": "ui", "migrate": "architecture testing", "test-cases": "testing", "document": "documentation",
}
SIGNALS = {
    "architecture": "architecture|design|boundary|module", "implementation": "implement|refactor",
    "debugging": "bug|crash|debug|exception", "performance": r"slow|profil\w*|performance|fps|latency|memory",
    "security": r"auth\w*|permission\w*|secur\w*|token|login|upload", "testing": "tests?|regression",
    "ui": "ui|ux|layout|screen|accessibility|a11y|responsive|css|tsx|vue|jsx",
    "database": r"database|schema|sql\w*|migrations?|integrity|index",
    "network": r"api|network\w*|multiplayer|sync\w*|realtime|websocket\w*|http",
    "assets": r"assets?|animation|vfx|sfx|texture\w*|prefab|audio|png|fbx|mat|wav|jpg|jpeg|glb|gltf|mp3|uasset",
    "dependencies": r"dependenc\w+|package|lock|upgrade|composer|pubspec",
    "build": r"deploy\w*|build|release|ci|pipeline|cd", "documentation": "docs?|documentation|readme",
}
HINTS = {"debugging": "log", "assets": "inventory", "dependencies": "detect --details",
         "testing": "test", "implementation": "impact", "performance": "profile"}


def route(args):
    stage = re.sub(r"^[/\$]?webkit-", "", args.workflow)
    if stage not in STAGES:
        raise ValueError("unknown workflow: " + stage)
    # A Unity source file under Assets/Scripts is not itself an asset scan request.
    names = [Path(p).name for p in args.path]
    words = re.sub("[^a-z0-9]+", " ", " ".join([args.task, *names]).lower())
    domains = set(STAGES[stage].split()) | set(args.domain)
    domains.update(d for d, pattern in SIGNALS.items() if re.search(r"\b(" + pattern + r")\b", words))
    duplicates = bool(re.search(r"\b(duplicates?|identical|dedup\w*)\b", words))
    if any(p.lower().endswith(".unity") for p in names):
        domains.add("assets")
    duplicates = duplicates and ("assets" in domains or bool(re.search(r"\b(files?|content|hashes)\b", words)))
    if duplicates or args.unity_editor:
        domains.add("assets")
    if not args.log:
        logs = [Path(p) for p in args.path if p.lower().endswith(".log")]
        if len(logs) == 1:
            args.log = logs[0]
    if args.log:
        domains.add("debugging")
    return stage, domains, duplicates


def references(rows, domains):
    profiles = {p for row in rows for p in row["profiles"]}
    if len(rows) > 1:
        profiles.add("full-stack")
    refs = ["skills/engineering/SKILL.md"]
    refs.extend(f"skills/engineering/references/{d}.md" for d in sorted(domains))
    refs.extend(f"resources/profiles/{p}.md" for p in sorted(profiles))
    for ref in refs:
        if not (KIT / ref).is_file():
            raise ValueError("missing reference " + ref)
    return refs


def diagnostics(args, root, deadline, rows, stage, domains, duplicates):
    results = {}
    if stage == "summarize":
        if args.unity_editor:
            raise ValueError("summaries do not launch the Editor")
        return results
    if args.log:
        results["log"] = analyze(scoped(root, args.log), deadline)
    if "assets" in domains and args.path:
        existing = [p for p in args.path if (root / p).exists()]
        if existing:
            results["inventory"] = inventory(root, deadline, duplicates, existing)
        if len(existing) != len(args.path):
            results["missing_inputs"] = [p for p in args.path if p not in existing][:20]
    if stage == "code-review" and (root / ".git").exists():
        changed = changes(root, deadline)
        if args.path:
            prefixes = [(root / path).resolve().relative_to(root) for path in args.path]
            changed = [p for p in changed if any(prefix == Path(p) or prefix in Path(p).parents
                                                  for prefix in prefixes)]
        results["impact"] = dict(changed=len(changed), sample=changed[:20])
    if args.unity_editor:
        if not any(row["path"] == "." and "unity" in row["stack"] for row in rows):
            raise ValueError("--unity-editor requires a Unity project root")
        from unity import inspect_asset
        results["unity"] = inspect_asset(root, args.unity_editor, args.path, deadline)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project or component directory")
    parser.add_argument("--timeout", type=int, default=30, help="seconds, default 30")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("detect", "inspect manifests and PATH"), ("route", "select references"),
                            ("impact", "map Git changes against HEAD")):
        cmd = commands.add_parser(name, help=help_text)
        if name != "impact":
            cmd.add_argument("--path", action="append", default=[], help="file or component, repeatable")
        cmd.add_argument("--depth", type=int, default=4, help="unscoped directory depth")
        cmd.add_argument("--details", action="store_true", help="list direct JS/PHP packages and npm script names")
        if name == "route":
            cmd.add_argument("--log", type=Path, help="inspect one log or JUnit/NUnit report within root")
            cmd.add_argument("--unity-editor", type=Path, help="opt in to running a trusted prepared Unity project")
            cmd.add_argument("workflow", help=", ".join(STAGES))
            cmd.add_argument("task", help="short task description")
            cmd.add_argument("--domain", choices=sorted(SIGNALS), action="append", default=[])
    cmd = commands.add_parser("handoff", help="inspect or save cross-agent checkpoints")
    cmd.add_argument("action", nargs="?", default="show", choices=["show", "list", "start", "save", "finish"])
    cmd.add_argument("--agent", help="actual provider or agent name")
    cmd.add_argument("--task", help="stable ticket and stage or short task identifier")
    cmd.add_argument("--next", help="next unfinished action")
    cmd.add_argument("--progress", default="", help="cumulative completed work and blockers")
    cmd.add_argument("--checks", default="unverified", help="validation evidence or pending checks")
    cmd = commands.add_parser("inventory", help="file and asset sizes")
    cmd.add_argument("--path", action="append", default=[], help="restrict to a directory or file, repeatable")
    cmd.add_argument("--duplicates", action="store_true", help="hash same-size nonempty files")
    commands.add_parser("log", help="count error and test mentions").add_argument("file", type=Path)
    cmd = commands.add_parser("test", help="preview a native test command")
    cmd.add_argument("--run", action="store_true", help="execute trusted argv, may modify files")
    cmd.add_argument("argv", nargs=argparse.REMAINDER, help="-- executable [args...]")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir() or args.timeout <= 0 or getattr(args, "depth", 0) < 0:
        raise ValueError("require existing root, positive timeout and nonnegative depth")
    deadline = time.monotonic() + args.timeout
    if args.command == "handoff":
        return checkpoint(root, args, deadline)
    if args.command == "inventory":
        return inventory(root, deadline, args.duplicates, args.path)
    if args.command == "log":
        return analyze(scoped(root, args.file), deadline)
    if args.command == "test":
        argv = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
        if not argv:
            raise ValueError("missing test command")
        return run_test(root, argv, args.timeout) if args.run else {"preview": argv}
    paths = changes(root, deadline) if args.command == "impact" else args.path
    if args.command == "route":
        stage, domains, duplicates = route(args)
        args.details = args.details or "dependencies" in domains
    rows = discover(root, paths, deadline, args.depth, args.details) if paths or args.command != "impact" else []
    if args.command == "impact":
        return dict(changed=len(paths), sample=paths[:20], components=rows)
    result = {"components": rows}
    if args.command == "route":
        result.update(workflow="webkit-" + stage, read=references(rows, domains),
                      tools=sorted({HINTS[d] for d in domains if d in HINTS}),
                      handoffs=active(root, paths, deadline),
                      executed=diagnostics(args, root, deadline, rows, stage, domains, duplicates))
    if not rows:
        result["warning"] = "No recognized manifest in scope. Inspect siblings and CI manually."
    return result


if __name__ == "__main__":
    try:
        report = main()
        print(json.dumps(report, separators=(",", ":")))
        sys.exit(1 if report.get("passed") is False else 0)
    except (TimeoutError, subprocess.TimeoutExpired):
        print('{"error":"timeout"}', file=sys.stderr)
        sys.exit(124)
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        sys.exit(2)
