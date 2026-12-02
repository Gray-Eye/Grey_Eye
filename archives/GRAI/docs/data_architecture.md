# Data Architecture — Grey Eye Workspace

**Status:** Draft — design phase, not yet implemented.
**Purpose:** Transform `task-completed/` flat-file logs into a queryable relational database.
**Next step:** Present to user for iteration before implementation.

---

## Vision

Replace unstructured flat files with an indexed database that captures session history, task progress, decisions, and project evolution — while keeping flat files as the source of truth.

## Current State

```
task-completed/
  ├── 2026-06-15_001-initial-scaffold.md       ✓ 1-line added
  ├── 2026-06-15_002-memory-system.md           ✓ 1-line added
  ├── 2026-06-15_003-readme-agents-update.md    ✓ 1-line added
  ├── 2026-06-16_001-auto-log-system.md         ✓ 1-line added
  └── 2026-06-16_002-four-tasks-execution.md    ✓ 1-line added
```

Each file is human-readable but impossible to query, aggregate, or scan at scale. The 1-line summary at the top of each file (Phase 7) enables `head -1 *.md` scanning — but that's a band-aid, not a solution.

## Design Principles

1. **Flat files remain source of truth** — The database is a derived index, not a replacement. Files can always be read directly.
2. **Incremental build** — Start with 1-line summaries (zero infra), then schema doc, then DB implementation.
3. **Queryability** — Answer the user's question "how to see all actions?" at the data level.
4. **Minimal schema** — Only what's needed. Avoid over-engineering.

---

## Schema Design

### `sessions`

One row per agent session.

| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique session identity |
| start_time | TIMESTAMP | Auto | Track when work happens |
| end_time | TIMESTAMP | Session end | Session duration |
| project | VARCHAR(50) | User answer or directory | Which project was worked on |
| agent_model | VARCHAR(50) | Config | Which model was used |
| task_title | VARCHAR(200) | From next_build.md | What was the task |
| outcome | TEXT | task-completed/ summary | Result |
| go_status_ref | VARCHAR(200) | Optional link to next_build_go_status | User corrections applied |

### `tasks`

One row per task entry in a `next_build.md` queue.

| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique task identity |
| session_id | UUID (FK → sessions) | Session context | Link task to session |
| project | VARCHAR(50) | next_build.md location | Which project |
| title | VARCHAR(200) | From next_build.md | Task name |
| description | TEXT | From next_build.md | Full task definition |
| priority | ENUM(P1,P2,P3) | From next_build.md | Priority level |
| status | ENUM(pending,in_progress,completed,cancelled) | Updated during session | Current state |
| created_at | TIMESTAMP | When task was added to queue | Timeline |
| started_at | TIMESTAMP | When work began | Timeline |
| completed_at | TIMESTAMP | When work finished | Timeline |

### `task_summaries`

One row per `task-completed/` entry.

| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique summary identity |
| task_id | UUID (FK → tasks) | Task context | Which task this summarizes |
| one_line | VARCHAR(300) | From task-completed/ 1-line | Quick scan |
| full_log_path | VARCHAR(500) | Path to .md file | Deep context |
| decisions | TEXT[] | Extracted from full log | Key decisions made |
| files_changed | TEXT[] | Extracted from full log | Code changes |
| created_at | TIMESTAMP | File creation time | Chronology |

### `decisions`

One row per key decision.

| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique decision identity |
| session_id | UUID (FK → sessions) | Session context | Link to session |
| project | VARCHAR(50) | Session context | Which project |
| title | VARCHAR(200) | Extracted from log | e.g., "Use Redis for vector search" |
| rationale | TEXT | Extracted from log | Why this choice |
| alternatives | TEXT[] | Extracted from log | What else was considered |
| outcome | TEXT | Later observation | Was it the right call? |
| timestamp | TIMESTAMP | From log | When decision was made |

### `projects`

One row per known project. Seeded once.

| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique project identity |
| name | VARCHAR(50) | Directory name | Project short name |
| path | VARCHAR(500) | Filesystem path | Location |
| description | TEXT | From AGENTS.md | Project purpose |
| active | BOOLEAN | User input | Is this project current |
| created_at | TIMESTAMP | First session | When project was added |

### `feedback`

One row per user correction from `next_build_go_status.txt`.

| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique feedback identity |
| session_id | UUID (FK → sessions) | Session context | Which session got feedback |
| original_instruction | TEXT | From next_build_go_status | What the user corrected |
| correction | TEXT | From next_build_go_status | What the user wanted instead |
| applied | BOOLEAN | Agent update | Was it implemented |
| timestamp | TIMESTAMP | From file | When feedback was given |

---

## Data Flow

```
next_build.md                  ──→  tasks table (parsed on session start)
AGENTS.md                      ──→  projects table (one-time seed)
task-completed/*.md            ──→  task_summaries + decisions (parsed on write)
next_build_go_status.txt       ──→  feedback table (parsed when referenced)
Session lifecycle (start/end)  ──→  sessions table (auto)
```

## Aggregation Scripts (Future)

| Script | Purpose | Logic |
|--------|---------|-------|
| `project_progress.sql` | Tasks done vs total per project | COUNT(tasks) GROUP BY project, status |
| `session_frequency.sql` | How often each project is worked on | COUNT(sessions) GROUP BY project, week |
| `decision_log.sql` | All decisions with rationale | SELECT from decisions ORDER BY timestamp |
| `time_per_task.sql` | Time spent per task type | AVG(session_duration) GROUP BY task category |
| `feedback_impact.sql` | How often user corrections lead to changes | COUNT(feedback) WHERE applied = true |

## Implementation Plan

1. **Iterate schema** — Present this document to the user. Refine columns, types, and relationships.
2. **Choose storage** — SQLite (file-based, zero infra) vs PostgreSQL (networked, multi-agent).
3. **Build seed scripts** — Parse existing `task-completed/` files into the database.
4. **Build write integration** — Hook into the task-completed/ write workflow to auto-populate the DB.
5. **Build query views** — SQL views or scripts for the aggregations above.

---

*Draft. Present to user before implementing.*
