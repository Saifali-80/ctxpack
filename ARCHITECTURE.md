# ARCHITECTURE.md — `ctxpack` System Architecture

**Version:** 1.0
**Status:** Approved
**Date:** 2026-07-27

---

## 1. Overview

`ctxpack` is designed as a **pipeline architecture**. Each stage is an independent module that receives data, transforms it, and passes the result to the next stage. This separation ensures that:

- Each module is independently testable.
- Any stage can be replaced without affecting others.
- The curveball (unannounced requirement change at 1:12) can be absorbed by modifying a single stage.

```
CLI Input → Walk → Read → Rank → Noise Filter → Budget Pack → Bundle Output
                                    ↓
                              Manifest Output
```

---

## 2. Folder Structure

```
ctxpack/
├── ctxpack/                    # Main package
│   ├── __init__.py             # Package marker, version string
│   ├── __main__.py             # Entry point: python -m ctxpack
│   ├── cli.py                  # Argument parsing, validation, exit codes
│   ├── walker.py               # Filesystem traversal, file discovery
│   ├── reader.py               # File reading, encoding detection
│   ├── noise.py                # Noise pattern detection
│   ├── ranker.py               # Relevance ranking engine
│   ├── budget.py               # Token counting, budget management
│   ├── bundler.py              # Markdown bundle generation
│   └── manifest.py             # Manifest JSON generation
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_walker.py
│   ├── test_reader.py
│   ├── test_noise.py
│   ├── test_ranker.py
│   ├── test_budget.py
│   ├── test_bundler.py
│   ├── test_manifest.py
│   └── test_integration.py
├── ctxpack.py                  # Top-level entry: python ctxpack.py
├── CONSTITUTION.md             # Engineering principles (Phase 1)
├── SPEC.md                     # Specification (Phase 2)
├── ARCHITECTURE.md             # This file (Phase 3)
├── PLAN.md                     # Development plan (Phase 4)
├── TASKS.md                    # Task breakdown (Phase 5)
├── SKILLS.md                   # Skills mapping (Phase 6)
├── AGENTS.md                   # Sub-agent definitions (Phase 7)
├── CLAUDE.md                   # AI context file
├── PROMPTS.md                  # Key prompts log
├── JOURNAL.md                  # Post-mortem answers
└── README.md                   # User documentation
```

---

## 3. Module Responsibilities

### 3.1 `cli.py` — Command-Line Interface

**Single responsibility:** Parse arguments, validate inputs, orchestrate the pipeline, handle exit codes.

```
Inputs:  sys.argv
Outputs: Exit code (0, 1, 2), triggers pipeline execution
```

| Function | Purpose |
|----------|---------|
| `parse_args(argv) -> Namespace` | Parse CLI arguments using argparse |
| `validate_args(args) -> None` | Validate all arguments, raise on invalid |
| `main(argv) -> int` | Orchestrate the full pipeline, return exit code |
| `print_error(msg) -> None` | Write formatted error to stderr |

### 3.2 `walker.py` — Filesystem Traversal

**Single responsibility:** Recursively discover all files in the target directory.

```
Inputs:  directory path
Outputs: sorted list of Path objects (relative paths)
```

| Function | Purpose |
|----------|---------|
| `walk_files(root: Path) -> list[Path]` | Recursively walk directory, return sorted relative paths |
| `_resolve_symlink(path: Path, seen: set) -> bool` | Detect symlink cycles |

**Key decisions:**
- Uses `os.scandir()` via pathlib for performance.
- Sorts at every level for determinism.
- Detects symlink cycles using a resolved path set.
- Returns relative paths (relative to `--path` root).

### 3.3 `reader.py` — File Reading

**Single responsibility:** Read files, detect encoding, handle failures gracefully.

```
Inputs:  file path
Outputs: FileContent dataclass (text, tokens, status)
```

| Function | Purpose |
|----------|---------|
| `read_file(path: Path) -> FileContent` | Read file as UTF-8, return content or error status |
| `is_binary(path: Path) -> bool` | Detect binary files by reading bytes |
| `read_preview(path: Path, chars: int) -> str` | Read first N characters for ranking |

