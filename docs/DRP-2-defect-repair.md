# DRP-2 — Defect Repair Procedure

**Status:** validated 2026-10-31 by the owner.
**Layer:** TOP1 (GRAI). Applies to the workspace and to any TOP2 project.
**Lineage:** DRP-1 failed a cold-agent test on 2026-10-31. This is what that failure taught.

## What this procedure is for

A session ends badly: work is claimed and not done, done and not claimed, or done and
waiting for a verdict nobody recorded. The next session reads the record, believes it,
and either rebuilds what exists or continues from what does not. DRP-2 makes the record
match the disk before anything new is built.

## Severity — the rule that governs every decision below

> **Duplicated work is a cost. Unrecoverable loss is the failure.**

Redoing a well-scoped increment wastes a session and is accepted. Being unable to
continue — no record, no artefact, no path forward — is what DRP-2 exists to prevent.
When a choice appears between a cheap repair and a complete one, take the cheap one and
record the remainder. When a choice appears between deleting a doubtful artefact and
keeping it, **keep it**.

## The three sentences the procedure is built on

> A queue is a **plan**. A note is a **claim**. A file is a **fact**.

Every step moves one row from plan or claim into fact — or admits it cannot.

---

## S1 — Locate

DRP-1 said "read the note" and never said how one is obtained. A cold agent found it only
because the filename advertised itself. Discovery must be a step, not a gift.

Search predicate, depth 2, excluding `archive\`, `memory\`, `backups\`:

```
find . -maxdepth 2 -type f \( -iname '*note*' -o -iname '*error*' -o -iname '*repair*' \
     -o -iname '*todo*' -o -iname '*broken*' \) -printf '%TY-%Tm-%Td %TH:%TM %p\n'
