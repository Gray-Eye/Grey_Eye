# 1-line: T1R.4 recovery — DRP-2: abandoned T1R.4 gate recovered, defect class P added

# DRP-2 first run — abandoned T1R.4 gate recovered

| Field | Value |
|---|---|
| **Date** | 2026-10-31 |
| **Related project** | GRAI, acting on `Grey_Eye_School` |
| **Layer** | TOP1 → TOP2 |
| **Increment** | DRP-2 (first run of the procedure; not a queue increment) |
| **Status** | validated |

## Previous state

- `NEXT_BUILD.txt:80` and `projects\Grey_Eye_School\NEXT_BUILD.md:56` both read
  `T1R.4 … NEXT`.
- Four T1R.4 spokes existed on disk, untracked: `reference\{en,fr}\04_drone.md` and
  `reference\{en,fr}\00_transversal.md`.
- No T1R.4 working note, no T1R.4 handoff in `working\handoff\`.
- A handoff sat at `C:\Users\Admin\.opencode\plan\T1R.4-fr-handoff.md`, outside the
  workspace, stating that gate units A/B/C had been presented and never answered.
- A root file `Last agent error to repair..txt` recorded the failing session's reasoning.

## Context

The previous session executed T1R.4, verified it, and presented a gate. The owner never
answered. The session then failed on a tooling path confusion, wrote its handoff to a Plan
directory, and its last words were saved at the workspace root. Nothing recorded that a
gate was open.

DRP-1 had been written for the opposite defect — a record that overclaims. A cold-agent
test showed it would have reported "no defect" here. DRP-2 was written from that failure
and run on the real case the same day.

## Decisions

1. **Snapshot to `%TEMP%\opencode\`.** Touches neither `backups\` nor `archive\`, raises no
   rule-8 question, and is disposable.
2. **The Plan-directory path confusion is deferred.** It is a TOP0 tooling defect, not a
   workspace record defect. Repairing it here would be scope creep.
3. **Two readings registered, not one chosen.** The artefact supports "tooling failure" and
   "stranded handoff". They produce different registers.
4. **`P` added as a defect class.** Work done, gate open, record silent is neither `O` nor
   `U`. DRP-2 discovered the gap while running.
5. **No edit to the root `.txt`.** The owner approved "originals untouched". Supersession is
   this note; the fragment keeps its bytes.
6. **The four T1R.4 spokes were not committed.** Acceptance of gate units A/B/C is still the
   owner's, and rule 4 forbids a note before validation.

## What changed

| File | Change |
|---|---|
| `docs\DRP-2-defect-repair.md` | created — the procedure: discovery, provenance, precedence, bidirectional sweep with cause, class `P`, disposable evidence, severity rule |
| `NEXT_BUILD.txt` | `T1R.4 … NEXT` → `EXECUTED, GATE PENDING  2026-10-29`, with the verified counts and the handoff path |
| `projects\Grey_Eye_School\NEXT_BUILD.md` | same change, project-level detail |
| `working\handoff\2026-10-29_1206_T1R.4_fr-handoff.md` | copied from `.opencode\plan\`; **the original is intact** |
| `working\task1R\2026-10-31_DRP-2_abandoned-gate-recovery.md` | this note |

Nothing was moved, deleted, or rewritten. No commit was made.

## Evidence

**The record was silent, the disk was not.**

```
$ git -C projects/Grey_Eye_School status --short
?? GeoData/Prepa/reference/en/00_transversal.md
?? GeoData/Prepa/reference/en/04_drone.md
?? GeoData/Prepa/reference/fr/00_transversal.md
?? GeoData/Prepa/reference/fr/04_drone.md
$ git -C projects/Grey_Eye_School log --oneline -1
48c6689 T1R.3: Geomatique spoke, 11 records EN + FR
```

**The spokes are complete, both languages.**

```
en: sections=53 hours=1170
fr: sections=53 hours=1170
```

**The checkers were audited before use, then run.**

```
$ grep -nE "open\([^)]*['\"](w|a)|os\.remove|shutil\.|\.unlink|rmtree" t1r4_check.py t1r4_check_fr.py
NO WRITE OPS FOUND
$ python t1r4_check.py
records checked: 8
errors: 0
  note 04_drone.md:DR-VEC-01: 5 evidence for 6 key_knowledge
  note 04_drone.md:DR-MIS-01: 5 evidence for 6 key_knowledge
  note 04_drone.md:DR-MIS-02: 5 evidence for 6 key_knowledge
  note 04_drone.md:DR-TRT-01: 5 evidence for 6 key_knowledge
