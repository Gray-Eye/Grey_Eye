# 1-line: Ollama fallback + offline CLI mode + RAG awareness + fixed stream_handler crash — 4 files modified, 366 tests pass, 88% coverage

## Task
Stream 1: Graceful degradation — Ollama retry + offline CLI + RAG readiness messages + stream_handler metrics fix

## Date
2026-07-04

## State Before
- `llm_engine.py`: bare `ollama.list()` call with no timeout; `chat()` non-streaming path could crash
- `session_manager.py`: `sys.exit(1)` when Ollama unreachable; no offline mode; no RAG readiness warning
- `stream_handler.py`: bare `except Exception` at line 56 left `metrics` dict uninitialized on crash, corrupting downstream code
- `rag_sync.py`: `is_ready()` returned `False` silently with no explanation

## Changes
- **`llm_engine.py`**: Added `timeout` param (default 5s) to `__init__`; `get_status()` wraps `ollama.list()` in `concurrent.futures.ThreadPoolExecutor` with timeout; `chat()` returns error dict instead of crashing
- **`session_manager.py`**: `_ensure_model_ready()` retries 3x with 2s backoff then enters offline CLI mode; added `_offline_poll_ollama()` background thread (30s interval); `run()` REPL handles commands in offline mode; `_build_context()` prints RAG warning once per session via `get_ready_message()`
- **`stream_handler.py`**: On streaming failure, sets default metrics values (tokens=0, ttft=0, etc.) and returns partial content
- **`rag_sync.py`**: Added `get_ready_message()` returning human-readable reason when not ready

## Tests
- 104 targeted tests added across 4 test files
- All 366 tests in full suite pass
- Coverage: 88% overall (all modified modules at 96-100%)

## Decisions
- Offline mode is a limited CLI: only `/commands` work, non-command text gets "Ollama is offline" message
- Background polling is a daemon thread (doesn't block shutdown)
- RAG warning shown once per session, not every turn

## State After
- GE_light survives Ollama downtime gracefully with full CLI mode
- Stream crashes no longer corrupt metrics dict
- RAG unavailability is explained to user

## Follow-ups
- (none for this stream)

## Subagent Transcript
NOTE: Subagent was launched with `subagent_type: tdd-guide` and returned summary inline. Full transcript not captured — see TODO: `transcript-subagent-tdd-guide.md` for the procedure fix.
