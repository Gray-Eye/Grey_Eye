# 1-line: Created `Active/fallback/auto-connect.ps1` — 5-tier auto-connect PowerShell script with mock mode and logging

## What & Why
Task 4 from Next_build.txt — write the auto-connect PowerShell script for the backup & fallback access solution. The script tests 5 provider tiers in priority order (Zen OpenCode Free → Ollama Cloud → Gemini → OpenRouter free → Ollama Local), selects the first available one, sets env vars, and applies the agentic-code persona when falling back to Ollama Local.

## Changes
| File | Action | Purpose |
|------|--------|---------|
| `Active/fallback/auto-connect.ps1` | +Created | Auto-connect script with 5-tier fallback, mock mode, logging |

## Design Decisions
- **Provider URLs and keys** taken from `Provider_API.txt` and `ollama_API_key.sh`
- **-Mock switch**: simulates all tiers available (selects tier 1)
- **-MockFailUpTo N**: simulates tiers 1-N as unreachable, enabling full fallback chain testing without real network calls
- **Env vars set** at Process scope: API key + base URL for each provider
- **Tier 5 persona**: sets `OLLAMA_PERSONA=agentic-code` env var when Ollama Local is selected
- **Logging**: `connect.log` in the same dir, all attempts timestamped

## Verification
- `-Mock` → selects Tier 1 (Zen OpenCode Free) ✅
- `-MockFailUpTo 3` → selects Tier 4 (OpenRouter Free) ✅
- `-MockFailUpTo 4` → selects Tier 5 (Ollama Local) with persona ✅
- `-MockFailUpTo 5` → exits with error, all tiers unreachable ✅
- Log file `connect.log` written correctly with all sessions ✅
