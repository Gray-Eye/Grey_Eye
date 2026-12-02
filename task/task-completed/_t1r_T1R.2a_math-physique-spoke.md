# 1-line: T1R.2a Mathématiques & physique spoke

# Working Note — T1R.2a Mathématiques & physique spoke

- **Date:** 2026-10-29
- **Related project:** Grey_Eye_School
- **Layer:** TOP2
- **Increment:** T1R.2a (first of three, after the owner's split of T1R.2)
- **Status:** validated

## Previous state

T1R.1 was validated and committed (`436b0ce`): 53-chapter catalogue, record schema,
year plan, long-concepts register, EN/FR hubs. Nothing of the reference spoke layer
existed:

| Item | State before this increment |
|---|---|
| `reference\en\` and `reference\fr\` | folders did not exist |
| Math chapters | 16 rows in the catalogue, no content, no evidence |
| Spoke format | defined in `schema\chapter-record.md`, never applied to a real chapter |
| Hub *State* column | every spoke row said `T1R.2`–`T1R.4` |
| T1R.2 scope | 34 records in two languages, one increment |

## Context

The T1R.2 handoff (`working\handoff\2026-10-29_0754_T1R.2_reference-spokes-handoff.md`)
carried one unanswered question in §8: *34 records in two languages is a large
increment — split it per subject or keep it whole?* The owner answered in the same
turn as the instruction: **split it per subject, three increments.** T1R.2 therefore
became T1R.2a (Math), T1R.2b (Informatique), T1R.2c (Data). This note covers T1R.2a
only; b and c did not start.

The increment is bound by governance rules 3 and 4 (one validation at a time, notes
after validation) and by the increment rules of the handoff §4: one spoke per subject,
IDs and order from the catalogue, `contents` from the baseline's content columns,
3–6 verb-first key knowledge, mastery evidence doable at home with testable pass
criteria, justification citing the baseline, and a real French translation.

## Decisions

Every action-decision taken here, for future review.

1. **Split applied.** T1R.2 = three increments, one per subject. The handoff's default
   (keep it whole, stop after a complete subject) is superseded by the owner's
   explicit instruction.
2. **`official_code: U06, U16` on all sixteen records.** `baseline.md` gives the
   subject reference *Réf. U06 & U16* but never assigns U06 or U16 chapter by
   chapter. A single code per chapter would have been invented, so every record
   carries the subject reference and the spoke header states it is subject-level.
   Omitted rather than guessed is the alternative that rule 8 would have allowed; the
   subject reference is in the baseline, so it is kept.
3. **Spiral labels are keys, not values.** `spiral` items are `D7/D30/D90` mappings in
   the schema example, so the labels stay `D7/D30/D90` in French too. My first French
   draft translated them to `J7/J30/J90`; the automated check caught it and 59 labels
   were rewritten. `quarter` stays `Q1..Q4` because it is a value and the French
   catalogue already uses that convention.
4. **Chapter titles and domains come from the catalogue of the spoke's language.**
   EN titles from `curriculum\chapters.md`, FR titles from `curriculum\chapters.fr.md`.
   IDs, hours, load and quarters are identical in both files.
5. **`internal_prereqs` carry a reason.** The schema requires "chapter IDs, each with
   a reason"; the example only shows an empty list. Written as
   `- id: <ID>` / `why: <one line>`, and the set of IDs is exactly the catalogue's
   prerequisite column — the check compares the two lists.
6. **Mastery evidence per chapter is 1–4 items**, each with a pass criterion that a
   log or a number can settle (exact value, a tolerance, a byte-level reproduction, a
   timing, a residual threshold), and the schema's retry rule repeated verbatim so a
   record is self-contained.
7. **Long concepts are referenced, never redefined.** L1, L2, L3, L7 and L8 appear in
   `spiral` and point back to `register\long-concepts.md`, which keeps the schedule.
8. **No catalogue change.** Two structures were checked while writing (MP-OND-01 in Q1
   for GM-TOP-02, MP-GEO-03 depending on GM-REF-01 from Q1) and both hold; nothing
   proved wrong, so no report was needed and no rule 9 stop was triggered.
9. **Nothing else touched.** Hub *State* column, `NEXT_BUILD` files and the working
   note were deferred to after validation, following the T1R.1 pattern.

## What changed

Created:

| File | Lines | Content |
|---|---|---|
| `projects\Grey_Eye_School\GeoData\Prepa\reference\en\01_math-physique.md` | 1,314 | 16 records, EN, 304 h, plus a traceability table |
| `projects\Grey_Eye_School\GeoData\Prepa\reference\fr\01_math-physique.md` | 1,321 | the same 16 records translated, same IDs and keys |

Updated after validation:

| File | Change |
|---|---|
| `GeoData\Prepa\reference-document.md` · `.fr.md` | *State* column: the two math spokes are written; status line and §Next follow the three-increment split |
| `projects\Grey_Eye_School\NEXT_BUILD.md` | T1R.2 split into 2a (done) / 2b (next) / 2c |
| `GeoData\Prepa\README.md` | a *Built at T1R.2a* section; the *Next* table follows the split |
| `NEXT_BUILD.txt` (workspace) | same split at TOP1 |

No catalogue, schema, plan or register file was modified.

## Evidence

**Record check** — throwaway script, parse + compare, formalised at T1R.8:

```
EN records: 16   FR records: 16
EN ids == catalogue order (MP subset): True
EN/FR id parity: True
hours EN 304 / FR 304 / catalogue 304

ERRORS: none
```

What the check verifies, per record and in both languages: every required field
present and non-empty; `id`, `chapter`, `domain`, `quarter`, `load.size`, `load.hours`
equal to the catalogue; `contents` within 2–10 items; `key_knowledge` within 3–6;
`internal_prereqs` equal to the catalogue's prerequisite list and every ID a real
chapter studied no later than the chapter itself; `spiral` carrying exactly D7, D30,
D90; every mastery evidence carrying `id/type/task/pass/retry` with a declared type;
`youtube: []`; no `TODO`, `TBD`, `lorem` or empty placeholder; EN and FR key sets
identical.

**Encoding and structure**

```
en/01_math-physique.md: 1314 lines, 55647 bytes, utf-8 ok, BOM=False
fr/01_math-physique.md: 1321 lines, 63163 bytes, utf-8 ok, BOM=False
EN '### ' ids: 16   FR: 16
EN 'D7/D30/D90:' 48   FR: 48
```

**Workspace verifier**

```
$ python scripts/verify_environment.py
RESULT: all checks passed        (exit 0)
```

**File state before the commit**

```
$ git -C projects/Grey_Eye_School status --short
?? GeoData/Prepa/reference/
```

## User validation

2026-10-29, in chat: *"I validate"* — after the increment was presented with its
evidence and a stop.

- One instruction accompanied the increment and was applied: **split T1R.2 per
  subject, three increments.**
- Nothing was corrected or rejected in the spokes themselves.
- The error found by the check (French spiral labels translated) was fixed before
  presentation, not after.

## New state

The subject has a checkable reference: sixteen chapters, each with its content,
operational key knowledge, mastery evidence with pass criteria and retry, a
D7/D30/D90 chain tied to the register, a justification citing the baseline, expected
misconceptions, and resources — in English and in French, with identical IDs.

Verified by the record check above and by `scripts\verify_environment.py`.

## Next increment

**T1R.2b — the Informatique spoke**, nine records, EN then FR:
`IN-ALG-01..03`, `IN-ENV-01..02`, `IN-BDD-01..02`, `IN-WEB-01..02`, 166 h. It follows
because the split makes the subject the unit, and Informatique is the second of the
three subjects the handoff grouped. Data (`T1R.2c`) closes the group.

## Follow-ups

1. **T1R.2b and T1R.2c** are next; one spoke each, EN then FR, same check.
2. **`verify_task1.py`** still arrives at T1R.8; until then the check is the throwaway
   script described above, in `%TEMP%\opencode\`.
3. **`youtube: []`** in every record, by design until T1R.5.
4. **T1R.1 open items unchanged:** Q4 density, the 26 % math share, spreadsheet file
   names, the empty `working\task2\`, `user_note_do_not_build.txt`.
5. **Key-knowledge coverage is only partly machine-checkable.** The schema requires
   every `key_knowledge` item to be covered by at least one evidence; the check
   verifies the counts and fields, not the coverage. T1R.8 should decide whether to
   check it or to leave it to the learner's review.

## Related docs

- `projects\Grey_Eye_School\GeoData\Prepa\schema\chapter-record.md` — the contract
- `projects\Grey_Eye_School\GeoData\Prepa\curriculum\chapters.md` · `.fr.md` — the index
- `projects\Grey_Eye_School\GeoData\Prepa\baseline.md` — parts 1.2 and 4, the sources
- `projects\Grey_Eye_School\GeoData\Prepa\register\long-concepts.md` — L1, L2, L3, L7, L8
- `working\handoff\2026-10-29_0754_T1R.2_reference-spokes-handoff.md` — the increment spec
- `working\task1R\2026-10-29_T1R.1_architecture-schema-year-plan.md` — the validated skeleton
