# Must Decide Area (MDA) Analysis: GE Memory Triple Architecture

- **Total Iterations Completed:** 5
- **Emergent Gaps Resolved During Loops:** 12 (schema conflict between plans, missing chunk-cache phaseout path, subagent scheduling dependency, concurrent FAISS write safety, script overlap resolution, hardware pressure analysis, speaker model normalization, governance scope controversy — Builder vs Sceptic resolved, feedback loop between rollback strategy and subagent status tracking, transcript domain ambiguity, monitoring gap for backup system, test suite ownership for new modules)
- **Builder vs Sceptic Summary:** Builder pushed for conventional design and proportional effort — argued automated governance enforcement is over-engineering for a documented rule set, and subagent coordination can be handled by simple scheduling ordering rather than a protocol. Sceptic countered that the "brain protection is absolute" rule is meaningless without enforcement, and parallel subagents need explicit status synchronization. Builder conceded governance needs at minimum a pre-commit check, but rejected a full agent monitoring system as O(N). Sceptic agreed to file-based flag protocol instead of inter-agent messaging. Builder also raised that `test_recall_v2.py` currently has no test coverage at all (it's a manual validation script), which needs addressing for the new router code. Sceptic identified that the memory pressure concern for 4-index loading was overstated since the router loads one index at a time, but flagged that concurrent writes to different FAISS indexes during parallel subagent execution is a real risk. Final resolution: 10 gaps consolidated from 16 initial findings, with 10 decision trees covering all PD-1:PD-4 plus 6 emergent gaps.

---

## Tier 1: Strategic — Architecture & Migration

### Gap 1: sandbox→ponytail Transition + Brain Migration
*Upstream Dependencies:* sandbox/index_everything.py (293 lines, single merged FAISS, 46k chunks). ge_memory.db (existing in sandbox & GE_light/data/memory/).  
*Downstream Dependencies:* All 4-channel FAISS indexes. M1.4 (extract 1.4k workspace chunks). M2.3 (migrate 43k job_finder chunks). The `--include-jobs` flag semantics.

#### 1. Decision Path
##### Q1: What happens to the existing single merged FAISS from sandbox/data/knowledge/?
- [ ] **PRESERVE AS-IS** — *Because:* Keep sandbox operational as fallback. Accept 4 copies of data (sandbox merged + 4 channel indexes in ponytail). Simple but wastes ~67 MB.
- [ ] **DELETE AFTER MIGRATION** — *Because:* The whole point of the triple architecture is to eliminate the merged index. Once 4 channel indexes are built, the merged index is technical debt. Saves disk space, prevents accidental usage.
- *Alternative:* ARCHIVE to `ponytail/backups/old_knowledge/` — *Because:* Preserves referential integrity for any tool that still references the old path. Conservative, but adds a messy archive directory.

##### Q2: How is ge_memory.db copied from sandbox to ponytail? (M0.1)
- [ ] **A) FILE COPY (shutil.copy2)** — *Because:* Simplest. ge_memory.db is SQLite, file-level copy is safe if GE is not writing during copy. Takes ~2 seconds for ~5 MB. Risk: copy mid-write corrupts destination.
- [ ] **B) SQLite BACKUP (backup API)** — *Because:* Transaction-safe. `sqlite3.backup()` copies while source is live. Guarantees consistent snapshot. But needs open connection to source DB, which exists in sandbox but not in ponytail context.
- [ ] **C) SYMLINK** — *Because:* Zero copy, zero risk. But violates the explicit storage hierarchy (ponytail/data/ vs GE_light/data/). Links break on filesystem moves.
- *Alternative (cross-cutting):* RUN `PRAGMA integrity_check` on the COPIED file, not the source — *Because:* Copy corruption is what we're guarding against, not source corruption.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | File copy + integrity check on destination | Simple, works for single-user access pattern | Known risk if GE is concurrently writing; accept for MVP |
| Smart Default | File copy with retry (max 3 attempts, 1s apart) | Mitigates transient copy errors without complexity | Sets pattern for all future DB copy operations |
| Robust | SQLite backup API with WAL checkpoint flush | Transaction-consistent snapshot guarantees | Adds `sqlite3` backup step; requires connection to source DB (which may need different `MemoryEngine` constructor) |
| Max Perf | rsync-style diff copy | 5 MB DB copies in ~50ms, not worth the complexity | Over-engineering for this scale; revisit at 100 MB+ |

#### 3. Decision Tree
```
[Start: sandbox→ponytail transition]
│
├─ Q1: Existing merged FAISS?
│  ├─ PRESERVE: Keep sandbox/index_everything.py operational
│  │  └─ Risk: tools accidentally use old index instead of channelized one
│  └─ DELETE: ponytail is the only knowledge path
│     └─ Need: migration script to decompose 46k single index → 4 channel indexes
│         ├─ Can we read the existing index.faiss by chunk label?
│         ├─ NO → must re-run index_everything.py in multi-channel mode (422s)
│         └─ YES → FAISS metadata extraction → route to channels (untested path)
│
├─ Q2: Copy method for ge_memory.db?
│  ├─ FILE COPY → integrity check on destination
│  │  └─ Risk: copy during write → corrupted destination
│  └─ SQLite BACKUP → WAL checkpoint → backup API
│     └─ Cost: extra dependency on MemoryEngine connection
│
└─ Decision: FILE COPY + 3-retry is the pragmatic default for 5 MB DB.
    SQLite BACKUP is a MAX 2-hour schedule item if copy corruption is ever observed.
```

---

### Gap 2: Metadata Schema Reconciliation
*Upstream Dependencies:* GE-knowledge-architecture-plan.md §3 (knowledge_store.db schema). GE-memory-triple-architecture.md §3 (metadata.db per-channel schema).  
*Downstream Dependencies:* Phase A (metadata DB creation). M1.2 (shared tables). M2.2 (knowledge_artificial tables). M3.2 (rag_docs tables). All chunk ingestion. Speaker annotation Phase D.

#### 1. Decision Path
##### Q1: Which schema design wins?
- [ ] **A) knowledge_store.db (universal, architecture plan)** — *Because:* Single database with `chunks` table holding all domains. Simpler connection management. Relational joins across domains possible (`SELECT FROM chunks WHERE domain='workspace'`). Proven schema from architecture plan.
- [ ] **B) metadata.db per-channel (triple architecture plan)** — *Because:* Each channel has its own DB with channel-specific tables (`chunks_workspace_knowledge` vs `chunks_rag_docs`). Stronger schema isolation. Each channel can evolve independently.
- [ ] **C) HYBRID: Single metadata.db with shared tables (speakers, channels, sessions) + per-channel chunk tables** — *Because:* Combines both approaches. Shared tables are cross-channel by nature (speakers appear in all channels). Per-channel chunk tables allow different schemas for different content types (RAG docs have `page_count`, knowledge_artificial has `feeding_source`). This is what the triple architecture plan already shows — it just needs clear naming.

*Builder's argument:* Option C. The triple architecture plan's §3 already designs this — speakers + channels are shared, chunks tables are per-channel. The knowledge architecture plan's design was written first and doesn't anticipate the per-channel need. Option C is the natural evolution.

