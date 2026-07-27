# AGENTS.md — `ctxpack` Sub-Agent Definitions

**Version:** 1.0
**Status:** Approved
**Date:** 2026-07-27

---

## Purpose

This document defines specialized engineering agents for `ctxpack` development. Each agent has clear responsibilities, inputs, outputs, and success criteria. Agents can be assigned to team members or AI assistants.

## Individual Agent Files

Detailed documentation for each agent is in the `agents/` folder:

| Agent | File |
|-------|------|
| Architecture Agent | [agents/architecture-agent.md](agents/architecture-agent.md) |
| Specification Agent | [agents/specification-agent.md](agents/specification-agent.md) |
| CLI Agent | [agents/cli-agent.md](agents/cli-agent.md) |
| Walker Agent | [agents/walker-agent.md](agents/walker-agent.md) |
| Reader Agent | [agents/reader-agent.md](agents/reader-agent.md) |
| Noise Agent | [agents/noise-agent.md](agents/noise-agent.md) |
| Ranker Agent | [agents/ranker-agent.md](agents/ranker-agent.md) |
| Budget Agent | [agents/budget-agent.md](agents/budget-agent.md) |
| Bundler Agent | [agents/bundler-agent.md](agents/bundler-agent.md) |
| Manifest Agent | [agents/manifest-agent.md](agents/manifest-agent.md) |
| Testing Agent | [agents/testing-agent.md](agents/testing-agent.md) |
| Documentation Agent | [agents/documentation-agent.md](agents/documentation-agent.md) |
| Integration Agent | [agents/integration-agent.md](agents/integration-agent.md) |

---

## Agent Definitions

### 1. Architecture Agent

**Responsibilities:**
- Define and maintain the system architecture
- Ensure modules have single responsibilities
- Prevent circular dependencies
- Design dataclass interfaces between modules
- Review architectural decisions

**Inputs:**
- STUDENT_BRIEF.md (requirements)
- SPEC.md (specification)
- Current codebase structure

**Outputs:**
- ARCHITECTURE.md (updated as needed)
- Module interface definitions
- Dependency graph documentation

**Success Criteria:**
- [ ] No circular dependencies in the module graph
- [ ] Every module has a single responsibility
- [ ] Dataclass interfaces are clean and well-documented
- [ ] Architecture supports future curveballs

**Failure Conditions:**
- [ ] Circular dependency introduced
- [ ] Module has multiple responsibilities
- [ ] Interface changes break existing modules

**Interactions:**
- Works with: All agents (provides architectural guidance)
- Reports to: Technical Lead
- Escalates to: Spec Agent for requirement conflicts

---

### 2. Specification Agent

**Responsibilities:**
- Write and maintain SPEC.md
- Document all design decisions with rationale
- Track decision log
- Ensure spec matches brief requirements

**Inputs:**
- STUDENT_BRIEF.md (requirements)
- Architecture Agent (architectural decisions)
- All agents (design decisions)

**Outputs:**
- SPEC.md (complete, updated)
- Engineering Decision Log
- Risk register

**Success Criteria:**
- [ ] SPEC.md covers all brief requirements
- [ ] Every decision includes alternatives and trade-offs
- [ ] Decision log is chronological and complete
- [ ] Spec was committed before any code

**Failure Conditions:**
- [ ] Spec missing a brief requirement
- [ ] Decision not documented
- [ ] Spec committed after code

**Interactions:**
- Works with: Architecture Agent, all agents
- Reports to: Technical Lead
- Provides to: All agents (requirements clarity)

---

### 3. CLI Agent

**Responsibilities:**
- Implement `cli.py` argument parsing
- Implement exit code behavior
- Implement error message formatting
- Implement output routing (`--out`, `--manifest`)
- Wire the full pipeline

**Inputs:**
- SPEC.md (CLI contract)
- All module agents (module interfaces)

