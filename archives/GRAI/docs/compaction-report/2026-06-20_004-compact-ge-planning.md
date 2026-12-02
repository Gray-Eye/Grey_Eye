# 1-line: Context window planning for GE memory injection — why 4096 is wrong, iterative 16K→32K→65K strategy with hardware monitoring

## Context Window Analysis — GE_light Ponytail

### Current State

| Parameter | Value | Where Set |
|-----------|-------|-----------|
| `num_ctx` | **4096** tokens | Modelfile (`GE_light/models/gemma-4-E2B-it/Modelfile`) |
| `context_window` default | **4096** | `ge_core/config.py` (GEConfig) + `ge_core/llm_engine.py` (LLMEngine.__init__) |
| Env override | `GE_CONTEXT_WINDOW` | env var, default 4096 |

### Model's True Capacity

| Model | Arch | Native Context | Current Override | Utilization |
|-------|------|---------------|------------------|-------------|
| **gemma-4-e2b-it** | gemma4 | **131,072** | 4,096 | **3.1%** |
| phi3 | phi3 | 131,072 | (none) | — |
| qwen3.5:9b | qwen35 | **262,144** | (none) | — |
| gemma4 | gemma4 | 131,072 | (none) | — |

The primary GE model, **gemma-4-e2b-it** (4.6B params, Q4_K_M), has a native 131K context. The `num_ctx=4096` override is using only **3.1%** of its capacity.

### Why 4096 Is a Bottleneck

For the memory injection task (feeding full session transcript to GE):

| Component | Token Cost at 4096 | Token Cost at 16384 |
|-----------|-------------------|---------------------|
| System prompt + personality | ~200 | ~200 |
| RAG context (k=5 chunks @ ~300t) | ~1,500 | ~1,500 |
| History (15 messages avg ~100t) | ~1,500 | ~1,500 |
| **Session transcript** | **cannot fit** | **~4,000** |
| User input | ~100-500 | ~100-500 |
| Remaining for model response | **~400-800** | **~9,000** |

At 4096: the session transcript physically cannot be injected. The model spends 90%+ of context on system overhead and history, leaving nearly zero room for a meaningful response.

At 16384: comfortable fit for full session + RAG + history, with copious room for GE's response.

### Iterative Strategy (Safe by Monitoring)

```
Start:   16,384 → run sandbox session (10 turns), measure:
                  - TTFT, tokens/sec, RAM usage (Ollama), CPU% → log all
                  - if any metric approaches 90% load → STOP, revert

Next:    32,768 → same monitoring, same gate
                  - 25% of native max, still very conservative

Target:  65,536 → half native context (131K/2)
                  - only if 32K run shows <70% load on all metrics

Stop:    Never exceed 90% on any resource.
```

### KV Cache Memory Estimates

| Context | KV Cache (4.6B FP16) | As % of Model Weights (3.5GB) |
|---------|----------------------|-------------------------------|
| 4,096 | ~8 MB | 0.2% |
| 16,384 | ~32 MB | 0.9% |
| 32,768 | ~64 MB | 1.8% |
| 65,536 | ~128 MB | 3.6% |

These are negligible relative to the 3.5GB model weights. The primary cost is prompt processing time, which scales linearly with token count — but at 16K, this adds ~2-4% to TTFT, barely perceptible.

### Chunking Strategy for Session Documents

Current DocLoader: `chunk_size=1000, chunk_overlap=200` (uniform for all formats).

Session document (~3000-5000 tokens ≈ 8000-13000 chars):
- At 1000/200: ~10-14 chunks
- Retrieval `k=5` gives good coverage
- Text/md should use smaller chunks for denser content

**Change**: Add per-format chunk sizes matching standard version (text/md: 512/50).

### RAG Sync

The `rag_sync.py` module (RAGSync class) handles FAISS indexing with `all-MiniLM-L6-v2` (384-dim embeddings, IndexFlatL2). Session document chunks will be indexed via direct API call (equivalent to `rag.py build` flow):
1. Load session doc → DocLoader.chunk()
2. Encode each chunk → embedding
3. Add to FAISS index + metadata
4. Query with `k=5` during GE session

## Key Decisions

1. **Start at 16384** — conservative 4x bump, zero hardware risk
2. **Iterate up** — monitor at each step before bumping
3. **Never exceed 90% resource usage** — hard gate
4. **DocLoader gets per-format chunk sizes** — matching standard version for cleaner retrieval
5. **Modelfile + config.py + llm_engine.py** — all three must be in sync
6. **Subagent transcript rule** — subagents must return full reasoning, not summaries, to build better memory documents

## Files Changed

- `Active/GE_light/models/gemma-4-E2B-it/Modelfile` — `num_ctx 4096` → `16384`
- `Active/ponytails/GE_light/ponytail/ge_core/config.py` — default + env fallback → `16384`
- `Active/ponytails/GE_light/ponytail/ge_core/llm_engine.py` — `__init__` default → `16384`
- `Active/ponytails/GE_light/ponytail/ge_utils/doc_loader.py` — add per-format chunk sizes
- `Active/AGENTS.md` — add subagent transcript rule
- `Active/Next_build.txt` — updated task queue