$ python t1r4_check_fr.py
00_transversal.md: EN 1 records, FR 1 records, hours FR 18
04_drone.md: EN 7 records, FR 7 records, hours FR 178
errors: 0
```

**The cause was an ordering, not a lie.**

```
2026-10-29 11:11  NEXT_BUILD.txt, School/NEXT_BUILD.md, Prepa/README.md
2026-10-29 11:38  reference/en/00_transversal.md
2026-10-29 11:45  reference/en/04_drone.md
2026-10-29 11:46  reference/fr/04_drone.md
```

The queues were written **27 minutes before** the work they describe. A cold session
reading them rebuilds T1R.4 from zero.

**The artefact's own claim was false.**

```
$ ls C:/Users/Admin/.config/opencode/plan/T1R.4-fr-handoff.md
No such file or directory
$ ls -la C:/Users/Admin/.opencode/plan/
-rw-r--r-- 8887 2026-10-29 12:06 T1R.4-fr-handoff.md
```

The fragment ends "even .opencode\plan is being blocked" (mtime 12:09). The file it
describes landed there at 12:06 — three minutes earlier. The failure was transient.

## Supersession

`Last agent error to repair..txt` is **superseded as a defect record** by this note. Its
closing claim is false against disk. It is **not** edited: it remains the verbatim record of
what the failing session believed, which is the useful part. A reader arriving at the root
file should reach this note through `NEXT_BUILD.txt` and the DRP register.

Its content, qualified: a verbatim, truncated reasoning fragment; author unknown (agent
words, owner save); implication paths all outside the workspace; **no workspace defect named.**

## User validation

The owner approved units U1–U4 in full, with this correction of severity:

> "a duplicate work/session is wasted resources but nothing more. Starting back from the
> last evident done work is ok. Recovering is a bonus, especially for very long tasks. In
> case of duplicate, just keep the last up-to-date build validated by user. If the worst
> scenario is redo the work, we're fine. If it's we are lost and can't continue, that is a
> problem."

That sentence became the severity rule at the head of DRP-2, and the "keep the most recent
validated artefact" rule in S9.

## New state

- Both queues state `T1R.4 … EXECUTED, GATE PENDING  2026-10-29`.
- The T1R.4 handoff is in `working\handoff\` under the README naming rule; the Plan-directory
  original remains.
- `docs\DRP-2-defect-repair.md` exists and is validated.
- T1R.4 remains **uncommitted and unvalidated**. Four untracked spokes, one open gate.

## Next increment

Answer T1R.4 gate units **A (Drone FR), B (Transversal FR), C (EN drone corrections)** — then
update hubs, `NEXT_BUILD.md`, `Prepa\README.md`, `NEXT_BUILD.txt`, write the T1R.4 note, and
commit locally. Then T1R.5.

## Follow-ups

| # | Item | Class | Note |
|---|---|---|---|
| 1 | **Evidence-command debt.** No `DONE` in the workspace records the command that proves it. TASK0 0.1–0.8, W1–W3, T1R.1–T1R.3 are all unproven by construction. | B | Proposed, not filed: a queue line or a TASK2 entry. The owner decides where it lives. |
| 2 | **Disposable evidence.** The only proof of T1R.4 lives in `%TEMP%\opencode\`. One cleanup and it is gone. | B | Mitigation for the next increment: copy the checkers into the project, not the temp folder. |
| 3 | **Coverage 5/6 — resolved, no defect.** The four drone records map 6 `key_knowledge` items onto 5 evidence entries; one evidence covers two items in each case (DR-VEC-01 K2+K6←E1; DR-MIS-01 K6←E2; DR-MIS-02 K1+K2←E1; DR-TRT-01 K3←E2). No item is untested. | D | The count is a proxy, the mapping is the truth. `t1r4_check.py:125` keeps its note; padding to 6/6 was rejected as counter-satisfying. Replace the count test with a mapping test in `verify_task1.py` at T1R.8. |
| 4 | Plan-mode path resolution (`.config\opencode` vs `.opencode`). | — | Deferred to TOP0. |

## Related docs

- `docs\DRP-2-defect-repair.md`
- `working\handoff\2026-10-29_1206_T1R.4_fr-handoff.md`
- `GOVERNANCE.md` rules 3, 4, 8, 10
- `governance\ADR-003-parallel-increments-and-grouped-validation.md`
- `projects\Grey_Eye_School\GeoData\Prepa\schema\chapter-record.md`
