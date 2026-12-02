# 1-line: T1R.2b Informatique spoke

# Working Note — T1R.2b Informatique spoke

- **Date:** 2026-10-29
- **Related project:** Grey_Eye_School
- **Layer:** TOP2
- **Increment:** T1R.2b (second of three, after the owner's split of T1R.2)
- **Status:** validated

## Previous state

T1R.2a was validated and committed (`eaefc75`): the Math spoke, 16 records and 304 h in
both languages. The Informatique subject existed only as nine rows of the catalogue:

| Item | State before this increment |
|---|---|
| `reference\en\03_informatique.md` · `fr\03` | did not exist |
| Informatique chapters | 9 rows in the catalogue, no content, no evidence |
| Hub *State* column | `reference\en\03` said `T1R.2b`, the French row grouped four spokes |
| T1R.2 remaining scope | 2b Informatique (9 records), 2c Data (9 records) |
| Checker | the T1R.2a throwaway, lost with the session |

## Context

The increment is bound by governance rules 3 and 4 and by the handoff's §4 rules: one
spoke per subject, IDs and order from the catalogue, `contents` from the baseline's
content columns, 3–6 verb-first key knowledge, mastery evidence doable at home with
testable pass criteria, justification citing the baseline, and a real French translation.
The handoff also fixed the subject reference: `official_code: U04, U14` on every record.

## Decisions

Every action-decision taken here, for future review.

1. **`official_code: U04, U14` on all nine records.** Same reasoning as T1R.2a: the
   baseline gives *Réf. U04 & U14* once for the subject and never assigns either code
   chapter by chapter, so a per-chapter code would have been invented.
2. **Spiral labels stay `D7/D30/D90` in French.** The prose translates, the keys do not;
   the check counts 9 of each per file and zero `J7/J30/J90`.
3. **Titles and domains come from the catalogue of the spoke's language** — EN from
   `chapters.md`, FR from `chapters.fr.md`. `chapter` values are the catalogue strings
   exactly, including `(POO)` and `(PostGIS)`.
4. **SQLite at `IN-BDD-01`, PostgreSQL and PostGIS at `IN-BDD-02`.** The baseline's
   prerequisite for the first chapter is relational algebra, not a server, so no engine
   installation blocks the opening of Q2; the volume evidence belongs to the second.
5. **Evidence assumes WSL2 or a Linux container for `IN-ENV-01`.** The study machine is
   Windows; both headers state the tool set rather than leaving the reader to guess.
6. **Git evidence is offline by construction.** `IN-ENV-02` uses a bare repository on the
   same machine as the remote, so the chapter proves push and review without any
   publication, consistent with the project's private rule.
7. **Mastery evidence per chapter is 3–4 items**, each with a criterion a number, a test
   or a timing settles, and the schema's retry rule repeated verbatim so a record is
   self-contained.
8. **Cross-subject links are stated, never created.** `IN-ALG-03` and `IN-BDD-02` are the
   tools by which long concept L5 is computed at `DS-MOD-03` and by which the drone chain
   runs; no register entry was invented, since no `IN` chapter is a concept home.
9. **The check caught a real defect before presentation.** Two misconception items began
   with `@property`, and `@` cannot start a YAML scalar; both files lost their
   `IN-ALG-02` record on parse. The items are now quoted and the rerun is clean.
10. **No catalogue change.** All nine prerequisite columns, hours and quarters held; no
    rule 9 stop was triggered. Hub, queues and this note were written after validation,
    following the T1R.2a pattern.

## What changed

Created:

| File | Lines | Content |
|---|---|---|
| `projects\Grey_Eye_School\GeoData\Prepa\reference\en\03_informatique.md` | 862 | 9 records, EN, 166 h, plus a traceability table |
| `projects\Grey_Eye_School\GeoData\Prepa\reference\fr\03_informatique.md` | 865 | the same 9 records translated, same IDs and keys |

Updated after validation:

| File | Change |
|---|---|
| `GeoData\Prepa\reference-document.md` · `.fr.md` | *State* column: the two Informatique spokes are written; status line and §Next follow 2b done / 2c next |
| `projects\Grey_Eye_School\NEXT_BUILD.md` | 2b marked DONE with its note, 2c moved to NEXT, sequence line updated |
| `GeoData\Prepa\README.md` | a *Built at T1R.2b* section; the *Next* table drops Informatique and starts at 2c |
| `NEXT_BUILD.txt` (workspace) | 2b DONE, 2c NEXT, both note paths |

No catalogue, schema, plan or register file was modified.

## Evidence

**Record check** — throwaway script in `%TEMP%\opencode\t1r2b_check.py`, parse + compare
against both catalogues, to be formalised at T1R.8:

```
catalogue IN: EN 9 / FR 9
EN records: 9
FR records: 9
EN ids == catalogue order: True
FR ids == catalogue order: True
EN/FR id parity: True
EN/FR key-set parity: True
hours EN 166 / FR 166 / catalogue 166
quarter split: Q1 4, Q2 2, Q3 2, Q4 1
evidence per record: [3, 3, 4, 3, 3, 3, 4, 3, 4]

ERRORS: none
```

What the check verifies, per record and in both languages: every required field present
and non-empty; heading title, `id`, `chapter`, `domain`, `quarter`, `load.size`,
`load.hours` equal to the catalogue of the file's language; `contents` within 2–10 items;
`key_knowledge` within 3–6; `internal_prereqs` equal to the catalogue's prerequisite list,
each entry carrying a `why`, every ID a real chapter studied earlier in the catalogue
order; `spiral` keys exactly D7, D30, D90; every mastery evidence carrying
`id/type/task/pass/retry` with a declared type; `youtube: []`; `official_code: U04, U14`;
no `TODO`, `TBD`, `lorem`; EN and FR key sets identical.

**Defect found by the check, fixed before presentation**

```
03_informatique.md:IN-ALG-02 YAML error while scanning for the next token
found character '@' that cannot start any token
```

Two files, one record each, both quoted now. Nothing else failed on the rerun.

**Encoding and structure**

```
en/03_informatique.md: 862 lines, 41329 bytes, utf-8 ok, BOM=False
fr/03_informatique.md: 865 lines, 46185 bytes, utf-8 ok, BOM=False
EN '### IN-' ids: 9   FR: 9   yaml blocks: 9 each
EN D7 9 / D30 9 / D90 9   FR D7 9 / D30 9 / D90 9   J7/J30/J90: 0
official_code: U04, U14 — 9 in each file
```

**Workspace verifier**

```
$ python scripts/verify_environment.py
RESULT: all checks passed        (exit 0)
```

**File state before the commit**

```
$ git -C projects/Grey_Eye_School status --short
?? GeoData/Prepa/reference/en/03_informatique.md
?? GeoData/Prepa/reference/fr/03_informatique.md
```

## User validation

2026-10-29, in chat: *"I validate"* — after the increment was presented with its evidence
and its stop.

- No correction or rejection was asked for in the spokes.
- The YAML defect found by the check was fixed before presentation, not after.

## New state

The subject has a checkable reference: nine chapters, each with its content, operational
key knowledge, mastery evidence with pass criteria and retry, a D7/D30/D90 chain tied to
later chapters, a justification citing the baseline, expected misconceptions, and
resources — in English and in French, with identical IDs.

Two of six spokes are written per language: `01_math-physique` and `03_informatique`,
21 records and 470 h in each language.

Verified by the record check above and by `scripts\verify_environment.py`.

## Next increment

**T1R.2c — the Data sciences spoke**, nine records, EN then FR:
`DS-STA-01..03`, `DS-MOD-01..03`, `DS-MLA-01..03`, 224 h, `official_code: U05, U15`. It
closes the three-subject group the handoff split and frees T1R.3 (Géomatique, QGIS as one
chapter).

## Follow-ups

1. **`verify_task1.py`** still arrives at T1R.8; until then the check is the throwaway
   script in `%TEMP%\opencode\`, rewritten from scratch at each increment.
2. **`youtube: []`** in every record, by design until T1R.5.
3. **Key-knowledge coverage is only partly machine-checkable.** The schema requires every
   `key_knowledge` item to be covered by an evidence; the check verifies counts and fields,
   not coverage. Flagged since T1R.2a for T1R.8.
4. **T1R.1 open items unchanged:** Q4 density, the 26 % math share, spreadsheet file names,
   the empty `working\task2\`, `user_note_do_not_build.txt`.
5. **The check file is disposable.** If a third rewrite is needed at 2c, promoting the
   script into `scripts\` before T1R.8 becomes worth proposing.

## Related docs

- `projects\Grey_Eye_School\GeoData\Prepa\schema\chapter-record.md` — the contract
- `projects\Grey_Eye_School\GeoData\Prepa\curriculum\chapters.md` · `.fr.md` — the index
- `projects\Grey_Eye_School\GeoData\Prepa\baseline.md` — part 2 §2 and part 4, the sources
- `projects\Grey_Eye_School\GeoData\Prepa\register\long-concepts.md` — L5, the only concept touched
- `working\handoff\2026-10-29_0844_T1R.2b_informatique-handoff.md` — the increment spec
- `working\task1R\2026-10-29_T1R.2a_math-physique-spoke.md` — the pattern followed
