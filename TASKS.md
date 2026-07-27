# TASKS.md — `ctxpack` Task Breakdown

**Version:** 1.0
**Status:** Active
**Date:** 2026-07-27

---

## Legend

| Field | Values |
|-------|--------|
| Priority | P0 (Must Have), P1 (Should Have), P2 (Nice to Have) |
| Status | TODO, IN_PROGRESS, DONE, BLOCKED |
| Owner | CLI Agent, Walker Agent, Reader Agent, Noise Agent, Ranker Agent, Budget Agent, Bundler Agent, Manifest Agent, Integration Agent, Testing Agent |

---

## Phase 1: Foundation (Milestone 1)

### T001: Initialize Git Repository

| Field | Value |
|-------|-------|
| ID | T001 |
| Description | Initialize git repository with `.gitignore` for Python projects |
| Priority | P0 |
| Dependencies | None |
| Estimated Time | 2 minutes |
| Status | TODO |
| Owner | Integration Agent |
| Verification Method | `git log` shows initialized repo |

**Acceptance Criteria:**
- [ ] `git init` executed
- [ ] `.gitignore` created with standard Python patterns
- [ ] Initial commit contains only `SPEC.md`

---

### T002: Create Package Structure

| Field | Value |
|-------|-------|
| ID | T002 |
| Description | Create `ctxpack/` package directory with `__init__.py` and `__main__.py` |
| Priority | P0 |
| Dependencies | T001 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | CLI Agent |
| Verification Method | `python -m ctxpack` runs without import error |

**Acceptance Criteria:**
- [ ] `ctxpack/__init__.py` exists with version string
- [ ] `ctxpack/__main__.py` exists and calls `cli.main()`
- [ ] Package is importable: `python -c "import ctxpack"` works

---

### T003: Create Top-Level Entry Point

| Field | Value |
|-------|-------|
| ID | T003 |
| Description | Create `ctxpack.py` top-level script for `python ctxpack.py` execution |
| Priority | P0 |
| Dependencies | T002 |
| Estimated Time | 2 minutes |
| Status | TODO |
| Owner | CLI Agent |
| Verification Method | `python ctxpack.py --help` shows usage |

**Acceptance Criteria:**
- [ ] `ctxpack.py` exists at project root
- [ ] Imports and calls `ctxpack.cli.main()`
- [ ] `python ctxpack.py --help` displays correct help text

---

### T004: Implement Argument Parsing

| Field | Value |
|-------|-------|
| ID | T004 |
| Description | Implement `cli.py` with `argparse` for all required flags |
| Priority | P0 |
| Dependencies | T002 |
| Estimated Time | 8 minutes |
| Status | TODO |
| Owner | CLI Agent |
| Verification Method | `python ctxpack.py --path . --task "test" --budget 1000` exits 0 |

**Acceptance Criteria:**
- [ ] `--path` flag parsed (required)
- [ ] `--task` flag parsed (required)
- [ ] `--budget` flag parsed (required, integer)
- [ ] `--out` flag parsed (optional)
- [ ] `--manifest` flag parsed (optional)
- [ ] Missing required flags → exit 1 with error message
- [ ] Non-integer budget → exit 1 with error message
- [ ] Negative budget → exit 1 with error message

---

### T005: Implement Path Validation

| Field | Value |
|-------|-------|
| ID | T005 |
| Description | Validate `--path` exists, is a directory, and is readable |
| Priority | P0 |
| Dependencies | T004 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | CLI Agent |
| Verification Method | `python ctxpack.py --path /nonexistent --task "x" --budget 100` exits 2 |

**Acceptance Criteria:**
- [ ] Non-existent path → exit 2, "path not found"
- [ ] Path is a file (not directory) → exit 2, "not a directory"
- [ ] Path exists but not readable → exit 2, "path not readable"
- [ ] Valid path → continues to next step

---

### T006: Implement Main Orchestration Stub

| Field | Value |
|-------|-------|
| ID | T006 |
| Description | Wire `cli.py` main function to parse → validate → print success → exit 0 |
| Priority | P0 |
| Dependencies | T004, T005 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | CLI Agent |
| Verification Method | Valid input exits 0 with success message |

**Acceptance Criteria:**
- [ ] `main()` function returns exit code
- [ ] Successful run prints "Ready for pipeline" to stderr
- [ ] Exit code 0 on success
- [ ] No tracebacks on any input

