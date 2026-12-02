# 1-line: Cleaned opencode.json instructions (14→2), established compaction-report convention, deleted confusing root/ directory.

## State Before
- `opencode.json` had 14 instruction references: 7 exist, 7 broken. All 14 loaded every session (~14K tokens).
- `Active/root/` was used for compaction reports but user found name confusing.
- No documented convention for compaction reports.

## Goal
- Fix skill loading to only load what's needed every session.
- Rename `root/` to `compaction-report/` with separate counter namespace.
- Document conventions so agents self-enforce.

## Changes

### `~/.opencode/opencode.json`
- `instructions` reduced from 14 → 2 items (`AGENTS.md`, `instructions/INSTRUCTIONS.md`)
- Removed: 7 broken references (`CONTRIBUTING.md`, `security-review`, `coding-standards`, `frontend-patterns`, `frontend-slides`, `backend-patterns`, `api-design`)
- Removed: 5 redundant skill refs (`tdd-workflow`, `e2e-testing`, `verification-loop`, `strategic-compact`, `eval-harness`) — these load on-demand via `skills.paths` instead

### `~/.opencode/AGENTS.md` (Layer 0)
- Added **Compaction logging** convention (separate counter)
- Added **Skill loading** convention (on-demand via `skills.paths`, only AGENTS.md + INSTRUCTIONS.md in instructions)

### `Active/AGENTS.md` (Layer 1)
- Added **Compaction Logging** section to Session Protocol
- Added **Key Directories** table showing both `task-completed/` and `compaction-report/`

### `Active/compaction-report/`
- Created with existing compaction report: `2026-06-18_001-compact-opencode-config-audit.md`

### `Active/root/`
- Deleted (empty, confusing name)

## Decisions
1. Separate counter for compaction reports (`001-compact-` vs `001-task-`) to avoid namespace collisions
2. Same `# 1-line:` format as task logs for quick scanning
3. 5 valid skills moved from always-loaded → on-demand, saving ~11K tokens/session

## State After
- `opencode.json` instructions clean: 2 entries, all exist on disk
- Skills load on-demand via `skills.paths`
- Compaction-report convention documented in both Layer 0 and Layer 1
- `root/` removed, `compaction-report/` created

## Follow-ups
- (none)