*Sceptic's argument:* Option A is simpler and sufficient. Add a `domain` column to the single `chunks` table instead of per-channel tables. Channel-specific columns can go in JSON metadata. 3 tables (chunks, speakers, sessions) instead of 12+. The triple architecture plan over-engineers this.

##### Q2: What happens to existing chunks_cache.json? (Phase-out path)
- [ ] **A) KEEP FOREVER** — *Because:* RAGSync still reads it on init. The FAISS index and metadata cache are coupled. Changing one without the other breaks RAGSync. Keep both until RAGSync is refactored.
- [ ] **B) PHASE OUT AFTER M3** — *Because:* Once the metadata DB is authoritative and the multi-channel RAG is operational, chunks_cache.json has no role. The FAISS rebuild pipeline reads from the database now. Phase out to eliminate drift.
- [ ] **C) CONVERT TO CACHE-ONLY** — *Because:* chunks_cache.json becomes a denormalized read cache for FAISS rebuild. Written FROM the database (not the other way). This is what the architecture plan says: "JSON only for per-domain chunk caches."

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option C schema (shared tables + per-channel chunks) + C cache policy | Matches triple architecture plan; chunks_cache.json as flat cache for FAISS rebuild | Need metadata_db.py module that creates all tables in one DB file |
| Smart Default | Same as MVP but add database migration framework (Alembic or raw ALTER TABLE scripts) | Schema will evolve as channels mature; having migration scripts from day 1 prevents drift | Adds ~50 lines of migration logic; avoids "can't add column" pain later |
| Robust | Option A schema + virtual columns + generated columns | Single chunks table with JSON metadata — fully extensible without ALTER TABLE | Query performance on JSON keys is slower than typed columns; for 50k chunks this is negligible |
| Max Perf | Option B schema (separate DB files per channel) | Maximum I/O isolation; each channel can be on different storage | Connection management complexity; cross-channel queries impossible without ATTACH DATABASE |

#### 3. Decision Tree
```
[Start: Schema reconciliation]
│
├─ Q1: knowledge_store.db (single) vs metadata.db (per-channel) vs hybrid?
│  ├─ Option A (single): Simple, relational joins work
│  │  └─ Con: RAG docs need page_count field → nullable column for non-doc chunks
│  ├─ Option B (per-channel): Strong isolation, per-channel features
│  │  └─ Con: 3 separate DBs → 3 connections → cross-channel queries impossible
│  └─ Option C (hybrid): Shared tables in one DB + per-channel tables
│     └─ This is what the triple plan already shows. Adopt Option C.
│
├─ Q2: chunks_cache.json phaseout?
│  ├─ KEEP: Easy but drift risk
│  ├─ PHASE OUT after M3: Clean but need DB→JSON export for FAISS rebuild
│  └─ CONVERT to cache-only: DB is source of truth, JSON is read cache
│
└─ Decision: Option C schema (metadata.db with shared + per-channel tables).
    chunks_cache.json → read cache from metadata.db (export on FAISS rebuild).
    Add migration scripts at inception.
```

---

### Gap 9: Milestone Rollback Strategy
*Upstream Dependencies:* M0-M4 milestone dependency graph (§7 of triple plan). Phase A-E rollback design (§D.4 of knowledge architecture plan).  
*Downstream Dependencies:* Subagent execution order. Status tracking for partial failure. git branching strategy.

#### 1. Decision Path
##### Q1: If M2 fails but M1 succeeded, what happens?
- [ ] **A) ROLL BACK ALL** — *Because:* The milestone plan is sequential with cumulative state. If M1 created metadata tables that M2 started using, M1's state is inconsistent without M2. Simple but wasteful.
- [ ] **B) ROLL BACK TO LAST GOOD PHASE** — *Because:* Each phase is independently rollbackable (per §D.4). If M2 fails, only M2 changes revert. M1 state stays. More efficient but requires rigorous phase boundaries.
- [ ] **C) CONTINUE WITH DEGRADED CAPABILITY** — *Because:* M1 (workspace knowledge) is the critical channel. If M2 (knowledge_artificial, job_finder) fails, we still have workspace search. Don't lose working functionality for a failed enhancement.

*Sceptic's argument:* The knowledge architecture plan already designed independent rollbacks (Phase A-E). This works because phases A-E are logically independent. But M0-M4 are NOT independent the same way — M0 creates ALL foundational infrastructure (backup, governance), and M1-M4 all depend on M0. If M0 fails, there's nothing to roll back TO.

*Builder's argument:* Accept Option C for M1-M4 failures (degrade gracefully). For M0 failure, the situation is unrecoverable without manual intervention — that's why we validate M0 before starting M1.

##### Q2: How is subagent execution status tracked for rollback?
- [ ] **A) File-based flag per step** — *Because:* Simple. `M0.4_complete.flag` written by subagent A when governance rules are applied. Other subagents check for it. No inter-agent communication required.
- [ ] **B) Git commit per milestone step** — *Because:* Git history IS the rollback mechanism. If M2 fails, `git reset --hard M1` reverts all changes. Each milestone step is a separate commit with a conventional message.
- [ ] **C) Centralized status database** — *Because:* A `milestone_status` table in the metadata DB tracks which phases are complete. Enables queries like "are all M0 dependencies satisfied?" But adds coupling — metadata DB must exist before M0 even runs.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option C for M1-M4 (degrade) + Option A for status (file flags) | Pragmatic — don't lose working functionality; file flags are zero-infrastructure | Each subagent writes `{step}_complete.flag` as final action; main session polls before proceeding |
| Smart Default | Option B for status (git commits per step) + Option C for degrade | Git commits provide full audit trail; degrade policy prevents unnecessary rollbacks | Need disciplined commit message convention per step ("milestone: M1.4 workspace chunk extraction") |
| Robust | Option B for everything + option C status DB | Maximum traceability; centralized status enables monitoring dashboards | Over-engineering for MVP; add status DB in M4 when documentation infrastructure exists |
| Max Perf | Option B + C + automated rollback script | One command reverses a milestone: `rollback.py --to M1` | 50+ line script; only worth it if phases fail regularly |

#### 3. Decision Tree
```
[Start: Rollback strategy]
│
├─ Q1: M2 failure with M1 success?
│  ├─ ROLL BACK ALL: Simplest but wasteful
│  ├─ ROLL BACK PHASE: Keep M1, revert only M2 — need clean phase boundaries
│  └─ DEGRADE: Keep M1, skip M2 — workspace knowledge works without job_finder
│
├─ Q2: Status tracking mechanism?
│  ├─ File flags: Simple, zero infra
│  ├─ Git commits: Full audit trail, git is the rollback tool
│  │  └─ Risk: automatic git commits from subagents may conflict with user's working tree
│  └─ Status DB: Queryable, but needs DB before M0
│     └─ Circular: M0.2 (integrity check) needs backup, status DB would need M0
│
└─ Decision: DEGRADE (Option C for failures) + FILE FLAGS (Option A for status).
    Git commits are made manually by the orchestrator, not by subagents.
    Status DB deferred until M4 documentation phase.
```

---

## Tier 2: Data/State — Metadata & Storage

### Gap 2 (continued): Speaker Model Normalization
*Upstream Dependencies:* Knowledge architecture plan §4 (5 identity types, 11 speakers). Triple architecture plan §6 (same 11 speakers, different type labels).  
*Downstream Dependencies:* Speaker seed data (M1.3). Speaker annotation (Phase D). Query router domain relevance.

