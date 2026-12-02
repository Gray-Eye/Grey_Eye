# 1-line: T1R.2c Data sciences spoke

# Working Note — T1R.2c Data sciences spoke

- **Date:** 2026-10-29
- **Related project:** Grey_Eye_School
- **Layer:** TOP2
- **Increment:** T1R.2c (third of three, after the owner's split of T1R.2)
- **Status:** validated

## Previous state

T1R.2b was validated and committed (`85fda15`): the Informatique spoke, 9 records and
166 h in both languages. The Data sciences subject existed only as nine rows of the
catalogue:

| Item | State before this increment |
|---|---|
| `reference\en\05_data-sciences.md` · `fr\05` | did not exist |
| Data chapters | 9 rows in the catalogue, no content, no evidence |
| Hub *State* column | `reference\en\05` said `T1R.2c`, the French row grouped four spokes |
| Subject spokes | 2 of 3 written (Math, Informatique) |
| Checker | the T1R.2b throwaway, still on disk in `%TEMP%\opencode\` |

A session break left only a scratch file, `working\handoff\user_handoff.md`, holding the
draft design of the nine records. It was read on re-entry and deleted once the context was
re-established, on the owner's instruction.

## Context

The increment is bound by governance rules 3, 4 and 5 and by the handoff's §4 rules: one
spoke per subject, IDs and order from the catalogue, `contents` from the baseline's content
columns, 3–6 verb-first key knowledge, mastery evidence doable at home with testable pass
criteria, justification citing the baseline, and a real French translation. The subject
reference is fixed at `official_code: U05, U15` on every record.

## Decisions

1. **`official_code: U05, U15` on all nine records.** Same reasoning as 2a and 2b: the
   baseline gives *Réf. U05 & U15* once for the subject and never assigns either code chapter
   by chapter, so a per-chapter code would have been invented.
2. **Quarter header is Q1 2 · Q2 2 · Q3 2 · Q4 3.** The scratch file's first line said
   "Q2 3 · Q4 2"; its own hour arithmetic and the catalogue both say otherwise, and the
   catalogue wins. Hours: 46 + 46 + 46 + 86 = 224.
3. **Same-quarter prerequisites are stated as the catalogue requires.** `DS-STA-02` records
   that `DS-STA-01` is studied before it inside Q1; `DS-MOD-01` records that the normal
   equations of `MP-OPT-02` come before it inside Q2. The order appears in the prerequisite's
   `why` and again in the justification — no chapter added, no quarter moved.
4. **Spiral keys stay `D7/D30/D90` in both languages.** The prose translates ("révision à
   J7"), the keys do not; the check counts 9 of each per file and zero `J7/J30/J90` keys.
5. **Evidence stays GPU-free.** The header states the tool set (NumPy, Pandas, SciPy,
   statsmodels, scikit-learn, matplotlib, GeoPandas, Rasterio, libpysal/esda/spreg, PyTorch
   on CPU, QGIS). `DS-MLA-03` is written on ~100 tiles of 64×64 with a pretrained backbone,
   so the XL chapter is doable on the study laptop despite a 40 h load.
6. **Three records carry five or six key-knowledge items with 4–5 evidence**, by design:
   coverage is one evidence per item at least, not a one-to-one mapping. The mapping was
   written out by hand in the presentation and is recorded below.
7. **Cross-subject prerequisites are checked against all 53 chapters.** The 2b checker only
   knew `IN` IDs and failed on `MP-ALG-01`, `GM-SIG-02`, `IN-ALG-03`, `MP-ALG-04`; the 2c
   checker parses the whole catalogue for existence and the `DS` subset for order.
8. **The check's first rule was relaxed, not deleted.** "Fewer evidence than key knowledge"
   was my own addition in 2c, stricter than the schema; it now prints a note instead of an
   error, because the schema requires coverage, not one evidence per item.
9. **No catalogue change.** All nine prerequisite columns, hours and quarters held; rule 9
   of the handoff was not triggered.
10. **Hub, queues and this note were written after validation**, following the 2a/2b pattern.

## What changed

Created:

| File | Lines | Content |
|---|---|---|
| `projects\Grey_Eye_School\GeoData\Prepa\reference\en\05_data-sciences.md` | 947 | 9 records, EN, 224 h, 3 domains, traceability table |
| `projects\Grey_Eye_School\GeoData\Prepa\reference\fr\05_data-sciences.md` | 955 | the same 9 records translated, same IDs and keys |

Updated after validation:

| File | Change |
|---|---|
| `GeoData\Prepa\reference-document.md` · `.fr.md` | *State* column: `en/05` and `fr/05` written; the French row now groups `00, 02, 04` only; status line and §Next follow 2c done / T1R.3 next |
| `projects\Grey_Eye_School\NEXT_BUILD.md` | 2c marked DONE with its note, T1R.3 moved to NEXT in both blocks, sequence line updated |
| `GeoData\Prepa\README.md` | a *Built at T1R.2c* section; the *Next* table drops Data and starts at T1R.3 |
| `NEXT_BUILD.txt` (workspace) | 2c DONE with its note, T1R.3 NEXT |

No catalogue, schema, plan or register file was modified.

## Evidence

**Record check** — `%TEMP%\opencode\t1r2c_check.py`, generalised from T1R.2b (see decision 7),
to be formalised at T1R.8:

```
catalogue DS: EN 9 / FR 9 — all chapters EN 53 / FR 53
EN records: 9
FR records: 9
  note en:DS-STA-03 4 evidence for 5 key_knowledge (coverage checked by hand)
  note en:DS-MOD-01 4 evidence for 5 key_knowledge (coverage checked by hand)
  note en:DS-MOD-02 4 evidence for 5 key_knowledge (coverage checked by hand)
  note en:DS-MOD-03 5 evidence for 6 key_knowledge (coverage checked by hand)
  note en:DS-MLA-01 4 evidence for 5 key_knowledge (coverage checked by hand)
  note en:DS-MLA-02 4 evidence for 5 key_knowledge (coverage checked by hand)
  note en:DS-MLA-03 4 evidence for 5 key_knowledge (coverage checked by hand)
EN ids == catalogue order: True
FR ids == catalogue order: True
EN/FR id parity: True
EN/FR key-set parity: True
hours EN 224 / FR 224 / catalogue 224
quarter split: Q1 2, Q2 2, Q3 2, Q4 3
evidence per record: [4, 4, 4, 4, 4, 5, 4, 4, 4]

ERRORS: none
exit=0
```

What the check verifies, per record and in both languages: every required field present
and non-empty; heading title, `id`, `chapter`, `domain`, `quarter`, `load.size`,
`load.hours` equal to the catalogue of the file's language; `contents` within 2–10 items;
`key_knowledge` within 3–6; `internal_prereqs` equal to the catalogue's prerequisite list,
each entry carrying a `why`, every ID a real chapter of the 53, every same-subject ID
studied earlier; `spiral` keys exactly D7, D30, D90; every mastery evidence carrying
`id/type/task/pass/retry` with a declared type; `youtube: []`; `official_code: U05, U15`;
no `TODO`, `TBD`, `lorem`; EN and FR key sets identical.

**Key-knowledge coverage, by hand** (one evidence at least per item):

| Record | Mapping |
|---|---|
| `DS-STA-01` | 1→ME-2, 2→ME-1, 3→ME-3, 4→ME-4 |
| `DS-STA-02` | 1→ME-3, 2→ME-3, 3→ME-1+ME-2, 4→ME-4 |
| `DS-STA-03` | 1→ME-4, 2→ME-1, 3→ME-2, 4→ME-3, 5→ME-1 |
| `DS-MOD-01` | 1→ME-1, 2→ME-2, 3→ME-1, 4→ME-3, 5→ME-4 |
| `DS-MOD-02` | 1→ME-1+ME-4, 2→ME-1, 3→ME-2, 4→ME-4, 5→ME-3 |
| `DS-MOD-03` | 1→ME-1, 2→ME-2, 3→ME-3, 4→ME-4, 5→ME-5, 6→ME-4 |
| `DS-MLA-01` | 1→ME-4, 2→ME-2, 3→ME-3, 4→ME-1, 5→ME-3 |
| `DS-MLA-02` | 1→ME-1, 2→ME-1, 3→ME-2, 4→ME-3, 5→ME-3 |
| `DS-MLA-03` | 1→ME-1, 2→ME-2, 3→ME-2, 4→ME-3, 5→ME-3 |

**Encoding and structure**

```
en/05_data-sciences.md: 947 lines, 50654 bytes, utf-8 ok, BOM=False
fr/05_data-sciences.md: 955 lines, 56920 bytes, utf-8 ok, BOM=False
### ids: 9   yaml blocks: 9   official_code: U05, U15 — 9 in each file
EN D7 9 / D30 9 / D90 9   FR D7 9 / D30 9 / D90 9   J7/J30/J90 keys: 0
leftover build markers: 0
```

**Workspace verifier**

```
$ python scripts/verify_environment.py
RESULT: all checks passed        (exit 0)
```

**File state and commit**

```
$ git -C projects/Grey_Eye_School status --short
?? GeoData/Prepa/reference/en/05_data-sciences.md
?? GeoData/Prepa/reference/fr/05_data-sciences.md
$ git commit -m "T1R.2c: Data sciences spoke, 9 records EN + FR"
486ade7 T1R.2c: Data sciences spoke, 9 records EN + FR
```

The commit also carries the four state files updated after validation. Working tree clean
afterwards.

## User validation

2026-10-29, in chat: *"I validate"* — after the increment was presented with its evidence
and its stop.

- No correction or rejection was asked for in the spokes.
- The same message asked to check that the files needed to pursue the task are up to date,
  then to write a handoff, with the next milestones waiting.

## New state

The subject has a checkable reference: nine chapters, each with its content, operational
key knowledge, mastery evidence with pass criteria and retry, a D7/D30/D90 chain tied to
later chapters, a justification citing the baseline, expected misconceptions, and
resources — in English and in French, with identical IDs.

**The three subject spokes are complete per language: `01_math-physique`, `03_informatique`,
`05_data-sciences` — 34 records and 694 h in each language.** Three spokes remain per
language: `00_transversal`, `02_geomatique`, `04_drone` (T1R.3–T1R.4).

Long concepts: `DS-STA-03` is L1's third chapter, `DS-MOD-03` is L5's second, `DS-MLA-03` is
one of L6's two. No register entry was invented.

## Next increment

**T1R.3 — the Géomatique spoke**, `reference\en\02_geomatique.md` + FR: 11 chapters,
280 h, QGIS as one standalone chapter (`GM-SIG-03`), `official_code: U02, U03, U13, U22`.
Then T1R.4 (Drone and transversal), T1R.5–T1R.7, T1R.8. The owner has said the next
milestones wait.

## Follow-ups

1. **`verify_task1.py`** still arrives at T1R.8; the check is rewritten per increment in
   `%TEMP%\opencode\`. The 2c version is the most general: full-catalogue prerequisite
   resolution, which the T1R.8 script should keep.
2. **`youtube: []`** in every record, by design until T1R.5.
3. **Key-knowledge coverage** is mapped by hand above; still not machine-checked. T1R.8.
4. **T1R.1 open items unchanged:** Q4 density, the 26 % math share, spreadsheet file names,
   the empty `working\task2\`, `user_note_do_not_build.txt`.
5. **Stale handoff artefacts.** `working\handoff\2026_10_29_compaction_report.md` describes
   2c as "drafted in reasoning only"; it is superseded by this note and by the new handoff.
   It was left untouched because it is a historical artefact.
6. **T1R.3 is the biggest remaining spoke** (11 chapters, 280 h) and the first with a
   sub-chapter policy decision already fixed: QGIS is one chapter, not a lab.

## Related docs

- `projects\Grey_Eye_School\GeoData\Prepa\schema\chapter-record.md` — the contract
- `projects\Grey_Eye_School\GeoData\Prepa\curriculum\chapters.md` · `.fr.md` — the index
- `projects\Grey_Eye_School\GeoData\Prepa\baseline.md` — part 2 §4 and part 4, the sources
- `projects\Grey_Eye_School\GeoData\Prepa\register\long-concepts.md` — L1, L5, L6
- `working\handoff\2026-10-29_0844_T1R.2b_informatique-handoff.md` — the increment pattern
- `working\task1R\2026-10-29_T1R.2b_informatique-spoke.md` — the note followed