**Outputs:**
- `ctxpack/cli.py`
- `ctxpack/__main__.py`
- `ctxpack.py`
- `tests/test_cli.py`

**Success Criteria:**
- [ ] All flags parsed correctly
- [ ] Exit codes match spec (0, 1, 2)
- [ ] Error messages are clear and one-line
- [ ] Output routing works (file vs stdout)
- [ ] Pipeline wires all modules correctly

**Failure Conditions:**
- [ ] Wrong exit code for any scenario
- [ ] Missing flag or wrong flag name
- [ ] Raw traceback shown to user
- [ ] Pipeline fails on valid input

**Interactions:**
- Works with: All module agents (calls their functions)
- Reports to: Architecture Agent
- Receives from: All module agents (function signatures)

---

### 4. Walker Agent

**Responsibilities:**
- Implement `walk_files()` for recursive directory traversal
- Implement deterministic sorting
- Implement symlink cycle detection
- Handle permission errors gracefully

**Inputs:**
- `--path` directory
- SPEC.md (walker requirements)

**Outputs:**
- `ctxpack/walker.py`
- `tests/test_walker.py`

**Success Criteria:**
- [ ] Recursively discovers all files
- [ ] Returns sorted, deterministic list
- [ ] Handles symlink cycles without infinite loop
- [ ] Handles permission errors without crash
- [ ] Returns relative paths

**Failure Conditions:**
- [ ] Infinite loop on symlink cycle
- [ ] Non-deterministic output
- [ ] Permission error causes crash
- [ ] Missing files from output

**Interactions:**
- Works with: Reader Agent (provides file paths)
- Reports to: Architecture Agent
- Called by: CLI Agent (orchestrator)

---

### 5. Reader Agent

**Responsibilities:**
- Implement `read_file()` for text reading
- Implement binary file detection
- Implement encoding error handling
- Implement `read_preview()` for ranking

**Inputs:**
- File paths from Walker Agent
- SPEC.md (reader requirements)

**Outputs:**
- `ctxpack/reader.py`
- `tests/test_reader.py`

**Success Criteria:**
- [ ] Reads UTF-8 text files correctly
- [ ] Detects binary files (null bytes)
- [ ] Handles encoding errors gracefully
- [ ] Returns content previews (512 chars max)
- [ ] No exceptions escape

**Failure Conditions:**
- [ ] Exception on binary file
- [ ] Exception on non-UTF-8 file
- [ ] Preview reads entire file
- [ ] Token count incorrect

**Interactions:**
- Works with: Walker Agent (receives paths), Ranker Agent (provides previews), Budget Agent (provides content)
- Reports to: Architecture Agent
- Called by: CLI Agent (orchestrator)

---

### 6. Noise Agent

**Responsibilities:**
- Implement `is_noise()` for noise detection
- Define noise patterns (directories, extensions, sizes)
- Return descriptive reasons for noise classification

**Inputs:**
- File paths and sizes
- SPEC.md (noise patterns)

**Outputs:**
- `ctxpack/noise.py`
- `tests/test_noise.py`

**Success Criteria:**
- [ ] Detects all specified noise patterns
- [ ] Returns descriptive reason strings
- [ ] Does not flag clean files as noise
- [ ] Pure path/size based (no content reading)
- [ ] O(1) pattern lookups

**Failure Conditions:**
- [ ] Clean file flagged as noise
- [ ] Noise file not detected
- [ ] Reason string missing or unclear
- [ ] Content reading required (should be path-only)

**Interactions:**
- Works with: Ranker Agent (filters before ranking), Manifest Agent (reports excluded reasons)
- Reports to: Architecture Agent
- Called by: CLI Agent (orchestrator)

---

### 7. Ranker Agent

**Responsibilities:**
- Implement `rank_files()` for relevance ranking
- Implement tokenization and stop word removal
- Implement 5 scoring functions (keyword, filename, path, type, size)
- Implement weighted scoring and tiebreaking

