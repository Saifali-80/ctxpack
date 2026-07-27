# `ctxpack`

**Pack the most relevant files into a context bundle for AI coding assistants.**

`ctxpack` takes a project folder, a task description, and a token budget — and produces the single best markdown bundle that fits inside that budget, plus a manifest accounting for every file considered.

---

## Quick Start (5-Minute Setup)

### Prerequisites

- Python 3.10 or higher
- No third-party packages needed (standard library only)

### Usage

```bash
# Pack a project and output to stdout
python ctxpack.py --path ./my-project --task "add tests for authentication" --budget 8000

# Pack to a file with manifest
python ctxpack.py --path ./my-project --task "fix login bug" --budget 4000 --out bundle.md --manifest manifest.json

# Using module syntax
python -m ctxpack --path ./my-project --task "refactor database layer" --budget 16000
```

### Verify It Works

```bash
# Clone and run immediately
git clone <repo-url> ctxpack
cd ctxpack
python ctxpack.py --path . --task "add tests" --budget 8000 --out bundle.md --manifest manifest.json
cat bundle.md
cat manifest.json
```

---

## CLI Contract

```
ctxpack --path <folder> --task "<task description>" --budget <int> [--out <file>] [--manifest <file>]
```

| Flag | Required | Description |
|------|----------|-------------|
| `--path` | Yes | Folder to pack. Must exist and be readable. |
| `--task` | Yes | Free-text description of what the developer is trying to do. |
| `--budget` | Yes | Maximum tokens for the entire bundle output. |
| `--out` | No | Write bundle to this file. Default: stdout. |
| `--manifest` | No | Write manifest JSON to this file. Default: one-line summary to stderr. |

### Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Invalid arguments (missing flags, bad budget, empty task) |
| `2` | Path not found or unreadable |

---

## How It Works

1. **Walk** the directory tree to discover all files
2. **Filter** noise (`.git`, `node_modules`, lockfiles, binary files)
3. **Read** previews of remaining files for ranking
4. **Rank** files by relevance to your task description using 5 signals:
   - Keyword overlap (40%) — task words found in file content
   - Filename match (25%) — task words in the filename
   - Path relevance (15%) — task words in the directory path
   - File type bonus (10%) — source code ranked higher than config
   - Size tiebreaker (10%) — smaller files preferred when relevance is equal
5. **Pack** files in rank order until the budget is exhausted
6. **Generate** the markdown bundle with header, project tree, and file contents
7. **Report** every file in the manifest: included with token cost, or excluded with a reason

---

## Token Counting

All tokens are counted using:

```python
tokens = math.ceil(len(text) / 4)
```

The budget applies to the **complete bundle output**, including headers, separators, and the project tree.

---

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

---

## Examples

### Basic Usage

```bash
python ctxpack.py --path ./src --task "add error handling" --budget 5000
```

Output (stdout):

```markdown
# Context Bundle

**Task:** add error handling
**Budget:** 5000 tokens
**Files included:** 3

---

## Project Structure

```
src/
  main.py
  utils.py
  auth.py
```

---

## File: src/main.py

{file contents}

---
...
```

### With Manifest

```bash
python ctxpack.py --path ./src --task "add error handling" --budget 5000 --out bundle.md --manifest manifest.json
```

stderr: (nothing — manifest written to file)

### Without --manifest Flag

```bash
python ctxpack.py --path ./src --task "add error handling" --budget 5000 --out bundle.md
```

stderr: `Packed 3 files (4891/5000 tokens)`

---

## Testing

```bash
# Run all tests
python -m unittest discover -s tests -v

# Run specific module tests
python -m unittest tests.test_cli -v
python -m unittest tests.test_ranker -v
python -m unittest tests.test_integration -v
```

163 tests covering:
- CLI argument parsing and exit codes
- File walking and symlink handling
- File reading and binary detection
- Noise detection patterns
- Ranking algorithm scoring
- Budget management and truncation
- Bundle and manifest generation
- Full pipeline integration
- Deterministic output verification

---

## Project Structure

```
ctxpack/
├── ctxpack/
│   ├── __init__.py          # Package version
│   ├── __main__.py          # python -m ctxpack entry
│   ├── cli.py               # CLI, validation, pipeline orchestration
│   ├── walker.py            # Filesystem traversal
│   ├── reader.py            # File reading, binary detection
│   ├── noise.py             # Noise pattern detection
│   ├── ranker.py            # Relevance ranking engine
│   ├── budget.py            # Token counting, budget management
│   ├── bundler.py           # Markdown bundle generation
│   └── manifest.py          # JSON manifest generation
├── tests/                   # 163 unit and integration tests
├── ctxpack.py               # python ctxpack.py entry
├── SPEC.md                  # Full specification
├── ARCHITECTURE.md          # System architecture
├── CONSTITUTION.md          # Engineering principles
├── CLAUDE.md                # AI context file
├── PROMPTS.md               # Key prompts log
├── JOURNAL.md               # Post-mortem
└── README.md                # This file
```

---

## Design Decisions

| Decision | Choice | Alternatives Rejected |
|----------|--------|----------------------|
| Ranking | Weighted keyword scoring (5 signals) | TF-IDF, embeddings, filename-only |
| Truncation | Smart head truncation (100-token min) | Exclude entirely, smart slice |
| Noise detection | Path-based pattern matching | .gitignore parsing, entropy analysis |
| Token counting | `ceil(len(text)/4)` | tiktoken, API calls |
| Output format | Markdown bundle + JSON manifest | Binary format, protobuf |

See `SPEC.md` for full decision log with rationale.

---

## License

This project was built for the Module 1 Hackathon.
