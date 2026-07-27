"""Tests for ctxpack ranking engine."""

import unittest
from pathlib import Path

from ctxpack.ranker import (
    rank_files, _tokenize, _remove_stop_words, _keyword_overlap,
    _filename_match, _path_relevance, _file_type_bonus, _size_score,
    WEIGHT_KEYWORD, WEIGHT_FILENAME, WEIGHT_PATH, WEIGHT_FILETYPE, WEIGHT_SIZE,
)


class TestTokenize(unittest.TestCase):
    """Test tokenization."""

    def test_basic_tokenize(self):
        """Tokenize basic text."""
        result = _tokenize("Hello, World!")
        self.assertEqual(result, ["hello", "world"])

    def test_numbers(self):
        """Numbers should be included."""
        result = _tokenize("test123 foo456")
        self.assertIn("test123", result)
        self.assertIn("foo456", result)

    def test_empty_string(self):
        """Empty string should return empty list."""
        result = _tokenize("")
        self.assertEqual(result, [])

    def test_special_characters(self):
        """Special characters should be split."""
        result = _tokenize("foo-bar_baz.qux")
        self.assertEqual(len(result), 4)

    def test_lowercase(self):
        """All words should be lowercase."""
        result = _tokenize("FOO bar Baz")
        self.assertEqual(result, ["foo", "bar", "baz"])


class TestRemoveStopWords(unittest.TestCase):
    """Test stop word removal."""

    def test_remove_common_words(self):
        """Common stop words should be removed."""
        words = ["the", "quick", "brown", "fox", "is", "fast"]
        result = _remove_stop_words(words)
        self.assertEqual(result, ["quick", "brown", "fox", "fast"])

    def test_all_stop_words(self):
        """All stop words should return empty list."""
        words = ["the", "is", "a", "an", "in", "on", "at"]
        result = _remove_stop_words(words)
        self.assertEqual(result, [])

    def test_no_stop_words(self):
        """No stop words should return all words."""
        words = ["python", "testing", "module"]
        result = _remove_stop_words(words)
        self.assertEqual(result, ["python", "testing", "module"])


class TestKeywordOverlap(unittest.TestCase):
    """Test keyword overlap scoring."""

    def test_perfect_match(self):
        """All task words in content should give score 1.0."""
        score = _keyword_overlap(["add", "module"], "add tests to module")
        self.assertEqual(score, 1.0)

    def test_no_match(self):
        """No task words in content should give score 0.0."""
        score = _keyword_overlap(["test", "add"], "hello world foo bar")
        self.assertEqual(score, 0.0)

    def test_partial_match(self):
        """Partial match should give proportional score."""
        score = _keyword_overlap(["a", "b", "c"], "a x b y")
        self.assertAlmostEqual(score, 2.0 / 3.0)

    def test_empty_task_words(self):
        """Empty task words should give score 0.0."""
        score = _keyword_overlap([], "some content")
        self.assertEqual(score, 0.0)


class TestFilenameMatch(unittest.TestCase):
    """Test filename match scoring."""

    def test_perfect_filename_match(self):
        """Task word in filename should score 1.0."""
        score = _filename_match(["test"], Path("test_main.py"))
        self.assertEqual(score, 1.0)

    def test_no_filename_match(self):
        """No task word in filename should score 0.0."""
        score = _filename_match(["auth"], Path("utils.py"))
        self.assertEqual(score, 0.0)

    def test_partial_filename_match(self):
        """Partial match should give proportional score."""
        score = _filename_match(["auth", "login"], Path("auth_handler.py"))
        self.assertAlmostEqual(score, 0.5)


class TestPathRelevance(unittest.TestCase):
    """Test path relevance scoring."""

    def test_perfect_path_match(self):
        """Task word in path should score 1.0."""
        score = _path_relevance(["auth"], Path("src/auth/login.py"))
        self.assertEqual(score, 1.0)

    def test_no_path_match(self):
        """No task word in path should score 0.0."""
        score = _path_relevance(["auth"], Path("src/utils/helpers.py"))
        self.assertEqual(score, 0.0)


