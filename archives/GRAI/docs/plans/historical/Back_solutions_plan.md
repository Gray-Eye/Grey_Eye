BACKUP_SOLUTIONS WHEN MAX USAGE REACH :

Final Plan to Present (Plan Mode)
What I Found (Read-Only Analysis)
Ollama cloud API key :
- Works for: gemma3:4b, ministral-3:3b (free, no rate limit info yet)
- Requires subscription: gemini-3-flash-preview, larger models
- Free models have "light usage" limits per Ollama's pricing page
Gemini API key (fallback):
- Free tier models: gemini-2.5-flash, gemini-3.1-flash-lite, gemini-2.5-flash-lite, Gemma 4
- gemini-3.5-flash exists but returns 503 (overloaded right now)
- gemini-3-flash-preview empty result
- Free tier: 10 RPM Flash, 1,500 RPD, no card required
Local Ollama (always available, no key):
- 8 models already installed including gemma-4-e2b-it, qwen3.5:9b
Plan to Execute (when you switch to build mode)
Phase A: Verify Ollama cloud free usage limits (1 subagent)
- Run 10-20 Graphify extraction calls against Blue Bet
- Track which calls hit 429 (rate limit) or 402 (quota)
- If free tier holds → continue with Ollama cloud
- If hitting limits → switch to Gemini API key (next phase)
Phase B: Re-run Graphify Blue Bet with confirmed backend
- Backend: Ollama cloud (gemma3:4b or ministral-3:3b) OR Gemini API
- Model choice based on Phase A result
- Command: graphify extract . --force --backend ollama --model gemma3:4b --token-budget 2000 (or --backend gemini --model gemini-2.5-flash)
- Output: same Blue Bet/graphify-out/ but with semantic doc/image entities this time
Phase C: Complete partial job-finder ponytail PoC (1 subagent)
- Run python ponytails/job-finder/check_all.py to verify the 16 rewritten files import
- Run actual equivalence tests against standard/ versions
- Generate ponytails/job-finder/validation/reports/equivalence-report.md
- Write task-completed/2026-06-18_002-ponytail-jobfinder-poc.md
Phase D: Recreate missing parent research docs (1 subagent)
- graphify/research/blue-bet-poc.md (was deleted)
- ponytail/research/ponytail-capabilities.md (was deleted)
- ponytail/research/repo-scope.md (was deleted)
- ponytail/strategy.md updates if needed
Order
Phase A → B (depending on A result) → C → D
Phases C and D can run in parallel with B since they don't depend on Graphify.
Risks
- Ollama cloud free tier limits unknown — Phase A will reveal them
- Gemini 3.5 Flash currently overloaded — fall back to 2.5 Flash
- Job-finder ponytail partial work may not import — need to verify with check_all.py first
Estimated Time
- Phase A: 10-20 min (10-20 API calls × ~2-5s each)
- Phase B: 30-60 min (full graph build + review)
- Phase C: 30-60 min (validation + report)
- Phase D: 15-30 min (recapture docs)
- Total: ~1.5-2.5 hours parallel work
This is the plan. Approve and switch to build mode to proceed?
▣  Plan · minimax-m3:cloud · 22m 11s
Store this final plan you presented in /docs 
Phase D : I moved the folders of pony and graph in /governance.

Confirm backend : ollama cloud first. Be careful to chose ollama cloud and not ollama. As they provide a separate offer (I think, verify please). Once I'll know limits and abilities of each provider, I'll chose when use who
Understood — Plan Mode is active, so I cannot make any edits. Let me first verify the critical thing you mentioned: Ollama Cloud vs local Ollama are indeed separate services (this is the "be careful" part). Then I'll present a refined plan based on the governance folder relocation.