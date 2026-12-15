"""Tests for repository tree rendering."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from devtoolkit.tree import render_tree


class RenderTreeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_directory.name) / "project"
        (self.root / "src" / "pkg").mkdir(parents=True)
        (self.root / "src" / "pkg" / "module.py").write_text("", encoding="utf-8")
        (self.root / "README.md").write_text("", encoding="utf-8")
        (self.root / ".git" / "objects").mkdir(parents=True)
        (self.root / "__pycache__").mkdir()
        (self.root / "node_modules" / "dep").mkdir(parents=True)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_lists_files_and_directories_and_ignores_caches(self) -> None:
        output = render_tree(self.root)
        self.assertIn("|-- src", output)
        self.assertIn("\\-- README.md", output)
        self.assertIn("module.py", output)
        for ignored in (".git", "__pycache__", "node_modules"):
            self.assertNotIn(ignored, output)

    def test_max_depth_zero_shows_only_root(self) -> None:
        self.assertEqual(render_tree(self.root, max_depth=0), "project")

    def test_max_depth_one_shows_immediate_entries_only(self) -> None:
        output = render_tree(self.root, max_depth=1)
        self.assertIn("src", output)
        self.assertNotIn("module.py", output)

    def test_negative_depth_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            render_tree(self.root, max_depth=-1)

    def test_file_root_is_rejected(self) -> None:
        with self.assertRaises(NotADirectoryError):
            render_tree(self.root / "README.md")


if __name__ == "__main__":
    unittest.main()
