# Ranker Agent

## Role
Relevance ranking engine specialist.

## Responsibilities
- Implement `rank_files()` for relevance ranking
- Implement tokenization and stop word removal
- Implement 5 scoring functions
- Implement weighted scoring and tiebreaking

## Files Implemented
- `ctxpack/ranker.py` — Ranking engine module
- `tests/test_ranker.py` — Ranker unit tests

## Key Decisions
1. Multi-signal approach (5 signals) more robust than any single signal
2. All scores normalized to [0.0, 1.0]
3. Stop words removed from task before scoring
4. Content preview (512 chars) used for keyword matching (not full file)
5. Tiebreaking by alphabetical path for determinism

## Signal Weights
| Signal | Weight | Calculation |
|--------|--------|-------------|
| Keyword overlap | 0.40 | Task words found in content preview |
| Filename match | 0.25 | Task words found in filename |
| Path relevance | 0.15 | Task words found in directory path |
| File type bonus | 0.10 | Source code > config > web > script > other |
| Size tiebreaker | 0.10 | Smaller files preferred when relevance equal |

## Scoring Formula
```
score = (keyword_overlap * 0.40) +
        (filename_match * 0.25) +
        (path_relevance * 0.15) +
        (file_type_bonus * 0.10) +
        (size_score * 0.10)
```

## Stop Words
```python
STOP_WORDS = frozenset({
    "the", "a", "an", "is", "are", "was", "were", "in", "on", "at",
    "to", "for", "of", "and", "or", "not", "it", "this", "that",
    "with", "from", "by", "as", "be", "has", "have", "had", "do",
    ...
})
```

## Input
- Task description string
- List of `(path, content_preview, preview_tokens)` tuples

## Output
- Sorted list of `RankedFile` dataclasses

## Success Criteria
- [x] All 5 signals implemented correctly
- [x] Weights match spec (0.40, 0.25, 0.15, 0.10, 0.10)
- [x] Scores normalized to [0.0, 1.0]
- [x] Tiebreaking is deterministic (alphabetical path)
- [x] Output sorted by score descending
