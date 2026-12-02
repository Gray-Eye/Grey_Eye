# Restructure Plan — Grey Eye Workspace

Agent: Build this plan. Each phase produces a checkpoint. Do not proceed to the next phase without validation.

---

## Philosophy: Agent-Aware Design

Every file in this structure exists to answer one question for an arriving agent: **"What am I here to do, and how do I decide?"**

An agent should be able to:
1. Arrive in a directory
2. Read the files that are **always there** (identity + queue)
3. Ask the user **one smart question** to narrow context
4. Load the right project-level context
5. Work without ambiguity

The user values being "agent-aware" — understanding what the agent sees and why it makes the decisions it does. Every naming choice, every file placement, every convention serves this transparency.

---

## Naming Convention

| Level | Format | Rule | Examples |
|-------|--------|------|---------|
| User/Root (Layer 0) | `*.txt` | Plain text, no markdown rendering | `Next_build.txt`, `next_build_go_status.txt` |
| Project/Task (Layer 1) | `next_build.md` | Every project uses this exact name | `GE_light/next_build.md` |
| Identity/Rules | `AGENTS.md` | At user level and every project | `~/.opencode/AGENTS.md`, `GE_light/AGENTS.md` |
| Session history | `task-completed/YYYY-MM-DD_NNN-title.md` | One-line summary at top of each entry | |
| User feedback | `next_build_go_status.txt` | Never auto-loaded. Only used when user manually points to it | `Active/next_build_go_status.txt` |
| Architecture docs | `*.md` | Design documents for memory/database systems | `Active/data_architecture.md` |

---

## Target File Structure

```
~/.opencode/
  AGENTS.md                           ← Layer 0 identity (NEW)
                                        Auto-loaded by global config.
                                        Defines who the user is, the multi-project
                                        ecosystem, layer protocol, and session start.

~/Documents/Grey Eye/Active/
  AGENTS.md                           ← Workspace arrival brief (NEW)
                                        NOT auto-loaded. Read only after user answers
                                        "which project?" — or when user says "user-level".

  Next_build.txt                      ← Priority queue (EXISTING, KEPT)
                                        Root-level task overview. Agent reads this
                                        first, then asks the user for context direction.

  next_build_go_status.txt            ← User feedback (EXISTING, KEPT)
                                        Never auto-loaded. Used only when user manually
                                        references it. Contains corrections, criticisms,
                                        and direction changes mid-session.

  restructure_plan.md                 ← This file (NEW, temporary)
                                        Implementation plan for the restructure itself.
                                        Delete after execution is complete.

  data_architecture.md                ← Data schema design (NEW)
                                        Database design document. Tables, columns,
                                        relationships, sources, aggregations.
                                        Iterated on before implementation starts.

  Blue Bet/
    AGENTS.md                         ← EXISTING (good)
    next_build.md                     ← EXISTING (good)

  GE_light/
    AGENTS.md                         ← NEW (needs creation)
    next_build.md                     ← RENAMED from building_tasks.md
    task-completed/                   ← NEW (if not existing)

  superclean/
    AGENTS.md                         ← EXISTING (good)
    next_build.md                     ← EXISTING (needs cleanup of TODO templates)

  project-0/
    AGENTS.md                         ← EXISTING (good)
    next_build.md                     ← EXISTING (good)
    task-completed/                   ← EXISTING (good)
```

---

## Arrival Protocol (Agent-Aware Context Loading)

This is the **core of agent-awareness**: what an agent sees and how it decides.

### When an agent arrives in `Active/`:

```
Step 1 — Agent reads NEXT_build.txt
          → Sees the priority queue
          → Sees the project references
          → Does NOT load anything else yet

Step 2 — Agent asks the user ONE smart question:
          "Which context should I load?
           1. user-level — infra/tooling (OpenCode, ECC, cross-project work)
           2. blue-bet — football prediction
           3. ge-light — voice/STT + documentation review
           4. superclean — notebook analysis pipeline
           5. project-0 — blueprint builder"

Step 3 — Based on answer, agent loads the right context:
          user-level  → reads Active/AGENTS.md + Next_build.txt
          blue-bet    → reads Blue Bet/AGENTS.md + Blue Bet/next_build.md
          ge-light    → reads GE_light/AGENTS.md + GE_light/next_build.md
          superclean  → reads superclean/AGENTS.md + superclean/next_build.md
          project-0   → reads project-0/AGENTS.md + project-0/next_build.md

Step 4 — Agent confirms: "Loaded Blue Bet context. Task queue: [summary]."
          → User can correct or confirm.
          → If correction needed → user can point to next_build_go_status.txt
```

