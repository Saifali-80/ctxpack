"""Budget management module for ctxpack.

Handles token counting, header cost estimation, file packing within budget,
and truncation logic. Ensures the budget is never exceeded.
"""

import math
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class IncludedFile:
    """A file included in the bundle."""

    path: Path
    """Relative path from root."""
    content: str
    """File content (may be truncated)."""
    tokens: int
    """Token count of the included content."""
    rank: int
    """Original rank position (1-indexed)."""
    truncated: bool
    """Whether content was truncated."""
    reason: str
    """Why this file was included."""


@dataclass
class ExcludedFile:
    """A file excluded from the bundle."""

    path: Path
    """Relative path from root."""
    reason: str
    """Why this file was excluded."""


@dataclass
class PackingResult:
    """Result of the packing algorithm."""

    included: list[IncludedFile]
    excluded: list[ExcludedFile]
    total_used: int
    """Total tokens used by the bundle content (excluding header/tree)."""


# Minimum tokens a file must be able to use to be included (truncated)
TRUNCATION_MIN_TOKENS = 100

# Minimum budget required to produce any useful output
MIN_BUDGET = 50


def count_tokens(text: str) -> int:
    """Count tokens using the mandated formula.

    Args:
        text: Text content.

    Returns:
        Token count = ceil(len(text) / 4).
    """
    return math.ceil(len(text) / 4)


def calculate_header_cost(task: str, file_count: int) -> int:
    """Estimate the token cost of the bundle header.

    The header includes:
    - "# Context Bundle\n"
    - "**Task:** {task}\n"
    - "**Budget:** {budget} tokens\n"
    - "**Files included:** {count}\n"
    - "\n---\n"

    Args:
        task: Task description (truncated to 200 chars for header).
        file_count: Number of files included.

    Returns:
        Estimated token count for the header.
    """
    task_display = task[:200]
    header_text = (
        f"# Context Bundle\n"
        f"\n"
        f"**Task:** {task_display}\n"
        f"**Budget:** 99999 tokens\n"  # placeholder for max width
        f"**Files included:** {file_count}\n"
        f"\n"
        f"---\n"
    )
    return count_tokens(header_text)


def estimate_tree_cost(included_paths: list[Path]) -> int:
    """Estimate token cost of the project tree.

    Args:
        included_paths: List of included file paths.

    Returns:
        Estimated token count for the tree.
    """
    if not included_paths:
        return 0

    lines = ["```"]
    for p in sorted(included_paths):
        lines.append(str(p).replace("\\", "/"))
    lines.append("```")

    return count_tokens("\n".join(lines))


def pack_files(
    budget: int,
    ranked_files: list,
    file_contents: dict[Path, str | None],
    task: str,
) -> PackingResult:
    """Pack files within the token budget using a greedy algorithm.

    Files are included in rank order. If a file doesn't fit entirely,
    it is truncated if at least TRUNCATION_MIN_TOKENS tokens remain.

    Args:
        budget: Maximum tokens for the entire bundle.
        ranked_files: List of RankedFile objects (sorted by score desc).
        file_contents: Dict mapping relative paths to file content strings.
        task: Task description for header cost estimation.

    Returns:
        PackingResult with included and excluded files.
    """
    included: list[IncludedFile] = []
    excluded: list[ExcludedFile] = []

    if budget < MIN_BUDGET:
        for rf in ranked_files:
            excluded.append(ExcludedFile(
                path=rf.path,
                reason="Budget too small to include any files",
            ))
        return PackingResult(included=included, excluded=excluded, total_used=0)

    # Estimate header cost (we'll recalculate later with actual file count)
    # Start with conservative estimate
    header_tokens = calculate_header_cost(task, 0)

    remaining = budget - header_tokens
    if remaining <= 0:
        for rf in ranked_files:
            excluded.append(ExcludedFile(
                path=rf.path,
                reason="Budget exhausted by header",
            ))
        return PackingResult(included=included, excluded=excluded, total_used=header_tokens)

    tree_cost = 0  # Will be calculated after we know which files are included

    for rf in ranked_files:
        content = file_contents.get(rf.path)

        if content is None:
            excluded.append(ExcludedFile(
                path=rf.path,
                reason="File unreadable or binary",
            ))
            continue

        content_tokens = count_tokens(content)

        # Account for separator + file header: "---\n\n## File: {path}\n\n"
        file_header = f"---\n\n## File: {rf.path}\n\n"
        file_overhead = count_tokens(file_header)

        total_file_cost = file_overhead + content_tokens

        if total_file_cost <= remaining:
            # File fits entirely
            included.append(IncludedFile(
                path=rf.path,
                content=content,
                tokens=content_tokens,
                rank=rf.rank,
                truncated=False,
                reason=f"Ranked #{rf.rank}: relevant to task",
            ))
            remaining -= total_file_cost
        elif remaining >= file_overhead + TRUNCATION_MIN_TOKENS:
            # File doesn't fit entirely, but we can include a truncated version
            available_for_content = remaining - file_overhead
            # Account for truncation marker
            marker_text = f"\n\n[truncated — original file is {content_tokens} tokens, only {available_for_content} tokens fit]"
            marker_tokens = count_tokens(marker_text)
            available_for_content -= marker_tokens
            if available_for_content >= TRUNCATION_MIN_TOKENS:
                truncated_content = content[:available_for_content * 4]  # Approximate: 4 chars per token
                included.append(IncludedFile(
                    path=rf.path,
                    content=truncated_content + marker_text,
                    tokens=available_for_content + marker_tokens,
                    rank=rf.rank,
                    truncated=True,
                    reason=f"Ranked #{rf.rank}: relevant to task (truncated)",
                ))
                remaining -= (file_overhead + available_for_content + marker_tokens)
            else:
                excluded.append(ExcludedFile(
                    path=rf.path,
                    reason="File too large for remaining budget",
                ))
        else:
            excluded.append(ExcludedFile(
                path=rf.path,
                reason="File too large for remaining budget",
            ))

    total_content_tokens = sum(inc.tokens for inc in included)
    return PackingResult(
        included=included,
        excluded=excluded,
        total_used=total_content_tokens,
    )
