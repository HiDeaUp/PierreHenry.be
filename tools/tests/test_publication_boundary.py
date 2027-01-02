import runpy
import unittest
from pathlib import Path

CHECKER = runpy.run_path(str(Path(__file__).resolve().parents[1] / "check-publication-boundary.py"))


class PublicationBoundaryTests(unittest.TestCase):
    def test_allows_only_reviewed_markdown(self):
        self.assertEqual(CHECKER["check_paths"](["README.md", "profile.md", "engineering-assets.md", "index.html"]), [])
        self.assertEqual(len(CHECKER["check_paths"](["notes.md", "nested/profile.md", "notes.MDX"])), 3)

    def test_blocks_private_directories_for_all_file_types(self):
        paths = [".ph7me-work/plan.md", "docs/notes.txt", "nested/internal/data.json", "strategy/export.pdf"]
        self.assertEqual(len(CHECKER["check_paths"](paths)), len(paths))


if __name__ == "__main__":
    unittest.main()
