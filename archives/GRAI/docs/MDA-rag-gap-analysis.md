# MDA: GE_light RAG System — Full Gap Analysis

**Date:** 2026-07-03
**Methodology:** Dual-agent adversarial loop (Agent A = Builder, Agent B = Sceptic), 5 iteration passes
**Files analyzed:**
- `ge_core/knowledge_router.py` — 154 lines
- `ge_core/rag_sync.py` — 84 lines
- `tools/rag.py` — 256 lines
- `ge_core/llm_engine.py` — 49 lines
- `ge_core/session_manager.py` — 162 lines
- `ge_core/memory_engine.py` — 394 lines
- `ge_core/config.py` — 57 lines
- `ge_core/metadata_db.py` — 120 lines
- `main.py` — 46 lines

**Total LoC reviewed:** 1,322
**Gaps identified:** 15
**Seed issues incorporated:** 9/9

---

## Gap 1: RAG Toggle (`GE_ENABLE_RAG`) Defined But Never Enforced

*Domains: Knowledge Retrieval, Configuration*
*Severity: MEDIUM*

*Upstream Dependencies:* `GEConfig.from_env()` reads the flag (`config.py:30`)
*Downstream Dependencies:* `session_manager.py`, `main.py`, all RAG initialization paths

### Decision Path

##### Q1: Why does a config flag exist if nothing checks it?
- [ ] ANSWER → `config.py:11` defines `enable_rag: bool = False`. `config.py:30` reads `GE_ENABLE_RAG` from env. Zero consumer checks this value. The flag is purely cosmetic. `session_manager.py:25-28` always creates `self.memory.rag = RAGSync(...)` regardless. User who sets `GE_ENABLE_RAG=false` gets RAG anyway.

##### Q2: What is the harm?
- [ ] A) **Security theatre** — User thinks RAG is off, but embeddings are computed, FAISS indexes are queried, data may be exposed via context injection. Worst case: sensitive documents get embedded and retrieved without consent.
- [ ] B) **Resource waste** — RAG dependencies load, models initialize, even when user explicitly disabled it.
- [ ] C) **Configuration confusion** — Future devs will cargo-cult the flag, adding more dead conditions.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Check flag in `SessionManager.__init__`: skip RAGSync init if `not config.enable_rag` | 3-line change, removes the most obvious footgun | `memory_engine.rag` will be None; all callers must guard with `hasattr` |
| Smart Default | Same as MVP + guard in `_build_context` and `sync_to_access_layer` | Ensures complete disabling, not just init | Same |
| Robust | Add flag to `KnowledgeRouter` constructor too; skip channel loading if disabled | Covers both retrieval paths | `router.query` must be guarded |
| Max Performance | Lazy-init RAG on first use instead of flag gating; remove the flag entirely | Remove the footgun pattern, let dependency availability be the gate | Simpler config surface |

### Decision Tree
```
GE_ENABLE_RAG=false
├─→ session_manager.py: ignores flag → RAGSync created
│   └─→ memory.rag loaded → index queried
├─→ knowledge_router.py: never checks → channels loaded
└─→ user expectation: RAG OFF → reality: RAG ON ✗
```

### Builder vs Sceptic Debate Summary

**Builder:** "Just check the flag at RAGSync init time — 3 lines, done. The flag exists for a reason."
**Sceptic:** "The real problem isn't enforcement — it's that nobody ever consumed this flag. It suggests the feature was added speculatively without integration. A flag with no consumers is worse than no flag. Either wire it or delete it; half-measures create security theatre."

---

## Gap 2: Router LLM Classification Prompt — Dead Code

*Domains: Knowledge Retrieval, Agent Coordination*
*Severity: HIGH*

*Upstream Dependencies:* `KnowledgeRouter.__init__` (`knowledge_router.py:73-81`)
*Downstream Dependencies:* `classify()` method, fallback routing logic

### Decision Path

##### Q1: Is the LLM prompt ever invoked?
- [ ] NO → `knowledge_router.py:73-81` defines `self._llm_prompt` with an f-string template. It is never referenced outside the constructor. Zero callers. `classify()` at line 98 uses pure keyword scoring with no LLM fallback. The codebase contains a classification system that uses only pattern-matching, while a more expensive LLM classification template sits inert.

##### Q2: What failure modes does keyword-only scoring miss?
- [ ] A) **False negatives** — Query "What did we decide about the database schema last sprint?" gets 0 keyword matches unless it contains exact domain keywords. Falls back to `workspace_knowledge` with 0.3 confidence.
- [ ] B) **Ambiguity** — Query "Read me the chapter on RAG architectures" scores for both `rag_docs` ("read", "chapter") and `workspace_knowledge` ("RAG"). Winner-takes-all with no tiebreaker.
- [ ] C) **Adversarial inputs** — User can force misclassification by including keywords from wrong domain.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Delete the dead prompt. Add docstring TODO if LLM fallback is desired. | Removes dead code, clarifies intent | None (dead code) |
| Smart Default | Wire LLM fallback: if `confidence < 0.5`, call LLM with the prompt. Cache result per query. | Adds graceful degradation for ambiguous queries | Adds latency; requires LLM to be available |
| Robust | Hybrid scoring: keyword confidence + LLM confidence, weighted average. Min-confidence threshold (e.g., 0.3) below which all channels queried. | Best accuracy | Complexity; two round-trips per query |
| Max Performance | Pre-compute domain embeddings for queries; use cosine similarity to domain centroids. Remove keyword scoring entirely. | Semantic classification > keyword matching | Requires centroid maintenance, more compute |

### Decision Tree
```
classify(text)
├─→ keyword scoring (3/2/1 weights)
│   └─→ scores[3 domains]
│       ├─→ max_score > 0 → return best channel
│       └─→ max_score = 0 → fallback: workspace_knowledge (confidence=0.3)
│
└─→ [DEAD CODE] LLM prompt never used
    └─→ self._llm_prompt defined but zero references
```

