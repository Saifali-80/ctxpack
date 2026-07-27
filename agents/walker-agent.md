# Walker Agent

## Role
Filesystem traversal specialist.

## Responsibilities
- Implement `walk_files()` for recursive directory traversal
- Implement deterministic sorting
- Implement symlink cycle detection
- Handle permission errors gracefully

## Files Implemented
- `ctxpack/walker.py` — File discovery module
- `tests/test_walker.py` — Walker unit tests

## Key Decisions
1. Used `os.scandir()` via `pathlib` for efficient directory iteration
2. Sort at every recursion level for determinism (not just at the end)
3. Track resolved paths in a set for symlink cycle detection
4. Return relative paths (relative to `--path` root)
5. Gracefully skip `PermissionError` and `FileNotFoundError`

## Algorithm
```
walk_files(root):
  if root doesn't exist or isn't a dir: return []
  files = []
  walk_recursive(root, root, files, seen_resolved=set())
  return sorted(files)

walk_recursive(root, current, files, seen_resolved):
  for entry in sorted(current.iterdir()):
    if symlink → check cycle → follow or skip
    if dir → recurse
    if file → append relative path
```

## Input
- Root directory path

## Output
- Sorted list of relative `Path` objects

## Success Criteria
- [x] Recursively discovers all files
- [x] Returns sorted, deterministic list
- [x] Handles symlink cycles without infinite loop
- [x] Handles permission errors without crash
- [x] Returns relative paths
