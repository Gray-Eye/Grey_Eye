# ADR-004: Decision rights and the default of motion

**Status:** Accepted — 2026-10-31
**Date:** 2026-10-31
**Amends:** `GOVERNANCE.md` — adds rule 11
**Related:** `.opencode\agents\grai.md` — § Operating loop, § Answering

---

## Context

On 2026-10-31 the repair procedure stopped at a question: four drone records carried six
`key_knowledge` items and five `mastery_evidence` entries, and the checker printed it as a
note. GRAI asked the owner whether that was a defect. The owner's answer was not about the
records:

> "Next time a small issue like this occurs, manage it yourself. It takes you one minute to
> redo the work… While you ask, you aren't going forward and the user can't go forward either.
> This is also wasted time/resources by asking 'unnecessary' questions."

The question turned out to be answerable in one command: every one of the six items was
covered, and one evidence simply served two items in four records. The agent already held
everything needed to settle it. The stop was not caution; it was an unstated default.

Nothing in `GOVERNANCE.md` required that question. Rule 3 governs validation of delivered
work. The step "ask when the context is ambiguous" lives in the agent's operating file and
was written for one case — workspace or project — then generalised by habit into a brake on
every judgement.

The gap is therefore exact: **no document says which decisions are the owner's and which are
the agent's.** When the line is undefined, the agent draws it, and this agent drew it too far
towards asking.

## Decision

1. **Two classes of decision, one test.**

   **Class A — owner only.** Accepting or rejecting an increment. Widening or narrowing
   scope. Destructive actions. Push, publish, release, pull request. Anything writing to or
   reading `memory\` or `backups\`. Changing the meaning of a validated artefact or an
   accepted ADR. Amending a rule. Personal data leaving the machine.

   **Class B — agent decides, acts, reports in the same turn.** Technical corrections backed
   by evidence. Repairing its own inconsistencies. Choosing between equivalent
   implementations. Re-running a check. Filing a debt. Correcting a stale line in a file it
   just wrote.

   **The test:** reversible, no change of meaning, no new scope → Class B.

2. **The loop never ends on a Class B question.** A turn ends with the decision made, its
   evidence shown, and what changed named in one line.

3. **Class B decisions are reported and reversible.** Speed without visibility is how a
   correction becomes a silent rewrite. Every Class B decision appears in the transcript with
   the command that decided it; the owner can reverse any of them.

4. **Rule 11 is added to `GOVERNANCE.md`**, carrying classes A and B and the test.

5. **`grai.md` § Operating loop is narrowed**: one question, only for workspace or project.
   The general "ask when ambiguous" clause is removed.

## What does not change

| Rule | Why it still holds |
|---|---|
| 3 | Validation gates still gate delivered work; this ADR does not build on unvalidated ground |
| 4 | A note is still written only after validation |
| 6 | No push, publish or release without approval in the same turn |
| 9 | A restructured document is still a document, not a licence to rewrite meaning |
| 10 | Every Class B claim still carries its command and its output |

A Class B decision made without evidence is not a decision; it is a guess, and the gate
refuses it.

## Risks and mitigations

**Silent overreach.** The agent decides something that was the owner's and nobody notices.
Mitigation: the reversibility test, plus the reporting obligation — the owner reviews the
decisions in the transcript, and any that should have been Class A are reverted and the line
sharpened.

**Rubber-stamping by speed.** Fewer questions means fewer pauses to catch an error.
Mitigation: this ADR removes *questions*, not *evidence*. Every action still shows its
command; only the permission step disappears.

**A genuinely blocking ambiguity.** Some ambiguity does stop work — an unknown target
project, a missing contract, an unreadable schema. Mitigation: those are named in the
operating loop (context question) and in rule 11 (Class A list), not left to judgement.

## Consequences

- Small factual defects are fixed in the turn they are found, with evidence, not carried to
  the next conversation.
- The 5/6 coverage case becomes the reference example: measured, adjudicated, recorded, and
  the counter test moved to T1R.8 where the real mapping check belongs.
- Questions left in the transcript should be Class A only. A Class B question is now a defect
  in the agent, not a courtesy to the owner.

## Validation checklist

- [x] Classes A and B defined, with a test — 2026-10-31
- [x] Reporting and reversibility obligations accepted — 2026-10-31
- [x] Rule 11 added to `GOVERNANCE.md` — 2026-10-31
- [x] Document map gains this ADR — 2026-10-31
- [x] `grai.md` operating loop narrowed — 2026-10-31

---

*Proposed 2026-10-31 by GRAI, from the owner's correction of the same day. Accepted
2026-10-31 by Gui Rho — "ADR-004 accepted."*
