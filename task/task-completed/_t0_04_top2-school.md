# 1-line: 0.4 TOP2 template + Grey_Eye_School

# Working Note — 0.4 TOP2 template + Grey_Eye_School

- **Date:** 2026-10-26
- **Related project:** Grey_Eye_School / GRAI
- **Layer:** TOP2 + TOP1
- **Increment:** 0.4
- **Status:** validated

## Previous state

After 0.3, TOP0 and TOP1 were built and enforcing, and `projects\` existed but was
empty. The School material sat at the workspace root, in the legacy `School\`
folder.

| Item | State before 0.4 |
|---|---|
| `projects\` | Empty |
| `Grey_Eye\projects\Grey_Eye_School\` | Did not exist |
| TOP2 skeleton specification | Did not exist; only the ADR sketch |
| `docs\project-template.md` | Did not exist |
| `School\` | 3 files: `baseline.md` (413 lines), `to_do.txt`, one screenshot |
| Project map in `Grey_Eye\AGENTS.md` | `Grey_Eye_School — planned — 0.4` |
| Queue | 0.4 `NEXT`, 0.5 after |

The 0.4 handoff, written on 2026-10-26 at 13:07, recorded `School\` as **empty** and
TASK1 as blocked. That was true at 13:07 and false twenty minutes later: the owner
had dropped the source material in at 07:17-08:17 the same morning. The handoff is
therefore wrong on that point, and this note supersedes it.

## Context

0.4 had to define what a project *is* before creating one, because the skeleton
becomes the template for `Fly`, `Farm` and `QGIS` in 0.5. Creating School first and
generalising later would have made School the accidental standard.

Three decisions were taken before any file was written.

### 1. Breadth of `Grey_Eye_School`

Answer: **wider project** — `GeoData\Prepa` plus room for notes and planning, with
progress tracking designed but deferred, and a blueprint rather than a build.

### 2. Source material and the legacy `School\` folder

Answer: **copy now, clean in 0.5.** TASK1 is unblocked immediately, the originals
stay untouched until the migration increment, and the duplicate lives only for the
duration of 0.4-0.5.

### 3. Skeleton fit

Answer: **tailored for School**, then superseded by the owner's ticket.

The first version gave School the full ADR skeleton minus `data\` and `output\`,
plus `notes\`, `planning\`, `src\`, `tests\` and `docs\`.

### 4. The owner's ticket

After the first version was built and presented, the owner added a `user_ticket`
inside the project:

> 1) revise the AGENTS.md file
>
> Grey Eye school is a self preparation, a 1 year "self school".
> It's designed to enter GeoData school. Forget about BP REA which is related to
> grey_eye farm.
>
> The purpose here is to plan the school year content and track progress.
>
> 2) GeoData/Prepa is the only content for Grey_Eye_School

That ticket invalidated three things in the first version: the framing ("ING1 year
of the cycle" instead of the year *before* it), the scope table (which named farm
paperwork), and the whole folder structure (which had five content folders).

It is applied in full, and the first version was not defended.

## Decisions

| Decision | Reason |
|---|---|
| The template is written once, at `docs\project-template.md`, before the first project exists | 0.5 creates three more projects; a template derived from a single example would inherit that example's accidents |
| The template does not restate the ADR skeleton | Two copies of a skeleton drift; the template holds the file contract, the ADR holds the architecture |
| One deviation register, in the template | A deviation is allowed; an undocumented one is not |
| `AGENTS.md` holds identity and rules, `README.md` holds the tree | One meaning per file; the tree is written once, in the hub, and `AGENTS.md` points at it |
| Project adds identity, not configuration | School needs no `opencode.jsonc`: `grai` and `GOVERNANCE.md` come from TOP1, proved by `opencode debug config` run inside the project |
| Source material is **copied**, not moved | No destructive action before 0.5, which owns the migration and the archive |
| Deliverables and sources share one folder | The owner's instruction: `GeoData\Prepa` is the only content |
| All five default content folders removed after the ticket | Keeping `src\` "just for the generator" would have re-created the double meaning the ticket removed |
| Progress tracking stays queued at T1.4 | The owner's earlier instruction: tracking comes after TASK0 0.8. It is now a stated purpose, so the blueprint is written rather than the feature |
| The ticket is archived, not deleted | It is the written record that justifies the deviation |

## What changed

### Created at TOP1

| File | Lines | Chars |
|---|---:|---:|
| `docs\project-template.md` | 91 | 4,637 |

Content: the default skeleton, a file contract for each part, six rules for every
project, the deviation register, how to instantiate a project, how to verify it,
and the rule for growth.

### Created at TOP2 — `projects\Grey_Eye_School\`

| File | Lines | Chars |
|---|---:|---:|
| `AGENTS.md` | 120 | 5,041 |
| `README.md` | 71 | 2,631 |
| `NEXT_BUILD.md` | 44 | 1,819 |
| `.gitignore` | 19 | 328 |
| `GeoData\Prepa\README.md` | 54 | 2,257 |
| `GeoData\Prepa\progress-tracking-blueprint.md` | 80 | 3,160 |

Copied into `GeoData\Prepa\`, byte-identical:

| File | Lines | Chars |
|---|---:|---:|
| `baseline.md` | 413 | 73,817 |
| `to_do.txt` | 10 | 523 |
| `Capture d'écran 2026-10-26 071644.png` | — | 88,887 bytes |