**Key decisions:**
- Try UTF-8 first, fall back to detection.
- Binary detection: read first 8KB, check for null bytes.
- Never raise exceptions to caller — always return status.
- `FileContent` is a dataclass: `text`, `tokens`, `status`, `error`.

### 3.4 `noise.py` — Noise Detection

**Single responsibility:** Identify files that are unlikely to be relevant.

```
Inputs:  file path, file size
Outputs: (is_noise: bool, reason: str)
```

| Function | Purpose |
|----------|---------|
| `is_noise(path: Path, size: int) -> tuple[bool, str]` | Check if file matches any noise pattern |
| `_check_path_patterns(path: Path) -> tuple[bool, str]` | Check directory/file name patterns |
| `_check_size(size: int) -> tuple[bool, str]` | Check file size threshold |
| `_check_extension(path: Path) -> tuple[bool, str]` | Check file extension |

**Key decisions:**
- Pattern matching uses sets for O(1) lookup.
- Patterns are defined as module-level constants.
- Returns a reason string for the manifest.
- Does NOT read file content — purely path and size based.

### 3.5 `ranker.py` — Relevance Ranking

**Single responsibility:** Score and rank files by relevance to the task description.

```
Inputs:  task description, list of (path, content_preview) tuples
Outputs: sorted list of RankedFile dataclasses
```

| Function | Purpose |
|----------|---------|
| `rank_files(task: str, files: list[FileData]) -> list[RankedFile]` | Score and rank all files |
| `_tokenize(text: str) -> list[str]` | Tokenize text into lowercase words |
| `_remove_stop_words(words: list[str]) -> list[str]` | Remove common stop words |
| `_keyword_overlap(task_words, content) -> float` | Calculate keyword overlap score |
| `_filename_match(task_words, filename) -> float` | Calculate filename match score |
| `_path_relevance(task_words, path) -> float` | Calculate path relevance score |
| `_file_type_bonus(path: Path) -> float` | Calculate file type bonus |
| `_size_score(tokens: int) -> float` | Calculate size-based tiebreaker |

**Key decisions:**
- All scoring functions return floats in [0.0, 1.0].
- Weights are module-level constants: `WEIGHT_KEYWORD = 0.40`, etc.
- Tiebreaking: alphabetical path ascending.
- Stop words list is a frozen set for O(1) lookup.

### 3.6 `budget.py` — Budget Management

**Single responsibility:** Count tokens, manage budget allocation, determine what fits.

```
Inputs:  budget (int), ranked files, file contents
Outputs: packing decisions (included/excluded lists)
```

| Function | Purpose |
|----------|---------|
| `count_tokens(text: str) -> int` | `math.ceil(len(text) / 4)` |
| `calculate_header_cost(task, file_count) -> int` | Estimate header token cost |
| `pack_files(budget, ranked_files, contents) -> PackingResult` | Pack files in rank order within budget |
| `_estimate_tree_cost(included_files) -> int` | Estimate project tree token cost |

**Key decisions:**
- Header cost is calculated first and reserved.
- Packing is greedy: files in rank order, first-fit.
- Truncation: if file does not fit but 100+ tokens remain, truncate with marker.
- Final `used` count is computed from the actual output string, not estimated.

### 3.7 `bundler.py` — Bundle Generation

**Single responsibility:** Generate the markdown bundle from packing results.

```
Inputs:  task, packing result (included files with content)
Outputs: complete bundle string
```

| Function | Purpose |
|----------|---------|
| `generate_bundle(task, budget, included_files) -> str` | Generate complete markdown bundle |
| `_generate_header(task, budget, file_count) -> str` | Generate bundle header |
| `_generate_tree(included_files) -> str` | Generate ASCII project tree |
| `_generate_file_section(path, content, truncated) -> str` | Generate single file section |

**Key decisions:**
- Uses f-strings for clarity.
- File content is included verbatim (no escaping — it is markdown).
- Separators are `---` on their own line.
- If tree cost exceeds remaining budget, omit tree and spend on content.

