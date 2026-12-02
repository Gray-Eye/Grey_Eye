# 1-line: Rebuilt backlog from 16→42 entries by widening update-backlog.py to search Archives/

**Task:** 0b — Backlog rebuild
**Date:** 2026-07-03
**Context:** user-level

## State Before
- BACKLOG.md had 16 entries (only from Active/task-completed + Active/docs/task-completed)
- update-backlog.py only searched `Active/` via rglob
- ~42 entries existed across the full Grey Eye tree

## Goal
Rebuild backlog to ~100 entries, backup copy

## Changes
- Modified `update-backlog.py` — now searches BOTH `Active/` and `Archives/` for task-completed directories
- `read_backlog_entries()` now uses `GREY_EYE = ROOT.parent / "Archives"` as a second search root
- Deduplication via `seen` set (by filename) handles overlaps between Active and Archives
- Ran script → 42 entries generated (up from 16)
- Created backup: `backups/backlog/BACKLOG_2026-07-03.md`

## Decisions
- **Archives scope:** Searches full `Archives/` tree but still respects `EXCLUDE_PREFIXES = {"ponytails/"}` to skip duplicate ponytail snapshots
- **Dedup strategy:** Filename-based dedup (existing `seen` set) — same file in Active and Archives only counted once

## State After
- BACKLOG.md has 42 entries across 5 projects: workspace (16), job-finder (12), superclean (6), project-0 (5), GE_light (3)
- Backup copy saved to backups/backlog/

## Follow-ups
- [ ] Manual review: some entries from ponytails may add value (3 unique GE_light entries not captured)
- [ ] Reach 100+ entries as more sessions complete
