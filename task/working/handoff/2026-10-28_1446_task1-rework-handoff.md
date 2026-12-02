# Session Handoff — TASK1 rework + workspace sync

**Date:** 2026-10-28 14:46
**Status:** Consumed 2026-10-28 16:07. W1 and W2 were executed and validated from this plan; W3 is next — see `2026-10-28_1607_W3-school-rules-handoff.md`.
**This is a handoff, not a validated working note.**

Read in this order:

1. This file
2. `NEXT_BUILD.txt`
3. `projects\Grey_Eye_School\GeoData\info_task1.txt`
4. `projects\Grey_Eye_School\GeoData\info_task1_comments.txt` — **latest authority**
5. `projects\Grey_Eye_School\GeoData\Prepa\baseline.md`
6. `projects\Grey_Eye_School\GeoData\Prepa\to_do.txt`
7. `projects\Grey_Eye_School\AGENTS.md`, `README.md`, `NEXT_BUILD.md`
8. `projects\Grey_Eye_Fly\Plan.docx`, `ESP32 drone.docx`, `plan.xlsx` — **examples, not mandatory**

---

## 1. Why this handoff exists

The user asked for a full workspace core-doc update and a Task1 rebuild. A long
planning session produced a plan. The user answered five decisions, then added
`info_task1_comments.txt`, which changes several points. The plan was revised.
The user then said: *"You'll do this later. Write yourself a handoff note. Take
the last comments in info_task1_comments into account."*

Nothing was implemented. The next session starts at **W1**.

---

## 2. State found during planning

