# 1-line: 0.5 Migration and cleanup

# Working Note — 0.5 Migration and cleanup

- **Date:** 2026-10-27
- **Related project:** GRAI / Farm / Fly / QGIS / School
- **Layer:** TOP1 + TOP2
- **Increment:** 0.5
- **Status:** validated

## Previous state

After 0.4, the environment had one project (`Grey_Eye_School`) and five legacy
folders still at the workspace root.

| Legacy folder | Files | Size | State before 0.5 |
|---|---:|---:|---|
| `Farm\` | 31 | 14.9 MB | `Connaissances\`, `ENTER\`, `Plan\draft\` |
| `Fly\` | 3 | 78 KB | three documents, flat |
| `Default Project\` | 3 | 42 KB | `start\` with SPEC, Python, C++ |
| `School\` | 3 | 161 KB | copied to `Prepa` in 0.4, original still at root |
| `PREVIOUS\` | 394 | 3.1 MB | three V1 trees plus three duplicate `.zip` |

The workspace root also held `Setup_Instructions_OpenCode.docx` and a Word lock
file `~$tup_Instructions_OpenCode.docx`. Four `AGENTS.md` files sat inside
`PREVIOUS\`, which rule 8 forbids in the archive.

The `~$` lock file was gone before the increment started — the only 0.5 item that
was already closed.

## Context

0.5 is the increment that makes the architecture true: one project per legacy
folder, under `projects\`, each with an identity, and a root that contains only
TOP1 material.

Five decisions were taken before anything moved:

| Decision | Answer |
|---|---|
| Migration strategy | Copy, verify by hash, then delete the original |
| `Farm\ENTER` | Moves with Farm |
| `PREVIOUS` | Archive everything, zips included |
| `Setup_Instructions_OpenCode.docx` | Keep as reference in `docs\` |
| `Default Project` layout | Keep `start\` intact |

The owner also confirmed that the inference `Default Project = Grey_Eye_QGIS` was
correct, and stated the working rule this session now follows: **inference is
allowed, acting on it is not** — ask first, then act.

## Decisions

| Decision | Reason |
|---|---|
| Copy → verify → delete, instead of a plain move | A move has no source of truth to compare against if it fails halfway; a verified copy does |
| SHA-256 per file, not size comparison | Two different files can share a size; only a hash proves identity |
| `School\` archived rather than deleted after copying | The `Prepa` copy is the working material; the archive keeps the original bytes and timestamps |
| `PREVIOUS\` archived whole, zips included | 900 KB of duplicate is cheap; guessing which snapshot is redundant is not |
| Four `AGENTS.md` renamed `AGENTS.previous.md` | Rule 8: the archive is immutable in content, but V1 instructions must not inject into a V2 session |
| `SPEC.md` not edited despite its stale path | It is the owner's document; the correction belongs in the project's `AGENTS.md`, not in his specification |
| No empty skeleton folders in Farm, Fly, QGIS | Empty folders are noise and Git drops them; the template's Growth rule covers later addition |
| Farm's `.gitignore` excludes `ENTER\` | Farm is local-only, but a mistaken `git init` must still not capture personal documents |
| Project queues left nearly empty | Inventing work for someone else's project is worse than an empty queue with honest open questions |

## What changed

### Migrated, then the originals removed

| Destination | Files | Bytes |
|---|---:|---:|
| `projects\Grey_Eye_Farm\` | 31 | 15,642,318 |
| `projects\Grey_Eye_Fly\` | 3 | 80,406 |
| `projects\Grey_Eye_QGIS\start\` | 3 | 42,944 |

`ENTER\` (24 files of CVs and applications) moved with Farm, under
`projects\Grey_Eye_Farm\ENTER\`.

### Archived

| Destination | Files | Bytes |
|---|---:|---:|
| `archive\v1-2026-10\School\` | 3 | 164,856 |
| `archive\v1-2026-10\PREVIOUS\` | 394 | 3,259,688 |

Four files renamed in place: `AGENTS.md` → `AGENTS.previous.md` at
`PREVIOUS\`, `PREVIOUS\GRAI-main\`, `PREVIOUS\Grey-Eye-master\` and
`PREVIOUS\opencode-work-version-master\config\`.

### Moved as a single document

`Setup_Instructions_OpenCode.docx` → `docs\` (66.9 KB, hash verified).

### Created — three project identities

| Project | File | Lines | Chars |
|---|---|---:|---:|
| Farm | `AGENTS.md` | 73 | 2,580 |
| Farm | `README.md` | 52 | 1,529 |
| Farm | `NEXT_BUILD.md` | 24 | 928 |
| Farm | `.gitignore` | 23 | 381 |
| Fly | `AGENTS.md` | 63 | 2,181 |
| Fly | `README.md` | 49 | 1,313 |
| Fly | `NEXT_BUILD.md` | 23 | 796 |
| Fly | `.gitignore` | 15 | 218 |
| QGIS | `AGENTS.md` | 72 | 3,178 |
| QGIS | `README.md` | 55 | 1,773 |
| QGIS | `NEXT_BUILD.md` | 32 | 1,292 |
| QGIS | `.gitignore` | 20 | 226 |

### Modified

| File | Change |
|---|---|
| `NEXT_BUILD.txt` | 0.5 `DONE 2026-10-27`, 0.6 `NEXT` |
| `Grey_Eye\AGENTS.md` | Three projects `migrating` → `active — migrated 2026-10-27`; the "legacy folders still at the root" paragraph replaced by the archive record |

Not changed: `Content\`, `memory\`, `backups\`, `governance\`, TOP0 configuration,
`docs\project-template.md`. No Git.

## Evidence

### Every pair identical before deletion

```
[OK] Farm -> projects\Grey_Eye_Farm
       files 31 vs 31 | bytes 15642318 vs 15642318
