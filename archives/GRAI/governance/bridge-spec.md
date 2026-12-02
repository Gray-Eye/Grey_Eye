# OpenCode ↔ GE Bridge Specification

**Part of:** Grey Eye Governance
**Status:** Not implemented (specification only)
**Last updated:** 2026-06-20

---

## Purpose

Bridge OpenCode session outputs into GE's memory so GE can recall what happened in OpenCode sessions.

## Data Flow

```
OpenCode session
  → writes task-completed/*.md, code changes, session artifacts
  → opencode_bridge.py reads artifacts
  → formats as structured JSON
  → writes to ponytail/data/knowledge_artificial/
  → index_knowledge_artificial.py rebuilds FAISS index
  → GE recalls data on /recall queries
```

## Bridge Scripts (to build)

### `scripts/opencode_bridge.py`
- Reads a task-completed/ file and optional session artifacts
- Formats as structured JSON with source, session_id, type, agent, project, timestamp, content, tags
- Writes to `ponytail/data/knowledge_artificial/`

### `scripts/index_knowledge_artificial.py`
- Uses GE's RAGSync class to rebuild FAISS index for knowledge_artificial channel
- Called after bridge writes data

## Data Format

```json
{
  "source": "opencode",
  "session_id": "2026-06-20_001",
  "type": "task_completed",
  "agent": "planner",
  "project": "GE_light",
  "timestamp": 1700000000.0,
  "content": "Full structured task summary...",
  "tags": ["governance", "bridge"]
}
```

## Future: The Governor

A session runner agent that:
1. Hooks into every subagent session
2. Captures raw data (tool calls, decisions, errors)
3. Feeds structured data to GE via the bridge
4. GE cleans and stores as structured memory

## Routing

GE's `knowledge_router.py` already routes "opencode", "session transcript", "feeding" keywords to `knowledge_artificial` channel. Bridge data will be automatically classified.