---

### T007: Write CLI Unit Tests

| Field | Value |
|-------|-------|
| ID | T007 |
| Description | Write `tests/test_cli.py` covering all argument validation paths |
| Priority | P0 |
| Dependencies | T004, T005, T006 |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_cli` passes all tests |

**Acceptance Criteria:**
- [ ] Test: missing `--path` → exit 1
- [ ] Test: missing `--task` → exit 1
- [ ] Test: missing `--budget` → exit 1
- [ ] Test: non-integer budget → exit 1
- [ ] Test: negative budget → exit 1
- [ ] Test: zero budget → exit 1
- [ ] Test: non-existent path → exit 2
- [ ] Test: file path (not dir) → exit 2
- [ ] Test: valid args → exit 0

---

## Phase 2: File Discovery (Milestone 2)

### T008: Implement Basic File Walking

| Field | Value |
|-------|-------|
| ID | T008 |
| Description | Implement `walk_files()` using `os.scandir()` with recursive traversal |
| Priority | P0 |
| Dependencies | T001 |
| Estimated Time | 8 minutes |
| Status | TODO |
| Owner | Walker Agent |
| Verification Method | Walk a test directory, verify all files returned |

**Acceptance Criteria:**
- [ ] Recursively walks all subdirectories
- [ ] Returns relative paths (relative to root)
- [ ] Returns sorted list (alphabetical)
- [ ] Handles empty directory → empty list
- [ ] Handles single file → list with one path

---

### T009: Implement Deterministic Sorting

| Field | Value |
|-------|-------|
| ID | T009 |
| Description | Ensure `walk_files()` sorts at every recursion level for deterministic output |
| Priority | P0 |
| Dependencies | T008 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Walker Agent |
| Verification Method | Run twice, compare output byte-for-byte |

**Acceptance Criteria:**
- [ ] Same directory walked twice produces identical path list
- [ ] Paths are sorted alphabetically at each level
- [ ] Final list is sorted (not just locally sorted)

---

### T010: Implement Symlink Cycle Detection

| Field | Value |
|-------|-------|
| ID | T010 |
| Description | Detect and skip symlink cycles during directory traversal |
| Priority | P1 |
| Dependencies | T008 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Walker Agent |
| Verification Method | Walk directory with symlink loop, verify no infinite loop |

**Acceptance Criteria:**
- [ ] Symlinks are followed
- [ ] Symlink cycles are detected and skipped
- [ ] Non-cyclic symlinks work normally
- [ ] No infinite recursion

---

### T011: Handle Permission Errors in Walker

| Field | Value |
|-------|-------|
| ID | T011 |
| Description | Gracefully skip directories/files that cannot be read due to permissions |
| Priority | P1 |
| Dependencies | T008 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Walker Agent |
| Verification Method | Walk directory with restricted subdirectory, verify no crash |

**Acceptance Criteria:**
- [ ] `PermissionError` on directory → skip silently
- [ ] `PermissionError` on file → skip silently
- [ ] Other readable files still returned
- [ ] No exception escapes

---

### T012: Write Walker Unit Tests

| Field | Value |
|-------|-------|
| ID | T012 |
| Description | Write `tests/test_walker.py` covering walk, sort, symlinks, permissions |
| Priority | P0 |
| Dependencies | T008, T009, T010, T011 |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_walker` passes all tests |

**Acceptance Criteria:**
- [ ] Test: empty directory → empty list
- [ ] Test: flat directory → all files returned
- [ ] Test: nested directory → all files returned
- [ ] Test: deterministic output (run twice, compare)
- [ ] Test: symlink cycle → no infinite loop
- [ ] Test: permission error → graceful skip

---

## Phase 3: File Reading (Milestone 3)

### T013: Implement Basic File Reading

| Field | Value |
|-------|-------|
| ID | T013 |
| Description | Implement `read_file()` that reads text files as UTF-8 |
| Priority | P0 |
| Dependencies | T001 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Reader Agent |
| Verification Method | Read a text file, verify content returned |

**Acceptance Criteria:**
- [ ] Reads UTF-8 text files correctly
- [ ] Returns `FileContent` dataclass
- [ ] Token count calculated with `math.ceil(len(text)/4)`
- [ ] Status set to "ok" for successful reads

