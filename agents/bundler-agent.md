# Bundler Agent

## Role
Markdown bundle generation specialist.

## Responsibilities
- Implement `generate_bundle()` for markdown output
- Implement header generation
- Implement project tree generation
- Implement file section generation
- Assemble complete bundle

## Files Implemented
- `ctxpack/bundler.py` — Bundle generation module
- `tests/test_bundler.py` — Bundler unit tests

## Key Decisions
1. Uses f-strings for clarity
2. File content included verbatim (no escaping — it is markdown)
3. Separators are `---` on their own line
4. Tree included if cost < 20% of budget
5. All paths normalized to forward slashes (even on Windows)

## Bundle Structure
```markdown
# Context Bundle

**Task:** {task description}
**Budget:** {budget} tokens
**Files included:** {count}

---

## Project Structure

```
{directory tree of included files only}
```

---

## File: {relative/path/to/file1}

{file contents}

---

## File: {relative/path/to/file2}

{file contents}

---
```

## Tree Generation
- Shows only included files
- Uses ASCII tree format
- Indented to show hierarchy
- Sorted alphabetically

## Input
- Task description
- Budget value
- List of `IncludedFile` objects

## Output
- Complete markdown bundle string

## Success Criteria
- [x] Header contains task, budget, file count
- [x] Tree shows only included files
- [x] Tree omitted if budget too small
- [x] File sections use correct markdown format
- [x] Separators are consistent
- [x] Truncated files have marker
- [x] Paths use forward slashes
