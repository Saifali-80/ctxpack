"""Tests for ctxpack noise detection module."""

import unittest
from pathlib import Path

from ctxpack.noise import is_noise


class TestIsNoise(unittest.TestCase):
    """Test noise detection."""

    # --- Noise directories ---

    def test_git_directory(self):
        """'.git/' directory should be noise."""
        is_noisy, reason = is_noise(Path(".git/config"))
        self.assertTrue(is_noisy)
        self.assertIn(".git", reason)

    def test_node_modules(self):
        """'node_modules/' directory should be noise."""
        is_noisy, reason = is_noise(Path("node_modules/package/index.js"))
        self.assertTrue(is_noisy)
        self.assertIn("node_modules", reason)

    def test_pycache(self):
        """'__pycache__/' directory should be noise."""
        is_noisy, reason = is_noise(Path("__pycache__/module.cpython-312.pyc"))
        self.assertTrue(is_noisy)
        self.assertIn("__pycache__", reason)

    def test_venv(self):
        """'venv/' directory should be noise."""
        is_noisy, reason = is_noise(Path("venv/lib/python3.12/site.py"))
        self.assertTrue(is_noisy)
        self.assertIn("venv", reason)

    def test_build_directory(self):
        """'build/' directory should be noise."""
        is_noisy, reason = is_noise(Path("build/output.js"))
        self.assertTrue(is_noisy)
        self.assertIn("build", reason)

    # --- Noise extensions ---

    def test_pyc_extension(self):
        """'.pyc' extension should be noise."""
        is_noisy, reason = is_noise(Path("module.pyc"))
        self.assertTrue(is_noisy)
        self.assertIn(".pyc", reason)

    def test_class_extension(self):
        """'.class' extension should be noise."""
        is_noisy, reason = is_noise(Path("Main.class"))
        self.assertTrue(is_noisy)
        self.assertIn(".class", reason)

    def test_min_js(self):
        """'.min.js' should be noise."""
        is_noisy, reason = is_noise(Path("bundle.min.js"))
        self.assertTrue(is_noisy)
        self.assertIn(".min.js", reason)

    def test_map_extension(self):
        """'.map' extension should be noise."""
        is_noisy, reason = is_noise(Path("bundle.js.map"))
        self.assertTrue(is_noisy)
        self.assertIn(".map", reason)

    def test_image_extension(self):
        """'.png' extension should be noise."""
        is_noisy, reason = is_noise(Path("logo.png"))
        self.assertTrue(is_noisy)
        self.assertIn(".png", reason)

    def test_archive_extension(self):
        """'.zip' extension should be noise."""
        is_noisy, reason = is_noise(Path("backup.zip"))
        self.assertTrue(is_noisy)
        self.assertIn(".zip", reason)

    # --- Noise filenames ---

    def test_package_lock(self):
        """'package-lock.json' should be noise."""
        is_noisy, reason = is_noise(Path("package-lock.json"))
        self.assertTrue(is_noisy)
        self.assertIn("lockfile", reason)

    def test_yarn_lock(self):
        """'yarn.lock' should be noise."""
        is_noisy, reason = is_noise(Path("yarn.lock"))
        self.assertTrue(is_noisy)
        self.assertIn("lockfile", reason)

    # --- Size-based noise ---

    def test_large_file(self):
        """File > 100KB should be noise."""
        is_noisy, reason = is_noise(Path("generated.py"), size=150_000)
        self.assertTrue(is_noisy)
        self.assertIn("file size", reason)

    def test_small_file_not_noise_by_size(self):
        """File < 100KB should not be noise by size."""
        is_noisy, _ = is_noise(Path("small.py"), size=50_000)
        self.assertFalse(is_noisy)

    # --- Clean files (not noise) ---

    def test_python_source_not_noise(self):
        """'.py' source file should not be noise."""
        is_noisy, _ = is_noise(Path("src/main.py"))
        self.assertFalse(is_noisy)

    def test_readme_not_noise(self):
        """'README.md' should not be noise."""
        is_noisy, _ = is_noise(Path("README.md"))
        self.assertFalse(is_noisy)

    def test_test_file_not_noise(self):
        """Test file should not be noise."""
        is_noisy, _ = is_noise(Path("tests/test_main.py"))
        self.assertFalse(is_noisy)

    def test_config_file_not_noise(self):
        """Config file should not be noise."""
        is_noisy, _ = is_noise(Path("setup.py"))
        self.assertFalse(is_noisy)

    def test_nested_source_not_noise(self):
        """Deeply nested source file should not be noise."""
        is_noisy, _ = is_noise(Path("src/core/engine/parser.py"))
        self.assertFalse(is_noisy)


if __name__ == "__main__":
    unittest.main()