### Builder vs Sceptic Debate Summary

**Builder:** "Delete the dead code. It was probably a placeholder for a future feature. If we need LLM classification later, we add it properly."
**Sceptic:** "This is worse than dead code — it's a misleading artifact. Future maintainers see an LLM prompt and assume the router uses it. They won't discover the bug until they trace the code path. Delete it, or if you keep it, add a `# TODO-LINK` to the issue tracker."

---

## Gap 3: Unsaved Chunks on Crash — `save_threshold=50`

*Domains: Database Architecture, Memory & State Persistence*
*Severity: HIGH*

*Upstream Dependencies:* `RAGSync.__init__` (`rag_sync.py:17`)
*Downstream Dependencies:* `_maybe_save()`, `_force_save()`, `add_conversations()`

### Decision Path

##### Q1: How many chunks can be lost?
- [ ] ANSWER → Up to 49. `save_threshold=50` means `save()` fires only every 50th add. Until then, all chunks exist only in memory (`self.index` + `self.metadata` list). Process crash/SIGKILL/power loss between `add_conversations()` and `_maybe_save()` threshold check loses all pending chunks.

##### Q2: What mitigations exist?
- [ ] A) **atexit.register(`_force_save`)** — Only works for clean shutdowns. SIGKILL, power loss, segfault skip this.
- [ ] B) **save() at end of `_stream_and_log`** — `session_manager.py:110` calls `self.memory.rag._maybe_save()` after each response, but a crash during streaming loses the current batch.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Reduce threshold to 1 (save every chunk) | Simple, no loss | IO overhead on every add |
| Smart Default | Set threshold=5, add periodic timer-based save every 30s | Balances IO and safety | Requires threading/timer |
| Robust | WAL-mode + append-only chunk log file before in-memory add. Replay log on restart. | Zero data loss | Disk space for log; replay logic on init |
| Max Performance | Batch writes every 100ms via background thread + double-buffer. Switch between two in-memory buffers atomically. | Zero data loss + high throughput | Complexity; threading bugs |

### Decision Tree
```
add_conversations(messages)
├─→ encode + index.add()        ← in-memory only
├─→ metadata.append()           ← in-memory only
├─→ _pending += 1               ← in-memory counter
└─→ _maybe_save()
    └─→ _pending >= 50 ?
        ├─→ YES → save()        ← FAISS write + JSON dump
        └─→ NO  → return        ← 49 pending chunks vulnerable

[CRASH between add and _maybe_save]
→ 0-49 chunks lost forever ✗
```

### Builder vs Sceptic Debate Summary

**Builder:** "Threshold of 1 adds IO overhead but guarantees no loss. Or use threshold=5 with a periodic timer. Most users won't crash during a session."
**Sceptic:** "Threshold of 50 assumes every session adds far more than 50 chunks. For short sessions, you may never hit the threshold — entire session's RAG data lost. The atexit handler is insufficient. Transaction log is safer. A WAL-mode append-only chunk journal would cost ~2KB per chunk and make guarantees."

---

## Gap 4: No Timeout on `ollama.chat()` — Infinite Hang Risk

*Domains: Model Selection, Fallback & Redundancy*
*Severity: CRITICAL*

*Upstream Dependencies:* `LLMEngine.chat()` (`llm_engine.py:36-42`)
*Downstream Dependencies:* Every user interaction in `session_manager.py`

### Decision Path

##### Q1: What happens if Ollama hangs?
- [ ] ANSWER → `ollama.chat()` at `llm_engine.py:40` blocks indefinitely. Python has no built-in timeout. The entire session freezes. User sees nothing. No error message. No recovery. Only SIGINT (Ctrl+C) works if it propagates through the C extension. The issue is exacerbated by `keep_alive="5m"` — Ollama keeps the model loaded for 5 min, but `num_ctx=16384` means large memory pressure on low-RAM systems, increasing hang probability.

##### Q2: What surfaces are affected?
- [ ] A) **Every user message** — `_stream_and_log` calls `engine.chat()` → `ollama.chat()`
- [ ] B) **`tools/rag.py`** — All CLI commands call `LLMEngine.chat()`
- [ ] C) **`ensure_model()`** — `subprocess.run` has no timeout (`llm_engine.py:32`)

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Wrap `ollama.chat()` in `concurrent.futures` with `timeout=120` | 10-line fix, prevents indefinite hangs | Increases complexity slightly |
| Smart Default | Timeout=60s + fallback model (e.g., `phi3` smaller context) | Production-ready | Need config for fallback model |
| Robust | Circuit breaker: after 3 timeouts in 5 min, switch to fallback model for remainder of session | Prevents cascade failures | Stateful timeout tracking |
| Max Performance | Health-check pings every 30s to Ollama; pre-warm model on idle; graceful abort with user notification if unresponsive | Zero UX friction | Complex; extra network traffic |

### Decision Tree
```
LLMEngine.chat(messages)
├─→ ollama.chat(model, messages, keep_alive="5m", options=opts)
│   ├─→ [Normal] → returns result ✓
│   └─→ [HANG] → blocks forever ✗
│       ├─→ SessionManager.run() → input() never reached
│       ├─→ tools/rag.py → CLI hangs
│       └─→ No error, no recovery, no timeout
│
[MITIGATION]
└─→ concurrent.futures.ThreadPoolExecutor.submit(ollama.chat, ...).result(timeout=120)
```

### Builder vs Sceptic Debate Summary

**Builder:** "Wrap it in a ThreadPoolExecutor with 60-120s timeout. That's the Pythonic approach and it's ~10 lines. We document that Ollama must be reliable."
**Sceptic:** "That doesn't solve the root problem. Ollama, especially with local LLMs on consumer hardware, can hang during model loading, CUDA memory thrashing, or swap storms. A timeout without automatic fallback just converts a hang into a crash. We need circuit breaker semantics and a smaller backup model."

