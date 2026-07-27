# Reader Agent

## Role
File reading and encoding detection specialist.

## Responsibilities
- Implement `read_file()` for text reading
- Implement binary file detection
- Implement encoding error handling
- Implement `read_preview()` for ranking

## Files Implemented
- `ctxpack/reader.py` — File reading module
- `tests/test_reader.py` — Reader unit tests

## Key Decisions
1. Binary detection: check for null bytes in first 8KB
2. UTF-8 with Latin-1 fallback for encoding errors
3. `read_preview()` reads only first 512 characters for performance
4. `count_tokens()` uses mandated formula: `math.ceil(len(text) / 4)`
5. Returns `FileContent` dataclass with text, tokens, status, and error

## Token Counting Formula
```python
def count_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)
```

## FileContent Statuses
- `"ok"` — Successfully read as text
- `"binary"` — Detected as binary (null bytes)
- `"empty"` — File exists but is empty
- `"unreadable"` — Could not read the file

## Input
- File path and root directory

## Output
- `FileContent` dataclass with structured data

## Success Criteria
- [x] Reads UTF-8 text files correctly
- [x] Detects binary files (null bytes)
- [x] Handles encoding errors gracefully
- [x] Returns content previews (512 chars max)
- [x] No exceptions escape
- [x] Token count matches spec formula exactly