### 3.8 `manifest.py` — Manifest Generation

**Single responsibility:** Generate the manifest JSON from packing results.

```
Inputs:  budget, packing result, all discovered files
Outputs: manifest dict (serializable to JSON)
```

| Function | Purpose |
|----------|---------|
| `generate_manifest(budget, result, all_files) -> dict` | Generate complete manifest |
| `_format_manifest(manifest) -> str` | Pretty-print JSON with sorted keys |

**Key decisions:**
- JSON output uses `indent=2` and `sort_keys=True` for determinism.
- `used` is calculated from the actual bundle string length, not estimated.
- Included files are ordered by rank (inclusion order).
- Excluded files are ordered alphabetically.

---

## 4. Data Flow

### 4.1 Primary Data Flow

```
                    ┌─────────────┐
                    │   sys.argv   │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   cli.py    │
                    │ parse_args  │
                    │ validate    │
                    └──────┬──────┘
                           │ args
                           ▼
                    ┌─────────────┐
                    │  walker.py  │
                    │ walk_files  │
                    └──────┬──────┘
                           │ list[Path]
                           ▼
                    ┌─────────────┐
                    │  reader.py  │
                    │ read_preview│
                    └──────┬──────┘
                           │ list[FileData]
                           ▼
                    ┌─────────────┐
                    │  noise.py   │
                    │  is_noise   │
                    └──────┬──────┘
                           │ (noise_free, noise_files)
                           ▼
                    ┌─────────────┐
                    │  ranker.py  │
                    │ rank_files  │
                    └──────┬──────┘
                           │ list[RankedFile]
                           ▼
                    ┌─────────────┐
                    │  budget.py  │
                    │  pack_files │
                    └──────┬──────┘
                           │ PackingResult
                           ▼
                    ┌─────────────┐
                    │  bundler.py │
                    │gen_bundle   │
                    └──────┬──────┘
                           │ bundle string
                           ▼
                    ┌─────────────┐
                    │  Output     │
                    │ file/stdout │
                    └─────────────┘
```

### 4.2 Data Structures Between Modules

```python
@dataclass
class FileData:
    path: Path          # Relative path
    size: int           # File size in bytes
    preview: str        # First 512 chars (for ranking)
    tokens: int         # Token count of preview

@dataclass
class RankedFile:
    path: Path          # Relative path
    score: float        # Relevance score [0.0, 1.0]
    rank: int           # 1-indexed rank position
    tokens: int         # Token count of full content

@dataclass
class FileContent:
    path: Path          # Relative path
    text: str | None    # File content (None if unreadable)
    tokens: int         # Token count
    status: str         # "ok", "binary", "unreadable", "encoding_error"
    error: str | None   # Error message if failed

@dataclass
class PackingResult:
    included: list[IncludedFile]   # Files packed into bundle
    excluded: list[ExcludedFile]   # Files not included
    header_tokens: int             # Token cost of header
    tree_tokens: int               # Token cost of project tree
    content_tokens: int            # Token cost of file content
    total_used: int                # Total tokens used

@dataclass
class IncludedFile:
    path: Path          # Relative path
    content: str        # File content (may be truncated)
    tokens: int         # Token count as included
    rank: int           # Original rank position
    truncated: bool     # Whether content was truncated
    reason: str         # Why included

@dataclass
class ExcludedFile:
    path: Path          # Relative path
    reason: str         # Why excluded
```

---

## 5. Error Flow

```
                    ┌─────────────┐
                    │   Any       │
                    │   Module    │
                    └──────┬──────┘
                           │ exception
                           ▼
                    ┌─────────────┐
                    │   cli.py    │
                    │ try/except  │
                    │ print_error │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  sys.stderr │
                    │ error msg   │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ sys.exit(N) │
                    │ N = 1 or 2  │
                    └─────────────┘
```

**Error handling rules:**
1. Modules raise specific exceptions (e.g., `FileNotFoundError`, `ValueError`).
2. `cli.py` catches all exceptions at the top level.
3. `cli.py` formats the error message and prints to stderr.
4. `cli.py` sets the appropriate exit code.
5. No traceback is ever shown to the user.