---

## Gap 5: Dual RAG Path — No Coordination, Inconsistent `k`

*Domains: Knowledge Retrieval, Agent Coordination, Context Window Management*
*Severity: HIGH*

*Upstream Dependencies:* `memory_engine.rag.query()` + `KnowledgeRouter.query()` 
*Downstream Dependencies:* `SessionManager._build_context` (`session_manager.py:48-80`)

### Decision Path

##### Q1: How many RAG queries fire per user message?
- [ ] ANSWER → Up to **4 queries** — 1 from `self.memory.rag.query(k=5)` at line 56 + 1 from `router.query(k=3)` at line 69 which internally queries all 3 channels. That's 4 FAISS index searches per user interaction. Each creates fresh embedding, loads FAISS indexes from disk.

##### Q2: Are `k` values consistent?
- [ ] NO → `memory_engine.py:356` uses `k=3` default in `semantic_recall()`. `session_manager.py:56` passes `k=5` to memory.rag. `session_manager.py:69` passes `k=3` to router. `rag_sync.py:55` defaults to `k=3`. This means the single-channel memory path retrieves **5 results**, while the multi-channel router gets **3 per channel** (total ~9). The session manager then constructs three separate context blocks with no cross-block dedup.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Unify `k` to single config value (e.g., `RAG_TOP_K=3` in config). Remove duplicate query in `session_manager._build_context` — only use router. | Simplest path to consistency | Loses the non-routed memory path |
| Smart Default | Router returns merged, deduplicated results from all 3 channels. Memory path queries only if router returns empty. | Redundant but structured | Still 2 queries max |
| Robust | Single query to unified FAISS index (merge all 3 channel indexes). Or: query router first, if confidence > 0.7 use it, else query all channels and merge. | Semantic fallback hierarchy | Index merge complexity |
| Max Performance | Single embedding → nearest-neighbor search across partitioned FAISS index with per-domain top-k. Return top-k overall with domain labels. | One query, best results | Custom index partitioning |

### Decision Tree
```
_build_context(user_input)
├─→ self.memory.rag.query(k=5)     ← Path A: 1 query, 5 results
│   ├─→ doc_ctx: source_type == "document" → ~N results
│   └─→ mem_ctx: else → ~M results
│
├─→ KnowledgeRouter().query(k=3)   ← Path B: 1 router, 3 channels each
│   ├─→ classify() → keyword scoring
│   └─→ query_channel(best, k=3)
│       └─→ ka_ctx: appended
│
└─→ NO DEDUP across A+B
    ├─→ Same chunk in doc_ctx and ka_ctx? → duplicated in prompt
    ├─→ k=5 vs k=3 → inconsistent result counts
    └─→ 4 FAISS searches per user message
```

### Builder vs Sceptic Debate Summary

**Builder:** "Unify to router-only with a single `k` config value. The memory.rag path is redundant since the router already covers all channels."
**Sceptic:** "The redundancy exists because the two paths have different purposes — memory.rag stores conversation history (telemetry sync), while the router handles domain knowledge. They're not redundant; they're uncoordinated. The fix is dedup at merge time and consistent k. But also, 4 FAISS queries per message with fresh model load each time is a performance disaster."

---

## Gap 6: No Chunk Dedup or Freshness in Query Pipeline

*Domains: Knowledge Retrieval, Database Architecture*
*Severity: MEDIUM*

*Upstream Dependencies:* `RAGSync.add_conversations()`, `rag_sync.py:17-39`
*Downstream Dependencies:* `RAGSync.query()`, `MetadataDB.add_chunk()`

### Decision Path

##### Q1: Can the same chunk exist multiple times in the index?
- [ ] YES → `rag_sync.py:44-53` — `add_conversations()` blindly encodes and adds every message. No content hash check. Same message from different sync cycles → duplicate embedding in FAISS + duplicate entry in `chunks_cache.json`. `session_manager.py:65` dedups by content in `seen_conv` set, but only for conversation-type results and only within the response assembly — the index itself accumulates duplicates.

##### Q2: Does `metadata_db` dedup get used?
- [ ] NO → `metadata_db.py:104-105` has `content_hash TEXT UNIQUE NOT NULL` with `sqlite3.IntegrityError` catch for dedup. But `rag_sync.py` never instantiates `MetadataDB`. It manages its own `chunks_cache.json`. The metadata_db dedup infrastructure exists in isolation — a parallel data model that's never wired into the chunking/ingestion pipeline.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Check content_hash before adding: SHA256 of content, skip if hash exists in metadata list | O(n) scan but prevents duplicates | Adds O(n) check per add |
| Smart Default | Use `MetadataDB` as the authoritative chunk store. `rag_sync.py` queries metadata_db for dedup before adding. `chunks_cache.json` becomes a cache only, rebuilt from metadata_db. | Architectural integrity | Requires refactoring rag_sync init |
| Robust | Add `updated_at` timestamp per chunk. Implement freshness policy: prefer newer chunks, expire chunks > 30 days old. | Stale data auto-purges | Query must filter by freshness |
| Max Performance | Embedding-level dedup via cosine similarity threshold. If new chunk's embedding is within 0.95 cosine of existing, skip. Catches near-duplicates, not just exact matches. | Semantic dedup | Computationally expensive per add |

### Decision Tree
```
add_conversations(messages)
├─→ [CURRENT] encode → index.add → metadata.append
│   └─→ No dedup check → duplicates accumulate ✗
│
├─→ [metadata_db has dedup]
│   └─→ content_hash UNIQUE + IntegrityError catch
│       └─→ NEVER WIRED → dead infrastructure ✗
│
└─→ [query dedup in session_manager]
    └─→ seen_conv set (content string dedup)
        └─→ only for conversation type, only at response assembly
```

