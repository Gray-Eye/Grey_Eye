# MDA Run Plan: GE_light RAG System

- **Target:** GE_light knowledge_router.py, rag_sync.py, session_manager.py, memory_engine.py, llm_engine.py, metadata_db.py, config.py, tools/rag.py
- **Agent:** mda-analyst (opencode subagent -- registered in ~/.opencode/opencode.json)
- **Mode:** Dual-agent adversarial loop (Builder + Sceptic), max 5 iterations
- **Output file:** `docs/MDA-rag-gap-analysis.md` (written by agent)
- **Previous MDA:** `docs/plans/historical/GE-mda-analysis.md` (covered triple architecture migration; this run covers the current RAG system AS-IS)
- **Prepared by:** This plan document
- **Date:** 2026-07-03

---

## 1. Input Materials

Feed ALL of the following into the MDA agent prompt. The agent has read+write access to the repo so it can read files itself, but include the critical context upfront to focus its analysis.

### 1.1 Mandatory Files (attach full content in prompt preamble)

| # | File | Lines | Why Critical |
|---|------|-------|-------------|
| 1 | `ge_core/rag_sync.py` | 84 | Core RAG: FAISS (384-dim L2), SentenceTransformer, JSON metadata cache, save_threshold=50, atexit flush |
| 2 | `ge_core/knowledge_router.py` | 154 | Multi-domain router (3 channels), keyword scoring, lazy-load RAGSync, LLM classification prompt defined but never used |
| 3 | `ge_core/session_manager.py` | 162 | Context builder: calls RAGSync.query(k=5) + KnowledgeRouter.query(k=3), wraps in XML tags |
| 4 | `ge_core/memory_engine.py` | 394 | SQLite memory: telemetry, sessions, hardware profiles; semantic_recall() queries both rag and router |
| 5 | `ge_core/metadata_db.py` | 120 | Per-channel chunk storage (3 tables), SHA256 dedup, speaker/channel/session tables |
| 6 | `ge_core/llm_engine.py` | 49 | Ollama wrapper: context_window=16384, thinking model support, no timeout/retry on chat() |
| 7 | `ge_core/config.py` | 57 | Environment config: GE_ENABLE_RAG toggle (NOT checked at runtime), model, context_window |
| 8 | `tools/rag.py` | 256 | CLI tools: build, quality bench, compare, diagnostic -- references RAGManager (stale import?) |
| 9 | `main.py` | 46 | Entry point: backup_brain -> PIN auth -> model select -> SessionManager.run() |
| 10 | `tests/test_rag_sync.py` | 255 | Existing RAGSync test coverage (mocked FAISS) -- NO test for knowledge_router |

### 1.2 Contextual Documents (for reference, agent can read)

| File | Purpose |
|------|---------|
| `Active/docs/plans/historical/GE-mda-analysis.md` (665 lines) | Previous MDA -- triple architecture migration. Shows the MDA output format, 4-profile pattern, Builder+Sceptic style. Agent should NOT re-analyze migration topics. |
| `ge_core/personality.py` | System prompt construction -- affects how RAG context is framed |
| `ge_utils/doc_loader.py` | Document chunking pipeline -- relevant for RAG document ingestion quality |
| `ge_utils/stream_handler.py` | Stream response handler -- relevant for streaming RAG-augmented answers |

### 1.3 Prompt Additions to Include

Include the following explicit instructions in the MDA agent prompt preamble:

```
=== MDA SESSION: GE_light RAG System ===

SCOPE: Analyze the CURRENT RAG pipeline in GE_light as it exists in the codebase.
The RAG system has these components:
1. rag_sync.py -- FAISS L2 index (384-dim), SentenceTransformer embeddings, JSON metadata cache
2. knowledge_router.py -- Keyword-based query router to 3 domains
3. session_manager.py._build_context() -- Context assembler that queries RAG + router
4. memory_engine.py -- SQLite memory with semantic_recall() and sync_to_access_layer()
5. metadata_db.py -- Per-channel chunk tables with SHA256 dedup
6. llm_engine.py -- Ollama wrapper with 16k context window
7. tools/rag.py -- CLI tools for ingestion, benchmarking, diagnostics

CONTEXT: The system runs locally with Ollama. Embedding model is all-MiniLM-L6-v2 (384-dim).
The previous MDA covered the TRIPLE ARCHITECTURE MIGRATION.
This session covers the AS-IS RAG system.

KNOWN ISSUES TO CONSIDER (not exhaustive -- use as starting points):
- GE_ENABLE_RAG config env var exists but is NEVER checked at runtime
- knowledge_router has LLM classification prompt defined but never invoked (keyword-only)
- save_threshold=50 means up to 49 chunks can be lost on crash
- No timeout on Ollama chat() -- can hang forever
- Dual RAG path: memory_engine.rag (RAGSync) + KnowledgeRouter (3x RAGSync) -- overlapping instances
- RAGSync.query() called with k=5 in session_manager vs k=3 in knowledge_router
- No chunk dedup or freshness check in query path
- metadata_db content_hash dedup exists but is never wired into chunking pipeline
- tools/rag.py references RAGManager (not RAGSync) -- potential stale import

OUTPUT FILE: Write the analysis to docs/MDA-rag-gap-analysis.md in the GE_light repo.
Use the standard MDA output template (decision trees, 4 profiles, Builder vs Sceptic debate).
```

