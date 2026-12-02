# Open questions — T1R.1

- **Date:** 2026-10-29
- **Increment:** T1R.1 — architecture, chapter schema, year plan
- **Status:** answered 2026-10-29 — see `question_on_task_answers.txt`
- **Owner:** Gui Rho

Each question carries the default I will apply if you do not answer. Nothing is
built until you validate T1R.1 anyway: a default is a proposal, not a decision.

## Q1. IGN software list

The year plan needs one IGN module. Default: Géoportail, MicMac, RGE ALTI /
LiDAR HD, QGIS + IGN plugins, used inside the drone mapping project.

Blocks: the IGN module inside the year plan.

## Q2. French companion scope

Default: year plan and agenda, reference subject maps, glossary, YouTube chapter
descriptions. Spreadsheets get bilingual headers + a `Vocabulaire` sheet, not a
full French duplicate. Working documents stay English.

Blocks: the shape of every T1R deliverable.

## Q3. Five spokes or six?

The layout default is `reference\en\01..06` — six files. Five subjects exist, and
QGIS is a chapter inside Géomatique, not a subject. What is the sixth spoke: a
year-plan / IGN spoke, a glossary spoke, or do we drop to five?

Blocks: the T1R.1 directory layout. I will not invent a sixth subject.

## Q4. Progress tracking

Keep `GeoData\Prepa\progress-tracking-blueprint.md` and build it at T1R.7, or
redesign it first? Default: keep, build.

Blocks: how a progress row keys into a chapter ID.

## Q5. Ten spreadsheets

Ten separate `.xlsx` files, or one workbook with ten sheets? Default: ten files,
as settled at W1. Can wait for T1R.6.

## Q6. Record format for a chapter

Default: one English Markdown chapter record per chapter, with a fixed field header
(id, subject, domain, prerequisites, key knowledge, mastery evidence, load, spiral,
resources, YouTube), and every other deliverable generated from it. Alternative:
YAML or JSON records rendered to Markdown.

Blocks: the schema itself, which is the first T1R.1 output.

## Settled, not asked

- **T1R notes live in `working\task1R\`.** W1–W3 stay in `working\task1\`.
- **`R` is a general suffix**, not a TASK1 special case: any task folder may gain it
  when the task is revised. Dates and notes keep the trail readable.
- **The two School inbox files are gone** by the owner's decision of 2026-10-28;
  the 16:07 handoff is their record.
