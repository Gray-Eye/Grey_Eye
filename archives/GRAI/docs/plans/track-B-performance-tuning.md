# Track B — Performance Tuning Cycle

Iterative improvement loop: identify issue from real GE usage → code fix → verify by talking to GE → repeat.

## Round B1 — Lazy-Load SentenceTransformer

**Goal:** Eliminate "Loading weights" text visible at startup.

**Root cause:** `RAGSync.__init__()` line 27 eagerly loads `SentenceTransformer()` which takes ~2-5s and prints "Loading weights" via `huggingface_hub`/`transformers`.

**File:** `ge_core/rag_sync.py`

- Change `__init__` to store `self._model = None` instead of calling `SentenceTransformer()`
- Add `_ensure_model()` private method that loads the model once on first call
- Call `_ensure_model()` at the start of `encode()` (first encode triggers load, subsequent calls use cached model)
- Update `is_ready()`: if `self._model is None`, return False
- Update `get_ready_message()`: if model not loaded, return "Embedding model not loaded yet — will load on first query"

**Impact:** Eliminates ~2-5s startup delay. First RAG query pays the load cost instead. "Loading weights" moves from startup to first `/recall` or RAG query.

## Round B2 — Parallelize RAG + KnowledgeRouter

**Goal:** Cut ~200-800ms from every TTFT.

**Root cause:** In `session_manager._build_context()`, RAG query (line 130) and KnowledgeRouter query (line 143) run **sequentially**, both doing full SentenceTransformer encodes.

**File:** `ge_core/session_manager.py`

- Import `concurrent.futures.ThreadPoolExecutor`
- Wrap the two query blocks:
```python
with ThreadPoolExecutor(max_workers=2) as ex:
    rag_future = ex.submit(_run_rag_query, user_input, ...)
    kr_future = ex.submit(_run_kr_query, user_input, ...)
    rag_results = rag_future.result()
    kr_results = kr_future.result()
```
- Keep all existing logic: RAG context injection, KnowledgeRouter classification
- Fallback: if either future times out or errors, default to empty results

**Impact:** Query time becomes `max(RAG, KR)` instead of `RAG + KR`. Each is ~100-400ms, so TTFT improves by ~100-400ms.

## Round B3 — Single Embed for Both Queries

**Goal:** Further cut TTFT by eliminating duplicate SentenceTransformer encode.

**Root cause:** Round B2 parallelizes the calls but both still run separate `SentenceTransformer.encode()` on the same query text.

**File:** `ge_core/session_manager.py` + `ge_core/knowledge_router.py`

- Extract the embedding vector from the RAG query (cache the SentenceTransformer encode output)
- Pass the cached embedding to KnowledgeRouter instead of re-encoding
- Modify `knowledge_router.query()` to accept an optional `embedding` parameter
- If embedding is provided, skip the internal encode; compute FAISS search directly

**Impact:** Single embed call instead of two. Saves another ~100-400ms.

## Round B4 — Thinking Token Count Fix

**File:** `ge_utils/stream_handler.py`

- Current: `think_tok = int(msg_count * tlen / total_chars)` — linear character approximation, inaccurate
- Fix: Use Ollama's `eval_count` from the response directly, or count tokens properly
- Store per-section character counts (thinking vs answer) separately
- Only fall back to character approximation if Ollama doesn't provide eval_count

## Round B5 — Streaming Timeout / Watchdog

**File:** `ge_utils/stream_handler.py`

- If Ollama stalls mid-stream, the `for chunk in engine.chat(...)` loop hangs indefinitely
- Add `stream_timeout` parameter (default 60s)
- Use a watchdog thread or generator timeout wrapper to raise on stall
- On timeout: return partial content with error message

## Round B6 — Per-Chunk Flush

**File:** `ge_utils/stream_handler.py`

- Current: `print(c, end="", flush=True)` flushes stdout after EVERY character
- Change to flush per-chunk instead: accumulate characters and flush once per chunk
- Preserves real-time feel (chunks arrive at ~10-50ms intervals) while reducing I/O

## Execution

1. Round 1 (lazy-load) → start GE, verify "Loading weights" gone
2. Round 2 (parallelize) → compare TTFT before/after with timing
3. Round 3 (single embed) → further TTFT benchmark
4. Spend 2-3 LLM conversations spotting next issues → code → repeat