---

## 6. Pipeline Stages (Detailed)

### 6.1 CLI Pipeline

```
parse_args() → validate_args() → execute_pipeline() → return exit_code
```

1. Parse `sys.argv` with `argparse`.
2. Validate: path exists, is directory, is readable.
3. Validate: budget is positive integer.
4. Validate: task is non-empty string.
5. Execute the packing pipeline.
6. Write output to `--out` (or stdout).
7. Write manifest to `--manifest` (or print summary to stderr).
8. Return 0 on success.

### 6.2 Manifest Pipeline

```
all_files → noise_check → rank → pack → generate_manifest() → JSON
```

1. All discovered files are collected.
2. Each file is classified: noise or candidate.
3. Candidate files are ranked.
4. Top files are packed within budget.
5. Manifest is generated from packing results.
6. Manifest includes every file in exactly one of `included` or `excluded`.

### 6.3 Bundle Generation Pipeline

```
task + budget + packed_files → header + tree + file_sections → bundle_string
```

1. Calculate header cost.
2. Reserve budget for header.
3. Generate tree (if budget allows).
4. Reserve budget for tree.
5. For each included file, generate a section.
6. Concatenate all sections.
7. Return the complete bundle string.

### 6.4 Ranking Pipeline

```
task + file_previews → tokenize → score → sort → ranked_files
```

1. Tokenize the task description.
2. Remove stop words from task tokens.
3. For each file, calculate 5 scores.
4. Compute weighted sum.
5. Sort by score descending, then path ascending.
6. Return ranked list.

### 6.5 Budget Pipeline

```
budget + ranked_files → reserve_header → pack_loop → handle_truncation → result
```

1. Calculate and reserve header cost.
2. Iterate through ranked files.
3. For each file: calculate full cost, check if it fits.
4. If fits: include, deduct cost.
5. If doesn't fit but 100+ tokens remain: truncate, include truncated.
6. If budget exhausted: stop, exclude remaining files.
7. Return packing result.

### 6.6 Noise Detection Pipeline

```
file_path + file_size → path_check → size_check → extension_check → (bool, reason)
```

1. Check directory/file name against known noise patterns.
2. Check file size against threshold.
3. Check file extension against noise extensions.
4. Return (is_noise, reason) tuple.

### 6.7 Token Pipeline

```
text → len() → divide by 4 → ceil() → token_count
```

Single function, pure, deterministic:
```python
def count_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)
```

---

## 7. Class Diagram