### Builder vs Sceptic Debate Summary

**Builder:** "Add a simple SHA256 check before inserting. O(n) metadata list scan is fine for typical RAG sizes (<50K chunks)."
**Sceptic:** "The metadata_db was literally built for this. Why is there a separate SQLite schema with content_hash UNIQUE constraints, sessions, speakers, and channels — and then nobody connects it to the actual chunking pipeline? This suggests two developers built overlapping systems without coordinating. The `chunks_cache.json` approach + metadata_db must be reconciled, not worked around."

---

## Gap 7: Stale `RAGManager` Reference in `tools/rag.py` — All CLI Tools Broken

*Domains: Automated Testing Strategy, Fallback & Redundancy*
*Severity: CRITICAL*

*Upstream Dependencies:* `tools/rag.py` (`:37, :63, :89, :109, :129, :148`)
*Downstream Dependencies:* All CLI commands: `quality`, `compare`, `diagnostic`

### Decision Path

##### Q1: What happens when you run any benchmark command?
- [ ] ANSWER → `tools/rag.py:37` — `from ge_core.rag_sync import RAGManager`. The class is named `RAGSync` in `rag_sync.py:16`. `RAGManager` does not exist. `ImportError` on every `bench_quality`, `bench_compare`, and `diagnostic` invocation. The entire benchmarking and evaluation toolchain is non-functional.

##### Q2: How many CLI commands are affected?
- [ ] ANSWER → 3 of 5 commands: `quality`, `compare`, `diagnostic`. The `build` command uses `DocLoader` + `LLMEngine` (not affected). The `analyze` command uses `pandas` only (not affected). So 60% of the CLI tooling is broken.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Rename `RAGManager` → `RAGSync` in all import lines in tools/rag.py | 5-line change, unblocks toolchain | None |
| Smart Default | Same as MVP + add `RAGManager` as alias in rag_sync.py: `RAGManager = RAGSync` | Forward-compatible if class is renamed back | Minimal clarity loss |
| Robust | Same + add unit test that imports succeed | Prevents regression | Requires test setup |
| Max Performance | Refactor tools/rag.py to use new unified API with proper error messages for missing deps | Full toolchain reliability | Larger refactor |

### Decision Tree
```
tools/rag.py
├─→ cmd_build()     → uses DocLoader + LLMEngine → OK ✓
├─→ cmd_bench_quality() → from ge_core.rag_sync import RAGManager
│   └─→ ImportError: cannot import name 'RAGManager' ✗
├─→ cmd_bench_compare()  → same import → ImportError ✗
├─→ cmd_diagnostic()     → same import → ImportError ✗
└─→ cmd_analyze()   → uses pandas only → OK ✓

[ROOT CAUSE]
rag_sync.py:16 → class RAGSync: ...
tools/rag.py:37 → from ge_core.rag_sync import RAGManager
                  # RAGManager never existed in this codebase
```

### Builder vs Sceptic Debate Summary

**Builder:** "It's just a rename. Fix the import, and everything works. 5 minutes of work."
**Sceptic:** "This tells us the tooling was NEVER TESTED. If someone had run `python tools/rag.py quality eval.txt` even once, they'd have hit this ImportError immediately. The entire RAG evaluation pipeline — benchmarks, comparisons, diagnostics — is untested and likely contains more bugs beyond the import error. This is a process failure, not a code typo."

---

## Gap 8: No Per-Call LLM Parameter Control (Temperature Always 1.0)

*Domains: Model Selection, Knowledge Retrieval*
*Severity: MEDIUM*

*Upstream Dependencies:* `LLMEngine.chat()` (`llm_engine.py:36-42`)
*Downstream Dependencies:* All callers of `chat()` (session, tools, evaluators)

### Decision Path

##### Q1: Can callers override temperature/parameters?
- [ ] NO → `llm_engine.py:37` hardcodes `temperature=1.0`, `top_p=0.95`, `top_k=64`. These values are burned into every call. There is no `**kwargs` passthrough, no per-call options dict, no way to adjust for different task types (classification should be ~0.0, creative generation ~0.8, factual QA ~0.3).

##### Q2: Where would different parameters be critical?
- [ ] A) **RAG answer generation** — `tools/rag.py:21` asks LLM to "Compress into dense bullet points." Temperature 1.0 introduces unnecessary variation in factual compression.
- [ ] B) **Classification** — If Gap 2 LLM fallback were added, temperature 1.0 would produce non-deterministic classifications.
- [ ] C) **Factual QA** — `tools/rag.py:74` "Answer based on context" — should use low temperature for faithfulness.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Add `**overrides` to `chat()` signature. Merge into `opts` dict before calling ollama. | Minimal API change, backward-compatible | None; defaults unchanged |
| Smart Default | Add per-role parameter profiles: `chat(..., task='qa'|'classify'|'creative')` mapping to presets | Convenient, safe | Adds coupling between LLMEngine and task taxonomy |
| Robust | Config-driven parameter sets in config.py: `LLM_PARAMS = {"qa": {"temp": 0.3}, ...}` | Full control without code changes | More config surface |
| Max Performance | Adaptive temperature: measure response entropy, auto-adjust temperature to maintain target perplexity range | Optimal for every query | Very complex; requires feedback loop |

### Decision Tree
```
LLMEngine.chat(messages)
└─→ opts = {
        "num_ctx": self.context_window,
        "temperature": 1.0,     # ← HARDCODED
        "top_p": 0.95,          # ← HARDCODED
        "top_k": 64             # ← HARDCODED
    }
    └─→ ollama.chat(options=opts)

[PROBLEM]
├─→ Factual QA needs temp=0.1-0.3 → gets 1.0 → hallucination risk ↑
├─→ Classification needs temp=0.0 → gets 1.0 → non-deterministic
└─→ No override mechanism → every caller is stuck
```