**Why this works:**
- One question replaces 5+ files of ambiguity
- The agent explicitly knows what it loaded and why
- The user sees the agent's reasoning (agent-aware)
- No auto-loading surprises
- Easy for the user (single answer)

### File Reading Hierarchy

When an agent loads a project context, it reads in this order:

1. `AGENTS.md` — Identity, rules, conventions, startup commands
2. `next_build.md` — Current task queue, one task at a time
3. `task-completed/` (latest 1-3 entries) — Recent context for continuity
4. User manual direction or `next_build_go_status.txt` — Corrections

---

## Phase Breakdown

### Phase 1 — Create `~/.opencode/AGENTS.md`

**File**: `C:\Users\gui\.opencode\AGENTS.md`

**Purpose**: This file is already referenced by the global `opencode.json` but doesn't exist. Creating it closes the config gap and gives every agent arriving at user level a clear identity.

**Content outline:**
- Identity: Grey Eye ecosystem, multi-project AI workspace
- Layer protocol (user → project → task)
- Cross-project conventions (conventional commits, subagent offloading, task logging)
- Project navigation map
- Arrival protocol reference (link to `Active/AGENTS.md`)
- Link to `Active/Next_build.txt` for current priorities

**Validation**: Agent loads at user level → `~/.opencode/AGENTS.md` is present → confirms identity.

---

### Phase 2 — Create `Active/AGENTS.md`

**File**: `C:\Users\gui\Documents\Grey Eye\Active\AGENTS.md`

**Purpose**: Workspace arrival brief. Read after user answers "user-level" to the context question.

**Content outline:**
- Workspace identity (Grey Eye Active)
- Session protocol (backup milestones, subagent usage, checkpoint before context switch)
- "How to see all OpenCode actions" (opencode log, task-completed/, session memory)
- Layer explanation (resolved answer to old point 3)
- Project map table (each project, its purpose, key files)
- Reference to `Next_build.txt` for current queue

**Validation**: User answers "user-level" → agent loads this file → correct protocol is followed.

---

### Phase 3 — Clean Up `Active/Next_build.txt`

**File**: `C:\Users\gui\Documents\Grey Eye\Active\Next_build.txt` (EXISTING, EDITED)

**Changes:**
- Remove orphaned TODO template block (lines 16-24) — no owner, confusing
- Move @GE_light and @superclean to a "Standby / Project References" section
- Keep tasks 1-4 (pimp-my-task, portability, layer question, logging) as priority queue
- Point 3 (layer question) → replace with: "Resolved. See `Active/AGENTS.md` for layer protocol."
- Keep line 1-2 (backup protocol) — useful as a reminder even if duplicated in AGENTS.md

**Validation**: File is clean, no orphaned content, each task has clear scope.

---

### Phase 4 — Rename `building_tasks.md` to `next_build.md` in GE_light

**File**: `C:\Users\gui\Documents\Grey Eye\Active\GE_light\building_tasks.md` → `GE_light\next_build.md`

**Action**: Simple rename (or copy + delete old).

**Note**: The content of this file has placeholder tasks (PIN code, RAG, Auto-architect, docs structure). These need filling in — see Phase 7 for the documentation review.

**Validation**: `GE_light/next_build.md` exists. Old `building_tasks.md` is removed.

---

### Phase 5 — Create `GE_light/AGENTS.md`

**File**: `C:\Users\gui\Documents\Grey Eye\Active\GE_light\AGENTS.md`

**Purpose**: GE_light needs its own identity document, like other projects.

**Content outline (initial draft, refined during Phase 7):**
- Identity: Grey Eye light version — voice/STT interface
- Core tools: Speech-to-text, RAG, auto-architect
- Startup commands: python main.py, run_hybrid.bat
- Key files: next_build.md, docs/, ge_core/, ge_utils/
- Documentation review flag: "DOCUMENTATION REQUIRES FULL REVIEW — see Phase 7"

**Validation**: `GE_light/AGENTS.md` exists. Agent loading GE_light context gets clear identity.

---

### Phase 6 — Clean TODO Templates from `superclean/next_build.md`

