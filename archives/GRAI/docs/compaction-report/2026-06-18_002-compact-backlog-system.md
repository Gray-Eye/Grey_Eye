Goal
- Rewrite workspace backlog system with richer extraction, then simplify actor mapping per user feedback

Constraints & Preferences
- Backlog should be built from full task-completed document content (not just # 1-line:)
- Heading aliases for section parsing (## Decisions or ## Decision)
- script/-based approach for backlog maintenance (deterministic, idempotent)

Progress
Done
- Rewrote scripts/update-backlog.py — section parsing (## Decisions, ## Changes, ## Files Changed) with heading aliases
- Created scripts/actor_rules.json for external actor mapping (later removed)
- Created docs/plans/backlog-enhancement-plan.md
- Updated Active/AGENTS.md with Backlog Maintenance + Compaction Logging conventions
- Sharpened all Next_build.txt tasks via pimp-my-task subagent
- Removed actor_rules.json and map_actor() logic per user feedback (simplified: actor = project name)
- Simplified table to 5 columns: # | Date | Actor | Summary | Decisions | Deliverables
- Simplified Per-Project Summary to Project | Entries
- Regenerated docs/BACKLOG.md

In Progress
- (none)

Blocked
- (none)

Key Decisions
- Actor = project name directly; no separate actor layer needed
- Section parsing uses heading aliases with case-insensitive match
- Table separator fix: newline after header row prevents leakage into decisions column
- Compaction report naming: separate counter (002-compact-)

Next Steps
- Run backlogged workspace tasks from Next_build.txt: governance/ folder, ADR, then GE_light → superclean → Blue Bet

Critical Context
- Backlog: 15 entries, auto-generated, idempotent regeneration
- Script: python scripts/update-backlog.py from Active/ to refresh
- BACKLOG.md is auto-generated — never edit manually

Relevant Files
- Active/scripts/update-backlog.py — rewritten
- Active/scripts/actor_rules.json — deleted
- Active/docs/BACKLOG.md — regenerated
- Active/docs/plans/backlog-enhancement-plan.md — new
- Active/AGENTS.md — updated conventions
- Active/Next_build.txt — sharpened tasks
- Active/docs/compaction-report/002-compact-backlog-system.md — this report
