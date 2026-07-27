# Budget Agent

## Role
Token counting and budget management specialist.

## Responsibilities
- Implement `count_tokens()` with exact formula
- Implement `calculate_header_cost()`
- Implement `pack_files()` greedy algorithm
- Implement truncation logic
- Ensure budget is never exceeded

## Files Implemented
- `ctxpack/budget.py` — Budget management module
- `tests/test_budget.py` — Budget unit tests

## Key Decisions
1. Token counting: `math.ceil(len(text) / 4)` — mandated by brief
2. Header cost reserved before packing
3. Greedy first-fit packing in rank order
4. Truncation requires minimum 100 tokens remaining
5. `used` recalculated from actual bundle string (not estimated)
6. `MIN_BUDGET = 50` — reject tiny budgets early

## Token Counting Formula
```python
def count_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)
```

## Packing Algorithm
```
1. Calculate header cost, reserve from budget
2. For each file in rank order:
   a. If file fits entirely → include, deduct cost
   b. If file partially fits, 100+ tokens remain → truncate with marker
   c. Otherwise → skip, mark "Budget exhausted"
3. Return PackingResult with included/excluded lists
```

## Truncation Format
```
[truncated — original file is {total_tokens} tokens, only {budget_tokens} tokens fit]
```

## Input
- Budget value
- Ranked files from Ranker Agent
- File contents from Reader Agent

## Output
- `PackingResult` with included/excluded files

## Success Criteria
- [x] Token counting uses `math.ceil(len(text)/4)` exactly
- [x] Header cost reserved before packing
- [x] Files packed in rank order
- [x] Truncation works with 100-token minimum
- [x] Budget never exceeded (verified by manifest `used`)
- [x] Final `used` recalculated from actual output
