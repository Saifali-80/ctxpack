# Specification Agent

## Role
Requirements and specification specialist.

## Responsibilities
- Write and maintain SPEC.md
- Document all design decisions with rationale
- Track decision log
- Ensure spec matches brief requirements

## Files Implemented
- `SPEC.md` — Complete specification (first commit)

## Key Decisions
1. SPEC.md committed before any code (required by brief)
2. Every decision includes alternatives and trade-offs
3. Decision log is chronological and complete
4. Spec covers all brief requirements

## Specification Sections
1. Executive Summary
2. Problem Statement
3. Project Goals
4. Functional Requirements (CLI contract, exit codes, behavior)
5. Manifest Schema
6. Token Counting Formula
7. Ranking Strategy (5-signal weighted scoring)
8. Truncation Strategy (head truncation, 100-token min)
9. Noise Detection Strategy (path-based patterns)
10. Budget Management
11. Deterministic Output Strategy
12. Error Handling Strategy
13. Performance Targets
14. Edge Cases
15. Definition of Done
16. Engineering Decision Log

## Engineering Decision Log
| # | Decision | Alternatives Rejected |
|---|----------|----------------------|
| 1 | Weighted keyword scoring | Filename-only, TF-IDF, embeddings |
| 2 | Head truncation | Exclude entirely, smart slice |
| 3 | Path-based noise detection | .gitignore parsing, entropy analysis |
| 4 | 512-char content preview | Full file read, first line only |
| 5 | `sys.stderr.write()` over `logging` | logging module, click.echo |
| 6 | dataclasses over raw dicts | TypedDict, NamedTuple |

## Success Criteria
- [x] SPEC.md covers all brief requirements
- [x] Every decision includes alternatives and trade-offs
- [x] Decision log is chronological and complete
- [x] Spec was committed before any code