### Created, then removed

The first version of the project had `docs\`, `notes\`, `planning\`, `src\` and
`tests\`, each with a `.gitkeep`, and a blueprint at `docs\`. The ticket removed all
five. The blueprint was moved into `GeoData\Prepa\` rather than dropped.

### Modified

| File | Change |
|---|---|
| `Grey_Eye\AGENTS.md` | Project map: School `planned — 0.4` → `active — 0.4 done, TASK1 next` |
| `Grey_Eye\GOVERNANCE.md` | Document map: one line pointing to `docs\project-template.md` |
| `Grey_Eye\NEXT_BUILD.txt` | 0.4 `DONE 2026-10-26`, 0.5 `NEXT`; TASK1 redefined as the one-year self-school |
| `docs\project-template.md` | Deviation register rewritten after the ticket |

Not changed: `Content\`, `memory\`, `backups\`, `archive\`, TOP0 configuration, the
legacy `School\`, `Farm\`, `Fly\`, `Default Project\`, `PREVIOUS\`. No Git.

## Evidence

### Copies are identical, originals untouched

```
a82eff7009dd...a35c  School/baseline.md
a82eff7009dd...a35c  projects/Grey_Eye_School/GeoData/Prepa/baseline.md
9f109de85ed3...4cf7  School/to_do.txt
9f109de85ed3...4cf7  projects/Grey_Eye_School/GeoData/Prepa/to_do.txt
9fcb4267363c...f0a6  School/Capture d'écran 2026-10-26 071644.png
9fcb4267363c...f0a6  projects/Grey_Eye_School/GeoData/Prepa/Capture d'écran 2026-10-26 071644.png
```

`ls -la School` after the copy listed the same three files, same sizes, same
timestamps.

### Configuration inside the project

```
$ cd projects\Grey_Eye_School && opencode debug config
document   C:\Users\Admin\.config\opencode\opencode.jsonc     model = opencode/deepseek-v4.1-flash-free
document   C:\Users\Admin\Documents\Grey_Eye\opencode.jsonc    default_agent = grai
                                                               instructions = ['GOVERNANCE.md']
```

Only two documents: global, then workspace. School deliberately owns no
configuration — it contributes identity, not settings.

### Three layers loaded, first version

```
$ opencode run "No tools. ... 1) your agent name and which level ... 4) the subject codes"
> grai · deepseek-v4.1-flash-free
1) GRAI — this session is at TOP2, inside Grey_Eye_School (TOP0 machine → TOP1 GRAI → TOP2 project).
2) From TOP1 governance: evidence before claims ...
3) Rule 1 here: GeoData\Prepa is the work area ...
4) Codes: math-physique, geomatique, informatique, drone, data-sciences.
```

### Three layers loaded, after the ticket

```
$ opencode run "No tools. ... 1) what is this project 2) its two purposes
  3) which folder is its only content 4) which ADR folders it does not use
  5) where does an increment note get written"
