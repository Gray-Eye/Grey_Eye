# Track C — Data Explorator

SQL queries and dashboard on Grey Eye databases. Read-only analytics without touching the sacred brain.

## Phase C1 — Wire Up `ge_info_log.db`

**Goal:** Make the existing `event_logs` table actually receive data (currently empty).

**File:** `ge_utils/logger.py` + `ge_core/config.py`

- Create a `StructuredLogger` class that wraps Python logging and writes to `ge_info_log.db`
- Add `event_logs` insert on:
  - Session start/end
  - Errors and warnings in `llm_engine.py`, `session_manager.py`, `rag_sync.py`
  - Model transitions (model loaded, model unloaded, Ollama status changes)
  - Commands executed
- Use `concurrent.futures.ThreadPoolExecutor` for non-blocking DB writes (don't block the main thread on I/O)
- Add `GE_INFO_LOG` config toggle (default True)

## Phase C2 — `/sql` CLI Command

**Goal:** Run ad-hoc SQL queries from inside GE.

**File:** `ge_core/command_processor.py`

```python
def cmd_sql(args):
    """Run a SQL SELECT query on a Grey Eye database."""
```

- Only SELECT queries allowed (whitelist: query.lower().startswith("select"))
- Only known databases: `metadata.db`, `ge_info_log.db` (not `ge_memory.db`)
- Validate table names against known schemas to prevent probing
- Return formatted table via `tabulate` or simple column alignment
- Limit to 50 rows by default, configurable with `--limit`
- Timeout: 5s maximum query execution

**Examples:**
```
/sql SELECT count(*) FROM chunks_workspace_knowledge
/sql SELECT name, speaker_type FROM speakers
/sql SELECT level, count(*) FROM event_logs GROUP BY level
```

## Phase C3 — Pre-Built Analytics Commands

**File:** `ge_core/command_processor.py`

- `/db-stats` — Row counts per table across all databases
- `/speaker-stats` — Chunks per speaker, activity by day
- `/channel-stats` — Per-channel chunk counts, ingestion dates, source file breakdown
- `/performance` — CPU/RAM/temp trends from `hardware_performance` table in `ge_memory.db`

## Phase C4 — Structured Logger Integration

**File:** All `ge_core/` and `ge_utils/` modules

- Replace bare `print()` and `logger.info/warning/error` with structured logger calls
- Each call records: timestamp, level, module, function, line number, human-readable message
- Non-blocking: writes queued and flushed in background thread

## Constraints

- **Sacred brain**: `ge_memory.db` is never queried by `/sql` (only by specific pre-built commands like `/performance`)
- **Read-only**: `/sql` rejects any non-SELECT statement
- **SQL injection**: table name validation + SELECT-only whitelist
- **Performance**: queries have 5s timeout; large tables use LIMIT
