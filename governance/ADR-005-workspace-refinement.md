# ADR-005 — Workspace refinement

| Field | Value |
|---|---|
| **Status** | proposed — awaiting owner validation |
| **Date** | 2026-11-26 |
| **Amends** | ADR-001 (TOP2 skeleton), ADR-002 §1 and §5 (project set, verifier) |
| **Changes** | GOVERNANCE rules 4 and 5 (paths), the project naming rule, the TOP1 folder set |
| **Source** | `Refinement.txt`, owner's instruction and comments of 2026-11-26 |

## Context

The workspace grew four administrative layers around two projects and a school
documentation task. The owner has redefined what it is for: a refinement of the
workspace itself, then two projects — `GE_Brain` and `GE_Fly`. `GE_School` keeps
what it has and gains folders for future documents.

Three things no longer hold: the two-project rule, the `Grey_Eye_<Name>` naming
convention, and the split between `working\` and `task-completed\` at the root.

## Decision

1. **The project set is not fixed.** `projects\` holds `GE_Brain`, `GE_Fly` and
   `GE_School`. A fourth project needs no amendment; the verifier checks each
   project's contract, not a fixed list. ADR-002 §1 ("two projects, exactly") is
   retired by this decision.
2. **Projects are named `GE_<Name>`.** The workspace itself stays `Grey_Eye`.
   ADR-002 §5 is amended: the verifier checks the `GE_` prefix and the per-project
   contract, and no longer the exact set.
3. **One root folder for task records.** `task\` replaces `working\` and
   `task-completed\`:
   - `task\working\` — unfinished work, one note per increment, plus `handoff\`;
   - `task\task-completed\` — finished work only;
   - `task\backlog.md` — one line per finished task, compiled from
     `task\task-completed\`.
   GOVERNANCE rules 4 and 5 keep their meaning and change their paths.
4. **Dropping a file means archiving it.** Anything the refinement drops moves to
   `archive\v2-2026-11\`. Nothing is deleted. Rule 8 is unchanged; "drop" in the
   refinement is read as "retire", and this ADR is the record of that reading.
5. **Parked and pending work leaves the to-do, not the documentation.** The TASK2
   backlog and the unbuilt increments of the School rework (T1R.5–T1R.8) stop
   being listed in the queue. Nothing is erased: the notes that mention them stay
   where they are, and only a document whose sole purpose was the parked list is
   archived. A task removed from the to-do is not a task removed from the record.
6. **`GE_School` groups all current content under `Geodata\`.** The whole Prepa
   curriculum is geodata-related, so it stays whole and untouched. The `QGIS`
   tool moves to `Geodata\QGIS\` — this is the one point where the owner's
   sentence and ADR-002 §2 differ, and it is stated here for accept-or-reject.
   `UTC\`, `INSA\`, `Math\`, `AI\` and `Info\` are created empty, for documents to
   come.
7. **`GE_Fly` splits simulator from aircraft.** `liftoff\` holds the Liftoff:
   Micro Drones pipeline (`dev`, `valid`, `data`, `draft`); `mecha\` is reserved
   for the real aircraft.
8. **`GE_Brain` holds AI and LLM work, and `GE_Light` is its main component.**
   `GE_Light` is the largest project of the workspace: a small model running
   locally, keeping conversations, managing context, persona, and voice later. Its
   internal structure is deferred to a later directive; no `AGENTS.md`, no nested
   `.git`, and no `memory\` is created before that directive. Until then rule 1
   applies to it as written: a `memory\` folder is outside an agent's reach.
9. **Focus.** The current focus is the refinement, then `GE_Brain` and `GE_Fly`.
   `GE_School` keeps its validated content and is not extended.
10. **Secrets.** `docs\provider_solutions.txt` loses its credential line; the
    file keeps its prose. Credentials live in `secrets.env` and are referenced as
    `{env:NAME}`. The OpenRouter key it held is no longer used and is not rotated.
11. **`task\working\` and `task\task-completed\` differ by open or closed, not by
    length.** A working note is open work; a completed entry is closed work, and a
    closed entry of one line is a complete entry. `task\backlog.md` compiles those
    lines so the record can be read without opening every file. Length never
    decides which folder a paper belongs to.
12. **`docs\` and `governance\` differ by authority, not by length either.**
    `governance\` holds what binds an agent — the file loaded into every session
    and the ADRs it cites as law. `docs\` holds what a reader opens on demand.
    `docs\project-template.md` stays in `docs\`: it is closed, and its force comes
    from `GOVERNANCE.md` citing it, not from its folder. The earlier proposal to
    move it to `governance\` is withdrawn.

## Scope

- Files to move: `working\` → `task\working\`, `task-completed\` → `task\task-completed\`,
  `projects\Grey_Eye_Fly` → `projects\GE_Fly` (with `liftoff\` and `mecha\`),
  `projects\Grey_Eye_School` → `projects\GE_School` (with `QGIS` under `Geodata\`).
- Files to create: `task\backlog.md`, `projects\GE_Brain\` with its contract,
  `projects\GE_School\Geodata\QGIS\` after the move, five empty School folders.
- Files to rewrite: `AGENTS.md`, `GOVERNANCE.md` (paths only), `NEXT_BUILD.txt`,
  `scripts\verify_environment.py`, `task\working\README.md`, the three project
  `AGENTS.md`.
- Files to retire: `governance\TASK2-workspace-upgrade-backlog.md` (its only purpose
  was the parked list), `projects\Grey_Eye_Fly\History\` (superseded identity),
  `docs\provider_solutions.txt` (a scratch note about a retired provider), and
  `Refinement.txt` once its content is executed. The T1R.5–T1R.8 lines are removed
  from the queues; the notes that mention them are not.

## Consequence

`verify_environment.py` passes only after the moves, because it encodes the old
topology. It is rewritten in the same increment, not before.

## Amendment log

| Date | ADR | Change |
|---|---|---|
| 2026-10-28 | ADR-002 | Two projects, QGIS as a tool, rule 3 read as one validation at a time |
| 2026-11-26 | ADR-005 | Project set open, `GE_` names, `task\` topology, archive-on-drop, School grouped under `Geodata` |
