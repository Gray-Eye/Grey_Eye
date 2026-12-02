# 1-line: Added input sanitization to session_manager.py — 5 blocked patterns, truncation, control char strip, 20 tests pass

## Task
Stream 2: Prompt injection protection — input sanitization boundary in session_manager.py

## Date
2026-07-04

## State Before
- `session_manager.py`: user input flowed directly into LLM context with no sanitization
- `config.py`: no `max_input_length` field; no `BLOCKED_PATTERNS`
- Crafted input could inject `</think>`, `<system>`, `ignore previous instructions` into system prompt

## Changes
- **`config.py`**: Added `BLOCKED_PATTERNS` tuple (5 hardcoded patterns); added `max_input_length: int = 4096` field; updated `from_env()` and `to_env_file()`
- **`session_manager.py`**: Added `_sanitize_input()` — strips null bytes, control chars (except \t\n\r), 5 injection patterns (case-insensitive), truncates to max_input_length with warning, validates UTF-8. Called in both `_build_context()` and `run()`.

## Tests
- 20 new tests in `test_session_manager.py`: `TestSanitizeInput` (15), `TestSanitizeInBuildContext` (2), `TestSanitizeInRun` (2)
- All 20 pass; config tests 20/20; session manager tests 39/40 (1 pre-existing offline mode failure)
- Coverage: config.py 100%, session_manager.py 96%

## Decisions
- `BLOCKED_PATTERNS` is a module-level constant (not config file) — hardcoded for safety
- PII masking is a separate feature (Stream 3) — sanitization doesn't touch PII
- Personality/prompts in `personality.py` left untouched

## State After
- Every user input is sanitized before reaching LLM context or session history
- Inputs >4096 chars are truncated with a user warning
- Injection patterns like `</think>` and `ignore previous instructions` are stripped

## Follow-ups
- (none for this stream)

## Subagent Transcript
NOTE: Subagent returned summary inline. Full transcript not saved — see procedure fix.
