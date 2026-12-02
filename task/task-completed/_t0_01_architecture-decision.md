# 1-line: 0.1 Three-level environment architecture

# Working Note — 0.1 Three-level environment architecture

- **Date:** 2026-10-26
- **Related project:** GRAI
- **Layer:** TOP1
- **Increment:** 0.1
- **Status:** validated

## Previous state

The machine is a fresh PC. TASK0 assumed an existing root `AGENTS.md` at
`C:\Users\Admin\Documents\Grey_Eye\AGENTS.md`; it did not exist.

| Item | State before 0.1 |
|---|---|
| OpenCode | v2.1.4, binary `C:\Users\Admin\.opencode\bin\opencode` |
| Global config | `C:\Users\Admin\.config\opencode\` — `opencode.jsonc` with schema only, `cli.json`, `service.json`, `package.json` |
| Global `AGENTS.md` | Missing |
| Workspace `AGENTS.md` | Missing |
| Old layer logic | Only in `PREVIOUS\`: `AGENTS.md` (V1 Layer 1 brief), `opencode-work-version-master\config\AGENTS.md` (V1 Layer 0), `GRAI-main\GOVERNANCE.md`, `GRAI-main\governance\ADR-001-workspace-layer-protocol.md` |
| Workspace root | `Content`, `Default Project`, `Farm`, `Fly`, `PREVIOUS`, `School`, `Setup_Instructions_OpenCode.docx`, `to_do.txt`, `to_do_comments.txt`, Word lock file |
| `governance\` | Did not exist |
| `working\` | Did not exist |
| Git | No `.git` in any folder; `gh` not installed; `~/.ssh` absent |
| Toolchain | Python 3.14.7, Git 2.55.0.windows.3, winget 1.29.380; no Node, no Bun |

The V1 method relied on `~/.opencode/AGENTS.md` and two manually loaded files.
OpenCode V2 loads `~/.config/opencode/AGENTS.md` and auto-discovers `AGENTS.md`
upward from the workspace, so the old paths could not be reused as-is.

## Context

TASK0 requires the old three-layer logic to be rebuilt on this machine, one
document or method at a time, with user validation between increments. The
requested levels are TOP0 (user/computer), TOP1 (GRAI agent), TOP2
(`Grey_Eye_<name>` project), with a better architecture for security, folder
consistency, reliability, and access.

Two constraints shaped this increment:

1. `to_do_comments.txt` requires a `/working` system whose notes carry the date,
   the related project, and the full previous state — without duplicating a
   `working\` folder inside every project.
2. `to_do_comments.txt` redefines the documentation rule: 200 lines is a
   guideline, not a cap; characters matter as much as lines; architecture and
   lead-governance documents may be longer when one-way interpretation demands
   it; a star architecture (short hub, linked spokes) keeps documents short
   without losing meaning.

TASK1 (School) depends on where TOP2 projects will live, so the project path
had to be fixed before any move.

## Decisions

Locked with the user on 2026-10-26, before implementation:

| Topic | Decision |
|---|---|
| TOP2 layout | `Grey_Eye\projects\Grey_Eye_<Name>\` |
| Git | Local-only for now; no remote, no push |
| GitHub | Deferred; starts only after the user validates step 0.6 |
| Agents | Lean set: `grai`, planner, architect, code-reviewer, security-reviewer, doc-updater |
| Data policy | Farm local-only; School private; Fly private until released |
| Working notes | One central `Grey_Eye\working\`; no per-project copies |
| `Content\` | Out of scope for TASK0 |

Derived decisions:

- **Three levels, three roots.** TOP0 owns the machine and secrets, TOP1 owns
  GRAI and governance, TOP2 owns one project. No level reaches into another's
  concerns.
- **GRAI is both a folder and an agent.** The folder is the home; `grai` is the
  runtime persona, so TOP1 is a real agent rather than a naming convention.
- **Single working store with a project field.** Avoids per-project duplication
  and keeps one audit trail.
- **Handoffs move to `working\handoff\`.** Added after the user's 2026-10-26
  instruction; filename carries date and time.
- **`Default Project` maps to `Grey_Eye_QGIS`.** Inferred from
  `Default Project\start\SPEC.md` (QGIS → Excel pipeline). To be confirmed in
  0.4/0.5 before any move.

Rejected alternatives: monorepo (mixed visibility, personal-data risk),
sibling project roots (projects detached from the GRAI workspace), keeping
direct folders (projects mixed with governance/working/memory), porting the old
26-agent/90-command ECC set (context bloat, broken references), GitHub first
(local structure must be stable before remotes).

## What changed

Created:

| File | Lines | Chars | Role |
|---|---:|---:|---|
| `governance\ADR-001-three-level-environment-v2.md` | 208 | 8,815 | Accepted architecture decision |
| `working\README.md` | 100 | 4,090 | Rules, naming, handoff convention, required fields |
| `working\_TEMPLATE.md` | 51 | 1,320 | Reusable blueprint for every validated increment |
| `working\handoff\2026-10-26_1226_task0-0.1-handoff.md` | 152 | 6,276 | Consumed handoff from the previous session |

Operations:

1. Wrote the three 0.1 files with ADR status `Proposed — awaiting user
   validation`.
2. Added the **Documentation standard** section to the ADR and rule 10 to
   `working\README.md`.
3. Moved `working\_HANDOFF.md` to
   `working\handoff\2026-10-26_1226_task0-0.1-handoff.md`; added `Archive path`
   and status `Consumed` to its header.
4. Added the **Handoffs** section to `working\README.md` and the handoff bullet
   to the ADR cross-cutting rules.
5. After validation: ADR status set to `Accepted — 2026-10-26`, all six
   checklist items ticked, footer changed to the accepted form.

Not changed: global OpenCode config, project folders, `PREVIOUS`, `Content\`,
Git state, `to_do.txt`.

## Evidence

Character and line counts (primary size signal per the new rule):

```
governance/ADR-001-three-level-environment-v2.md: lines=208, chars=8815
working/README.md: lines=100, chars=4090
working/_TEMPLATE.md: lines=51, chars=1320
working/handoff/2026-10-26_1226_task0-0.1-handoff.md: lines=152, chars=6276
```

Working tree after 0.1:

```
governance/ADR-001-three-level-environment-v2.md
working/README.md
working/_TEMPLATE.md
working/handoff/2026-10-26_1226_task0-0.1-handoff.md
```

Verification commands used:

```bash
python -c "from pathlib import Path; t=Path(p).read_text(encoding='utf-8'); print(len(t))"
find working governance -type f | sort
grep -n -E '^\*\*Status|Documentation standard|total characters' governance/ADR-001-three-level-environment-v2.md
ls -la ~/.opencode ~/.config/opencode
opencode --version; python --version; git --version
git config --global --list   # empty
gh auth status               # command not found
```

Machine facts confirmed by those commands: OpenCode v2.1.4, Python 3.14.7, Git
2.55.0.windows.3, no global `AGENTS.md`, no `~/.ssh`, no `gh`, no Git identity
configured.

## User validation

2026-10-26 — validated as written. The user answered the 0.1 question with
**"Validate as written"**, covering all six items: layer boundaries, project
naming, local-only Git with GitHub deferred to 0.7, central working model,
`Content\` out of scope, lean agent set.

Earlier corrections folded into this increment:

- 2026-10-26 — documentation length is a guideline tied to meaning and total
  characters, not a hard line cap.
- 2026-10-26 — all handoffs must live in a `handoff` subfolder of `working\`,
  with date and time in the filename.

## New state

TOP0 / TOP1 / TOP2 and the working system are decided and recorded. The ADR is
the reference for every later increment; it is Accepted, not proposed.

How to verify:

1. `governance\ADR-001-three-level-environment-v2.md` line 3 reads
   `Accepted — 2026-10-26` and all six checklist boxes are ticked.
2. `working\README.md` documents naming, handoff rules, and required fields.
3. `working\handoff\` contains the consumed 0.1 handoff with a timestamped name.
4. `governance\` and `working\` are the only new folders; the workspace root is
   otherwise unchanged.

A fresh session in `C:\Users\Admin\Documents\Grey_Eye` should read the ADR and
`working\README.md` first. `NEXT_BUILD.txt` and the workspace `AGENTS.md` do not
exist yet; they arrive in 0.3.

## Next increment

**0.2 — TOP0 MACHINE.** Create `~/.config/opencode/AGENTS.md` (machine identity
and universal safety rules) and update `~/.config/opencode/opencode.jsonc`
(model, global permissions, secret policy), without project details.

Validation: open a fresh session outside `Grey_Eye` and confirm the TOP0
identity loads and the config validates.

It follows because TOP0 is the first automatic load in the chain; TOP1 cannot be
tested until TOP0 exists.

## Follow-ups

- Confirm `Default Project` → `Grey_Eye_QGIS` before moving it (0.4/0.5).
- Update the TASK1 path in `to_do.txt` to
  `projects\Grey_Eye_School\GeoData\Prepa` (0.4).
- Archive `PREVIOUS` into `archive\` and rename old `AGENTS.md` files to
  `AGENTS.previous.md` so V2 cannot inject them (0.5).
- Remove the Word lock file `~$tup_Instructions_OpenCode.docx` after confirming
  no Word process holds it (0.5).
- Git and GitHub remain deferred; trigger is user validation of 0.6, then 0.7.
- No offsite backup exists until 0.7; step 0.6 adds a local backup script.
- One `task-completed\` entry is written at TASK0 close-out (0.8), not per
  increment.

## Related docs

- `governance\ADR-001-three-level-environment-v2.md` — accepted decision
- `working\README.md` — working and handoff rules
- `working\_TEMPLATE.md` — note blueprint
- `working\handoff\2026-10-26_1226_task0-0.1-handoff.md` — consumed handoff
- `to_do.txt` — TASK0 / TASK1 source
- `to_do_comments.txt` — documentation and working-folder conditions
