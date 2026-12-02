# Grey Eye Governance Hub

**Purpose:** This file is ALWAYS read on arrival. It defines the rules, vision, and document structure for every agent operating in this workspace. No work begins before this is read.

**Confrontation clause:** If a user request violates any rule in this document, you MUST state the violated rule verbatim, explain the conflict, and refuse to proceed until the user explicitly overrides in writing.

---

## Company Vision

Grey Eye builds tools that think with us. We automate, delegate, and evolve — never building more than we need, always leaving room to grow. GRAI (Grey-Rho AI) is our north star: smart-evolving, auto-managed structures that start structured and adapt dynamically.

## Non-Negotiable Rules

1. **The Brain is sacred.** `data/memory/ge_memory.db` is never touched, scanned, or modified by any agent.
2. **Subagent transcript rule.** Every subagent prompt MUST request full reasoning transcripts — no summaries.
3. **Task logging.** Every task ends with a `task-completed/` entry. Non-negotiable.
4. **Arrival protocol.** Read `Next_build.txt` → ask one context question → load target `AGENTS.md`. Never skip.
5. **Document hub.** This file (`GOVERNANCE.md`) is the single entry point for all governance. All changes to governance go through here.

## Governance Spokes (loaded on demand)

| Document | What it covers |
|----------|---------------|
| `governance/arrival-protocol.md` | Full check-in procedure |
| `governance/brain-protection-rules.md` | Brain safety, backup, security scan rules |
| `governance/company-vision.md` | GRAI principles, mission, philosophy |
| `governance/ADR-001-workspace-layer-protocol.md` | ADR-001: 3-layer architecture |
| `governance/doc-standards.md` | How we write agent-facing documents |
| `governance/bridge-spec.md` | OpenCode ↔ GE data bridge specification |

## Active Plans (in `docs/plans/`)

| Plan | Status |
|------|--------|
| `GE-tdd-recovery-plan.md` | Active — 279/280 tests |
| `GE-release-master-plan.md` | Active — ponytail release |
| `GE-memory-triple-architecture.md` | Active — memory architecture |
| `thinking_level_spec.md` | Active — think command spec |

Historical plans are in `docs/plans/historical/` — consult if needed but generally not current.

## Project Map

Projects live in `Repos/<project>/` under the Grey Eye Active workspace root.

| Project | Path | Purpose |
|---------|------|---------|
| GE_light | `Repos/GE_light/` | Grey Eye light — voice/STT interface |
| Blue Bet | `Repos/Blue Bet/` | Football match analysis — World Cup 2026 |
| superclean | `Repos/superclean/` | Notebook cleanup, analysis, omni analyst |
| job-finder | `Repos/job-finder/` | Autonomous job application pipeline |
| project-0 | `Archives/project-0/` | Agentic Blueprint (archived) |

## Key Directories

| Directory | Purpose |
|-----------|---------|
| `governance/` | Governance spoke documents |
| `docs/` | Architecture docs, plans, backlog |
| `docs/plans/` | Active execution plans |
| `scripts/` | Utility scripts |
| `task-completed/` | Task completion logs |
| `compaction-report/` | Session boundary logs |
| `ponytails/` | Ponytail-rebuilt project snapshots |
| `docs/execution-orchestration-guide.md` | Self-contained execution plans for multi-track work |

## Arrival Quick Reference

1. **Read this file** (GOVERNANCE.md) — you are here
2. **Read** `Next_build.txt` — current priority queue
3. **Ask user:** *"Which context should I load?"*
4. **Load** target project's `AGENTS.md` + `next_build.md`
5. **Confirm** context with user before starting work
