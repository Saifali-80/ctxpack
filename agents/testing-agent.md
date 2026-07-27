# Testing Agent

## Role
Quality assurance and test implementation specialist.

## Responsibilities
- Write unit tests for all modules
- Write integration tests for full pipeline
- Write edge case tests
- Write determinism tests
- Verify all acceptance criteria

## Files Implemented
- `tests/__init__.py` — Test package marker
- `tests/test_cli.py` — CLI unit tests (18 tests)
- `tests/test_walker.py` — Walker unit tests (10 tests)
- `tests/test_reader.py` — Reader unit tests (14 tests)
- `tests/test_noise.py` — Noise unit tests (20 tests)
- `tests/test_ranker.py` — Ranker unit tests (36 tests)
- `tests/test_budget.py` — Budget unit tests (15 tests)
- `tests/test_bundler.py` — Bundler unit tests (17 tests)
- `tests/test_manifest.py` — Manifest unit tests (12 tests)
- `tests/test_integration.py` — Integration tests (14 tests)

## Test Strategy
1. **Unit tests:** Each module tested independently
2. **Integration tests:** Full pipeline end-to-end
3. **Edge cases:** Empty dirs, binary files, tiny budgets, huge files
4. **Determinism:** Run twice, compare byte-for-byte
5. **Exit codes:** Verify correct code for every error path

## Test Framework
- `unittest` (Python standard library only)
- `tempfile.mkdtemp()` for test fixtures
- No mocking needed (pure functions)

## Test Categories Covered
| Category | Tests |
|----------|-------|
| Empty and near-empty inputs | ✅ |
| Single file larger than budget | ✅ |
| Extremely small budgets | ✅ |
| Binary and non-UTF-8 files | ✅ |
| Invalid arguments and missing paths | ✅ |
| Repeat runs (determinism) | ✅ |
| Noise detection | ✅ |
| Ranking correctness | ✅ |
| Budget constraints | ✅ |

## Input
- All module code
- SPEC.md acceptance criteria
- STUDENT_BRIEF.md hidden test categories

## Output
- 163 tests (2 skipped for Windows symlink privileges)

## Success Criteria
- [x] All unit tests pass
- [x] All integration tests pass
- [x] Edge cases covered
- [x] Determinism verified
- [x] All hidden test categories addressed