### Builder vs Sceptic Debate Summary

**Builder:** "Add `**kwargs` to `chat()` and merge into opts. Simple, backward-compatible, and gives callers control. Defaults stay for anyone who doesn't need tuning."
**Sceptic:** "The defaults are wrong for most RAG use cases. Classification and factual extraction need near-zero temperature. By setting 1.0 as the default, the system biases toward creative/hallucinated answers. The default should be 0.3 for a RAG system, and only be raised for creative tasks."

---

## Gap 9: KnowledgeRouter Instance Created Per `_build_context` Call

*Domains: Agent Coordination, Performance*
*Severity: MEDIUM*

*Upstream Dependencies:* `KnowledgeRouter.__init__` (`knowledge_router.py:69-71`)
*Downstream Dependencies:* `SessionManager._build_context` (`session_manager.py:68`)

### Decision Path

##### Q1: How often is a new KnowledgeRouter created?
- [ ] ANSWER → Every user message. `session_manager.py:68` creates `router = KnowledgeRouter()` inside `_build_context`, which is called for every user input. Each instantiation:
  1. Creates empty `_instances = {}` dict
  2. Calls `GEConfig.from_env()` (in `__init__` commented path, but classmethod call may be no-op)
  3. Defines `_llm_prompt` string
  4. On first `_load_instance` call, reads FAISS index from disk (full IO)

##### Q2: What's the performance impact?
- [ ] A) **FAISS index loaded from disk on every query** — Each channel's `index.faiss` is read via `faiss.read_index()` on first access. For 3 channels with moderate index sizes (10K+ vectors), this is 10-50ms of disk IO per user message.
- [ ] B) **No cross-query caching** — The router has no instance-level state between queries. No query log, no result cache, no latency tracking.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Move `KnowledgeRouter` instantiation to `SessionManager.__init__`. Store as `self.router`. | Single instantiation, index loaded once per session | Slightly more memory per session |
| Smart Default | Lazy-init + keepalive: create router once, hold reference. Add `reload_indexes()` method for explicit refresh. | Session-scoped lifecycle | Need to handle staleness |
| Robust | Singletons with reference counting. Unload after 5 min of inactivity. Reload on next query. | Auto-cleanup | Complexity; timer management |
| Max Performance | Memory-map FAISS indexes. Keep all 3 indexes in shared memory. Zero-copy queries. | Fastest possible queries | Windows compatibility concerns with memory-mapped files |

### Decision Tree
```
[CURRENT]                               [RECOMMENDED]
_build_context(input)                    SessionManager.__init__
├─→ router = KnowledgeRouter()           ├─→ self.router = KnowledgeRouter()
│   └─→ _instances = {}                  │   └─→ persisted for session
├─→ router.query(input, k=3)            ├─→ _build_context(input)
│   └─→ _load_instance(channel)          │   └─→ self.router.query(input, k=3)
│       └─→ faiss.read_index(disk) ✗    │       └─→ reuses loaded index ✓
└─→ router discarded (GC)               └─→ router lives until session end
```

### Builder vs Sceptic Debate Summary

**Builder:** "Store it as `self.router` in SessionManager. This is a trivial fix — move one line from `_build_context` to `__init__`. The router is lightweight to keep around."
**Sceptic:** "Even with session-scoped caching, indexes can become stale if new documents are added mid-session. There's no invalidation mechanism. The real fix is to either support hot-reload (detect file modification time) or use a single long-lived RAG service."

---

## Gap 10: Embedding Model Path Hardcoded — No Graceful Degradation

*Domains: Knowledge Retrieval, Fallback & Redundancy*
*Severity: HIGH*

*Upstream Dependencies:* `knowledge_router.py:18`, `session_manager.py:27`
*Downstream Dependencies:* `RAGSync.__init__`, `SentenceTransformer` loading

### Decision Path

##### Q1: What happens if `models/all-MiniLM-L6-v2/` doesn't exist?
- [ ] ANSWER → `rag_sync.py:27`: `self.model = SentenceTransformer(model_path)`. If the path doesn't contain a valid model, `SentenceTransformer` raises an exception (OSError or similar). The bare `except Exception` at line 36 catches it, setting `self.model = None`. Then `is_ready()` at line 42 returns `False`. RAG silently degrades to non-functional. No user-facing warning. No attempt to download the model.

##### Q2: Are there multiple hardcoded references?
- [ ] YES → `knowledge_router.py:18` defines `_MODEL_PATH = os.path.join(_PARENT, "models", "all-MiniLM-L6-v2")`. `session_manager.py:27` hardcodes the same path. If either diverges, channels loaded via router vs memory path use different model paths.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Log warning when model fails to load. Document model download steps in a startup script. | At least user knows something is wrong | None |
| Smart Default | Auto-download model from HuggingFace Hub if not found locally. `SentenceTransformer` supports this via model name (not local path). | Zero-config setup | Requires internet on first run; 80MB download |
| Robust | Multiple model fallback chain: try local path → try HuggingFace download → try smaller model (e.g., `all-MiniLM-L12-v2`) → keyword-only fallback | No silent failure | Complexity in fallback chain |
| Max Performance | Warm-load model on startup with progress bar. Cache model in memory across sessions. Support model switching without restart. | Best UX | Architectural complexity |

### Decision Tree
```
SentenceTransformer(model_path)
├─→ [model exists] → model loaded → RAG functional ✓
├─→ [model missing] → OSError → except Exception
│   └─→ self.model = None
│       └─→ is_ready() = False
│           └─→ RAG silently disabled
│           └─→ No warning, no log, no download attempt ✗
│
[USERS DON'T KNOW]
└─→ "GE_ENABLE_RAG=true" set → nothing happens
└─→ No "Downloading model..." message
└─→ No error in session output
```