---

### T014: Implement Binary File Detection

| Field | Value |
|-------|-------|
| ID | T014 |
| Description | Detect binary files by checking for null bytes in first 8KB |
| Priority | P0 |
| Dependencies | T013 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Reader Agent |
| Verification Method | Read a `.png` file, verify status "binary" |

**Acceptance Criteria:**
- [ ] Files with null bytes detected as binary
- [ ] Status set to "binary" for binary files
- [ ] No content returned for binary files
- [ ] No exception raised

---

### T015: Implement Encoding Error Handling

| Field | Value |
|-------|-------|
| ID | T015 |
| Description | Handle files that are not valid UTF-8 |
| Priority | P0 |
| Dependencies | T013 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Reader Agent |
| Verification Method | Read a Latin-1 file, verify graceful handling |

**Acceptance Criteria:**
- [ ] UTF-8 decode failure → try `latin-1` fallback
- [ ] If fallback fails → status "unreadable"
- [ ] No exception escapes
- [ ] Error message stored in `FileContent.error`

---

### T016: Implement Content Preview

| Field | Value |
|-------|-------|
| ID | T016 |
| Description | Implement `read_preview()` to read first 512 characters for ranking |
| Priority | P0 |
| Dependencies | T013 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Reader Agent |
| Verification Method | Read preview of large file, verify truncated to 512 chars |

**Acceptance Criteria:**
- [ ] Returns first 512 characters (or less if file is shorter)
- [ ] Does not read entire file into memory
- [ ] Returns empty string for empty files
- [ ] Returns empty string for binary files

---

### T017: Write Reader Unit Tests

| Field | Value |
|-------|-------|
| ID | T017 |
| Description | Write `tests/test_reader.py` covering read, binary, encoding, preview |
| Priority | P0 |
| Dependencies | T013, T014, T015, T016 |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_reader` passes all tests |

**Acceptance Criteria:**
- [ ] Test: normal text file → content returned
- [ ] Test: empty file → empty content
- [ ] Test: binary file → status "binary"
- [ ] Test: non-UTF-8 file → graceful handling
- [ ] Test: preview of large file → 512 chars max
- [ ] Test: token count correct for all cases

---

## Phase 4: Noise Detection (Milestone 4)

### T018: Implement Path-Based Noise Patterns

| Field | Value |
|-------|-------|
| ID | T018 |
| Description | Implement noise detection for `.git`, `node_modules`, `__pycache__`, etc. |
| Priority | P0 |
| Dependencies | T001 |
| Estimated Time | 8 minutes |
| Status | TODO |
| Owner | Noise Agent |
| Verification Method | Check `.git/` directory, verify detected as noise |

**Acceptance Criteria:**
- [ ] `.git/` → noise
- [ ] `node_modules/` → noise
- [ ] `__pycache__/` → noise
- [ ] `venv/`, `.venv/`, `env/` → noise
- [ ] `build/`, `dist/`, `out/` → noise
- [ ] `README.md` → not noise
- [ ] `src/main.py` → not noise

---

### T019: Implement Extension-Based Noise Detection

| Field | Value |
|-------|-------|
| ID | T019 |
| Description | Detect noise by file extension (`.pyc`, `.class`, `.o`, etc.) |
| Priority | P0 |
| Dependencies | T018 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Noise Agent |
| Verification Method | Check `test.pyc`, verify detected as noise |

**Acceptance Criteria:**
- [ ] `.pyc`, `.pyo` → noise
- [ ] `.class`, `.o`, `.so`, `.dll` → noise
- [ ] `.min.js`, `.min.css` → noise
- [ ] `.map` → noise
- [ ] `.png`, `.jpg`, `.gif`, `.ico` → noise
- [ ] `.zip`, `.tar`, `.gz` → noise
- [ ] `.py`, `.js`, `.ts` → not noise

---

### T020: Implement Size-Based Noise Detection

| Field | Value |
|-------|-------|
| ID | T020 |
| Description | Detect files > 100KB as likely noise |
| Priority | P1 |
| Dependencies | T018 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Noise Agent |
| Verification Method | Check 150KB file, verify detected as noise |

**Acceptance Criteria:**
- [ ] File > 100KB → noise
- [ ] File ≤ 100KB → not noise (by size)
- [ ] Reason string includes file size

---

### T021: Write Noise Unit Tests

| Field | Value |
|-------|-------|
| ID | T021 |
| Description | Write `tests/test_noise.py` covering all noise detection patterns |
| Priority | P0 |
| Dependencies | T018, T019, T020 |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_noise` passes all tests |

