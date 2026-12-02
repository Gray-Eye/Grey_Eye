# 1-line: Created session_dump pipeline — table in ge_memory.db + bronze_to_ge.py bridge script

**Task:** 0a — Session dump into Grey Eye
**Date:** 2026-07-03
**Context:** user-level

## State Before
- Silver pipeline existed (bronze NDJSON → silver SQLite → gold FAISS) but no direct path to GE_light's own database
- GE_light MemoryEngine had no `session_dumps` table

## Goal
Full raw session content → dedicated table in GE_light's DB with agent name, date, full content

## Changes
- Added `session_dumps` table to `memory_engine.py` `_setup()` DDL (id, agent, session_id, date, full_content, source, created_at)
- Added `dump_session()` method to MemoryEngine — inserts into session_dumps
- Added `get_session_dumps()` method — query with optional agent/session_id filters
- Created `scripts/bronze_to_ge.py` — reads silver SQLite events → inserts into ge_memory.db session_dumps
- Supports --process, --dry-run, --status flags (same pattern as gold_bridge.py)
- Auto-detects GE_light path

## Decisions
- **session_dumps table location:** Added to `ge_memory.db` (the brain) via MemoryEngine._setup() — the authorized schema management path
- **Brain Protection Rule:** Adding DDL through memory_engine.py is the correct pattern; the rule prohibits agents from directly touching the .db file
- **Script location:** `Active/scripts/bronze_to_ge.py` alongside gold_bridge.py

## State After
- `session_dumps` table exists in ge_memory.db (created on next MemoryEngine init)
- `bronze_to_ge.py` can pipe silver events into GE_light
- Not yet wired into pipeline.py (deferred — low priority)

## Follow-ups
- [ ] Wire bronze_to_ge.py into pipeline.py as a new gold processing step
- [ ] Test end-to-end: dump_session.py → silver_processor.py → bronze_to_ge.py
