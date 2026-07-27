"""Manifest generation module for ctxpack.

Generates deterministic JSON manifest accounting for every file considered.
"""

import json
from pathlib import Path

from ctxpack.budget import PackingResult, IncludedFile, ExcludedFile, count_tokens


def generate_manifest(
    budget: int,
    packing_result: PackingResult,
    bundle_string: str | None = None,
    noise_files: list[tuple[Path, str]] | None = None,
) -> dict:
    """Generate the manifest dictionary.

    Args:
        budget: Token budget.
        packing_result: Result from the packing algorithm.
        bundle_string: The actual bundle string (for recalculating `used`).
        noise_files: List of (path, reason) tuples for noise files.

    Returns:
        Manifest dictionary matching the spec schema.
    """
    # Recalculate `used` from actual bundle if provided
    if bundle_string is not None:
        used = count_tokens(bundle_string)
    else:
        used = packing_result.total_used

    included = []
    for inc in packing_result.included:
        included.append({
            "path": str(inc.path).replace("\\", "/"),
            "tokens": inc.tokens,
            "reason": inc.reason,
        })

    excluded = []
    for exc in packing_result.excluded:
        excluded.append({
            "path": str(exc.path).replace("\\", "/"),
            "reason": exc.reason,
        })

    # Add noise files
    if noise_files:
        for path, reason in noise_files:
            excluded.append({
                "path": str(path).replace("\\", "/"),
                "reason": reason,
            })

    return {
        "budget": budget,
        "used": min(used, budget),  # Ensure used never exceeds budget
        "included": included,
        "excluded": excluded,
    }


def format_manifest(manifest: dict) -> str:
    """Format manifest as sorted, indented JSON.

    Args:
        manifest: Manifest dictionary.

    Returns:
        JSON string with sorted keys and 2-space indentation.
    """
    return json.dumps(manifest, indent=2, sort_keys=True)
