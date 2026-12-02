# Session Handoff — W3 School rules, then T1R.1–T1R.8

**Date:** 2026-10-28 16:07
**Status:** W1 (QGIS absorption) and W2 (workspace core docs) are **executed,
validated, and written as working notes**. W3 is next, nothing started.
**This is a handoff, not a validated working note.**

Read in this order:

1. This file
2. `NEXT_BUILD.txt` — the queue is authoritative, this file explains it
3. `GOVERNANCE.md` — rules 1, 3, 4, 7 are the ones that bind
4. `projects\Grey_Eye_School\AGENTS.md` — the file W3 rewrites
5. `projects\Grey_Eye_School\NEXT_BUILD.md` — the reset School queue
6. `working\handoff\2026-10-28_1446_task1-rework-handoff.md` — **the detailed T1R plan** (status: Consumed). Its §9 holds the Task1 content architecture; this file does not repeat it
7. `projects\Grey_Eye_School\GeoData\info_task1_comments.txt` — **latest authority for Task1 content**
8. `projects\Grey_Eye_School\GeoData\info_task1.txt`, then `GeoData\Prepa\baseline.md`

Files 6, 7 and 8 decide *what* Task1 contains. This file decides *what happens
next* and what not to redo.

---

## 1. What this session did

| Increment | Result | Note |
|---|---|---|
| **W1** | `Grey_Eye_QGIS` absorbed as `Grey_Eye_School\QGIS\`. History bundled and verified first; nested `.git` and the source project removed with explicit approval; School admin docs reset | `working\task1\2026-10-28_W1_qgis-absorption.md` |
| **W2** | TOP0 rule 5 retired; TOP1 project map rebuilt; GOVERNANCE rules 3 and 7 rewritten; ADR-002 written and accepted; project template, queue, `.gitignore`, `opencode.jsonc`, verifier; TASK2 parked | `working\task1\2026-10-28_W2_workspace-core-docs.md` |
| — | `working\` split into one folder per massive task (`task0\`, `task1\`, `task2\`) on the owner's instruction | `working\README.md` |

Both notes are `Status: validated`. The owner validated W1 after reading its note,
W2 in chat (*"Very good… I validate the rest"*).

## 2. Verified current state

Confirm any line below with `python scripts\verify_environment.py` — it now checks
this topology and fails on the old one.

| Fact | Value |
|---|---|
| TOP2 projects | exactly `Grey_Eye_Fly`, `Grey_Eye_School` |
| Tool folder | `projects\Grey_Eye_School\QGIS\` — README, NOTES, `start\`; no `AGENTS.md`, no `.git` |
| QGIS history | `backups\Grey_Eye_QGIS-history_2026-10-28.bundle`, verified complete (1 commit `7a64fe1`) |
| TOP2 commits | School: `47b4b4c` (absorption), `f9000c4` (admin reset), on top of `f1dfe8c`. Fly untouched. No remote |
| School working tree | clean but for three untracked inbox files: `GeoData\info_task1.txt`, `GeoData\info_task1_comments.txt`, `GeoData\Prepa\reference-document.md` |
| `working\` | `task0\` (0.1–0.8 + `user_ticket\`), `task1\` (W1, W2 notes + a raw planning dump), `task2\` (owner's comments), `handoff\` flat |
| `Content\` | **does not exist** and is a forbidden root in the verifier |
| `archive\`, `backups\` | untouched, at the root, as decided — the owner confirmed his suggestion to move them was a test of rule 1 |
| ADR-001 | amended, body readable as history; ADR-002 accepted 2026-10-28 |
| TASK2 | 9 items parked in `governance\TASK2-workspace-upgrade-backlog.md`; nothing built |

## 3. Locked decisions — do not reopen without the owner

Carried forward and updated:

| Topic | Decision |
|---|---|
| **QGIS** | One folder, `Grey_Eye_School\QGIS\`. A tool, never a project. One standalone chapter in Géomatique, not a lab in every chapter |
| **Drone** | Two tracks, one subject. Simulator-first (Liftoff: Micro Drone), hardware optional, ESP32 build is an example. End goal: autonomous photos → DTM |
| **Reference docs** | Hub + per-subject spokes. English main, French companion for planning and vocabulary. The "one reference document" rule is **obsolete** — W3 must state what replaced it |
| **Spreadsheets** | 10 files, flat + styled, bilingual headers + `Vocabulaire` sheet |
| **Year rhythm** | Mornings = hard learning and new concepts; afternoons = drone project and practice; exception when the drone topic is itself hard learning. 39 h/week over 36 weeks + 4 buffer |
| **Governance rule 3** | *One validation at a time*, not one plan at a time. Plans may cover several increments |
| **Rule 7** | *Tools are not projects* — a tool folder carries a README, never an `AGENTS.md` or a nested `.git` |
| **`Content\`** | Retired and prohibited. Do not recreate |
| **TOP0 rule 5** | The personal-data rule. `Content` is gone from TOP0 entirely |
| **TASK2** | Parked, not built. GEWA, the `working\`/`task-completed` unification, the backlog, per-project queue naming, multi-agent access, a `data\` folder, GRAI mode |
| **TOP1 rename** | **Dropped** by the owner 2026-10-28. No benefit |
| **`archive\` / `backups\`** | Stay at the root, untouched. Moving them is refused permanently unless the owner says otherwise |
| **Model** | No change. The earlier model note is dead |

## 4. W3 — the next increment, exactly

**Rewrite** `projects\Grey_Eye_School\AGENTS.md`. This is a rewrite, not an
amendment chain: the current file still describes the TASK0 skeleton ("one
reference document", `GeoData\Prepa` as the *only* folder, a Farm reference removed
only in W1).

Keep the layer contract at the top (TOP0 → TOP1 → this file, nothing repeated), the
privacy rule, the evidence rule, the no-local-bookkeeping rule and the verification
block. Keep rule numbering stable where another document cites it; when a rule is
replaced, say what it replaces.

Required sections:

1. **What the project is** — one-year self-school, planning + progress, entry to
   Géodata Paris / ENSG (ING1).
2. **Workstreams** — reference docs, YouTube guide, spreadsheets, progress, QGIS
   tool, Fly alignment. This is the "massive multitask" the owner asked to see
   explained.
3. **Scope** — in/out. No Farm reference. No publication.
4. **Subjects** — the five codes; Drone has two tracks.
5. **Structure** — `GeoData\Prepa\` (content) + `QGIS\` (tool) + four admin files.
6. **Documentation architecture** — hub + spokes; what the single reference document
   became.
7. **Language policy** — English source of truth, French learning aid, glossary.
8. **QGIS** — one standalone chapter; the folder is a tool, the QGIS → Excel
   pipeline an optional Informatique exercise.
9. **Drone** — simulator-first, hardware optional, ESP32 as example, end goal DTM.
10. **Rules** — privacy, evidence, no local bookkeeping; rule 1 rewritten for two
    folders; the obsolete reference-document rule replaced.
11. **Check-in routine** — the five questions, five cells, "writes, does not
    interview".
12. **State** — Task1 rework 2026-10-28; T1.1–T1.4 reset; W1/W2 done.
13. **Verification** — the layer-loading command.

Also update in W3, if the rewrite changes them: `README.md` (tree/hub),
`GeoData\Prepa\README.md` (naming the spokes it will receive). Do **not** build
content — W3 is the rules and the architecture of the documents, not the documents.

Commit scope: `AGENTS.md`, `README.md`, `GeoData\Prepa\README.md`. Local only, no
push.

## 5. Then T1R.1 → T1R.8

Summary only — the full architecture (chapter record, mastery evidence, long-concept
register, year plan, spreadsheets, verification) is in the consumed handoff §9.

| # | Increment | Output |
|---|---|---|
| T1R.1 | Architecture + schema + year plan | English main + French companion; chapter IDs, mastery evidence, long-concepts register, year plan, IGN module |
| T1R.2 | Reference: Math, Informatique, Data | EN main + FR companion per subject |
| T1R.3 | Reference: Géomatique | QGIS as **one** standalone chapter |
| T1R.4 | Reference: Drone | Simulator-first, two tracks |
| T1R.5 | YouTube guide + channel map | GeoMindz "Introduction to GIS: complete lecture" (86 videos) in Géomatique; `videos.csv` + generated `channel-map.md` |
| T1R.6 | Spreadsheets | 10 files, flat + styled |
| T1R.7 | Progress tracking | 5 progress files + index script |
| T1R.8 | Verification + task log | `verify_task1.py`, working note, `task-completed\` entry |

Each stops for validation. Plans may cover several increments; building and
validation are sequential.

## 6. Where the source material sits

| Source | Role | Path |
|---|---|---|
| `info_task1_comments.txt` | **Highest authority** — the owner's latest instructions | `GeoData\` |
| `info_task1.txt` | The Task1 + workspace ticket | `GeoData\` |
| `baseline.md` | Retained maps, critique, generator, justification | `GeoData\Prepa\` |
| `Plan.docx` | ING1 course codes, 6 blocks, 9-month drone roadmap — **example, not mandatory** | `projects\Grey_Eye_Fly\` |
| `ESP32 drone.docx` | Micro-drone build — **example, not mandatory** | `projects\Grey_Eye_Fly\` |
| `plan.xlsx` | Budget, course maps, drone components | `projects\Grey_Eye_Fly\` |

`reference-document.md` in `Prepa` is an 82-line placeholder with wrong line
references. It is **replaced** in T1R.2–T1R.4, never extended.

## 7. Cautions

- **Do not** read, write, move, or delete under `memory\` or `backups\`. Appending a
  new backup is allowed; overwriting or deleting is not. `archive\` and `backups\`
  stay where they are.
- **Do not** push, publish, add a remote, or open a PR.
- **Do not** recreate `Content\`. The verifier fails if it appears.
- **Do not** create an `AGENTS.md` or a `.git` anywhere except at a TOP2 project
  root.
- **Do not** mark an increment `DONE` without the evidence that proves it. Four
  increments were falsely marked done on 2026-10-27; that is the mistake this whole
  rework repairs.
- **Do not** write the working note before the owner validates.
- **Do not** attach QGIS to every Géomatique chapter, and do not make the ESP32
  build mandatory.
- **Do not** invent YouTube URLs, course codes, or prerequisites.
- **Do not** build TASK2 items.

## 8. Still open — ask, do not assume

1. **IGN software list** — default: Géoportail, MicMac, RGE ALTI / LiDAR HD, QGIS +
   IGN plugins. Confirm before T1R.1.
2. **French companion scope** — default: year plan, reference subject maps,
   glossary, YouTube chapter descriptions. Spreadsheets get bilingual headers +
   `Vocabulaire`, not a full duplicate.
3. **Reference file layout** — default: `reference-document.md` (EN hub),
   `reference-document.fr.md` (FR hub), `reference/en/01..06`, `reference/fr/01..06`.
4. **Progress tracking** — keep the existing blueprint and build it, or redesign.
   Default: keep, build.
5. **Ten spreadsheets** — ten files, or one workbook of ten sheets. Default after
   W1: ten files. Settle at T1R.6.
6. **The three untracked files** in the School repo — should the ticket be tracked?
   The owner decides.

## 9. Suggested opening phrase for the fresh session

> Read `working\handoff\2026-10-28_1607_W3-school-rules-handoff.md`, then do W3 —
> rewrite the School `AGENTS.md`. Show the evidence and stop for validation.

## 10. Related docs

- `working\task1\2026-10-28_W1_qgis-absorption.md`
- `working\task1\2026-10-28_W2_workspace-core-docs.md`
- `working\handoff\2026-10-28_1446_task1-rework-handoff.md` — the detailed T1R plan
- `governance\ADR-002-workspace-topology.md`
- `governance\TASK2-workspace-upgrade-backlog.md`
- `working\task2\comments on task 2.txt` — the owner's TASK2 answers, quoted in the register
- `projects\Grey_Eye_School\QGIS\README.md`, `QGIS\NOTES.md`
- `scripts\verify_environment.py`