**Acceptance Criteria:**
- [ ] Test: noise directories detected
- [ ] Test: noise extensions detected
- [ ] Test: oversized files detected
- [ ] Test: clean files not flagged
- [ ] Test: reason strings are descriptive

---

## Phase 5: Ranking Engine (Milestone 5)

### T022: Implement Tokenization

| Field | Value |
|-------|-------|
| ID | T022 |
| Description | Implement `_tokenize()` and `_remove_stop_words()` functions |
| Priority | P0 |
| Dependencies | None |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Ranker Agent |
| Verification Method | Tokenize "The quick brown fox" → ["quick", "brown", "fox"] |

**Acceptance Criteria:**
- [ ] Splits on non-alphanumeric characters
- [ ] Converts to lowercase
- [ ] Removes stop words
- [ ] Returns empty list for empty input
- [ ] Returns empty list for stop-word-only input

---

### T023: Implement Keyword Overlap Scoring

| Field | Value |
|-------|-------|
| ID | T023 |
| Description | Implement `_keyword_overlap()` to score content against task |
| Priority | P0 |
| Dependencies | T022 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Ranker Agent |
| Verification Method | Task "add tests" vs content "def test_add" → high score |

**Acceptance Criteria:**
- [ ] Returns float in [0.0, 1.0]
- [ ] Higher score when more task words found in content
- [ ] Score 1.0 when all task words found
- [ ] Score 0.0 when no task words found
- [ ] Uses first 512 chars of content for matching

---

### T024: Implement Filename Match Scoring

| Field | Value |
|-------|-------|
| ID | T024 |
| Description | Implement `_filename_match()` to score filename against task |
| Priority | P0 |
| Dependencies | T022 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Ranker Agent |
| Verification Method | Task "add tests" vs filename "test_main.py" → high score |

**Acceptance Criteria:**
- [ ] Returns float in [0.0, 1.0]
- [ ] Splits filename (without extension) into words
- [ ] Counts task words found in filename words
- [ ] Higher match → higher score

---

### T025: Implement Path Relevance Scoring

| Field | Value |
|-------|-------|
| ID | T025 |
| Description | Implement `_path_relevance()` to score directory path against task |
| Priority | P0 |
| Dependencies | T022 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Ranker Agent |
| Verification Method | Task "fix auth" vs path "src/auth/login.py" → high score |

**Acceptance Criteria:**
- [ ] Returns float in [0.0, 1.0]
- [ ] Splits path into words
- [ ] Counts task words found in path words

---

### T026: Implement File Type Bonus

| Field | Value |
|-------|-------|
| ID | T026 |
| Description | Implement `_file_type_bonus()` for source code vs data files |
| Priority | P1 |
| Dependencies | None |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Ranker Agent |
| Verification Method | `.py` file → 1.0, `.json` file → 0.6, `.png` file → 0.2 |

**Acceptance Criteria:**
- [ ] Source code extensions → 1.0
- [ ] Config/documentation extensions → 0.6
- [ ] Web extensions → 0.5
- [ ] Script extensions → 0.4
- [ ] Other extensions → 0.2

---

### T027: Implement Size Score

| Field | Value |
|-------|-------|
| ID | T027 |
| Description | Implement `_size_score()` as tiebreaker for smaller files |
| Priority | P1 |
| Dependencies | None |
| Estimated Time | 2 minutes |
| Status | TODO |
| Owner | Ranker Agent |
| Verification Method | 100-token file → 1.0, 5000-token file → 0.0 |

**Acceptance Criteria:**
- [ ] Small files (< 100 tokens) → 1.0
- [ ] Large files (> 5000 tokens) → 0.0
- [ ] Linear interpolation between

---

### T028: Implement Main Ranking Function

| Field | Value |
|-------|-------|
| ID | T028 |
| Description | Implement `rank_files()` that combines all signals with weights |
| Priority | P0 |
| Dependencies | T022, T023, T024, T025, T026, T027 |
| Estimated Time | 8 minutes |
| Status | TODO |
| Owner | Ranker Agent |
| Verification Method | Rank files for "add tests", verify test files ranked higher |

