# 1-line: Confirmed Layer 0 AGENTS.md is loaded, updated both Layer 0 + Layer 1 project maps with job-finder

## Task
AGENTS.md audit — confirm Layer 0 loading, update guiding docs.

## Date
2026-06-18

## State Before
- `~/.opencode/AGENTS.md` listed 4 projects, missing `job-finder`
- `Active/AGENTS.md` listed 4 projects, missing `job-finder`
- `opencode.json` had 7 broken instruction references (CONTRIBUTING.md missing, 6 skills missing)

## Goal
1. Confirm `~/.opencode/AGENTS.md` is correctly loaded at OpenCode launch
2. Update all AGENTS.md files to include `job-finder`

## Changes

### `~/.opencode/AGENTS.md` (Layer 0)
- Added `job-finder` row to project map table

### `Active/AGENTS.md` (Layer 1)
- Added `job-finder` row to project map table

## Decisions
1. **Not touching `opencode.json`** — 7 broken references remain as-is per user instruction
2. **Not using better approach** — skills still loaded as instructions (every session) rather than on-demand via skills.paths. This means `tdd-workflow`, `e2e-testing`, `verification-loop`, `strategic-compact`, `eval-harness` all load every session regardless of project relevance
3. **Compact report** written to `Active/root/compaction-report/`

## State After
- Both AGENTS.md files include all 5 projects: Blue Bet, GE_light, superclean, project-0, job-finder
- Layer 0 loading confirmed working
- Compaction report saved for next session

## Follow-ups
- [ ] Consider moving skills from `instructions` to `skills.paths` for token efficiency
- [ ] Remove `CONTRIBUTING.md` and 6 missing skills from `opencode.json` instructions
