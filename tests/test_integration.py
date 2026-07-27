"""Integration tests for ctxpack full pipeline."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from ctxpack.cli import main


class TestIntegration(unittest.TestCase):
    """End-to-end pipeline tests."""

    def setUp(self):
        """Create temporary project directory."""
        self.tmpdir = Path(tempfile.mkdtemp())
        self.outfile = self.tmpdir / "bundle.md"
        self.manifestfile = self.tmpdir / "manifest.json"

        # Create a realistic project structure
        src = self.tmpdir / "src"
        src.mkdir()
        (src / "auth.py").write_text(
            "def login(username, password):\n"
            "    \"\"\"Authenticate a user.\"\"\"\n"
            "    if not username or not password:\n"
            "        raise ValueError('Missing credentials')\n"
            "    return authenticate(username, password)\n"
        )
        (src / "utils.py").write_text(
            "def helper():\n"
            "    return 42\n"
        )

        tests = self.tmpdir / "tests"
        tests.mkdir()
        (tests / "test_auth.py").write_text(
            "def test_login():\n"
            "    assert login('admin', 'pass123') is True\n"
        )

        (self.tmpdir / "README.md").write_text(
            "# My Project\n"
            "This project handles user authentication.\n"
        )
        (self.tmpdir / "requirements.txt").write_text("flask==2.0\n")

    def tearDown(self):
        """Clean up."""
        shutil.rmtree(self.tmpdir)

    def test_full_pipeline_stdout(self):
        """Full pipeline with output to stdout."""
        result = main([
            "--path", str(self.tmpdir),
            "--task", "add authentication tests",
            "--budget", "8000",
        ])
        self.assertEqual(result, 0)

    def test_full_pipeline_to_file(self):
        """Full pipeline with output to file."""
        result = main([
            "--path", str(self.tmpdir),
            "--task", "add authentication tests",
            "--budget", "8000",
            "--out", str(self.outfile),
        ])
        self.assertEqual(result, 0)
        self.assertTrue(self.outfile.exists())
        content = self.outfile.read_text(encoding="utf-8")
        self.assertIn("# Context Bundle", content)
        self.assertIn("auth", content.lower())

    def test_full_pipeline_with_manifest(self):
        """Full pipeline with manifest to file."""
        result = main([
            "--path", str(self.tmpdir),
            "--task", "add tests",
            "--budget", "8000",
            "--out", str(self.outfile),
            "--manifest", str(self.manifestfile),
        ])
        self.assertEqual(result, 0)
        self.assertTrue(self.manifestfile.exists())

        manifest = json.loads(self.manifestfile.read_text(encoding="utf-8"))
        self.assertIn("budget", manifest)
        self.assertIn("used", manifest)
        self.assertIn("included", manifest)
        self.assertIn("excluded", manifest)
        self.assertEqual(manifest["budget"], 8000)
        self.assertLessEqual(manifest["used"], manifest["budget"])

    def test_manifest_accounts_for_all_files(self):
        """Manifest should account for every discovered file."""
        main([
            "--path", str(self.tmpdir),
            "--task", "add tests",
            "--budget", "8000",
            "--out", str(self.outfile),
            "--manifest", str(self.manifestfile),
        ])
        manifest = json.loads(self.manifestfile.read_text(encoding="utf-8"))

        included_count = len(manifest["included"])
        excluded_count = len(manifest["excluded"])
        total = included_count + excluded_count

        # We created 5 files
        self.assertEqual(total, 5)

    def test_budget_never_exceeded(self):
        """Budget should never be exceeded."""
        main([
            "--path", str(self.tmpdir),
            "--task", "add tests",
            "--budget", "500",
            "--out", str(self.outfile),
            "--manifest", str(self.manifestfile),
        ])
        manifest = json.loads(self.manifestfile.read_text(encoding="utf-8"))
        self.assertLessEqual(manifest["used"], manifest["budget"])

    def test_deterministic_output(self):
        """Same command should produce identical output."""
        outfile1 = self.tmpdir.parent / "out1.md"
        manifest1 = self.tmpdir.parent / "m1.json"
        outfile2 = self.tmpdir.parent / "out2.md"
        manifest2 = self.tmpdir.parent / "m2.json"

        try:
            main([
                "--path", str(self.tmpdir),
                "--task", "add tests",
                "--budget", "8000",
                "--out", str(outfile1),
                "--manifest", str(manifest1),
            ])
            main([
                "--path", str(self.tmpdir),
                "--task", "add tests",
                "--budget", "8000",
                "--out", str(outfile2),
                "--manifest", str(manifest2),
            ])

            self.assertEqual(
                outfile1.read_text(encoding="utf-8"),
                outfile2.read_text(encoding="utf-8"),
            )
            self.assertEqual(
                manifest1.read_text(encoding="utf-8"),
                manifest2.read_text(encoding="utf-8"),
            )
        finally:
            for f in [outfile1, manifest1, outfile2, manifest2]:
                f.unlink(missing_ok=True)

    def test_empty_directory(self):
        """Empty directory should produce valid but empty bundle."""
        empty = self.tmpdir / "empty"
        empty.mkdir()
        outfile = empty / "out.md"
        result = main([
            "--path", str(empty),
            "--task", "anything",
            "--budget", "8000",
            "--out", str(outfile),
        ])
        self.assertEqual(result, 0)
        content = outfile.read_text(encoding="utf-8")
        self.assertIn("# Context Bundle", content)

    def test_single_large_file(self):
        """Single file larger than budget should be handled gracefully."""
        large = self.tmpdir / "large.py"
        large.write_text("x" * 20000)
        outfile = self.tmpdir / "out.md"
        result = main([
            "--path", str(self.tmpdir),
            "--task", "read the large file",
            "--budget", "500",
            "--out", str(outfile),
        ])
        self.assertEqual(result, 0)

    def test_binary_files(self):
        """Binary files should be skipped without crashing."""
        binary = self.tmpdir / "image.png"
        binary.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
        outfile = self.tmpdir / "out.md"
        result = main([
            "--path", str(self.tmpdir),
            "--task", "add tests",
            "--budget", "8000",
            "--out", str(outfile),
        ])
        self.assertEqual(result, 0)

    def test_invalid_path(self):
        """Invalid path should return exit 2."""
        result = main([
            "--path", "/nonexistent/path",
            "--task", "test",
            "--budget", "100",
        ])
        self.assertEqual(result, 2)

    def test_invalid_budget(self):
        """Invalid budget should return exit 1."""
        result = main([
            "--path", str(self.tmpdir),
            "--task", "test",
            "--budget", "-100",
        ])
        self.assertEqual(result, 1)

    def test_no_args(self):
        """No arguments should return exit 1."""
        result = main([])
        self.assertEqual(result, 1)

    def test_noisy_files_excluded(self):
        """Noise files should be excluded and documented."""
        # Add noise files
        (self.tmpdir / "node_modules").mkdir()
        (self.tmpdir / "node_modules" / "pkg.js").write_text("module.exports = {}")
        (self.tmpdir / "package-lock.json").write_text('{"lockfileVersion": 1}')

        outfile = self.tmpdir / "out.md"
        manifestfile = self.tmpdir / "m.json"
        main([
            "--path", str(self.tmpdir),
            "--task", "add tests",
            "--budget", "8000",
            "--out", str(outfile),
            "--manifest", str(manifestfile),
        ])

        manifest = json.loads(manifestfile.read_text(encoding="utf-8"))
        excluded_reasons = [e["reason"] for e in manifest["excluded"]]
        self.assertTrue(
            any("noise" in r.lower() or "lockfile" in r.lower() for r in excluded_reasons),
            f"Noise files not excluded: {excluded_reasons}"
        )

    def test_budget_very_small(self):
        """Very small budget should produce minimal output."""
        outfile = self.tmpdir / "out.md"
        result = main([
            "--path", str(self.tmpdir),
            "--task", "test",
            "--budget", "100",
            "--out", str(outfile),
        ])
        self.assertEqual(result, 0)


if __name__ == "__main__":
    unittest.main()
