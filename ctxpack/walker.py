"""Filesystem traversal module for ctxpack.

Recursively discovers all files in a directory tree with deterministic
sorting and symlink cycle detection.
"""

from pathlib import Path


def walk_files(root: Path) -> list[Path]:
    """Recursively walk a directory and return all file paths.

    Args:
        root: Root directory to walk.

    Returns:
        Sorted list of relative file paths.

    Note:
        - Results are sorted alphabetically for deterministic output.
        - Symlink cycles are detected and skipped.
        - Permission errors are silently skipped.
    """
    if not root.exists() or not root.is_dir():
        return []
    files: list[Path] = []
    _walk_recursive(root, root, files, set())
    return sorted(files)


def _walk_recursive(
    root: Path,
    current: Path,
    files: list[Path],
    seen_resolved: set[Path],
) -> None:
    """Recursively walk a directory, collecting files.

    Args:
        root: Original root directory (for computing relative paths).
        current: Current directory being walked.
        files: List to append discovered files to.
        seen_resolved: Set of resolved paths already visited (cycle detection).
    """
    try:
        entries = sorted(current.iterdir(), key=lambda p: p.name)
    except PermissionError:
        return

    for entry in entries:
        try:
            if entry.is_symlink():
                resolved = entry.resolve()
                if resolved in seen_resolved:
                    continue
                seen_resolved.add(resolved)
                if resolved.is_dir():
                    _walk_recursive(root, resolved, files, seen_resolved)
                elif resolved.is_file():
                    files.append(entry.relative_to(root))
            elif entry.is_dir():
                _walk_recursive(root, entry, files, seen_resolved)
            elif entry.is_file():
                files.append(entry.relative_to(root))
        except PermissionError:
            continue