**File**: `C:\Users\gui\Documents\Grey Eye\Active\superclean\next_build.md`

**Changes:**
- Remove empty Context/Goal/Acceptance Criteria blocks (lines 11-18, 29-36)
- Ensure the two tasks have clear, actionable descriptions
- Keep the DEV PATH section
- The AGENTS.md for superclean is already good — no changes needed there

**Validation**: No "TODO" placeholders remain. Tasks are concrete.

---

### Phase 7 — GE_light Full Documentation Review (MASSIVE TASK — Separate Track)

**Note**: This is acknowledged as a major task requiring reading, deleting, or rewriting multiple documents. It is NOT executed in this restructure. It belongs in `Next_build.txt` as a future task.

**Documents to review** (partial list):
- `GE_light/building_tasks.md` → now `next_build.md`
- `GE_light/docs/` (entire folder contents)
- `GE_light/GREY EYE.txt`
- `GE_light/Project Directory Structure.txt`
- `GE_light/requirements.txt`
- `GE_light/ge_core/` source files
- `GE_light/ge_utils/` source files
- `GE_light/tools/` contents

**Recommended approach:**
1. Map every document in GE_light
2. Categorize: keep / rewrite / delete / consolidate
3. Execute in a dedicated session (too large for a single context window)
4. Update `GE_light/AGENTS.md` with accurate documentation

---

### Phase 8 — Data Architecture Foundation

**See full draft in "Data Architecture Draft" section below**.

**Summary**:
1. Add 1-line summary to each existing `task-completed/` entry across all projects
2. Write `Active/data_architecture.md` with schema design
3. Iterate on schema with user before implementing

---

### Phase 9 — Create `Active/opencode.jsonc` (Optional — see protocol design)

Per user decision: **loading should be manual but easy**. The arrival protocol (Step 2 — one question) replaces auto-loading. An `opencode.jsonc` would auto-load files, which contradicts the manual-but-easy principle. So:

**Do NOT create `Active/opencode.jsonc`**. Instead, the arrival protocol in each `AGENTS.md` tells the agent what to read and when.

If the user later decides auto-loading is better, this can be revisited. For now, the agent asks first, loads second.

---

## Data Architecture Draft

This section is the design document for the memory/database system. It belongs in `Active/data_architecture.md` after iteration, but is drafted here first for context.

### Vision

Transform `task-completed/` logs (flat files) into a queryable, relational database that captures session history, task progress, decisions, and project evolution.

### Current State

```
task-completed/
  ├── 2026-06-15_001-blueprint-refactor.md   ← 50+ lines, unstructured
  ├── 2026-06-15_002-country-mapping.md       ← 40+ lines, unstructured
  └── 2026-06-16_001-semantic-search.md       ← 60+ lines, unstructured
```

Each file is rich with information but impossible to query, aggregate, or scan quickly.

### Step 1: 1-Line Summary (Immediate)

Every existing and future `task-completed/` entry gets a 1-line summary at the very top:

```markdown
# 1-line: Refactored blueprint templates to separate core from instantiation layer
```

This allows: `head -1 task-completed/*.md` → instant overview of all completed work.

### Step 2: Schema Design (To Be Written in `Active/data_architecture.md`)

**Draft tables:**

#### `sessions`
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

#### `tasks`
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

#### `task_summaries`
| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique summary identity |
| task_id | UUID (FK → tasks) | Task context | Which task this summarizes |
| one_line | VARCHAR(300) | From task-completed/ 1-line | Quick scan |
| full_log_path | VARCHAR(500) | Path to .md file | Deep context |
| decisions | TEXT[] | Extracted from full log | Key decisions made |
| files_changed | TEXT[] | Extracted from full log | Code changes |
| created_at | TIMESTAMP | File creation time | Chronology |

#### `decisions`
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

#### `projects`
| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique project identity |
| name | VARCHAR(50) | Directory name | Project short name |
| path | VARCHAR(500) | Filesystem path | Location |
| description | TEXT | From AGENTS.md | Project purpose |
| active | BOOLEAN | User input | Is this project current |
| created_at | TIMESTAMP | First session | When project was added |

#### `feedback` (from next_build_go_status.txt)
| Column | Type | Source | Why |
|--------|------|--------|-----|
| id | UUID (PK) | Generated | Unique feedback identity |
| session_id | UUID (FK → sessions) | Session context | Which session got feedback |
| original_instruction | TEXT | From next_build_go_status | What the user corrected |
| correction | TEXT | From next_build_go_status | What the user wanted instead |
| applied | BOOLEAN | Agent update | Was it implemented |
| timestamp | TIMESTAMP | From file | When feedback was given |