**Acceptance Criteria:**
- [ ] Calculates weighted sum for each file
- [ ] Sorts by score descending
- [ ] Tiebreaks by path ascending (alphabetical)
- [ ] Returns list of `RankedFile` dataclasses
- [ ] Deterministic: same input → same output

---

### T029: Write Ranker Unit Tests

| Field | Value |
|-------|-------|
| ID | T029 |
| Description | Write `tests/test_ranker.py` covering tokenization, scoring, ranking |
| Priority | P0 |
| Dependencies | T022-T028 |
| Estimated Time | 12 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_ranker` passes all tests |

**Acceptance Criteria:**
- [ ] Test: tokenization with stop words
- [ ] Test: keyword overlap scoring
- [ ] Test: filename match scoring
- [ ] Test: path relevance scoring
- [ ] Test: file type bonus values
- [ ] Test: size score values
- [ ] Test: ranking order is correct
- [ ] Test: tiebreaking is deterministic
- [ ] Test: empty task → all files ranked equally

---

## Phase 6: Budget Management (Milestone 6)

### T030: Implement Token Counting

| Field | Value |
|-------|-------|
| ID | T030 |
| Description | Implement `count_tokens()` with exact formula `math.ceil(len(text)/4)` |
| Priority | P0 |
| Dependencies | None |
| Estimated Time | 2 minutes |
| Status | TODO |
| Owner | Budget Agent |
| Verification Method | `count_tokens("abcd")` → 1, `count_tokens("abcde")` → 2 |

**Acceptance Criteria:**
- [ ] Empty string → 0 tokens
- [ ] 4 chars → 1 token
- [ ] 5 chars → 2 tokens
- [ ] Uses `math.ceil`, not `int()`
- [ ] Deterministic across platforms

---

### T031: Implement Header Cost Calculation

| Field | Value |
|-------|-------|
| ID | T031 |
| Description | Calculate token cost of bundle header (task, budget, file count, separators) |
| Priority | P0 |
| Dependencies | T030 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Budget Agent |
| Verification Method | Calculate header cost, verify reasonable estimate |

**Acceptance Criteria:**
- [ ] Includes task description tokens
- [ ] Includes "Budget: NNNN tokens" tokens
- [ ] Includes "Files included: N" tokens
- [ ] Includes separator tokens
- [ ] Cost is deterministic

---

### T032: Implement Truncation Logic

| Field | Value |
|-------|-------|
| ID | T032 |
| Description | Implement smart head truncation when file exceeds remaining budget |
| Priority | P0 |
| Dependencies | T030, T031 |
| Estimated Time | 8 minutes |
| Status | TODO |
| Owner | Budget Agent |
| Verification Method | Large file with small budget → truncated with marker |

**Acceptance Criteria:**
- [ ] File fits → include full content
- [ ] File doesn't fit, 100+ tokens remain → truncate with marker
- [ ] File doesn't fit, < 100 tokens remain → skip entirely
- [ ] Truncation marker included in token count
- [ ] Marker text: `[truncated — original file is N tokens, only M tokens fit]`

---

### T033: Implement Packing Algorithm

| Field | Value |
|-------|-------|
| ID | T033 |
| Description | Implement `pack_files()` greedy algorithm: rank order, first-fit |
| Priority | P0 |
| Dependencies | T031, T032 |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Budget Agent |
| Verification Method | Pack files within budget, verify total ≤ budget |

**Acceptance Criteria:**
- [ ] Reserves header cost first
- [ ] Iterates in rank order
- [ ] Includes files that fit
- [ ] Truncates files that partially fit
- [ ] Skips files that don't fit
- [ ] Stops when budget exhausted
- [ ] Returns `PackingResult` with all data

---

### T034: Write Budget Unit Tests

| Field | Value |
|-------|-------|
| ID | T034 |
| Description | Write `tests/test_budget.py` covering token counting, packing, truncation |
| Priority | P0 |
| Dependencies | T030-T033 |
| Estimated Time | 12 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_budget` passes all tests |

