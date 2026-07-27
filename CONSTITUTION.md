# CONSTITUTION.md — Engineering Constitution for `ctxpack`

## Status

**Immutable** — changes require explicit team approval and are logged below.

| Date | Change | Approved By |
|------|--------|-------------|
| 2026-07-27 | Initial constitution created | — |

---

## 1. Engineering Principles

1. **Correctness first.** A fast wrong answer is worse than a slow right one.
2. **Honest output.** The tool reports what it included, what it excluded, and why — no silent omissions.
3. **Determinism.** Same input always produces byte-identical output. No randomness, no system-dependent behavior.
4. **Offline-first.** Zero network calls. The tool works on an air-gapped machine.
5. **Minimal surface area.** Every function, every flag, every file must justify its existence.
6. **Fail loudly and clearly.** Bad input produces a readable one-line error and the correct exit code — never a raw traceback.
7. **Budget is sacred.** The token budget is a hard ceiling. Not one token over. Ever.
8. **Spec-driven development.** The spec is written before the code. The code follows the spec. Not the other way around.
9. **Simplicity is a feature.** If a clever trick can be replaced with a straightforward loop, use the loop.
10. **Explain your choices.** Every design decision is documented with reasoning, rejected alternatives, and trade-offs.

---

## 2. Coding Standards

### 2.1 Python Version and Style

- **Python 3.10+** only. Use `match` statements, `X | Y` union types, and modern pathlib.
- Follow PEP 8. No exceptions.
- Maximum line length: 100 characters.
- Use type hints on all function signatures.
- Use `pathlib.Path` for all filesystem operations. No `os.path`.
- Use `dataclasses` for structured data. No raw dicts where a type is warranted.

### 2.2 Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Files/modules | `snake_case.py` | `ranker.py`, `token_counter.py` |
| Functions | `snake_case()` | `rank_files()` |
| Classes | `PascalCase` | `FileRanker` |
| Constants | `UPPER_SNAKE` | `TOKEN_RATIO` |
| CLI flags | `--kebab-case` | `--token-budget` |
| Variables | `snake_case` | `file_path` |

### 2.3 Import Order

1. Standard library
2. Project modules (relative imports within package)

No third-party imports. Enforced by policy and review.

### 2.4 Docstrings

- Every public function and class has a docstring.
- Use Google-style docstrings.
- Document *purpose*, not *implementation*.
- No docstrings on private helpers where the name is self-documenting.

### 2.5 Comments

- No comments that restate the code.
- Comments explain *why*, not *what*.
- Complex algorithms get explanatory comments.
- TODO comments use format: `# TODO(username): description`

---

## 3. Simplicity Policy

- **YAGNI.** Do not build features that are not in the spec.
- **No premature abstraction.** Duplicate a pattern twice before extracting it.
- **No clever one-liners** if a 3-line readable version exists.
- **No metaclasses, descriptors, or monkey-patching.**
- **No dynamic imports or `eval`.**
- Prefer standard library over any custom implementation when both exist.

---

## 4. Readability Policy

- Code is read 10x more than it is written. Optimize for the reader.
- Functions should be **under 30 lines**. If longer, split.
- Files should be **under 300 lines**. If longer, split.
- Early returns over deep nesting.
- Named constants over magic numbers.
- Clear data flow: inputs in, outputs out, no hidden state mutation.

---

## 5. Deterministic Behavior

- **No randomness.** No `random`, no `os.urandom`, no timestamps in output.
- **No filesystem-dependent ordering.** Always sort directory listings.
- **No system-dependent behavior.** No locale-dependent comparisons.
- **Sorting stability.** Use `sorted()` with a consistent key function. Tiebreak by path alphabetically.
- **Byte-identical output.** The same command run twice on the same machine with the same input must produce files with identical bytes.

---

## 6. Offline-First Philosophy

- Zero network calls at runtime.
- No `requests`, `urllib`, `httpx`, or any HTTP client.
- No DNS resolution, no socket connections.
- All logic is self-contained in the Python standard library.
- The tool must work on a machine with no internet connection.

---

## 7. Python Standard Library Only

- **Only modules from the Python 3.10+ standard library.**
- Commonly allowed: `pathlib`, `os`, `sys`, `math`, `json`, `argparse`, `fnmatch`, `re`, `hashlib`, `io`, `logging`, `dataclasses`, `enum`, `typing`, `collections`, `textwrap`, `shutil`, `stat`.
- **Never**: `tiktoken`, `requests`, `click`, `rich`, or any third-party package.
- If a standard library module does not exist for a need, implement it yourself.

---

## 8. Error Handling Philosophy

- **Catch specific exceptions.** Never `except Exception`.
- **Fail with a clear message.** One line, written to stderr.
- **Use exit codes correctly.** 0 = success, 1 = bad arguments, 2 = path problems.
- **Never show tracebacks to users.** All exceptions are caught at the CLI boundary.
- **Degrade gracefully.** An unreadable file is skipped and logged, not a crash.
- Log the error, set the exit code, exit.

---

## 9. Logging Philosophy

- **No logging framework.** Use `sys.stderr.write()` for user-facing messages.
- The manifest is the primary logging mechanism — it accounts for every file.
- Stderr gets: one-line summary (when `--manifest` is omitted), or error messages.
- No debug logging in production code.
- Keep user-facing output minimal and actionable.

---

## 10. Testing Philosophy

- **Test the contract, not the implementation.** Tests should pass even if internals are refactored.
- **Edge cases are first-class.** Empty inputs, huge inputs, binary files, missing paths.
- **Determinism tests.** Run the same command twice, assert byte-identical output.
- **Budget tests.** Assert the output never exceeds the budget.
- **Use `unittest`** — standard library, no external dependencies.
- **No test files shipped to production.** Tests live in a `tests/` directory.