| Fact | Evidence |
|---|---|
| `projects\` holds **Fly, QGIS, School** | directory listing |
| **Farm is gone**; **Content is gone** | directory listing |
| **QGIS is still a TOP2 project**, with its own `.git`, `AGENTS.md`, `NEXT_BUILD.md` | `find`, `git log` |
| School queue marks **T1.1–T1.4 DONE**, but no `planning\`, `spreadsheets\`, or `progress\` exists | queue + `Prepa` listing |
| `reference-document.md` is an **82-line generic stub** with wrong line references and no real content | read |
| `verify_environment.py` **passes** while still expecting `Content/` and treating QGIS as a project | run, exit 0 |
| TOP0 rule 5 and GOVERNANCE rule 7 still reference **Content** | read |
| School `AGENTS.md` still references **Farm**; its check-in section is broken by a bad merge | read + git diff |
| Fly `Plan.docx` is a **46,224-character school + drone plan** (6 blocks, 9-month drone roadmap) | extracted text |
| Fly `ESP32 drone.docx` is an **88-line micro-drone build guide** (ESP32-S3, MPU6050, 4-in-1 ESC, PID, maiden flight) | extracted text |
| `plan.xlsx` has **Budget**, **Course Map MP**, **Course Map**, **Drone Comps** | openpyxl |
| The workspace root is **not a git repo**; School, Fly, QGIS each have one | `git status` |

**Conclusion:** the previous agent did not produce Task1. It produced a
placeholder and marked the queue done. The School queue must be **reset**, not
extended.

---

## 3. The user's latest comments — `info_task1_comments.txt`

Every point below is binding for the next session.

| Line | Comment | Interpretation |
|---|---|---|
| 3 | **"all ok"** | The overall plan is approved in principle. |
| 6 | **"7 too much QGIS reliance. QGIS is like a big chapter, not every chapter related. Make it separate, not dependant."** | Do **not** attach a QGIS lab to every geomatics chapter. Create **one standalone QGIS chapter**. The `QGIS\` folder is a tool, not a curriculum dependency. The QGIS → Excel pipeline is an optional Informatique exercise. |
| 8–13 | **Year plan / Agenda** | See §5. |
| 10 | **"flying on a simulator comes before manual flight. Student has already started with Liftoff:micro drone."** | Drone Track B starts with **Liftoff: Micro Drone**, then manual flight. Include a placement check because the student already has simulator time. |
| 11–12 | **"Morning sessions are dedicated to hard learning, deep focus and new concepts. Drone project related, building or flying (simulated or manual), are mainly in the afternoon (Unless hard learning about it)."** | Weekly template: mornings = theory/new concepts; afternoons = drone project (sim/build/fly) and practice; exception when the drone topic itself is hard learning. |
| 13 | **"add learning about IGN software (ideally using for drone project)"** | Add an **IGN tools module**: Géoportail, MicMac, RGE ALTI / LiDAR HD, QGIS + IGN plugins. Use them in the drone mapping project. Exact tool list still open — see §12. |
| 18 | **"geomatics: GeoMindz YTC has a playlist Introduction to GIS: complete lecture (86 videos)"** | Add this playlist to the Géomatique YouTube section. |
| 20 | **"channel map alternative: OK"** | Use the proposed `videos.csv` + generated `channel-map.md` alternative. |
| 24 | **"model note was about the current use, yesterday. No longer applicable."** | Drop the model-note mismatch from the risks/backlog. Do not change the model. |
| 25 | **"governance rule: one increment validation at a time. not necessarily one building/planning at a time. you may prepare plan for multiple task like we are doing now."** | Rule 3 is about **validation**, not planning. Plans may cover multiple increments; implementation and validation remain sequential. Update `GOVERNANCE.md` wording. |
| 27–29 | **"school rules need to be revised. One reference doc was only for the baseline, as a source of truth to start properly. No longer applicable. (All those rules documents were established together, at the workspace initiation so we had a skeleton-logic to follow. Need update, explaining this current massive multitask.)"** | Rewrite the School rules. The "one reference document" rule was a starting skeleton, not eternal law. The project is now a **massive multitask**: reference docs, YouTube, spreadsheets, progress, QGIS tool, Fly alignment. Explain this in `AGENTS.md`. |
| 31–35 | **"tbd drone: existing material was an example, not the mandatory path to follow. In fact, an all in one flight simulator would be better. This requires a Tx radiocontroller but removes the need for IMU sensors, ESC, capacitor and even the brain unit (ESP32-S3)."** | The ESP32 build is an **example**, not mandatory. Prefer **simulator-first** with a TX radio; an all-in-one simulator removes the need for IMU/ESC/capacitor/ESP32. End goal unchanged: autonomous photos → DTM. |

---

## 4. Locked decisions from the planning session

Do not reopen these without the user.

| Topic | Decision |
|---|---|
| **QGIS destination** | `projects\Grey_Eye_School\QGIS\` at the School project root, next to `GeoData\`. |
| **QGIS history** | Bundle the one-commit history to `backups\`, verify it, then remove the nested `.git` **with explicit approval**, and commit the files into the School repo. |
| **QGIS identity** | No nested `AGENTS.md` (it would create a fourth instruction layer). Merge old `AGENTS.md` + `README.md` into `QGIS\README.md`. Convert `NEXT_BUILD.md` to `QGIS\NOTES.md`. |
| **Drone structure** | **One subject, two tracks** (Option 1). Track A = systems & simulation; Track B = autonomous acquisition. 10 spreadsheets. |
| **Drone path** | **Simulator-first**, hardware optional. The ESP32 build is an example. TX radio + all-in-one simulator is the preferred setup. |
| **Reference structure** | **Hub + per-subject spokes**, English main, French companion. The old "one reference document" rule is obsolete. |
| **Language** | **English is the main language.** French companion for the **planning/agenda** and **vocabulary-heavy documents** (reference subject maps, glossary, YouTube chapter descriptions). Working documents stay English. |
| **Spreadsheets** | **10 files**, two editions per subject. Flat = long format (one row per content item, no merges). Styled = one row per chapter, merged subject/domain. English main, bilingual headers + `Vocabulaire` sheet. |
| **Governance rule 3** | **One validation at a time**, not one plan/build at a time. Plans may cover multiple increments. |
| **Model note** | Dropped. No longer applicable. |
| **School rules** | **Rewrite** for the massive multitask. Keep privacy, evidence, no local bookkeeping. |
| **Task2** | **Parked** in `governance\TASK2-workspace-upgrade-backlog.md`. Do not build GEWA, `working\` migration, TOP1 rename, queue renaming, memory redesign. |

---

## 5. Revised execution sequence

| # | Increment | Output |
|---|---|---|
| **W1** | **QGIS absorption** | `Grey_Eye_School\QGIS\`, history bundle, School admin docs reset |
| **W2** | **Workspace core docs + governance clarification** | TOP0/TOP1, `GOVERNANCE.md` rule 3, ADR-002, template, queue, Task2 backlog, verify script |
| **W3** | **School rules + documentation architecture** | Rewrite School `AGENTS.md` for the massive multitask; reset false `DONE` statuses |
| **T1R.1** | **Architecture + schema + year plan** | English main + French companion; schema, chapter IDs, mastery evidence, long-concepts register, year plan, IGN module |
| **T1R.2** | **Reference: Math, Informatique, Data** | English main + French companion per subject |
| **T1R.3** | **Reference: Géomatique** | English main + French companion; **QGIS as one standalone chapter** |
| **T1R.4** | **Reference: Drone** | English main + French companion; **simulator-first, two tracks, hardware optional** |
| **T1R.5** | **YouTube guide + channel map** | English main + French vocabulary companion; GeoMindz playlist included |
| **T1R.6** | **Spreadsheets** | 10 files, flat + styled; English main + bilingual `Vocabulaire` |
| **T1R.7** | **Progress tracking** | 5 progress files + index script |
| **T1R.8** | **Full verification + task log** | `verify_task1.py`, working note, task-completed entry |

Each increment stops for validation. Plans may cover several increments; this
handoff is the multi-increment plan the user authorised.

---

## 6. W1 — exact next actions

### 6.1 Bundle the QGIS history

```bash
cd C:\Users\Admin\Documents\Grey_Eye
git -C projects/Grey_Eye_QGIS log --oneline -3
git -C projects/Grey_Eye_QGIS bundle create \
  "backups/Grey_Eye_QGIS-history_2026-10-28.bundle" --all
