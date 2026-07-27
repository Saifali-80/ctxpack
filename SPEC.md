# SPEC.md — `ctxpack` Specification

**Version:** 1.0
**Status:** Approved
**Date:** 2026-07-27

---

## 1. Executive Summary

`ctxpack` is a Python CLI tool that solves the context window bottleneck for AI coding assistants. Given a project folder, a task description, and a token budget, it produces a single markdown bundle containing the most relevant files that fit within the budget — plus a manifest accounting for every file considered.

The tool replaces developer guessing with a systematic, deterministic, offline ranking and packing strategy.

---

## 2. Problem Statement

AI coding assistants like Claude Code have limited context windows. When pointed at a large repository, they cannot read everything. Currently, developers manually decide which files to include in context — a process that is slow, inconsistent, and error-prone. Critical files get missed; irrelevant files consume precious tokens.

`ctxpack` automates this: it takes a folder and a task description, ranks every file by relevance to the task, and packs the best files into a budget-compliant bundle.

---

## 3. Project Goals

| Goal | Priority |
|------|----------|
| Correctly rank files by relevance to a task description | MUST |
| Never exceed the token budget | MUST |
| Produce a complete manifest accounting for every file | MUST |
| Be deterministic across repeated runs | MUST |
| Handle edge cases gracefully (binary, empty, huge) | MUST |
| Run offline with no third-party dependencies | MUST |
| Achieve 3,000 files in under 30 seconds | STRETCH |

---

## 4. Functional Requirements

### 4.1 CLI Contract

```
ctxpack --path <folder> --task "<task description>" --budget <int> [--out <file>] [--manifest <file>]
```

| Flag | Type | Required | Description |
|------|------|----------|-------------|
| `--path` | string (directory path) | Yes | Folder to pack. Must exist and be readable. |
| `--task` | string (free text) | Yes | Description of the developer's task. |
| `--budget` | positive integer | Yes | Maximum tokens for the entire bundle output. |
| `--out` | string (file path) | No | Write bundle to this file. Default: stdout. |
| `--manifest` | string (file path) | No | Write manifest JSON to this file. Default: one-line summary to stderr. |

### 4.2 Exit Codes

| Code | Meaning | Example |
|------|---------|---------|
| `0` | Success | Bundle generated within budget |
| `1` | Invalid arguments | Missing required flags, non-integer budget, budget < 1 |
| `2` | Path not found or unreadable | `--path /nonexistent`, `--path /no-permission` |

### 4.3 Behavior

1. Recursively walk `--path` and discover all files.
2. Filter out noise (see Section 8).
3. Attempt to read each remaining file as UTF-8 text.
4. Rank all readable files by relevance to `--task` (see Section 6).
5. Pack files in rank order until the budget is exhausted (see Section 9).
6. Generate the bundle as markdown (see Section 7).
7. Generate the manifest accounting for every discovered file (see Section 5).
8. Output the bundle and manifest to the specified destinations.

---

## 5. Manifest Schema

```json
{
  "budget": 8000,
  "used": 7912,
  "included": [
    {
      "path": "src/agent.py",
      "tokens": 812,
      "reason": "Ranked #1: high keyword overlap with task"
    }
  ],
  "excluded": [
    {
      "path": "package-lock.json",
      "reason": "Noise: lockfile detected"
    }
  ]
}
```

### 5.1 Schema Rules

- `budget`: The `--budget` value. Integer.
- `used`: Actual tokens consumed by the bundle. Integer. Must be ≤ `budget`.
- `included`: Array of objects, ordered by inclusion (rank order). Each object has:
  - `path`: Relative path from `--path` root, using forward slashes.
  - `tokens`: Token count of the file's content as included (may be truncated). Integer.
  - `reason`: One-line explanation of why it was included.
- `excluded`: Array of objects. Each object has:
  - `path`: Relative path from `--path` root, using forward slashes.
  - `reason`: One-line explanation of why it was excluded.
