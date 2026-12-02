# Ponytail Code Rebuild — Integration Strategy

---

## Quick Status (updated 2026-06-19)

| Project | Phase 1 | Phase 2 | Phase 3 | Phase 4 | Phase 5 | Next action |
|---------|---------|---------|---------|---------|---------|-------------|
| **job-finder** | ✅ | ✅ | ✅ | ⚠️ partial | ⏳ | Run equivalence tests, write validation report |
| **GE_light** | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | Start Phase 1 audit |
| **Blue Bet** | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | Pending |
| **project-0** | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | Pending |
| **superclean** | ⏳ | ⏳ | ⏳ | ⏳ | ⏳ | Pending |

Legend: ✅ done  ⚠️ in progress  ⏳ not started

---

## What Ponytail Does (Summary)

Ponytail is an **AI agent behavior modifier** for coding assistants (Claude Code, OpenCode, Codex, Cursor, etc.). It injects a decision ladder — YAGNI → stdlib → native platform → existing deps → one line → minimum — that forces the agent to write the shortest correct code for a given requirement. It does not transform code; it changes how code *gets written* in the first place.

"Rebuilding code with ponytail" means: use the existing codebase as a behavioral specification, then feed the same requirements to a ponytail-driven agent to produce functionally equivalent but radically smaller implementations.

---

## Rebuild Strategy

### What "Rebuild All Codes with Ponytail" Means

For each project, the process is:

1. **Extract behavioral spec** from the existing source code — what does each module/function do, what are its inputs/outputs, what edge cases does it handle?
2. **Rewrite using ponytail ladder** — an AI agent running `/ponytail full` or `/ponytail ultra` reimplements the same functionality, applying YAGNI/stdlib/native-first heuristics
3. **Validate equivalence** — confirm the ponytail output produces the same outputs for the same inputs

### Priority Order

Based on LOC, structure quality, and existing tests:

| Priority | Project | Rationale | Status |
|----------|---------|-----------|--------|
| 1 | **job-finder** | Smallest (1,765 LOC), best structured, has tests — easiest validation, best proof of concept | ✅ Phase 3 complete — 15 modules, 990 LOC, all checks pass |
| 2 | **GE_light** | Medium (4,431 LOC), no tests, modular — high ponytail impact (lots of boilerplate) | ⏳ Pending |
| 3 | **Blue Bet** | Largest (8,921 LOC), no tests, script-oriented — highest savings potential but hardest validation | ⏳ Pending |
| 4 | **project-0** | Small (400 LOC), template/docs — mostly just to establish the pattern | ⏳ Pending |
| 5 | **superclean** | Already "cleaned" code — lowest ponytail delta, good for final validation | ⏳ Pending |

---

## Folder Layout Specification

Each project gets:

```
ponytails/
  <project>/
    standard/          Original code, verbatim snapshot
      ...
    ponytail/          Ponytail-rebuilt code
      ...
    validation/        Equivalence tests and reports
      spec.yaml        Behavioral spec extracted from original
      tests/           Validation test suite
      reports/         Comparison reports
```

### What Goes in Each Directory

**`standard/`** — Frozen copy of the original source at the time of analysis:
- All source files (`.py`, `.js`, `.ts`, `.ipynb`)
- Dependency files (`requirements.txt`, `package.json`, `pyproject.toml`)
- Configuration files (`.env.template`, `opencode.jsonc`)
- **Not**: `.venv/`, `.git/`, `__pycache__/`, `node_modules/`, model binaries, data files

**`ponytail/`** — Rebuilt code:
- Re-implemented source files following ponytail principles
- Only functional code — no boilerplate, no unrequested abstractions
- May merge multiple original files into fewer files
- `ponytail:` comments mark intentional simplifications with upgrade paths
- One runnable check per non-trivial logic unit (assert-based, no test framework)

**`validation/`** — Equivalence verification:
- `spec.yaml` — Extracted behavioral spec (inputs, outputs, edge cases)
- `tests/` — Validation test suite that runs against BOTH `standard/` and `ponytail/`
- `reports/` — Per-run comparison reports (output match, performance, LOC diff)

---