git bundle verify "backups/Grey_Eye_QGIS-history_2026-10-28.bundle"
```

Rules:

- Append only under `backups\`; never overwrite or delete an existing backup.
- If the name exists, choose a new date-stamped name.
- Do not read or modify existing backups.

### 6.2 Move the files

Target: `projects\Grey_Eye_School\QGIS\`

| Source | Target | Action |
|---|---|---|
| `.git` | — | Remove **after** the bundle verifies, **with explicit user approval** |
| `AGENTS.md` + `README.md` | `QGIS\README.md` | Merge; no `AGENTS.md` |
| `NEXT_BUILD.md` | `QGIS\NOTES.md` | Keep open questions/history only |
| `start\SPEC.md` | `QGIS\start\SPEC.md` | Update §2 path; add migration note; keep design log |
| `start\qgis_to_excel.py` | `QGIS\start\` | Unchanged |
| `start\qgis_to_excel.cpp` | `QGIS\start\` | Unchanged |
| `.gitignore` | `QGIS\.gitignore` | Keep; it already ignores `start/input/` and `start/output/` |

### 6.3 School admin docs reset

- `AGENTS.md`: remove Farm; add `QGIS\` as the only tool folder; amend rule 1;
  fix the broken check-in/State section; state that QGIS is **not** a TOP2
  project.
- `README.md`: accurate state, tree, entry points.
- `NEXT_BUILD.md`: reset T1.1–T1.4 from false `DONE` to `REOPENED` /
  `NOT STARTED`, with a one-line reason.
- `GeoData\Prepa\README.md`: remove stale "originals stay until 0.5"; describe
  the new layout.
- `.gitignore`: add `QGIS/start/input/`, `QGIS/start/output/` if not already
  covered.

### 6.4 Commit

After validation:

```bash
git -C projects/Grey_Eye_School add QGIS
git -C projects/Grey_Eye_School commit -m "Absorb QGIS pipeline into School"
```

No push, no remote.

### 6.5 Evidence to show

```bash
find projects -maxdepth 3 -type d
git -C projects/Grey_Eye_School status --short
git -C projects/Grey_Eye_School log --oneline -3
python -m py_compile "projects/Grey_Eye_School/QGIS/start/qgis_to_excel.py"
python "projects/Grey_Eye_School/QGIS/start/qgis_to_excel.py" --help
test ! -d "projects/Grey_Eye_School/QGIS/.git" && echo "no nested git"
test ! -f "projects/Grey_Eye_School/QGIS/AGENTS.md" && echo "no nested AGENTS"
```

Stop for validation before W2.

---

## 7. W2 — workspace core docs

File-by-file:

| File | Change |
|---|---|
| `C:\Users\Admin\.config\opencode\AGENTS.md` | Remove rule 5 (`Content\`); renumber rule 6 to 5 |
| `Grey_Eye\AGENTS.md` | Two projects (Fly, School); QGIS note; Task2 parked; remove Content; School state |
| `Grey_Eye\GOVERNANCE.md` | Rule 3: **one validation at a time**; rule 7: retire Content; add ADR-002/backlog to document map |
| `Grey_Eye\governance\ADR-001...` | Add **"Amended by ADR-002"** pointer; do not rewrite history |
| `Grey_Eye\governance\ADR-002...` | **New**: topology + governance clarification; proposed until validated |
| `Grey_Eye\docs\project-template.md` | Update School deviation; add "tool folder carries README, never AGENTS.md" |
| `Grey_Eye\NEXT_BUILD.txt` | Close TASK0 0.8; add W1/W2/W3, T1R; park Task2 |
| `Grey_Eye\.gitignore` | Remove `Content/`; keep memory/backups |
| `Grey_Eye\opencode.jsonc` | Remove dead Content permission rules |
| `Grey_Eye\governance\TASK2-workspace-upgrade-backlog.md` | **New**: park GEWA, working migration, TOP1 rename, queue naming, multi-agent security, data separation, GRAI mode |
| `Grey_Eye\scripts\verify_environment.py` | Remove Content check; add Content as forbidden; add QGIS checks; fail on `Grey_Eye_Farm` / `Grey_Eye_QGIS` as projects; no nested `.git` / `AGENTS.md` in `QGIS\` |
| `Grey_Eye\working\README.md` | One-line pointer to the parked Task2 restructuring; no migration |

### ADR-002 outline

```
ADR-002 — Workspace topology after TASK0
Status: Proposed — 2026-10-28
Amends: ADR-001 § TOP1 / § TOP2 / § Security / § Consequences