- Every file discovered during the walk appears in exactly one of `included` or `excluded`.

---

## 6. Ranking Strategy

### 6.1 Chosen Method: Weighted Keyword Scoring

The ranking system uses a **weighted multi-signal scoring** approach:

| Signal | Weight | Description |
|--------|--------|-------------|
| Keyword overlap | 40% | Tokenized overlap between `--task` text and file content/filename |
| Filename match | 25% | Whether words from `--task` appear in the filename |
| Path relevance | 15% | Whether words from `--task` appear in the directory path |
| File type bonus | 10% | Source code files ranked higher than config/data files |
| File size penalty | 10% | Smaller files preferred when relevance is equal (tiebreaker) |

### 6.2 Scoring Formula

```
score = (keyword_overlap * 0.40) +
        (filename_match * 0.25) +
        (path_relevance * 0.15) +
        (file_type_bonus * 0.10) +
        (size_score * 0.10)
```

Each component is normalized to [0.0, 1.0].

### 6.3 Keyword Overlap Calculation

1. Tokenize `--task` into lowercase words (split on non-alphanumeric characters).
2. Remove stop words: `the`, `a`, `an`, `is`, `are`, `was`, `were`, `in`, `on`, `at`, `to`, `for`, `of`, `and`, `or`, `not`, `it`, `this`, `that`, `with`, `from`, `by`, `as`, `be`.
3. Read the first 512 characters of the file content (or full content if shorter).
4. Tokenize the content preview into lowercase words.
5. Count task words found in the content preview.
6. `keyword_overlap = matching_words_count / task_words_count` (after stop word removal).

### 6.4 Filename Match Calculation

1. Tokenize the filename (without extension) into lowercase words.
2. Count task words found in the filename words.
3. `filename_match = matching_words_count / task_words_count`.

### 6.5 Path Relevance Calculation

1. Tokenize the relative directory path into lowercase words.
2. Count task words found in the path words.
3. `path_relevance = matching_words_count / task_words_count`.

### 6.6 File Type Bonus

| File Type | Score |
|-----------|-------|
| `.py`, `.js`, `.ts`, `.jsx`, `.tsx`, `.java`, `.go`, `.rs`, `.c`, `.cpp`, `.h`, `.rb`, `.php`, `.swift`, `.kt` | 1.0 |
| `.md`, `.txt`, `.rst`, `.toml`, `.yaml`, `.yml`, `.json`, `.xml`, `.csv` | 0.6 |
| `.html`, `.css`, `.scss`, `.less` | 0.5 |
| `.sh`, `.bash`, `.zsh`, `.bat`, `.ps1` | 0.4 |
| `.gitignore`, `.env`, `.editorconfig`, `Makefile`, `Dockerfile` | 0.3 |
| Everything else | 0.2 |

### 6.7 Size Score

```
size_score = 1.0 - (min(file_tokens, 5000) / 5000)
```

Smaller files get higher scores. Files under 100 tokens get a full 1.0. Files over 5000 tokens get 0.0 for this component. This acts as a tiebreaker — a 200-token config file and a 200-token script with equal relevance will be ranked equally, but a 5000-token file loses to a 200-token file when keyword scores are equal.

### 6.8 Tiebreaking

When two files have identical scores, sort alphabetically by relative path. This ensures deterministic ordering.

### 6.9 Sorting

Files are sorted by score descending. Ties are broken by path ascending (alphabetical). This guarantees a stable, deterministic order.

### 6.10 Alternatives Considered

