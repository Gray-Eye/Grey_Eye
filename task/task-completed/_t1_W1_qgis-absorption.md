# 1-line: W1 QGIS absorption

# Working Note — W1 QGIS absorption

- **Date:** 2026-10-28
- **Related project:** GRAI / Grey_Eye_School
- **Layer:** TOP1 + TOP2
- **Increment:** W1
- **Status:** validated

## Previous state

`projects\` held three folders: `Grey_Eye_Fly`, `Grey_Eye_QGIS`, `Grey_Eye_School`.
`Grey_Eye_Farm` was already gone.

`Grey_Eye_QGIS` was still a **TOP2 project**: its own `.git` with one commit
(`7a64fe1`, 2026-10-27), its own `AGENTS.md`, `README.md`, `NEXT_BUILD.md`,
`.gitignore`, and a `start\` module holding `SPEC.md`,
`qgis_to_excel.py` and `qgis_to_excel.cpp`. A fourth instruction layer that
served one pipeline.

School's queue marked T1.1–T1.4 `DONE` although no `planning\`,
`spreadsheets\` or `progress\` folder existed and `reference-document.md` was an
82-line generic stub. School's `AGENTS.md` still named `Grey_Eye_Farm` and its
check-in section was a fragment left by a bad merge.

The plan and its constraints came from
`working\handoff\2026-10-28_1446_task1-rework-handoff.md` §6.

## Context

The owner's comment on the Task1 ticket: *"7 too much QGIS reliance. QGIS is like
a big chapter, not every chapter related. Make it separate, not dependant."*

A pipeline is a tool, not an institution. Keeping it as a project forced a fourth
`AGENTS.md`, a second git history inside one workspace, and a curriculum
dependency that the owner explicitly refused. W1 removes all three at once, and
resets the School queue that a previous session had marked done without producing
anything.

Approved before execution: bundle first, verify, then delete — never the reverse.

## Decisions

1. **Files are copied from the working tree, not from `git archive`.** `git archive`
   piped through `tar` rewrote LF to CRLF on this machine (`SPEC.md` grew from
   5,091 to 5,197 bytes and no hash matched its source). Byte fidelity won over
   convenience: `cp -p` from the working tree, then SHA-256 compared against hashes
   taken before the move.
2. **`AGENTS.md` and `README.md` merge into one `QGIS\README.md`.** No nested
   instruction layer. The rules survive as "rules of this folder", renumbered
   only where a rule was added.
3. **`NEXT_BUILD.md` becomes `QGIS\NOTES.md`.** The School queue is the single
   queue; the tool keeps its own open questions and its history, not a second
   backlog.
4. **`start\` keeps its name and layout.** Owner decision of 2026-10-27, still
   standing: a migration is not a redesign.
5. **The SPEC is corrected by exception.** §2 named
   `C:\Users\Admin\Documents\Default Project`, a folder that no longer exists. The
   path table was corrected and a dated migration note added. Nothing in the
   decisions log, the CLI or the output structure was touched.
6. **History is preserved outside the repository.** The one-commit history is
   bundled to `backups\` before the nested `.git` is removed, append-only, with a
   new date-stamped name.
7. **False `DONE` statuses are reset, not extended.** T1.1 and T1.2 →
   `REOPENED`; T1.3 and T1.4 → `NOT STARTED`; each with a one-line reason and a
   pointer to the T1R increment that rebuilds it.
8. **The commit carries only `QGIS\`.** The admin-doc reset stays uncommitted for
   the owner to read first.

## What changed

**Created**

| Path | Content |
|---|---|
| `projects\Grey_Eye_School\QGIS\README.md` | identity, purpose, tree, entry points, 7 rules, history |
| `projects\Grey_Eye_School\QGIS\NOTES.md` | Q1.1, Q1.2, unresolved questions, history |
| `projects\Grey_Eye_School\QGIS\.gitignore` | copied byte-identical |
| `projects\Grey_Eye_School\QGIS\start\SPEC.md` | copied, then §2 + header corrected |
| `projects\Grey_Eye_School\QGIS\start\qgis_to_excel.py` | copied byte-identical |
| `projects\Grey_Eye_School\QGIS\start\qgis_to_excel.cpp` | copied byte-identical |
| `backups\Grey_Eye_QGIS-history_2026-10-28.bundle` | 17,862 bytes, complete history |

**Removed**

| Path | Reason |
|---|---|
| `projects\Grey_Eye_QGIS\.git` | absorbed; history safe in the bundle (explicit approval) |
| `projects\Grey_Eye_QGIS\` | no longer a TOP2 project (explicit approval) |
| `projects\Grey_Eye_School\QGIS\AGENTS.md` | merged into `QGIS\README.md` |
| `projects\Grey_Eye_School\QGIS\NEXT_BUILD.md` | became `QGIS\NOTES.md` |

**Modified — School administration**

- `AGENTS.md`: Farm removed from the scope table; `QGIS\` documented as the tool
  folder and explicitly not a TOP2 project; rule 1 amended to separate content
  from tool; the broken check-in/State section repaired and a State table restored.
- `README.md`: state, tree and entry points updated for `GeoData\` + `QGIS\`.
- `NEXT_BUILD.md`: W1 logged; T1.1–T1.4 reset with reasons; the T1R sequence listed;
  two open questions added (IGN list, reference layout).
- `GeoData\Prepa\README.md`: stale "originals stay until 0.5" removed; the stub
  flagged for replacement; the later briefs pointed to.
- `.gitignore`: `QGIS/start/input/` and `QGIS/start/output/` added at project level.

**Commit:** `47b4b4c Absorb QGIS pipeline into School` — `QGIS\` only, local, no
remote.

**Working layout, same turn (owner request).** `working\` was flattened into one
folder per massive task:

- `working\task0\` — the eight TASK0 notes (`0.1` … `0.8`) and `user_ticket\`.
- `working\task1\` — this note, and the raw planning dump
  `2026-10-28_backup_AT.md`.
- `working\handoff\` — unchanged, flat, chronological.
- `working\README.md` — new Layout section, naming rule now
  `working\task<N>\YYYY-MM-DD_<increment>_<slug>.md`.
- `governance\ADR-001-…`: one broken pointer corrected to
  `working\task0\…0.1_architecture-decision.md`; content untouched.
- `task-completed\_08_close-out.txt`: same correction for
  `working\task0\…0.8_close-out-report.md`.

## Evidence

**Bundle verifies, complete history**

```
C:/Users/Admin/Documents/Grey_Eye/backups/Grey_Eye_QGIS-history_2026-10-28.bundle is okay
The bundle contains these 2 refs:
7a64fe1ded4bcb844802febfa7575634d69d7b9d refs/heads/master
7a64fe1ded4bcb844802febfa7575634d69d7b9d HEAD
The bundle records a complete history.
```

**Only two projects remain**

```
projects
projects/Grey_Eye_Fly
projects/Grey_Eye_School
projects/Grey_Eye_School/GeoData/Prepa
projects/Grey_Eye_School/QGIS
projects/Grey_Eye_School/QGIS/start
```

**No nested instruction layer**

```
no nested git
no nested AGENTS
```

**Byte fidelity — hashes taken before the move, recomputed after**

```
8e8ad61fe6316959519beb0fe329ca48fa395da762b840a61d839859ac4a802f  qgis_to_excel.py
d43f8b386791123fe79ab7a66e5ac683d886152fc2d21e2583cbbd8ac3ab99e9  qgis_to_excel.cpp
```

Both match the pre-move values exactly.

**The reference implementation still runs**

```
py_compile OK
usage: qgis_to_excel.py [-h] [--level-field LEVEL_FIELD] [--out-dir OUT_DIR]
                        [--geometry {wkt,none}] [--meta META]
                        [--domain-cap DOMAIN_CAP]
                        input
