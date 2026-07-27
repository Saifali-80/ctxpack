# PROMPTS.md — Key Prompts Used During Development

## Prompt 1: Initial Architecture Design

**What was asked:**
> "Design a pipeline architecture for ctxpack with 8 modules. Each module should have a single responsibility, communicate through dataclasses, and have no circular dependencies. Provide the module list, their responsibilities, and the data flow between them."

**What was received:**
A complete architecture with 8 modules (walker, reader, noise, ranker, budget, bundler, manifest, cli), dataclass definitions for inter-module communication, and a DAG dependency graph.

**What was changed and why:**
- Added `cli.py` as the orchestrator (was initially implicit)
- Renamed `packer.py` to `budget.py` for clarity
- Added `FileContent` dataclass to `reader.py` for structured output
- Changed from class-based to function-based design (simpler, no state needed)

---

## Prompt 2: Ranking Algorithm Design

**What was asked:**
> "Design a multi-signal ranking algorithm for ctxpack that scores files by relevance to a task description. Use 5 signals: keyword overlap (40%), filename match (25%), path relevance (15%), file type bonus (10%), size tiebreaker (10%). Explain each signal, how it's calculated, and why these weights were chosen."

**What was received:**
Detailed scoring functions for each signal, weight justification, normalization approach, and tiebreaking strategy.

**What was changed and why:**
- Added stop word removal (was initially missing — "the", "is", etc. pollute scoring)
- Changed keyword overlap to use content preview (first 512 chars) instead of full file read (performance)
- Added size score as tiebreaker (originally not planned)
- Changed from cosine similarity to simple overlap (simpler, same quality for short task descriptions)

---

## Prompt 3: Budget Management with Truncation

**What was asked:**
> "Implement a greedy packing algorithm that includes files in rank order within a token budget. When a file doesn't fit entirely, truncate it if at least 100 tokens of budget remain. Account for header cost, separator cost, and truncation marker cost. The budget must never be exceeded."

**What was received:**
The `pack_files()` function with header reservation, greedy first-fit, truncation logic, and token accounting.

**What was changed and why:**
- Added `MIN_BUDGET` constant (50 tokens) to reject tiny budgets early
- Changed truncation from 50-token minimum to 100-token minimum (50 was too small to be useful)
- Added truncation marker cost to the budget deduction (was initially forgotten)
- Changed `used` to be recalculated from actual bundle string (estimation had off-by-one issues)

---

## Prompt 4: Deterministic Output Strategy

**What was asked:**
> "How do we ensure byte-identical output across repeated runs? List all sources of non-determinism in a Python CLI tool that reads files and generates output, and provide mitigations for each."

**What was received:**
A comprehensive list: filesystem walk order, dictionary iteration, floating point formatting, path separators, locale-dependent sorting.

**What was changed and why:**
- Added `sorted()` at every recursion level in walker (was only sorting at the end)
- Changed from `os.listdir()` to `os.scandir()` with explicit sort (faster, same determinism)
- Added path normalization to forward slashes in output (Windows produces backslashes)
- Added `sort_keys=True` to JSON output (was initially relying on dict insertion order)

---

## Prompt 5: Error Handling Architecture

**What was asked:**
> "Design the error handling strategy for ctxpack. Modules should raise specific exceptions, cli.py should catch them at the boundary, format clear error messages, and set the correct exit code. No tracebacks should ever be shown to users."

**What was received:**
Custom exception hierarchy (`CliError`, `ArgumentError`, `PathError`), CLI boundary catching, one-line error formatting, and exit code assignment.

**What was changed and why:**
- Initially used `sys.exit()` in validation functions (made testing harder)
- Changed to raising exceptions that `main()` catches (cleaner separation of concerns)
- Added `print_error()` helper for consistent error formatting
- Changed `parse_args()` to let `argparse` handle its own errors (exit code 2 from SystemExit)
