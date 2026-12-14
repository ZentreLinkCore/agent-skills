"""Guard discovery paths and links when the framework is reorganized."""
import re
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


class Layout(unittest.TestCase):
    def test_discovery_and_resources(self):
        for folder in ("resources/profiles", "resources/templates", "skills/engineering/scripts",
                       "skills/engineering/references", "adapters/portable"):
            self.assertTrue((KIT / folder).is_dir(), folder)
        entry = (KIT / "adapters/portable/AGENTS.md").read_text(encoding="utf-8")
        rules = re.findall(r"\]\(\./\.agents/(rules/[^)]+)\)", entry)
        expected = {"rules/context-budget.md", "rules/rule-router.md"}
        expected.update(p.relative_to(KIT).as_posix() for p in (KIT / "rules/core").glob("*.md"))
        self.assertEqual(set(rules), expected)

    def test_internal_links(self):
        pages = [KIT / "README.md", KIT / "AGENTS.md", KIT / "adapters/portable/README.md"]
        for folder in ("skills", "rules", "docs"):
            pages.extend((KIT / folder).rglob("*.md"))
        for page in pages:
            for url in re.findall(r"\]\(([^)#]+)", page.read_text(encoding="utf-8")):
                if url.startswith(("https:", "http:", "<")):
                    continue
                path = (page.parent / url).resolve()
                if path == KIT.parent / "AGENTS.md":
                    continue  # Installed by setup in a host project.
                self.assertTrue(path.exists(), f"{page.relative_to(KIT)} -> {url}")
