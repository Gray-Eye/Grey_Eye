# 1-line: 0.3 TOP1 GRAI

# Working Note — 0.3 TOP1 GRAI

- **Date:** 2026-10-26
- **Related project:** GRAI
- **Layer:** TOP1
- **Increment:** 0.3
- **Status:** validated

## Previous state

After 0.2, TOP0 was complete and enforcing. The workspace itself had no
identity: only `governance\` and `working\` existed.

| Item | State before 0.3 |
|---|---|
| `Grey_Eye\AGENTS.md` | Did not exist |
| `Grey_Eye\GOVERNANCE.md` | Did not exist |
| `Grey_Eye\NEXT_BUILD.txt` | Did not exist; the queue lived in chat |
| `Grey_Eye\opencode.jsonc` | Did not exist; only the global config applied |
| `Grey_Eye\.opencode\agents\` | Did not exist; no workspace agent |
| `docs`, `scripts`, `task-completed`, `memory`, `backups`, `archive`, `projects` | Did not exist |
| Default agent inside `Grey_Eye` | `build` |

Root still held `Content`, `Default Project`, `Farm`, `Fly`, `PREVIOUS`,
`School`, two `.docx`, `to_do.txt`, `to_do_comments.txt`, and one Word lock file.

## Context

0.1 decided the architecture, 0.2 built the machine layer. 0.3 had to make
TOP1 real: an identity that loads automatically, rules that cannot be missed, a
queue that survives a context reset, an agent named `grai`, and the folders the
rest of the plan writes into.

The constraint from the ADR: TOP1 owns identity, governance, memory, routing,
shared agents, queue, and working notes — and holds no project code.

## Decisions

| Decision | Reason |
|---|---|
| `GOVERNANCE.md` is loaded through `instructions` | Rules that must never be missed cannot depend on the agent remembering to open a file |
| `AGENTS.md` holds identity and routing only, no rules | Avoids duplicating rule text between two always-loaded files |
| `grai` is `default_agent` for the workspace | TOP1 is an agent, not just a folder; the persona adds habits, not law |
| Persona in `.opencode\agents\grai.md`, mode `primary` | Discovered automatically, versionable with the workspace, no JSON duplication |
| `Content` edits denied at workspace level | Second lock on the TASK0 constraint; reads stay allowed so a file can be named |
| `memory\` and `backups\` created empty | Deny rules need real targets; both are already unreadable to agents |
| `.gitignore` written before Git exists | Memory, backups, and secrets must never be staged by accident in 0.7 |
| `.opencode/state/` ignored | Local OpenCode state is not workspace content |
| 0.2b placed after 0.6 | User instruction: the fallback arrives after the local plan, not before |
| `projects\` created empty | Moves belong to 0.4 and 0.5, not to the identity increment |

Alternative rejected: putting the ten rules directly in `AGENTS.md`. It would
have duplicated `GOVERNANCE.md` or emptied it, and two copies of a rule drift.

## What changed

Created:

| File | Lines | Chars |
|---|---:|---:|
| `AGENTS.md` | 77 | 2,782 |
| `GOVERNANCE.md` | 51 | 2,202 |
| `NEXT_BUILD.txt` | 30 | 1,282 |
| `opencode.jsonc` | 15 | 447 |
| `.opencode\agents\grai.md` | 50 | 1,929 |
| `.gitignore` | 18 | 207 |

Created empty folders: `docs\`, `scripts\`, `task-completed\`, `memory\`,
`backups\`, `archive\`, `projects\`.

After validation: `NEXT_BUILD.txt` marks 0.3 `DONE 2026-10-26` and 0.4 `NEXT`.

Not changed: project folders, `PREVIOUS`, `Content\`, Git state, TOP0 config.

## Evidence

Agent registration:

```
$ opencode debug agents | grep grai
"id": "grai",
"mode": "primary",
"description": "GRAI — Grey Eye workspace agent..."
```

The persona body appears as the agent's `system` prompt, so the Markdown body is
what the runtime uses.

Config merge, global then workspace:

```
document C:\Users\Admin\.config\opencode\opencode.jsonc
    model = {'providerID': 'opencode', 'model': 'deepseek-v4.1-flash-free'}
    permissions = 22
document C:\Users\Admin\Documents\Grey_Eye\opencode.jsonc
    default_agent = grai
    instructions = ['GOVERNANCE.md']
    permissions = 2
```

Fresh session in `Grey_Eye`, which came up as GRAI and read the queue:

```
$ opencode run "Reply in at most 3 lines: who are you, and which increment is
  marked active in NEXT_BUILD.txt?"
> grai · deepseek-v4.1-flash-free
I am GRAI, Gui Rho's workspace agent for Grey Eye (TOP1). The active queue
entry is TASK0, increment 0.3 — marked IN PROGRESS. Evidence: NEXT_BUILD.txt line 9.
```

Both `AGENTS.md` and `GOVERNANCE.md` were injected into the running session the
moment they were written, which demonstrates the loader rather than the file's
existence.

## User validation

2026-10-26 — validated. The user confirmed the identity, the governance hub and
its automatic loading, the queue order with 0.2b after 0.6, `grai` as default
agent, the folder skeleton, and the absence of any move. Answer:
"I validate".

## New state

Any session opened inside `Grey_Eye` now starts as GRAI, with TOP0 rules, the
workspace identity, and the governance hub already active, and with
`NEXT_BUILD.txt` as the queue.

How to verify:

```bash
cd C:\Users\Admin\Documents\Grey_Eye
opencode debug agents        # grai, mode primary
opencode debug config        # workspace document: default_agent, instructions
opencode run "Who are you and what is the active increment?"
```

Expected: the answer names GRAI and TASK0 increment 0.4.

## Next increment

**0.4 — TOP2 template and `Grey_Eye_School` skeleton.** Define the fixed project
skeleton, create `projects\Grey_Eye_School\` with `AGENTS.md`,
`NEXT_BUILD.md`, `README.md`, `docs\`, `src\`, `tests\`, `data\`, `output\`,
`.gitignore`, and place the TASK1 work under `GeoData\Prepa`.

Validation: a session opened in the project loads global → GRAI → project, and
the TASK1 path is ready without moving the legacy `School\` folder yet.

## Follow-ups

- The `Content` edit guard is configured but untested; testing it would require
  writing inside `Content\`, which governance forbids.
- `projects\` is empty until 0.4/0.5.
- Legacy `School\` stays at the root until 0.5; TASK1 waits for 0.4.
- **0.2b — TOP0 fallback provider (Google key)** stays scheduled after 0.6.
- Free-tier monitoring stays manual: `opencode stats --cost --models` plus
  request failures.
- `~/.opencode/` (V1 bin path) and the Word lock file are 0.5 cleanup items.
- A handoff for 0.4 was written after validation:
  `working\handoff\2026-10-26_1307_task0-0.4-handoff.md`.

## Related docs

- `governance\ADR-001-three-level-environment-v2.md` — accepted architecture
- `working\2026-10-26_0.1_architecture-decision.md` — 0.1 increment
- `working\2026-10-26_0.2_top0-machine.md` — 0.2 increment
- `Grey_Eye\AGENTS.md`, `GOVERNANCE.md`, `NEXT_BUILD.txt` — produced by this increment