## Transformation Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│ Phase 1: Research & Audit             ✅ COMPLETE                │
│   Clone ponytail repo                                          │
│   Research capabilities                                        │
│   Audit all 5 codebases                                         │
│   Produce capability doc + scope doc                            │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ Phase 2: Per-Project Setup          ✅ job-finder DONE           │
│   Create ponytails/<project>/standard/                          │
│   Copy original source (frozen snapshot)                        │
│   Create ponytails/<project>/validation/                        │
│   Extract behavioral spec → spec.yaml                           │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ Phase 3: Ponytail Rewrite           ✅ job-finder DONE           │
│   For each source file or module:                               │
│     1. Present spec to ponytail-driven agent                    │
│     2. Agent writes minimal implementation                      │
│     3. Save to ponytails/<project>/ponytail/                    │
│     4. Run validation checks                                    │
│     5. If fail: iterate or annotate gap                         │
│                                                                  │
│   Result: 15 modules, 990 LOC, 29% reduction, all checks pass   │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ Phase 4: Validation & Report    ← YOU ARE HERE (job-finder)     │
│   Run equivalence test suite against both versions               │
│   Compare: LOC, dependencies, test count, performance           │
│   Generate per-project report                                   │
└─────────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────────┐
│ Phase 5: Integration Decision                                   │
│   Per module: accept ponytail version or keep original           │
│   Document any modules where ponytail could not match behavior  │
│   Present final cross-project comparison                        │
└─────────────────────────────────────────────────────────────────┘
```

### How the Transformation Is Applied

Two modes:

**A. Batch script approach** — A Python script iterates over source files, feeds each to an OpenCode/Claude Code agent (via subprocess or `task` tool) with the prompt: *"This file does [spec]. Rewrite it using ponytail rules (YAGNI, stdlib, native, one line, minimum). Output only the new code."* Saves output to `ponytail/` tree.

**B. Per-file interactive** — An agent reads a source file, extracts its spec, and rewrites it manually with ponytail rules active. More accurate, slower. Recommended for critical modules.

**Recommended**: Hybrid — batch for utility/boilerplate files, interactive for core logic.

---

## Validation Plan

### Equivalence Tests

Each validation test suite validates that for the same inputs:

1. **Output equivalence**: ponytail code produces identical outputs to standard code
2. **Error handling**: same error behavior (raises same exceptions, handles same edge cases)
3. **Resource usage**: acceptable (ponytail may use more CPU for stdlib calls but less memory)

### Validation Methods

| Method | When | How |
|--------|------|-----|
| **Unit equivalence** | Per-function | Run same test inputs against both implementations, compare outputs |
| **Integration equivalence** | Per-module | Run same pipeline inputs through both versions |
| **Manual review** | Complex logic | Human reviews ponytail: comments to confirm valid simplifications |
| **Property-based** | Data processing | Generate random inputs, verify both versions produce same results |

### Success Criteria

- ponytail output passes 100% of equivalence tests
- LOC reduction of 40-80% per module (consistent with ponytail's benchmark claims)
- No reduction in validation, error handling, or security
- All `ponytail:` shortcuts have documented upgrade paths

---

## Effort Estimates per Project

| Project | LOC (std) | LOC (ponytail) | Reduction | Standard copy | Spec extraction | Ponytail rewrite | Validation | Total (hours) |
|---------|-----------|----------------|-----------|--------------|----------------|-----------------|------------|--------------|
| **job-finder** | 1,393 | 990 | **29%** | 0.5 ✅ | 2 ✅ | 4 ✅ | 3 ⚠️ | **9.5** |
| **GE_light** | 4,431 | — | — | 0.5 | 4 | 10 | 5 | **19.5** |
| **Blue Bet** | 8,921 | — | — | 1 | 6 | 16 | 8 | **31** |
| **project-0** | 400 | — | — | 0.5 | 1 | 1 | 1 | **3.5** |
| **superclean** | 6,994 | — | — | 1 | 4 | 8 | 5 | **18** |
| **Cross-project infra** | — | — | — | — | — | — | — | **4** |
| **Total** | **22,511** | — | — | **3.5** | **17** | **39** | **22** | **~85** |

**Note**: These are AI-assisted rewrite hours (agent time, not wall clock). Actual wall time depends on validation depth and iteration count.

**job-finder actuals**: 15 ponytail modules (from 20 standard files), named imports over packages, stdlib sqlite3 over SQLAlchemy, argparse over typer, dataclass over pydantic. File count: 20 → 15. Dependencies eliminated: sqlalchemy, alembic, pydantic-settings, typer, rich.

---

## User Decisions (confirmed 2026-06-18)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Approach | **Re-implement from spec** | Ponytail agent rewrites code following YAGNI/stdlib/minimum rules — correct reading |
| Output language | **Same language by default; cross-language selectively** | Cross-language allowed only when clearly worth it — don't push to maximum, consider learning cost |
| Validation depth | **Functional equivalence OK** | Same behavior with documented differences is acceptable |
| PoC project | **job-finder first** | Smallest, best-structured, has tests — fastest validation |
| Original code | **Keep both for now** | `standard/` and `ponytail/` both preserved; decision deferred based on results |
| Ponytail rules permanence | **Permanently active when inside `/ponytail/` subfolder** | If folder-scoped rules aren't possible, apply permanently
