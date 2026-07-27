"""Tests for ctxpack reader module."""

import unittest
import tempfile
from pathlib import Path

from ctxpack.reader import read_file, read_preview, is_binary, count_tokens, FileContent


class TestCountTokens(unittest.TestCase):
    """Test token counting formula."""

    def test_empty_string(self):
        """Empty string should be 0 tokens."""
        self.assertEqual(count_tokens(""), 0)

    def test_exact_multiple(self):
        """Exact multiple of 4 should divide evenly."""
        self.assertEqual(count_tokens("abcd"), 1)
        self.assertEqual(count_tokens("abcdefgh"), 2)

    def test_rounds_up(self):
        """Non-multiple should round up."""
        self.assertEqual(count_tokens("abcde"), 2)
        self.assertEqual(count_tokens("a"), 1)
        self.assertEqual(count_tokens("abc"), 1)

    def test_formula_matches_spec(self):
        """Verify formula matches spec: ceil(len(text)/4)."""
        import math
        text = "hello world"
        expected = math.ceil(len(text) / 4)
        self.assertEqual(count_tokens(text), expected)


class TestIsBinary(unittest.TestCase):
    """Test binary file detection."""

    def setUp(self):
        """Create temporary directory."""
        self.tmpdir = Path(tempfile.mkdtemp())

    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.tmpdir)

    def test_text_file_not_binary(self):
        """Text files should not be detected as binary."""
        text_file = self.tmpdir / "text.txt"
        text_file.write_text("Hello, this is text content.")
        self.assertFalse(is_binary(text_file))

    def test_binary_file(self):
        """Files with null bytes should be detected as binary."""
        bin_file = self.tmpdir / "binary.bin"
        bin_file.write_bytes(b"\x00\x01\x02\x03\x04\x05")
        self.assertTrue(is_binary(bin_file))

    def test_empty_file_not_binary(self):
        """Empty file should not be detected as binary."""
        empty_file = self.tmpdir / "empty.txt"
        empty_file.write_text("")
        self.assertFalse(is_binary(empty_file))


class TestReadFile(unittest.TestCase):
    """Test file reading."""

    def setUp(self):
        """Create temporary directory with test files."""
        self.tmpdir = Path(tempfile.mkdtemp())
        # Normal text file
        (self.tmpdir / "normal.txt").write_text("Hello, world!")
        # Empty file
        (self.tmpdir / "empty.txt").write_text("")
        # Binary file
        (self.tmpdir / "binary.bin").write_bytes(b"\x00\x01\x02\x03")

    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.tmpdir)

    def test_read_text_file(self):
        """Read a normal text file."""
        result = read_file(self.tmpdir / "normal.txt", self.tmpdir)
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.text, "Hello, world!")
        self.assertIsNone(result.error)

    def test_read_empty_file(self):
        """Read an empty file."""
        result = read_file(self.tmpdir / "empty.txt", self.tmpdir)
        self.assertEqual(result.status, "empty")
        self.assertEqual(result.text, "")
        self.assertEqual(result.tokens, 0)

    def test_read_binary_file(self):
        """Read a binary file."""
        result = read_file(self.tmpdir / "binary.bin", self.tmpdir)
        self.assertEqual(result.status, "binary")
        self.assertIsNone(result.text)

    def test_token_count(self):
        """Token count should match formula."""
        result = read_file(self.tmpdir / "normal.txt", self.tmpdir)
        self.assertEqual(result.tokens, count_tokens("Hello, world!"))

    def test_relative_path(self):
        """Path should be relative to root."""
        result = read_file(self.tmpdir / "normal.txt", self.tmpdir)
        self.assertEqual(result.path, Path("normal.txt"))

    def test_nonexistent_file(self):
        """Nonexistent file should return unreadable status."""
        result = read_file(self.tmpdir / "missing.txt", self.tmpdir)
        self.assertEqual(result.status, "unreadable")


class TestReadPreview(unittest.TestCase):
    """Test content preview."""

    def setUp(self):
        """Create temporary directory."""
        self.tmpdir = Path(tempfile.mkdtemp())

    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.tmpdir)

    def test_short_file(self):
        """Short file should return full content."""
        f = self.tmpdir / "short.txt"
        f.write_text("Hello")
        preview = read_preview(f, chars=512)
        self.assertEqual(preview, "Hello")

    def test_long_file(self):
        """Long file should return truncated content."""
        f = self.tmpdir / "long.txt"
        f.write_text("x" * 1000)
        preview = read_preview(f, chars=512)
        self.assertEqual(len(preview), 512)

    def test_binary_file_returns_empty(self):
        """Binary file should return empty string."""
        f = self.tmpdir / "binary.bin"
        f.write_bytes(b"\x00\x01\x02")
        preview = read_preview(f)
        self.assertEqual(preview, "")

    def test_nonexistent_file_returns_empty(self):
        """Nonexistent file should return empty string."""
        preview = read_preview(self.tmpdir / "missing.txt")
        self.assertEqual(preview, "")


if __name__ == "__main__":
    unittest.main()