| Alternative | Why Rejected |
|-------------|--------------|
| **Filename-only matching** | Misses relevant files with generic names (e.g., `utils.py` containing the target function). Too brittle. |
| **Import graph analysis** | Would require parsing Python ASTs and tracking cross-file imports. Adds significant complexity. Brittle for non-Python projects. Does not align with the project's cross-language requirement. |
| **Directory depth preference** | Shallow files are not inherently more relevant. A deeply nested `core/engine.py` may be more important than a top-level `README.md`. |
| **File recency (mtime)** | Requires filesystem metadata. Recency does not imply relevance. A 2-year-old core module is more relevant than yesterday's changelog. |
| **TF-IDF or BM25** | Overkill for this use case. Requires building a corpus vocabulary. The task description is short, making TF-IDF weighting ineffective. Adds complexity without proportional benefit. |
| **Embedding similarity** | Requires a model (network call or local model). Violates offline-first and stdlib-only constraints. |
| **LLM-based ranking** | Same as embedding — requires network or local model. Also non-deterministic. |

**Trade-offs of chosen approach:**
- Pro: Simple, fast, deterministic, offline, easy to explain in viva.
- Pro: Multi-signal approach is more robust than any single signal.
- Con: Keyword matching may miss semantic similarity (e.g., "auth" vs "authentication").
- Mitigation: The path and filename signals partially compensate for this.

---

## 7. Bundle Format

### 7.1 Structure

```markdown
# Context Bundle

**Task:** {task description}
**Budget:** {budget} tokens
**Files included:** {count}

---

## Project Structure

```
{directory tree of included files only}
```

---

## File: {relative/path/to/file1}

{file contents}

---

## File: {relative/path/to/file2}

{file contents}

---

(etc.)
```

### 7.2 Header Cost

The header, project structure tree, and separators consume tokens from the budget. These are included in the `used` count. The header is approximately 150-300 tokens depending on task length and file count.

### 7.3 Project Structure Tree

- Shows only included files.
- Uses simple ASCII tree format.
- Indented to show hierarchy.
- If the tree itself exceeds remaining budget, it is omitted and the budget is spent on file content instead.

### 7.4 File Separators

Each file is separated by `---` on its own line. This consumes 1 token per separator.

---

## 8. Noise Detection Strategy

### 8.1 What Counts as Noise

Noise is any file that is unlikely to be relevant to the task and would waste budget if included.

### 8.2 Detection Method: Path-Based Pattern Matching + Size Heuristics

| Pattern | Detection | Reason |
|---------|-----------|--------|
| `.git/` directory | Directory name match | Version control internals |
| `node_modules/` | Directory name match | Dependency cache |
| `__pycache__/` | Directory name match | Python bytecode cache |
| `.venv/`, `venv/`, `env/` | Directory name match | Virtual environments |
| `build/`, `dist/`, `out/` | Directory name match | Build output |
| `.tox/`, `.mypy_cache/` | Directory name match | Tool caches |
| `package-lock.json`, `yarn.lock`, `Pipfile.lock`, `poetry.lock` | Filename match | Lockfiles |
| `*.pyc`, `*.pyo`, `*.class`, `*.o`, `*.so`, `*.dll` | Extension match | Compiled binaries |
| `*.min.js`, `*.min.css` | Filename pattern | Minified assets |
| `*.map` | Extension match | Source maps |
| `*.png`, `*.jpg`, `*.gif`, `*.ico`, `*.svg` | Extension match | Images (binary) |
| `*.zip`, `*.tar`, `*.gz`, `*.rar` | Extension match | Archives |
| Files > 100KB | Size threshold | Likely generated or binary |
| Files with > 50% non-UTF8 bytes | Content heuristic | Non-text |

### 8.3 Why This Method

| Alternative | Why Rejected |
|-------------|--------------|
| `.gitignore` parsing | Stretch goal only. Adds significant complexity for edge cases. Will implement if time permits. |
| Content-based detection (entropy analysis) | Overkill. Path-based detection catches 95% of noise. Entropy analysis is slow and fragile. |
| ML-based classification | Violates offline-first and stdlib-only constraints. |
| Hardcoded file list only | Inflexible. New noise patterns (e.g., project-specific generated files) would not be caught. |

**Trade-off:** The path-based approach may miss project-specific generated files (e.g., `generated/models.py`). This is acceptable — the ranking system will rank them low if they are not relevant to the task. The noise detector is a first-pass filter, not the sole mechanism.