```
┌─────────────────────────────────────────────────────────┐
│                        cli.py                           │
│                                                         │
│  parse_args(argv: list[str]) -> Namespace               │
│  validate_args(args: Namespace) -> None                 │
│  main(argv: list[str]) -> int                           │
│  print_error(msg: str) -> None                          │
└─────────────────────────────────────────────────────────┘
                            │
                            │ calls
                            ▼
┌─────────────────────────────────────────────────────────┐
│                       walker.py                         │
│                                                         │
│  walk_files(root: Path) -> list[Path]                   │
│  _resolve_symlink(path: Path, seen: set) -> bool        │
└─────────────────────────────────────────────────────────┘
                            │
                            │ calls
                            ▼
┌─────────────────────────────────────────────────────────┐
│                       reader.py                         │
│                                                         │
│  read_file(path: Path) -> FileContent                   │
│  is_binary(path: Path) -> bool                          │
│  read_preview(path: Path, chars: int) -> str            │
└─────────────────────────────────────────────────────────┘
                            │
                            │ calls
                            ▼
┌─────────────────────────────────────────────────────────┐
│                       noise.py                          │
│                                                         │
│  is_noise(path: Path, size: int) -> (bool, str)         │
│  _check_path_patterns(path: Path) -> (bool, str)        │
│  _check_size(size: int) -> (bool, str)                  │
│  _check_extension(path: Path) -> (bool, str)            │
└─────────────────────────────────────────────────────────┘
                            │
                            │ calls
                            ▼
┌─────────────────────────────────────────────────────────┐
│                       ranker.py                         │
│                                                         │
│  rank_files(task: str, files: list[FileData])           │
│      -> list[RankedFile]                                │
│  _tokenize(text: str) -> list[str]                      │
│  _remove_stop_words(words: list[str]) -> list[str]      │
│  _keyword_overlap(task_words, content) -> float         │
│  _filename_match(task_words, filename) -> float         │
│  _path_relevance(task_words, path) -> float             │
│  _file_type_bonus(path: Path) -> float                  │
│  _size_score(tokens: int) -> float                      │
└─────────────────────────────────────────────────────────┘
                            │
                            │ calls
                            ▼
┌─────────────────────────────────────────────────────────┐
│                       budget.py                         │
│                                                         │
│  count_tokens(text: str) -> int                         │
│  calculate_header_cost(task, file_count) -> int         │
│  pack_files(budget, ranked, contents) -> PackingResult  │
└─────────────────────────────────────────────────────────┘
                            │
                            │ calls
                            ▼
┌─────────────────────────────────────────────────────────┐
│                       bundler.py                        │
│                                                         │
│  generate_bundle(task, budget, included) -> str         │
│  _generate_header(task, budget, count) -> str           │
│  _generate_tree(files) -> str                           │
│  _generate_file_section(path, content, trunc) -> str    │
└─────────────────────────────────────────────────────────┘
                            │
                            │ calls
                            ▼
┌─────────────────────────────────────────────────────────┐
│                      manifest.py                        │
│                                                         │
│  generate_manifest(budget, result, all_files) -> dict   │
│  _format_manifest(manifest) -> str                      │
└─────────────────────────────────────────────────────────┘
```

---

## 8. Module Dependency Graph

```
                    ┌─────────┐
                    │  main   │
                    │(entry)  │
                    └────┬────┘
                         │
                    ┌────▼────┐
                    │   cli   │
                    └────┬────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
     ┌────▼────┐   ┌─────▼─────┐  ┌────▼────┐
     │ walker  │   │  manifest │  │ bundler │
     └────┬────┘   └─────▲─────┘  └────▲────┘
          │              │              │
     ┌────▼────┐   ┌─────┴─────┐  ┌────┴────┐
     │ reader  │   │  budget   │  │ budget  │
     └────┬────┘   └─────▲─────┘  └────▲────┘
          │              │              │
     ┌────▼────┐   ┌─────┴─────┐       │
     │  noise  │   │  ranker   │───────┘
     └─────────┘   └───────────┘
```

**Dependency rules:**
- `cli.py` imports all modules (orchestrator).
- `walker.py` depends on nothing (pure filesystem).
- `reader.py` depends on nothing (pure I/O).
- `noise.py` depends on nothing (pure logic).
- `ranker.py` depends on nothing (pure logic).
- `budget.py` depends on nothing (pure logic).
- `bundler.py` depends on `budget.py` (for `count_tokens`).
- `manifest.py` depends on `budget.py` (for `count_tokens`).

**No circular dependencies.** The dependency graph is a DAG.

---

## 9. Sequence Diagram

### 9.1 Happy Path

