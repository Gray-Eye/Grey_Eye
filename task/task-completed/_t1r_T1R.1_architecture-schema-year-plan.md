# 1-line: T1R.1 Architecture, schema and year plan

# Working Note — T1R.1 Architecture, schema and year plan

- **Date:** 2026-10-29
- **Related project:** Grey_Eye_School
- **Layer:** TOP2
- **Increment:** T1R.1
- **Status:** validated

## Previous state

W3 had rewritten the School layer but nothing of the year existed yet:

| Item | State before T1R.1 |
|---|---|
| Chapter list | only the five subject maps inside `baseline.md`, no IDs, no hours, no order |
| Reference documentation | `reference-document.md`, an 82-line generic stub with wrong line references |
| Year plan | absent |
| Long concepts | named in the handoff, not tracked |
| IGN module | a one-line owner comment, no shape |
| Mastery | undefined: "acquired" had no test |
| Spreadsheets, progress, YouTube | planned, no schema to render from |

## Context

The owner answered the six open questions in
`working\task1R\question_on_task_answers.txt` and said: *"All. Don't drop all
concerns, but put them away for now, so you can finish. State every
action-decisions in the final note (for the future improvement)."*

That authorised decide-and-record over ask-and-wait for the whole School backlog:
pick what is useful, justify it, write the decision in the note, and keep moving.

## Decisions

Every action-decision taken in this increment, for future review.

**Answers applied**

1. **IGN (Q1):** an orientation module, not tool mastery — *"knowing they exist and
   what their purpose are"*. Becomes `TR-IGN-01`, 18 h, Q3, examined by explain and
   transfer; tool list Géoportail, RGE ALTI / LiDAR HD, MicMac, QGIS + IGN plugins;
   use a real IGN tool rather than a concurrent when the opportunity exists.
2. **French companion (Q2):** default applied — plan, catalogues, hubs, subject maps,
   glossary, YouTube descriptions. Spreadsheets keep bilingual headers + `Vocabulaire`.
3. **Spoke count (Q3):** **six per language**, not five. Five subjects plus
   `00_transversal`, because IGN and method belong to no single subject and burying
   them in Géomatique hides the drone project's dependence on IGN. Justification is
   written in both hubs.
4. **Progress (Q4):** keep `progress-tracking-blueprint.md`, build it at T1R.7.
5. **Ten spreadsheets (Q5):** ten separate files; the one-workbook output of the
   baseline generator is a generator detail, not the brief. Confirm at T1R.6.
6. **Record format (Q6):** Markdown spokes, one section per chapter, with a fenced
   YAML block as the machine-readable part and prose sections for justification and
   misconceptions. No 53 separate files.

**Structural decisions**

7. **IDs:** `PREFIX-DOMAIN-NN` (`MP/GM/IN/DR/DS/TR`). Immutable; titles may be
   improved, IDs never renumbered.
8. **53 chapters, 1,170 h.** QGIS is `GM-SIG-03` inside Géomatique; IGN is
   `TR-IGN-01`; Drone is one subject with two tracks.
9. **Load scale:** S 10 h · M 18 h · L 28 h · XL 40 h. Hours are first-pass study
   hours, exercises included.
10. **Quarter weight:** Q1 332 h / 18 ch · Q2 314 / 14 · Q3 336 / 14 · Q4 188 / 7.
    Q4 is deliberately light to absorb Q3 slippage.
11. **Prerequisite order forced two moves:** `MP-OND-01` to Q1 so `GM-TOP-02` (Q2)
    has its prerequisite; `GM-PHO-01` to Q3 so `DR-TRT-01` (SfM) stays in Q3 with
    the drone milestone. Both are recorded in the catalogue.
12. **Budget:** 1,404 h total, 1,170 h content (32.5 h/week), 234 h integration
    (6.5 h/week), 156 h buffer. Integration is budgeted, not hoped for.
13. **Rhythm:** mornings 18 h/week hard learning, afternoons 21 h/week drone project
    and practice; drone theory takes a morning slot; Friday morning is the spiral
    review slot; Sunday off, no catch-up slot.
14. **Mastery:** seven evidence types, each with pass criteria and a retry rule; one
    retake per week after a review; "acquired" requires evidence, never reading.
15. **Long concepts:** eight, each with chapters, why long, target level (operational
    or working knowledge), D7/D30/D90 and a durability task.
16. **IGN module:** one chapter, not a specialisation; evaluated by explain and
    transfer; the four tools each get purpose, one task performed, one limitation.
17. **Critique of baseline part 1:** not reproduced in the spokes. The spokes state
    the retained versions and cite the baseline, which keeps the critique. Recorded
    in `NEXT_BUILD.md` as settled.
18. **Slippage:** cut integration first, then named movable chapters; seven
    never-skip chapters protect the ING1 entry expectation and the drone end goal.
19. **YouTube:** `youtube: []` valid until T1R.5, then a validation failure. No URL
    is invented, ever.