### Builder vs Sceptic Debate Summary

**Builder:** "Auto-download from HuggingFace if local model isn't found. `SentenceTransformer` already supports this — just pass `'all-MiniLM-L6-v2'` instead of a local path. Add a download progress message."
**Sceptic:** "Auto-download assumes internet access. GE_light is designed for local/offline use. The bare except clause eating the error is the real problem — it should catch specific `OSError` and print a clear message pointing to `python -m ge_core.download_model` or similar. Silent failure is never acceptable."

---

## Gap 11: JSON Metadata Cache Fragility

*Domains: Database Architecture, Memory & State Persistence*
*Severity: MEDIUM*

*Upstream Dependencies:* `RAGSync.__init__` (`rag_sync.py:18, 30-35`)
*Downstream Dependencies:* `RAGSync.save()`, `RAGSync.query()`

### Decision Path

##### Q1: What happens if `chunks_cache.json` is corrupted?
- [ ] ANSWER → `rag_sync.py:31` — `json.load(f)` with no try/except. If the file is truncated, contains invalid JSON, or has encoding issues, `json.load()` raises `json.JSONDecodeError`. This is NOT caught by the `except Exception` at line 36 (that only wraps the `SentenceTransformer` + `faiss.read_index` block). The entire `RAGSync` init fails, crashing the session startup.

##### Q2: Is there a backup?
- [ ] NO → The JSON cache is the single source of truth for chunk metadata. If it's lost or corrupted, all chunk metadata is gone. The FAISS index still has vectors, but they become orphaned — no way to map vector positions back to source text. The entire RAG corpus becomes inaccessible.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Wrap `json.load(f)` in try/except. On failure, rename broken file to `.corrupted` and start fresh. Log warning. | Prevents crash, preserves evidence of corruption | Metadata loss on corruption |
| Smart Default | Add periodic JSON backup: `chunks_cache.json.bak` updated on every save. On primary load failure, try backup. | Single backup level | 2x disk space for metadata |
| Robust | Use SQLite via `MetadataDB` as primary metadata store with WAL journal. JSON cache becomes read-only snapshot for fast query. | Transaction-safe, corruption-resistant | Slower write, more complex init |
| Max Performance | Dual-write to SQLite (durable) + JSON (fast read). Verify checksum on load. Rebuild JSON from SQLite if corrupted. | Zero data loss with fast reads | Write amplification |

### Decision Tree
```
RAGSync.__init__()
├─→ try:
│   ├─→ SentenceTransformer(model_path)       # caught by except
│   ├─→ faiss.read_index(index_path)          # caught by except
│   └─→ json.load(meta_path)                  # NOT caught by except! ✗
│                                               # ← Corruption = crash
└─→ except Exception:                          # Only catches model + FAISS errors
    └─→ self.model = None / self.index = None  # Doesn't cover JSON errors
```

### Builder vs Sceptic Debate Summary

**Builder:** "Wrap the json.load in try/except. If it fails, log the error and rebuild metadata from FAISS index (not possible practically, so just start fresh metadata and warn the user)."
**Sceptic:** "The JSON cache is fundamentally the wrong data structure for metadata. Every write rewrites the entire file — O(n) serialization, no transactional safety, no concurrent access. SQLite was already created (metadata_db.py) for exactly this purpose. Why isn't it being used? This is a gap between two parallel implementations."

---

## Gap 12: No RAG Quality Telemetry / Retrieval Metrics

*Domains: Automated Testing Strategy, Memory & State Persistence*
*Severity: MEDIUM*

*Upstream Dependencies:* `SessionManager._build_context` + `_stream_and_log`
*Downstream Dependencies:* None (metrics collection infrastructure doesn't exist)

### Decision Path

##### Q1: Is there any tracking of RAG retrieval quality?
- [ ] NO → The system logs interaction telemetry (tokens, TPS, response time) to `memory_engine.telemetry` table. No tracking of which RAG results were used, how many chunks were injected, whether the LLM actually referenced them, or retrieval latency. The system knows how fast the LLM responded but not whether the retrieval was helpful.

##### Q2: What metrics should be tracked?
- [ ] A) **Retrieval precision** — How many injected chunks actually appear in the LLM's response
- [ ] B) **Retrieval latency** — Time spent in `is_ready()` + `encode()` + `index.search()` per query
- [ ] C) **Channel utilization** — How often each domain channel produces useful results
- [ ] D) **Fallback rate** — How often router falls back to default channel (confidence < threshold)

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Log RAG chunk count, channel name, and retrieval latency to telemetry table for every query. | Basic observability | Adds ~3 columns to telemetry |
| Smart Default | Same + log which chunks were selected (IDs) so offline analysis can correlate retrieval with response quality | Auditable | Storage grows with fragment IDs |
| Robust | Add `RAGEvaluator` as a background process that samples conversations and scores retrieval using LLM-as-judge | Continuous quality monitoring | Compute cost of LLM evaluation |
| Max Performance | Real-time retrieval quality scoring using cross-encoder reranker on retrieved chunks. Log scores. Auto-flag low-quality retrievals for index rebuild. | Self-healing quality pipeline | Cross-encoder inference cost |

### Decision Tree
```
[CURRENT TELEMETRY]
telemetry table:
├─→ tokens, tps, response_time, ttft        ← LLM metrics only
├─→ thinking_tokens, answer_tokens           ← LLM metrics only
└─→ cpu_percent, ram_percent, temperature    ← Hardware metrics only

[MISSING — RAG TELEMETRY]
✗ retrieval_count (chunks injected)
✗ retrieval_latency_ms
✗ channel_used (workspace/artificial/rag_docs)
✗ router_confidence
✗ chunk_ids (for offline analysis)
✗ response_referenced_rag (boolean, approximate)
```

### Builder vs Sceptic Debate Summary