```
User          cli.py        walker.py     reader.py     noise.py      ranker.py     budget.py     bundler.py    manifest.py
 │              │              │             │             │             │             │             │             │
 │  ctxpack     │              │             │             │             │             │             │             │
 │  --path X    │              │             │             │             │             │             │             │
 │  --task Y    │              │             │             │             │             │             │             │
 │  --budget Z  │              │             │             │             │             │             │             │
 │─────────────>│              │             │             │             │             │             │             │
 │              │ walk_files(X)│             │             │             │             │             │             │
 │              │─────────────>│             │             │             │             │             │             │
 │              │ list[Path]   │             │             │             │             │             │             │
 │              │<─────────────│             │             │             │             │             │             │
 │              │              │             │             │             │             │             │             │
 │              │ read_preview │             │             │             │             │             │             │
 │              │─────────────────────────>│             │             │             │             │             │
 │              │ list[FileData]           │             │             │             │             │             │
 │              │<─────────────────────────│             │             │             │             │             │
 │              │              │             │             │             │             │             │             │
 │              │ is_noise (for each)       │             │             │             │             │             │
 │              │──────────────────────────────────>│    │             │             │             │             │
 │              │ (bool, reason)            │             │             │             │             │             │
 │              │<──────────────────────────────────│    │             │             │             │             │
 │              │              │             │             │             │             │             │             │
 │              │ rank_files(Y, candidates)  │             │             │             │             │             │
 │              │──────────────────────────────────────────────>│     │             │             │             │
 │              │ list[RankedFile]          │             │             │             │             │             │
 │              │<──────────────────────────────────────────────│     │             │             │             │
 │              │              │             │             │             │             │             │             │
 │              │ pack_files(Z, ranked)      │             │             │             │             │             │
 │              │───────────────────────────────────────────────────────────>│     │             │             │
 │              │ PackingResult             │             │             │             │             │             │
 │              │<───────────────────────────────────────────────────────────│     │             │             │
 │              │              │             │             │             │             │             │             │
 │              │ generate_bundle(...)       │             │             │             │             │             │
 │              │──────────────────────────────────────────────────────────────────────────────>│             │
 │              │ bundle string             │             │             │             │             │             │
 │              │<──────────────────────────────────────────────────────────────────────────────│             │
 │              │              │             │             │             │             │             │             │
 │              │ generate_manifest(...)     │             │             │             │             │             │
 │              │───────────────────────────────────────────────────────────────────────────────────────────>│
 │              │ manifest dict             │             │             │             │             │             │
 │              │<───────────────────────────────────────────────────────────────────────────────────────────│
 │              │              │             │             │             │             │             │             │
 │  output     │              │             │             │             │             │             │             │
 │<─────────────│              │             │             │             │             │             │             │
```

### 9.2 Error Path

```
User          cli.py        walker.py
 │              │              │
 │  ctxpack     │              │
 │  --path /bad │              │
 │─────────────>│              │
 │              │ validate     │
 │              │─────────────>│ path.exists()
 │              │ False        │
 │              │<─────────────│
 │              │              │
 │  stderr:     │              │
 │  "error:     │              │
 │   path not   │              │
 │   found"     │              │
 │<─────────────│              │
 │              │              │
 │  exit(2)     │              │
 │<─────────────│              │
```

---

## 10. Curveball Absorption

The architecture is designed to absorb the unannounced curveball at 1:12. Here is why:

### 10.1 Modular Design

Each pipeline stage is a separate module with a clean interface. If the curveball requires:
- **New ranking logic:** Modify `ranker.py` only.
- **New noise patterns:** Modify `noise.py` only.
- **New output format:** Add a new bundler module, keep existing one.
- **New file handling:** Modify `reader.py` only.
- **New CLI flags:** Modify `cli.py` only.

### 10.2 Dataclass Interfaces

The dataclass interfaces between modules are stable. If the curveball adds a new field (e.g., `priority` level), we add it to the dataclass. Existing code that does not use the field is unaffected.

### 10.3 Pipeline Architecture

The pipeline is linear and composable. If the curveball requires:
- **A new preprocessing step:** Insert before the ranking stage.
- **A new postprocessing step:** Insert after the packing stage.
- **A new output alongside bundle/manifest:** Add a new output module.

### 10.4 No Shared Mutable State

Modules do not share mutable global state. Each module receives inputs and returns outputs. This means the curveball cannot introduce subtle state-corruption bugs between modules.

---

## 11. Performance Architecture

### 11.1 Current Design

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Walk files | O(n) | Single pass with `os.scandir` |
| Read previews | O(n × k) | k = 512 chars, bounded |
| Noise detection | O(n × p) | p = number of patterns, small constant |
| Ranking | O(n × w × m) | w = task words, m = content length preview |
| Sorting | O(n log n) | Python's Timsort |
| Packing | O(n) | Single pass through ranked list |
| Bundle generation | O(n × f) | f = average file size |
| Manifest generation | O(n) | Single pass |