class TestFileTypeBonus(unittest.TestCase):
    """Test file type bonus scoring."""

    def test_python_source(self):
        """Python source should get 1.0."""
        score = _file_type_bonus(Path("main.py"))
        self.assertEqual(score, 1.0)

    def test_javascript_source(self):
        """JavaScript source should get 1.0."""
        score = _file_type_bonus(Path("app.js"))
        self.assertEqual(score, 1.0)

    def test_markdown(self):
        """Markdown should get 0.6."""
        score = _file_type_bonus(Path("README.md"))
        self.assertEqual(score, 0.6)

    def test_json(self):
        """JSON should get 0.6."""
        score = _file_type_bonus(Path("config.json"))
        self.assertEqual(score, 0.6)

    def test_html(self):
        """HTML should get 0.5."""
        score = _file_type_bonus(Path("index.html"))
        self.assertEqual(score, 0.5)

    def test_shell_script(self):
        """Shell script should get 0.4."""
        score = _file_type_bonus(Path("deploy.sh"))
        self.assertEqual(score, 0.4)

    def test_gitignore(self):
        """.gitignore should get 0.3."""
        score = _file_type_bonus(Path(".gitignore"))
        self.assertEqual(score, 0.3)

    def test_unknown_extension(self):
        """Unknown extension should get 0.2."""
        score = _file_type_bonus(Path("file.xyz"))
        self.assertEqual(score, 0.2)


class TestSizeScore(unittest.TestCase):
    """Test size scoring."""

    def test_small_file(self):
        """Very small file should get 1.0."""
        score = _size_score(50)
        self.assertEqual(score, 1.0)

    def test_large_file(self):
        """Very large file should get 0.0."""
        score = _size_score(10000)
        self.assertEqual(score, 0.0)

    def test_medium_file(self):
        """Medium file should interpolate linearly."""
        score = _size_score(2500)
        self.assertAlmostEqual(score, 0.5)


class TestRankFiles(unittest.TestCase):
    """Test main ranking function."""

    def setUp(self):
        """Set up test data."""
        self.files = [
            (Path("src/auth/login.py"), "def login(user, password): authenticate user", 200),
            (Path("tests/test_auth.py"), "def test_login(): assert login works", 150),
            (Path("README.md"), "This project handles user authentication", 300),
            (Path("src/utils/helpers.py"), "def helper(): return random stuff", 100),
            (Path("package.json"), '{"name": "auth-app"}', 50),
        ]

    def test_auth_files_ranked_higher(self):
        """Files with 'auth' content should rank higher."""
        ranked = rank_files("authentication login", self.files)
        # The test_auth.py and login.py should be in top 3
        top_paths = [str(r.path) for r in ranked[:3]]
        self.assertTrue(
            any("auth" in p for p in top_paths),
            f"Expected auth-related files in top 3, got: {top_paths}"
        )

    def test_all_files_ranked(self):
        """All files should be ranked."""
        ranked = rank_files("test", self.files)
        self.assertEqual(len(ranked), 5)

    def test_scores_between_0_and_1(self):
        """All scores should be in [0.0, 1.0]."""
        ranked = rank_files("test", self.files)
        for r in ranked:
            self.assertGreaterEqual(r.score, 0.0)
            self.assertLessEqual(r.score, 1.0)

    def test_rank_positions(self):
        """Rank positions should be sequential starting from 1."""
        ranked = rank_files("test", self.files)
        for i, r in enumerate(ranked):
            self.assertEqual(r.rank, i + 1)

    def test_deterministic_ranking(self):
        """Same input should produce identical ranking."""
        ranked1 = rank_files("test", self.files)
        ranked2 = rank_files("test", self.files)
        self.assertEqual(
            [(r.path, r.score) for r in ranked1],
            [(r.path, r.score) for r in ranked2],
        )

    def test_empty_task(self):
        """Empty task should produce scores based only on type and size."""
        ranked = rank_files("", self.files)
        # With no task words, keyword/filename/path scores are 0.
        # Ranking is determined by type bonus and size score only.
        # All scores should be non-negative.
        for r in ranked:
            self.assertGreaterEqual(r.score, 0.0)
            self.assertLessEqual(r.score, 1.0)
        # Determinism check
        ranked2 = rank_files("", self.files)
        self.assertEqual(
            [(r.path, r.score) for r in ranked],
            [(r.path, r.score) for r in ranked2],
        )

    def test_tiebreaking_by_path(self):
        """Files with same score should be sorted by path."""
        # Create files with identical content
        files = [
            (Path("b.txt"), "same content", 10),
            (Path("a.txt"), "same content", 10),
        ]
        ranked = rank_files("same", files)
        self.assertEqual(ranked[0].path, Path("a.txt"))
        self.assertEqual(ranked[1].path, Path("b.txt"))

    def test_weights_sum_to_one(self):
        """Weights should sum to 1.0."""
        total = WEIGHT_KEYWORD + WEIGHT_FILENAME + WEIGHT_PATH + WEIGHT_FILETYPE + WEIGHT_SIZE
        self.assertAlmostEqual(total, 1.0)


if __name__ == "__main__":
    unittest.main()
