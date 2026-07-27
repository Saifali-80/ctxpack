"""File reading module for ctxpack.

Reads files as UTF-8 text, detects binary files, handles encoding errors,
and provides content previews for ranking.
"""

import math
from dataclasses import dataclass
from pathlib import Path


@dataclass
class FileContent:
    """Result of reading a file."""

    path: Path
    """Relative path from the root directory."""
    text: str | None
    """File content as string, or None if unreadable."""
    tokens: int
    """Token count of the content."""
    status: str
    """Read status: 'ok', 'binary', 'unreadable', 'encoding_error', 'empty'."""
    error: str | None
    """Error message if status is not 'ok' or 'empty'."""


PREVIEW_CHARS = 512
"""Maximum characters to read for content preview."""

_BINARY_CHECK_SIZE = 8192
"""Bytes to read for binary detection."""


def read_file(path: Path, root: Path) -> FileContent:
    """Read a file as UTF-8 text.

    Args:
        path: Absolute path to the file.
        root: Root directory (for computing relative path).

    Returns:
        FileContent with text, tokens, and status.
    """
    rel_path = path.relative_to(root)

    if not path.exists():
        return FileContent(
            path=rel_path, text=None, tokens=0,
            status="unreadable", error="File does not exist",
        )

    if path.stat().st_size == 0:
        return FileContent(
            path=rel_path, text="", tokens=0, status="empty", error=None,
        )

    if is_binary(path):
        return FileContent(
            path=rel_path, text=None, tokens=0,
            status="binary", error=None,
        )

    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            text = path.read_text(encoding="latin-1")
        except Exception as e:
            return FileContent(
                path=rel_path, text=None, tokens=0,
                status="unreadable", error=str(e),
            )
        return FileContent(
            path=rel_path, text=text, tokens=count_tokens(text),
            status="ok", error=None,
        )
    except Exception as e:
        return FileContent(
            path=rel_path, text=None, tokens=0,
            status="unreadable", error=str(e),
        )

    return FileContent(
        path=rel_path, text=text, tokens=count_tokens(text),
        status="ok", error=None,
    )


def read_preview(path: Path, chars: int = PREVIEW_CHARS) -> str:
    """Read the first N characters of a file for ranking.

    Args:
        path: Absolute path to the file.
        chars: Maximum characters to read.

    Returns:
        First N characters of the file, or empty string on error.
    """
    try:
        if is_binary(path):
            return ""
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read(chars)
    except Exception:
        return ""


def is_binary(path: Path) -> bool:
    """Detect if a file is binary by checking for null bytes.

    Args:
        path: Absolute path to the file.

    Returns:
        True if the file appears to be binary.
    """
    try:
        with open(path, "rb") as f:
            chunk = f.read(_BINARY_CHECK_SIZE)
            return b"\x00" in chunk
    except Exception:
        return True


def count_tokens(text: str) -> int:
    """Count tokens using the mandated formula.

    Args:
        text: Text content.

    Returns:
        Token count = ceil(len(text) / 4).
    """
    return math.ceil(len(text) / 4)
