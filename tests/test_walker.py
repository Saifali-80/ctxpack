"""Tests for ctxpack walker module."""

import os
import sys
import unittest
import tempfile
from pathlib import Path

from ctxpack.walker import walk_files


class TestWalkFiles(unittest.TestCase):
    """Test file discovery."""

    def setUp(self):
        """Create temporary directory structure."""
        self.tmpdir = Path(tempfile.mkdtemp())
        (self.tmpdir / "a.txt").write_text("hello")
        (self.tmpdir / "b.txt").write_text("world")
        sub = self.tmpdir / "sub"
        sub.mkdir()
        (sub / "c.txt").write_text("nested")
        deep = sub / "deep"
        deep.mkdir()
        (deep / "d.txt").write_text("deeply nested")

    def tearDown(self):
        """Clean up temporary directory."""
        import shutil
        shutil.rmtree(self.tmpdir)

    def test_flat_directory(self):
        """Walk a flat directory."""
        files = walk_files(self.tmpdir)
        names = [f.name for f in files]
        self.assertIn("a.txt", names)
        self.assertIn("b.txt", names)

    def test_nested_directory(self):
        """Walk nested directories."""
        files = walk_files(self.tmpdir)
        names = [f.name for f in files]
        self.assertIn("c.txt", names)
        self.assertIn("d.txt", names)

    def test_all_files_found(self):
        """All files should be discovered."""
        files = walk_files(self.tmpdir)
        self.assertEqual(len(files), 4)

    def test_sorted_output(self):
        """Files should be sorted alphabetically."""
        files = walk_files(self.tmpdir)
        names = [f.name for f in files]
        self.assertEqual(names, sorted(names))

    def test_relative_paths(self):
        """Paths should be relative to root."""
        files = walk_files(self.tmpdir)
        for f in files:
            self.assertFalse(f.is_absolute())

    def test_empty_directory(self):
        """Empty directory should return empty list."""
        empty = self.tmpdir / "empty"
        empty.mkdir()
        files = walk_files(empty)
        self.assertEqual(files, [])

    def test_deterministic_output(self):
        """Same input should produce identical output."""
        files1 = walk_files(self.tmpdir)
        files2 = walk_files(self.tmpdir)
        self.assertEqual(files1, files2)

    def test_nonexistent_directory(self):
        """Nonexistent directory should return empty list."""
        fake = self.tmpdir / "nonexistent"
        files = walk_files(fake)
        self.assertEqual(files, [])

    def test_file_not_directory(self):
        """A file path should return empty list."""
        text_file = self.tmpdir / "a.txt"
        files = walk_files(text_file)
        self.assertEqual(files, [])


def _can_create_symlinks() -> bool:
    """Check if the OS supports symlink creation."""
    if sys.platform != "win32":
        return True
    test_dir = Path(tempfile.mkdtemp())
    try:
        src = test_dir / "src.txt"
        src.write_text("test")
        dst = test_dir / "dst.txt"
        dst.symlink_to(src)
        return True
    except OSError:
        return False
    finally:
        import shutil
        shutil.rmtree(test_dir)


@unittest.skipUnless(_can_create_symlinks(), "Symlinks not supported (requires Developer Mode on Windows)")
class TestWalkFilesSymlinks(unittest.TestCase):
    """Test symlink handling."""

    def setUp(self):
        """Create temporary directory with symlinks."""
        self.tmpdir = Path(tempfile.mkdtemp())
        (self.tmpdir / "real.txt").write_text("real content")
        subdir = self.tmpdir / "subdir"
        subdir.mkdir()
        (subdir / "nested.txt").write_text("nested content")

    def tearDown(self):
        """Clean up temporary directory."""
        import shutil
        shutil.rmtree(self.tmpdir)

    def test_symlink_to_file(self):
        """Symlink to a file should be followed."""
        link = self.tmpdir / "link.txt"
        link.symlink_to(self.tmpdir / "real.txt")
        files = walk_files(self.tmpdir)
        names = [f.name for f in files]
        self.assertIn("link.txt", names)

    def test_symlink_cycle_detection(self):
        """Symlink cycle should not cause infinite loop."""
        sub = self.tmpdir / "subdir"
        link = sub / "cycle"
        link.symlink_to(self.tmpdir)
        files = walk_files(self.tmpdir)
        self.assertIsInstance(files, list)


if __name__ == "__main__":
    unittest.main()
