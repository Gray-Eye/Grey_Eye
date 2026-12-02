# Compaction Report — 2026-06-18

## Session Summary

Two tasks completed in this session:

### Task 1: OpenCode Stable Backup
**Goal:** Create offline-capable snapshot of OpenCode v1.17.7 + ECC v2.0.0
**Result:** `Documents/Software/Opencode_Backup/` created with:
- `opencode-v1.17.7-ecc-v2.0.0.tar.gz` (67 MB, 4327 entries, full binary + node_modules + configs)
- `opencode-stable.sha256` — checksum
- `RESTORE.md`, `restore.sh`, `restore.bat` — restore guide + scripts
- Plan at `~/implementation-structure`
- Log at `Active/task-completed/2026-06-18_001-opencode-stable-backup.md`

### Task 2: AGENTS.md Audit & Update
**Goal:** Confirm Layer 0 is loaded, update project maps
**Result:**
- ✅ `~/.opencode/AGENTS.md` (Layer 0) IS correctly loaded via `opencode.json` instructions
- ⚠️ 7 broken references in `opencode.json` instructions (not touched per user request)
- ✅ `~/.opencode/AGENTS.md` — added `job-finder` to project map
- ✅ `Active/AGENTS.md` — added `job-finder` to project map
- ❌ Not using "better approach" — skills still load as instructions every session

## Key Decisions

1. Archive includes `node_modules` for true offline restore
2. `.tar.gz` format over `.zip` (GNU tar available in Git Bash)
3. `opencode.json` not modified per user instruction (7 broken references remain)
4. `job-finder` added to both Layer 0 and Layer 1 project maps

## Context for Next Session

- **Active/Next_build.txt**: OpenCode portability marked [x]. Next tasks: GE_light (STT/Handy), superclean (cleaning pipeline)
- **Backup exists at**: `Documents/Software/Opencode_Backup/`
- **Config audit needed**: 7 broken references in `opencode.json` instructions — remove them and move skills to `skills.paths` for on-demand loading (est. saves ~15K tokens/load)

## Partial State

```
~/.opencode/AGENTS.md              # Updated with job-finder
Active/AGENTS.md                    # Updated with job-finder
Active/Next_build.txt               # Portability task marked done
Documents/Software/Opencode_Backup/ # Stable snapshot created
```
