# 1-line: 0.8 TASK0 close-out report

# Working Note — 0.8 TASK0 close-out report

- **Date:** 2026-10-27
- **Related project:** GRAI / workspace (TASK0)
- **Layer:** TOP1 + TOP2
- **Increment:** 0.8
- **Status:** validated

## Summary

TASK0 — Prepare the OpenCode environment — is closed. All increments have been implemented, evidenced, and validated.

| Increment | Name | Date | Status |
|---|---|---|---|
| 0.1 | Architecture + working blueprint | 2026-10-26 | DONE |
| 0.2 | TOP0 identity, config, permissions, secrets policy | 2026-10-26 | DONE |
| 0.3 | TOP1 identity, governance, queue, folder skeleton | 2026-10-26 | DONE |
| 0.4 | TOP2 template + Grey_Eye_School skeleton | 2026-10-26 | DONE |
| 0.5 | Migration and cleanup: Farm, Fly, QGIS, School, PREVIOUS, archive | 2026-10-27 | DONE |
| 0.6 | Local reliability: verify, backup, secret scan | 2026-10-27 | DONE |
| 0.2b | TOP0 fallback provider (Google API key) | — | SKIPPED (OpenRouter used instead) |
| 0.7 | Git + GitHub: local repos, gh auth, repo audit, clone test | 2026-10-27 | DONE |

## Agent model change

**Model switched during TASK0:** `deepseek-v4.1-flash-free` → `nemotron-3.5-super-vl`.

This change applies to every `task-completed` entry from this point forward. It will be developed in full as part of **TASK 2** — the workspace improvement and flow-optimization project (see pre-plan below).

## Final state

- **Topology:** 3 levels active — TOP0 (`C:\Users\Admin\.config\opencode\`), TOP1 (`Grey_Eye\`), TOP2 (`Grey_Eye\projects\Grey_Eye_<Name>\`).
- **Projects:** Farm (local-only), Fly (private until released), QGIS (private), School (private, `GeoData\Prepa` only content folder).
- **Archive:** `archive\v1-2026-10\` holds `School\`, `PREVIOUS\`, `Grey_Eye_GQIS_tbd.txt`; all V1 `AGENTS.md` renamed `AGENTS.previous.md` (Rule 8 enforced).
- **Backups:** dual copy — `Grey_Eye\backups\Grey_Eye_2026-10-27.zip` + `C:\Users\Admin\Backups\Grey_Eye\Grey_Eye_2026-10-27.zip`, restore-tested 482/482 files.
- **Verification:** `scripts\verify_environment.py` — all checks pass.
- **Git:** 4 local repos initialized, one commit each, no remotes, clone test passed.
- **Secret scan:** 387 text files scanned — 0 real credentials.
- **Governance:** Rule 1 amended (append/write allowed under `backups\`/`memory\`, deletion forbidden, overwrite requires consent); TOP0 `opencode.jsonc` updated accordingly.

## Working notes

All 8 increments have working notes in `working\`: `0.1` through `0.8`.

## Task-completed entries

Entries exist for all completed increments; each carries the model-change annotation (`deepseek-v4.1-flash-free` → `nemotron-3.5-super-vl`) as required going forward.

## Pre-plan: Task 2 (workspace improvement & general flow)

**Purpose:** Improve the OpenCode workspace and general agent flow, developed explicitly to address the agent-model transition and operational refinements discovered during TASK0.

**Anticipated scope:**
1. **Agent-model transition analysis** — document the impact of switching from `deepseek-v4.1-flash-free` to `nemotron-3.5-super-vl` across all tasks, notes, and tooling; update `task-completed` entries to carry the model annotation.
2. **Working-flow hardening** — enforce note-writing-after-validation as a hard gate; automate 0.6-style checks where possible.
3. **Rule 1 operationalization** — codify backup/memory append rules; consider a policy for overwrite-consent tracking.
4. **External-directory boundary** — refine `external_directory` permissions in TOP0; validate the read-only/ask/write triage.
5. **Task 2 project skeleton** — create `Grey_Eye\projects\Grey_Eye_Task2\` following the TOP2 template once scope is validated.

**Status:** Pre-plan only. No Task 2 files created yet; scope to be validated before implementation.
