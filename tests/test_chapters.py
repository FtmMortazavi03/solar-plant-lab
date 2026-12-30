"""
File: test_chapters.py
Creator: Fatemehsadat Mortazavi
Purpose: Smoke-test all 32 registered chapter calculations without plotting.

Educational implementation; see docs/ for assumptions and provenance.
"""

import importlib
import unittest
import pandas as pd
from solar_plant_lab.catalog import CHAPTERS, lesson_path


class ChapterSmokeTest(unittest.TestCase):
    """Verify the public chapter contract for every study."""

    def test_all_chapters(self):
        for number, (slug, _, _) in CHAPTERS.items():
            with self.subTest(chapter=number):
                module = importlib.import_module(lesson_path(number))
                frame, x, y = module.study()
                self.assertIsInstance(frame, pd.DataFrame)
                self.assertFalse(frame.empty)
                self.assertIn(x, frame.columns)
                self.assertIn(y, frame.columns)


if __name__ == "__main__":
    unittest.main()