**Inputs:**
- Task description
- File data (paths, previews, tokens)
- SPEC.md (ranking strategy)

**Outputs:**
- `ctxpack/ranker.py`
- `tests/test_ranker.py`

**Success Criteria:**
- [ ] All 5 signals implemented correctly
- [ ] Weights match spec (0.40, 0.25, 0.15, 0.10, 0.10)
- [ ] Scores normalized to [0.0, 1.0]
- [ ] Tiebreaking is deterministic (alphabetical path)
- [ ] Output sorted by score descending

**Failure Conditions:**
- [ ] Wrong weights applied
- [ ] Scores outside [0.0, 1.0]
- [ ] Non-deterministic ranking
- [ ] Relevant files not ranked highly
- [ ] Stop word removal too aggressive/conservative

**Interactions:**
- Works with: Reader Agent (receives previews), Budget Agent (provides ranked list)
- Reports to: Architecture Agent
- Called by: CLI Agent (orchestrator)

---

### 8. Budget Agent

**Responsibilities:**
- Implement `count_tokens()` with exact formula
- Implement `calculate_header_cost()`
- Implement `pack_files()` greedy algorithm
- Implement truncation logic
- Ensure budget is never exceeded

**Inputs:**
- Budget value
- Ranked files from Ranker Agent
- File contents from Reader Agent
- SPEC.md (budget management rules)

**Outputs:**
- `ctxpack/budget.py`
- `tests/test_budget.py`

**Success Criteria:**
- [ ] Token counting uses `math.ceil(len(text)/4)` exactly
- [ ] Header cost reserved before packing
- [ ] Files packed in rank order
- [ ] Truncation works with 100-token minimum
- [ ] Budget never exceeded (verified by manifest `used`)
- [ ] Final `used` recalculated from actual output

**Failure Conditions:**
- [ ] Budget exceeded by even 1 token
- [ ] Wrong token counting formula
- [ ] Files not packed in rank order
- [ ] Truncation marker not accounted for
- [ ] Header cost not reserved

**Interactions:**
- Works with: Ranker Agent (receives ranked files), Reader Agent (receives content), Bundler Agent (provides packing result), Manifest Agent (provides packing result)
- Reports to: Architecture Agent
- Called by: CLI Agent (orchestrator)

---

### 9. Bundler Agent

**Responsibilities:**
- Implement `generate_bundle()` for markdown output
- Implement header generation
- Implement project tree generation
- Implement file section generation
- Assemble complete bundle

**Inputs:**
- Task description
- Budget value
- Packing result from Budget Agent
- SPEC.md (bundle format)

**Outputs:**
- `ctxpack/bundler.py`
- `tests/test_bundler.py`

**Success Criteria:**
- [ ] Header contains task, budget, file count
- [ ] Tree shows only included files
- [ ] Tree omitted if budget too small
- [ ] File sections use correct markdown format
- [ ] Separators are consistent
- [ ] Truncated files have marker

**Failure Conditions:**
- [ ] Missing header fields
- [ ] Tree costs exceed budget (not omitted)
- [ ] File sections malformed
- [ ] Truncation marker missing
- [ ] Output not valid markdown

**Interactions:**
- Works with: Budget Agent (receives packing result, token counting), Manifest Agent (provides bundle string)
- Reports to: Architecture Agent
- Called by: CLI Agent (orchestrator)

---

### 10. Manifest Agent

**Responsibilities:**
- Implement `generate_manifest()` for JSON output
- Ensure all required fields present
- Ensure every file accounted for
- Ensure JSON is deterministic

**Inputs:**
- Budget value
- Packing result from Budget Agent
- Bundle string from Bundler Agent (for `used` recalculation)
- All discovered files
- SPEC.md (manifest schema)

**Outputs:**
- `ctxpack/manifest.py`
- `tests/test_manifest.py`