1. Grey_Eye_School is Gui Rho's one-year self-school, designed and followed alone
   to enter the Géomatique engineering cycle at Géodata Paris / ENSG (ING1).
2. Two purposes: (a) plan the year's content ... (b) track progress through it.
3. Only content folder: GeoData\Prepa ...
4. ADR skeleton not used: all five of them — no docs\, src\, tests\, data\, output\.
5. Increment note: at TOP1, in Grey_Eye\working\ — never inside the project.
```

Both runs answer from files that did not exist an hour earlier. The second proves
the revision took effect, not just the file write.

### Final tree

```
Grey_Eye_School\
|-- GeoData\Prepa\   baseline.md · to_do.txt · Capture d'écran ....png
|                    progress-tracking-blueprint.md · README.md
|-- .gitignore
|-- AGENTS.md
|-- NEXT_BUILD.md
`-- README.md
```

## User validation

2026-10-26 — validated, after the ticket revision:

> I validate. Archive the user_ticket in /working/user_ticket

The ticket was moved to `Grey_Eye\working\user_ticket` (8 lines, 327 chars) and the
project root reduced to its four administration files.

Earlier the same day the owner answered the three 0.4 questions: wider project,
copy now / clean in 0.5, tailored skeleton — the third later superseded by the
ticket.

## New state

The first TOP2 project exists, loads as the third instruction layer, and holds the
complete TASK1 source material. `projects\Grey_Eye_School\GeoData\Prepa` is ready to
be worked in.

How to verify:

```bash
cd C:\Users\Admin\Documents\Grey_Eye\projects\Grey_Eye_School
opencode run "No tools. Name your project, state its purpose, and quote the rule about GeoData\Prepa."
```

Expected: one-year self-school preparing entry into Géodata; planning and progress
tracking; rule 1 about `GeoData\Prepa`.

TASK1 is unblocked but not started. It needs one answer before generating
anything: ten `.xlsx` files, or one workbook with ten sheets.

## Next increment

**0.5 — Migration and cleanup.** Move `Farm`, `Fly`, `Default Project` (→
`Grey_Eye_QGIS`) into `projects\Grey_Eye_<Name>\` using the template just defined;
archive the legacy `School\` folder now that its contents are copied; sort
`PREVIOUS\`; handle `Setup_Instructions_OpenCode.docx` and the `~$` lock file;
retire the V1 `~/.opencode/` path.

Two things it must decide with the owner first: whether `Default Project` really is
QGIS, and whether the legacy folders are moved or archived-and-copied.

## Follow-ups

- **TASK1 open question:** ten files or one workbook with ten sheets. `baseline.md`
  part 3 generates one file with ten sheets; `to_do.txt` says ten spreadsheets.
- **Generator home:** with no `src\`, the Python generator will live inside
  `GeoData\Prepa\` at T1.3. Stated to the owner, not objected to.
- **Progress tracking:** now a stated purpose, still scheduled after TASK0 0.8 per
  the owner's earlier instruction. Blueprint in `GeoData\Prepa\`.
- **`working\user_ticket`:** kept as the record justifying the deviation. If a
  second ticket arrives, a dated name (`YYYY-MM-DD_user_ticket`) would avoid a
  collision; not renamed without being asked.
- **Legacy `School\`:** still at the workspace root with its three files. 0.5
  archives it.
- **`~$tup_Instructions_OpenCode.docx`:** Word lock file, removal is 0.5.
- **0.6 skeleton validator:** `docs\project-template.md` promises a script that
  checks a project's skeleton. It does not exist yet.

## Related docs

- `docs\project-template.md` — the TOP2 contract defined here
- `working\user_ticket` — the owner's revision, applied
- `working\handoff\2026-10-26_1307_task0-0.4-handoff.md` — the brief, wrong on one point
- `working\2026-10-26_0.3_top1-grai.md` — previous validated state
- `governance\ADR-001-three-level-environment-v2.md` — the architecture
- `projects\Grey_Eye_School\AGENTS.md`, `README.md`, `NEXT_BUILD.md` — produced here