**Builder:** "Start with the MVP — log chunk count, channel, and latency to telemetry table. That's ~5 extra lines in `_build_context` and gives us a baseline to track."
**Sceptic:** "Without knowing whether the LLM actually used the retrieved chunks, these metrics are vanity numbers. A system that retrieves 10 irrelevant chunks looks the same as one that retrieves 2 perfect ones. You need at minimum a response-referenced-RAG signal (e.g., substring overlap between chunks and response) for the metrics to be actionable."

---

## Gap 13: No Embedding Result Cache / Query Memoization

*Domains: Knowledge Retrieval, Performance*
*Severity: LOW*

*Upstream Dependencies:* `rag_sync.py:55-60`, `knowledge_router.py:124-131`
*Downstream Dependencies:* Query path performance

### Decision Path

##### Q1: Is the same query embedding recomputed?
- [ ] YES → Every call to `rag_sync.query()` at line 58 calls `self.model.encode([text])`. Even if the exact same query is made again (e.g., user re-asks "What was that thing about X?"), the embedding is recomputed. `SentenceTransformer.encode()` takes 20-100ms for MiniLM-L6 depending on hardware.

##### Q2: Is there a cache anywhere?
- [ ] NO → No query cache, no embedding cache, no result cache. The three KnowledgeRouter channels are independently loaded and queried — each computes its own embedding for the same query text.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Add `@lru_cache(maxsize=128)` style memoization to `encode()`. Same text → same embedding. | Simple, reduces repeated work | Memory grows with unique queries |
| Smart Default | TTL-based cache: cache embeddings for 5 min. Invalidate after new chunks added (embeddings shift). | Balances freshness and performance | Cache invalidation logic |
| Robust | Two-level cache: in-memory LRU for hot queries + disk-based SQLite cache for persistent query-embedding map. | Persists across sessions | Disk space for cache |
| Max Performance | Pre-compute embeddings for common queries during idle time. Proactive caching based on conversation context prediction. | Near-zero latency for predicted queries | Predictor model overhead |

### Decision Tree
```
[CURRENT — no cache]
query(text, k=3)
├─→ model.encode([text])    ← 20-100ms, repeated for same text
│   └─→ Same text in memory.rag.query() + router.query()
│       → 2-4 embeddings of identical text per user message ✗
├─→ index.search(emb, k)    ← FAISS search
└─→ return metadata[idx]

[MVP FIX]
query(text, k=3)
├─→ _embedding_cache = {}   ← session-scoped LRU
│   └─→ if text in cache: reuse embedding ✓
├─→ index.search(emb, k)
└─→ return metadata[idx]
```

### Builder vs Sceptic Debate Summary

**Builder:** "LRU cache on `encode()` is a 3-line decorator. Even with 128 entries, it covers 95% of reuse cases. This is free performance."
**Sceptic:** "The bigger waste is that each channel FAISS index is loaded from disk per query. Fixing Gap 9 (router instantiation per call) would save more time than caching embeddings. Cache is a bandaid; the architecture should share the embedding computation across the dual path."

---

## Gap 14: No Token Budget Management in RAG Context Assembly

*Domains: Context Window Management, Agent Coordination*
*Severity: HIGH*

*Upstream Dependencies:* `SessionManager._build_context` (`session_manager.py:48-80`)
*Downstream Dependencies:* `LLMEngine.context_window` (configurable, default 16384)

### Decision Path

##### Q1: What prevents RAG from overflowing the context window?
- [ ] ANSWER → Nothing. `_build_context` appends `doc_ctx`, `mem_ctx`, and `ka_ctx` to the prompt unconditionally. The system prompt + history + RAG context could exceed `context_window=16384`. No truncation, no token counting, no priority ordering of chunks.

##### Q2: What's the worst case?
- [ ] A) **3 channels × k=5 each** = up to 15 chunks, each 300+ chars (session_manager truncates ka_ctx to 300 chars per chunk at line 74). Total: ~4500 chars for ka_ctx alone.
- [ ] B) **Plus history context** — `HistoryManager.get_context()` can add significant history.
- [ ] C) **Total > 16384 tokens** → Ollama silently truncates or errors depending on model. Gemma-4 with 16K ctx will lose the tail of the prompt — potentially the most recent user message.

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Add `tiktoken` token counter. If total prompt exceeds `context_window * 0.7`, truncate RAG chunks from lowest channel priority: workspace → artificial → rag_docs. | Prevents overflow, preserves system prompt + history | Token count overhead per call |
| Smart Default | Dynamic budget: allocate 50% to history, 30% to RAG, 20% to system prompt. Within RAG, distribute proportionally by channel confidence score. | Fair allocation | Complexity in budget formulas |
| Robust | Use LLM-provided `num_ctx` parameter. Chunk prioritization by relevance score. Sliding window for history that respects RAG budget. | Production-grade | Most complex |
| Max Performance | Learned budget allocation: optimize via A/B testing which context mix produces best answer quality. | Data-driven | Requires evaluation infrastructure |

### Decision Tree
```
_build_context(user_input)
├─→ system_prompt (~100 tokens)
├─→ history_context (~? tokens — unbounded)
├─→ doc_ctx:  ~5 chunks × ~50 tokens = ~250 tokens
├─→ mem_ctx:  ~5 chunks × ~50 tokens = ~250 tokens
├─→ ka_ctx:   ~3 chunks × ~75 tokens = ~225 tokens (truncated to 300 chars)
└─→ TOTAL: system + history + ~725 tokens RAG
    └─→ [NO BUDGET CHECK]
        ├─→ < context_window (16384) → OK ✓
        └─→ ≥ context_window → silent truncation / error ✗
```

### Builder vs Sceptic Debate Summary