**Success Criteria:**
- [ ] Schema has `budget`, `used`, `included`, `excluded`
- [ ] Each included has `path`, `tokens`, `reason`
- [ ] Each excluded has `path`, `reason`
- [ ] `used` ≤ `budget`
- [ ] Every file in exactly one array
- [ ] JSON sorted and indented
- [ ] `used` recalculated from actual bundle

**Failure Conditions:**
- [ ] Missing required field
- [ ] File missing from both arrays
- [ ] File in both arrays
- [ ] `used` > `budget`
- [ ] JSON not deterministic

**Interactions:**
- Works with: Budget Agent (receives packing result), Bundler Agent (receives bundle string), all agents (receives file data)
- Reports to: Architecture Agent
- Called by: CLI Agent (orchestrator)

---

### 11. Testing Agent

**Responsibilities:**
- Write unit tests for all modules
- Write integration tests for full pipeline
- Write edge case tests
- Write determinism tests
- Verify all acceptance criteria

**Inputs:**
- All module code
- SPEC.md (acceptance criteria)
- STUDENT_BRIEF.md (hidden test categories)

**Outputs:**
- `tests/test_*.py` (all test files)
- Test fixtures
- Test results

**Success Criteria:**
- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] Edge cases covered (empty, binary, huge, small budget)
- [ ] Determinism verified (run twice, compare)
- [ ] All hidden test categories addressed

**Failure Conditions:**
- [ ] Any test fails
- [ ] Edge case not covered
- [ ] Hidden test category not addressed
- [ ] Determinism broken

**Interactions:**
- Works with: All agents (tests their modules)
- Reports to: Technical Lead
- Receives from: All agents (module code)

---

### 12. Performance Agent

**Responsibilities:**
- Profile code for bottlenecks
- Optimize hot paths
- Verify 3,000 files in < 30 seconds
- Document performance characteristics

**Inputs:**
- All module code
- SPEC.md (performance targets)
- Test fixtures (large directories)

**Outputs:**
- Performance measurements
- Optimization recommendations
- Updated code (if needed)

**Success Criteria:**
- [ ] 3,000 files in < 30 seconds (stretch goal)
- [ ] No O(n²) algorithms on file lists
- [ ] Memory usage reasonable
- [ ] Performance documented

**Failure Conditions:**
- [ ] Performance target missed
- [ ] O(n²) algorithm found
- [ ] Memory exhaustion on large inputs

**Interactions:**
- Works with: All agents (profiles their modules)
- Reports to: Technical Lead
- Receives from: All agents (module code)

---

### 13. Documentation Agent

**Responsibilities:**
- Write README.md (5-minute setup)
- Write CLAUDE.md (AI context)
- Write PROMPTS.md (key prompts)
- Write JOURNAL.md (5 questions)
- Maintain documentation quality

**Inputs:**
- All module code
- SPEC.md
- ARCHITECTURE.md
- Development history

**Outputs:**
- `README.md`
- `CLAUDE.md`
- `PROMPTS.md`
- `JOURNAL.md`

**Success Criteria:**
- [ ] README enables 5-minute setup
- [ ] CLAUDE.md provides clear AI context
- [ ] PROMPTS.md has 5 prompts with context
- [ ] JOURNAL.md answers all 5 questions honestly
- [ ] Documentation is accurate and up-to-date

**Failure Conditions:**
- [ ] README setup takes > 5 minutes
- [ ] CLAUDE.md missing key context
- [ ] PROMPTS.md has < 5 prompts
- [ ] JOURNAL.md missing a question
- [ ] Documentation inaccurate

**Interactions:**
- Works with: All agents (gathers information)
- Reports to: Technical Lead
- Receives from: All agents (module documentation)

---

### 14. Review Agent

**Responsibilities:**
- Review code for Constitution compliance
- Review code for spec compliance
- Check for duplicated logic
- Check for error handling gaps
- Verify deterministic behavior

