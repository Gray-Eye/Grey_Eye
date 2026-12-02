# GE Memory Triple Architecture — Orchestration Plan

> **Status:** Active — Phase 0 in execution
> **Audience:** GRAI (validator), subagents (executors)
> **Rule:** Zero deletions — all work produces new files. Archive deferred.

---

## 1. Ground Rules for This Execution

1. **Zero deletions.** No existing document is ever deleted or overwritten. Every new entity is a new file. Even one-line changes spawn new documents if they cannot be appended to existing `.md` output.
2. **Delegate everything.** The main session never writes code. Every milestone runs as one or more subagents via the `task` tool. Main session orchestrates, reviews, and validates.
3. **Subagent transcript rule.** Every subagent prompt MUST include: *"Return your full reasoning transcript including all intermediate findings, file reads, code changes attempted/reverted, and decision points. Do not summarize or abbreviate."*
4. **PDs resolved before execution.** Pending Decisions 1-4 are validated by GRAI after the mda-analyst gap analysis, before any code touches disk.
5. **Ponytail project root** = `Active/ponytails/GE_light/ponytail/`
6. **No job-finder data in memory or RAG.** The 43k job-finder chunks belong to a past test. Keep memory and RAG clean — job-finder is a separate domain not in scope for the triple architecture.
7. **Separate domain FAISS indexes.** Each channel has its own `index.faiss`. Never share a single index across channels. Query quality is preserved by loading only the relevant domain index at query time.

---

## 2. Phase Map

```
Phase 0: mda-analyst-v2 Gap Analysis ───► GRAI validates PD-1:PD-4
    │
    ▼
Phase 1: M0 — Emergency Recovery + Governance
    ├── Subagent A: Restore brain → integrity check → first backup → governance rules
    └── Subagent B: backup_brain.py → main.py hook → verify (parallel with A)
    │
    ▼
Phase 2: M1 — Workspace Knowledge Channel
    └── Subagent C: metadata_db.py → seed speakers → extract 1.4k chunks → build FAISS
    │
    ▼
Phase 3: M2 — Knowledge Artificial Channel
    └── Subagent D: knowledge_artificial dir → channel schema → FAISS foundation → cloud sync hook
    │
    ▼
Phase 4: M3 — RAG Docs + Query Router
    └── Subagent E: rag_docs dir → separate domain FAISS indexes → knowledge_router.py → test
    │
    ▼
Phase 5: M4 — Lock + Verification
    ├── Subagent F: update Next_build.txt, write task logs
    └── Subagent G: pytest --cov ≥80%, ruff check, import check (parallel)
```

---

## 3. Phase 0 — mda-analyst-v2 Gap Analysis

### Purpose
Before any code is written, the mda-analyst-v2 agent runs a dual-agent adversarial loop (Builder + Sceptic) over the three existing plans to surface gaps, edge cases, and hidden dependencies. The output resolves Pending Decisions 1-4 for GRAI's sign-off.

### Execution

| Step | Action | Who |
|------|--------|-----|
| 0.1 | Spawn mda-analyst-v2 subagent with the three plan documents | Main session |
| 0.2 | Subagent runs up to 5 Builder+Sceptic iteration loops | Subagent |
| 0.3 | Subagent writes final MDA analysis to `docs/plans/GE-mda-analysis.md` | Subagent |
| 0.4 | GRAI reads MDA analysis and validates PD-1 through PD-4 | Human |

### Input Documents (fed to subagent)
1. `Active/docs/plans/GE-memory-triple-architecture.md` — Canonical master plan (332 lines)
2. `Active/docs/GE-knowledge-architecture-plan.md` — Detailed technical design (924 lines)
3. `Active/docs/GE-memory-master-plan.md` — Executed foundation plan (111 lines)

### Output
- `Active/docs/plans/GE-mda-analysis.md` — New file, never overwrites anything

### Gate Condition
Phase 1 begins only after GRAI responds with validated decisions for PD-1 through PD-4.

---

## 4. Phase 1 — Milestone 0: Emergency Recovery + Governance

### Subagent A — Brain Restoration + Governance Rules

| Step | Action | File |
|------|--------|------|
| A.1 | Copy `sandbox/data/memory/ge_memory.db` → `ponytail/data/memory/ge_memory.db` | `ponytail/data/memory/ge_memory.db` (NEW) |
| A.2 | `PRAGMA integrity_check` on restored DB | — |
| A.3 | First timestamped backup via `tools/backup.py` or manual copy | `ponytail/backups/ge_memory/ge_memory_*.db` (NEW) |
| A.4 | Write brain protection rules into `Active/AGENTS.md`, `ponytail/AGENTS.md`, recovery plan | MODIFY existing |
| A.5 | Verify DB is readable by `MemoryEngine` | — |

