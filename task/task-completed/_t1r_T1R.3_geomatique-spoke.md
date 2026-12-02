# 1-line: T1R.3 Géomatique spoke

# Working Note — T1R.3 Géomatique spoke

- **Date:** 2026-10-29
- **Related project:** Grey_Eye_School
- **Layer:** TOP2
- **Increment:** T1R.3 (fourth spoke written, after the owner's split of T1R.2)
- **Status:** validated

## Previous state

T1R.2c was validated and committed (`486ade7`): Math, Informatique and Data spokes,
34 records and 694 h per language. Géomatique existed only as eleven catalogue rows and one
baseline table:

| Item | State before this increment |
|---|---|
| `reference\en\02_geomatique.md` · `fr\02` | did not exist |
| Géomatique chapters | 11 rows in the catalogue, no content, no evidence |
| QGIS | one catalogue row, `GM-SIG-03`, and a project rule; no chapter text |
| Hub *State* column | `en/02` said `T1R.3`, the French row grouped three spokes |
| Checker | the T1R.2c throwaway in `%TEMP%\opencode\` |

## Context

Bound by governance rules 3, 4 and 5 and by the handoff's §4 rules: one spoke per subject,
IDs and order from the catalogue, `contents` from the baseline's content columns, 3–6
verb-first key knowledge, mastery evidence doable at home with testable pass criteria, a
justification citing the baseline, and a real French translation.

The one chapter with no baseline row is `GM-SIG-03`. The baseline's Géomatique table
(part 2 §1) has ten rows and names QGIS only as the working environment of the two GIS
rows; the owner's instruction of 2026-10-28 makes it a chapter. That is the only place in
this spoke where the source of a record is an instruction rather than the baseline, and it
is cited as such.

## Decisions

1. **`GM-SIG-03` is a standalone chapter, sourced from the owner's instruction.** Quoted in
   the record and in the traceability table: *"QGIS is like a big chapter, not every chapter
   related. Make it separate, not dependant."* (`projects\Grey_Eye_School\AGENTS.md`,
   §QGIS). No other chapter is a QGIS lab, and the `QGIS\` tool folder is never a
   curriculum dependency.
2. **`official_code: U02, U03, U13, U22` on all eleven records.** Same reasoning as 2a–2c:
   the baseline gives *Réf. U02, U03, U13, U22* once for the subject and never assigns a
   code chapter by chapter.
3. **Quarter header is Q1 3 · Q2 2 · Q3 5 · Q4 1.** Hours: 64 + 56 + 132 + 28 = 280. Q3
   carries five chapters and 132 h, the heaviest quarter of the year, because the two GIS
   chapters, the QGIS chapter and the XL photogrammetry chapter all land there.
4. **Four same-quarter prerequisites, each with the internal order stated** in the
   prerequisite's `why` and in the justification: `GM-REF-01` after `MP-ALG-02` (Q1),
   `GM-TOP-02` after `MP-OPT-02` (Q2), `GM-SIG-02` and `GM-SIG-03` after `GM-SIG-01` (Q3).
   No chapter added, no quarter moved.
5. **`GM-PHO-02` keeps one prerequisite, as the catalogue says.** The raster model it needs
   comes from `GM-SIG-01` (Q3), but the catalogue lists only `MP-OND-02`; the dependency is
   therefore named in the justification and **not** added to `internal_prereqs`. Same rule as
   2c: the catalogue wins, and nothing is changed in it.
6. **Instrument chapters are proven at home without an instrument.** `GM-TOP-01`,
   `GM-REF-03` and the RTK half of `GM-TOP-02` use an observation table in field-book form,
   archived or published data (RGP, NGF-IGN69) and a simulated traverse with injected
   errors. Instrument handling sits in the 240 h of U22 field placements, which are
   integration time, not chapter time. Stated in the spoke header, both languages.
7. **Coverage was repaired before presentation, not explained away.** The first pass left
   five key-knowledge items with no evidence behind them (EPSG reading, height conversion,
   metadata, DSM/DTM height, 3-D exaggeration, coplanarity, SAR coherence,
   scale/generalisation). Seven pass criteria were strengthened and a fifth evidence added to
   `GM-SIG-01`, `GM-SIG-03`, `GM-PHO-01` and `GM-PHO-02`. The by-hand mapping is recorded
   below; every item now has an evidence.
8. **Web resources carry a title only, as in 2a–2c.** The first pass added an author to each
   web entry and replaced three URLs; the owner asked for consistency ("I want consistency")
   and both changes were reverted. `projection-reference.org`, `surveyequipment.com` and
   `spatialanalysisonline.com` are back, and book and video entries keep title and author.
9. **No catalogue, schema, plan or register file was modified.**
10. **Hub, queues, README and this note were written after validation**, following 2a–2c.

## What changed

Created:

| File | Lines | Content |
|---|---|---|
| `projects\Grey_Eye_School\GeoData\Prepa\reference\en\02_geomatique.md` | 1,218 | 11 records, EN, 280 h, 5 domains, traceability table |
| `projects\Grey_Eye_School\GeoData\Prepa\reference\fr\02_geomatique.md` | 1,230 | the same 11 records translated, same IDs and keys |

Updated after validation:

| File | Change |
|---|---|
| `GeoData\Prepa\reference-document.md` · `.fr.md` | *State* column: `en/02` and `fr/02` written, the French grouped row now `00, 04`; `en/00` moves to T1R.4; status line and §Next follow 3 done / T1R.4 next |
| `projects\Grey_Eye_School\NEXT_BUILD.md` | 3 marked DONE with its note, T1R.4 moved to NEXT, sequence line updated; 2c's "three subject spokes" corrected to "the three spokes of the T1R.2 split" |
| `GeoData\Prepa\README.md` | a *Built at T1R.3* section; the *Next* table drops Géomatique and starts at T1R.4 |
| `NEXT_BUILD.txt` (workspace) | 3 DONE with its note, T1R.4 NEXT, 2c's sentence corrected the same way |

## Evidence

**Record check** — `%TEMP%\opencode\t1r3_check.py`, generalised from T1R.2c:

```
en: 11 records, 280 h
fr: 11 records, 280 h
quarters: Q1 3, Q2 2, Q3 5, Q4 1
evidence per record: [4, 4, 4, 4, 4, 5, 4, 5, 5, 5, 4]
  note en:GM-REF-01: 4 evidence for 5 key_knowledge   (and six more, both languages:
  ...                                                 the fifth item is covered by a
                                                      pass criterion added to ME-1..ME-4)

ERRORS: 0
exit=0
```

What the check verifies, per record and in both languages: every required field present and
non-empty; heading title, `id`, `chapter`, `domain`, `quarter`, `load.size`, `load.hours`
equal to the catalogue of the file's language; `contents` within 2–10; `key_knowledge`
within 3–6; `internal_prereqs` equal to the catalogue's prerequisite list, each entry
carrying a `why`, every ID a real chapter of the 53, none studied later than the chapter;
`co_reqs` resolving to real chapters, each with a `why`; `spiral` keys exactly D7, D30,
D90; every mastery evidence carrying `id/type/task/pass/retry` with a declared type;
`justification` non-empty; every book and video carrying title and author; `official_code:
U02, U03, U13, U22`; `youtube: []`; no `TODO`, `TBD`, `lorem`; EN and FR field sets, ID
order, evidence counts and key-knowledge counts identical.

**Key-knowledge coverage, by hand** (one evidence at least per item):

| Record | Mapping |
|---|---|
| `GM-REF-01` | 1→ME-2, 2→ME-1, 3→ME-4, 4→ME-3, 5→ME-4 |
| `GM-REF-02` | 1→ME-1+ME-4, 2→ME-1, 3→ME-2, 4→ME-3, 5→ME-2 |
| `GM-REF-03` | 1→ME-1, 2→ME-4, 3→ME-2, 4→ME-3, 5→ME-4 |
| `GM-TOP-01` | 1→ME-4+ME-1, 2→ME-1, 3→ME-2, 4→ME-4, 5→ME-1 |
| `GM-TOP-02` | 1→ME-1, 2→ME-2, 3→ME-3, 4→ME-1+ME-2, 5→ME-1 |
| `GM-SIG-01` | 1→ME-3, 2→ME-1, 3→ME-2, 4→ME-1, 5→ME-5 |
| `GM-SIG-02` | 1→ME-1, 2→ME-2, 3→ME-4, 4→ME-3, 5→ME-1 |
| `GM-SIG-03` | 1→ME-4, 2→ME-1, 3→ME-2, 4→ME-3, 5→ME-5 |
| `GM-PHO-01` | 1→ME-1, 2→ME-4, 3→ME-2, 4→ME-3, 5→ME-5 |
| `GM-PHO-02` | 1→ME-2, 2→ME-1, 3→ME-5, 4→ME-3, 5→ME-4 |
| `GM-CAR-01` | 1→ME-1, 2→ME-1+ME-3, 3→ME-2, 4→ME-1, 5→ME-2 |

**Encoding and structure**

```
en/02_geomatique.md: 1218 lines, 71085 bytes, utf-8 ok, BOM=False
fr/02_geomatique.md: 1230 lines, 79205 bytes, utf-8 ok, BOM=False
### ids: 11   yaml blocks: 11   official_code U02, U03, U13, U22: 11 in each file
EN D7 11 / D30 11 / D90 11   FR D7 11 / D30 11 / D90 11   J7/J30/J90 keys: 0
placeholders (TODO/TBD/lorem): 0
```

**Workspace verifier**

```
$ python scripts/verify_environment.py
RESULT: all checks passed        (exit 0)
```

**File state and commit**

```
$ git -C projects/Grey_Eye_School status --short
 M GeoData/Prepa/README.md
 M GeoData/Prepa/reference-document.fr.md
 M GeoData/Prepa/reference-document.md
 M NEXT_BUILD.md
?? GeoData/Prepa/reference/en/02_geomatique.md
?? GeoData/Prepa/reference/fr/02_geomatique.md
```

## User validation

2026-10-29, in chat: *"I want consistency. Otherwise, I validate."* The consistency fix
decision 8 describes was applied in the same turn, the check re-run clean, and the
increment stood as validated.

## New state

Géomatique has a checkable reference: eleven chapters, each with its content, operational
key knowledge, home-doable mastery evidence with pass criteria and retry, a D7/D30/D90
chain tied to later chapters, a justification citing the baseline or the owner's
instruction, expected misconceptions and resources — in English and in French, with
identical IDs. QGIS is one chapter, not a lab recurring everywhere.

**Four of the five subject spokes are written per language: `01_math-physique`,
`02_geomatique`, `03_informatique`, `05_data-sciences` — 45 records and 974 h in each
language.** Two spokes remain: `00_transversal` and `04_drone` (T1R.4), 196 h between them.

Long concepts: `GM-TOP-02` is L3's second chapter and L8's fourth, `GM-PHO-01` is L4's
first, `GM-SIG-02` is L5's first, `GM-PHO-02` is L6's first and L8's fifth, `GM-REF-02` is
L7's third. No register entry was invented and the register file is unchanged.

## Next increment

**T1R.4 — Drone and the transversal spoke**, `reference\en\04_drone.md` and
`en\00_transversal.md` + FR: 7 drone chapters, 178 h, two tracks, simulator first; and
`TR-IGN-01`, 18 h, the IGN software landscape. Then T1R.5–T1R.7 and T1R.8.

## Follow-ups

1. **`verify_task1.py`** still arrives at T1R.8; the check is rewritten per increment in
   `%TEMP%\opencode\`. The 2c/2c-style full-catalogue prerequisite resolution and the EN/FR
   parity checks should be kept.
2. **Schema wording vs 2a–2c practice.** `schema\chapter-record.md` says "Book, video, web;
   title and author minimum", while 2a–2c and this spoke give a web entry a title only.
   Either the schema line is amended to say "book and video: title and author; web: title",
   or the four spokes are brought to the schema. Nothing was changed; the owner decides at
   T1R.8. The check was relaxed to the 2a–2c practice for this increment.
3. **`youtube: []`** in every record, by design until T1R.5.
4. **Key-knowledge coverage** is mapped by hand above; still not machine-checked. T1R.8.
5. **T1R.1 open items unchanged:** Q4 density, the 26 % math share, spreadsheet file names,
   the empty `working\task2\`, `user_note_do_not_build.txt`.
6. **Field-book dependence.** `GM-REF-03` ME-1 and `GM-TOP-01` ME-1 need a field book or an
   observation table in field-book form. It does not exist yet; it is either produced with
   the chapter material at T1R.6/T1R.7 or taken from the U22 placements. This is the one
   evidence dependency that needs a decision before the year starts.
7. **`GM-PHO-01` ME-2** asks for 30–60 photographs at about 1 cm GSD, with 5 control points
   and 3 check points. Doable with a phone over a small object or a parcel; worth confirming
   against the equipment actually available.

## Related docs

- `projects\Grey_Eye_School\GeoData\Prepa\schema\chapter-record.md` — the contract
- `projects\Grey_Eye_School\GeoData\Prepa\curriculum\chapters.md` · `.fr.md` — the index
- `projects\Grey_Eye_School\GeoData\Prepa\baseline.md` — part 2 §1 and part 4, the sources
- `projects\Grey_Eye_School\GeoData\Prepa\register\long-concepts.md` — L3–L8
- `working\task1R\2026-10-29_T1R.2c_data-sciences-spoke.md` — the note this one follows