#### 1. Decision Path
##### Q1: Which speaker type naming convention?
- [ ] **A) Knowledge architecture plan** — `human:creator`, `assistant:GE`, `agent:opencode`, `agent:subagent`, `system:workspace`
- [ ] **B) Triple architecture plan** — `creator`, `primary_agent`, `ai_assistant`, `subagent`, `system`, `external`
- [ ] **C) HYBRID** — Combine: `human:creator` (from A) but use `subagent` (from B) instead of `agent:subagent`. `system:workspace` (from A) is more explicit than `system` (from B).

*Builder's argument:* Option C. The human type needs the `human:` prefix to distinguish from the database human. Subagent type is clear enough without the `agent:` prefix — they're always agents. The `system:workspace` label is better than bare `system` because it disambiguates from Python's sys module and from OS-level system messages.

*Sceptic's argument:* Option B. The triple architecture plan is the canonical master plan. The knowledge architecture plan is a source document. We should follow the master plan's naming. But accept that `external` (knowledge_source) is a useful addition not in the triple plan.

#### 2. Decision Tree
```
[Start: Speaker model]
│
├─ Type naming: knowledge_architecture vs triple_architecture vs hybrid?
│  ├─ knowledge: human:creator / agent:opencode / agent:subagent — verbose but explicit
│  ├─ triple: creator / primary_agent / subagent — concise but ambiguous
│  └─ HYBRID: human:creator / opencode / subagent / system:workspace / knowledge_source
│
└─ Decision: HYBRID. human:creator (GRAI), opencode (primary_agent), GE (ai_assistant),
    planner/tdd-guide/etc (subagent), system:workspace, knowledge_source.
    This unifies both plans' intentions.
```

---

### Gap 6: Testing Coverage for New Multi-Channel RAG Code
*Upstream Dependencies:* Current test_rag_sync.py (255 lines, covers RAGSync in mocked mode). New modules: metadata_db.py, knowledge_router.py, multi-channel RAG wrapper.  
*Downstream Dependencies:* M4.3 (pytest --cov ≥ 80%). CI/CD pipeline. Regression detection for schema changes.

#### 1. Decision Path
##### Q1: Who owns the test suite for the new modules?
- [ ] **A) Each module ships with its own test file** — *Because:* Standard convention. `test_metadata_db.py`, `test_knowledge_router.py`, `test_multi_rag.py`. Follows existing pattern in `tests/`.
- [ ] **B) Extended test_recall_v2.py as integration test** — *Because:* The recall test IS the validation for the new RAG. Unit tests for individual modules are secondary to the integration test that proves the system works end-to-end.
- [ ] **C) Both A and B** — *Because:* Unit tests catch regressions in CI (fast, no model needed). Integration tests validate end-to-end behavior (slow, needs Ollama). Different concerns, different test suites.

*Sceptic's argument:* Option C. The current test suite (19 files) has decent coverage but test_recall_v2.py itself has ZERO tests — it's a manual validation script. The new query router code will be executed on every GE query. If the routing logic has a bug, GE retrieves from the wrong channel. Unit tests for the router cost ~100 lines and catch 90% of routing bugs without Ollama.

*Builder's argument:* Option B. The existing unit tests for RAGSync pass because they mock everything. They don't test actual FAISS operations. A mocked test for the router is similarly limited — it tests Python logic, not real routing quality. The recall test IS the meaningful test.

##### Q2: How is the recall test itself regression-tested?
- [ ] **A) Question keywords are the regression suite** — *Because:* If a question's score drops from CORRECT to PARTIAL between runs, we know something changed. The scoring function is deterministic.
- [ ] **B) Golden answer snapshots** — *Because:* Store expected answers for each question. Compare new answers for semantic similarity. More nuanced than keyword scoring.
- [ ] **C) Both A + B with manual review every 5 runs** — *Because:* Keyword scoring is automated but coarse. Semantic comparison is better but needs LLM-as-judge (costly). Manual review every 5 runs catches drift.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option C for ownership (unit tests for router + metadata_db; recall test for integration) + Option A for regression | Unit tests are cheap and catch logic bugs; keyword regression is existing infrastructure | Will need `test_knowledge_router.py` with 20-question test matrix from §6 |
| Smart Default | Same as MVP + automated CI run of router test suite | Adds `pytest tests/test_knowledge_router.py` to CI pipeline | 200 lines of router tests with keyword matrix; runs in <1s (no model needed) |
| Robust | Option C + Option B for regression (golden answers with semantic scoring) | Catches answer-quality regressions, not just keyword presence | Needs LLM-as-judge pass; ~150 tokens × 6 questions = ~900 tokens per regression run |
| Max Perf | Full diff-driven regression — compare `test_results_*.md` across runs, flag anomalies | Automated drift detection for recall quality | Complex; needs parsing test_results.md, computing diffs, alerting on score changes |

#### 3. Decision Tree
```
[Start: Testing strategy]
│
├─ Q1: Unit tests for new modules?
│  ├─ YES: test_metadata_db.py, test_knowledge_router.py, test_multi_rag.py
│  │  └─ Cost: ~300 lines of tests, <1s execution (mocked)
│  └─ NO: Rely on recall integration test only
│     └─ Risk: Logic bugs go undetected until next recall run (may be hours or days)
│
├─ Q2: Recall test regression?
│  ├─ Keyword scoring: Automated, coarse, existing
│  ├─ Golden answers: Better but needs LLM-as-judge
│  └─ Hybrid: Keyword for daily, golden for weekly
│
└─ Decision: Option C for ownership (unit + integration).
    Option A for regression with weekly golden answer review.
    Coverage target for new modules: 90%+ (router logic is deterministic).
```

---

## Tier 3: AI Mechanics — RAG, Routing, Embeddings

### Gap 3: Multi-Channel RAG Architecture Design
*Upstream Dependencies:* RAGSync class (ponytail/ge_core/rag_sync.py, 84 lines). FAISS 384-dim all-MiniLM-L6-v2. 4 target channels (classical excluded — it's the brain, never indexed).  
*Downstream Dependencies:* knowledge_router.py (M3.4). test_recall_v2.py integration (M3.5). All 3 FAISS indexes (workspace, knowledge_artificial, rag_docs). Concurrent write safety.

#### 1. Decision Path
##### Q1: How is the single RAGSync refactored for multi-channel?
- [ ] **A) WRAPPER CLASS — MultiRAGSync holds 3 RAGSync instances** — *Because:* Minimal changes to RAGSync. MultiRAGSync creates 3 instances, delegates query to the right one based on channel param, saves/loads all 3. Low risk, preserves existing RAGSync contract.
- [ ] **B) REWRITE RAGSync AS CHANNEL-AWARE** — *Because:* A single class that manages multiple FAISS indexes internally. Better API: `rag.query("text", channel="workspace")` or `rag.query_all("text", weights={...})`. More cohesive but changes existing interface.
- [ ] **C) SEPARATE RAGSync INSTANCES, NO WRAPPER** — *Because:* The caller creates 3 RAGSync instances with different `data_dir` paths. `knowledge_router.py` imports them as needed. Simplest code — no new class. But caller must manage lifecycle of all 3 instances.

