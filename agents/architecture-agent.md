# Architecture Agent

## Role
System architecture and design specialist.

## Responsibilities
- Define and maintain the system architecture
- Ensure modules have single responsibilities
- Prevent circular dependencies
- Design dataclass interfaces between modules
- Review architectural decisions

## Files Implemented
- `ARCHITECTURE.md` — System architecture document
- `CONSTITUTION.md` — Engineering principles

## Key Decisions
1. Pipeline architecture (linear, composable)
2. 8 focused modules with single responsibilities
3. Dataclasses for clean inter-module interfaces
4. DAG dependency graph (no circular imports)
5. Module-level functions (no class-based singletons)
6. Constants for all tunable values (not config files)

## Module Dependency Graph
```
cli.py (orchestrator)
  ├── walker.py
  ├── reader.py
  ├── noise.py
  ├── ranker.py
  ├── budget.py
  ├── bundler.py → budget.py (for count_tokens)
  └── manifest.py → budget.py (for count_tokens)
```

## Dataclass Interfaces
- `FileContent` — reader output
- `RankedFile` — ranker output
- `IncludedFile` — budget packing result (included)
- `ExcludedFile` — budget packing result (excluded)
- `PackingResult` — budget packing result (combined)

## Success Criteria
- [x] No circular dependencies
- [x] Every module has single responsibility
- [x] Dataclass interfaces clean and documented
- [x] Architecture supports curveballs
