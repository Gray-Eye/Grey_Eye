# ADR-003: Parallel increments and grouped validation

**Status:** Accepted — 2026-10-29
**Date:** 2026-10-29
**Amends:** `GOVERNANCE.md` — rule 3
**Related:** `.opencode\agents\grai.md` — § Operating loop, § Delegation

---

## Context

The owner's instruction of 2026-10-29:

> "Tu as beaucoup de tâches à effectuer qui ne sont pas toutes interdépendantes. Tu
> pourrais lancer des subagents pour travailler pendant que tu supervises et regroupes
> les validations en attente. Si tu n'es pas construit comme ça, changes tes
> spécifications. Cette action est prioritaire."

Rule 3, verbatim, as it stands:

> "3. **One validation at a time.** Implement, show evidence, wait for validation, then
> continue. A plan may cover several increments — planning is not sequential, validation
> and building are. *(Clarified 2026-10-28 by ADR-002: the earlier reading "one increment
> at a time" also forbade multi-increment planning, which it never meant.)*"

The second half of that rule says building is sequential. Grouping pending validations
means building several units before any of them is validated, so the instruction and the
rule conflict, and the confrontation clause applies. The agent's operating file
(`.opencode\agents\grai.md`) also described a strictly serial loop, with delegation
limited to "exploration that would flood the main session" — the reason the whole
operating model was serial in practice.

The cost is measurable: T1R.3 spent most of its turn waiting on one long file write at a
time, while the French companion, the catalogue audit and the record checker were
independent of it and could have run together.

## Decision

1. **Rule 3 is reworded, not deleted.** The rule's purpose is preserved: nothing is built
   on top of unvalidated work. What changes is the unit of the gate — from one increment
   to one gate covering every independent unit that is ready.

   New text:

   > "3. **One validation gate at a time.** Implement, show evidence, wait for validation,
   > then continue. Independent units may be built in parallel and presented together in
   > one gate, provided each unit carries its own evidence and its own accept-or-reject
   > decision, and no unit that depends on another starts before the gate is passed. A
   > plan may cover several increments — planning is not sequential, and neither is the
   > building of independent units; dependency order and validation are. *(Clarified
   > 2026-10-28 by ADR-002: the earlier reading "one increment at a time" also forbade
   > multi-increment planning, which it never meant. Amended 2026-10-29 by ADR-003:
   > parallel building of independent units, grouped validation.)*"

2. **The agent operates in units, not in one long serial turn.** The loop becomes: split,
   mark independence, build the independent units concurrently through subagents, prove
   each one, present one gate, stop.

3. **Delegation becomes the default, not the exception.** A subagent is used whenever a
   unit has a stated contract and a stated return; it is not reserved for exploration that
   would flood the session.

4. **Drafting subagents write outside the project**, to `%TEMP%\opencode\`. The main
   session reads the draft, checks it against the catalogue and the schema, and integrates
   it. A subagent never commits, never decides governance, never invents an identifier.

5. **The main session keeps what cannot be delegated**: decisions, cross-file consistency,
   the checker, the commit, the note, and every word addressed to the owner.

## What does not change

| Rule | Why it still holds |
|---|---|
| 3, first sentence | Nothing dependent starts before the gate |
| 4 | A note is still written only after validation |
| 5 | One `task-completed\` entry per completed task |
| 6 | No push, publish or release without approval in the same turn |
| 10 | Every claim still carries its command and its output |

A unit presented in a gate without its evidence command is not a unit; it is a promise,
and the gate is refused.

## Risks and mitigations

**Rubber-stamping.** A gate holding ten units invites a single "ok" for all ten. Mitigation:
each unit is listed with its own evidence line and its own verdict cell, and the owner can
accept or reject them separately. A gate that cannot be decided per unit is not a gate and
must be split.

**Hidden dependency.** Two units look independent and share a file, and the second
overwrites the first. Mitigation: independence is declared per file, not per subject, before
dispatch; two units that touch the same file are one unit.

**Drift between parallel units.** Two subagents produce records with different conventions.
Mitigation: every subagent receives the same contract file path and an existing example to
match; the main session runs the checker over the whole set, not per unit.

**Cost.** Parallel subagents multiply token spend. Mitigation: dispatch only units that
were going to be built anyway in the same increment; never dispatch a unit to fill a gate.

## Consequences

- T1R.4 can run the drone spoke, the transversal spoke and a catalogue audit concurrently
  instead of serially.
- The serial rule "stop after one increment, start the next in another turn" survives for
  dependent work only.
- `GOVERNANCE.md` § Document map gains one row for this ADR when it is accepted, and rule 3
  is rewritten in place with its amendment note.

## Validation checklist

- [x] Rule 3 reworded as above, purpose preserved — 2026-10-29
- [x] Parallel building of independent units accepted — 2026-10-29
- [x] Grouped validation accepted, with per-unit verdicts — 2026-10-29
- [x] Delegation accepted as the default operating mode — 2026-10-29
- [x] Drafting to `%TEMP%\opencode\` accepted — 2026-10-29
- [x] `GOVERNANCE.md` rule 3 and document map updated on acceptance — 2026-10-29

---

*Proposed 2026-10-29 by GRAI, from the owner's instruction of the same day. Accepted
2026-10-29 by Gui Rho — "For the previous work, I validate." Rule 3 in `GOVERNANCE.md` and
the document map were rewritten in the same turn.*
