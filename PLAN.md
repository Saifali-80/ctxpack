# PLAN.md — `ctxpack` Development Plan

**Version:** 1.0
**Status:** Approved
**Date:** 2026-07-27

---

## Overview

Development is split into **8 milestones**, each building on the previous. Every milestone produces working, testable code. This ensures we always have a runnable tool, even if time runs out.

The milestones are ordered by dependency: infrastructure first, then logic, then output, then polish.

---

## Milestone 1: Project Skeleton

**Goal:** Establish the project structure, entry points, and CLI argument parsing.

### Deliverables
- Package directory `ctxpack/` with `__init__.py` and `__main__.py`
- Top-level `ctxpack.py` entry point
- `cli.py` with full argument parsing and validation
- Exit codes 0, 1, 2 working correctly
- `SPEC.md` as the first git commit (no code yet)

### Dependencies
- None (first milestone)

### Files Created
| File | Purpose |
|------|---------|
| `ctxpack/__init__.py` | Package marker, version |
| `ctxpack/__main__.py` | `python -m ctxpack` entry |
| `ctxpack.py` | Top-level entry point |
| `ctxpack/cli.py` | Argument parsing, validation, orchestration stub |
| `tests/__init__.py` | Test package marker |
| `tests/test_cli.py` | CLI tests |

### Estimated Complexity
**Low.** Standard argparse setup with validation.

### Risks
| Risk | Mitigation |
|------|------------|
| Wrong exit code behavior | Test exhaustively: missing args (1), bad path (2), success (0) |
| Flag names don't match spec exactly | Double-check against STUDENT_BRIEF.md |

### Validation Strategy
- Run `python ctxpack.py` with no args → exit 1
- Run `python ctxpack.py --path /nonexistent --task "x" --budget 100` → exit 2
- Run `python ctxpack.py --path . --task "x" --budget 100` → exit 0 (stub)
- Run `python -m ctxpack --path . --task "x" --budget 100` → exit 0 (stub)

### Expected Output
A runnable CLI that parses arguments, validates them, and exits with the correct code. No file processing yet.

---

## Milestone 2: File Discovery

**Goal:** Recursively walk a directory and discover all files.

### Deliverables
- `walker.py` with `walk_files()` function
- Sorted, deterministic file listing
- Symlink cycle detection

### Dependencies
- Milestone 1 (CLI must work to pass path)

### Files Created
| File | Purpose |
|------|---------|
| `ctxpack/walker.py` | Filesystem traversal |
| `tests/test_walker.py` | Walker tests |

### Estimated Complexity
**Low.** `os.scandir()` + recursion + sorting.

### Risks
| Risk | Mitigation |
|------|------------|
| Symlink loops cause infinite recursion | Track resolved paths in a set |
| Non-deterministic ordering | Sort at every recursion level |
| Permission errors on some directories | Catch `PermissionError`, skip silently |

### Validation Strategy
- Walk a directory with 10 files → returns all 10, sorted
- Walk a directory with symlinks → no infinite loop
- Walk an empty directory → returns empty list
- Walk a directory with nested subdirectories → returns all files, sorted

### Expected Output
`walk_files()` returns a sorted list of relative `Path` objects for every file in the tree.

---

## Milestone 3: File Reading

**Goal:** Read files as text, detect binary files, handle encoding errors.

### Deliverables
- `reader.py` with `read_file()`, `is_binary()`, `read_preview()` functions
- Graceful handling of unreadable/binary files
- `FileContent` dataclass

### Dependencies
- Milestone 2 (needs file paths to read)

### Files Created
| File | Purpose |
|------|---------|
| `ctxpack/reader.py` | File reading, encoding detection |
| `tests/test_reader.py` | Reader tests |

### Estimated Complexity
**Low-Medium.** UTF-8 reading is straightforward. Binary detection needs care.

### Risks
| Risk | Mitigation |
|------|------------|
| Binary files cause UnicodeDecodeError | Try/except around decode, fall back to binary detection |
| Huge files consume too much memory | `read_preview()` reads only first 512 chars |
| Non-UTF-8 text files | Try utf-8, then latin-1, then mark as unreadable |

### Validation Strategy
- Read a normal text file → returns content
- Read a binary file (`.png`) → returns status "binary"
- Read an empty file → returns empty string, status "ok"
- Read a file with non-UTF-8 bytes → returns status "encoding_error"
- `read_preview()` on a large file → returns first 512 chars

### Expected Output
`read_file()` returns a `FileContent` dataclass with text, tokens, and status. No exceptions escape.

---

## Milestone 4: Noise Detection

**Goal:** Filter out noise files before ranking.