**Builder:** "Add a simple token counter with a 70% budget cap. If exceeded, trim RAG chunks starting from lowest priority. This is a well-known pattern in RAG systems."
**Sceptic:** "70% of context_window is still ~11K tokens. That's plenty. But the real issue is that there's no prioritization — all chunks are treated equally. A low-confidence chunk from a misclassified channel can squeeze out high-value history. Priority should be: recent user history > high-confidence RAG > older history > low-confidence RAG."

---

## Gap 15: No Cross-Channel Result Reranking or Dedup Merging

*Domains: Knowledge Retrieval, Agent Coordination*
*Severity: MEDIUM*

*Upstream Dependencies:* `KnowledgeRouter.query()` → 3 channel queries (`knowledge_router.py:124-131`)
*Downstream Dependencies:* `SessionManager._build_context` ka_ctx assembly

### Decision Path

##### Q1: How are multi-channel results combined?
- [ ] ANSWER → Blunt concatenation. `session_manager.py:69`: `ka_results, _, _ = router.query(user_input, k=3)` — each channel returns up to 3 results. `session_manager.py:71-74` appends each to `ka_ctx` with a `[BRIDGE: ROLE]` prefix. No dedup, no reranking, no relevance ordering. The 3 channels' results are simply concatenated in the order they were queried (dict iteration order).

##### Q2: Can the same chunk appear in multiple channels?
- [ ] YES → The three domain channels have separate FAISS indexes. If the same content was embedded into both `workspace_knowledge` and `rag_docs` (e.g., a book about software architecture), the same text fragment can be returned twice with different `role` metadata. The `seen_conv` dedup set catches exact content matches but only for conversation type (line 72 checks `if r.get("content", "") not in seen_conv`).

### 4 Implementation Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
|---------|---------------|---------------|-------------------|
| MVP | Add result dedup by content hash across channels. Order by channel priority: workspace_knowledge > knowledge_artificial > rag_docs. | Eliminates duplicates, predictable ordering | Minimal code change |
| Smart Default | Soft reranking: after dedup, average keyword score and embedding similarity for cross-channel results. Higher combined score = higher position. | Relevance-aware ordering | Requires keeping keyword scores per channel |
| Robust | Cross-encoder reranker: load lightweight reranker (e.g., `cross-encoder/ms-marco-MiniLM-L-6-v2`). Score all candidates, return top-k. | Best possible ordering | 10-50ms extra per query for reranker |
| Max Performance | Learned reranking: train domain-specific reranker on historical interaction feedback. | Optimal for this workload | Training data, MLOps pipeline |

### Decision Tree
```
router.query("What was the bug fix in session_manager?")
├─→ classify() → "workspace_knowledge" (confidence: 0.75)
├─→ query_channel(workspace_knowledge, k=3) → [A, B, C]
├─→ query_channel(knowledge_artificial, k=3) → [D, E, F]
└─→ query_channel(rag_docs, k=3) → [G, H, I]

[CURRENT BEHAVIOR]
ka_ctx = [A, B, C, D, E, F, G, H, I]
→ No ordering, no dedup, random channel interleaving

[WITH RERANKING]
→ dedup_by_hash([A,B,C,D,E,F,G,H,I])
→ rank_by_relevance([...], query)
→ ka_ctx = [F, C, A, H, ...]  // most relevant first, regardless of channel
```

### Builder vs Sceptic Debate Summary

**Builder:** "Dedup by content hash is quick and essential — there's no reason to show the same chunk twice. Order by the classified channel first, then others. Simple priority ordering."
**Sceptic:** "The real question is why we need per-channel FAISS indexes at all. If documents are already tagged by domain metadata, one unified index with a domain metadata filter would be faster, simpler, and naturally deduplicate. The per-channel architecture adds complexity without clear benefit, especially since the classification step is just keyword matching."

---

## Summary

### Gap Severity Distribution

| Severity | Count | Gaps |
|----------|-------|------|
| CRITICAL | 2 | #4 (no timeout), #7 (broken CLI tooling) |
| HIGH | 5 | #2 (dead code prompt), #3 (crash data loss), #5 (dual path), #10 (model path), #14 (no token budget) |
| MEDIUM | 6 | #1 (toggle not enforced), #6 (no dedup), #8 (no per-call params), #9 (router per-query), #11 (JSON fragility), #15 (no reranking) |
| LOW | 2 | #12 (no telemetry), #13 (no cache) |

### Seed Issues Coverage

| Seed Issue | Incorporated In |
|-----------|-----------------|
| 1. `GE_ENABLE_RAG` never checked | Gap 1 |
| 2. Router LLM prompt never invoked | Gap 2 |
| 3. `save_threshold=50` data loss | Gap 3 |
| 4. No timeout on `ollama.chat()` | Gap 4 |
| 5. Dual RAG path | Gap 5 |
| 6. Inconsistent k values | Gap 5 |
| 7. No chunk dedup | Gap 6 |
| 8. metadata_db hash dedup unwired | Gap 6 |
| 9. Stale `RAGManager` reference | Gap 7 |

### Quick-Win Fixes (MVP profile, <30 min each)

1. **RAGManager import fix** (Gap 7) — 5 min, unblocks benchmarking
2. **Dead code deletion** (Gap 2) — 2 min, clarifies intent
3. **Router session-scoping** (Gap 9) — 5 min, eliminates redundant IO
4. **Embedding cache** (Gap 13) — 5 min, reduces repeated computation
5. **Token budget check** (Gap 14) — 15 min, prevents context overflow
6. **JSON load error handling** (Gap 11) — 10 min, prevents crash on corruption
7. **Content hash dedup** (Gap 6) — 10 min, prevents duplicate chunks
8. **ThreadPoolExecutor timeout** (Gap 4) — 15 min, prevents infinite hangs
9. **RAG telemetry logging** (Gap 12) — 15 min, enables observability
10. **GE_ENABLE_RAG enforcement** (Gap 1) — 10 min, honors user config