grep -ril 'error\|repair\|broken\|wrong path\|failed' --exclude-dir={archive,memory,backups} .
```

- **Several candidates:** newest mtime wins. The losers are listed as *read, not used*, so
  a later run does not re-litigate them.
- **Not found:** stop and report "no artefact". Never reconstruct one from memory.
- **Named only by its own filename:** proceed, and log the discovery as accidental.
- `Last agent error to repair..txt` — the double dot is recorded, not silently normalised.

## S2 — Qualify the artefact

DRP-1 assumed a defect list. The artefact was a corpse: the failing agent's reasoning,
cut mid-sentence. A **provenance card** is mandatory before any extraction.

| Field | How it is determined |
|---|---|
| Kind | verbatim transcript · defect list · third-party summary · owner scratchpad |
| Author | who wrote the words, and who saved the file |
| Time | mtime, compared with the events it describes |
| Truncation | does it end mid-thought? |
| Implications | workspace paths · external paths · none |

Kind decides the reading. **A transcript is testimony about what an agent believed; it is
never evidence of what is true.** A note that names no defect yields no defect — say so
rather than manufacturing one to fill the template.

**External implications** are read one named file at a time. Never glob `.opencode\` or
`.config\opencode\` — `secrets.env` is adjacent to both.

## S3 — Baseline

- Freeze: no build, no repair.
- Inventory `task\working\`, `task\task-completed\`, and root `.md`/`.txt` with mtimes.
- **Exclude `archive\`** — immutable history, and the source of most false `# 1-line:` hits.
- `git status` and `git log --oneline -10` for **every** repo under `projects\`.
- Snapshot to a path the owner nominates; if none is nominated, use `%TEMP%\opencode\` and
  flag it provisional. An absent owner does not block the run.

## S4 — Precedence

Three records disagreed and DRP-1 offered no arbiter.

| Rank | Source | Weight |
|---|---|---|
| 1 | A re-run command's output | fact |
| 2 | git state of the file | fact |
| 3 | file content and mtime | fact |
| 4 | `task\task-completed\` entry | claim, terminal |
| 5 | `task\working\` note or handoff | claim, if it carries a command |
| 6 | project `NEXT_BUILD.md`, then `NEXT_BUILD.txt` | plan, weakest |

A queue is never evidence of state. A note without a command is class B from birth.

## S5 — Sweep, both directions, and find the cause

- **O-list — record ahead of disk.** Claim says done, disk disagrees.
- **U-list — disk ahead of record.** Work exists, record says `NEXT` or is silent.
- **C-list — cause.** Compare the mtime of the record with the mtimes of the artefacts it
  describes. The order of writes is the diagnosis. On 2026-10-31 this single comparison
  explained the whole defect: queues written 11:11, spokes landed 11:38–11:46.

`U` is found by walking recent mtimes and `git status`, never by reading the queue. Without
the cause, the repair is "add a line" and the divergence recurs.

## S6 — Prove or declare

- Run the deciding command for each claim. Output, never summary.
- **If no command is recorded**, the claim is **B (unproven)** and gets a row in the
  **evidence-command debt**. That debt is a workspace-level finding, not a per-run detail.
- **Audit before you run.** Any script is checked first:
  `grep -nE "open\([^)]*['\"](w|a)\|os\.remove\|shutil\.\|unlink\|rmtree" file`. No write
  ops, or it does not run.
- **Disposable evidence.** Record *where the deciding command lives*, not just that it ran.
  `%TEMP%\opencode\` is not storage: the only proof of T1R.4 existed in a temp folder and
  would have vanished with a cleanup. Evidence that lives in a temp folder is debt.

## S7 — Register

One row per defect: **location · class · blast radius · deciding command · proposed action**.

| Class | Meaning | Repair |
|---|---|---|
| **O** | record ahead of disk | remove or correct the claim |
| **U** | disk ahead of record | record the fact |
| **P** | **pending gate unrecorded** — work done, a human verdict outstanding, record silent | record the pending gate; do not re-run the work |
| **B** | unproven — no evidence recorded | re-run, or declare *unknown* |
| **C** | misdescribed — the record is wrong about the state | superseding note |
| **D** | weak gate — a false claim passed | fix the check, not only the file |

**P is the class DRP-1 lacked and DRP-2 discovered in operation.** It is neither `O` nor
`U`: the record is not wrong, it is silent about a decision still owed. Its damage is not
contradiction but duplication — and per the severity rule, that is a cost, not a failure.

Out-of-scope findings are **deferred**, never silently fixed. **Ambiguity is a row, not a
guess**: state both readings and let the owner choose.

## S8 — Gate

The owner approves the register and the scope. Nothing is written before this.

## S9 — Repair

- One unit = one command + its output + accept-or-reject, per ADR-003.
- Scope does not widen without a new row and a new approval.
- On duplicate work: **keep the most recent artefact the owner validated.** Do not merge
  two versions silently; do not keep both as equals.
- **Originals are never edited into truth.** A false note gets a superseding document; its
  bytes stay as they are.

## S10 — Close

- Class `D`: name the check that would have caught it, and place it.
- Superseding note; the false original untouched.
- One `task\task-completed\` entry, opening `# 1-line:`.
- The evidence-command debt is filed even when every defect is closed.

---

## What DRP-2 still cannot do

- Repair a unit with **no** evidence anywhere — it is listed `unknown`, not fixed.
- Detect a false record that happens to agree with the disk.
- See work that left no artefact at all.
- Decide owner intent. It presents readings; the owner chooses.

## Acceptance test for the procedure itself

DRP-2 passes only if a **cold agent, given DRP-2 and the workspace root and nothing else**,
finds the artefact, produces a provenance card, and reports the O-list, the U-list and the
C-list without being told where to look. That is the test DRP-1 failed.

## Record of what each version cost

| Version | Failure | Fix carried into the next |
|---|---|---|
| DRP-1 | no discovery step; no provenance; one-directional (overclaim only) | S1, S2, U-list |
| DRP-2 | no class for an abandoned gate; no causation step; no rule for evidence living outside the workspace | P, C-list, disposable-evidence rule |

Gaps found while running this procedure are logged in place, in the working note of the
run, not reconstructed afterwards.

## Related docs

- `GOVERNANCE.md` — rules 3, 4, 8, 10
- `governance\ADR-003-parallel-increments-and-grouped-validation.md`
- `task\working\README.md` — note and handoff format
- `docs\project-template.md` — TOP2 shape
