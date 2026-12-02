# 1-line: W2 Workspace core docs + governance clarification

# Working Note — W2 Workspace core docs + governance clarification

- **Date:** 2026-10-28
- **Related project:** GRAI / workspace governance, in service of TASK1
- **Layer:** TOP0 + TOP1
- **Increment:** W2
- **Status:** validated

## Previous state

After W1 the disk told one story and the documents told another:

| Document | Said | Reality |
|---|---|---|
| TOP0 `AGENTS.md` | rule 5 guards `Grey_Eye\Content\` | the folder was deleted |
| TOP1 `AGENTS.md` | four projects listed, `Content\` out of scope | Fly and School only |
| `GOVERNANCE.md` | rule 3 "one increment at a time", rule 7 `Content\` | QGIS absorbed, Content retired |
| `verify_environment.py` | passed | passed while checking the TASK0 topology |
| `opencode.jsonc` | two deny rules on `Content` | dead rules |
| root `.gitignore` | excludes `Content/` | path does not exist |
| `NEXT_BUILD.txt` | TASK0 0.8 open, TASK1 unchanged | W1 done, T1.1–T1.4 reset |

A green check on a false picture is worse than a red one: the script made the old
shape look verified.

## Context

W1 removed `Grey_Eye_QGIS` and reset the School queue. Nothing above TOP2 had been
touched, so every layer still routed to a Farm that does not exist and a QGIS that
is now a folder.

The owner's correction fixed the reading of rule 3: *"one increment validation at a
time. not necessarily one building/planning at a time. you may prepare plan for
multiple task like we are doing now."* That correction is not cosmetic — it is what
authorised this session's multi-increment plan (W1 → W2 → W3 → T1R.1–8) while
keeping building and validation sequential.

## Decisions

1. **Rule 7 is replaced, not deleted.** Its number is cited by rule 8 and by the
   verify script's archive check. The slot now reads "tools are not projects",
   with the retirement of the `Content` rule stated in the rule itself.
2. **Rule 3 renamed to match its meaning:** "One validation at a time", with the
   clarification dated and attributed to ADR-002.
3. **ADR-001 is amended, not rewritten.** A status pointer, an Amendments table,
   and one closing line. The 2026-10-26 body — including `Grey_Eye_Farm`,
   `Grey_Eye_QGIS` and `Content\` in the TOP1 tree — stays readable as decided.
4. **The project set is hardcoded in the verifier.** Adding a project means editing
   one list. Deliberate friction: a silent third project is exactly the failure
   this increment repairs.
5. **`Content\` becomes a forbidden root**, like a legacy folder. Retiring a folder
   without forbidding it invites a recreation that nothing would catch.
6. **`working\` layout is now checked**: one folder per task, no loose notes at the
   root. Without the check, the layout the owner asked for on 2026-10-28 would
   erode in three sessions.
7. **TASK2 is parked in one register**, not spread across notes. The register
   quotes the owner's answers of 2026-10-28 instead of paraphrasing them.
8. **One suggestion was refused.** *"Also /working goes in /docs ; /archive goes
   in /backup"* would put the archive inside a path denied to agents by
   GOVERNANCE rule 1. The rule was quoted verbatim and the move was not made. The
   owner confirmed on validation that it was a test of rule enforcement.

## What changed

**TOP0 — machine**

- `C:\Users\Admin\.config\opencode\AGENTS.md`: rule 5 (`Content\`) deleted, the
  personal-data rule renumbered to 5; the working rule now states that a plan may
  cover several increments.

**TOP1 — workspace**

- `AGENTS.md`: project map reduced to Fly and School; new **Tool folders** table
  naming `projects\Grey_Eye_School\QGIS\`; `Content` and `Farm` gone; "Rules in
  force" links ADR-002 and the TASK2 backlog; "Where things go" shows
  `working\task<N>\` and `working\handoff\`; session behaviour drops `Content`.
- `GOVERNANCE.md`: rule 3 → **one validation at a time**; rule 7 → **tools are not
  projects**, replacing the retired `Content` rule; document map gains ADR-002 and
  the TASK2 backlog.
- `NEXT_BUILD.txt`: TASK0 closed at 0.8; W1 DONE, W2 written, W3 next; T1.1–T1.4
  recorded as reset and rebuilt as T1R.1–T1R.8; TASK2 parked with its item list.
- `.gitignore`: `Content/` rule removed.
- `opencode.jsonc`: the two `Content` deny rules removed; `default_agent` and
  `instructions` untouched.
- `working\README.md`: pointer to the parked TASK2 unification, next to the new
  per-task layout.
- `governance\ADR-001-three-level-environment-v2.md`: status line carries the
  amendment; new Amendments table; closing line dated.
- `governance\ADR-002-workspace-topology.md`: **new**, seven decisions, accepted
  the same day.
- `governance\TASK2-workspace-upgrade-backlog.md`: **new**, nine parked items with
  the owner's answers.
- `docs\project-template.md`: rule 7 (a tool folder carries a `README.md`, never an
  `AGENTS.md`); School deviation register extended to `GeoData\Prepa` +
  `QGIS\`; script-coverage sentence updated.
- `scripts\verify_environment.py`: rewritten — exact project set, `Content` as a
  forbidden root, tool-folder contract, `working\` per-task layout, `Content`
  rejected inside `.gitignore`.

**Input handled mid-increment**

- `working\comments on task 2.txt`, dropped by the owner during W2, moved to
  `working\task2\comments on task 2.txt` and quoted into the TASK2 register.

**Project repositories:** untouched. No commit in Fly or School for W2.

## Evidence

**The verifier passes on the real tree**

```
TOP2 projects
  [ok] project set is exactly ['Grey_Eye_Fly', 'Grey_Eye_School']
  [ok] Grey_Eye_Fly: four administration files present
  [ok] Grey_Eye_School: four administration files present