### 11.2 Optimization Strategies

1. **Early termination:** Stop reading files when budget is exhausted.
2. **Lazy I/O:** Read full file content only for files that will be included.
3. **Generator patterns:** Use generators for file walking to avoid loading all paths into memory.
4. **Cached token counts:** Count tokens once, reuse everywhere.
5. **Set lookups:** Noise patterns stored in sets for O(1) membership testing.

---

## 12. Testing Architecture

### 12.1 Unit Tests

Each module has a corresponding test file:
- `test_cli.py` → tests `cli.py`
- `test_walker.py` → tests `walker.py`
- `test_reader.py` → tests `reader.py`
- `test_noise.py` → tests `noise.py`
- `test_ranker.py` → tests `ranker.py`
- `test_budget.py` → tests `budget.py`
- `test_bundler.py` → tests `bundler.py`
- `test_manifest.py` → tests `manifest.py`

### 12.2 Integration Tests

`test_integration.py` tests the full pipeline:
- Happy path end-to-end.
- Edge cases (empty dir, binary files, budget exhaustion).
- Determinism (run twice, compare output).
- Exit codes for various error conditions.

### 12.3 Test Fixtures

Test fixtures are created in a `tests/fixtures/` directory or generated programmatically using `tempfile.mkdtemp()`.

---

## 13. Configuration

### 13.1 Constants

All tunable values are defined as module-level constants:

```python
# ranker.py
WEIGHT_KEYWORD = 0.40
WEIGHT_FILENAME = 0.25
WEIGHT_PATH = 0.15
WEIGHT_FILETYPE = 0.10
WEIGHT_SIZE = 0.10
CONTENT_PREVIEW_CHARS = 512
STOP_WORDS = frozenset({...})

# budget.py
MIN_BUDGET = 200
TRUNCATION_MIN_TOKENS = 100

# noise.py
NOISE_EXTENSIONS = frozenset({...})
NOISE_DIRECTORIES = frozenset({...})
MAX_FILE_SIZE = 100_000  # 100KB

# bundler.py
MAX_TASK_HEADER_LENGTH = 200
```

### 13.2 Why Constants, Not Config Files

- **Simplicity:** No config file parsing needed.
- **Determinism:** No environment-dependent behavior.
- **Testability:** Constants can be overridden in tests if needed.
- **YAGNI:** No one has asked for runtime configuration.

---

## 14. File Organization Principles

1. **Single responsibility:** Each file does one thing.
2. **Clear naming:** File name matches its purpose.
3. **Minimal exports:** Public functions are explicitly named, not `import *`.
4. **Import order:** stdlib, then project modules.
5. **No circular imports:** Enforced by the dependency graph (DAG).
6. **Production vs. test:** Clear separation between `ctxpack/` and `tests/`.

---

## 15. Deployment Architecture

### 15.1 Execution Modes

```bash
# Direct script execution
python ctxpack.py --path ./myproject --task "add tests" --budget 8000

# Module execution
python -m ctxpack --path ./myproject --task "add tests" --budget 8000
```

### 15.2 Output Modes

```bash
# Stdout output
ctxpack --path . --task "refactor auth" --budget 4000

# File output
ctxpack --path . --task "refactor auth" --budget 4000 --out bundle.md

# Manifest to file
ctxpack --path . --task "refactor auth" --budget 4000 --manifest manifest.json

# Both to files
ctxpack --path . --task "refactor auth" --budget 4000 --out bundle.md --manifest manifest.json
```

---

## 16. Summary

The `ctxpack` architecture is:

- **Modular:** 8 focused modules, each with a single responsibility.
- **Testable:** Clean interfaces, no shared state, unit + integration tests.
- **Deterministic:** Sorted inputs, no randomness, no system dependencies.
- **Offline:** Zero network calls, stdlib only.
- **Absorbent:** Pipeline architecture handles curveballs by modifying a single stage.
- **Performant:** Linear-time algorithms, lazy I/O, early termination.
- **Honest:** Every file is accounted for, every decision is documented.