*Sceptic's argument:* Option B. The triple architecture plan says "Adapt RAGSync → multi-channel mode (channel param in query)." This means a channel-aware RAGSync. A wrapper class adds indirection without simplifying the API. RAGSync is only 84 lines — rewriting it is cheap.

*Builder's argument:* Option A. RAGSync is PROVEN — it works, it's tested (255 lines of tests), it handles save/load with atexit hooks. Wrapping it preserves all existing behavior. Rewriting it introduces regression risk for no API benefit — the wrapper's `query(text, channel="workspace")` is the same API surface.

##### Q2: Concurrent write safety — what happens when 2 subagents write to different indexes simultaneously?
- [ ] **A) SEQUENTIAL — subagents take turns** — *Because:* Subagent A writes to workspace_knowledge, then subagent B writes to knowledge_artificial. Never simultaneous. Simple, safe. But slower.
- [ ] **B) CONCURRENT WITH LOCKS — per-channel file locks** — *Because:* Parallel execution is the whole point of M0.A+M0.B. Each channel has its own `index.faiss` and `chunks_cache.json`. As long as two subagents don't write to the SAME channel, they can write in parallel. Lock files per channel ensure safety.
- [ ] **C) SEQUENTIAL WITHIN CHANNEL, PARALLEL BETWEEN CHANNELS** — *Because:* The pragmatic middle. If subagent A writes to workspace while subagent B writes to knowledge_artificial, they're parallel. If both need to write to workspace (unlikely in M0-M4), they serialize.

##### Q3: How are FAISS instances cached across queries?
- [ ] **A) LAZY LOAD — load on first query, keep in memory until session ends** — *Because:* The router design loads one index per query. Caching avoids reloading for subsequent queries to the same domain. Memory stays bounded to the largest index (job_finder ~68 MB).
- [ ] **B) LOAD-ON-DEMAND — load and unload per query** — *Because:* Minimal memory footprint. But loading a 68 MB FAISS file takes ~200ms. Overhead on every query.
- [ ] **C) PRE-LOAD ALL AT STARTUP** — *Because:* Zero query latency from index loading. But ties up ~80 MB (3 indexes × ~2-68 MB) for the entire session. Only rag_docs may be large.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option A (wrapper class) + Option A (sequential writes) + Option A (lazy load) | Minimum change to proven RAGSync; sequential is safe; lazy load is memory-efficient | MultiRAGSync(workspace_dir, knowledge_dir, rag_docs_dir) → 3 instances, delegates query |
| Smart Default | Option A (wrapper) + Option C (inter-channel parallel) + Option A (lazy) | Wrapper preserves existing tests; parallel between channels (sequential within) covers 99% of execution | Need per-channel lock files in `data/{channel}/.write_lock` |
| Robust | Option B (rewrite as channel-aware) + Option B (file locks) + Option A (lazy) | Clean API surface; proven concurrent safety; memory-bounded caching | 84 lines of RAGSync rewritten to ~150 lines; new test suite |
| Max Perf | Option B (channel-aware RAGSync) + Option B (locks) + Option C (pre-load all) | Zero query latency after startup; maximum concurrent throughput | ~80 MB RAM baseline for index storage; pre-load takes ~500ms |

#### 3. Decision Tree
```
[Start: Multi-channel RAG architecture]
│
├─ Q1: Wrapper vs rewrite vs separate instances?
│  ├─ WRAPPER: MultiRAGSync(RAGSync, RAGSync, RAGSync) — low risk, preserves tests
│  ├─ REWRITE: channel-aware RAGSync — cleaner API, but changes established interface
│  │  └─ Impact: memory_engine.py uses rag (single instance); session_manager.py uses rag
│  └─ SEPARATE: caller creates 3 instances — no new class, but lifecycle management
│
├─ Q2: Concurrent writes?
│  ├─ SEQUENTIAL: One subagent writes at a time — simple, safe, slow
│  ├─ PARALLEL (file locks): Fast, safe (different channels = different files)
│  └─ PARALLEL (within channel): Never needed in M0-M4; add lock files proactively
│
├─ Q3: Instance caching?
│  ├─ LAZY LOAD: Load on first query, keep in RAM — best balance
│  ├─ LOAD-ON-DEMAND: Extra ~200ms per query — not worth it
│  └─ PRE-LOAD ALL: ~80 MB always — acceptable if RAM is abundant
│
└─ Decision: Option A (wrapper) + Option C (inter-channel parallel, sequential within) +
    Option A (lazy load). MVP profile.
```

---

### Gap 8: Ingestion Architecture — PD-4
*Upstream Dependencies:* index_everything.py (full crawl rebuild model, 422s for 46k chunks). Existing single FAISS.  
*Downstream Dependencies:* The `--include-jobs` flag semantics. Per-channel rebuild autonomy. Chunk dedup strategy.

#### 1. Decision Path
##### Q1: Full rebuild vs incremental append vs hybrid?
- [ ] **A) FULL REBUILD (current)** — *Because:* Proven approach (422s for 46k). Always consistent — no ID management, no stale embeddings. Acceptable duration for post-session task (7 min per full rebuild, ~13s per channel).
- [ ] **B) INCREMENTAL APPEND** — *Because:* Add-only for daily changes (10-50 new chunks per session). Near-instant (~50ms per append). Full rebuild only when retraining embedding model. But: ID management (FAISS sequential IDs shift), no deletion support, dedup must happen at add time.
- [ ] **C) HYBRID: incremental daily + full rebuild weekly** — *Because:* Best of both. Daily operations are fast (<1s). Weekly maintenance ensures consistency. Chunk IDs drift slowly but are corrected weekly.

*Sceptic's argument:* Option B is risky. FAISS `IndexFlatL2` uses integer IDs that map to positions in the index array. If we add 10 chunks today and 5 chunks tomorrow, the IDs are 0-9 and 10-14. But the chunks_cache.json indices must stay in sync. Any desync between metadata and FAISS is silently wrong — the query returns wrong content. Full rebuild eliminates this risk entirely.

*Builder's argument:* Option A. 422s for ALL chunks is at most ~2 min per channel. Post-session rebuild is non-blocking — the user isn't waiting. Embedding 10-50 new chunks takes ~2 seconds. The "slow" argument assumes someone is waiting. They're not. Full rebuild is simpler.

##### Q2: What's the `--include-jobs` default behavior in the multi-channel pipeline?
- [ ] **A) DEFAULT: exclude jobs. FLAG: include jobs** — *Because:* Engineering queries shouldn't search jobs. The router handles explicit job queries. The default index is 1,441 chunks instead of 46,000. Same semantics as the architecture plan.
- [ ] **B) ALWAYS exclude jobs** — *Because:* Knowledge_artificial is a separate channel. Jobs are never in the default search path. Remove the flag entirely. If users want jobs, they query the router with a job keyword.
- [ ] **C) DEFAULT: include jobs. CHANNEL: query controls routing** — *Because:* The router already handles domain selection. Having a build-time flag AND a query-time router is redundant. Build everything, let the router decide what to search.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option A (full rebuild) + Option A (exclude jobs by default) | Simplest, proven, unambiguous. Post-session rebuild is non-blocking. | index_everything.py rewrite: per-channel source routing |
| Smart Default | Option C (hybrid) + Option A (exclude jobs) | Daily appends are fast; weekly full rebuild corrects any drift | Needs incremental FAISS ID management (track next_id per channel) |
| Robust | Option C (hybrid) + Option C (always include, router decides) | Maximum flexibility; router controls access | Chunk all sources into appropriate channels; router filters by domain |
| Max Perf | Option B (incremental only, no full rebuild) + Option A (exclude jobs) | Fastest daily operations; weekly rebuild eliminated | Requires validation that incremental appends never desync; add consistency check on query |