---

## 2. MDA Domains to Focus

From the 45-domain matrix, select and adapt the following 8 domains as the primary focus.

### Tier 1: AI, LLM & Processing Mechanics

#### Domain 17 -- Knowledge Retrieval (RAG) [PRIMARY]
- **Why:** This is the core of the system. Everything else depends on it.
- **Sub-questions:**
  - FAISS IndexFlatL2 vs alternatives -- is L2 optimal for 384-dim embeddings?
  - k=3 vs k=5 inconsistency between router and session_manager
  - Chunking strategy: no overlap, no windowing, no summarization
  - Embedding model: all-MiniLM-L6-v2 (384-dim) -- best choice for technical QA?
  - Metadata cache (JSON) + FAISS coupling -- desync risk on crash

#### Domain 19 -- Fallback & Redundancy
- **Why:** RAG_AVAILABLE=False handled silently (returns empty []). No model fallback.
- **Sub-questions:**
  - What happens when Ollama is down? (sys.exit in _ensure_model_ready)
  - What happens when embedding model is missing? (model=None, is_ready()=False)
  - What happens when FAISS file is corrupted? (Exception caught, model=None)
  - Router: keyword scoring returns workspace_knowledge with 0.3 confidence as fallback -- correct?

#### Domain 15 -- Context Window Management
- **Why:** RAG results are appended as XML-tagged text. No size budgeting.
- **Sub-questions:**
  - How are RAG chunk sizes managed to avoid overflowing 16k context?
  - XML wrapping -- how sized? Truncation strategy?
  - HistoryManager.get_context() truncation
  - Multiple RAG calls = up to 8 chunks per query

#### Domain 16 -- Model Selection
- **Why:** Embedding model and LLM choices cascade through the entire system.
- **Sub-questions:**
  - all-MiniLM-L6-v2 (384-dim) vs newer models (MXBai, BGE, E5, Stella)
  - Local Ollama vs API-based (cost, latency, privacy)
  - Thinking vs non-thinking models -- different context usage

### Tier 2: Data, State & Integration

#### Domain 23 -- Database Architecture
- **Why:** Triple storage: SQLite (memory) + FAISS (vectors) + JSON (cache)
- **Sub-questions:**
  - SQLite WAL mode + FAISS file-based -- concurrent write safety
  - metadata_db.py schema: 3 chunk tables vs single unified table
  - ge_memory.db brain protection -- verification approach
  - sync_to_access_layer() reliability

#### Domain 10 -- Memory & State Persistence
- **Why:** Short-term RAG (atexit flush) vs long-term (disk). Crash recovery.
- **Sub-questions:**
  - atexit.register(_force_save) -- fires on SIGKILL/crash?
  - save_threshold=50 -- up to 49 unsaved chunks
  - Instance caching in KnowledgeRouter -- lazy load, never unload
  - Session lifecycle: crash without end_session

### Tier 3: Agent Behavior

#### Domain 22 -- Agent Coordination
- **Why:** Two RAG paths with overlapping responsibility
- **Sub-questions:**
  - memory_engine.rag (single RAGSync) + KnowledgeRouter (3x RAGSync) -- why two?
  - session_manager._build_context() calls both -- dedup? Priority?
  - semantic_recall() combines both -- conflict resolution?
  - sync_to_access_layer() writes to memory_engine.rag only -- KnowledgeRouter misses this

### Tier 4: Infrastructure, DevOps & Quality

#### Domain 43 -- Automated Testing Strategy
- **Why:** knowledge_router.py has ZERO test coverage.
- **Sub-questions:**
  - RAGSync tests are mocked-only -- no real FAISS integration tests
  - No end-to-end RAG pipeline tests
  - tools/rag.py benchmarks are manual, not CI
  - No regression test for router classification quality

---

## 3. Expected Output

The MDA agent MUST produce a file at `docs/MDA-rag-gap-analysis.md` in the GE_light repo.

### 3.1 Header

```markdown
# Must Decide Area (MDA) Analysis: GE_light RAG System

- **Total Iterations Completed:** [1-5]
- **Emergent Gaps Resolved During Loops:** [Summary]
- **Builder vs Sceptic Summary:** [Key disagreements]
```

