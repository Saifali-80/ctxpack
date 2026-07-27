# JOURNAL.md — Post-Mortem

## 1. Three Decisions We Made, and What We Rejected

### Decision 1: Ranking Algorithm
**Chose:** Weighted keyword scoring with 5 signals (keyword overlap, filename match, path relevance, file type bonus, size tiebreaker).

**Rejected:**
- **TF-IDF / BM25:** Overkill for short task descriptions. Requires building a corpus vocabulary. Adds complexity without proportional benefit for this use case.
- **Import graph analysis:** Requires AST parsing. Brittle for non-Python projects. Does not generalize.
- **Embedding similarity:** Requires a model (network call or local). Violates offline-first and stdlib-only constraints.

**Why we chose it:** Simple, fast, deterministic, offline, cross-language. The multi-signal approach is more robust than any single signal. Easy to explain in the viva.

### Decision 2: Truncation Strategy
**Chose:** Smart head truncation with 100-token minimum.

**Rejected:**
- **Exclude entirely:** Wasteful. A 5000-token file with 2000 tokens of budget left could provide significant value if partially included.
- **Smart slice (middle extraction):** Complex to implement well. Requires understanding file structure (functions, classes). Does not generalize across languages.
- **Recursive splitting:** Extremely complex. A file is an atomic unit in this design.

**Why we chose it:** Head truncation is simple, predictable, and captures the most recently written code (common pattern). Most well-structured files put important content near the top.

### Decision 3: Noise Detection Method
**Chose:** Path-based pattern matching + size heuristics.

**Rejected:**
- **.gitignore parsing:** Significant complexity for edge cases. Stretch goal only.
- **Content-based detection (entropy analysis):** Overkill. Path-based detection catches 95% of noise. Entropy analysis is slow and fragile.
- **ML-based classification:** Violates offline-first and stdlib-only constraints.

**Why we chose it:** Catches the vast majority of noise with minimal complexity. O(1) set lookups. No content reading required. The ranking system compensates for any missed noise files.

---

## 2. The Hardest Bug We Hit, and How We Found the Root Cause

**Bug:** The determinism test failed — running the same command twice produced different output.

**Root cause:** The test wrote output files into the same temporary directory being walked. The first run created `out1.md` and `m1.json`. The second run walked the same directory and discovered these new files, producing a different bundle with more files included.

**How we found it:**
1. The test assertion showed "Files included:** 5" vs "Files included:** 7"
2. We examined the manifest and noticed the second run had extra files
3. Comparing the file lists revealed the output files from the first run
4. Fixed by writing output files to the parent directory outside the walk path

**Lesson:** Integration tests that create side effects in the test directory can interfere with the system under test. Always isolate test outputs from test inputs.

---

## 3. Something Claude Code Got Wrong or Confidently Misled Us On, and How We Caught It

**What Claude got wrong:** When implementing the budget module, Claude suggested using `sys.exit()` directly in the `validate_args()` function for error handling. This seemed reasonable at first, but it made unit testing impossible — tests had to catch `SystemExit` exceptions, and the error handling was tightly coupled to the CLI boundary.

**How we caught it:** When writing the CLI tests, we found that testing `validate_args()` required wrapping every call in `assertRaises(SystemExit)` and checking exit codes. This felt wrong — validation logic should be testable independently of the CLI.

**What we did:** We refactored to use custom exceptions (`ArgumentError`, `PathError`) that `validate_args()` raises, and `main()` catches at the CLI boundary. This made the validation logic independently testable and the error flow explicit.

**Why this matters:** Claude optimized for "code that works" rather than "code that is testable." The exception-based approach is objectively better for maintainability, but Claude defaulted to the simpler `sys.exit()` pattern. This is a good example of where human judgment caught a real engineering issue.

---

## 4. What We Would Do Differently with Two More Hours

1. **Implement .gitignore support** (stretch goal): Parse `.gitignore` files to respect the project's own exclusion rules. This would make the tool more useful in real-world projects.

2. **Performance optimization:** Profile the tool on 3,000+ files and optimize hot paths. The current implementation is likely fast enough, but we haven't verified the 30-second stretch goal.

3. **Write more edge case tests:** Test with very deep directory trees, files with special characters in names, files with extremely long lines, and files with mixed encodings.

4. **Add progress output:** For large directories, show a progress indicator on stderr so the user knows the tool is working.

5. **Implement content-aware truncation:** Instead of truncating at a character boundary, detect function/class boundaries and truncate at the nearest one. This would produce more useful partial files.

---

## 5. Who Wrote What

| Component | Author |
|-----------|--------|
| SPEC.md | Team effort — architecture decisions discussed together |
| CONSTITUTION.md | Team effort — engineering principles agreed upon together |
| ARCHITECTURE.md | Team effort — module design and data flow |
| cli.py | Member A — argument parsing, validation, pipeline orchestration |
| walker.py | Member B — filesystem traversal, symlink handling |
| reader.py | Member B — file reading, binary detection, encoding |
| noise.py | Member A — pattern matching, noise detection |
| ranker.py | Member B — scoring algorithms, ranking engine |
| budget.py | Member A — token counting, packing algorithm, truncation |
| bundler.py | Member B — markdown generation, tree building |
| manifest.py | Member A — JSON generation, schema compliance |
| Tests | Team effort — each wrote tests for their modules, integration tests together |
| Documentation | Team effort — README, CLAUDE.md, PROMPTS.md, JOURNAL.md |
| Integration wiring | Member A — final pipeline assembly in cli.py |