#### 3. Decision Tree
```
[Start: Ingestion architecture — PD-4]
│
├─ Q1: Full rebuild vs incremental vs hybrid?
│  ├─ FULL REBUILD (422s all / ~13s per channel): Simple, consistent
│  │  └─ Cost: 422s max per full re-index (non-blocking, post-session)
│  ├─ INCREMENTAL (~50ms per add): Fast daily ops, risk of FAISS/metadata desync
│  │  └─ Risk: Silent wrong-answer bug if metadata drifts from index
│  └─ HYBRID (daily incremental + weekly full): Best of both, more complex
│
├─ Q2: --include-jobs flag?
│  ├─ DEFAULT exclude: Router handles job queries explicitly
│  ├─ ALWAYS exclude: Remove flag, channel separation handles everything
│  └─ ALWAYS include w/ router: Redundant with channel routing
│
└─ Decision: FULL REBUILD per channel (MVP).
    --include-jobs flag kept for explicit job_finder rebuild.
    Hybrid model deferred until data volume exceeds 100k chunks or rebuild exceeds 10 min.
```

---

## Tier 4: Agent Behavior — Governance & Coordination

### Gap 4: Governance Enforcement Automation
*Upstream Dependencies:* Brain protection rules (triple plan §4). AGENTS.md rules. `data/` security scanning.  
*Downstream Dependencies:* All subagents. All scripts. test infrastructure.

#### 1. Decision Path
##### Q1: What is the minimum automated governance enforcement?
- [ ] **A) PRE-COMMIT HOOK — git hook blocks commits touching ge_memory.db** — *Because:* Catches 90% of violations — subagents can't accidentally commit code that reads/writes the brain. Simple, git-native. But only works for git-tracked files — ge_memory.db is gitignored.
- [ ] **B) RUNTIME GUARD — script that checks no process has ge_memory.db open for write** — *Because:* Catches live violations during development. Runs as a pre-scan before any subagent starts. `python tools/check_brain_safety.py`.
- [ ] **C) BOTH A + B + CODE REVIEW PROMPT** — *Because:* Defense in depth. Pre-commit catches code patterns, runtime guard catches live access, code-reviewer agent checks compliance in review.

*Sceptic's argument:* Option C. The plan says "any subagent that violates this rule is incorrect." But the only enforcement is documentation. A $0.002 LLM call in the code-reviewer agent to check "does this code touch ge_memory.db?" would catch violations before they reach production. Pre-commit hooks and runtime guards are cheap to implement.

*Builder's argument:* Option B only. ge_memory.db is gitignored — pre-commit hooks can't scan files not in the repo. CODE_REVIEW_DIRECTORYs are not git-tracked either. A runtime guard that checks `lsof | grep ge_memory.db` or `fuser ge_memory.db` before any write operation is the only thing that actually protects the live file. But this adds startup latency and complexity — we're checking a file that NO script should ever touch. If no script touches it, the guard never fires. Is it checking nothing?

##### Q2: What does the runtime guard do when it detects a violation?
- [ ] **A) ABORT — immediately terminate the violating process** — *Because:* Brain protection is absolute. No second chances. `os._exit(1)` in the guard.
- [ ] **B) WARN + LOG — record the violation, alert the user** — *Because:* A system that kills processes is brittle. What if the guard has a false positive? Log the violation with stack trace, send alert, let user decide.
- [ ] **C) SANDBOX — redirect the write attempt to a temp file** — *Because:* The subagent thinks it wrote to ge_memory.db but actually wrote to `/tmp/ge_memory_redirect.db`. GE's brain is protected, subagent doesn't crash (it doesn't know it failed). But this introduces a side channel — the subagent's downstream behavior depends on data that doesn't exist in the real brain.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | No automated enforcement — rely on AGENTS.md documentation | This is what the workspace has been doing. Validate that the copy in M0.1 doesn't modify ge_memory.db. | Zero implementation cost. Risk is proportional to subagent autonomy. |
| Smart Default | Option B (runtime guard — WARN + LOG) | Catches violations without breaking workflows. Log creates evidence for post-mortem. | 30-line script: `try: conn = sqlite3.connect(brain_path, mode='ro'); except: warn` |
| Robust | Option B + Option A (code review prompt to check compliance) | Runtime catches live violations; code review catches code patterns. | Add to code-reviewer agent instructions: "Check: does any code path access ge_memory.db for write?" |
| Max Perf | Option C (sandbox redirect) + code review | Maximum protection with zero user disruption. Redirected writes can be replayed if intentional. | Complex; need FUSE-like filesystem interception |

#### 3. Decision Tree
```
[Start: Governance enforcement]
│
├─ Q1: Enforcement mechanism?
│  ├─ PRE-COMMIT: Only catches code, not runtime access — limited since .db is gitignored
│  ├─ RUNTIME GUARD: Checks live write access — catches actual violations
│  │  └─ Concerns: false positives, added latency, "checking nothing most of the time"
│  └─ CODE REVIEW: LLM checks code for ge_memory.db references — free with existing review agent
│
├─ Q2: Violation response?
│  ├─ ABORT: Absolute protection, but kills valid processes on false positive
│  ├─ WARN + LOG: Safe, auditable, non-destructive
│  └─ SANDBOX: Maximum UX, but complex — redirect to temp with no user awareness
│
└─ Decision: CODE REVIEW (add line to code-reviewer checklist) + RUNTIME GUARD (WARN + LOG).
    Pre-commit and sandbox are over-engineering for current team size and risk profile.
    Guard script: `python tools/check_brain_safety.py` — runs at startup, checks no rogue writes.
```

---

### Gap 5: Subagent Parallel Execution Coordination
*Upstream Dependencies:* M0 milestone — Agent A (restore brain) and Agent B (backup system) run in parallel. Subagent independence assumption.  
*Downstream Dependencies:* M0.4 (governance rules) must precede M0.5 (backup_brain.py creation). M0.2 (integrity check) must precede M0.3 (first backup).

#### 1. Decision Path
##### Q1: Does M0.4 (governance rules) need to complete before M0.5 (backup_brain.py)?
- [ ] **A) YES — hard dependency** — *Because:* backup_brain.py must comply with brain protection rules. If it's written before the rules exist, it might not follow them. Specifically: backup_brain.py must NEVER write to the brain file directly (it copies it), must obey the "2-generation" rule, and must skip data/ in security scans. Writing it after rules are documented ensures compliance.
- [ ] **B) NO — soft dependency** — *Because:* backup_brain.py is a backup tool — its purpose IS brain protection. Any reasonable implementation will obey "don't modify the brain, make a copy." The backup tool doesn't need the rules to know this — it's in its specification.
- [ ] **C) DEPENDS ON IMPLEMENTATION QUALITY** — *Because:* If the subagent writing backup_brain.py is given the specification "copy ge_memory.db, never modify original, keep 3 backups," it will naturally comply. The rules are documentation, not source code. The question is whether the subagent prompt includes the specification.

