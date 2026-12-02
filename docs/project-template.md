# Project Template — TOP2

**Purpose:** the fill-in contract for every project under
`Grey_Eye\projects\GE_<Name>\`.

The skeleton itself is fixed by
`governance\ADR-001-three-level-environment-v2.md` (§ TOP2 — PROJECT). This file
does not restate the architecture. It states what each part must contain, how to
instantiate a project, and which deviations are documented.

## Default skeleton

```
Grey_Eye\projects\GE_<Name>\
├── AGENTS.md          # project identity and rules — auto-loaded, last layer
├── NEXT_BUILD.md      # project queue
├── README.md          # hub: what this project is, how to work in it
├── .gitignore         # local-only paths, prepared for the Git phase
├── docs\              # specifications and reference documents
├── src\               # code
├── tests\             # checks that prove the code works
├── data\              # local inputs, gitignored
└── output\            # generated artifacts, gitignored
```

## File contract

| Path | Must contain | Must not contain |
|---|---|---|
| `AGENTS.md` | What the project is, who it serves, scope in/out, privacy, the project tree, naming rules, deviations | TOP0 safety rules, TOP1 governance rules — link, never copy |
| `NEXT_BUILD.md` | Ordered increments with a status column, open questions | History; that belongs to a TOP1 working note |
| `README.md` | One-screen hub: purpose, current state, tree, where each kind of file goes, how to verify | Rules; those live in `AGENTS.md` |
| `.gitignore` | `data/`, `output/`, `*.key`, `*.pem`, `secrets.env`, OS files, `__pycache__/`, `~$*` | Nothing project-specific that hides a deliverable |
| `docs\` | Specifications, reference documents, blueprints | Generated output |
| `src\` | Code that produces or checks the deliverables | Data |
| `tests\` | Checks that fail loudly when a deliverable is wrong | Manual notes |
| `data\` | Local inputs, never committed | Anything a human must read to understand the project |
| `output\` | Regenerated artifacts, never committed | Source of truth |

## Rules for every project

1. **One hub.** `README.md` is the only entry point; it links to the spokes
   (`docs\`, `AGENTS.md`) instead of repeating them.
2. **No local bookkeeping.** No `working\` and no `task-completed\` inside a
   project. Increments are logged at TOP1 with `Project:` and `Layer:` fields.
3. **Rules are inherited.** A project `AGENTS.md` never restates a TOP0 or TOP1
   rule. It adds what is true only of this project.
4. **No secret, no identity document.** Personal data stays in the project that
   already owns it, never copied into another.
5. **Documented deviation beats silent exception.** If a project cannot use the
   default skeleton, it records the deviation and its reason in its own
   `AGENTS.md` and in the register below.
6. **Proof, not assertion.** A project states how to verify its current state,
   as a command a reader can run.
7. **A tool folder carries a `README.md`, never an `AGENTS.md`.** Code a project
   uses but does not want as a project lives in `ToolName\` inside that project.
   It carries its own README and its own module, and it carries no `AGENTS.md` and
   no nested `.git` — a nested `AGENTS.md` would add a fourth instruction layer and
   a nested `.git` would fork the project's history. Governance rule 7.

## Deviation register

| Project | Deviation | Reason | Status |
|---|---|---|---|
| `GE_School` | Uses none of the default content folders — no `docs\`, `src\`, `tests\`, `data\`, `output\`. One content folder, `GeoData\Prepa\`, holds everything the year produces; one tool folder, `GeoData\QGIS\`, holds the QGIS → Excel pipeline. The project root keeps only the four administration files | The owner ruled that `Prepa` is the only content of the project: every standard folder would have been a second plausible home for the same files. QGIS was absorbed as a tool on 2026-10-28 rather than kept as a fourth instruction layer | approved 2026-10-26; extended 2026-10-28 (ADR-002), 2026-11-26 (ADR-005) |
| `GE_Fly` | Two branch folders, `liftoff\` and `mecha\`, instead of `docs\`, `src\`, `tests\`, `data\`, `output\`. The pipeline keeps its own stage folders — `draft`, `dev`, `valid`, `data` — inside `liftoff\` | The project has two independent branches and no shared code; the owner named the stage folders himself | approved 2026-11-26 (ADR-005) |
| `GE_Brain` | One component folder, `GE_Light\`, empty until the owner's directive. No content skeleton | The structure of the local AI is the owner's to state; scaffolding it early would invent a project he has not described | approved 2026-11-26 (ADR-005) |

## Instantiate a project

1. Create the folder under `Grey_Eye\projects\` using the fixed
   `GE_<Name>` form.
2. Copy the skeleton, or the documented deviation, and fill `AGENTS.md` first:
   a project without identity must not be worked in.
3. Write `README.md` and `NEXT_BUILD.md` before the first piece of work, so the
   first increment is queued rather than improvised.
4. Write `.gitignore` before any Git command ever runs in the folder.
5. Add the project to the project map in `Grey_Eye\AGENTS.md`.

## Verify a project

Run from inside the project folder:

```bash
opencode run "No tools. Name your project, then quote one rule that exists only in this project's AGENTS.md."
```

The answer proves the three layers load in order: TOP0 machine identity, TOP1
GRAI and governance, then the project rules last.

`scripts\verify_environment.py` checks the structure mechanically: root entries,
the exact project set, the four administration files of every project, the
tool-folder contract, the `working\` per-task layout, the archive rule, and
`.gitignore` coverage. Run it from the workspace root. The check above covers what
a script cannot — that the layers actually load at runtime.

## Growth

A project may add folders after validation, as long as the addition does not
duplicate an existing meaning. Planned additions are recorded in the project
`AGENTS.md`, not created empty in advance.
