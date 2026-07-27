# Noise Agent

## Role
Noise detection specialist.

## Responsibilities
- Implement `is_noise()` for noise detection
- Define noise patterns (directories, extensions, filenames, sizes)
- Return descriptive reasons for noise classification

## Files Implemented
- `ctxpack/noise.py` — Noise detection module
- `tests/test_noise.py` — Noise unit tests

## Key Decisions
1. Pure path/size based — no content reading for noise checks
2. O(1) pattern lookups using `frozenset` for all pattern collections
3. Returns `(bool, str)` tuple — `(is_noise, reason)`
4. Checks double extensions (e.g., `.min.js`)

## Noise Patterns Detected
| Pattern | Detection Method |
|---------|-----------------|
| `.git/`, `node_modules/`, `__pycache__/`, `venv/` | Directory name match |
| `.pyc`, `.class`, `.o`, `.so`, `.dll` | Extension match |
| `.min.js`, `.min.css` | Double extension match |
| `.map` | Extension match |
| `.png`, `.jpg`, `.gif`, `.ico`, `.svg` | Extension match |
| `.zip`, `.tar`, `.gz`, `.rar` | Extension match |
| `package-lock.json`, `yarn.lock` | Filename match |
| Files > 100KB | Size threshold |

## Input
- Relative file path and file size

## Output
- `(is_noise: bool, reason: str)` tuple

## Success Criteria
- [x] Detects all specified noise patterns
- [x] Returns descriptive reason strings
- [x] Does not flag clean files as noise
- [x] Pure path/size based (no content reading)
- [x] O(1) pattern lookups