**Dependencies:** None (runs in parallel with Subagent B)

### Subagent B — Backup System

| Step | Action | File |
|------|--------|------|
| B.1 | Create `tools/backup_brain.py` with backup/restore/list/prune | `ponytail/tools/backup_brain.py` (NEW) |
| B.2 | Add auto-backup hook in `main.py` startup (`ge_memory_backup()`) | MODIFY `ponytail/main.py` |
| B.3 | Verify: `python tools/backup_brain.py list` shows 1 snapshot | — |

**Dependencies:** None (runs in parallel with Subagent A)

---

## 5. Phase 2 — Milestone 1: Workspace Knowledge Channel

### Subagent C

| Step | Action | File |
|------|--------|------|
| C.1 | Create `data/workspace_knowledge/` with `.gitkeep` | `ponytail/data/workspace_knowledge/` (NEW) |
| C.2 | Create `ge_core/metadata_db.py` with shared tables: speakers, channels, sessions, chunks_workspace_knowledge | `ponytail/ge_core/metadata_db.py` (NEW) |
| C.3 | Seed 11 speakers into metadata.speakers | seed data |
| C.4 | Extract 1.4k engineering chunks from sandbox merged FAISS → workspace_knowledge index | `index.faiss` (NEW) |
| C.5 | Build `index.faiss` for workspace_knowledge from extracted chunks | `chunks_cache.json` (NEW) |
| C.6 | Verify: query returns engineering docs, not job listings | — |

**Dependencies:** Phase 1 complete (brain restored, governance in place)

---

## 6. Phase 3 — Milestone 2: Knowledge Artificial Channel

**GRAI directive:** No job-finder data. This channel is a clean foundation for future AI-fed knowledge. Job-finder chunks (43k from sandbox) are from a past test — excluded entirely.

### Subagent D

| Step | Action | File |
|------|--------|------|
| D.1 | Create `data/knowledge_artificial/` with `.gitkeep` | `ponytail/data/knowledge_artificial/` (NEW) |
| D.2 | Add `chunks_knowledge_artificial` table to metadata.db | MODIFY `ge_core/metadata_db.py` |
| D.3 | Create empty `index.faiss` and `chunks_cache.json` for knowledge_artificial channel | Data files (NEW) |
| D.4 | Wire opencode cloud sync hook (session-end → push to knowledge_artificial) | MODIFY <config or hook> |
| D.5 | Verify: metadata.db has knowledge_artificial channel registered, FAISS ready | — |

**NOTE:** This channel has zero content at creation. Content grows as opencode sync feeds it. The schema and FAISS are ready but empty — a defined area of knowledge, clean and uncontaminated.

**Dependencies:** Phase 2 complete (metadata_db.py exists)

---

## 7. Phase 4 — Milestone 3: RAG Docs + Query Router

**GRAI directive:** Separate domain FAISS indexes — each channel has its own `index.faiss`. Query quality is preserved by loading only the relevant domain index at query time. No shared indexes, no wrapper class over RAGSync.

### Subagent E

| Step | Action | File |
|------|--------|------|
| E.1 | Create `data/rag_docs/` with `.gitkeep` | `ponytail/data/rag_docs/` (NEW) |
| E.2 | Add `chunks_rag_docs` table to metadata.db | MODIFY `ge_core/metadata_db.py` |
| E.3 | Create empty `index.faiss` and `chunks_cache.json` for rag_docs channel | Data files (NEW) |
| E.4 | Adapt `RAGSync` → multi-index mode: instantiate separate RAGSync per channel dir, use `channel.query()` routing | MODIFY `ge_core/rag_sync.py` |
| E.5 | Build `ge_core/knowledge_router.py`: keyword rules → timeout LLM fallback → channel selection, loads the correct domain index | `ge_core/knowledge_router.py` (NEW) |
| E.6 | Integrate router into `sandbox/test_recall_v2.py` | MODIFY `sandbox/test_recall_v2.py` |
| E.7 | Verify: full suite passes + query returns correct channel only | — |

**FAISS design:** Three separate `index.faiss` files — one per active channel (workspace_knowledge, knowledge_artificial, rag_docs). The router selects which index to load at query time. Workspace channel is the default for engineering queries. Never share a single index across domains.

**Dependencies:** Phase 2 complete (separate index pattern proven), PD-3 validated (format phases), PD-4 validated (ingestion architecture)

---

## 8. Phase 5 — Milestone 4: Lock + Documentation

### Subagent F — Documentation

