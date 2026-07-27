"""Bundle generation module for ctxpack.

Generates markdown output containing the header, project tree,
and file content sections.
"""

from pathlib import Path

from ctxpack.budget import IncludedFile, count_tokens


def generate_bundle(
    task: str,
    budget: int,
    included: list[IncludedFile],
) -> str:
    """Generate the complete markdown bundle.

    Args:
        task: Task description.
        budget: Token budget.
        included: List of included files with content.

    Returns:
        Complete markdown bundle string.
    """
    parts: list[str] = []

    # Header
    parts.append(_generate_header(task, budget, len(included)))

    # Project tree (if we can afford it)
    included_paths = [inc.path for inc in included]
    tree = _generate_tree(included_paths)
    tree_cost = count_tokens(tree)

    # Reserve space for file sections (conservative estimate)
    # We'll include the tree if it fits in the first 20% of remaining budget
    if budget > 500 and tree_cost < budget * 0.2:
        parts.append(tree)

    # File sections
    for inc in included:
        parts.append(_generate_file_section(inc.path, inc.content, inc.truncated))

    return "\n".join(parts)


def _generate_header(task: str, budget: int, file_count: int) -> str:
    """Generate the bundle header.

    Args:
        task: Task description.
        budget: Token budget.
        file_count: Number of included files.

    Returns:
        Header markdown string.
    """
    task_display = task[:200]
    return (
        f"# Context Bundle\n"
        f"\n"
        f"**Task:** {task_display}\n"
        f"**Budget:** {budget} tokens\n"
        f"**Files included:** {file_count}\n"
    )


def _generate_tree(included_paths: list[Path]) -> str:
    """Generate ASCII project tree of included files.

    Args:
        included_paths: List of included file paths.

    Returns:
        Tree markdown string.
    """
    if not included_paths:
        return ""

    lines = ["\n---\n", "## Project Structure\n", "```"]

    sorted_paths = sorted(included_paths)
    prev_parts: list[str] = []

    for p in sorted_paths:
        parts = p.parts
        # Find where the path diverges from previous
        depth = 0
        while depth < len(prev_parts) and depth < len(parts) and prev_parts[depth] == parts[depth]:
            depth += 1

        # Print new directories
        for i in range(depth, len(parts) - 1):
            indent = "  " * i
            lines.append(f"{indent}{parts[i]}/")

        # Print file
        indent = "  " * (len(parts) - 1)
        lines.append(f"{indent}{parts[-1]}")

        prev_parts = list(parts)

    lines.append("```")
    return "\n".join(lines)


def _generate_file_section(path: Path, content: str, truncated: bool) -> str:
    """Generate a single file section.

    Args:
        path: Relative file path.
        content: File content (possibly truncated).
        truncated: Whether content was truncated.

    Returns:
        File section markdown string.
    """
    return         f"\n---\n\n## File: {str(path).replace(chr(92), '/')}\n\n{content}"