### 8.4 Noise Reporting

All noise files are listed in the manifest `excluded` array with reason: `"Noise: {pattern} detected"`.

---

## 9. Token Counting and Budget Management

### 9.1 Token Counting Formula

```python
tokens = math.ceil(len(text) / 4)
```

- `text` is the UTF-8 encoded string.
- `len(text)` returns the number of characters (not bytes). Wait — actually, `len()` on a string in Python returns the number of characters. But `len()` on bytes returns the number of bytes. We must be consistent.

**Clarification:** The brief says `tokens = math.ceil(len(text) / 4)`. We interpret `len(text)` as the length of the string in characters (Python's default `len()` on `str`). This is consistent across all platforms and encodings.

### 9.2 Budget Allocation

The budget covers the **entire bundle output**, including:

1. Header (task, budget, file count)
2. Project structure tree
3. File separators
4. File path headers
5. File contents

The manifest is NOT part of the bundle. It is separate output.

### 9.3 Packing Algorithm

1. Calculate the token cost of the header and first separator (fixed overhead).
2. Set `remaining_budget = budget - header_cost`.
3. For each file in rank order:
   a. Calculate the file's content token cost.
   b. Calculate the file's header cost (path line + separator).
   c. If `file_total_cost <= remaining_budget`:
      - Include the file.
      - Deduct `file_total_cost` from `remaining_budget`.
   d. If `file_total_cost > remaining_budget` but `remaining_budget > 0`:
      - Apply truncation policy (see Section 10).
   e. If `remaining_budget <= 0`:
      - Stop. All remaining files are excluded with reason `"Budget exhausted"`.
4. Generate the bundle from the included files list.

### 9.4 Token Accounting

The `used` field in the manifest reflects the actual token count of the generated bundle string, recalculated after generation. This ensures the manifest is accurate even if there are minor counting discrepancies during packing.

---

## 10. Truncation Strategy

### 10.1 Chosen Method: Smart Head Truncation

When a file does not fit in the remaining budget:
1. If the remaining budget can fit at least 100 tokens of content: include the file truncated to fit, with a `[truncated]` marker at the end.
2. If the remaining budget cannot fit 100 tokens: skip the file entirely.

### 10.2 Truncation Format

```markdown
## File: src/large_module.py

{first N tokens of content}

[truncated — original file is {total_tokens} tokens, only {budget_tokens} tokens fit]
```

The truncation marker itself costs tokens and is accounted for in the budget.

### 10.3 Alternatives Considered

| Alternative | Why Rejected |
|-------------|--------------|
| **Exclude entirely** | Wasteful. A 5000-token file with 2000 tokens of budget left could provide significant value if partially included. |
| **Smart slice (middle extraction)** | Complex to implement well. Requires understanding file structure (functions, classes). Does not generalize across languages. Head truncation is simpler and predictable. |
| **Recursive splitting** | Extremely complex. A file is an atomic unit in this design. Splitting introduces ambiguity about what is included. |
| **Compress/summarize** | Would require an LLM, violating offline and stdlib constraints. |

**Trade-off:** Head truncation may miss the most relevant part of a file (e.g., a function at the bottom). This is acceptable because:
1. Most well-structured files put important content near the top (imports, class definitions, main logic).
2. The alternative (excluding the file entirely) is strictly worse.
3. The reason field documents the truncation for human review.

---

## 11. Deterministic Output Strategy

### 11.1 Sources of Non-Determinism and Mitigations

| Source | Mitigation |
|--------|------------|
| Filesystem walk order | Sort directory listings alphabetically at every level |
| Dictionary iteration order | Use `dataclasses` or sorted items (Python 3.7+ dicts are ordered, but we sort anyway) |
| Floating point formatting | Format scores to fixed precision (not stored in output, so irrelevant) |
| Token counting | Pure function on string content, no side effects |
| Path separators | Normalize to forward slashes in output |

### 11.2 Determinism Contract

For the same `--path`, `--task`, and `--budget`, the tool produces byte-identical output across any platform running Python 3.10+. This includes:
- Identical bundle content.
- Identical manifest JSON (same key order, same formatting).
- Identical stderr output.

---

## 12. Error Handling Strategy

### 12.1 Error Categories

| Category | Exit Code | Message Format |
|----------|-----------|----------------|
| Missing required arguments | 1 | `error: missing required argument: --{flag}` |
| Invalid argument value | 1 | `error: invalid {flag}: {value} — {reason}` |
| Path not found | 2 | `error: path not found: {path}` |
| Path not a directory | 2 | `error: not a directory: {path}` |
| Path not readable | 2 | `error: path not readable: {path}` |
| Budget too small | 1 | `error: budget too small: {budget} tokens (minimum: 200)` |

### 12.2 Error Output

- All errors go to stderr.
- Format: `error: {description}` (lowercase, no traceback).
- Exit code is set immediately after printing the error.
- No exceptions escape the CLI boundary.

### 12.3 Graceful Degradation

| Scenario | Behavior |
|----------|----------|
| Unreadable file | Skip, add to manifest with reason `"Unreadable: {error}"` |
| Binary file | Skip, add to manifest with reason `"Binary file detected"` |
| Empty file | Include (0 tokens), add to manifest |
| Symlink | Follow, but do not resolve cycles (use `Path.resolve()` and check for loops) |
| Very long filename | Include, but truncate in bundle header if needed |
| Budget < header cost | Error: budget too small |

---

## 13. Performance Targets

| Target | Priority | Strategy |
|--------|----------|----------|
| 3,000 files in < 30 seconds | STRETCH | Single-pass walk, linear ranking, no I/O in tight loops |
| 1,000 files in < 10 seconds | SHOULD | Efficient file reading, early termination on budget exhaustion |
| 100 files in < 2 seconds | MUST | Baseline — any implementation should meet this |

### 13.1 Performance Strategy

- Use `os.scandir()` (via `pathlib`) for fast directory traversal.
- Read only the first 512 characters for keyword scoring (not full files for ranking).
- Read full file content only for files that will be included.
- Use generators where possible to avoid loading all file contents into memory simultaneously.
- Sort once, not repeatedly.

---

## 14. Scalability Considerations

| Dimension | Approach |
|-----------|----------|
| File count | Linear walk, linear rank, linear pack. O(n log n) for sort. |
| File size | Read only what is needed. Large files are truncated or skipped. |
| Budget size | Does not affect processing time. Only affects how many files are included. |
| Task description length | Stop word removal and tokenization are linear in description length. Negligible. |

---

## 15. Security Considerations

- **No path traversal attacks.** All paths are resolved relative to `--path`. No absolute paths in output.
- **No symlink loops.** Detect cycles during walk using resolved path set.
- **No code execution.** The tool reads files, it never executes them.
- **No network calls.** Fully offline. No data exfiltration risk.
- **No file writes except to `--out` and `--manifest`.** The tool is read-only on the source directory.
- **Input validation.** All CLI inputs are validated before processing.

---

## 16. Edge Cases

| Edge Case | Behavior |
|-----------|----------|
| Empty directory | Bundle contains header + empty file list. Manifest has 0 included, 0 excluded. Exit 0. |
| Single file larger than budget | File is truncated if it fits at least 100 tokens, else skipped. |
| Budget = 1 | Likely too small for even the header. Error: budget too small. |
| Binary file only | No files included. Bundle has empty file list. Manifest has all files excluded. |
| Non-UTF8 file | Skip with reason `"Non-UTF-8 encoding"`. |
| Symlink cycle | Detect and skip. Do not infinite loop. |
| All files are noise | No files included. Empty bundle. |
| Very long task description | Truncate for bundle header (first 200 chars) but use full text for ranking. |
| Special characters in filenames | Include as-is, escaped if needed for markdown rendering. |
| Hidden files (`.env`, `.secret`) | Include if not in noise list. They may be relevant. |
| Files with only whitespace | Include (0 tokens). Trivial but valid. |
| Duplicate filenames in different dirs | Distinguish by full relative path. |
| Budget exactly equals file sizes | Include all files, used = budget exactly. |
| Repeated execution | Byte-identical output guaranteed. |

---

## 17. Definition of Done

The project is **done** when:

1. ✅ The CLI contract is implemented exactly as specified in Section 4.
2. ✅ The manifest schema matches Section 5 exactly.
3. ✅ The ranking system implements Section 6 and ranks files by relevance.
4. ✅ The token counting uses `math.ceil(len(text) / 4)` exclusively.
5. ✅ The budget is never exceeded. Not by one token.
6. ✅ Every file is accounted for in the manifest.
7. ✅ Non-text and unreadable files are handled gracefully (Section 12.3).
8. ✅ Output is byte-identical across repeated runs (Section 11).
9. ✅ Exit codes are correct (Section 4.2).
10. ✅ Error messages are clear and formatted (Section 12.1).
11. ✅ Noise detection covers Section 8.2 patterns.
12. ✅ Truncation follows Section 10.
13. ✅ SPEC.md was the first git commit with no code.
14. ✅ README.md enables a 5-minute setup.
15. ✅ All hidden test categories (Section 18) are handled.

---

## 18. Hidden Test Categories

The tool will be tested against:

| Category | What to Expect |
|----------|----------------|
| Empty and near-empty inputs | Empty dirs, dirs with only noise, dirs with one tiny file |
| Single file larger than budget | Truncation or graceful exclusion |
| Extremely small budgets | Budget = 1, budget = 10, budget too small for header |
| Binary and non-UTF-8 files | Skip without crashing |
| Very large numbers of files | 3,000+ files, performance test |
| Files containing AI manipulation text | Ranking should not be fooled by prompt injection |
| Invalid arguments and missing paths | Exit code 1 and 2 respectively |
| Repeat runs | Byte-identical output |

---

## 19. Engineering Decision Log

| # | Decision | Alternatives Considered | Rationale | Trade-offs |
|---|----------|------------------------|-----------|------------|
| 1 | Weighted keyword scoring for ranking | Filename-only, import graph, TF-IDF, embeddings | Simple, fast, deterministic, cross-language, stdlib-only | Misses semantic similarity; mitigated by multi-signal approach |
| 2 | Head truncation for oversized files | Exclude entirely, smart slice, recursive split | Simple, predictable, captures most-recently-written logic (common pattern) | May miss important code at end of file |
| 3 | Path-based noise detection | .gitignore parsing, entropy analysis, ML classifier | Catches 95% of noise with minimal complexity | May miss project-specific generated files; ranking compensates |
| 4 | Fixed 512-char content preview for ranking | Full file read, first line only, AST parsing | Balances ranking accuracy with performance; avoids reading large files just for scoring | First 512 chars may not represent entire file; acceptable for ranking purposes |
| 5 | `sys.stderr.write()` over `logging` | `logging` module, `click.echo` | Manifest is the primary log; stderr is for errors only; minimal output | No log levels or handlers; not needed for this tool |
| 6 | dataclasses over raw dicts | TypedDict, NamedTuple, plain dicts | Type-safe, self-documenting, IDE-friendly, stdlib | Slightly more verbose than dicts |

---

## 20. Glossary

| Term | Definition |
|------|------------|
| Bundle | The markdown output containing included file contents |
| Manifest | The JSON file accounting for every file considered |
| Token | A unit of text measurement: `math.ceil(len(text) / 4)` |
| Budget | The maximum number of tokens for the bundle |
| Noise | Files unlikely to be relevant, filtered before ranking |
| Rank | The relevance score assigned to a file relative to the task |
| Packing | The process of selecting files in rank order until budget is exhausted |
