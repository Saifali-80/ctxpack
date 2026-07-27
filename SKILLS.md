# SKILLS.md — `ctxpack` Skills Mapping

**Version:** 1.0
**Status:** Approved
**Date:** 2026-07-27

---

## Purpose

This document maps every engineering skill required to build `ctxpack`, explains why each is necessary, and identifies which modules and tasks depend on it.

---

## Skills Inventory

### 1. Python CLI Development

**Description:** Building command-line interfaces with `argparse`, exit codes, and user-facing output.

**Why Required:**
- The CLI contract is the primary interface. Hidden tests run against it.
- Exit codes (0, 1, 2) must be correct.
- Argument parsing must match the spec exactly.
- Error messages must be clear and go to stderr.

**Modules:** `cli.py`, `__main__.py`, `ctxpack.py`

**Tasks:** T003, T004, T005, T006, T043

**Key Knowledge:**
- `argparse` for flag parsing
- `sys.exit()` for exit codes
- `sys.stderr.write()` for error output
- `sys.stdout.write()` for default output
- Exit code semantics (0 = success, 1 = bad args, 2 = path problems)

---

### 2. Filesystem Traversal

**Description:** Recursively walking directories, discovering files, handling symlinks and permissions.

**Why Required:**
- Must discover every readable text file in the target directory.
- Must handle symlinks without infinite loops.
- Must handle permission errors gracefully.
- Must produce deterministic output (sorted).

**Modules:** `walker.py`

**Tasks:** T008, T009, T010, T011

**Key Knowledge:**
- `os.scandir()` for efficient directory iteration
- `pathlib.Path` for cross-platform path handling
- Symlink detection with `Path.is_symlink()`
- `PermissionError` handling
- Recursive function design
- Deterministic sorting

---

### 3. File Reading & Encoding Detection

**Description:** Reading files as text, detecting binary content, handling encoding errors.

**Why Required:**
- Must read files as UTF-8 for content analysis.
- Must detect and skip binary files without crashing.
- Must handle encoding errors gracefully.
- Must support content previews (first 512 chars) for ranking.

**Modules:** `reader.py`

**Tasks:** T013, T014, T015, T016

**Key Knowledge:**
- UTF-8 decoding with fallback
- Binary detection (null byte check)
- `UnicodeDecodeError` handling
- File streaming (read partial content)
- `dataclasses` for structured output

---

### 4. Text Tokenization & NLP Basics

**Description:** Splitting text into words, removing stop words, matching keywords.

**Why Required:**
- Ranking relies on keyword overlap between task description and file content.
- Must tokenize both task and file content into words.
- Must remove stop words to improve signal.
- Must handle edge cases (empty input, all stop words).

**Modules:** `ranker.py`

**Tasks:** T022, T023, T024, T025

**Key Knowledge:**
- String splitting on non-alphanumeric characters
- Lowercasing for case-insensitive matching
- Stop word list design
- Set intersection for overlap counting
- Normalized scoring (0.0 to 1.0)

---

### 5. Ranking Algorithms

**Description:** Scoring and sorting items by relevance using multiple signals.

**Why Required:**
- Core value proposition: select the most relevant files for the task.
- Must combine 5 signals (keyword, filename, path, type, size) with weights.
- Must be deterministic (same input → same output).
- Must handle ties consistently.

**Modules:** `ranker.py`

**Tasks:** T023, T024, T025, T026, T027, T028