**Acceptance Criteria:**
- [ ] Test: token counting formula
- [ ] Test: header cost calculation
- [ ] Test: all files fit → all included
- [ ] Test: budget too small → files skipped
- [ ] Test: truncation works correctly
- [ ] Test: truncation marker token cost included
- [ ] Test: budget never exceeded
- [ ] Test: packing result has correct counts

---

## Phase 7: Bundle & Manifest (Milestone 7)

### T035: Implement Bundle Header Generation

| Field | Value |
|-------|-------|
| ID | T035 |
| Description | Generate markdown header with task, budget, and file count |
| Priority | P0 |
| Dependencies | T030 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Bundler Agent |
| Verification Method | Generate header, verify contains correct values |

**Acceptance Criteria:**
- [ ] Header starts with `# Context Bundle`
- [ ] Includes task description (truncated to 200 chars if needed)
- [ ] Includes budget
- [ ] Includes file count
- [ ] Token cost is accurate

---

### T036: Implement Project Tree Generation

| Field | Value |
|-------|-------|
| ID | T036 |
| Description | Generate ASCII project tree showing only included files |
| Priority | P1 |
| Dependencies | T035 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Bundler Agent |
| Verification Method | Generate tree, verify correct structure |

**Acceptance Criteria:**
- [ ] Shows only included files
- [ ] Uses ASCII tree characters
- [ ] Indented correctly
- [ ] Cost estimated before generation
- [ ] Omitted if cost exceeds remaining budget

---

### T037: Implement File Section Generation

| Field | Value |
|-------|-------|
| ID | T037 |
| Description | Generate markdown sections for each included file |
| Priority | P0 |
| Dependencies | T035 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Bundler Agent |
| Verification Method | Generate section, verify correct format |

**Acceptance Criteria:**
- [ ] Each section starts with `## File: {path}`
- [ ] Content included verbatim
- [ ] Sections separated by `---`
- [ ] Truncated files have marker at end

---

### T038: Implement Bundle Assembly

| Field | Value |
|-------|-------|
| ID | T038 |
| Description | Assemble complete bundle from header, tree, and file sections |
| Priority | P0 |
| Dependencies | T035, T036, T037 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Bundler Agent |
| Verification Method | Generate bundle, verify complete and correct |

**Acceptance Criteria:**
- [ ] Bundle contains header
- [ ] Bundle contains tree (if budget allows)
- [ ] Bundle contains all file sections
- [ ] Total token count matches `used` in manifest
- [ ] Output is valid markdown

---

### T039: Implement Manifest Generation

| Field | Value |
|-------|-------|
| ID | T039 |
| Description | Generate manifest JSON with all required fields |
| Priority | P0 |
| Dependencies | T033 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Manifest Agent |
| Verification Method | Generate manifest, verify schema matches spec |

**Acceptance Criteria:**
- [ ] Contains `budget` field
- [ ] Contains `used` field
- [ ] Contains `included` array
- [ ] Contains `excluded` array
- [ ] Each included entry has `path`, `tokens`, `reason`
- [ ] Each excluded entry has `path`, `reason`
- [ ] `used` ≤ `budget`
- [ ] Every discovered file in exactly one array
- [ ] JSON is sorted and indented

---

### T040: Write Bundler Unit Tests

| Field | Value |
|-------|-------|
| ID | T040 |
| Description | Write `tests/test_bundler.py` covering header, tree, sections, assembly |
| Priority | P0 |
| Dependencies | T035-T038 |
| Estimated Time | 8 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_bundler` passes all tests |

**Acceptance Criteria:**
- [ ] Test: header generation
- [ ] Test: tree generation
- [ ] Test: file section generation
- [ ] Test: bundle assembly
- [ ] Test: truncated file marker
- [ ] Test: tree omitted when budget too small

---

### T041: Write Manifest Unit Tests

| Field | Value |
|-------|-------|
| ID | T041 |
| Description | Write `tests/test_manifest.py` covering schema correctness |
| Priority | P0 |
| Dependencies | T039 |
| Estimated Time | 8 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_manifest` passes all tests |

**Acceptance Criteria:**
- [ ] Test: schema has all required fields
- [ ] Test: included entries have correct keys
- [ ] Test: excluded entries have correct keys
- [ ] Test: every file accounted for
- [ ] Test: JSON is deterministic

---

## Phase 8: Integration (Milestone 8)

### T042: Wire Full Pipeline

