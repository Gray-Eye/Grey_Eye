# Track A — Session Dump Pipeline

Build the session dump pipeline: verify existing dumps, auto-dump every session, import OpenCode transcripts.

## Phase A0 — Verify Existing Dumps

Read 3-5 sample rows from `session_dumps` table in `ge_memory.db` (SELECT only) to confirm content is genuine OpenCode transcripts, not placeholders. Report format and accuracy.

## Phase A1 — Auto-Dump on Session End

**File:** `ge_core/session_manager.py`

- Add `self.memory.dump_session(...)` call in `_cleanup()` before `end_session()`
- Collect: `agent = "GE"`, `session_id` from `self.session_id`, `date = datetime.now()`, `full_content` = assembled conversation history, `source = "auto"`
- Conversation history available from `self.history.get_all()` or similar

## Phase A2 — `/sessions` CLI Command

**File:** `ge_core/command_processor.py`

- Add `cmd_sessions(args)` handler
- Lists recent session dumps: id, agent, date, content length
- Pagination: `/sessions` (last 10), `/sessions --all`, `/sessions --agent opencode`
- Respects PII masking (content is already masked if enabled)

## Phase A3 — `tools/bronze_to_ge.py` (New)

Import OpenCode transcript files into GE's `session_dumps` table.

```bash
python tools/bronze_to_ge.py --file path/to/transcript.md
python tools/bronze_to_ge.py --dir Active/transcripts/
```

- Parse transcript files with agent name, date metadata
- Handle 200K+ token files:
  - Truncate to `config.context_window` (default 16384) with warning
  - Or split into `part_1`, `part_2` etc. with `session_id` suffix
- `source = "import"` for provenance

## Constraints

- **Sacred brain**: `ge_memory.db` is SELECT-only for verification; writes only through existing `dump_session()` method
- **PII masking**: already handled by `memory_engine.py` (opt-in)
- **Context window**: imported content must not exceed LLM context limit