20. **Catalogue format:** a flat Markdown table, one row per chapter, parseable by
    the T1R.6 generator. A data module replaces it only if generation needs it.

## What changed

New, under `GeoData\Prepa\`:

| File | Lines | Content |
|---|---|---|
| `curriculum\chapters.md` | 109 | 53-row catalogue, totals, quarter weight |
| `curriculum\chapters.fr.md` | 106 | French catalogue, same IDs and hours |
| `schema\chapter-record.md` | 179 | Fields, mastery evidence, retry, validation rules, one full example |
| `year-plan.md` | 196 | Capacity, rhythm, subject budget, quarter plan, IGN, gates, slippage |
| `year-plan.fr.md` | 203 | French companion of the plan |
| `register\long-concepts.md` | 167 | Eight concepts with schedules and durability evidence |
| `reference-document.md` | 112 | EN hub — replaces the 82-line stub |
| `reference-document.fr.md` | 111 | FR hub |

Updated after validation: `GeoData\Prepa\README.md`, School `NEXT_BUILD.md`,
workspace `NEXT_BUILD.txt`.

No spoke was written, no spreadsheet, no progress file, no YouTube entry, no
verification script — those are T1R.2–T1R.8.

## Evidence

**Consistency check (ad-hoc, throwaway script; formalised at T1R.8)**

```
catalogue: 53 chapters, EN/FR parity ok
prereqs: all resolve, acyclic, quarter-ordered
hours: total 1170, subjects {'MP': 304, 'GM': 280, 'IN': 166, 'DR': 178, 'DS': 224, 'TR': 18}
       quarters {1: 332, 2: 314, 3: 336, 4: 188}
plan: every claimed figure matches the catalogue
placeholders: none in the 8 new documents
```

**Catalogue totals**

```
Q1 | 1–10  | 18 ch | 332 h | 33.2 h/week
Q2 | 11–20 | 14 ch | 314 h | 31.4
Q3 | 21–30 | 14 ch | 336 h | 33.6
Q4 | 31–36 |  7 ch | 188 h | 31.3
Year | 36  | 53 ch | 1170 h | 32.5
```

**Workspace verifier**

```
$ python scripts\verify_environment.py
RESULT: all checks passed        (exit 0)
```

**File state**

```
$ git -C projects/Grey_Eye_School status --short
?? GeoData/Prepa/curriculum/   ?? GeoData/Prepa/register/   ?? GeoData/Prepa/schema/
?? GeoData/Prepa/reference-document.md     # the stub, replaced
?? GeoData/Prepa/reference-document.fr.md
?? GeoData/Prepa/year-plan.md  ?? GeoData/Prepa/year-plan.fr.md
 M GeoData/Prepa/README.md  M NEXT_BUILD.md
```

## User validation

2026-10-29, in chat: *"I validate what you've done. Good work. Before going further,
can you write a handoff note please?"*

- T1R.1 validated as built: catalogue, schema, year plan, register, hubs.
- The six answers of `question_on_task_answers.txt` are confirmed through their
  implementation.
- The handoff for T1R.2 was requested; the next increment did not start.

## New state

The year has a checkable skeleton:

- 53 chapters, each with an immutable ID, a domain, a load, hours, a quarter and
  prerequisites;
- one schema that defines what a chapter record contains and what proves mastery;
- one plan that says when each chapter is studied, at what weekly rhythm, with the
  IGN module and the slippage rules;
- one register for the eight concepts that need months;
- two hubs that navigate the whole thing, English and French.

Verified by: the catalogue's own totals, the prerequisite check, and
`scripts\verify_environment.py` for the workspace shape.

## Next increment

**T1R.2 — reference spokes for Math, Informatique and Data.** It follows because the
schema is now defined and those three subjects have no dependency on the QGIS or
drone decisions: they can be written first, in English and French, one record per
chapter, straight from `baseline.md` parts 1.2, 2 and 4.

## Follow-ups

1. **YouTube** stays empty until T1R.5; this is by design, not an omission.
2. **Ten files vs one workbook** is recorded as ten; the generator at T1R.6 may
   produce ten files from one data module.
3. **File naming** of the spreadsheets is still proposed in `Prepa\README.md`.
4. **Q4 density** and the **26 % math share** were flagged to the owner; both are
   data changes in the catalogue if he wants them moved.
5. **`verify_task1.py`** arrives at T1R.8; until then T1R.1's check is the ad-hoc
   script, whose rules are written in the schema.
6. **`question_on_task.md`** is answered; it stays as the record of the questions.

## Related docs

- `working\task1R\question_on_task.md` — the questions
- `working\task1R\question_on_task_answers.txt` — the owner's answers
- `working\handoff\2026-10-28_1607_W3-school-rules-handoff.md` — the increment spec
- `working\handoff\2026-10-28_1446_task1-rework-handoff.md` — §9, the Task1 architecture
- `projects\Grey_Eye_School\GeoData\Prepa\schema\chapter-record.md` — the contract
- `projects\Grey_Eye_School\GeoData\Prepa\year-plan.md` — the schedule
