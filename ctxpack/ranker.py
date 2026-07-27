"""Ranking engine for ctxpack.

Scores and ranks files by relevance to the task description using a
weighted multi-signal approach: keyword overlap, filename match,
path relevance, file type bonus, and size score.
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class RankedFile:
    """A file with its relevance score and metadata."""

    path: Path
    """Relative path from root."""
    score: float
    """Weighted relevance score [0.0, 1.0]."""
    rank: int
    """1-indexed rank position."""
    tokens_preview: int
    """Token count of the content preview used for scoring."""


# Signal weights (must sum to 1.0)
WEIGHT_KEYWORD = 0.40
WEIGHT_FILENAME = 0.25
WEIGHT_PATH = 0.15
WEIGHT_FILETYPE = 0.10
WEIGHT_SIZE = 0.10

# Content preview length for scoring
PREVIEW_CHARS = 512

# Stop words to remove from task and content
STOP_WORDS: frozenset[str] = frozenset({
    "the", "a", "an", "is", "are", "was", "were", "in", "on", "at",
    "to", "for", "of", "and", "or", "not", "it", "this", "that",
    "with", "from", "by", "as", "be", "has", "have", "had", "do",
    "does", "did", "will", "would", "could", "should", "may", "might",
    "can", "shall", "must", "need", "i", "me", "my", "we", "our",
    "you", "your", "he", "she", "they", "them", "its", "his", "her",
})

# Source code extensions (highest type bonus)
SOURCE_EXTENSIONS: frozenset[str] = frozenset({
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rs",
    ".c", ".cpp", ".h", ".hpp", ".rb", ".php", ".swift", ".kt",
    ".scala", ".r", ".m", ".mm", ".cs", ".fs", ".vb",
})

# Documentation/config extensions
DOC_EXTENSIONS: frozenset[str] = frozenset({
    ".md", ".txt", ".rst", ".toml", ".yaml", ".yml",
    ".json", ".xml", ".csv", ".ini", ".cfg", ".conf",
})

# Web extensions
WEB_EXTENSIONS: frozenset[str] = frozenset({
    ".html", ".css", ".scss", ".less", ".sass",
})

# Script extensions
SCRIPT_EXTENSIONS: frozenset[str] = frozenset({
    ".sh", ".bash", ".zsh", ".fish", ".bat", ".ps1", ".cmd",
})

# Config/tool files (lower type bonus)
CONFIG_FILENAMES: frozenset[str] = frozenset({
    ".gitignore", ".env", ".editorconfig", "Makefile", "Dockerfile",
    "docker-compose.yml", "docker-compose.yaml", "Vagrantfile",
})


def rank_files(task: str, file_data: list[tuple[Path, str, int]]) -> list[RankedFile]:
    """Rank files by relevance to the task description.

    Args:
        task: Task description text.
        file_data: List of (relative_path, content_preview, preview_tokens).

    Returns:
        List of RankedFile objects sorted by score descending, path ascending.
    """
    task_words = _tokenize_and_filter(task)

    scored: list[tuple[float, Path, int]] = []

    for path, preview, preview_tokens in file_data:
        s_keyword = _keyword_overlap(task_words, preview)
        s_filename = _filename_match(task_words, path)
        s_path = _path_relevance(task_words, path)
        s_type = _file_type_bonus(path)
        s_size = _size_score(preview_tokens)

        total = (
            s_keyword * WEIGHT_KEYWORD
            + s_filename * WEIGHT_FILENAME
            + s_path * WEIGHT_PATH
            + s_type * WEIGHT_FILETYPE
            + s_size * WEIGHT_SIZE
        )

        scored.append((total, path, preview_tokens))

    # Sort by score descending, then path ascending for tiebreaking
    scored.sort(key=lambda x: (-x[0], str(x[1])))

    return [
        RankedFile(path=p, score=s, rank=i + 1, tokens_preview=t)
        for i, (s, p, t) in enumerate(scored)
    ]


def _tokenize_and_filter(text: str) -> list[str]:
    """Tokenize text and remove stop words.

    Args:
        text: Input text.

    Returns:
        List of lowercase words without stop words.
    """
    words = _tokenize(text)
    return _remove_stop_words(words)


def _tokenize(text: str) -> list[str]:
    """Tokenize text into lowercase words.

    Splits on non-alphanumeric characters and converts to lowercase.

    Args:
        text: Input text.

    Returns:
        List of lowercase words.
    """
    import re
    return re.findall(r"[a-z0-9]+", text.lower())


def _remove_stop_words(words: list[str]) -> list[str]:
    """Remove stop words from a list of words.

    Args:
        words: List of lowercase words.

    Returns:
        List of words with stop words removed.
    """
    return [w for w in words if w not in STOP_WORDS]


def _keyword_overlap(task_words: list[str], content: str) -> float:
    """Calculate keyword overlap between task words and content.

    Args:
        task_words: Filtered task words.
        content: File content preview.

    Returns:
        Score in [0.0, 1.0].
    """
    if not task_words:
        return 0.0

    content_words = set(_tokenize(content))
    matches = sum(1 for w in task_words if w in content_words)
    return matches / len(task_words)


def _filename_match(task_words: list[str], path: Path) -> float:
    """Calculate filename match against task words.

    Args:
        task_words: Filtered task words.
        path: File path.

    Returns:
        Score in [0.0, 1.0].
    """
    if not task_words:
        return 0.0

    name_words = set(_tokenize(path.stem))
    matches = sum(1 for w in task_words if w in name_words)
    return matches / len(task_words)


def _path_relevance(task_words: list[str], path: Path) -> float:
    """Calculate path relevance against task words.

    Args:
        task_words: Filtered task words.
        path: File path.

    Returns:
        Score in [0.0, 1.0].
    """
    if not task_words:
        return 0.0

    path_words = set()
    for part in path.parts:
        path_words.update(_tokenize(part))

    matches = sum(1 for w in task_words if w in path_words)
    return matches / len(task_words)


def _file_type_bonus(path: Path) -> float:
    """Calculate file type bonus.

    Source code files get highest bonus, config/doc files get medium,
    scripts get lower, unknown get lowest.

    Args:
        path: File path.

    Returns:
        Score in [0.0, 1.0].
    """
    ext = path.suffix.lower()
    name = path.name.lower()

    if ext in SOURCE_EXTENSIONS:
        return 1.0
    if ext in DOC_EXTENSIONS:
        return 0.6
    if ext in WEB_EXTENSIONS:
        return 0.5
    if ext in SCRIPT_EXTENSIONS:
        return 0.4
    if name in CONFIG_FILENAMES:
        return 0.3
    return 0.2


def _size_score(tokens: int) -> float:
    """Calculate size-based tiebreaker score.

    Smaller files get higher scores. Acts as a tiebreaker when
    relevance scores are equal.

    Args:
        tokens: Token count of the content preview.

    Returns:
        Score in [0.0, 1.0].
    """
    if tokens <= 100:
        return 1.0
    if tokens >= 5000:
        return 0.0
    return 1.0 - (tokens / 5000.0)