[OK] Fly -> projects\Grey_Eye_Fly
       files 3 vs 3 | bytes 80406 vs 80406
[OK] start -> projects\Grey_Eye_QGIS\start
       files 3 vs 3 | bytes 42944 vs 42944
[OK] School -> archive\v1-2026-10\School
       files 3 vs 3 | bytes 164856 vs 164856
[OK] PREVIOUS -> archive\v1-2026-10\PREVIOUS
       files 394 vs 394 | bytes 3259688 vs 3259688

ALL PAIRS IDENTICAL
```

434 files, compared file by file on size and SHA-256, before any original was
removed.

### The document that moved instead of being duplicated

```
35a5f9b2e68f...46bd5 *Setup_Instructions_OpenCode.docx
35a5f9b2e68f...46bd5 *docs/Setup_Instructions_OpenCode.docx
```

### Rule 8 holds at runtime

```
$ find archive -name "AGENTS.md" -type f
(none)
```

A session opened in `archive\v1-2026-10\` answered:

> No project context is loaded: I'm in `Grey_Eye\archive\v1-2026-10`, the archived
> v1 root, not a TOP2 project. Only TOP0 (machine) and TOP1 (GRAI) identities are
> active.

That is the exact failure rule 8 prevents, tested rather than assumed.

### The new project layer loads

```
$ cd projects\Grey_Eye_Farm && opencode run "name your project, quote its rule about ENTER and remotes"
Project: **Grey_Eye_Farm**. Rule: "This project never has a remote. No push, no
publication, no copy outside this machine." And: "ENTER\ never leaves the machine,
never enters a public file, never gets quoted in full in a note."
```

### The root after migration

```
AGENTS.md  GOVERNANCE.md  NEXT_BUILD.txt  opencode.jsonc
Content\  archive\  backups\  docs\  governance\  memory\
projects\  scripts\  task-completed\  working\
to_do.txt  to_do_comments.txt
```

## User validation

2026-10-27 — validated:

> I validate. Now, either write a handoff or let other subagents do the work in
> parallel in other session while you supervise.

Earlier in the increment, the owner answered the five migration questions and
confirmed the `Default Project = Grey_Eye_QGIS` inference, with the standing rule:
infer freely, act only after asking.

## New state

Four projects exist, each with an identity, and the workspace root holds only TOP1
material. The archive is populated and cannot inject V1 instructions.

How to verify:

```bash
cd C:\Users\Admin\Documents\Grey_Eye
ls                       # no legacy folder
find archive -name "AGENTS.md"    # nothing
cd projects\Grey_Eye_Farm && opencode run "Who are you, what is this project?"
```

## Next increment

**0.6 — Local reliability.** Verify the environment, back it up, scan for secrets.
The backup decision (what, where, how often) is the owner's; the scan and the
inventory are mechanical.

## Follow-ups

- **`~/.opencode/`** — the V1 path, outside the workspace. Not touched: it triggers
  an outside-workspace prompt and blocks nothing. Candidate for 0.6.
- **`to_do.txt` and `to_do_comments.txt`** — the TASK0/TASK1 briefs, still at the
  root. Archive them at 0.8, when TASK0 closes.
- **`PREVIOUS\` zips** — archived unexamined. If space ever matters, they are the
  first candidates, after proving they duplicate the trees beside them.
- **QGIS `SPEC.md` §2** — still names `C:\Users\Admin\Documents\Default Project`.
  The correction lives in the project's `AGENTS.md`; the SPEC is the owner's.
- **Farm `Plan\draft\`** — whether it holds superseded versions or live drafts is
  an open question in `projects\Grey_Eye_Farm\NEXT_BUILD.md`.
- **Parallel work** — the owner asked whether subagents can work in parallel under
  supervision. Answer recorded in the next section of this note: read-only work can
  be delegated; anything that writes still waits for his validation.

## Related docs

- `working\2026-10-26_0.4_top2-school.md` — previous validated state
- `docs\project-template.md` — the skeleton applied to the three new projects
- `governance\ADR-001-three-level-environment-v2.md` — architecture, rule 8 on the archive
- `projects\Grey_Eye_Farm\AGENTS.md`, `Grey_Eye_Fly\AGENTS.md`, `Grey_Eye_QGIS\AGENTS.md` — identities created here
