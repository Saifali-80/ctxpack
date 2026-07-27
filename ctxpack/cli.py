"""Command-line interface for ctxpack.

Handles argument parsing, validation, exit codes, and pipeline orchestration.
"""

import argparse
import sys
from pathlib import Path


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

    Raises:
        SystemExit: On invalid flag usage (exit code 2 from argparse).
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
    # Validate budget
    if args.budget < 1:
        raise ArgumentError(f"invalid --budget: {args.budget} — must be a positive integer")

    # Validate task
    if not args.task or not args.task.strip():
        raise ArgumentError("missing required argument: --task")

    # Validate path exists
    path = Path(args.path)
    if not path.exists():
        raise PathError(f"path not found: {args.path}")

    if not path.is_dir():
        raise PathError(f"not a directory: {args.path}")

    # Validate path is readable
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


def main(argv: list[str] | None = None) -> int:
    """Main entry point for ctxpack CLI.

    Args:
        argv: Command-line arguments. If None, uses sys.argv[1:].

    Returns:
        Exit code (0 = success, 1 = invalid arguments, 2 = path error).
    """
    if argv is None:
        argv = sys.argv[1:]

    # Check for required arguments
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

    # Pipeline placeholder — will be wired in Milestone 8
    print(f"ctxpack: ready to pack '{args.path}' with task '{args.task[:50]}...' (budget: {args.budget} tokens)", file=sys.stderr)

    return 0
