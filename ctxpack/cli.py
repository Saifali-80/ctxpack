"""Command-line interface for ctxpack.

Handles argument parsing, validation, exit codes, pipeline orchestration,
and output routing.
"""

import argparse
import json
import sys
from pathlib import Path

from ctxpack.walker import walk_files
from ctxpack.reader import read_file, read_preview, count_tokens
from ctxpack.noise import is_noise
from ctxpack.ranker import rank_files, RankedFile, PREVIEW_CHARS
from ctxpack.budget import pack_files, PackingResult
from ctxpack.bundler import generate_bundle
from ctxpack.manifest import generate_manifest, format_manifest


class CliError(Exception):
    """Base exception for CLI errors with an exit code."""

    def __init__(self, message: str, exit_code: int) -> None:
        super().__init__(message)
        self.exit_code = exit_code


class ArgumentError(CliError):
    """Invalid arguments (exit code 1)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, exit_code=1)


class PathError(CliError):
    """Path not found or unreadable (exit code 2)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, exit_code=2)


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse command-line arguments.

    Args:
        argv: Command-line arguments (without program name).

    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(
        prog="ctxpack",
        description="Pack the most relevant files into a context bundle for AI coding assistants.",
    )
    parser.add_argument(
        "--path",
        type=str,
        required=True,
        help="Folder to pack. Required.",
    )
    parser.add_argument(
        "--task",
        type=str,
        required=True,
        help='Free-text description of what the developer is trying to do. Required.',
    )
    parser.add_argument(
        "--budget",
        type=int,
        required=True,
        help="Maximum tokens for the entire bundle. Required.",
    )
    parser.add_argument(
        "--out",
        type=str,
        default=None,
        help="Write bundle to this file. If omitted, write to stdout.",
    )
    parser.add_argument(
        "--manifest",
        type=str,
        default=None,
        help="Write manifest JSON to this file. If omitted, print summary to stderr.",
    )

    return parser.parse_args(argv)


def validate_args(args: argparse.Namespace) -> None:
    """Validate parsed arguments.

    Args:
        args: Parsed arguments namespace.

    Raises:
        ArgumentError: For invalid argument values (exit code 1).
        PathError: For path problems (exit code 2).
    """
    if args.budget < 1:
        raise ArgumentError(f"invalid --budget: {args.budget} — must be a positive integer")

    if not args.task or not args.task.strip():
        raise ArgumentError("missing required argument: --task")

    path = Path(args.path)
    if not path.exists():
        raise PathError(f"path not found: {args.path}")

    if not path.is_dir():
        raise PathError(f"not a directory: {args.path}")

    try:
        list(path.iterdir())
    except PermissionError:
        raise PathError(f"path not readable: {args.path}")


def print_error(message: str) -> None:
    """Print a formatted error message to stderr.

    Args:
        message: Error description.
    """
    print(f"error: {message}", file=sys.stderr)


def run_pipeline(args: argparse.Namespace) -> tuple[str, dict]:
    """Run the full ctxpack pipeline.

    Args:
        args: Validated CLI arguments.

    Returns:
        Tuple of (bundle_string, manifest_dict).
    """
    root = Path(args.path).resolve()

    # Step 1: Walk files
    all_paths = walk_files(root)

    # Step 2: Noise detection and preview reading
    candidate_paths: list[Path] = []
    noise_files: list[tuple[Path, str]] = []

    for p in all_paths:
        abs_path = root / p
        size = abs_path.stat().st_size if abs_path.exists() else 0
        noisy, reason = is_noise(p, size)
        if noisy:
            noise_files.append((p, reason))
        else:
            candidate_paths.append(p)

    # Step 3: Read previews for ranking
    file_data: list[tuple[Path, str, int]] = []
    for p in candidate_paths:
        abs_path = root / p
        preview = read_preview(abs_path, chars=PREVIEW_CHARS)
        tokens = count_tokens(preview)
        file_data.append((p, preview, tokens))

    # Step 4: Rank files
    ranked = rank_files(args.task, file_data)

    # Step 5: Read full content for included files
    file_contents: dict[Path, str | None] = {}
    for rf in ranked:
        abs_path = root / rf.path
        result = read_file(abs_path, root)
        file_contents[rf.path] = result.text

    # Step 6: Pack within budget
    packing_result = pack_files(args.budget, ranked, file_contents, args.task)

    # Step 7: Generate bundle
    bundle = generate_bundle(args.task, args.budget, packing_result.included)

    # Step 8: Generate manifest (recalculate used from actual bundle)
    manifest = generate_manifest(
        args.budget, packing_result,
        bundle_string=bundle,
        noise_files=noise_files,
    )

    return bundle, manifest


def main(argv: list[str] | None = None) -> int:
    """Main entry point for ctxpack CLI.

    Args:
        argv: Command-line arguments. If None, uses sys.argv[1:].

    Returns:
        Exit code (0 = success, 1 = invalid arguments, 2 = path error).
    """
    if argv is None:
        argv = sys.argv[1:]

    if not argv:
        print_error("missing required argument: --path")
        return 1

    try:
        args = parse_args(argv)
    except SystemExit:
        return 2

    try:
        validate_args(args)
    except CliError as e:
        print_error(str(e))
        return e.exit_code

    try:
        bundle, manifest = run_pipeline(args)
    except Exception as e:
        print_error(f"pipeline error: {e}")
        return 1

    # Output bundle
    if args.out:
        try:
            Path(args.out).write_text(bundle, encoding="utf-8")
        except Exception as e:
            print_error(f"failed to write bundle: {e}")
            return 1
    else:
        sys.stdout.write(bundle)

    # Output manifest
    manifest_json = format_manifest(manifest)
    if args.manifest:
        try:
            Path(args.manifest).write_text(manifest_json, encoding="utf-8")
        except Exception as e:
            print_error(f"failed to write manifest: {e}")
            return 1
    else:
        # Print one-line summary to stderr
        print(
            f"Packed {len(manifest['included'])} files ({manifest['used']}/{manifest['budget']} tokens)",
            file=sys.stderr,
        )

    return 0