### Sources & Data Flow

```
next_build.md                  ──→  tasks table (parsed on session start)
AGENTS.md                      ──→  projects table (one-time seed)
task-completed/*.md            ──→  task_summaries + decisions tables (parsed on write)
next_build_go_status.txt       ──→  feedback table (parsed when referenced)
Session lifecycle (start/end)  ──→  sessions table (auto)
```

### Aggregation Scripts (Future)

| Script | Purpose | SQL / Logic |
|--------|---------|-------------|
| `project_progress.sql` | Tasks done vs total per project | COUNT(tasks) GROUP BY project, status |
| `session_frequency.sql` | How often each project is worked on | COUNT(sessions) GROUP BY project, week |
| `decision_log.sql` | All decisions with rationale | SELECT from decisions ORDER BY timestamp |
| `time_per_task.sql` | Time spent per task type | AVG(session_duration) GROUP BY task category |
| `feedback_impact.sql` | How often user corrections lead to changes | COUNT(feedback) WHERE applied = true |

### Why This Design

- **Flat files as source of truth** — `task-completed/` remains the primary record. The database is a derived index, not a replacement.
- **Incremental build** — Start with 1-line summaries (zero infrastructure), then schema doc, then DB implementation.
- **Queryability** — The schema answers the user's question: "How to see all OpenCode actions?" at the data level.

### Next Steps for This Draft

1. Write to `Active/data_architecture.md`
2. Present to user for iteration
3. Refine table design, column types, and relationships
4. Implement only after schema is stable

---

## Migration Sequence (Execution Order)

```
[PHASE 1]  Create ~/.opencode/AGENTS.md
[PHASE 2]  Create Active/AGENTS.md
[PHASE 3]  Clean Active/Next_build.txt (remove orphaned templates, add project refs)
[PHASE 4]  Rename GE_light/building_tasks.md → GE_light/next_build.md
[PHASE 5]  Create GE_light/AGENTS.md (initial draft)
[PHASE 6]  Clean superclean/next_build.md (remove TODO templates)
[PHASE 7]  Add 1-line summaries to all task-completed/ entries
[PHASE 8]  Write Active/data_architecture.md (schema draft from this document)
[PHASE 9]  [FUTURE] GE_light documentation review (massive, separate session)
[PHASE 10] [FUTURE] Data architecture implementation (after schema is stable)
```

### Do NOT do:
- Delete `Active/Next_build.txt` — it stays as the root queue
- Create `Active/opencode.jsonc` — loading is manual by design (for now)
- Build the database — schema first, implement later
- Start GE_light doc review — it's a separate massive task

### Per-Phase Validation

Each phase must pass before the next begins:

| Phase | Validation |
|-------|-----------|
| 1 | File exists at path. Agent loads it at user level. |
| 2 | File exists. Content covers all required sections. |
| 3 | No orphaned templates. Tasks are clean. Project refs in correct section. |
| 4 | `GE_light/next_build.md` exists. Old file gone. |
| 5 | File exists. Covers identity, tools, startup, key files, doc review flag. |
| 6 | No "TODO" placeholders in superclean/next_build.md. |
| 7 | Every task-completed entry has `# 1-line:` at top. |
| 8 | File exists at `Active/data_architecture.md`. Schema is complete enough for user review. |

---

## Agent Instructions for Building This Plan

To the agent executing this plan:

1. **Work one phase at a time.** Do not proceed until the current phase is validated.
2. **Each phase produces a checkpoint.** Write a `task-completed/` entry when done.
3. **If a phase feels ambiguous, stop and ask.** Do not guess.
4. **When creating `AGENTS.md` files**, look at existing ones (Blue Bet, project-0, superclean) for tone, structure, and conventions.
5. **For the data architecture draft (Phase 8)**, the full schema is in the "Data Architecture Draft" section above. Transcribe it into `Active/data_architecture.md` and present to the user for review.
6. **The GE_light documentation review (Phase 9) is NOT part of this execution.** Acknowledge it as a future task in `Next_build.txt`.

---

*End of restructure plan. Generated 2026-06-16 from user session with Grey Eye workspace analysis.*
