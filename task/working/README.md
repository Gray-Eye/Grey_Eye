# Task records — GRAI

**Purpose:** keep one durable, evidence-based record of every increment, open or
closed.

**Location:** `C:\Users\Admin\Documents\Grey_Eye\task\`

This is the only task folder in the workspace. A project never owns one; a note
identifies its project and layer instead.

## Three parts, one distinction

| Path | State | Holds |
|---|---|---|
| `task\working\` | **open** | the notes of work in flight, and the handoffs |
| `task\task-completed\` | **closed** | one entry per finished task |
| `task\backlog.md` | index | one line per closed entry, compiled from `task-completed\` |

The difference between the two folders is **open or closed, never length**. A closed
entry of one line is a complete entry. `backlog.md` exists so the record can be
read without opening every file.

## Layout

```
task\
├── backlog.md       # one line per finished task
├── working\
│   ├── README.md    # this file
│   ├── _TEMPLATE.md # the note template
│   ├── task0\       # TASK0 — environment preparation (0.1 … 0.8)
│   ├── task1\       # TASK1 — School documentation (W1 … W3)
│   ├── task1R\      # TASK1, revised — the T1R increments
│   ├── task2\       # TASK2 — workspace upgrade, empty, parked list archived
│   └── handoff\     # session handoffs, all tasks, flat and chronological
└── task-completed\  # one entry per finished task
```

- `task<N>\` is created the first time that task produces a note, and holds every
  note of that task plus its inbound material.
- `task<N>R\` is a **revision** of that task, not a new task. The `R` suffix is
  general: any task folder may gain it when the task is revised.
- An open question goes in `question_on_task.md` inside the folder of its task,
  each question carrying the default applied if the owner does not answer.
- A note's own increment number (`0.5`, `W1`, `T1R.2`) places it inside its task
  folder; the folder name is never repeated in the filename.
- `handoff\` stays flat. A handoff is transport, not a validated note.

## Rules

1. **Write only after user validation.** The note describes what was validated,
   not what is planned.
2. **One note per increment.** Use the increment number from the execution plan,
   inside the folder of its task.
3. **Full context.** Previous state, reason for the change, decisions, evidence,
   new state.
4. **No claims without evidence.** Record the commands and the actual result.
5. **Capture user validation.** State what the user confirmed, corrected, or
   rejected.
6. **Link, do not duplicate.** Link to the ADR or the project document instead of
   copying long content.
7. **No secrets.** Never paste a credential, a token, a key, or personal data.
8. **Mark superseded notes.** Set `Status: superseded` and link the replacement.
9. **Keep the file readable.** Use the template headings in order.
10. **Length is a guideline.** Characters matter as much as lines. Never remove
    meaning to hit a line count.

## Naming

```
task\working\task<N>\YYYY-MM-DD_<increment>_<slug>.md
```

Examples:

- `task\working\task0\2026-10-26_0.2_top0-machine.md`
- `task\working\task1\2026-10-28_W1_qgis-absorption.md`
- `task\working\task1R\2026-10-29_T1R.1_architecture-schema-year-plan.md`

## Handoffs

Session handoffs live in `task\working\handoff\`, never in a task folder.

```
task\working\handoff\YYYY-MM-DD_HHMM_<increment>_<slug>.md
```

- A handoff is a transport document for a fresh context, not a validated note.
- Create one **only** when a working task is running and the agent stops mid-task,
  so the next session has the context needed to achieve the task properly.
- No running task, no handoff. A finished task goes to `task-completed\`, not here.
- The filename carries the local date and time, so handoffs sort chronologically.
- When a new session consumes it, set **Status:** `Consumed` and keep it.
- Handoffs are not listed in `task-completed\`.

## Required fields

| Field | Meaning |
|---|---|
| Date | Day the increment was validated |
| Related project | `MACHINE`, `GRAI`, or `GE_<Name>` |
| Layer | `TOP0`, `TOP1`, or `TOP2` |
| Increment | Step number from the execution plan |
| Status | `validated`, `superseded`, or `rolled-back` |
| Previous state | What existed before the change |
| Context | Why the increment exists and what constrained it |
| Decisions | Choices made and their rationale |
| What changed | Exact files, folders, configs, and commands |
| Evidence | Technical validation and observed output |
| User validation | What the user confirmed or corrected |
| New state | What is true now and how to verify it |
| Next increment | The following step and why it follows |
| Follow-ups | Open questions and deferred items |
| Related docs | Links to ADRs, task logs, and project docs |

## How to write a note

1. Copy `_TEMPLATE.md` to a new file using the naming rule.
2. Fill every section. If one does not apply, write `None.` — do not delete it.
3. Keep the previous state factual: paths, versions, files, known issues.
4. Put commands and key output under **Evidence**.
5. Record the user's exact confirmation or correction under **User validation**.
6. Close the task by writing its `task\task-completed\` entry, then add its line to
   `task\backlog.md`.

## Historical paths

Notes written before 2026-11-26 say `working\` and `task-completed\` at the
workspace root. Read them as `task\working\` and `task\task-completed\`; the same
holds for `Grey_Eye_<Name>`, now `GE_<Name>`. The text inside a note is not
rewritten: it records the workspace as it was when the note was validated.