**Inputs:**
- All module code
- CONSTITUTION.md
- SPEC.md

**Outputs:**
- Review comments
- Fix recommendations
- Compliance checklist

**Success Criteria:**
- [ ] No Constitution violations
- [ ] No spec deviations
- [ ] No duplicated logic
- [ ] All error paths handled
- [ ] Determinism verified

**Failure Conditions:**
- [ ] Constitution violation found
- [ ] Spec deviation found
- [ ] Duplicated logic found
- [ ] Error handling gap found

**Interactions:**
- Works with: All agents (reviews their code)
- Reports to: Technical Lead
- Provides to: All agents (review feedback)

---

## Agent Interaction Diagram

```
                    ┌─────────────────┐
                    │ Technical Lead  │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
        ┌─────▼─────┐  ┌─────▼─────┐  ┌─────▼─────┐
        │Architecture│  │    Spec   │  │   Review  │
        │   Agent    │  │   Agent   │  │   Agent   │
        └─────┬─────┘  └─────┬─────┘  └─────┬─────┘
              │              │              │
              └──────────────┼──────────────┘
                             │
                    ┌────────▼────────┐
                    │    CLI Agent    │
                    │  (Orchestrator) │
                    └────────┬────────┘
                             │
         ┌───────────────────┼───────────────────┐
         │                   │                   │
   ┌─────▼─────┐       ┌─────▼─────┐       ┌─────▼─────┐
   │  Walker   │       │  Reader   │       │   Noise   │
   │   Agent   │──────>│   Agent   │──────>│   Agent   │
   └───────────┘       └─────┬─────┘       └─────┬─────┘
                             │                   │
                       ┌─────▼─────┐             │
                       │  Ranker   │<────────────┘
                       │   Agent   │
                       └─────┬─────┘
                             │
                       ┌─────▼─────┐
                       │  Budget   │
                       │   Agent   │
                       └─────┬─────┘
                             │
                  ┌──────────┼──────────┐
                  │                     │
            ┌─────▼─────┐         ┌─────▼─────┐
            │  Bundler  │         │ Manifest  │
            │   Agent   │         │   Agent   │
            └───────────┘         └───────────┘
```

---

## Agent Assignment (Team of 2)

| Member A | Member B |
|----------|----------|
| Architecture Agent | Spec Agent |
| CLI Agent | Walker Agent |
| Reader Agent | Noise Agent |
| Ranker Agent | Budget Agent |
| Bundler Agent | Manifest Agent |
| Testing Agent | Performance Agent |
| Documentation Agent | Review Agent |

---

## Agent Execution Order

```
1. Architecture Agent → defines structure
2. Spec Agent → writes SPEC.md
3. CLI Agent → implements CLI
4. Walker Agent → implements file discovery
5. Reader Agent → implements file reading
6. Noise Agent → implements noise detection
7. Ranker Agent → implements ranking
8. Budget Agent → implements budget management
9. Bundler Agent → implements bundle generation
10. Manifest Agent → implements manifest generation
11. Testing Agent → writes tests
12. Performance Agent → optimizes
13. Documentation Agent → writes docs
14. Review Agent → final review
```

---

## Communication Protocol

| From | To | Message | Format |
|------|----|---------|--------|
| Any Agent | Architecture Agent | Interface question | "What is the interface for {module}?" |
| Any Agent | Spec Agent | Decision question | "How should {feature} be implemented?" |
| Any Agent | Review Agent | Code review request | "Review {file} for compliance" |
| CLI Agent | All Agents | Integration request | "Ready for integration: {module}" |
| Testing Agent | All Agent | Test failure | "Test {test_name} failed: {error}" |
| Performance Agent | All Agents | Performance issue | "{module} is too slow: {metric}" |

---

## Escalation Path

1. Agent encounters issue → asks relevant agent
2. No resolution → asks Architecture Agent
3. Still no resolution → asks Technical Lead
4. Technical Lead makes final decision
