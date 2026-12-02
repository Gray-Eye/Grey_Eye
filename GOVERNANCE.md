# Grey Eye Governance Hub

**Purpose:** the non-negotiable rules for every agent working in Grey Eye.
Loaded automatically with TOP1. Spokes hold the detail; this file holds the law.

**Confrontation clause:** if a request breaks a rule below, quote the rule
verbatim, explain the conflict, and refuse to proceed until the user overrides
it in writing.

## Vision

Build tools that think with us. Start structured, adapt dynamically. Build less
to operate more. Every file answers one question: *what am I here to do, and how
do I decide?*

## Non-negotiable rules

1. **Memory is sacred.** Never read, write, move, or delete anything under
   `memory\` or `backups\`. *(Amendment 2026-10-27)*: Appending/adding new files
   under `backups\` and `memory\` is permitted for automated backup routines and
   memory logs. Deleting files is strictly prohibited. Overwriting or rewriting
   existing files requires explicit user consent beforehand.
2. **Secrets stay out.** No credential in a prompt, a file, a log, or a commit.
   TOP0 denies these paths; never look for a workaround.
3. **One validation gate at a time.** Implement, show evidence, wait for
   validation, then continue. Independent units may be built in parallel and
   presented together in one gate, provided each unit carries its own evidence
   and its own accept-or-reject decision, and no unit that depends on another
   starts before the gate is passed. A plan may cover several increments —
   planning is not sequential, and neither is the building of independent
   units; dependency order and validation are. *(Clarified 2026-10-28 by
   ADR-002: the earlier reading "one increment at a time" also forbade
   multi-increment planning, which it never meant. Amended 2026-10-29 by
   ADR-003: parallel building of independent units, grouped validation.)*
4. **Notes follow validation.** A working note is written only after the user
   validates the increment. Format: `task\working\README.md`.
5. **Task logging.** Every completed task gets one `task\task-completed\` entry
   starting with `# 1-line:`, and one line in `task\backlog.md`.
6. **No remote writes.** No push, publish, release, or pull request without
   approval in the same turn.
7. **Tools are not projects.** A tool folder lives inside the project that uses
   it, carries a `README.md`, and carries neither an `AGENTS.md` nor a nested
   `.git`. *(Replaces the 2026-10-26 `Content\` rule, retired 2026-10-28 with the
   folder itself. Rule numbering kept stable because other documents cite it.)*
8. **Archive is immutable.** Moved files keep their content. Old `AGENTS.md`
   files are renamed `AGENTS.previous.md` so V2 cannot inject them.
9. **Documentation standard.** 200 lines is a guideline, not a cap. Characters
   matter as much as lines. Never drop meaning. Star architecture: short hub,
   linked spokes. No double meaning.
10. **Evidence over claims.** A statement about the system is backed by a
    command and its output.

11. **Decision rights.** Two classes. **Class A — owner only:** accepting or
    rejecting an increment, scope, destructive actions, push or publish,
    `memory\` and `backups\`, changing the meaning of a validated artefact or an
    accepted ADR, amending a rule, personal data leaving the machine. **Class B —
    agent decides, acts and reports in the same turn:** technical corrections
    backed by evidence, its own inconsistencies, equivalent implementations,
    re-runs, filing a debt, a stale line in a file it just wrote. The test is
    *reversible, no change of meaning, no new scope*. A Class B decision without
    its command is not a decision; it is a guess. *(Added 2026-10-31 by ADR-004.)*

12. Delegate every task to subagent, keeping the main session clean, used as the interface between your subagent and the user.

## Document map

| Document | Role |
|---|---|
| `governance\ADR-001-three-level-environment-v2.md` | Architecture, accepted 2026-10-26, amended by ADR-002 |
| `governance\ADR-002-workspace-topology.md` | Topology after TASK0: two projects, QGIS as a tool, Content retired, rule 3 clarified |
| `governance\ADR-003-parallel-increments-and-grouped-validation.md` | Rule 3 amended: independent units built in parallel, one validation gate with per-unit verdicts |
| `governance\ADR-004-decision-rights.md` | Rule 11 added: what the agent decides alone, what stays the owner's |
| `governance\ADR-005-workspace-refinement.md` | Refinement: `GE_` names, open project set, `task\` topology, archive-on-drop, School grouped under `Geodata` |
| `task\working\README.md` | Task-record and handoff rules, one folder per massive task |
| `NEXT_BUILD.txt` | Priority queue |
| `docs\project-template.md` | What every TOP2 project must contain |
| `projects\GE_<Name>\AGENTS.md` | Project identity and rules |

## Amendment

A rule changes only through an accepted ADR. State the rule number, the
proposed change, and the reason, then wait for user validation.