---

## 11. Documentation Philosophy

- **README.md** enables a new user to run the tool in under 5 minutes.
- **CLAUDE.md** provides context for AI assistants driving development.
- **PROMPTS.md** documents the 5 most important prompts used.
- **JOURNAL.md** answers the 5 required questions honestly.
- **SPEC.md** is the authoritative design document, written before code.
- Documentation is a deliverable, not an afterthought.

---

## 12. Refactoring Rules

- **Refactor after every working milestone.** Don't let debt accumulate.
- **Refactor toward the architecture.** If the code drifts from the architecture doc, fix the code.
- **No refactoring during a bug hunt.** Fix the bug first, refactor second.
- **Every refactor must pass all existing tests.** If tests break, the refactor is wrong.
- **Extract functions** when a block of code appears twice or when a function exceeds 30 lines.

---

## 13. Performance Goals

- **Correctness first**, performance second.
- Target: process 3,000 files in under 30 seconds (stretch goal).
- Avoid O(n²) algorithms on file lists when O(n log n) is available.
- Use generators over lists when streaming is possible.
- Profile before optimizing. No premature optimization.

---

## 14. File Organization

```
ctxpack/
├── ctxpack/
│   ├── __init__.py
│   ├── __main__.py          # Entry point: python -m ctxpack
│   ├── cli.py               # Argument parsing, exit codes
│   ├── walker.py            # Filesystem traversal
│   ├── reader.py            # File reading, encoding handling
│   ├── ranker.py            # Relevance ranking logic
│   ├── noise.py             # Noise detection
│   ├── budget.py            # Budget management, token counting
│   ├── bundler.py           # Bundle generation (markdown output)
│   └── manifest.py          # Manifest generation
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_ranker.py
│   ├── test_budget.py
│   ├── test_manifest.py
│   ├── test_bundler.py
│   ├── test_walker.py
│   ├── test_reader.py
│   └── test_integration.py
├── SPEC.md
├── CLAUDE.md
├── PROMPTS.md
├── JOURNAL.md
├── CONSTITUTION.md
├── ARCHITECTURE.md
├── PLAN.md
├── TASKS.md
├── SKILLS.md
├── AGENTS.md
├── README.md
└── ctxpack.py               # Top-level entry: python ctxpack.py ...
```

Each module has a **single responsibility**. Modules communicate through well-defined interfaces, not shared state.

---

## 15. Git Commit Policy

- **First commit**: `SPEC.md` only. No code. This is checked by timestamp.
- **Incremental commits** at each milestone. No single dump at the end.
- **Commit messages** are imperative, concise, < 72 characters.
  - Good: "Add file ranking module with keyword-based scoring"
  - Bad: "worked on ranking"
- **No secrets, keys, or credentials** in any commit.
- **No binary files** except what is necessary.
- **Commit often.** Small commits are easier to review and revert.

---

## 16. Review Policy

- Every file is reviewed by at least one person other than the author before merge.
- Review checklist:
  - [ ] Follows the Constitution
  - [ ] Matches the SPEC
  - [ ] Has type hints
  - [ ] Has docstrings on public interfaces
  - [ ] Handles errors gracefully
  - [ ] Is deterministic
  - [ ] Does not exceed the budget
  - [ ] Tests pass
- During the hackathon, self-review is acceptable but must be documented.

---

## 17. Code Ownership

- The team owns the code, not any individual.
- Any team member must be able to explain any component.
- If you write it, you own it until it is handed off.
- If you modify it, you inherit ownership of the change.

---

## 18. Definition of Clean Code

Clean code in this project:

1. **Runs correctly** — passes all tests, respects the budget, is deterministic.
2. **Is readable** — a new team member can understand it in 5 minutes.
3. **Is simple** — no clever tricks, no unnecessary abstractions.
4. **Is honest** — the manifest accounts for every file, the exit code reflects reality.
5. **Is well-organized** — each module has one job, each function does one thing.
6. **Is documented** — the spec explains the design, the README explains the usage.
7. **Is testable** — functions take inputs and return outputs, side effects are isolated.
8. **Is maintainable** — changes in one module don't cascade to others.

---

## 19. Anti-Patterns (Explicitly Banned)

| Anti-Pattern | Why It Is Banned |
|--------------|------------------|
| Global mutable state | Destroys determinism and testability |
| God functions (>50 lines) | Impossible to review or test |
| Stringly-typed data | Use dataclasses or typed structures |
| Bare `except:` | Masks bugs, makes debugging impossible |
| `import *` | Pollutes namespace, hides dependencies |
| Hardcoded paths | Breaks portability |
| Magic numbers | Use named constants |
| Side effects in constructors | Makes testing difficult |
| Circular imports | Indicates poor module design |

---

## 20. Acceptance Criteria for the Project

The project is **done** when:

- [ ] Every MUST requirement from the brief is implemented and tested.
- [ ] Every SHOULD requirement is implemented and tested.
- [ ] STRETCH goals are attempted if time permits.
- [ ] The SPEC.md is complete and was committed before any code.
- [ ] The CLI contract works exactly as specified.
- [ ] The manifest accounts for every file in the target directory.
- [ ] The budget is never exceeded.
- [ ] Output is byte-identical across repeated runs.
- [ ] Non-text files are handled gracefully.
- [ ] Invalid inputs produce clear error messages and correct exit codes.
- [ ] README.md enables a judge to run the tool in under 5 minutes.
- [ ] CLAUDE.md is a high-quality context file.
- [ ] PROMPTS.md documents the 5 most important prompts.
- [ ] JOURNAL.md answers all 5 questions.
- [ ] Git history shows incremental development starting with SPEC.md.
