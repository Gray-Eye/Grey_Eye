# Session Dump Pipeline — Gap Analysis

> Handoff document for the agent responsible for Track A.
> Written 2026-07-04 after verifying `ge_memory.db` state.

## Database State

**File:** `Repos/GE_light/data/memory/ge_memory.db`

### Tables Checked

| Table | Rows | Status |
|-------|------|--------|
| `session_dumps` | **0** | Empty — schema exists but never populated |
| `sessions` | 9 | All sandbox/test entries — no real OpenCode session transcripts |

### `session_dumps` Schema

```sql
id           INTEGER PRIMARY KEY,
agent        TEXT,
session_id   INTEGER,
date         TEXT,
full_content TEXT,
source       TEXT,
created_at   TIMESTAMP
```

### `sessions` Sample Content

Rows contain only test data like `{"sandbox": true, "prompt": "hello"}`. No real OpenCode interaction transcripts.

## What This Means

The session dump pipeline was planned (see `Active/docs/plans/track-A-session-dump-pipeline.md`) but never implemented. OpenCode session transcripts are not being captured into GE's memory.

## Required Work

1. **Build dump mechanism** — hook into `ge_core/session_manager.py:_cleanup()` to dump the full conversation history into `session_dumps` at session end using controlled `INSERT` statements.
2. **Build bronze_to_ge.py** — a script to import existing OpenCode transcript files into `session_dumps`.
3. **Brain protection** — all writes to `ge_memory.db` go ONLY to the `session_dumps` table via dedicated pipeline code. Never read or write other tables.

## Next Actions for GE Conversation Cycle (Track B)

After this pipeline is built, or in parallel: start GE, verify B1+B2+B3 improvements:
- "Loading weights" no longer appears at startup (B1)
- First query TTFT feels faster (B2 — parallel RAG/KR + B3 — single embedding)
- Spot the next bottleneck and fix it

## Relevant Files

| File | Purpose |
|------|---------|
| `Active/docs/plans/track-A-session-dump-pipeline.md` | Full Track A plan |
| `Active/docs/plans/track-B-performance-tuning.md` | Full Track B plan |
| `Active/Next_build.txt` | Workspace priority queue (item 1 = session dumps) |
| `Repos/GE_light/ge_core/session_manager.py` | `_cleanup()` method — auto-dump hook target |
| `Repos/GE_light/ge_core/memory_engine.py` | Database interface layer — pipeline code lives here or in a dedicated module |