**Key Knowledge:**
- Weighted scoring
- Normalization to [0.0, 1.0]
- Stable sorting (Python's `sorted()` is stable)
- Tiebreaking strategy
- Deterministic comparison

---

### 6. Token Estimation

**Description:** Estimating token count using the mandated formula.

**Why Required:**
- Budget is specified in tokens, not characters.
- Must use exact formula: `math.ceil(len(text) / 4)`.
- Must account for all output: header, tree, separators, content.
- Must never exceed the budget.

**Modules:** `budget.py`, `bundler.py`, `manifest.py`

**Tasks:** T030, T031, T044

**Key Knowledge:**
- `math.ceil()` for rounding up
- `len()` on strings returns character count
- String concatenation costs
- Budget accounting

---

### 7. Budget Management

**Description:** Allocating a fixed budget across multiple items, handling overflow.

**Why Required:**
- Budget is a hard ceiling. Not one token over.
- Must reserve header cost first.
- Must pack files in rank order (greedy).
- Must truncate oversized files when possible.
- Must skip files when truncation is not worthwhile.

**Modules:** `budget.py`

**Tasks:** T031, T032, T033

**Key Knowledge:**
- Greedy packing algorithm
- First-fit allocation
- Truncation with marker
- Cost estimation before allocation
- Residual budget tracking

---

### 8. Markdown Generation

**Description:** Generating structured markdown output with headers, trees, and file sections.

**Why Required:**
- Bundle output is markdown.
- Must include header with task, budget, file count.
- Must include ASCII project tree.
- Must include file content sections with separators.
- Must be valid markdown.

**Modules:** `bundler.py`

**Tasks:** T035, T036, T037, T038

**Key Knowledge:**
- Markdown syntax (headers, code blocks, separators)
- ASCII tree generation
- String formatting (f-strings)
- Cost-aware generation (omit tree if budget too small)

---

### 9. JSON Serialization

**Description:** Generating deterministic, well-formatted JSON output.

**Why Required:**
- Manifest output is JSON.
- Must include all required fields.
- Must be deterministic (sorted keys, consistent formatting).
- Must handle nested arrays of objects.

**Modules:** `manifest.py`

**Tasks:** T039

**Key Knowledge:**
- `json.dumps()` with `sort_keys=True`, `indent=2`
- `dataclasses.asdict()` for conversion
- Deterministic key ordering
- Nested structure serialization

---

### 10. Error Handling & Graceful Degradation

**Description:** Catching exceptions, producing clear error messages, continuing when possible.

**Why Required:**
- Must not crash on binary files, unreadable files, or permission errors.
- Must produce clear one-line errors for bad input.
- Must use correct exit codes.
- Must never show tracebacks to users.

**Modules:** `cli.py`, `reader.py`, `walker.py`

**Tasks:** T005, T011, T014, T015, T042

**Key Knowledge:**
- Specific exception catching (no bare `except:`)
- Error message formatting
- Exit code assignment
- Graceful degradation (skip bad files, continue processing)
- `try/except` at CLI boundary

---

### 11. Deterministic Output

**Description:** Ensuring identical output across repeated runs.

**Why Required:**
- Hidden tests check for byte-identical output.
- Must sort all lists.
- Must not use randomness.
- Must not use system-dependent behavior.

**Modules:** All modules

**Tasks:** T009, T028, T046

**Key Knowledge:**
- `sorted()` with consistent key functions
- Alphabetical tiebreaking
- No `random`, no `time.time()`, no `os.urandom()`
- No locale-dependent comparisons
- Testing strategy (run twice, compare)

---

### 12. Performance Optimization

**Description:** Writing efficient code that scales to 3,000 files in 30 seconds.

**Why Required:**
- Stretch goal: 3,000 files in < 30 seconds.
- Must avoid O(n²) algorithms.
- Must use efficient I/O.
- Must profile before optimizing.

**Modules:** All modules (especially `walker.py`, `ranker.py`, `budget.py`)

**Tasks:** T008, T028, T033, T047

**Key Knowledge:**
- `os.scandir()` vs `os.listdir()` vs `pathlib.glob()`
- Generator patterns for memory efficiency
- Early termination when budget exhausted
- Set lookups (O(1)) vs list scans (O(n))
- Profiling with `cProfile` or `timeit`

---

### 13. Unit Testing

**Description:** Writing tests that verify module behavior independently.

**Why Required:**
- Each module must be testable in isolation.
- Tests verify acceptance criteria.
- Tests catch regressions during refactoring.
- Must use `unittest` (stdlib only).

**Modules:** `tests/` directory

**Tasks:** T007, T012, T017, T021, T029, T034, T040, T041

**Key Knowledge:**
- `unittest.TestCase` structure
- `setUp()` and `tearDown()` for fixtures
- `assertEqual()`, `assertTrue()`, `assertRaises()`
- Temporary directories with `tempfile.mkdtemp()`
- Mocking with `unittest.mock` (if needed)

---

### 14. Integration Testing

**Description:** Testing the full pipeline end-to-end.

**Why Required:**
- Unit tests verify modules; integration tests verify wiring.
- Must test all CLI flag combinations.
- Must test edge cases (empty dir, binary files, budget overflow).
- Must test determinism (run twice, compare).

**Modules:** `tests/test_integration.py`

**Tasks:** T045, T046, T047

**Key Knowledge:**
- `subprocess.run()` for CLI testing
- Temporary directory fixtures
- File comparison for determinism
- Exit code verification
- Stdout/stderr capture

---

### 15. Documentation Writing

**Description:** Writing clear, concise documentation for users and developers.

**Why Required:**
- README.md must enable 5-minute setup for judges.
- CLAUDE.md must provide context for AI assistants.
- PROMPTS.md must document key prompts.
- JOURNAL.md must answer 5 required questions.

**Modules:** Documentation files

**Tasks:** T048, T049, T050, T051

**Key Knowledge:**
- Technical writing
- Markdown formatting
- Example-driven documentation
- Troubleshooting guides
- Honest self-assessment (JOURNAL)

---

### 16. Dataclass Design

**Description:** Designing clean data structures for inter-module communication.

**Why Required:**
- Modules communicate through dataclasses, not raw dicts.
- Must be self-documenting with type hints.
- Must be serializable for testing.
- Must support equality comparison for testing.

**Modules:** All modules (dataclasses defined in each)

**Tasks:** T013, T028, T033, T039

**Key Knowledge:**
- `@dataclass` decorator
- Type hints (`str`, `int`, `float`, `list`, `dict`, `Path | None`)
- Default values
- `field(default_factory=list)` for mutable defaults
- `__eq__` for comparison (auto-generated by `@dataclass`)

---

## Skills Matrix

| Skill | Difficulty | Risk | Mitigation |
|-------|------------|------|------------|
| Python CLI | Low | Low | Well-documented, standard patterns |
| Filesystem Traversal | Low | Medium | Symlink loops, permissions |
| File Reading | Low | Medium | Binary detection, encoding errors |
| Text Tokenization | Low | Low | Straightforward string operations |
| Ranking Algorithms | Medium | High | Subjective quality, multiple signals |
| Token Estimation | Low | Low | Formula is mandated |
| Budget Management | Medium | High | Off-by-one errors, truncation |
| Markdown Generation | Low | Low | Simple string formatting |
| JSON Serialization | Low | Low | `json.dumps` with options |
| Error Handling | Low | Medium | Must cover all edge cases |
| Deterministic Output | Medium | High | Subtle non-determinism sources |
| Performance Optimization | Medium | Medium | Profile before optimizing |
| Unit Testing | Low | Low | Standard `unittest` patterns |
| Integration Testing | Medium | Medium | Many combinations to cover |
| Documentation Writing | Low | Low | Clear, honest, example-driven |
| Dataclass Design | Low | Low | Standard Python patterns |

---

## Skill Gaps & Mitigations

| Gap | Mitigation |
|-----|------------|
| No prior experience with ranking algorithms | Study weighted scoring, test with varied inputs |
| No prior experience with token estimation | Use mandated formula, verify with edge cases |
| Limited testing experience with determinism | Study common non-determinism sources, test thoroughly |
| Performance optimization may require profiling | Profile early, optimize only if needed |

---

## Learning Resources

| Skill | Resource |
|-------|----------|
| Python CLI | `argparse` documentation |
| Filesystem | `pathlib` documentation |
| Ranking | Weighted scoring tutorials |
| Testing | `unittest` documentation |
| Markdown | CommonMark specification |
| JSON | `json` module documentation |

---

## Team Skill Distribution (If Applicable)

| Team Member | Primary Skills | Secondary Skills |
|-------------|----------------|------------------|
| Member A | CLI, Testing, Documentation | Error Handling, Determinism |
| Member B | Ranking, Budget, Performance | Filesystem, Token Estimation |

---

## Skill Application by Phase

| Phase | Primary Skills | Secondary Skills |
|-------|----------------|------------------|
| Phase 1: Foundation | CLI Development | Error Handling |
| Phase 2: File Discovery | Filesystem Traversal | Deterministic Output |
| Phase 3: File Reading | File Reading, Encoding | Error Handling |
| Phase 4: Noise Detection | Pattern Matching | Dataclass Design |
| Phase 5: Ranking | Ranking Algorithms, Tokenization | Performance |
| Phase 6: Budget | Budget Management, Token Estimation | Error Handling |
| Phase 7: Bundle & Manifest | Markdown Generation, JSON | Token Estimation |
| Phase 8: Integration | Integration Testing, Determinism | All Skills |
| Phase 9: Documentation | Documentation Writing | All Skills |
