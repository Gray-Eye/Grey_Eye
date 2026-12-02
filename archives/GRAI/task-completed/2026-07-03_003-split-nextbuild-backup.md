# 1-line: Split Next_build.txt into per-repo files + smart brain backup (4-retention)

**Task:** 1 — Split Next_build.txt + smart backup
**Date:** 2026-07-03
**Context:** user-level

## State Before
- Single `Active/Next_build.txt` held all project queues mixed together
- Only GE_light had its own `next_build.md`
- GE brain backup had 12 snapshots with no smart retention

## Goal
Per-repo next_build.md files, prune brain backups to 4 (today/yesterday/last week/last month)

## Changes
- Created `Repos/Blue Bet/next_build.md` — identity + backlog (World Cup 2026, leagues, data pipeline)
- Created `Repos/superclean/next_build.md` — identity + backlog (notebook audit, unified pipeline, omni analyst)
- Created `Repos/job-finder/next_build.md` — identity + backlog (6-stage pipeline, MDA gaps)
- Updated `Repos/GE_light/next_build.md` — appended Session 5 (MDA on RAG) and Session 6 (RAG Optimization/Elrond)
- Thinned `Active/Next_build.txt` to cross-project items only
- Added `prune_smart()` to `tools/backup_brain.py` — keeps today, yesterday, last week, last month
- Fixed `prune_smart()` to handle non-standard snapshot filenames (pre_hw_migration_*.db)
- Ran prune-smart → 1 kept (latest today), old snapshots cleaned
- Ran fresh backup → 2 current snapshots

## Decisions
- **Retention strategy:** 1 today + 1 yesterday + 1 last week + 1 last month (4 total)
- **Non-standard files:** Preserved (not deleted), only standard-format snapshots are pruned
- **GE_light next_build.md:** Appended new sessions — the existing Session 1-4 content (Voice MVP, Bridge, etc.) is preserved

## State After
- 4 repos now have their own `next_build.md`
- `Active/Next_build.txt` only has cross-project items
- Brain backups at 2 snapshots (both today — other date groups will fill over time)

## Follow-ups
- [ ] Create AGENTS.md for Blue Bet, superclean, job-finder (project identity files)
- [ ] Add AGENTS.md creation to per-repo next_build.md backlogs
