# 1-line: Created governance/ folder with ADR templates, converted backlog to user-story format, aligned compaction reports
# User Story: As workspace tooling, I want to establish governance templates and convert the backlog to user-stories so that workspace decisions are documented and backlog entries describe intent not just actions

**Date:** 2026-06-18
**Task:** Workspace governance setup

## User Story
**Role:** workspace tooling
**Action:** Create governance templates and convert backlog to user-story format
**Benefit:** Workspace decisions are documented, backlog entries describe intent not just actions

## State before
- No `governance/` folder existed
- BACKLOG.md used summary-only format (no user stories)
- task-completed TEMPLATE.md didn't exist at workspace level
- superclean TEMPLATE.md didn't have User Story field
- Three compaction reports used inconsistent format (not aligned with `compaction_base.md`)

## Goal
- Create governance folder with ADR + proposal templates and seed ADR
- Convert backlog to user-story format by updating script + template
- Align all existing compaction reports to `compaction_base.md` baseline

## Changes
- `governance/ADR-template.md` — created ADR template (Status, Context, Decision, Alternatives, Consequences, Compliance)
- `governance/proposal-template.md` — created proposal template (Problem, Solution, Affected Projects, Impact, Decision)
- `governance/ADR-001-workspace-layer-protocol.md` — seed ADR documenting three-layer architecture
- `docs/task-completed/TEMPLATE.md` — new workspace-level master template with User Story field
- `superclean/task-completed/TEMPLATE.md` — added User Story field + reference to workspace master
- `scripts/update-backlog.py` — added `extract_user_story()`, User Story column between Actor and Summary
- `docs/BACKLOG.md` — regenerated, all 15 entries now have user stories
- `superclean/compaction-report/2026-06-18_001-compact-setup-and-push.md` — aligned to compaction_base.md format
- `docs/compaction-report/2026-06-18_001-compact-opencode-config-audit.md` — aligned to compaction_base.md format
- `docs/compaction-report/2026-06-18_002-compact-backlog-system.md` — aligned to compaction_base.md format
- `Next_build.txt` — marked governance + backlog tasks as done

## Decisions
- User Story column placed between Actor and Summary in backlog table
- Fallback generation: `"As a {actor}, I want {1-line summary}"` when no explicit `# User Story:` line exists
- Compaction report base format: Goal → Constraints → Progress → Decisions → Next → Critical → Files

## State after
- `Active/governance/` exists with 3 files
- `Active/docs/task-completed/TEMPLATE.md` exists with User Story field
- BACKLOG.md has 6 columns: # | Date | Actor | User Story | Decisions | Deliverables
- All 3 compaction reports follow `compaction_base.md` format
- 15 backlog entries display fallback-generated user stories

## Follow-ups
- [ ] Review and improve user stories that are awkward (e.g., entry 12 "As a docs, I want compaction Report")
- [ ] Add explicit `# User Story:` lines to existing task-completed files over time

## Commands
- `python scripts/update-backlog.py` — regenerate backlog

## Skills
- planner — governance task planning
