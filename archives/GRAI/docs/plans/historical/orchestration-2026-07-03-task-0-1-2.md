# Orchestration Plan — Tasks 0, 1, 2

**Date:** 2026-07-03
**Context:** user-level (infra/tooling)
**Source:** `Active/Next_build.txt`

---

## Summary

| Task | Description | Subagents | Parallel |
|------|-------------|-----------|----------|
| 0a | Session dump → Grey Eye dedicated table | 5 | With 0b, 1, 2 |
| 0b | Backlog rebuild (~100 entries) | 4 | With 0a, 1, 2 |
| 1 | Split Next_build.txt + smart backup (4-retention) | 6 | With 0a, 0b, 2 |
| 2 | MDA agent registration + RAG gap analysis | 4 | With 0a, 0b, 1 |

---

## Task 0a — Session Dump into Grey Eye

**Goal:** Full raw session content → dedicated table in GE_light's DB.

**Infrastructure already exists:**
- `dump_session.py` → bronze NDJSON in `transcripts/bronze/`
- `silver_processor.py` → SQLite `events` table in `transcripts/silver/transcript_store.db`
- `gold_bridge.py` → FAISS via RAGSync

**Missing:** Direct pipeline from bronze/silver into GE_light's own DB.

| # | Subagent | Work | Output |
|---|----------|------|--------|
| 0a.1 | explore | Read GE_light DB schema, design `session_dumps` table | Schema design |
| 0a.2 | build | Add `session_dumps` table to `memory_engine.py` OR create standalone tool | Code change |
| 0a.3 | build | Create `scripts/bronze_to_ge.py` — reads bronze NDJSON, inserts into GE_light | New script |
| 0a.4 | build | Wire into `pipeline.py` as new gold step | Code change |
| 0a.5 | task-log | Write completion entry | Markdown |

---

## Task 0b — Backlog Rebuild

**Goal:** BACKLOG.md rebuilt to ~100 entries from all existing docs.

| # | Subagent | Work | Output |
|---|----------|------|--------|
| 0b.1 | explore | Scan ALL directories for task-completed entries, count total | Discovery report |
| 0b.2 | build | Run `update-backlog.py`, modify discovery if coverage is low | Updated BACKLOG.md |
| 0b.3 | backup | Copy BACKLOG.md to `backups/backlog/` with timestamp | Backup file |
| 0b.4 | task-log | Write completion entry | Markdown |

---

## Task 1 — Split Next_build.txt + Smart Backup

**Goal:** Per-repo `next_build.md` files, prune brain backups to 4 (today/yesterday/last week/last month).

| # | Subagent | Work | Output |
|---|----------|------|--------|
| 1.1 | explore | Scan each repo for existing `next_build.md`, extract project items | Extraction report |
| 1.2 | write (×3) | Create per-repo `next_build.md` for Blue Bet, superclean, job-finder | 3 files |
| 1.3 | edit | Thin `Active/Next_build.txt` to cross-project items only | Edited file |
| 1.4 | build | Modify `backup_brain.py` — add `prune_smart()` (4-retention) | Code change |
| 1.5 | bash | Run `prune_smart()`, then fresh backup | Executed |
| 1.6 | task-log | Write completion entry | Markdown |

---

## Task 2 — MDA Agent + RAG Gap Analysis

**Goal:** MDA agent in opencode config, gap analysis on GE_light RAG.

| # | Subagent | Work | Output |
|---|----------|------|--------|
| 2.1 | explore | Read archived `mda-analyst-v2.md`, map RAG components to MDA domains | Mapping report |
| 2.2 | build | Copy agent to `~/.opencode/agents/`, register in `opencode.json`, backup | Config change |
| 2.3 | mda subagent | Run dual-agent adversarial loop on GE_light RAG system | `MDA-rag-gap-analysis.md` |
| 2.4 | task-log | Write completion entry | Markdown |

---

## Dependency Graph

```
Task 0a ─┬─ 0a.1 → 0a.2 → 0a.3 → 0a.4 → 0a.5
          │
Task 0b ──┴─ 0b.1 → 0b.2 → 0b.3 → 0b.4
          │
Task 1 ───┬─ 1.1 → 1.2 → 1.3 → 1.4 → 1.5 → 1.6
          │
Task 2 ───┴─ 2.1 → 2.2 → 2.3 → 2.4
```

All tasks run in parallel. Steps within each task are sequential.