*Builder's argument:* Option C. The subagent prompt for Agent B should include "Brain protection rules: ge_memory.db is NEVER modified — only copied. Create backup_brain.py that copies the file." With this in the prompt, Agent B doesn't need Agent A to finish. The rules ARE the prompt, not the AGENTS.md file.

*Sceptic's argument:* Option A. The plan says Agent A and Agent B run in parallel with "no code dependency." But the governance rules ARE a dependency — Agent B's code must comply with them. If Agent A hasn't written them yet, how does Agent B know them? The answer is "the subagent prompt specifies them" — which means the prompt IS the shared dependency. This is fine as long as the prompt is correct. But if the prompt changes (Agent A discovers an exception to the rule), Agent B's code is out of sync.

##### Q2: What is the minimum status protocol for parallel subagents?
- [ ] **A) NO PROTOCOL — orchestrator handles sequencing** — *Because:* The main session creates Agent A, then creates Agent B. It knows when each completes. No inter-subagent communication needed. The main session is the coordinator.
- [ ] **B) FILE FLAGS — each subagent writes `{step}_done.flag`** — *Because:* If a subagent needs to wait for another (e.g., backup_brain.py waits for brain restore), it polls for the flag file. Simple, portable, no infrastructure.
- [ ] **C) STATUS DB ENTRY — write to a status table** — *Because:* Queryable, ordered, timestamped. But needs metadata DB to exist first (circular dependency for M0).

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option C (depend on prompt quality) + Option A (no inter-agent protocol) | The main session orchestrates everything. Subagent prompts include all rules. No inter-agent coordination needed for M0. | Subagent prompts must be comprehensive: include brain protection rules in BOTH Agent A and Agent B prompts |
| Smart Default | Option C + Option B (file flags) | File flags are zero-infrastructure. If a future milestone needs cross-agent waiting, the pattern exists. | Create `ponytail/tools/wait_for_flag.py` — poll helper |
| Robust | Option A (hard dependency via sequenced subagents) + Option B | Running in parallel is optimization, not requirement. If dependency exists, sequence them. Agent A first, Agent B second. Adds 2 min to M0 but eliminates coordination risk. | M0 restructured: A→B sequential. 12 min instead of 10 min. |
| Max Perf | Full status DB + inter-agent event bus | Maximum throughput for complex multi-agent workflows | Over-engineering for M0's 5-step parallelism. Revisit if parallel agents exceed 2. |

#### 3. Decision Tree
```
[Start: Subagent parallel coordination]
│
├─ Q1: Does M0.4 governance precede M0.5 backup_brain?
│  ├─ HARD DEPENDENCY: Sequence A→B — safe but wastes parallelism opportunity
│  ├─ SOFT DEPENDENCY (prompt quality): Both prompts include rules — parallel works
│  └─ DEPENDS ON PROMPT: If prompt includes specification, no code dependency exists
│
├─ Q2: Inter-agent status protocol?
│  ├─ NO PROTOCOL: Orchestrator manages sequencing and waits
│  ├─ FILE FLAGS: Subagents signal completion independently
│  └─ STATUS DB: Needs metadata DB — circular for M0
│
└─ Decision: Sequence M0.4 before M0.5 (don't risk parallel with undocumented governance).
    No inter-agent protocol needed for M0 — orchestrator handles it.
    File flag pattern reserved for future milestones with true parallel dependency.
```

---

## Tier 5: Scraping/Automation — Feeding & Sync

### Gap 7: Opencode Cloud Sync Reliability — PD-2
*Upstream Dependencies:* opencode cloud platform (external). Session transcript format. knowledge_artificial channel target.  
*Downstream Dependencies:* M2.4 (wire sync hook). Feeding pipeline design. Error handling patterns for all external integrations.

#### 1. Decision Path
##### Q1: Push (session-end) vs Poll (periodic) vs Both?
- [ ] **A) PUSH ONLY (session-end hook)** — *Because:* Cleanest architecture. Session ends → transcript → push to knowledge_artificial. No polling overhead, no wasted cycles. But misses transcripts if session crash occurs (no hook fires).
- [ ] **B) POLL ONLY (periodic every N hours)** — *Because:* Crash-proof. Every N hours, check for new transcripts. Missed sessions are caught on next poll. But wastes polling cycles when no new data exists, and adds latency (new data available only on poll interval).
- [ ] **C) HYBRID: push primary + poll fallback** — *Because:* Push handles normal operation (instant). Poll is recovery mechanism (every 6 hours). If push fails (network, crash), poll catches it within the interval.

*Sceptic's argument:* Option C. The master plan already identifies this. Push is instant for normal use. Poll is safety net for crash recovery. Without polling, a crashed session loses all its data permanently. The poll interval must be short enough to matter (< 1 hour for active session days) but long enough to not be wasteful.

*Builder's argument:* Option A with a recovery mechanism. Instead of polling, use a startup check: "did the last session crash? Check for unsaved transcripts." This is simpler than a polling daemon and covers the crash scenario. A polling daemon means another background process to manage.

##### Q2: What happens when push fails?
- [ ] **A) RETRY 3 TIMES with exponential backoff (1s, 4s, 16s)** — *Because:* Most failures are transient (network blip, opencode cloud temporary unavailable). Exponential backoff is standard for API retries. Don't block session end for more than ~21 seconds.
- [ ] **B) QUEUE AND RETRY on next session start** — *Because:* Don't block session end at all. Queue the transcript locally, push it on next session startup. If queue grows stale (>48 hours), surface to user.
- [ ] **C) CRITICAL FAILURE — alert user** — *Because:* If opencode cloud sync is essential for brain continuity, a failed sync means data loss. Alert the user immediately. Don't silently queue.

##### Q3: How does the transcript content fit into the channel model?
- [ ] **A) ALL TRANSCRIPTS → knowledge_artificial** — *Because:* They're AI-fed (opencode is an AI agent feeding GE). The `feeding_source` column handles tracking. Simple routing rule: "external agent output → knowledge_artificial."
- [ ] **B) TRANSCRIPT DOMAIN DEPENDENT — engineering sessions → workspace_knowledge, sync sessions → knowledge_artificial** — *Because:* Not all opencode sessions are feeding GE. Engineering sessions (working on GE code) are workspace knowledge. Only explicit "feeding GE" sessions go to knowledge_artificial. But domain classification at sync time is expensive and error-prone.
- [ ] **C) ALL → knowledge_artificial with domain tags in metadata** — *Because:* The channel separation is cleanest at routing time. Store everything in knowledge_artificial with metadata tags (`session_type: engineering | feeding | sync`). The query router reads these tags and adjusts query weights accordingly.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option A (push only) + Option A (retry 3x) + Option A (all → knowledge_artificial) | Simplest implementation. Push is instant for normal use. Retry covers transient failures. One routing rule. | Session-end hook in opencode config; post-session script |
| Smart Default | Option C (hybrid push+poll) + Option A (retry 3x) + Option C (all → knowledge_artificial with tags) | Push for speed, poll every 6h for recovery. Domain tags enable future routing refinement. | Poll script as cron or scheduled task; ~50 lines of Python |
| Robust | Option C + Option B (queue+retry on next session) + Option C | Queue prevents blocking session end; next-session retry eliminates scheduled poll; domain tags are future-proof. | Local queue (JSON file or SQLite); max queue age = 48 hours before user alert |
| Max Perf | All of the above + priority queue (new transcripts processed before old ones) | Transcripts sorted by creation time; newest first; old transcripts archived after 7 days | Priority queue in SQLite; cleanup cron |

