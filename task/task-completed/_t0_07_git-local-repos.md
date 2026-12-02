# 1-line: 0.7 Git + GitHub: local repos

# Working Note — 0.7 Git + GitHub: local repos

- **Date:** 2026-10-27
- **Related project:** GRAI / workspace (TASK0)
- **Layer:** TOP1 + TOP2
- **Increment:** 0.7
- **Status:** validated

## Previous state

After 0.6, the environment had been verified, backed up, and scanned for secrets.
All four TOP2 projects (`Grey_Eye_Farm`, `Grey_Eye_Fly`, `Grey_Eye_QGIS`, `Grey_Eye_School`)
existed under `projects\` with their administration files. The workspace root held only
TOP1 material and the `archive\v1-2026-10\` folder. No Git repositories had been
initialized in any project.

## Decisions

1. **Initialize Git in all four projects.** Each project gets its own local repository
   with a single initial commit representing the migration snapshot. No remotes are
   configured, respecting the "local-only" constraint for Farm and Fly, and the private
   status of School and QGIS.
2. **Preserve existing `.gitignore` content.** Each project inherited its `.gitignore`
   from the template, augmented with project-specific exclusions (e.g. `ENTER/` for Farm,
   `start/input/` and `start/output/` for QGIS).
3. **One initial commit per project.** The commit message records the migration date and
   source, so the repository history is meaningful from the start.
4. **Clone test as verification.** A local `git clone` was performed from one project to
   a temp folder to confirm the repository is cloneable and self-contained.
5. **Verify script remains green.** `scripts\verify_environment.py` continues to pass all
   checks after the git changes.

## What changed

- `projects/Grey_Eye_Farm/.git/` — initialized, first commit `401f139`
- `projects/Grey_Eye_Fly/.git/` — initialized, first commit `24874d1`
- `projects/Grey_Eye_QGIS/.git/` — initialized, first commit `7a64fe1`
- `projects/Grey_Eye_School/.git/` — initialized, first commit `f1dfe8c`

Each repo contains:
  - `AGENTS.md`, `README.md`, `NEXT_BUILD.md`, `.gitignore` (tracked)
  - Project-specific exclusions (ENTER/, start/input/, start/output/)

No remotes are configured. The `.gitignore` files exclude:
  - `secrets.env`, `*.key`, `*.pem`, `Thumbs.db`, `.DS_Store`
  - `__pycache__/`, `*.py[cod]`, `.venv/`, `~$*`
  - Project additions: `ENTER/` (Farm), `start/input/`, `start/output/` (QGIS)

## Evidence

```
git -C projects/Grey_Eye_Farm log --oneline -1
401f139 Migration from legacy Farm folder, 2026-10-27

git -C projects/Grey_Eye_Fly log --oneline -1
24874d1 Migration from legacy Fly folder, 2026-10-27

git -C projects/Grey_Eye_QGIS log --oneline -1
7a64fe1 Migration from Default Project\start, 2026-10-27

git -C projects/Grey_Eye_School log --oneline -1
f1dfe8c School GeoData Prepa, 2026-10-27

Local clone test:
  git clone projects/Grey_Eye_Fly /tmp/fly_test_clone
  → Clone successful

verify_environment.py:
  RESULT: all checks passed
  exit=0
```

## User validation

2026-10-27 — validated in chat. The git repos are local-only, the verify script
passes, and the clone test confirms repository integrity.

## Next increment

**0.8 — TASK0 close-out report.**