Decision:
1. TOP2 projects are exactly Grey_Eye_Fly and Grey_Eye_School.
2. Grey_Eye_QGIS is absorbed as Grey_Eye_School\QGIS\.
   Tool folder, not a project: no nested .git, no AGENTS.md.
3. Content\ is retired. TOP0 rule 5 and GOVERNANCE rule 7 amended.
4. School template deviation updated.
5. verify_environment.py checks the new topology.
6. Governance rule 3 clarified: one validation at a time;
   planning may cover multiple increments.
7. Task2 workspace-upgrade items are parked, not built.

Not decided here (parked):
GEWA, working/task-completed unification, TOP1 rename,
per-project next_build_* naming, multi-agent access, memory/data separation,
GRAI mode formalization.
```

### Task2 backlog items

- GEWA = Grey Eye Workspace Agents; `GEWA\Training`; GEWA1–GEWA5.
- Unify `working\` + `task-completed\`: `active\task`, `handoff`, `completed\all\task0\task1`.
- Working backlog (PO-style index).
- Rename TOP1 `Grey_Eye` → `Documents\GRAI`.
- Per-project `next_build_<project>.txt` lowercase.
- Multi-agent access/security into GRAI.
- Data separation: memory, Fly telemetry, simulator data (conflicts with `memory\` denial; needs ADR).
- GRAI mode definition.

**GRAI mode answer (recorded, not built):** GRAI mode is the workspace operator
mode already created by `.opencode\agents\grai.md` (`mode: primary`),
`opencode.jsonc` (`default_agent: grai`, `instructions: GOVERNANCE.md`), and the
automatic TOP0/TOP1 layers. It routes, enforces governance, implements one
increment, proves it, stops for validation, and writes notes only after
validation. It is not a separate UI toggle.

### Evidence

```bash
python scripts/verify_environment.py
grep -R "Grey_Eye_Farm\|Grey_Eye_QGIS\|Content/" --include="*.md" --include="*.txt" --include="*.py" .
git -C projects/Grey_Eye_School status --short
git -C projects/Grey_Eye_Fly status --short
```

Exclude `working\`, `archive\`, and historical notes from the grep.

---

## 8. W3 — School rules + documentation architecture

Rewrite `projects\Grey_Eye_School\AGENTS.md` to explain the **massive
multitask**, not just the initiation skeleton.

Required sections:

1. **What the project is** — one-year self-school, planning + progress.
2. **Workstreams** — reference docs, YouTube guide, spreadsheets, progress,
   QGIS tool, Fly alignment.
3. **Scope** — in/out; no Farm references.
4. **Subjects** — five codes; Drone has two tracks.
5. **Structure** — `GeoData\Prepa\` (study content) + `QGIS\` (tool) + admin files.
6. **Documentation architecture** — hub + spokes; English main; French companion
   for planning/vocabulary.
7. **Language policy** — English source of truth; French learning aid; glossary.
8. **QGIS** — one standalone chapter; `QGIS\` is a tool, not a dependency.
9. **Drone** — simulator-first; hardware optional; ESP32 example; end goal DTM.
10. **Rules** — privacy, evidence, no local bookkeeping; revised rule 1 and rule 4.
11. **Check-in routine** — fix the broken merge; five questions, five cells.
12. **State** — Task1 rework 2026-10-28; false DONE reset.
13. **Verification** — the layer-loading command.

Keep the rule numbering stable where other documents reference it (e.g., rule 8
archive in governance). If a rule is replaced, state what it replaces.

---

## 9. Task1 content architecture

### 9.1 Chapter record

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Stable code, e.g. `GM-GEO-03`, `DR-CON-04` |
| `subject` | yes | One of the five codes |
| `domain` | yes | Thematic grouping |
| `chapter` | yes | Title |
| `contents` | 2–10 | Variable; no filler |
| `external_prereqs` | maybe | Knowledge assumed before the year |
| `internal_prereqs` | yes | Chapter IDs **+ why** |
| `co_reqs` | maybe | Studied in parallel |
| `key_knowledge` | 3–6 | Operational statements, verb-first |
| `mastery_evidence` | ≥1 | Task + pass criteria + type + retry |
| `load` | yes | S/M/L/XL + hours + why |
| `spiral` | yes | Review schedule (D7/D30/D90) |
| `justification` | yes | 3–6 sentences; deeper for Géomatique and Drone |
| `misconceptions` | maybe | Common errors |
| `resources` | yes | Books, official docs, websites |
| `youtube` | yes | Video/playlist IDs |
| `official_code` | maybe | `U06 E01` etc., extracted from `Plan.docx` |

### 9.2 Mastery evidence

Types: explain, compute, implement, measure, build, diagnose, transfer.
Each evidence has pass criteria and a retry rule. "Acquired" requires evidence,
not reading.

### 9.3 Long-to-acquire concepts

Register with: concept, chapters, why long, target level, review schedule,
durability evidence. At minimum:

- SVD / eigendecomposition
- Quaternions / SO(3)
- Variance-covariance propagation
- Bundle adjustment
- Spatial autocorrelation
- Deep-learning segmentation
- Geodesics / differential geometry
- EM waves

### 9.4 Year plan

Default rhythm from `Plan.docx`: 6h30/day, Monday–Saturday = 39h/week.
36 weeks + 4 weeks review/buffer.

- **Mornings:** hard learning, deep focus, new concepts.
- **Afternoons:** drone project (sim/build/fly), QGIS practice, exercises.
- **Exception:** when the drone topic itself is hard learning, it takes a
  morning slot.
- **Drone order:** Liftoff: Micro Drone → manual flight → assisted → autonomous.
- **Géomatique and Drone** get bonus time (weak points), roughly +20% each.
- **IGN module:** Géoportail, MicMac, RGE ALTI / LiDAR HD, QGIS + IGN plugins;
  used in the drone mapping project.

Quarter milestones:

| Quarter | Weeks | Focus | Drone milestone |
|---|---|---|---|
| Q1 | 1–10 | Foundations | Liftoff placement + manual flight |
| Q2 | 11–20 | Measurement | SITL / offboard / companion link |
| Q3 | 21–30 | Acquisition | Autonomous grid → orthophoto + DTM |
| Q4 | 31–36 | Integration | DTM QA, deliverable, Fly milestone |
| Buffer | 37–40 | Review | Portfolio + flight log |

### 9.5 QGIS

- One standalone chapter in Géomatique: `QGIS — from data to map`.
- Contents: interface, vector/raster, symbology, expressions, geoprocessing,
  layouts, plugins, 3D, profiles.
- The `QGIS\` folder is a tool; the QGIS → Excel pipeline is an optional
  Informatique exercise.
- Do **not** attach a QGIS lab to every chapter.

### 9.6 Drone

**Track A — Systems & simulation**
- TX radio, Liftoff: Micro Drone, flight dynamics, regulations, safety.
- Hardware literacy: ESP32-S3 / IMU / ESC / capacitor is an **optional example**.
- Placement check: the student has simulator time; start at the right gate.

**Track B — Autonomous acquisition**
- PX4/ArduPilot SITL → MAVLink/ROS 2 → offboard waypoints → camera trigger →
  photogrammetry (MicMac/WebODM) → orthophoto + DTM → QGIS.
- End goal: autonomous drone takes the photos needed to build a DTM.

### 9.7 YouTube

- English main + French vocabulary companion.
- GeoMindz — **"Introduction to GIS: complete lecture" (86 videos)** for
  Géomatique.
- `videos.csv` (source of truth) + generated `channel-map.md` matrix.
- 1–3 best videos per chapter; verify with `websearch`/`webfetch`; record
  `verified_on` and `status`.

### 9.8 Spreadsheets

- 10 files: `01_math-physique_brut.xlsx` … `10_data-sciences_soigne.xlsx`.
- Flat: long format, one row per content item, no merges, filters.
- Styled: one row per chapter, merged subject/domain, themed.
- Each workbook: `Carte`, `Justifications`, `Ressources`, `Vocabulaire`.
- Generated from `tools\curriculum_data.py`; tests check IDs, counts, merges.

### 9.9 Verification

`tools\verify_task1.py` checks:

- every chapter has its required fields;
- prerequisite IDs exist and the graph is acyclic;
- every chapter appears in English and French spokes;
- every YouTube video maps to a chapter and has `verified_on`;
- spreadsheet sheets, row counts, merge rules;
- no placeholders (`TODO`, `TBD`, `lorem`, empty sections);
- English/French parity.

---

## 10. Source hierarchy

When sources disagree, the higher line wins:

1. `info_task1_comments.txt` — latest user instructions (2026-10-28).
2. `info_task1.txt` — Task1 + workspace ticket.
3. `baseline.md` — retained maps, critique, generator, justification.
4. `Plan.docx` — ING1 course codes, 6 blocks, 9-month drone roadmap.
5. `ESP32 drone.docx` — micro-drone build example.
6. `plan.xlsx` — budget, components, original course map.

`Plan.docx` and `ESP32 drone.docx` are **examples**, not mandatory paths. The
user said so explicitly.

---

## 11. Cautions

- **Do not** read, write, move, or delete anything under `memory\` or existing
  `backups\`. Appending a new backup is allowed; overwriting/deleting is not.
- **Do not** push, publish, release, or add a remote.
- **Do not** recreate `Content\`. It is retired.
- **Do not** treat QGIS as a TOP2 project after W1.
- **Do not** create a nested `.git` or `AGENTS.md` inside `QGIS\`.
- **Do not** mark T1R increments `DONE` without the verification evidence.
- **Do not** use the generic stub `reference-document.md`; replace it.
- **Do not** invent YouTube URLs, course codes, or prerequisites.
- **Do not** make the ESP32 build mandatory. It is an example.
- **Do not** attach QGIS to every geomatics chapter.
- **Do not** write the working note before user validation.

---

## 12. Open questions for the next session

1. **IGN software** — confirm the exact list. Default: Géoportail, MicMac,
   RGE ALTI / LiDAR HD, QGIS + IGN plugins.
2. **French companion scope** — default: year plan, reference subject maps,
   glossary, YouTube chapter descriptions. Spreadsheets get bilingual headers +
   `Vocabulaire`, not a full duplicate.
3. **School rules revision** — confirm the full rewrite of `AGENTS.md` (W3) is
   wanted, not just minimal amendments.
4. **Reference file layout** — default: `reference-document.md` (EN hub),
   `reference-document.fr.md` (FR hub), `reference/en/01..06`,
   `reference/fr/01..06`. Confirm if a different layout is preferred.
5. **Progress tracking** — keep the existing blueprint and build it after the
   chapter list is stable, or rebuild the design too. Default: keep the
   blueprint, build it.

---

## 13. Suggested user phrase for the fresh session

> Read `working\handoff\2026-10-28_1446_task1-rework-handoff.md`, then start W1 — QGIS absorption. Show the evidence and stop for validation.

---

## 14. Related docs

- `Grey_Eye\AGENTS.md`
- `Grey_Eye\GOVERNANCE.md`
- `Grey_Eye\governance\ADR-001-three-level-environment-v2.md`
- `Grey_Eye\docs\project-template.md`
- `Grey_Eye\scripts\verify_environment.py`
- `Grey_Eye\projects\Grey_Eye_School\AGENTS.md`
- `Grey_Eye\projects\Grey_Eye_School\NEXT_BUILD.md`
- `Grey_Eye\projects\Grey_Eye_School\GeoData\info_task1.txt`
- `Grey_Eye\projects\Grey_Eye_School\GeoData\info_task1_comments.txt`
- `Grey_Eye\projects\Grey_Eye_School\GeoData\Prepa\baseline.md`
- `Grey_Eye\projects\Grey_Eye_School\GeoData\Prepa\to_do.txt`
- `Grey_Eye\projects\Grey_Eye_Fly\Plan.docx`
- `Grey_Eye\projects\Grey_Eye_Fly\ESP32 drone.docx`
- `Grey_Eye\projects\Grey_Eye_Fly\plan.xlsx`
