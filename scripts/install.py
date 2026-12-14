#!/usr/bin/env python3
"""Preview AgentCore provider links and portable entry. Existing files always win."""
import argparse
import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


def install(kit, apply=False, personal=False):
    root = kit.parent
    if kit.name != ".agents":
        raise ValueError("install AgentCore as <project>/.agents")
    rules = kit / "rules"
    links = {root / ".claude/skills": "../.agents/skills"}
    for source in sorted((rules / "core").glob("*.md")) + [rules / "rule-router.md", rules / "context-budget.md"]:
        links[root / ".claude/rules" / source.name] = "../../" + source.relative_to(root).as_posix()
    if personal:
        links[Path.home() / ".claude/skills"] = str(kit / "skills")
    result = {"create": [], "current": [], "conflicts": [], "apply": apply}
    entry = root / "AGENTS.md"
    template = kit / "adapters/portable/AGENTS.md"
    for dest, target in [*links.items(), (entry, None)]:
        source = (dest.parent / target).resolve() if target else template
        if dest.parent.resolve() != dest.parent or not source.exists():
            status = "conflicts"
        elif dest.is_symlink() or dest.exists():
            same = dest.resolve() == source.resolve()
            if not target and dest.is_file() and not dest.is_symlink():
                same = dest.read_bytes() == source.read_bytes()
            status = "current" if same else "conflicts"
        else:
            status = "create"
            if apply:
                dest.parent.mkdir(parents=True, exist_ok=True)
                if target:
                    dest.symlink_to(target, target_is_directory=source.is_dir())
                else:
                    with dest.open("xb") as output:
                        output.write(source.read_bytes())
        result[status].append(str(dest))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="create missing links and entry")
    parser.add_argument("--global", dest="personal", action="store_true", help="also link personal Claude skills")
    args = parser.parse_args()
    try:
        report = install(KIT, args.apply, args.personal)
        print(json.dumps(report))
        sys.exit(1 if report["conflicts"] else 0)
    except (ValueError, OSError, RuntimeError) as error:
        print(json.dumps({"error": str(error), "hint": "Check paths and symbolic link permissions."}), file=sys.stderr)
        sys.exit(2)
