# ADR-001: Three-Level Environment — MACHINE → GRAI → PROJECT

**Status:** Accepted — 2026-10-26 — **amended 2026-10-28 by
`ADR-002-workspace-topology.md`** (project list, QGIS as a tool folder, `Content\`
retired, rule 3 clarified); **amended again 2026-11-26 by
`ADR-005-workspace-refinement.md`** (`GE_` names, open project set, `task\`
topology). The body below is kept as written: history is not rewritten.
**Date:** 2026-10-26
**Validated by:** user, 2026-10-26 — see `working\task0\2026-10-26_0.1_architecture-decision.md`
**Supersedes:** `ADR-001-workspace-layer-protocol` (2026-06-18, OpenCode V1)
**Related:** `to_do.txt` TASK0, `to_do_comments.txt`

---

## Context

The previous environment used a three-layer method built for OpenCode V1:

| Old layer | Old path | Problem on this machine |
|---|---|---|
| Layer 0 — User | `~/.opencode/AGENTS.md` | V2 loads `~/.config/opencode/AGENTS.md` instead |
| Layer 1 — Workspace | `Active/AGENTS.md` | Workspace is now `C:\Users\Admin\Documents\Grey_Eye` |
| Layer 2 — Project | `Repos/<project>/AGENTS.md` | Projects are `Farm`, `Fly`, `School`, `Default Project`, with no shared skeleton |

Current machine facts:

- OpenCode V2.1.4 at `C:\Users\Admin\.opencode\bin\opencode`
- Global config at `C:\Users\Admin\.config\opencode\` — currently minimal
- No global `AGENTS.md`, no workspace `Grey_Eye\AGENTS.md`
- Old logic exists only in `PREVIOUS\AGENTS.md` and `PREVIOUS\opencode-work-version-master\config\AGENTS.md`
- No Git repositories, no `gh` CLI, no SSH keys
- `Content\` holds conversation logs and is out of scope for TASK0

OpenCode V2 auto-discovers `AGENTS.md` upward: global first, then each directory from the workspace toward home. This maps directly onto TOP0 / TOP1 / TOP2 and removes the old manual-loading weakness.

---

## Decision

| Level | Entity | Root | Owns |
|---|---|---|---|
| **TOP0** | MACHINE / User | `C:\Users\Admin\.config\opencode\` | Runtime, model and providers, global permissions, machine identity, secrets |
| **TOP1** | GRAI — Gui Rho AI | `C:\Users\Admin\Documents\Grey_Eye\` | Identity, governance, memory, routing, shared agents/skills, queue, working notes |
| **TOP2** | `Grey_Eye_<Name>` | `Grey_Eye\projects\Grey_Eye_<Name>\` | Project code, docs, data, tests, project rules |

### TOP0 — MACHINE

```
C:\Users\Admin\.config\opencode\
├── AGENTS.md        # machine/user identity + universal safety rules
├── opencode.jsonc   # model, providers, global permissions
├── agents\ skills\ commands\
└── secrets.env      # ACL-protected, never in Git
```

TOP0 is the only level allowed to hold credentials. It does not know project details.

### TOP1 — GRAI

```
C:\Users\Admin\Documents\Grey_Eye\
├── AGENTS.md                 # GRAI identity + project routing
├── GOVERNANCE.md             # short hub, links to spokes
├── NEXT_BUILD.txt            # priority queue
├── opencode.jsonc            # default_agent: grai, workspace permissions
├── .opencode\agents\grai.md  # GRAI agent persona
├── governance\ docs\ scripts\
├── working\                  # one central audit trail
├── task-completed\           # formal one-line task logs
├── memory\ backups\          # local-only, gitignored, ACL
├── archive\                  # immutable history
└── projects\                 # TOP2 projects
    ├── Grey_Eye_School\
    ├── Grey_Eye_Fly\
    ├── Grey_Eye_Farm\
    └── Grey_Eye_QGIS\
```

GRAI is both the workspace identity and an OpenCode agent. The folder is GRAI's home; `grai` is its runtime persona.

### TOP2 — PROJECT

```
Grey_Eye\projects\Grey_Eye_<Name>\
├── AGENTS.md NEXT_BUILD.md README.md
├── docs\ src\ tests\
├── data\ output\             # local, gitignored
└── .gitignore                # prepared for the Git phase
```

Every project uses the same skeleton. No project owns a private `working\` or `task-completed\` folder; all increments and logs are centralized at TOP1 with a project field.

### Cross-cutting rules

- **Working notes:** one central `Grey_Eye\working\`; no per-project working folders.
- **Handoffs:** live in `working\handoff\` with a `YYYY-MM-DD_HHMM` filename; they are transport documents, not validated notes.
- **Task logs:** one central `Grey_Eye\task-completed\`; each entry records `Project` and `Layer`.
- **Archive:** `Grey_Eye\archive\` is immutable history. Old `AGENTS.md` files there are renamed to `AGENTS.previous.md` so V2 cannot inject them.
- **Memory and backups:** local-only, gitignored, denied to normal agent reads.
- **Content:** `Grey_Eye\Content\` is a conversation-log folder; TASK0 leaves it untouched.

### Auto-loading contract

1. `~/.config/opencode/AGENTS.md` — TOP0 identity and universal rules
2. `Grey_Eye\AGENTS.md` — GRAI identity and routing
3. `Grey_Eye\projects\Grey_Eye_<Name>\AGENTS.md` — project identity and rules

There is no manual loading of TOP0 or TOP1. The arrival protocol remains: read `NEXT_BUILD.txt`, ask one project question, confirm the target project.

### Documentation standard

- 200 lines is a guideline, not a hard limit. Never drop meaning to hit a number.
- Measure both lines and characters; total characters is the primary size signal.
- Architecture and lead governance documents may be longer when one-way interpretation requires it.
- Use a star architecture: a short hub with linked, single-topic spokes.
- Technical explanations require evidence and must not leave room for double meaning.

---

## Security

| Concern | Decision |
|---|---|
| Secrets | `~/.config/opencode/secrets.env` or Windows env vars; referenced as `{env:...}`; never committed |
| Memory / brain | `Grey_Eye\memory\` local-only, ACL-protected, gitignored, denied to agent reads and edits |
| Backups | `Grey_Eye\backups\` local-only and gitignored |
| Personal data | `Grey_Eye_Farm` local-only; `Grey_Eye_School` private; `Grey_Eye_Fly` private until released |
| Agent permissions | Deny secrets/memory/backups; ask before destructive shell commands and pushes; reviewers read-only |
| GitHub | Deferred; no remote or push in the local phase |
| Pre-push | Secret scan before any future push |

---

## Reliability

- One fixed skeleton per project, validated by a script.
- One central working-note format with previous state, context, evidence, and user validation.
- Local backup script before the GitHub phase.
- `verify` script checks paths, config JSON, stray `AGENTS.md` files, and secret patterns.
- Old `AGENTS.md` files in `archive\` are renamed so they cannot pollute V2 discovery.
- No ZIP files or duplicate snapshots in the active tree after migration.

---

## Access

- Each level has one clear owner and one clear `AGENTS.md`.
- Project visibility is decided per project, not per workspace.
- Reviewer agents are read-only; builder agents have scoped edit access.
- The future GitHub phase maps one local folder to one repository, with an explicit visibility matrix.

### Deferred GitHub phase

Git and GitHub are intentionally deferred until the local environment is validated.

**Trigger:** user validates step 0.6 (local reliability).

Then:

1. Initialize local Git repositories.
2. Install and authenticate `gh`.
3. Audit public and private repositories.
4. Create `grey_eye_history` for Blue Bet and job-finder.
5. Create `Grey_Eye_School`; prepare `Grey_Eye_Fly`.
6. Apply visibility: Farm local-only, School private, Fly private until ready.
7. Push, then fresh-clone and verify.

---

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| Keep the old V1 paths | V2 does not load `~/.opencode/AGENTS.md`; manual loading was unpredictable |
| Monorepo from the start | Mixed visibility, personal-data risk, harder access control |
| Per-project `working\` folders | Duplication and drift; one central template with metadata is simpler |
| Full old ECC agent set | 26 agents and 90 commands caused context bloat and broken references; lean set chosen |
| GitHub first | Local structure must be stable before remotes; risk of publishing wrong files |

---

## Consequences

**Positive**

- Automatic, predictable layer loading.
- Clear ownership from machine to project.
- Consistent folder skeleton and naming.
- Durable audit trail for every validated increment.
- Security boundary around secrets, memory, and personal data.
- GitHub phase can start later without moving files.

**Trade-offs**

- TASK1 path changes from `Grey_Eye\School` to `Grey_Eye\projects\Grey_Eye_School`.
- No offsite backup until the GitHub phase.
- One manual confirmation per project context.

**Mitigations:** update `to_do.txt` and the School queue in step 0.4; create a local backup script in step 0.6; keep the GitHub phase scheduled as step 0.7.

## Validation checklist

- [x] TOP0 / TOP1 / TOP2 boundaries confirmed — 2026-10-26
- [x] `projects\Grey_Eye_<Name>` naming confirmed — 2026-10-26
- [x] Local-only Git and the deferred GitHub trigger confirmed — 2026-10-26
- [x] Central `working\` model and template fields confirmed — 2026-10-26
- [x] `Content\` remains out of scope for TASK0 — 2026-10-26
- [x] Lean agent set confirmed — 2026-10-26

---

## Amendments

| Date | ADR | What it changed |
|---|---|---|
| 2026-10-28 | ADR-002 | Projects are Fly and School only; QGIS is a tool folder inside School; `Content\` retired; rule 3 read as one validation at a time; TASK2 items parked |

Every path and statement above that names `Grey_Eye_Farm`, `Grey_Eye_QGIS`,
`Content\`, or a fourth instruction layer is superseded by ADR-002. The body is
left untouched so the decision of 2026-10-26 stays readable as it was decided.

---

*Accepted 2026-10-26. Supersedes the V1 layer protocol. Amended 2026-10-28.*
