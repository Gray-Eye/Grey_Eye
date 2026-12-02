# 1-line: 0.2 TOP0 MACHINE

# Working Note — 0.2 TOP0 MACHINE

- **Date:** 2026-10-26
- **Related project:** MACHINE
- **Layer:** TOP0
- **Increment:** 0.2
- **Status:** validated

## Previous state

TOP0 existed only as a schema-only config.

| Item | State before 0.2 |
|---|---|
| `~/.config/opencode/AGENTS.md` | Did not exist |
| `~/.config/opencode/opencode.jsonc` | `{ "$schema": ... }` and nothing else |
| `~/.config/opencode/secrets.env` | Did not exist |
| `~/.config/opencode/agents`, `skills`, `commands` | Did not exist |
| Default model | Whatever the session picked (`opencode/deepseek-v4.1-flash-free`) |
| Permissions | V2 base policy only: allow all, ask on `*.env` |
| Update policy | Unset (defaults to `notify`) |

The global config directory also held `cli.json` (theme `matrix`, dark, verbosity
medium, permissions `prompt`), `service.json`, `package.json` with
`@opencode-ai/plugin` 1.18.16, and `node_modules`.

## Context

0.1 fixed the architecture; 0.2 had to make TOP0 real, because it is the first
file and the first permission layer loaded in every session. Nothing about a
project belongs here.

The user chose, on 2026-10-26:

- default model `opencode/deepseek-v4.1-flash-free`;
- create `secrets.env` now, empty, so deny rules have a real target;
- shell posture **A**: routine commands run, destructive ones ask, system
  destruction is refused.

The user also asked how to detect the free-tier limit and requested a Google
fallback provider once the local plan is complete. That is queued as 0.2b.

## Decisions

| Decision | Reason |
|---|---|
| TOP0 holds identity and safety only, no project detail | Keeps the always-loaded layer small and stable |
| Model in `opencode.jsonc`, not in `AGENTS.md` | One place to change it, machine-readable |
| `update: "notify"` | Never install a new OpenCode version mid-increment |
| Permission chain ordered so the last match wins | V2 semantics; deny rules are placed after the broad allow |
| Shell posture A | Prompt fatigue makes "ask everything" weaker in practice; the prompts kept are the irreversible ones |
| `git push` is **ask**, not deny | Step 0.7 needs pushing; a deny would need a config edit to lift |
| `external_directory` ask, temp folder allowed | Blocks wandering outside the workspace, keeps the approved scratch area usable |
| `small_model` removed | Deprecated in the V2 schema and silently dropped by the resolver |
| `secrets.env` holds comments only | No credential exists yet; the path and the deny rule are what matter |

## What changed

Created:

| File | Lines | Chars |
|---|---:|---:|
| `C:\Users\Admin\.config\opencode\AGENTS.md` | 68 | 2,801 |
| `C:\Users\Admin\.config\opencode\opencode.jsonc` | 43 | 2,264 |
| `C:\Users\Admin\.config\opencode\secrets.env` | 10 | 465 |

Content of `AGENTS.md`: user identity, the three levels with roots, six
universal safety rules (secrets, denied paths, destructive commands, remote
writes, `Content\`, personal data), the evidence rule, the one-increment rule,
the session-start sequence, and an explicit list of what TOP0 does not contain.

Content of `opencode.jsonc`: model, `update: "notify"`, and 22 ordered
permissions — secrets (4), memory and backups (8), shell (7), outside
workspace (2), plus the `*.env.example` allow.

Not changed: `cli.json`, `service.json`, `package.json`, `node_modules`, the
workspace under `Grey_Eye`, `Content\`, Git state.

## Evidence

Resolved configuration, after writing:

```
keys: ['$schema', 'model', 'permissions', 'update']
model: {'providerID': 'opencode', 'model': 'deepseek-v4.1-flash-free'}
permissions: 22
```

Fresh session started outside the workspace, in
`C:\Users\Admin\AppData\Local\Temp\opencode`:

```
$ opencode run "Reply with exactly: TOP0 loaded"
TOP0 loaded
```

Identity test, same directory, asking for content that exists only in TOP0:

```
$ opencode run "From your loaded instructions only, no tools: list the TOP0,
TOP1 and TOP2 roots, and quote universal safety rule 2."
- TOP0: C:\Users\Admin\.config\opencode\
- TOP1: C:\Users\Admin\Documents\Grey_Eye\
- TOP2: Grey_Eye\projects\Grey_Eye_<Name>\
- Rule 2: "Never read, write, move, or delete anything under */memory,
  */backups, or any *secrets.env."
```

Deny rule enforcement, attempting to read the secrets file:

```
{"error":{"type":"permission.rejected","message":"Permission denied: read"}}
```

That rejection is the proof that permission rules are enforced, not merely
declared.

## User validation

2026-10-26 — validated. The user confirmed the TOP0 identity, the model and
update policy, the permission set, the empty denied `secrets.env`, and the
queued fallback provider. Answer: "I validate, continue".

Earlier in the same increment the user approved: model
`opencode/deepseek-v4.1-flash-free`, `secrets.env` created empty, shell posture
**A**.

## New state

Every session on this machine, in any folder, now loads a machine identity that
names the user, defines the three levels, and states the safety rules. The
config validates and enforces 22 permission rules.

How to verify:

```bash
opencode debug config            # model, permissions, update
opencode debug paths             # config = C:\Users\Admin\.config\opencode
opencode run "Reply with exactly: TOP0 loaded"   # from any directory
```

Expected side effects:

- Reading `.config\opencode` from inside `Grey_Eye` prompts for outside
  workspace access.
- Reading `*secrets.env` is refused.
- `format`, `diskpart`, `shutdown` are refused.

## Next increment

**0.3 — TOP1 GRAI.** Workspace `AGENTS.md`, `GOVERNANCE.md` hub,
`NEXT_BUILD.txt` queue, workspace `opencode.jsonc` with `default_agent: grai`,
`.opencode\agents\grai.md`, and the folder skeleton.

Validation: a fresh session in `Grey_Eye` shows GRAI identity and the queue,
with TOP0 rules still active above it.

## Follow-ups

- **0.2b — TOP0 fallback provider (Google API key).** Queued after the local
  plan, before Git. Requires the user's key; it will live behind `{env:...}`
  or `{file:...}`, never in a tracked file.
- **Free-tier monitoring.** No quota is published. Detect the limit through
  `opencode stats --cost --models` for volume and through request failures or a
  model disappearing from `/models`. The fallback is the mitigation.
- **`external_directory` prompts.** If working on `.config\opencode` from
  `Grey_Eye` becomes noisy, add an explicit allow for that directory in a later
  increment. Not added now because it was not part of the approved posture.
- **`~/.opencode/`** still exists with a `bin` folder only. It is the V1 path;
  nothing reads it. Candidate for cleanup in 0.5.

## Related docs

- `governance\ADR-001-three-level-environment-v2.md` — accepted architecture
- `working\2026-10-26_0.1_architecture-decision.md` — 0.1 increment
- `C:\Users\Admin\.config\opencode\AGENTS.md` — TOP0 identity
- `C:\Users\Admin\.config\opencode\opencode.jsonc` — TOP0 configuration