```

**Tracked by the School repository**

```
QGIS/.gitignore
QGIS/NOTES.md
QGIS/README.md
QGIS/start/SPEC.md
QGIS/start/qgis_to_excel.cpp
QGIS/start/qgis_to_excel.py
```

`git log --oneline -3` → `47b4b4c`, `f1dfe8c`.

**No Farm reference left in School docs**

```
grep -rn "Grey_Eye_Farm" projects/Grey_Eye_School --include="*.md" --include="*.gitignore"
→ none outside GeoData/info_task1*.txt (owner's own ticket text)
```

## User validation

2026-10-28 — two decisions taken in chat before execution:

1. **Both deletions approved.** Answer: *"Yes — remove both"* — the nested
   `QGIS\.git` and the empty `projects\Grey_Eye_QGIS` folder, with the bundle as the
   only recovery path.
2. **Validation deferred to the note.** Answer: *"I'll validate when your working
   note will be written."* The note was therefore written with `Status: pending
   user confirmation`, an explicit inversion of rule 4 requested by the owner.

Same turn, an instruction on the working layout: *"create folder for each massive
task. So we don't have dozens of notes inside /working, but rather
/working/task0 ; /working/task1 etc."* — implemented as described above.

**2026-10-28, after reading this note:** *"Good job. I validate."* W1 is accepted
as built. Status promoted from `pending user confirmation` to `validated`; the
School administration changes were committed in the same exchange, commit
`f9000c4`.

## New state

`Grey_Eye_QGIS` no longer exists as a project. QGIS is
`projects\Grey_Eye_School\QGIS\`: a tool folder with a README, a NOTES file and its
`start\` module, tracked by the School repository, carrying no `AGENTS.md` and no
`.git`.

Verify in three commands:

```bash
test ! -d projects/Grey_Eye_QGIS && echo "QGIS is not a project"
test ! -d projects/Grey_Eye_School/QGIS/.git && test ! -f projects/Grey_Eye_School/QGIS/AGENTS.md && echo "tool folder"
git -C projects/Grey_Eye_School ls-files QGIS | wc -l   # → 6
```

The School queue no longer lies: T1.1–T1.4 are open again, with reasons.

The workspace core docs still describe the old topology. `Grey_Eye\AGENTS.md`
lines 26–27 still list `Grey_Eye_Farm` and `Grey_Eye_QGIS` as projects. That is W2,
by design — W1 does not touch TOP1.

School's administration changes were committed on validation, in a second commit:
`f9000c4 Reset School administration after QGIS absorption`. The working tree is
clean apart from three untracked inbox files, left to the owner's decision.

## Next increment

**W2 — workspace core docs + governance clarification.** It follows because the
topology W1 created is not yet reflected anywhere above TOP2: TOP1 still lists a
Farm that does not exist and a QGIS project that no longer is one,
`verify_environment.py` still passes on the old shape, and `GOVERNANCE.md` rule 3
still reads "one increment at a time" instead of "one validation at a time".

## Follow-ups

1. W1's School administration changes are committed (`f9000c4`). Three inbound
   files remain untracked and uncommitted — `GeoData\info_task1.txt`,
   `GeoData\info_task1_comments.txt`, `GeoData\Prepa\reference-document.md` —
   because they are the owner's material, not W1's product. Decide at W2 whether
   the brief is tracked.
2. `QGIS\start\input\` is empty and untracked: a real `.geojson` export is still
   needed for Q1.1.
3. The `Grey_Eye_QGIS` history now lives only in
   `backups\Grey_Eye_QGIS-history_2026-10-28.bundle`. Never overwrite it; restore
   with `git clone <bundle> <dir>`.
4. `working\task1\2026-10-28_backup_AT.md` is a raw planning dump, not a note. It is
   kept as inbound material; archive or delete it when the T1R sequence starts.
5. No `task-completed\` entry yet: W1 is an increment of TASK1, not the end of the
   task. T1R.8 writes the task log.
6. The Task2 backlog item "unify `working\` + `task-completed\`" is now partly
   built — the per-task folders. The `task-completed\` side stays parked.

## Related docs

- `working\handoff\2026-10-28_1446_task1-rework-handoff.md` — the plan W1 executes
- `working\README.md` — note and handoff rules, new layout
- `projects\Grey_Eye_School\AGENTS.md` — TOP2 identity after W1
- `projects\Grey_Eye_School\NEXT_BUILD.md` — the reset queue
- `projects\Grey_Eye_School\QGIS\README.md` — the absorbed tool
- `projects\Grey_Eye_School\QGIS\start\SPEC.md` — corrected §2, migration note
- `GOVERNANCE.md` — rules 3, 4 and 10, the ones W1 leans on
