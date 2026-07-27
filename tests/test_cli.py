"""Tests for ctxpack CLI module."""

import unittest
from pathlib import Path

from ctxpack.cli import parse_args, validate_args, main, ArgumentError, PathError


class TestParseArgs(unittest.TestCase):
    """Test argument parsing."""

    def test_all_required_args(self):
        """Parse all required arguments."""
        args = parse_args(["--path", ".", "--task", "add tests", "--budget", "8000"])
        self.assertEqual(args.path, ".")
        self.assertEqual(args.task, "add tests")
        self.assertEqual(args.budget, 8000)
        self.assertIsNone(args.out)
        self.assertIsNone(args.manifest)

    def test_optional_args(self):
        """Parse optional arguments."""
        args = parse_args([
            "--path", ".", "--task", "fix bug", "--budget", "4000",
            "--out", "bundle.md", "--manifest", "manifest.json"
        ])
        self.assertEqual(args.out, "bundle.md")
        self.assertEqual(args.manifest, "manifest.json")

    def test_missing_path(self):
        """Missing --path should fail."""
        with self.assertRaises(SystemExit) as ctx:
            parse_args(["--task", "test", "--budget", "100"])
        self.assertEqual(ctx.exception.code, 2)

    def test_missing_task(self):
        """Missing --task should fail."""
        with self.assertRaises(SystemExit) as ctx:
            parse_args(["--path", ".", "--budget", "100"])
        self.assertEqual(ctx.exception.code, 2)

    def test_missing_budget(self):
        """Missing --budget should fail."""
        with self.assertRaises(SystemExit) as ctx:
            parse_args(["--path", ".", "--task", "test"])
        self.assertEqual(ctx.exception.code, 2)

    def test_non_integer_budget(self):
        """Non-integer budget should fail."""
        with self.assertRaises(SystemExit) as ctx:
            parse_args(["--path", ".", "--task", "test", "--budget", "abc"])
        self.assertEqual(ctx.exception.code, 2)


class TestValidateArgs(unittest.TestCase):
    """Test argument validation."""

    def test_valid_args(self):
        """Valid arguments should pass."""
        args = parse_args(["--path", ".", "--task", "test", "--budget", "100"])
        validate_args(args)

    def test_negative_budget(self):
        """Negative budget should raise ArgumentError."""
        args = parse_args(["--path", ".", "--task", "test", "--budget", "-100"])
        with self.assertRaises(ArgumentError) as ctx:
            validate_args(args)
        self.assertIn("positive integer", str(ctx.exception))

    def test_zero_budget(self):
        """Zero budget should raise ArgumentError."""
        args = parse_args(["--path", ".", "--task", "test", "--budget", "0"])
        with self.assertRaises(ArgumentError) as ctx:
            validate_args(args)
        self.assertIn("positive integer", str(ctx.exception))

    def test_empty_task(self):
        """Empty task should raise ArgumentError."""
        args = parse_args(["--path", ".", "--task", "", "--budget", "100"])
        with self.assertRaises(ArgumentError) as ctx:
            validate_args(args)
        self.assertIn("--task", str(ctx.exception))

    def test_whitespace_task(self):
        """Whitespace-only task should raise ArgumentError."""
        args = parse_args(["--path", ".", "--task", "   ", "--budget", "100"])
        with self.assertRaises(ArgumentError):
            validate_args(args)

    def test_nonexistent_path(self):
        """Non-existent path should raise PathError."""
        args = parse_args(["--path", "/nonexistent/path/that/does/not/exist", "--task", "test", "--budget", "100"])
        with self.assertRaises(PathError) as ctx:
            validate_args(args)
        self.assertIn("path not found", str(ctx.exception))

    def test_file_path_not_directory(self):
        """File path (not directory) should raise PathError."""
        args = parse_args(["--path", str(Path(__file__)), "--task", "test", "--budget", "100"])
        with self.assertRaises(PathError) as ctx:
            validate_args(args)
        self.assertIn("not a directory", str(ctx.exception))


class TestMain(unittest.TestCase):
    """Test main function."""

    def test_no_args(self):
        """No arguments should return exit 1."""
        result = main([])
        self.assertEqual(result, 1)

    def test_valid_args(self):
        """Valid arguments should return exit 0."""
        result = main(["--path", ".", "--task", "test", "--budget", "100"])
        self.assertEqual(result, 0)

    def test_invalid_path(self):
        """Invalid path should return exit 2."""
        result = main(["--path", "/nonexistent", "--task", "test", "--budget", "100"])
        self.assertEqual(result, 2)

    def test_negative_budget(self):
        """Negative budget should return exit 1."""
        result = main(["--path", ".", "--task", "test", "--budget", "-50"])
        self.assertEqual(result, 1)

    def test_empty_task(self):
        """Empty task should return exit 1."""
        result = main(["--path", ".", "--task", "", "--budget", "100"])
        self.assertEqual(result, 1)


if __name__ == "__main__":
    unittest.main()