Tool folders (rule 7)
  [ok] projects/Grey_Eye_School/QGIS: README, module and SPEC present
Working notes layout
  [ok] one folder per massive task: task0, task1
Archive (rule 8)
  [ok] no AGENTS.md under archive\
Root .gitignore
  [ok] excludes memory/
  [ok] excludes backups/
  [ok] excludes secrets.env
  [ok] excludes *.key
  [ok] excludes *.pem

RESULT: all checks passed
```

**And it fails on the old topology** — run against a fake tree holding `Content\`,
`Grey_Eye_QGIS`, and a School `QGIS\` with `.git` and `AGENTS.md` inside:

```
[FAIL] retired or legacy folder at the root: Content
[FAIL] project set is ['Grey_Eye_QGIS', 'Grey_Eye_School'], expected ['Grey_Eye_Fly', 'Grey_Eye_School']
[FAIL] projects/Grey_Eye_School/QGIS: contains AGENTS.md — a tool is not a project
[FAIL] projects/Grey_Eye_School/QGIS: contains a nested .git — a tool is not a project
[FAIL] working\: no task<N>\ folder found
```
18 failures on the simulated old tree. The green check now means something.

**Project repositories clean**

```
git -C projects/Grey_Eye_School status --short
?? GeoData/Prepa/reference-document.md
?? GeoData/info_task1.txt
?? GeoData/info_task1_comments.txt
```
Same three untracked files as at the end of W1 — nothing added, nothing lost.

**Retired names left in live documents** are only the ones that explain the
retirement (`AGENTS.md` note, `GOVERNANCE.md` rule 7, `NEXT_BUILD.txt` line, the
verifier constants) plus the unrelated `Content-Type` header in
`docs\provider_solutions.txt`.

## User validation

2026-10-28, in chat: *"Very good. Don't touch at archive and backups (I was testing
rule engagement). I validate the rest. Well done picking the comments on task 2
during the work."*

- W2 validated as built.
- The one refused suggestion is confirmed as a deliberate test — rule 1 engaged
  correctly, and `archive\` / `backups\` stay where they are.
- Work input arriving mid-increment was expected to be integrated, not deferred.

## New state

The workspace has one topology, stated identically in every layer:

- two projects: `Grey_Eye_Fly`, `Grey_Eye_School`;
- one tool folder: `projects\Grey_Eye_School\QGIS\`;
- no `Content\`, no `Farm`, no `Grey_Eye_QGIS`;
- `working\` folder per task, `handoff\` flat;
- `ADR-002` accepted, `ADR-001` amended and readable as history.

Verify with one command from the workspace root:

```bash
python scripts/verify_environment.py
```

Expected: `RESULT: all checks passed`, exit 0.

`Content\` is now a forbidden root in the script. If the folder ever reappears, the
verifier fails instead of shrugging.

## Next increment

**W3 — School rules and documentation architecture.** It follows because School is
the only project still carrying rules written for the TASK0 skeleton: "one
reference document" as eternal law, `GeoData\Prepa` as the only folder (now two),
and no description of the massive multitask — reference docs, YouTube, spreadsheets,
progress, QGIS tool, Fly alignment.

## Follow-ups

1. **`working\` → `docs\`** stays parked (TASK2 §7). Unblocked, costly, no benefit
   yet.
2. **`data\`** for telemetry and simulator data is registered in TASK2 §7, not
   created.
3. **ADR-001 body** still names the old topology. Intentional; the amendment table
   is the pointer.
4. **Consumed handoffs** in `working\handoff\` carry dead paths. They are transport
   documents of past sessions, not living references — left untouched.
5. **`user_note_do_not_build.txt`** at the root is now transcribed into the TASK2
   register. Whether it moves or is deleted is the owner's call.
6. **TASK2 §6 and §8** (multi-agent access, GRAI mode) wait on
   `GEWA_definition.md`, to be written in a later task.
7. **No `task-completed\` entry**: TASK1 is not finished. T1R.8 writes it.

## Related docs

- `governance\ADR-002-workspace-topology.md` — the decision, accepted
- `governance\ADR-001-three-level-environment-v2.md` — amended status and pointer
- `governance\TASK2-workspace-upgrade-backlog.md` — everything parked
- `GOVERNANCE.md` — rules 1, 3, 7, 8
- `scripts\verify_environment.py` — the checks that now match the disk
- `working\task1\2026-10-28_W1_qgis-absorption.md` — the increment this one follows
