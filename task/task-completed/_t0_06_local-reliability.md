# 1-line: 0.6 Local reliability

# Working Note — 0.6 Local reliability

- **Date:** 2026-10-27
- **Related project:** GRAI / workspace governance
- **Layer:** TOP0 + TOP1
- **Increment:** 0.6
- **Status:** validated

## Previous state

After 0.5, all legacy projects and archived material were moved under `projects\` and `archive\v1-2026-10\`. Increment 0.6 focuses on verifying environment integrity, updating workspace security and permissions, performing secret scans, and setting up automated local backups.

## Decisions

1. **Governance Rule 1 Amendment:** Rule 1 in `GOVERNANCE.md` was amended to explicitly allow appending/adding new files under `backups\` and `memory\` for backup routines and logs, while keeping deletion strictly prohibited and requiring explicit consent for overwrites.
2. **TOP0 Permissions Update:** TOP0 `C:\Users\Admin\.config\opencode\opencode.jsonc` was updated to permit backup routines under `*/backups/*` and grant explicit `external_directory` access for `*Backups/Grey_Eye/*` and `*.config/opencode/*`.
3. **Dual Backup Placement:** Backup created both inside `Grey_Eye\backups\Grey_Eye_2026-10-27.zip` and at `C:\Users\Admin\Backups\Grey_Eye\Grey_Eye_2026-10-27.zip`.
4. **Automated Verification Script:** `scripts\verify_environment.py` created to programmatically check TOP1 root requirements, project administration files, Rule 8 archive constraints, and `.gitignore` coverage.
5. **Secret Scan:** Clean scan confirmed across 387 workspace text files (0 credentials found).

## What changed

- `GOVERNANCE.md`: Rule 1 amended to define append/add access for `backups\` and `memory\`.
- `C:\Users\Admin\.config\opencode\opencode.jsonc`: Backup permissions and `external_directory` access added.
- `.gitignore`: Updated to explicitly ignore `Content/`.
- `scripts\verify_environment.py`: Built and verified.
- `Grey_Eye\backups\Grey_Eye_2026-10-27.zip`: Written and verified (482 files, 15,384,960 bytes, 100% SHA-256 match on restore test).
- `archive\v1-2026-10\Grey_Eye_GQIS_tbd.txt`: Archived as legacy V1 artifact.

## Evidence

```
source   C:\Users\Admin\Documents\Grey_Eye
excluded backups, memory (denied paths) + caches
files    482
bytes    19,650,946
zip ws   C:\Users\Admin\Documents\Grey_Eye\backups\Grey_Eye_2026-10-27.zip  (15,384,960 bytes)
zip ext  C:\Users\Admin\Backups\Grey_Eye\Grey_Eye_2026-10-27.zip  (15,384,960 bytes)
integrity testzip: OK
restore  compared 482/482 files, 0 mismatch, 0 missing
restore  test copy removed: True

Grey Eye environment — C:\Users\Admin\Documents\Grey_Eye
TOP1 root: all required entries present
TOP2 projects: 4/4 projects configured with administration files
Archive (rule 8): no AGENTS.md under archive\
Root .gitignore: memory/, backups/, Content/, secrets.env excluded
RESULT: all checks passed
```

## User validation

2026-10-27 — validated in chat.

## Next increment

**0.2b — TOP0 fallback provider (Google API key).**