| Field | Value |
|-------|-------|
| ID | T042 |
| Description | Wire walker → reader → noise → ranker → budget → bundle → manifest in `cli.py` |
| Priority | P0 |
| Dependencies | T006-T041 |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Integration Agent |
| Verification Method | Run full pipeline, verify output is correct |

**Acceptance Criteria:**
- [ ] Pipeline runs end-to-end without errors
- [ ] Output written to `--out` or stdout
- [ ] Manifest written to `--manifest` or summary to stderr
- [ ] Exit code 0 on success

---

### T043: Implement Output Routing

| Field | Value |
|-------|-------|
| ID | T043 |
| Description | Route bundle output to `--out` file or stdout, manifest to `--manifest` or stderr |
| Priority | P0 |
| Dependencies | T042 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Integration Agent |
| Verification Method | Test with and without `--out` and `--manifest` flags |

**Acceptance Criteria:**
- [ ] `--out` specified → write to file
- [ ] `--out` omitted → write to stdout
- [ ] `--manifest` specified → write JSON to file
- [ ] `--manifest` omitted → print one-line summary to stderr
- [ ] Summary format: `"Packed {N} files ({used}/{budget} tokens)"`

---

### T044: Implement Budget Recalculation

| Field | Value |
|-------|-------|
| ID | T044 |
| Description | After bundle generation, recalculate `used` from actual output string |
| Priority | P0 |
| Dependencies | T042 |
| Estimated Time | 3 minutes |
| Status | TODO |
| Owner | Integration Agent |
| Verification Method | Compare estimated `used` with actual, verify accurate |

**Acceptance Criteria:**
- [ ] `used` = `count_tokens(actual_bundle_string)`
- [ ] Manifest reflects actual token count
- [ ] Any estimation errors are corrected

---

### T045: Write Integration Tests

| Field | Value |
|-------|-------|
| ID | T045 |
| Description | Write `tests/test_integration.py` covering full pipeline scenarios |
| Priority | P0 |
| Dependencies | T042-T044 |
| Estimated Time | 15 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | `python -m unittest tests.test_integration` passes all tests |

**Acceptance Criteria:**
- [ ] Test: full pipeline happy path
- [ ] Test: output to file
- [ ] Test: manifest to file
- [ ] Test: output to stdout
- [ ] Test: summary to stderr
- [ ] Test: empty directory
- [ ] Test: budget too small
- [ ] Test: single large file
- [ ] Test: binary files present
- [ ] Test: noise files filtered
- [ ] Test: determinism (run twice, compare)

---

### T046: Test Determinism

| Field | Value |
|-------|-------|
| ID | T046 |
| Description | Verify byte-identical output across repeated runs |
| Priority | P0 |
| Dependencies | T045 |
| Estimated Time | 5 minutes |
| Status | TODO |
| Owner | Integration Agent |
| Verification Method | Run twice with same input, diff output files |

**Acceptance Criteria:**
- [ ] Bundle output is byte-identical
- [ ] Manifest output is byte-identical
- [ ] Stderr output is byte-identical
- [ ] Test passes 10 times in a row

---

### T047: Test Hidden Test Categories

| Field | Value |
|-------|-------|
| ID | T047 |
| Description | Create test fixtures for all hidden test categories |
| Priority | P0 |
| Dependencies | T045 |
| Estimated Time | 15 minutes |
| Status | TODO |
| Owner | Testing Agent |
| Verification Method | Run against each category, verify graceful handling |

**Acceptance Criteria:**
- [ ] Empty directory → exit 0, empty bundle
- [ ] Near-empty directory → works correctly
- [ ] Single file larger than budget → truncated or skipped
- [ ] Very small budget (1, 10, 100) → error or minimal output
- [ ] Binary files → skipped without crash
- [ ] Non-UTF-8 files → skipped without crash
- [ ] 3000+ files → completes in < 30 seconds
- [ ] AI manipulation text → not fooled, ranks normally
- [ ] Invalid arguments → exit 1
- [ ] Missing paths → exit 2

---

## Phase 9: Documentation (Final)

### T048: Write README.md

| Field | Value |
|-------|-------|
| ID | T048 |
| Description | Write README.md enabling 5-minute setup for judges |
| Priority | P0 |
| Dependencies | T046 |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Documentation Agent |
| Verification Method | Fresh clone, follow README, tool works in < 5 minutes |