### Deliverables
- `noise.py` with `is_noise()` function
- Pattern-based detection for common noise types
- Size-based detection

### Dependencies
- Milestone 2 (needs file paths)
- Milestone 3 (needs file sizes)

### Files Created
| File | Purpose |
|------|---------|
| `ctxpack/noise.py` | Noise detection |
| `tests/test_noise.py` | Noise tests |

### Estimated Complexity
**Low.** Set membership checks and size comparisons.

### Risks
| Risk | Mitigation |
|------|------------|
| Over-aggressive noise filtering excludes relevant files | Conservative patterns, document in manifest |
| Missing noise patterns | Core patterns cover 95% of cases; ranking handles the rest |

### Validation Strategy
- `.git/` directory → noise
- `node_modules/` directory → noise
- `package-lock.json` → noise
- `*.pyc` → noise
- `README.md` → not noise
- `src/main.py` → not noise
- File > 100KB → noise

### Expected Output
`is_noise()` returns `(True, reason)` for noise files and `(False, "")` for clean files.

---

## Milestone 5: Ranking Engine

**Goal:** Score and rank files by relevance to the task description.

### Deliverables
- `ranker.py` with full ranking implementation
- 5-signal weighted scoring
- Deterministic tiebreaking
- `RankedFile` dataclass

### Dependencies
- Milestone 2 (needs file paths)
- Milestone 3 (needs file previews)

### Files Created
| File | Purpose |
|------|---------|
| `ctxpack/ranker.py` | Relevance ranking |
| `tests/test_ranker.py` | Ranker tests |

### Estimated Complexity
**Medium.** The most algorithmic component. Multiple scoring functions + weighting.

### Risks
| Risk | Mitigation |
|------|------------|
| Ranking quality is subjective | Document strategy, test with varied inputs |
| Stop words list too aggressive/conservative | Start with standard list, adjust if needed |
| Floating point non-determinism | Use fixed precision, same Python version on all platforms |

### Validation Strategy
- Task "add tests" → `test_*.py` files ranked higher than `README.md`
- Task "fix login bug" → files with "login" in name/content ranked higher
- Two files with same score → alphabetically ordered
- Same input twice → identical ranking order
- Empty task → all files ranked equally (by path)

### Expected Output
`rank_files()` returns a list of `RankedFile` objects sorted by score descending, path ascending.

---

## Milestone 6: Budget Management & Packing

**Goal:** Pack files within the token budget, handling truncation.

### Deliverables
- `budget.py` with `count_tokens()`, `pack_files()` functions
- Greedy packing algorithm
- Truncation for oversized files
- `PackingResult` dataclass

### Dependencies
- Milestone 5 (needs ranked files)
- Milestone 3 (needs file contents)

### Files Created
| File | Purpose |
|------|---------|
| `ctxpack/budget.py` | Token counting, budget management |
| `tests/test_budget.py` | Budget tests |

### Estimated Complexity
**Medium.** Budget accounting must be precise. Truncation logic adds complexity.

### Risks
| Risk | Mitigation |
|------|------------|
| Off-by-one token errors | Calculate `used` from actual output string, not estimates |
| Truncation marker not accounted for | Include marker token cost in budget deduction |
| Budget too small for header | Error: budget too small (< MIN_BUDGET) |

### Validation Strategy
- Budget 8000 → output tokens ≤ 8000
- Budget 100 → only header + 1-2 small files
- Budget 1 → error: budget too small
- Large file, small budget → truncated with marker
- All files fit → all included, no truncation
- Token count matches `math.ceil(len(text)/4)` exactly

### Expected Output
`pack_files()` returns a `PackingResult` with included/excluded files and accurate token counts.

---

## Milestone 7: Bundle & Manifest Output

**Goal:** Generate the markdown bundle and JSON manifest.

### Deliverables
- `bundler.py` with `generate_bundle()` function
- `manifest.py` with `generate_manifest()` function
- Header, project tree, file sections
- Manifest with correct schema

### Dependencies
- Milestone 6 (needs packing results)
- Milestone 1 (needs CLI for output routing)

### Files Created
| File | Purpose |
|------|---------|
| `ctxpack/bundler.py` | Markdown bundle generation |
| `ctxpack/manifest.py` | JSON manifest generation |
| `tests/test_bundler.py` | Bundler tests |
| `tests/test_manifest.py` | Manifest tests |

### Estimated Complexity
**Medium.** String formatting must be precise. Tree generation adds complexity.

### Risks
| Risk | Mitigation |
|------|------------|
| Bundle token count does not match manifest `used` | Recalculate `used` from final bundle string |
| Tree costs exceed budget | Omit tree, spend budget on content |
| JSON not deterministic | Use `sort_keys=True`, `indent=2` |