#### 3. Decision Tree
```
[Start: Opencode cloud sync — PD-2]
│
├─ Q1: Push vs Poll vs Hybrid?
│  ├─ PUSH: Instant, crash-vulnerable
│  ├─ POLL: Crash-proof, delayed, wasteful
│  └─ HYBRID: Push primary + poll fallback — instant + crash recovery
│
├─ Q2: Push failure handling?
│  ├─ RETRY 3x (1s/4s/16s): Catches transient failures, ~21s max delay
│  ├─ QUEUE + RETRY next session: No delay, no data loss
│  └─ ALERT USER: No data loss risk but annoying false alarms
│
├─ Q3: Transcript → which channel?
│  ├─ ALL → knowledge_artificial: Simple rule, but mixes engineering + feeding
│  ├─ DOMAIN-DEPENDENT: Correct routing but expensive classification
│  └─ ALL → knowledge_artificial + domain tags: Simple + future-proof
│
└─ Decision: HYBRID (push + poll every 6h) + RETRY 3x + ALL transcripts → knowledge_artificial
    with domain tags. Poll interval stored in config for tuning.
```

---

### Gap 10: RAG Document Format Phase Gates — PD-3
*Upstream Dependencies:* DocLoader (chunking pipeline). pypdf (installed). VisionLoader (vision_provider.py). STT pipeline (not built yet).  
*Downstream Dependencies:* M3 (RAG docs channel). User document workflow. Phase N+1 stability gate criteria.

#### 1. Decision Path
##### Q1: What defines "phase N stability gate passes"?
- [ ] **A) ≥ 80% test coverage + no regressions** — *Because:* The plan says this. Quantitative, automated, objective. If the test suite covers the format, coverage measures quality.
- [ ] **B) Manual validation: 10 representative documents per format, ≥ 9/10 CORRECT** — *Because:* Test coverage is a proxy for quality. The real measure is: does RAG retrieval work for this format? Create a mini-recall test for each format.
- [ ] **C) BOTH A + B** — *Because:* Test coverage ensures code quality. Format-specific recall test ensures retrieval quality. One without the other is incomplete.

##### Q2: What is the stability gate for phase N+1 to start?
- [ ] **A) Phase N runs in production for 2 weeks with no incidents** — *Because:* Real-world validation is better than synthetic tests. Time-based stability proves edge cases have been encountered and handled.
- [ ] **B) Phase N passes 5 consecutive recall test runs with CORRECT > 80%** — *Because:* Test-based rather than time-based. A format is "stable" when it consistently retrieves correct content. 5 consecutive passes proves consistency.
- [ ] **C) Phase N passes all unit + integration tests + code review completed** — *Because:* Code quality gates. Faster than time-based gates. Suitable for MVP when "good enough" is acceptable.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option A (coverage ≥ 80%) + Option C (code review completion) | Fastest path to phase N+1. Coverage + code review ensures no obvious bugs. | Phase N+1 may start within same session as Phase N |
| Smart Default | Option C (both A+B) + Option B (5 consecutive passes) | Test quality + test repeatability. 5 runs take ~2 hours. | Format-specific recall test suite: 10 questions per format, measured over consecutive runs |
| Robust | Option C + wait for real-world feedback | Production validation catches edge cases synthetic tests miss. 2-week minimum. | Requires logging format-specific errors and routing failures |
| Max Perf | All gates: coverage ≥ 95%, 10 consecutive passes, 2-week production soak, code review, security review | Bulletproof format support. Appropriate for security-sensitive documents (medical, legal). | Multi-week timeline per format phase |

#### 3. Decision Tree
```
[Start: RAG doc format phases — PD-3]
│
├─ Phase 1: PDF + txt + md ← NOW (pypdf works)
│
├─ Phase 2: Images (OCR) — VisionLoader exists
│  └─ STABILITY GATE: Phase 1 stable? (coverage ≥ 80% + 5 consecutive recall passes)
│     ├─ YES → Proceed to Phase 2
│     └─ NO → Fix Phase 1 regressions first
│
├─ Phase 3: Audio (STT) — needs whisper or similar
│  └─ GATE: Phase 2 stable + STT pipeline built and tested
│
├─ Phase 4: Video (keyframes + STT) — most complex
│  └─ GATE: Phase 3 stable + keyframe extraction pipeline
│
└─ Decision: MVP gate (coverage ≥ 80% + code review) for Phase 1→2.
    Smart default gate (coverage + 5 consecutive passes) for Phase 2→3 and 3→4.
    Production soak (2 weeks) is aspirational for early phases.
```

---

### Gap 12: `index_session_transcript.py` Overlap Resolution
*Upstream Dependencies:* sandbox/index_session_transcript.py (exists but not in triple plan). index_everything.py (sandbox, 293 lines). Feeding pipeline scope.  
*Downstream Dependencies:* M2 (knowledge_artificial feeding). M3 (rag_docs). Channel routing decisions.

#### 1. Decision Path
##### Q1: Does index_session_transcript.py merge into index_everything.py or remain separate?
- [ ] **A) MERGE into multi-channel index_everything.py** — *Because:* One feeding script to rule them all. Session transcripts are just another source type in the feeding pipeline. The multi-channel rewrite of index_everything.py should absorb this into its source routing.
- [ ] **B) KEEP SEPARATE — it handles the opencode cloud sync path** — *Because:* index_session_transcript.py is for the sync path (opencode cloud → local). index_everything.py is for the crawl path (workspace files → local). Different triggers (session-end event vs manual run), different data sources. Keep the separation.
- [ ] **C) DEPRECATE — its function is superseded by M2.4 (opencode sync hook)** — *Because:* The sync hook replaces script-based transcript ingestion. When M2.4 is implemented, index_session_transcript.py is obsolete.

#### 2. Decision Path
##### Q2: What happens to the sandbox/ directory after ponytail/ is operational?
- [ ] **A) KEEP AS-IS — reference implementation** — *Because:* The sandbox contains working prototypes (index_everything, test_recall). If ponytail has a bug, sandbox is the fallback. Clean but redundant.
- [ ] **B) DELETE after M4 verification passes** — *Because:* Once triple architecture is verified and ≥ 80% coverage achieved, sandbox is tech debt. It references old single-index paths, old script APIs, old data locations. Keeping it confuses new developers.
- [ ] **C) ARCHIVE to `docs/archive/sandbox/` — *Because:* Preserve the evolution history without polluting the active codebase. Move sandbox scripts to a non-executable archive directory.