### 3.2 Per-Gap Structure

Each gap MUST include:
1. **Gap Title** with upstream/downstream dependencies
2. **Decision Path** with Q1 (Yes/No) and Q2 (Multiple Choice), each with options and Builder vs Sceptic debate
3. **4 Implementation Profiles:**

| Profile | Recommendation | Why | Downstream |
|---------|--------------|-----|-----------|
| **MVP Level** | Bare minimum | Fits rapid validation | Technical debt |
| **Smart Default** | Balanced choice | Pragmatic sweet spot | Balanced constraints |
| **Robust Choice** | Enterprise-grade | Scaling/security/uptime | Higher overhead |
| **Max Performance** | Ultra-low latency | Performance-critical | Limits choices/increases cost |

4. **Decision Tree Visualization** -- ASCII tree

### 3.3 Minimum Gaps to Cover

| Expected Gap | Likely Tier | Code Evidence |
|-------------|-------------|---------------|
| Dual RAG Path: RAGSync vs KnowledgeRouter | Agent Coordination | memory_engine.py:354 semantic_recall(), session_manager.py:55-74 |
| FAISS + JSON metadata coupling / crash resilience | Knowledge Retrieval | rag_sync.py:66-76 atexit save |
| Keyword-only router with no LLM fallback | Fallback & Redundancy | knowledge_router.py:73-81, 98-122 |
| RAG context budget within 16k window | Context Window | session_manager.py:48-81 no size checks |
| Zero test coverage on knowledge_router.py | Testing | No test_knowledge_router.py exists |
| GE_ENABLE_RAG env var dead code | Config | config.py:11 defined, never checked |
| Tools/rag.py references stale RAGManager | Integration | tools/rag.py:37,89,129 |
| Embedding model versioning and staleness | Model Selection | No version check on FAISS reload |

### 3.4 Unresolved Tensions Table

```markdown
## Unresolved Tensions (GRAI Attention Required)

| Tension | Builder Position | Sceptic Position | Resolution |
|---------|-----------------|------------------|-----------|
| ... | ... | ... | ... |
```

---

## 4. How to Invoke

### 4.1 Method A -- Direct Subagent Invocation (RECOMMENDED)

```
/agent mda-analyst

Analyze the GE_light RAG system for architectural, technical, operational gaps.
Read the plan at docs/plans/MDA-RAG-run-plan.md for full context and input materials.
Read all files listed in Section 1.1.
Focus on the 8 domains listed in Section 2.
Produce output at docs/MDA-rag-gap-analysis.md following the template in Section 3.
Complete all 5 loop iterations.
Include Builder vs Sceptic debate for each gap.
Do NOT re-analyze migration topics covered in docs/plans/historical/GE-mda-analysis.md.
```

### 4.2 Method B -- Orchestrate via planner (ALTERNATIVE)

```
/orchestrate
Task: Run mda-analyst subagent on GE_light RAG system.
Context: docs/plans/MDA-RAG-run-plan.md contains the full run plan.
Steps:
1. Read the plan at docs/plans/MDA-RAG-run-plan.md
2. Invoke mda-analyst with the plan context
3. Validate output at docs/MDA-rag-gap-analysis.md
4. Report completion
```

### 4.3 Prompt Preamble to Include

```
=== MDA SESSION CONTEXT ===

Project: GE_light
Plan: docs/plans/MDA-RAG-run-plan.md
Output: docs/MDA-rag-gap-analysis.md

Focus domains: Knowledge Retrieval, Fallback & Redundancy, Context Window Management,
Database Architecture, Memory & State Persistence, Model Selection,
Agent Coordination, Automated Testing Strategy

Start by reading the plan file for full context.
Complete 5 loop iterations.
Output must include decision trees and 4 implementation profiles per gap.
```
---

## 5. How to Validate

### 5.1 Structural Checklist

| Check | Criteria | Pass/Fail |
|-------|----------|-----------|
| Header present | Total iterations, emergent gaps, Builder vs Sceptic summary | [ ] |
| Minimum gaps covered | >= 6 out of 8 expected gaps (Section 3.3) | [ ] |
| Per-gap structure | Dependencies, decision paths, 4 profiles, decision tree | [ ] |
| Profiles present | 4 profiles per gap (MVP, Smart Default, Robust, Max) | [ ] |
| Builder vs Sceptic | Each gap includes debate OR summary table exists | [ ] |
| Decision trees | ASCII tree for each gap | [ ] |
| Tier organization | Gaps organized into tiers | [ ] |
| Files referenced | Section listing all files read | [ ] |
| Unresolved tensions | Summary table at end | [ ] |

### 5.2 Quality Checklist

