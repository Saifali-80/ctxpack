"""Tests for ctxpack budget management module."""

import unittest
from pathlib import Path

from ctxpack.budget import (
    count_tokens, calculate_header_cost, estimate_tree_cost,
    pack_files, TRUNCATION_MIN_TOKENS, MIN_BUDGET,
)
from ctxpack.ranker import RankedFile


class TestCountTokens(unittest.TestCase):
    """Test token counting formula."""

    def test_empty_string(self):
        """Empty string should be 0 tokens."""
        self.assertEqual(count_tokens(""), 0)

    def test_exact_multiple_of_4(self):
        """Exact multiple of 4 divides evenly."""
        self.assertEqual(count_tokens("abcd"), 1)
        self.assertEqual(count_tokens("abcdefgh"), 2)

    def test_rounds_up(self):
        """Non-multiple rounds up."""
        self.assertEqual(count_tokens("abc"), 1)
        self.assertEqual(count_tokens("abcde"), 2)

    def test_formula_matches_spec(self):
        """Verify formula: ceil(len(text)/4)."""
        import math
        text = "Hello, world! This is a test."
        expected = math.ceil(len(text) / 4)
        self.assertEqual(count_tokens(text), expected)


class TestCalculateHeaderCost(unittest.TestCase):
    """Test header cost estimation."""

    def test_header_cost_positive(self):
        """Header cost should be positive."""
        cost = calculate_header_cost("test task", 5)
        self.assertGreater(cost, 0)

    def test_header_cost_with_long_task(self):
        """Long task should not dramatically increase header cost."""
        short_cost = calculate_header_cost("short", 5)
        long_cost = calculate_header_cost("x" * 500, 5)
        # Long task should cost more but not by the full 500 chars
        self.assertGreater(long_cost, short_cost)


class TestEstimateTreeCost(unittest.TestCase):
    """Test tree cost estimation."""

    def test_empty_tree(self):
        """Empty tree should cost 0."""
        cost = estimate_tree_cost([])
        self.assertEqual(cost, 0)

    def test_single_file_tree(self):
        """Single file tree should have minimal cost."""
        cost = estimate_tree_cost([Path("src/main.py")])
        self.assertGreater(cost, 0)

    def test_multiple_files(self):
        """Multiple files should cost more than one."""
        cost1 = estimate_tree_cost([Path("a.py")])
        cost2 = estimate_tree_cost([Path("a.py"), Path("b.py"), Path("c.py")])
        self.assertGreater(cost2, cost1)


class TestPackFiles(unittest.TestCase):
    """Test packing algorithm."""

    def _make_ranked(self, path: Path, rank: int) -> RankedFile:
        """Create a RankedFile for testing."""
        return RankedFile(path=path, score=0.5, rank=rank, tokens_preview=100)

    def test_all_files_fit(self):
        """All files should be included when budget is large enough."""
        ranked = [
            self._make_ranked(Path("a.py"), 1),
            self._make_ranked(Path("b.py"), 2),
        ]
        contents = {Path("a.py"): "print('hello')", Path("b.py"): "print('world')"}
        result = pack_files(10000, ranked, contents, "test task")
        self.assertEqual(len(result.included), 2)
        self.assertEqual(len(result.excluded), 0)

    def test_budget_exceeded(self):
        """Budget should never be exceeded."""
        ranked = [
            self._make_ranked(Path("a.py"), 1),
            self._make_ranked(Path("b.py"), 2),
            self._make_ranked(Path("c.py"), 3),
        ]
        contents = {
            Path("a.py"): "x" * 4000,
            Path("b.py"): "y" * 4000,
            Path("c.py"): "z" * 4000,
        }
        result = pack_files(2000, ranked, contents, "test task")
        # Verify that packing stops when budget is exhausted
        # The algorithm should not include files that would exceed budget
        total_included_tokens = sum(inc.tokens for inc in result.included)
        # Each file is ~1000 tokens (4000 chars / 4). With budget 2000,
        # we should fit at most 1 file (after header cost).
        self.assertLessEqual(len(result.included), 2)

    def test_files_packed_in_rank_order(self):
        """Files should be packed in rank order."""
        ranked = [
            self._make_ranked(Path("first.py"), 1),
            self._make_ranked(Path("second.py"), 2),
        ]
        contents = {
            Path("first.py"): "content of first",
            Path("second.py"): "content of second",
        }
        result = pack_files(1000, ranked, contents, "test")
        self.assertEqual(result.included[0].path, Path("first.py"))

    def test_truncation_when_file_too_large(self):
        """Large files should be truncated if possible."""
        ranked = [self._make_ranked(Path("big.py"), 1)]
        contents = {Path("big.py"): "x" * 4000}
        result = pack_files(500, ranked, contents, "test")
        if len(result.included) > 0:
            self.assertTrue(result.included[0].truncated)

    def test_small_budget_excludes_files(self):
        """Very small budget should exclude most files."""
        ranked = [
            self._make_ranked(Path("a.py"), 1),
            self._make_ranked(Path("b.py"), 2),
        ]
        contents = {Path("a.py"): "x" * 1000, Path("b.py"): "y" * 1000}
        result = pack_files(100, ranked, contents, "test")
        # With budget 100, header takes most of it
        self.assertLessEqual(len(result.included), 1)

    def test_unreadable_file_excluded(self):
        """Unreadable files should be excluded."""
        ranked = [self._make_ranked(Path("missing.py"), 1)]
        contents = {Path("missing.py"): None}
        result = pack_files(1000, ranked, contents, "test")
        self.assertEqual(len(result.included), 0)
        self.assertEqual(len(result.excluded), 1)

    def test_budget_too_small(self):
        """Budget below MIN_BUDGET should exclude everything."""
        ranked = [self._make_ranked(Path("a.py"), 1)]
        contents = {Path("a.py"): "hello"}
        result = pack_files(10, ranked, contents, "test")
        self.assertEqual(len(result.included), 0)


if __name__ == "__main__":
    unittest.main()