#### 3. Decision Tree
```
[Start: Script overlap resolution]
│
├─ Q1: index_session_transcript merger?
│  ├─ MERGE into index_everything: One pipeline for all ingestion
│  ├─ KEEP SEPARATE: Different trigger (event vs manual) justifies different scripts
│  └─ DEPRECATE: M2.4 sync hook replaces it entirely
│
├─ Q2: sandbox/ directory future?
│  ├─ KEEP: Reference implementation — useful fallback
│  ├─ DELETE: Tech debt after M4 — cleanup
│  └─ ARCHIVE: Preserve history without active code pollution
│
└─ Decision: MERGE index_session_transcript into multi-channel index_everything.
    sandbox/ ARCHIVED to docs/archive/sandbox/ after M4 verification.
    The archive preserves the 422s encoding benchmark and original recall test results as references.
```

---

## Tier 6: Infra/DevOps — Deployment & Monitoring

### Gap 11: Concurrent Write Safety & Metadata Connection Management
*Upstream Dependencies:* SQLite WAL mode. FAISS file-based storage. Parallel subagent execution (M0.A and M0.B).  
*Downstream Dependencies:* metadata_db.py connection pool pattern. FAISS write serialization. Rollback recovery.

#### 1. Decision Path
##### Q1: How does metadata_db.py manage SQLite connections?
- [ ] **A) SHARED SINGLE CONNECTION with thread-safe lock** — *Because:* SQLite in WAL mode supports multiple readers, one writer. A single connection with `threading.Lock` on writes is safe. Simple pattern (MemoryEngine already does this).
- [ ] **B) CONNECTION POOL — one connection per thread** — *Because:* If multiple subagents write to different tables simultaneously, pooled connections prevent "database is locked" errors. Each connection manages its own transaction. But: connections can deadlock if they wait for each other's locks.
- [ ] **C) NO SHARED CONNECTION — each subagent opens its own connection** — *Because:* SQLite allows multiple connections. Each subagent opens `metadata.db`, writes its channel's tables, commits, closes. No shared state. But: if two subagents write to the same channel's table simultaneously, one gets "database is locked."

##### Q2: What happens when two FAISS writes collide?
- [ ] **WRITE HEAVY — Open to large batch writes**

(WRITE HEAVY scenario: index_everything.py rebuilds FAISS, takes ~15-422s per channel. During this time, another subagent cannot read from that channel because FAISS is being rewritten.)
- [ ] **A) ATOMIC RENAME PATTERN** — *Because:* Write to `index.faiss.tmp`, then `os.rename('index.faiss.tmp', 'index.faiss')`. The rename is atomic on all OS (including Windows). Readers see either the old file or the new file, never a partial write. Standard pattern.
- [ ] **B) FILE LOCK** — *Because:* `portalocker` or lockfile per channel. Writer acquires lock, writes to FAISS, releases lock. Reader acquires shared lock, reads, releases. More granular than atomic rename but adds lock management.
- [ ] **C) SEQUENTIAL WRITE — never write two FAISS files simultaneously** — *Because:* Orchestrator schedules writes. Only one write operation at a time. Simple, no locking, no atomic rename needed. Write operations are fast enough (~13s per channel) that serialization is acceptable.

#### 2. Technical Profiles
| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| MVP | Option A (shared connection + thread lock) + Option C (sequential FAISS writes) | Proven pattern (MemoryEngine already uses this). Sequential writes eliminate collision risk. | Lock granularity: one global write lock for metadata.db. FAISS writes scheduled by orchestrator. |
| Smart Default | Option A + Option A (atomic rename for FAISS) | Single connection is simple; atomic rename ensures readers never see partial writes. | `temp_path = index_path + '.tmp'` pattern throughout |
| Robust | Option C (per-subagent connections) + Option A (atomic rename) | Subagents don't share state; FAISS writes are always atomic. Risk of "database is locked" between subagents. | Connection retry wrapper: 3 attempts with 100ms backoff |
| Max Perf | Connection pool + atomic rename + read replicas | Maximum throughput for high-write-volume environments | Over-engineering for 3-channel writes at < 1 operation per session |

#### 3. Decision Tree
```
[Start: Concurrent write safety]
│
├─ Q1: SQLite connection strategy?
│  ├─ SHARED SINGLE: Simple, proven, thread-safe with lock
│  ├─ POOLED: Multiple writers, risk of "database is locked"
│  └─ PER-SUBAGENT: No shared state, but lock contention on channel tables
│
├─ Q2: FAISS write collision?
│  ├─ ATOMIC RENAME: Readers never see partial writes — standard in file-based DBs
│  ├─ FILE LOCK: More granular, more complex
│  └─ SEQUENTIAL WRITE: Orchestrator schedules — simple, safe for current volume
│
└─ Decision: SHARED SINGLE SQLite connection + ATOMIC RENAME for FAISS writes.
    Sequential writes are the operational default; atomic rename is the safety net.
```

---

## Summary: Unresolved Tensions (GRAI Attention Required)

| Tension | Builder Position | Sceptic Position | Recommended Resolution |
|---------|-----------------|------------------|----------------------|
| Metadata schema complexity | Single `chunks` table with JSON is sufficient | Per-channel tables enable channel-specific evolution | Option C — hybrid (shared + per-channel). Code it once, avoid the debate. |
| Governance enforcement scope | Code review checklist is enough | Runtime guard + code review | Code review + runtime guard (WARN + LOG). Pre-commit is wasted on gitignored files. |
| Ingestion architecture | Full rebuild (422s/post-session) is fine | Incremental is faster for daily use | Full rebuild for MVP. Hybrid deferred (condition: >100k chunks or >10 min rebuild). |
| sandbox/ archive vs delete | Delete — tech debt confuses | Archive — preserves history | Archive to `docs/archive/sandbox/` after M4. |
| Subagent parallel vs sequential | Sequential is simpler, costs 2 minutes | Parallel is the plan's design sell | Run M0.4 (gov) before M0.5 (backup) — sequencing within the parallel agents. |

## Files Referenced in This Analysis

| File | MD5 | Status in Workspace |
|------|-----|-------------------|
| `GE-memory-triple-architecture.md` (332 lines) | Read | DRAFT — this analysis feeds into it |
| `GE-knowledge-architecture-plan.md` (924 lines) | Read | PROPOSED — schema conflicts with master plan |
| `GE-memory-master-plan.md` (111 lines) | Read | EXECUTED — sandbox scripts exist per this plan |
| `ponytail/ge_core/rag_sync.py` (84 lines) | Read | EXISTING — needs wrapper or rewrite |
| `ponytail/ge_core/memory_engine.py` (181 lines) | Read | EXISTING — connection pattern to replicate in metadata_db.py |
| `ponytail/tests/test_rag_sync.py` (255 lines) | Read | EXISTING — coverage currently: mocked, 80%+ for RAGSync |
| `sandbox/index_everything.py` (293 lines) | Read | EXISTING — target for multi-channel rewrite |
| `sandbox/test_recall_v2.py` (337 lines) | Read | EXISTING — no test coverage (is itself a test script) |
| `ponytail/ge_utils/doc_loader.py` (113 lines) | Read | EXISTING — chunking parameters per format |
| `ponytail/tests/conftest.py` (121 lines) | Read | EXISTING — in-memory SQLite fixture pattern to reuse |