| Check | Criteria | Pass/Fail |
|-------|----------|-----------|
| Code evidence | Each gap references specific line numbers and filenames | [ ] |
| Realistic profiles | Profiles are practical, cost/effort tradeoffs acknowledged | [ ] |
| Downstream impacts | Each profile states future choice limitations | [ ] |
| Edge cases | Gaps cover failure modes, not just happy path | [ ] |
| No migration re-analysis | Gaps focus on current RAG, not sandbox migration | [ ] |
| Actionable decisions | Questions are Yes/No or 3-4 option MCQs | [ ] |

### 5.3 Automated Validation Script

```bash
# Check output file exists
ls -la "Repos/GE_light/docs/MDA-rag-gap-analysis.md"

# Run structural check
python -c "
import re
with open('Repos/GE_light/docs/MDA-rag-gap-analysis.md') as f:
    content = f.read()
checks = [
    ('Header', 'Must Decide Area' in content),
    ('Iterations', 'Total Iterations Completed:' in content),
    ('Builder Sceptic', 'Builder' in content and 'Sceptic' in content),
    ('MVP Profile', 'MVP Level' in content or 'The MVP Level' in content),
    ('Smart Default', 'Smart Default' in content),
    ('Robust Choice', 'Robust Choice' in content),
    ('Max Performance', 'Max Performance' in content),
    ('Decision trees', 'Decision Tree' in content or 'Start:' in content),
    ('Files referenced', 'Files Referenced' in content),
    ('Unresolved tensions', 'Unresolved Tensions' in content),
]
for name, result in checks:
    print(f'  {name}: {\"PASS\" if result else \"FAIL\"}')
print(f'Total: {sum(1 for _,r in checks if r)}/{len(checks)}')
"

# Check for expected gap topics (at least 6 of 8)
python -c "
with open('Repos/GE_light/docs/MDA-rag-gap-analysis.md') as f:
    content = f.read().lower()
gaps = ['dual rag', 'faiss', 'keyword', 'context', 'test', 'ge_enable_rag', 'ragmanager', 'embedding']
count = sum(1 for g in gaps if g in content)
print(f'Expected gaps covered: {count}/8 (minimum: 6)')
print('PASS' if count >= 6 else 'FAIL')
"
```

### 5.4 Post-Validation Actions

1. **If structural checks fail > 2:** Re-run with corrections
2. **If quality checks fail > 2:** Re-run with emphasis on missing aspects
3. **If coverage < 6/8 gaps:** Re-run with explicit missing gap instructions
4. **If all pass:** Proceed to GRAI review of top 3 gaps (Session 6 prep)

### 5.5 Logging

After validation:
1. Write task-completed: `Active/task-completed/2026-07-03_001-MDA-RAG-analysis.md`
2. Update Active/Next_build.txt: mark Session 5 complete
3. Top 3 gaps become priority for Session 6 (RAG Optimization)

---

## 6. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Agent exceeds 5 iterations, incomplete output | Low | Medium | Set max_iterations=5; validate structure before accepting |
| Re-analyzes migration topics from previous MDA | Medium | Low | Explicit instruction: DO NOT re-analyze migration topics |
| Misses stale RAGManager import in tools/rag.py | Low | Low | Listed in Known Issues section |
| Produces generic gaps without code evidence | Medium | High | Quality check requires line numbers per gap |
| Output file not written (stdout only) | Low | High | Agent has write:true in config; explicit write instruction |
| Too many gaps (>12) unactionable | Medium | Medium | 8 focus domains limit scope; prioritize top 8 |
| Agent re-reads entire repo, excessive output | Low | Medium | Use Section 1.1 file list as input context boundary |

---

## Appendix A: File Index for MDA Agent

| Short Name | Full Path | Role |
|-----------|-----------|------|
| rag_sync.py | Repos/GE_light/ge_core/rag_sync.py | Core RAG |
| knowledge_router.py | Repos/GE_light/ge_core/knowledge_router.py | Query routing |
| session_manager.py | Repos/GE_light/ge_core/session_manager.py | Context assembly |
| memory_engine.py | Repos/GE_light/ge_core/memory_engine.py | Memory + RAG sync |
| metadata_db.py | Repos/GE_light/ge_core/metadata_db.py | Metadata storage |
| llm_engine.py | Repos/GE_light/ge_core/llm_engine.py | LLM wrapper |
| config.py | Repos/GE_light/ge_core/config.py | Configuration |
| tools/rag.py | Repos/GE_light/tools/rag.py | CLI tools |
| main.py | Repos/GE_light/main.py | Entry point |
| test_rag_sync.py | Repos/GE_light/tests/test_rag_sync.py | RAGSync tests |
| stream_handler.py | Repos/GE_light/ge_utils/stream_handler.py | Streaming |
| doc_loader.py | Repos/GE_light/ge_utils/doc_loader.py | Document loading |
| personality.py | Repos/GE_light/ge_core/personality.py | System prompts |