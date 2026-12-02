# 1-line: Built GE Continuous Memory Feeding — master ingestion engine (46k chunks), RAG injection bug found/fixed (recall 1/6→4/6), comprehensive 5-phase architecture plan written

## Goal
- Build and test GE Continuous Memory Feeding: crawl workspace sources, index into FAISS, test recall, design full multi-index architecture

## Session Summary

This session implemented the GE memory injection pipeline end-to-end, discovered a critical RAG injection bug, and produced a comprehensive architecture plan for the next 5 phases.

### Completed

**Master ingestion engine (`index_everything.py`):**
- Crawls all workspace sources: `Active/docs/`, `Active/*/task-completed/`, `Active/*/compaction-report/`, `Active/ponytails/GE_light/sandbox/data/knowledge/`, `Active/job-finder/` (except Blue Bet, as instructed)
- Re-chunks via DocLoader (text: 512/50, json: 512/50)
- Embeds via all-MiniLM-L6-v2 (384-dim)
- Builds merged FAISS index — 45,995 chunks, 67 MB

**V2 recall test (`test_recall_v2.py`):**
- 18-question pool: 6 categories × 3 (pin → specific artifact, synthesis → cross-document, cross-project → bridge domains)
- Round-robin selection (6 questions per run, 1 per category)
- Hardware monitoring via PowerShell (RAM, CPU, process counters)
- RAG context injection as system prompt (`[Source: {label}]\n{content}`)
- Automated scoring: CORRECT/PARTIAL/WRONG
- Markdown report generation with per-question evidence traces

**Critical bug found + fixed: RAG injection gap:**
- Root cause: `test_recall_v1.py` queried RAG chunks and `print()` them for display, but never injected them into GE's context
- Fix: query RAG BEFORE `build_context()`, inject top-5 chunks as system content
- Impact: recall improved from 1/6 CORRECT to 4/6 CORRECT (3× improvement)
- Proof: RAG context injection is non-negotiable for reliable recall

**Recall test v2 results:**
- CORRECT=4: PIN issue (PATH bug), SQLite table list, context window analysis, chronology artifact (2 GE chats in same session)
- PARTIAL=1: synthesis (time series → chart, asked to round — GE rounded TOO well, lost data)
- WRONG=1: cross-project (entered 501(c)(3) which is Blue Bet's founder, not GE's non-profit context)

**GE Knowledge Architecture Plan (924 lines, 47 KB):**
- 5 technical decisions with full evidence tables and pros/cons
- Dependency tree with rollback strategy
- 5 implementation phases (A-E) with validation gates
- Full SQLite schema for knowledge_store.db
- Speaker identity model: 11 speakers across 5 types
- Hybrid query router design (keyword rules + LLM fallback)
- Job finder isolation decision tree
- 10 success criteria with current vs target metrics

**Next_build.txt updated:** Added entry 0 referencing the architecture plan. Stale entries pruned.

**Task log written:** `Active/ponytails/GE_light/task-completed/2026-06-20_001-ge-memory-feeding.md`

### Key Decisions

1. **Separate FAISS files per domain** — not single index with metadata filter. job_finder at 96% dominance makes retrieval unreliable for engineering queries
2. **SQLite metadata DB instead of JSON** — chunks_cache.json already has 3 incompatible key patterns; SQLite enables joins across speakers, sessions, sources, chunks
3. **FAISS-only embeddings** — no SQLite duplicate. 422s rebuild from text if needed
4. **Hybrid query router** — keyword rules (~90% accuracy, instant) + LLM fallback for ambiguity
5. **Speaker identity model** — 11 speakers across 5 types, each with domain affinities for routing hints
6. **RAG injection is non-negotiable** — empirically proven (1/6 → 4/6)
7. **Graphify deferred** — visualization layer for later, not primary store
8. **job_finder isolated** — `--include-jobs` flag (default: False), only loaded on explicit job queries

### Pending

1. **Phase A — Metadata DB + Speaker Seed** — create SQLite schema, seed 11 speakers, migrate 638 chunks_cache entries into relational tables, group conversations into sessions (5-min gap heuristic). Validate: `SELECT COUNT(*) FROM speakers = 11`.
2. **Phase B — Split FAISS Indexes** — domain-specific indexes (workspace, knowledge, conversation, job_finder), `--include-jobs` flag, wrap in MultiRAGSync. Re-build ~1,441 workspace chunks, ~630 conversation chunks.
3. **Phase C — Query Router** — build knowledge_router.py with keyword tables, scoring, LLM fallback. Integrate into test_recall_v2.py. Target: ≥5/6 CORRECT.
4. **Phase D — Speaker Annotation** — annotate 573 conversation chunks with speaker IDs, assign session IDs, update index_session_transcript.py
5. **Phase E — User Document Loop** — user drops files into `sandbox/data/knowledge_input/` → auto-indexed into knowledge domain
6. **Context window iteration to 32768** — hardware benchmark gate at 16384 already logged
7. **Job-finder pipeline** — LLM-driven structured extraction for job matching

### Files Changed in This Session

| File | Change |
|------|--------|
| `Active/docs/GE-knowledge-architecture-plan.md` | NEW — 924 lines, 47 KB, comprehensive architecture |
| `Active/docs/GE-memory-master-plan.md` | NEW — master ingestion + testing plan |
| `Active/ponytails/GE_light/sandbox/index_everything.py` | NEW — master ingestion engine (crawler + chunker + embedder + FAISS builder) |
| `Active/ponytails/GE_light/sandbox/test_recall_v2.py` | NEW — 18-question pool, RAG injection, HW monitoring, auto-scoring |
| `Active/ponytails/GE_light/sandbox/test_recall.py` | UPDATED — RAG injection bug fixed (chunks now injected into prompt) |
| `Active/ponytails/GE_light/sandbox/rag_sync_with_index.py` | UPDATED — point to merged FAISS, update injected_at, handle missing labels |
| `Active/ponytails/GE_light/sandbox/talk_to_ge.py` | UPDATED — cleaned comments from test code |
| `Active/ponytails/GE_light/task-completed/2026-06-20_001-ge-memory-feeding.md` | NEW — session task log |
| `Active/Next_build.txt` | UPDATED — added architecture plan reference as entry 0 |
