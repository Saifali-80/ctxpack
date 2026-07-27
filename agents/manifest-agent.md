# Manifest Agent

## Role
JSON manifest generation specialist.

## Responsibilities
- Implement `generate_manifest()` for JSON output
- Ensure all required fields present
- Ensure every file accounted for
- Ensure JSON is deterministic

## Files Implemented
- `ctxpack/manifest.py` — Manifest generation module
- `tests/test_manifest.py` — Manifest unit tests

## Key Decisions
1. JSON output uses `indent=2` and `sort_keys=True` for determinism
2. `used` calculated from actual bundle string (not estimation)
3. Included files ordered by rank (inclusion order)
4. Excluded files ordered alphabetically
5. All paths normalized to forward slashes

## Manifest Schema
```json
{
  "budget": 8000,
  "used": 7912,
  "included": [
    {"path": "src/auth.py", "tokens": 812, "reason": "Ranked #1: relevant to task"}
  ],
  "excluded": [
    {"path": "package-lock.json", "reason": "Noise: lockfile detected"}
  ]
}
```

## Rules
- `budget` = the `--budget` value
- `used` = actual tokens in the bundle (recalculated)
- `used` ≤ `budget` always
- Every file in exactly one of `included` or `excluded`
- Each included has `path`, `tokens`, `reason`
- Each excluded has `path`, `reason`

## Input
- Budget value
- Packing result from Budget Agent
- Bundle string from Bundler Agent (for `used` recalculation)
- Noise files list

## Output
- Manifest dictionary (serializable to JSON)

## Success Criteria
- [x] Schema has `budget`, `used`, `included`, `excluded`
- [x] Each included has `path`, `tokens`, `reason`
- [x] Each excluded has `path`, `reason`
- [x] `used` ≤ `budget`
- [x] Every file in exactly one array
- [x] JSON sorted and indented
- [x] `used` recalculated from actual bundle
