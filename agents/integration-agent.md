# Integration Agent

## Role
Pipeline wiring and system integration specialist.

## Responsibilities
- Wire all modules together in `cli.py`
- Implement output routing (`--out`, `--manifest`)
- Implement manifest summary to stderr
- Recalculate `used` from actual bundle
- Handle all edge cases in the pipeline

## Files Implemented
- Updated `ctxpack/cli.py` — Full pipeline orchestration
- `tests/test_integration.py` — 14 end-to-end tests

## Key Decisions
1. Pipeline flow: walk → read previews → noise filter → rank → read full content → pack → bundle → manifest
2. Noise detection happens before ranking (avoids ranking noise files)
3. Full content read happens after ranking (only read files that might be included)
4. `used` recalculated from actual bundle string (not estimated during packing)
5. Output files written after pipeline completes (no partial output on failure)

## Pipeline Flow
```
1. walk_files(root) → all_paths
2. is_noise(path) → candidate_paths, noise_files
3. read_preview(path) → file_data for ranking
4. rank_files(task, file_data) → ranked_files
5. read_file(path) → file_contents for packing
6. pack_files(budget, ranked, contents) → packing_result
7. generate_bundle(task, budget, included) → bundle_string
8. generate_manifest(budget, result, bundle, noise) → manifest_dict
9. Write bundle to --out or stdout
10. Write manifest to --manifest or summary to stderr
```

## Input
- Validated CLI arguments
- All module functions

## Output
- Bundle string
- Manifest dictionary

## Success Criteria
- [x] Pipeline runs end-to-end without errors
- [x] Output written to `--out` or stdout
- [x] Manifest written to `--manifest` or summary to stderr
- [x] `used` recalculated from actual bundle
- [x] Exit code 0 on success
- [x] Deterministic output across runs
