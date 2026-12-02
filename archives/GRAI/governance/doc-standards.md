# Document Standards

**Part of:** Grey Eye Governance

---

## How We Write Agent-Facing Documents

### File Naming

| Level | Format | Rules | Examples |
|-------|--------|-------|----------|
| User/Root (Layer 0) | `*.txt` | Plain text, no markdown | `Next_build.txt` |
| Project/Task (Layer 1) | `next_build.md` | Every project uses this exact name | `GE_light/next_build.md` |
| Identity/Rules | `AGENTS.md` | Every project has one | `Blue Bet/AGENTS.md` |
| Governance | `governance/*.md` | Under governance/ directory | |
| Session history | `task-completed/YYYY-MM-DD_NNN-title.md` | One-line summary at top | |

### Document Structure

- **Hub documents** (GOVERNANCE.md) — Under 50 lines. Links to spokes.
- **Spoke documents** (governance/*.md) — Under 200 lines. Single topic.
- **Plans** (docs/plans/) — Under 200 lines. Active only. Archive superseded.
- **Task logs** (task-completed/) — Start with `# 1-line:` summary.

### Agent-Optimized Writing

- Flat markdown with predictable section headers.
- One topic per file. If it needs more, split by topic.
- First paragraph = the purpose. No preamble.
- Lists over paragraphs. Tables over lists when comparing.
- Confrontation clauses at the top when rules are involved.
