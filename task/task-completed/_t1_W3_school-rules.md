# 1-line: W3 School rules + documentation architecture

# Working Note — W3 School rules + documentation architecture

- **Date:** 2026-10-28
- **Related project:** Grey_Eye_School
- **Layer:** TOP2
- **Increment:** W3
- **Status:** validated

## Previous state

`projects\Grey_Eye_School\AGENTS.md` was still the TASK0 skeleton written on
2026-10-26 and amended once during W1:

| Section | Said | Reality on 2026-10-28 |
|---|---|---|
| Purpose | one-year self-school, plan + track | still true |
| Scope | "the five subject maps, **the reference document**" | the single document rule is obsolete |
| Structure | one content folder `GeoData\Prepa` | two folders: `Prepa` + the `QGIS\` tool |
| Rules | rule 4 "One reference document" | replaced by hub + spokes, never amended |
| Check-in | progress files "not built yet" | true, but no link to the workstreams |
| Workstreams | absent | six streams run in parallel since 2026-10-28 |
| QGIS | a tool folder, one paragraph | one standalone chapter, not a dependency |
| Drone | absent | two tracks, simulator-first, hardware optional |

The file described the initiation skeleton, not the massive multitask the owner
named on 2026-10-28:
*"All those rules documents were established together, at the workspace initiation
so we had a skeleton-logic to follow. Need update, explaining this current massive
multitask."*

The other two School documents carried the same drift: `README.md` still listed two
inbox files and no workstreams, and `GeoData\Prepa\README.md` still presented "one
reference document" as a deliverable.

## Context

W3 is the last workspace increment of TASK1 before the content sequence
(T1R.1–T1R.8). W1 absorbed QGIS as a tool folder, W2 rebuilt the workspace docs and
freed rule 3 ("one validation at a time"). W3 therefore had one job: make the third
instruction layer tell the truth about the project as it is now.

Constraints carried from the handoff:

- this is a **rewrite**, not an amendment chain;
- the layer contract stays at the top — nothing from TOP0 or TOP1 is repeated;
- privacy, evidence and no-local-bookkeeping rules survive verbatim;
- rule numbers stay stable where another document cites them, and every replaced
  rule says what it replaces;
- W3 writes rules and architecture only — **no content**.

## Decisions

1. **Rule 1 is rewritten, not renumbered.** It now names both folders:
   `GeoData\Prepa` holds the content, `QGIS\` holds the tool. The verification
   command quotes rule 1, so its number had to survive.
2. **Rule 4 is replaced.** "One reference document" becomes "Hub and spokes, one
   record per chapter", with the replacement stated in the rule itself. The owner
   confirmed the old rule was the baseline skeleton, not eternal law.
3. **Rules 2, 3, 5, 6, 7 are untouched** in number and meaning. Nothing in W3 needed
   to reopen planning order, spreadsheet editions, evidence, privacy, or
   bookkeeping.
4. **Six workstreams, one dependency order.** Reference docs → YouTube →
   spreadsheets → progress, with the QGIS tool already in place and Fly alignment
   ongoing. Each stream consumes the chapter record; one chapter change updates its
   consumers in the same increment.
5. **English main, French companion**, with an explicit list: year plan, subject
   maps, glossary, YouTube descriptions. Spreadsheets get bilingual headers and a
   `Vocabulaire` sheet, not a duplicate.
6. **The QGIS chapter is standalone** in Géomatique, quoting the owner's words; the
   pipeline is an optional Informatique exercise. The folder can be used without
   being a curriculum dependency.
7. **Drone = one subject, two tracks, simulator first.** Track A systems and
   simulation, Track B autonomous acquisition; ESP32 hardware explicitly an example,
   end goal a DTM checked in QGIS.
8. **The spoke count is not invented.** The working layout (`reference\en\01..06`,
   `reference\fr\01..06`) is recorded as the T1R.1 default, and the file says the
   five-or-six question is settled against the owner's comments at T1R.1. An earlier
   draft explained "six spokes" with a fabricated reason; it was corrected before
   validation.
9. **Missing inbox files are stated, not papered over.** `GeoData\info_task1.txt` and
   `info_task1_comments.txt` are absent from disk. The rewrite records them as
   missing and defers to the owner instead of citing an authority that cannot be
   read.
10. **`NEXT_BUILD.md` was corrected in the same increment.** Line 77 pointed at the
    two deleted files; the owner approved the fix during validation and confirmed
    the deletion was deliberate.

## What changed

- `projects\Grey_Eye_School\AGENTS.md` — full rewrite, 148 → 258 lines. Fourteen
  sections: What this project is · Workstreams · Scope · Subjects and codes ·
  Structure · Documentation architecture · Language policy · QGIS · Drone · Rules ·
  Where things go · Check-in routine · State · Verification. The layer contract,
  the ADR deviation block, the check-in routine and the verification command are
  kept.
- `projects\Grey_Eye_School\README.md` — state table updated to W3, workstreams
  table added, tree corrected (the two deleted inbox files removed, the stub marked
  as replaced), entry points adjusted, verify text now expects both folder names.
- `projects\Grey_Eye_School\GeoData\Prepa\README.md` — "Received" table completed
  with `reference-document.md` and `progress-tracking-blueprint.md`; a "What the year
  will add here" table names the spokes and workstream files it will receive; the
  obsolete "one reference document" deliverable is folded into the architecture;
  open questions consolidated.
- `projects\Grey_Eye_School\NEXT_BUILD.md` — W3 recorded as DONE; the user note now
  states that the two inbox files were deleted on purpose and that operation
  comments will go to the task folder under `working\`.
- `NEXT_BUILD.txt` (workspace) — W3 DONE with its note reference; the TASK1
  authority line now points at the 16:07 handoff, which records the deleted ticket
  and comments, then `baseline.md`.

**Not changed:** no content built, no spoke created, no spreadsheet, no progress
file, no QGIS file. `QGIS\` untouched. `GeoData\Prepa\reference-document.md` still
untracked, still the stub, still scheduled for replacement at T1R.2–T1R.4.

## Evidence

**Section inventory of the new `AGENTS.md`**

```
$ grep -n "^## " AGENTS.md
15 What this project is · 28 Workstreams · 48 Scope · 58 Subjects and codes
76 Structure · 110 Documentation architecture · 133 Language policy · 149 QGIS
163 Drone · 179 Rules of this project · 209 Where things go
218 Check-in routine · 235 State · 248 Verification
```

**Rule numbering stable**

```
$ grep -nE "^[0-9]+\. \*\*" AGENTS.md   (rules section)
184 rule 1 — GeoData\Prepa content / QGIS\ tool   (rewritten, same number)
190 rule 2 — Plan, then track                     (unchanged)
192 rule 3 — Two editions per subject             (unchanged)
195 rule 4 — Hub and spokes, one record per chapter (replaces "One reference document")
201 rule 5 — The source is evidence               (unchanged)
204 rule 6 — Private                              (unchanged)
206 rule 7 — No local bookkeeping                 (unchanged)
```

**Retired references removed**

```
$ grep -rn "Farm\|one reference document\|One reference document" projects/Grey_Eye_School --include="*.md" --include="*.txt"
AGENTS.md:113   "one reference document" was a starting skeleton … obsolete   # deliberate note
AGENTS.md:199   *(Replaces the 2026-10-26 rule "One reference document" …)*   # deliberate note
Prepa/README.md:13  to_do.txt — the original brief: one reference document …  # history
Prepa/README.md:47  The obsolete 2026-10-26 rule of "one reference document" … # deliberate note
```

No `Farm` hit. Every remaining mention is either history or the stated replacement.

**File state**

```
$ git -C projects/Grey_Eye_School diff --numstat
137  26  AGENTS.md
55   28  GeoData/Prepa/README.md
16   2   NEXT_BUILD.md
29   14  README.md
```

**Workspace verifier**

```
$ python scripts/verify_environment.py
RESULT: all checks passed        (exit 0)
```

**Tool-folder contract still holds**

```
$ test ! -f projects/Grey_Eye_School/QGIS/AGENTS.md && echo "QGIS: no AGENTS.md"
$ test ! -d projects/Grey_Eye_School/QGIS/.git   && echo "QGIS: no .git"
```

**Layer loading** — not run by the agent (the command spawns a nested session). The
verification block is unchanged in form and still expects rule 1.

## User validation

2026-10-28, in chat, after the W3 evidence was shown:

> *"Thing 1. I confirm I deleted them, to avoid redundance or misalignement, as the
> handoff already stated everything you needed. Next times, I'll write these
> operations comments in the corresponding /task folder inside /working. It'll be
> clearer. You can fix the otherthing. I validate"*

- The deletion of `GeoData\info_task1.txt` and `info_task1_comments.txt` is
  **confirmed and intended**: the 16:07 handoff already carried their content, and
  keeping both created redundancy and misalignment.
- Future operation comments will be written into the task folder under
  `working\` (for TASK1, `working\task1\`), not left in project inboxes.
- The `NEXT_BUILD.md` line-77 fix was approved and applied.
- W3 validated as built.

## New state

The School layer states the project as it now is:

- one-year self-school, two purposes: plan the content, track progress;
- six workstreams, each tied to its T1R increment and its state;
- two folders: `GeoData\Prepa` content, `QGIS\` tool (not a project);
- documentation architecture hub + spokes, one record per chapter, English main,
  French companion;
- QGIS as one standalone chapter, drone simulator-first with hardware optional;
- rules 1–7 numbered as before, rule 1 rewritten, rule 4 replaced with its
  predecessor named;
- privacy, evidence and no-local-bookkeeping rules intact;
- no source claimed that cannot be read: the two deleted inbox files are recorded as
  deleted, with the handoff as their record.

Verify from the workspace root:

```bash
python scripts/verify_environment.py
```

Expected: `RESULT: all checks passed`, exit 0.

Verify the layer from inside the project:

```bash
cd C:\Users\Admin\Documents\Grey_Eye\projects\Grey_Eye_School
opencode run "No tools. Name your project, state its purpose, and quote the rule about GeoData\Prepa."
```

## Next increment

**T1R.1 — Architecture, schema and year plan.** It follows because the rules now
name a chapter record as the source of truth and nothing defines it yet. T1R.1
settles the record schema, the chapter IDs, the long-concept register, the year plan
(mornings hard learning, afternoons drone and practice, 39 h/week over 36 weeks plus
4 buffer), the IGN module, and the five-or-six spoke layout.

Open before it starts: the IGN software list, the French companion scope, the spoke
layout, the progress-tracking blueprint, ten files versus one workbook, and whether
the task ticket should be tracked. All five are recorded in the handoff §8.

## Follow-ups

1. **The two deleted inbox files** are gone by the owner's decision. The handoff is
   now the only record of the ticket and the comments; it stays in
   `working\handoff\` as a consumed document.
2. **Operation comments** go to `working\task1\` from now on, per the owner. No new
   convention document is written until he asks for one.
3. **`reference-document.md`** is still the 82-line stub and still untracked.
   Replaced in T1R.2–T1R.4, never extended.
4. **The spoke count (five or six)** is deliberately left open; T1R.1 settles it.
5. **No `task-completed\` entry**: TASK1 is not finished. T1R.8 writes it.

## Related docs

- `working\handoff\2026-10-28_1607_W3-school-rules-handoff.md` — the increment spec
- `working\handoff\2026-10-28_1446_task1-rework-handoff.md` — §9 Task1 architecture
- `working\task1\2026-10-28_W1_qgis-absorption.md` — QGIS absorbed as a tool
- `working\task1\2026-10-28_W2_workspace-core-docs.md` — workspace docs and governance
- `governance\ADR-002-workspace-topology.md` — the accepted topology
- `docs\project-template.md` — the School deviation register
- `projects\Grey_Eye_School\AGENTS.md` — the rewritten layer
