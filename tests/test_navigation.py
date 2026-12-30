"""
File: test_navigation.py
Creator: Fatemehsadat Mortazavi
Purpose: Keep navigation, examples and package paths aligned with the catalog.
"""

from importlib.util import find_spec
from pathlib import Path
import re
import unittest

from solar_plant_lab.catalog import CHAPTERS, lesson_path

ROOT = Path(__file__).resolve().parents[1]


class NavigationTests(unittest.TestCase):
    def test_local_links(self):
        """Check Markdown file and image targets without a network connection."""
        for folder in ("docs", "examples", "outputs", "data", "."):
            files = ROOT.glob("*.md") if folder == "." else (ROOT / folder).rglob("*.md")
            for page in files:
                for href in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                    if href.startswith(("https://", "http://", "#")):
                        continue
                    path = page.parent / href.split("#")[0]
                    self.assertTrue(path.exists(), f"{page} -> {href}")

    def test_chapter_guides(self):
        """Each study has a unique guide, runnable launcher and matching source."""
        for number, (slug, title, _) in CHAPTERS.items():
            stem = f"{number:02d}_{slug}"
            guides = list((ROOT / "examples").glob(f"*/{stem}/README.md"))
            self.assertEqual(len(guides), 1)
            guide = guides[0]
            body = guide.read_text(encoding="utf-8")
            self.assertIn(f"# {number:02d} · {title}", body)
            self.assertIn(f"--chapter {number}\n", body)
            self.assertIn(f"outputs/ch{stem}/", body)
            self.assertTrue((guide.parent / "run.py").is_file())
            self.assertIsNotNone(find_spec(lesson_path(number)))
            self.assertIn(lesson_path(number).replace(".", "/") + ".py", body)
            for script in guide.parent.glob("*.py"):
                if script.name != "run.py":
                    self.assertIn(script.relative_to(ROOT).as_posix(), body)
