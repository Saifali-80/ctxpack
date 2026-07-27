# CLAUDE.md — AI Context for `ctxpack`

## Project Overview

`ctxpack` is a Python CLI tool that packs the most relevant files from a project directory into a markdown context bundle within a token budget. It is designed for AI coding assistants that need curated context.

**Core constraint:** Python standard library only. No third-party packages. No network calls.

## Architecture

Pipeline architecture with 8 modules, each with a single responsibility:

```
CLI (cli.py)
  → Walker (walker.py) — discover files
  → Reader (reader.py) — read content + detect binary
  → Noise (noise.py) — filter noise files
  → Ranker (ranker.py) — score by relevance to task
  → Budget (budget.py) — pack within token budget
  → Bundler (bundler.py) — generate markdown output
  → Manifest (manifest.py) — generate JSON accounting
```

All modules communicate through dataclasses. No shared mutable state. No circular dependencies.

## Key Interfaces

```python
# walker.py
def walk_files(root: Path) -> list[Path]

# reader.py
def read_file(path: Path, root: Path) -> FileContent
def read_preview(path: Path, chars: int = 512) -> str
def is_binary(path: Path) -> bool
def count_tokens(text: str) -> int

# noise.py
def is_noise(path: Path, size: int = -1) -> tuple[bool, str]

# ranker.py
def rank_files(task: str, file_data: list[tuple[Path, str, int]]) -> list[RankedFile]

# budget.py
def count_tokens(text: str) -> int
def pack_files(budget: int, ranked_files: list, file_contents: dict, task: str) -> PackingResult

# bundler.py
def generate_bundle(task: str, budget: int, included: list[IncludedFile]) -> str

# manifest.py
def generate_manifest(budget: int, packing_result: PackingResult, bundle_string: str | None = None, noise_files: list | None = None) -> dict
def format_manifest(manifest: dict) -> str
```

## Token Counting Formula

```python
tokens = math.ceil(len(text) / 4)
```

This is mandated by the brief. Every team uses this same formula. No tiktoken. No API calls.

## CLI Contract

```
ctxpack --path <folder> --task "<task>" --budget <int> [--out <file>] [--manifest <file>]
```

Exit codes: 0 = success, 1 = bad arguments, 2 = path error.

## Ranking Weights

| Signal | Weight |
|--------|--------|
| Keyword overlap | 0.40 |
| Filename match | 0.25 |
| Path relevance | 0.15 |
| File type bonus | 0.10 |
| Size tiebreaker | 0.10 |

## Running Tests

```bash
python -m unittest discover -s tests -v
```

163 tests, 2 skipped (Windows symlink privileges).

## Determinism

- Same input always produces byte-identical output
- All lists are sorted (alphabetical by path)
- No randomness, no timestamps, no system-dependent behavior
- JSON output uses `sort_keys=True, indent=2`

## Common Pitfalls

1. **Budget must never be exceeded.** The `used` field is recalculated from the actual bundle string, not estimated.
2. **Paths use forward slashes** in output (even on Windows).
3. **Binary files are detected** by null bytes in the first 8KB.
4. **Truncation** requires at least 100 tokens of remaining budget to include a file.
5. **Noise detection** is path-based only — no content reading for noise checks.

## File Organization

- `ctxpack/` — production code (8 modules)
- `tests/` — test files (8 test modules + 1 integration)
- Root — entry points and documentation

## What NOT to Do

- Do NOT add third-party packages
- Do NOT make network calls
- Do NOT use `random` or `time.time()` for any purpose
- Do NOT use bare `except:` clauses
- Do NOT add comments that restate the code
- Do NOT exceed the token budget
