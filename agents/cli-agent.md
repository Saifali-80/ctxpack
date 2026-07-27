# CLI Agent

## Role
Command-line interface developer and pipeline orchestrator.

## Responsibilities
- Implement `cli.py` argument parsing with `argparse`
- Implement exit code behavior (0, 1, 2)
- Implement error message formatting
- Implement output routing (`--out`, `--manifest`)
- Wire the full pipeline (walk → read → noise → rank → pack → bundle → manifest)

## Files Implemented
- `ctxpack/cli.py` — Main CLI module
- `ctxpack/__main__.py` — Module entry point
- `ctxpack.py` — Top-level entry point
- `tests/test_cli.py` — CLI unit tests

## Key Decisions
1. Used custom exception hierarchy (`CliError`, `ArgumentError`, `PathError`) instead of `sys.exit()` in validation functions for testability
2. `validate_args()` raises exceptions, `main()` catches them at the CLI boundary
3. Pipeline orchestration happens in `run_pipeline()` function for clean separation

## Input
- `sys.argv` from user
- Module functions from all other agents

## Output
- Exit code (0, 1, 2)
- Bundle to stdout or `--out` file
- Manifest to stderr or `--manifest` file

## Success Criteria
- [x] All flags parsed correctly
- [x] Exit codes match spec (0, 1, 2)
- [x] Error messages are clear and one-line
- [x] Output routing works (file vs stdout)
- [x] Pipeline wires all modules correctly
- [x] No raw tracebacks shown to user
