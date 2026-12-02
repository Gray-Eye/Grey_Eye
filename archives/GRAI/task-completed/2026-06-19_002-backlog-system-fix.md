# 1-line: Fixed backlog system — rewrote discovery (rglob), new 5-column format (What & Why | Project | Tag | Stats | Key Decision), 33 entries now captured (was 16)

## Task
Backlog system was missing 63.6% of entries. Root cause: `read_backlog_entries()` used flat `ROOT.iterdir()` loop (one level deep), missing:
- Root-level `Active/task-completed/` (2 entries, labeled "workspace" now)
- `job-finder/docs/task-completed/` (12 entries)  
- `GE_light/docs/task-completed/` (3 entries)
- `ponytails/` snapshots excluded to avoid duplication with originals

## Changes

### `scripts/update-backlog.py` — full rewrite
- **Discovery**: `ROOT.iterdir()` → `ROOT.rglob("task-completed")` — finds all depths
- **Exclusion**: `EXCLUDE_PREFIXES = {"ponytails/"}` — skips snapshot copies
- **Labeling**: root-level → "workspace", `docs/` → "workspace", else first path component
- **Dedup**: filename-based dedup prevents double-counting across nested dirs

### New columns (was 7, now 5)
| Old | New | Reason |
|-----|-----|--------|
| Actor + User Story + Summary | **What & Why** (~25 words) | Merged into 1 verbose column telling the full story |
| Actor column | **Project** (1 word) | Dropped separate column, merged into entry |
| — | **Tag** (1 word) | feat/refactor/fix/docs/chore/infra/compaction/audit — inferred from content |
| — | **Stats** (2-5 words) | Key metrics extracted: fractions, LOC, nodes/edges, percentages, file counts |
| Decisions column | **Key Decision** (2-5 words) | Single most important decision, prefers **bold** text > contrast patterns > first bullet |

### Extraction improvements
- `extract_what_why()` — compaction reports pull from Session Summary section
- `infer_tag()` — ordered keyword matching, compaction detected from title
- `extract_stats()` — prioritizes what_why text over full file body (avoids false positives)
- `extract_key_decision()` — 3 priority levels: bold text > X-over-Y contrast > fallback

### Backlog output
- 33 entries found (was 16)
- 6 projects: workspace=7, job-finder=12, project-0=5, superclean=6, GE_light=3
- Run `python scripts/update-backlog.py` to regenerate

### Fixes applied
- `ponytails/job-finder/ponytail/find_offer.py` — fixed BOARD_REGISTRY isolation in inline check
- `ponytails/job-finder/ponytail/processing.py` — fixed :memory: → temp file for inline check
- `ponytails/job-finder/ponytail/classify_score.py` — same :memory: → temp file fix

### Governance
- `governance/ponytail/strategy.md` — updated with Quick Status table, pipeline position (Phase 4), effort actuals
- `ponytails/job-finder/validation/reports/2026-06-19_001-validation-report.md` — created

## Verification
- `python scripts/update-backlog.py` → "Written 33 entries"
- All 15 ponytail modules load, all inline checks pass (config, db, boards, docgen, monitor_viz, processing, classify_score, find_offer)
- No duplicate entries, no ponytail snapshot contamination

## Decisions
- Format changed from 7 columns (Actor, User Story, Summary, Decisions, Deliverables) to 5 columns (What & Why, Project, Tag, Stats, Key Decision)
- Ponytail snapshot task logs excluded — originals exist under project dirs
- Stats extraction prioritizes what_why text to avoid false positives from deep file body

## Next
- [ ] Run ponytail equivalence tests (Phase 4)
- [ ] Integration decision per module (Phase 5)
- [ ] Schedule backlog regeneration via Windows Task Scheduler
- [ ] Proceed to fallback access solution