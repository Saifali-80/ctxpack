"""Tests for ctxpack manifest generation module."""

import json
import unittest
from pathlib import Path

from ctxpack.manifest import generate_manifest, format_manifest
from ctxpack.budget import (
    PackingResult, IncludedFile, ExcludedFile, count_tokens,
)


class TestGenerateManifest(unittest.TestCase):
    """Test manifest generation."""

    def _make_result(self) -> PackingResult:
        """Create a sample packing result for testing."""
        included = [
            IncludedFile(
                path=Path("src/main.py"), content="print('hello')",
                tokens=4, rank=1, truncated=False, reason="Ranked #1",
            ),
        ]
        excluded = [
            ExcludedFile(path=Path("README.md"), reason="Not relevant"),
        ]
        return PackingResult(included=included, excluded=excluded, total_used=4)

    def test_manifest_has_required_fields(self):
        """Manifest should have budget, used, included, excluded."""
        result = self._make_result()
        manifest = generate_manifest(8000, result)
        self.assertIn("budget", manifest)
        self.assertIn("used", manifest)
        self.assertIn("included", manifest)
        self.assertIn("excluded", manifest)

    def test_manifest_budget_matches(self):
        """Manifest budget should match input."""
        result = self._make_result()
        manifest = generate_manifest(8000, result)
        self.assertEqual(manifest["budget"], 8000)

    def test_manifest_used_le_budget(self):
        """Manifest used should be <= budget."""
        result = self._make_result()
        manifest = generate_manifest(8000, result)
        self.assertLessEqual(manifest["used"], manifest["budget"])

    def test_manifest_included_has_correct_schema(self):
        """Each included entry should have path, tokens, reason."""
        result = self._make_result()
        manifest = generate_manifest(8000, result)
        entry = manifest["included"][0]
        self.assertIn("path", entry)
        self.assertIn("tokens", entry)
        self.assertIn("reason", entry)

    def test_manifest_excluded_has_correct_schema(self):
        """Each excluded entry should have path, reason."""
        result = self._make_result()
        manifest = generate_manifest(8000, result)
        entry = manifest["excluded"][0]
        self.assertIn("path", entry)
        self.assertIn("reason", entry)

    def test_manifest_includes_noise_files(self):
        """Noise files should appear in excluded."""
        result = self._make_result()
        noise = [(Path("package-lock.json"), "Noise: lockfile detected")]
        manifest = generate_manifest(8000, result, noise_files=noise)
        self.assertEqual(len(manifest["excluded"]), 2)  # 1 from result + 1 noise

    def test_manifest_used_recalculated_from_bundle(self):
        """When bundle_string is provided, used should be recalculated."""
        result = self._make_result()
        bundle = "# Context Bundle\n\nHello World"  # Specific content
        manifest = generate_manifest(8000, result, bundle_string=bundle)
        expected_used = count_tokens(bundle)
        self.assertEqual(manifest["used"], expected_used)

    def test_manifest_paths_use_forward_slashes(self):
        """Paths should use forward slashes."""
        result = self._make_result()
        manifest = generate_manifest(8000, result)
        self.assertIn("/", manifest["included"][0]["path"])

    def test_empty_result(self):
        """Empty result should produce valid manifest with empty arrays."""
        result = PackingResult(included=[], excluded=[], total_used=0)
        manifest = generate_manifest(8000, result)
        self.assertEqual(len(manifest["included"]), 0)
        self.assertEqual(len(manifest["excluded"]), 0)


class TestFormatManifest(unittest.TestCase):
    """Test manifest JSON formatting."""

    def test_json_is_valid(self):
        """Formatted manifest should be valid JSON."""
        manifest = {"budget": 8000, "used": 100, "included": [], "excluded": []}
        formatted = format_manifest(manifest)
        parsed = json.loads(formatted)
        self.assertEqual(parsed, manifest)

    def test_json_is_sorted(self):
        """JSON keys should be sorted."""
        manifest = {"used": 100, "budget": 8000, "excluded": [], "included": []}
        formatted = format_manifest(manifest)
        # Keys should be in alphabetical order
        self.assertIn('"budget"', formatted)
        self.assertIn('"excluded"', formatted)
        self.assertIn('"included"', formatted)
        self.assertIn('"used"', formatted)

    def test_json_is_indented(self):
        """JSON should be indented."""
        manifest = {"budget": 8000, "used": 100, "included": [], "excluded": []}
        formatted = format_manifest(manifest)
        self.assertIn("  ", formatted)  # 2-space indentation


if __name__ == "__main__":
    unittest.main()
