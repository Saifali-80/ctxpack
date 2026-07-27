"""Noise detection module for ctxpack.

Identifies files unlikely to be relevant to the task based on path patterns,
file extensions, and file size. Pure path/size-based — no content reading.
"""

from pathlib import Path


# Directories that are always noise
NOISE_DIRECTORIES: frozenset[str] = frozenset({
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    ".env",
    "build",
    "dist",
    "out",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
    ".coverage",
    "htmlcov",
    ".eggs",
    "eggs",
    ".idea",
    ".vscode",
    "__snapshots__",
})

# File extensions that are always noise
NOISE_EXTENSIONS: frozenset[str] = frozenset({
    # Compiled binaries
    ".pyc", ".pyo", ".class", ".o", ".so", ".dll", ".exe", ".bin",
    # Minified/compressed
    ".min.js", ".min.css",
    # Source maps
    ".map",
    # Images
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".bmp", ".webp",
    ".tiff", ".tif",
    # Archives
    ".zip", ".tar", ".gz", ".rar", ".7z", ".bz2", ".xz",
    # Audio/Video
    ".mp3", ".mp4", ".wav", ".avi", ".mov", ".mkv",
    # Documents
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    # Fonts
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    # Other binary
    ".sqlite", ".db", ".lock",
})

# Filenames that are always noise
NOISE_FILENAMES: frozenset[str] = frozenset({
    "package-lock.json",
    "yarn.lock",
    "Pipfile.lock",
    "poetry.lock",
    "Cargo.lock",
    "composer.lock",
    "Gemfile.lock",
})

# Maximum file size in bytes (100KB)
MAX_FILE_SIZE = 100_000


def is_noise(path: Path, size: int = -1) -> tuple[bool, str]:
    """Check if a file is likely noise based on path and size.

    Args:
        path: Relative file path from root.
        size: File size in bytes. If -1, skip size check.

    Returns:
        Tuple of (is_noise, reason). If not noise, reason is empty string.
    """
    # Check filename (exact match)
    if path.name in NOISE_FILENAMES:
        return True, f"Noise: lockfile '{path.name}' detected"

    # Check path components for noise directories
    for part in path.parts:
        if part in NOISE_DIRECTORIES:
            return True, f"Noise: directory '{part}' detected"

    # Check extension
    ext = path.suffix.lower()
    if ext in NOISE_EXTENSIONS:
        return True, f"Noise: extension '{ext}' detected"

    # Check double extensions (e.g., .min.js)
    if len(path.suffixes) >= 2:
        double_ext = "".join(path.suffixes[-2:]).lower()
        if double_ext in NOISE_EXTENSIONS:
            return True, f"Noise: extension '{double_ext}' detected"

    # Check file size
    if size >= 0 and size > MAX_FILE_SIZE:
        return True, f"Noise: file size {size} bytes exceeds {MAX_FILE_SIZE} bytes"

    return False, ""
