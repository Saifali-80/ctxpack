"""Tests for ctxpack bundle generation module."""

import unittest
from pathlib import Path

from ctxpack.bundler import generate_bundle, _generate_header, _generate_tree, _generate_file_section
from ctxpack.budget import IncludedFile, count_tokens


class TestGenerateHeader(unittest.TestCase):
    """Test header generation."""

    def test_header_contains_task(self):
        """Header should contain the task description."""
        header = _generate_header("add tests", 8000, 3)
        self.assertIn("add tests", header)

    def test_header_contains_budget(self):
        """Header should contain the budget."""
        header = _generate_header("test", 8000, 3)
        self.assertIn("8000", header)

    def test_header_contains_file_count(self):
        """Header should contain the file count."""
        header = _generate_header("test", 8000, 3)
        self.assertIn("3", header)

    def test_header_starts_with_h1(self):
        """Header should start with '# Context Bundle'."""
        header = _generate_header("test", 8000, 3)
        self.assertTrue(header.startswith("# Context Bundle"))

    def test_long_task_truncated(self):
        """Long task should be truncated in header."""
        long_task = "x" * 500
        header = _generate_header(long_task, 8000, 1)
        self.assertLess(len(header), 300)  # Task truncated to 200 chars


class TestGenerateTree(unittest.TestCase):
    """Test project tree generation."""

    def test_empty_tree(self):
        """Empty tree should return empty string."""
        tree = _generate_tree([])
        self.assertEqual(tree, "")

    def test_single_file(self):
        """Single file should show in tree."""
        tree = _generate_tree([Path("src/main.py")])
        self.assertIn("src", tree)
        self.assertIn("main.py", tree)

    def test_multiple_files(self):
        """Multiple files should all appear in tree."""
        tree = _generate_tree([Path("a.py"), Path("b.py")])
        self.assertIn("a.py", tree)
        self.assertIn("b.py", tree)

    def test_sorted_output(self):
        """Tree should be sorted."""
        tree = _generate_tree([Path("z.py"), Path("a.py")])
        a_pos = tree.index("a.py")
        z_pos = tree.index("z.py")
        self.assertLess(a_pos, z_pos)

    def test_has_code_fence(self):
        """Tree should be in a code fence."""
        tree = _generate_tree([Path("a.py")])
        self.assertIn("```", tree)


class TestGenerateFileSection(unittest.TestCase):
    """Test file section generation."""

    def test_section_contains_path(self):
        """Section should contain the file path."""
        section = _generate_file_section(Path("src/main.py"), "content", False)
        self.assertIn("src/main.py", section)

    def test_section_contains_content(self):
        """Section should contain the file content."""
        section = _generate_file_section(Path("a.py"), "print('hello')", False)
        self.assertIn("print('hello')", section)

    def test_section_has_header(self):
        """Section should have '## File:' header."""
        section = _generate_file_section(Path("a.py"), "content", False)
        self.assertIn("## File:", section)

    def test_section_has_separator(self):
        """Section should have '---' separator."""
        section = _generate_file_section(Path("a.py"), "content", False)
        self.assertIn("---", section)


class TestGenerateBundle(unittest.TestCase):
    """Test complete bundle generation."""

    def _make_included(self, path: Path, content: str, rank: int) -> IncludedFile:
        return IncludedFile(
            path=path, content=content, tokens=count_tokens(content),
            rank=rank, truncated=False, reason=f"Ranked #{rank}",
        )

    def test_bundle_contains_header(self):
        """Bundle should contain the header."""
        included = [self._make_included(Path("a.py"), "hello", 1)]
        bundle = generate_bundle("test task", 8000, included)
        self.assertIn("# Context Bundle", bundle)
        self.assertIn("test task", bundle)

    def test_bundle_contains_file_content(self):
        """Bundle should contain file content."""
        included = [self._make_included(Path("a.py"), "print('hello')", 1)]
        bundle = generate_bundle("test", 8000, included)
        self.assertIn("print('hello')", bundle)

    def test_bundle_contains_file_path(self):
        """Bundle should contain file paths."""
        included = [self._make_included(Path("src/main.py"), "content", 1)]
        bundle = generate_bundle("test", 8000, included)
        self.assertIn("src/main.py", bundle)

    def test_bundle_is_valid_markdown(self):
        """Bundle should be valid markdown."""
        included = [self._make_included(Path("a.py"), "hello world", 1)]
        bundle = generate_bundle("test", 8000, included)
        self.assertIn("# Context Bundle", bundle)
        self.assertIn("```", bundle)  # Tree code fence

    def test_empty_included_files(self):
        """Empty included files should still produce valid bundle."""
        bundle = generate_bundle("test", 8000, [])
        self.assertIn("# Context Bundle", bundle)


if __name__ == "__main__":
    unittest.main()