### Validation Strategy
- Bundle contains header with correct task and budget
- Bundle contains all included file contents
- Bundle separators are consistent
- Manifest schema matches spec exactly
- Manifest `used` matches actual bundle token count
- Manifest includes every discovered file
- JSON output is sorted and formatted

### Expected Output
A complete markdown bundle and a correct JSON manifest for any valid input.

---

## Milestone 8: Integration & Polish

**Goal:** Wire everything together, handle all edge cases, ensure determinism.

### Deliverables
- Full pipeline wired through `cli.py`
- `--out` and `--manifest` flag handling
- Stderr summary when `--manifest` omitted
- All edge cases handled
- Determinism verified
- `test_integration.py` with full pipeline tests

### Dependencies
- Milestones 1-7 (all previous milestones)

### Files Created
| File | Purpose |
|------|---------|
| `tests/test_integration.py` | End-to-end tests |
| Updated `ctxpack/cli.py` | Full pipeline orchestration |

### Estimated Complexity
**Medium.** Integration always reveals edge cases.

### Risks
| Risk | Mitigation |
|------|------------|
| Pipeline wiring introduces bugs | Integration test every combination |
| Output to file vs. stdout differs | Test both paths |
| Determinism breaks in edge cases | Run twice, compare byte-for-byte |

### Validation Strategy
- Full pipeline: `python ctxpack.py --path ./test --task "add tests" --budget 8000`
- Output to file: `--out bundle.md`
- Manifest to file: `--manifest manifest.json`
- Output to stdout (default)
- Summary to stderr (default for manifest)
- Run twice → byte-identical output
- Empty directory → empty bundle, empty manifest
- 3000+ files → completes in < 30 seconds

### Expected Output
A fully working `ctxpack` CLI that satisfies all MUST requirements.

---

## Milestone Timeline

```
0:00 ──────── 0:18 ──────── 0:30 ──────── 0:45 ──────── 1:00 ──────── 1:12 ──────── 1:30 ──────── 1:48
  │              │              │              │              │              │              │              │
  │  SPEC.md     │  M1: CLI     │  M2: Walker  │  M3: Reader  │  M4: Noise   │  M5: Ranker  │  M6: Budget  │  M7-8: Output+Integration
  │  commit      │  Skeleton    │  Discovery   │  Reading     │  Detection   │  Engine      │  Packing     │  & Polish
  │              │              │              │              │              │              │              │
  ▼              ▼              ▼              ▼              ▼              ▼              ▼              ▼
```

**Note:** The curveball arrives at 1:12. By then, milestones 1-5 should be complete. The architecture absorbs curveballs by modifying a single module.

---

## Parallel Work Opportunities

If multiple team members are available:

| Member A | Member B |
|----------|----------|
| Milestone 1 (CLI) | SPEC.md (Phase 2) |
| Milestone 2 (Walker) | Milestone 3 (Reader) — can be parallel |
| Milestone 5 (Ranker) | Milestone 4 (Noise) — can be parallel |
| Milestone 6 (Budget) | Milestone 7 (Bundle + Manifest) — can be parallel |
| Integration (Milestone 8) | Tests for all modules |

---

## Risk Register

| # | Risk | Probability | Impact | Mitigation |
|---|------|-------------|--------|------------|
| 1 | Ranking quality is poor | Medium | High | Test with varied inputs, adjust weights |
| 2 | Token counting off-by-one | High | High | Final count from actual output string |
| 3 | Determinism broken by platform | Low | High | Sort everything, no randomness, test on same machine |
| 4 | Performance target missed | Medium | Medium | Profile early, optimize hot paths |
| 5 | Curveball requires major refactor | Low | High | Modular architecture, clean interfaces |
| 6 | Edge case crashes | Medium | High | Comprehensive edge case testing |
| 7 | Time runs out before M8 | Medium | Medium | Each milestone produces working code |

---

## Success Criteria

After all milestones are complete:

| Criterion | Check |
|-----------|-------|
| CLI contract matches spec exactly | ✅ |
| Exit codes correct (0, 1, 2) | ✅ |
| Token counting uses `math.ceil(len(text)/4)` | ✅ |
| Budget never exceeded | ✅ |
| Manifest accounts for every file | ✅ |
| Output is byte-identical across runs | ✅ |
| Binary files handled gracefully | ✅ |
| Noise files detected and excluded | ✅ |
| Ranking is relevant to task | ✅ |
| Truncation works correctly | ✅ |
| 3,000 files in < 30 seconds | ✅ |
| README enables 5-minute setup | ✅ |