| Step | Action | File |
|------|--------|------|
| F.1 | Update `Active/docs/plans/GE-memory-triple-architecture.md` status to "Executing" | Plan doc update |
| F.2 | Write task completion log to `task-completed/` | `task-completed/YYYY-MM-DD_NNN-triple-arch-execution.md` (NEW) |
| F.3 | Update `Active/Next_build.txt` — mark M0-M4 complete, adjust queue | MODIFY |

### Subagent G — Verification (parallel with F)

| Step | Action | Criteria |
|------|--------|----------|
| G.1 | `pytest --cov=ge_core --cov=ge_utils --cov=tools tests/` | >= 80% |
| G.2 | `ruff check .` | Clean |
| G.3 | Import check: all 17 modules | Clean |
| G.4 | `python tools/backup_brain.py list` | 1+ snapshots |

**Dependencies:** Phases 1-4 complete

---

## 9. Pending Decisions (PD-1:PD-4) — Referenced from Master Plan

These four decisions are resolved by GRAI after the mda analyst gap analysis:

| ID | Topic | Resolution | Must Resolve Before |
|----|-------|-----------|---------------------|
| PD-1 | Multi-channel feeding pipeline | **GRAI RESOLVED:** Rewrite index_everything.py → native multi-channel output. No `--include-jobs` flag — job-finder excluded from scope. | Phase 2 (M1) |
| PD-2 | OpenCode Cloud Sync hook | **GRAI RESOLVED:** Hybrid — session-end push primary, periodic polling fallback | Phase 3 (M2) |
| PD-3 | RAG Docs format priority | **GRAI RESOLVED:** Phase 1: PDF+text+md → Phase 2: Images → Phase 3: Audio → Phase 4: Video. MVP gate (≥80% coverage + code review) for Phase 1→2. | Phase 4 (M3) |
| PD-4 | Ingestion architecture | **GRAI RESOLVED:** Full rebuild per channel (MVP). Separate FAISS indexes per domain. | Phase 4 (M3) |

See `Active/docs/plans/GE-memory-triple-architecture.md` §9 for full context on each.

---

## 10. File Manifest (all new, zero deletions)

| File | Phase | Action | Description |
|------|-------|--------|-------------|
| `Active/docs/plans/GE-mda-analysis.md` | P0 | CREATE | mda-analyst-v2 output |
| `ponytail/data/memory/ge_memory.db` | M0.1 | COPY | Brain restoration |
| `ponytail/tools/backup_brain.py` | M0.5 | CREATE | Backup tool |
| `ponytail/data/workspace_knowledge/` | M1.1 | CREATE | Directory |
| `ponytail/ge_core/metadata_db.py` | M1.2 | CREATE | Metadata DB module |
| `ponytail/data/knowledge_artificial/` | M2.1 | CREATE | Directory |
| `ponytail/data/rag_docs/` | M3.1 | CREATE | Directory |
| `ponytail/ge_core/knowledge_router.py` | M3.4 | CREATE | Query router |
| `ponytail/backups/ge_memory/` | M0.3 | CREATE | Backup directory |
| `ponytails/GE_light/task-completed/*.md` | M4 | CREATE | Task logs |

**Modified files** (in-place edits, not deletions):
- `ponytail/main.py` — add backup hook
- `ponytail/ge_core/rag_sync.py` — multi-index mode (separate RAGSync per channel dir)
- `ponytail/ge_core/metadata_db.py` — add per-channel tables (M2, M3 steps)
- `sandbox/index_everything.py` — multi-channel output (no job-finder path)
- `sandbox/test_recall_v2.py` — integrate router
- `Active/AGENTS.md`, `ponytail/AGENTS.md` — brain protection rules
- `Active/Next_build.txt` — task queue update

---

## 11. Dependency Graph

```
P0 (MDA analysis)
  │
  └── GRAI validates PD-1:PD-4
        │
    ┌───┴────────────────────┐
    │                        │
  M0.A (restore)         M0.B (backup_brain)
  (gov rules)             (backup tool+hook)
    │                        │
    └─────────┬──────────────┘
              │
            M1.C (workspace_knowledge)
              │
            M2.D (knowledge_artificial, clean foundation)
              │
            M3.E (rag_docs + separate FAISS indexes)
              │
        ┌─────┴─────┐
      M4.F (docs)  M4.G (verify)
```

---

## 12. Execution Protocol

1. **Main session** spawns one subagent per phase step and waits for its transcript
2. **Subagents** use `Read`, `Write`, `Edit`, `Bash`, `Grep`, `Glob` as needed — but NOT `Task` (no nested delegation)
3. **Subagents** return full transcripts — no summaries, no abbreviations
4. **Main session** writes task logs after each phase, never between sub-steps within a phase
5. **GRAI validates** at PD gates and at the end of M4 before pushing
6. **If a subagent fails**, the main session re-reads the failed step, diagnoses, re-spawns with corrected instructions
