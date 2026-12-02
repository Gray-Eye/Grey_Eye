# Brain Protection Rules

**Governance Document** — not an execution plan.

**Last updated:** 2026-06-20

---

These rules are ABSOLUTE. Every agent operating in this workspace MUST follow them.

## Rule 1: The Brain is Sacred
- `data/memory/ge_memory.db` is NEVER deleted, modified, or touched by any agent
- No security scan, no cleanup script, no test ever reads or writes this file
- This rule is absolute — any subagent that violates it is incorrect

## Rule 2: Security Scans Skip data/
- `data/` is gitignored, session-generated, never pushed
- Security scan checklist explicitly states: "SKIP data/*.db — brain protection"
- Only verify that `.gitignore` and `.gitkeep` exist

## Rule 3: Backup Before Every Session
- `backup_brain.py` runs automatically on `main.py` startup
- Saves to `ponytail/backups/ge_memory/ge_memory_<timestamp>.db`
- Prune keeps last 3 snapshots
- Manual restore available: `python tools/backup_brain.py restore <tag>`

---

*This is a governance document, not an execution plan. Last updated 2026-06-20.*