**Acceptance Criteria:**
- [ ] Installation instructions (none needed — stdlib only)
- [ ] Usage examples
- [ ] All flags documented
- [ ] Exit codes documented
- [ ] Troubleshooting section
- [ ] Example output

---

### T049: Write CLAUDE.md

| Field | Value |
|-------|-------|
| ID | T049 |
| Description | Write CLAUDE.md context file for AI assistant driving development |
| Priority | P0 |
| Dependencies | None |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Documentation Agent |
| Verification Method | Claude Code reads CLAUDE.md and understands the project |

**Acceptance Criteria:**
- [ ] Project overview
- [ ] Architecture summary
- [ ] Key design decisions
- [ ] How to run and test
- [ ] Common pitfalls
- [ ] File organization

---

### T050: Write PROMPTS.md

| Field | Value |
|-------|-------|
| ID | T050 |
| Description | Document the 5 most important prompts used during development |
| Priority | P0 |
| Dependencies | All |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Documentation Agent |
| Verification Method | 5 prompts documented with context, output, and changes |

**Acceptance Criteria:**
- [ ] 5 prompts documented
- [ ] Each includes: what was asked, what was received, what was changed
- [ ] Prompts cover key architectural decisions

---

### T051: Write JOURNAL.md

| Field | Value |
|-------|-------|
| ID | T051 |
| Description | Answer the 5 required questions in JOURNAL.md |
| Priority | P0 |
| Dependencies | All |
| Estimated Time | 10 minutes |
| Status | TODO |
| Owner | Documentation Agent |
| Verification Method | All 5 questions answered honestly and specifically |

**Acceptance Criteria:**
- [ ] Q1: Three decisions with rejected alternatives
- [ ] Q2: Hardest bug and root cause
- [ ] Q3: What Claude Code got wrong
- [ ] Q4: What we'd do with two more hours
- [ ] Q5: Who wrote what

---

## Task Summary

| Phase | Tasks | Total Estimated Time |
|-------|-------|---------------------|
| Foundation (M1) | T001-T007 | 33 minutes |
| File Discovery (M2) | T008-T012 | 29 minutes |
| File Reading (M3) | T013-T017 | 28 minutes |
| Noise Detection (M4) | T018-T021 | 26 minutes |
| Ranking Engine (M5) | T022-T029 | 41 minutes |
| Budget Management (M6) | T030-T034 | 35 minutes |
| Bundle & Manifest (M7) | T035-T041 | 44 minutes |
| Integration (M8) | T042-T047 | 53 minutes |
| Documentation (Final) | T048-T051 | 40 minutes |
| **Total** | **51 tasks** | **329 minutes (~5.5 hours)** |

---

## Critical Path

The critical path (longest dependency chain) is:

```
T001 → T002 → T004 → T005 → T006 → T042 → T043 → T044 → T045 → T046 → T048
```

Estimated critical path time: **~60 minutes**

This means the minimum time to a working tool (without parallelism) is about 1 hour. With parallel work, this can be reduced to ~45 minutes.

---

## Task Dependencies (Visual)

```
T001 ─┬─→ T002 ─┬─→ T003
      │         ├─→ T004 ──→ T005 ──→ T006 ──→ T042 ──→ T043 ──→ T044
      │         │                                            │
      │         └─→ T007                                   T045 ──→ T046 ──→ T048
      │                                                      │
      ├─→ T008 ──→ T009 ──→ T012                           T047
      │    │
      │    ├─→ T010
      │    └─→ T011
      │
      ├─→ T013 ──→ T014 ──→ T017
      │    │
      │    └─→ T015
      │    └─→ T016
      │
      ├─→ T018 ──→ T019 ──→ T021
      │    │
      │    └─→ T020
      │
      ├─→ T022 ──→ T023 ──→ T028 ──→ T029
      │    │         │
      │    ├─→ T024  │
      │    ├─→ T025  │
      │    └─→ T026  │
      │    └─→ T027 ─┘
      │
      ├─→ T030 ──→ T031 ──→ T032 ──→ T033 ──→ T034
      │                          │
      │                          └─→ T039 ──→ T041
      │
      ├─→ T035 ──→ T036 ──→ T038 ──→ T040
      │    │
      │    └─→ T037
      │
      └─→ T049
          T050
          T051
```
