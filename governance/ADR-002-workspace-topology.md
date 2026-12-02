# ADR-002: Workspace Topology after TASK0

**Status:** Accepted — 2026-10-28 — **§1 retired and §5 superseded by
`ADR-005-workspace-refinement.md`, 2026-11-26**
**Date:** 2026-10-28
**Amends:** `ADR-001-three-level-environment-v2.md` — § TOP1 tree, § TOP2,
§ Cross-cutting rules (Content), § Security (project privacy), § Consequences
**Related:** `task\working\task1\2026-10-28_W1_qgis-absorption.md`,
`task\working\handoff\2026-10-28_1446_task1-rework-handoff.md`

---

## Context

ADR-001 described the workspace on 2026-10-26, before TASK0 finished. Four things
have moved since, and none of them is a project:

1. `Grey_Eye_Farm` was archived during the migration. The folder does not exist.
2. `Content\` was deleted by the owner: conversation logs have no place in this
   workspace.
3. `Grey_Eye_QGIS` was a pipeline, not a project. Keeping it as one created a
   fourth instruction layer and a git history nested inside a single-tool folder.
   It was absorbed into `Grey_Eye_School\QGIS\` on 2026-10-28.
4. Rule 3 was read as "one increment at a time", which the owner corrected:
   *"governance rule: one increment validation at a time. not necessarily one
   building/planning at a time. you may prepare plan for multiple task like we
   are doing now."*

The documents kept saying four projects and a Content folder. `verify_environment.py`
passed while checking a workspace that no longer existed — a green check on a false
picture.

## Decision

1. **Two TOP2 projects, exactly:** `Grey_Eye_Fly` and `Grey_Eye_School`. The set is
   now checked mechanically; a third folder under `projects\` fails the script.
2. **`Grey_Eye_QGIS` is absorbed as `Grey_Eye_School\QGIS\`.** A tool folder is not
   a project: it carries a `README.md` and its own module, and it carries no
   `AGENTS.md` and no nested `.git`. Its one-commit history is preserved in
   `backups\Grey_Eye_QGIS-history_2026-10-28.bundle`.
3. **`Content\` is retired.** TOP0 rule 5 is deleted (the personal-data rule
   renumbers to 5); GOVERNANCE rule 7 is replaced by "tools are not projects".
   The root `.gitignore` and `opencode.jsonc` no longer mention it. A recreated
   `Content\` is treated as a prohibited path, exactly like a legacy root folder.
4. **The School template deviation is updated.** School holds one content folder,
   `GeoData\Prepa`, and one tool folder, `QGIS\`. The deviation register in
   `docs\project-template.md` records both.
5. **`verify_environment.py` checks this topology**, not the TASK0 one: the exact
   project set, the absence of `Grey_Eye_Farm` / `Grey_Eye_QGIS` / `Content\`, and
   the tool-folder contract inside School.
6. **GOVERNANCE rule 3 means one validation at a time.** A plan may cover several
   increments; only implementation and validation stay sequential.
7. **TASK2 items are parked, not built**, in
   `governance\TASK2-workspace-upgrade-backlog.md`: GEWA personas, the
   `task\working\` + `task-completed\` unification, the one-row-per-increment backlog,
   per-project `next_build_<project>.txt` naming, multi-agent access and security,
   a `data\` folder beside `memory\`, and the GRAI-mode refinement. The TOP1 rename
   was dropped by the owner on 2026-10-28; moving `archive\` under `backups\` is
   blocked by rule 1 and awaits his decision.

## Scope of the amendment

**Rewritten now:** TOP1 `AGENTS.md` project map and routing, `GOVERNANCE.md` rules
3 and 7 plus its document map, `docs\project-template.md` deviation register,
`NEXT_BUILD.txt`, root `.gitignore`, `opencode.jsonc`, `scripts\verify_environment.py`,
`task\working\README.md` layout note.

**Left as written:** the body of ADR-001, the ADR-001 validation checklist, the
archive, all TASK0 working notes. History is not rewritten; the amendment is a
pointer plus this decision.

**Explicitly not decided here:** everything in the TASK2 backlog. Parking is not
rejecting — the owner named these as the next workspace upgrade, not as part of
TASK1.

## Consequences

**Positive**

- The document set and the disk agree. A green `verify_environment.py` now means
  something.
- One fewer instruction layer and one fewer git repository to reason about.
- A pipeline can no longer grow into an institution: rule 7 states the shape of a
  tool before the next one appears.

**Trade-offs**

- Historical documents (ADR-001 body, TASK0 notes, consumed handoffs) still name
  `Grey_Eye_Farm`, `Grey_Eye_QGIS` and `Content\`. They are marked or understood as
  superseded, not edited. A reader must check the amendment table.
- The QGIS history lives in a bundle, not in a browser-friendly remote. Recovery
  requires `git clone <bundle>`.
- The project set is hardcoded in the script. Adding a project now means editing
  one list — deliberate friction.

**Mitigation:** the script prints the expected set on failure, so the fix is
obvious to a future session.

## Consequences for TASK1

The School project is the sole ongoing task. Its queue, reset on 2026-10-28, runs
W3 (School rules), then T1R.1–T1R.8. Nothing in this ADR changes the content of
those increments; it only removes the workspace-level contradictions they would
otherwise inherit.

## Validation checklist

- [x] Two projects confirmed as the complete TOP2 set — 2026-10-28
- [x] QGIS accepted as a tool folder, never a project — 2026-10-28
- [x] `Content\` accepted as retired and prohibited — 2026-10-28
- [x] Rule 3 accepted as "one validation at a time" — 2026-10-28
- [x] Rule 7 replacement accepted — 2026-10-28
- [x] TASK2 parked, not built — 2026-10-28

---

*Accepted 2026-10-28 by Gui Rho — "Very good… I validate the rest." The one
suggestion refused during the work, moving `archive\` under `backups\`, stays
refused; it was a test of rule 1.*
