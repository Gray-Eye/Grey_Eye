# GitHub Repo Mapping — Grey Eye Ecosystem

> Defines which local folders map to which GitHub repos, what is included/excluded,
> and the purpose of each repo. Updated 2026-07-05.

---

## Overview

Four GitHub repos serve three tiers of users:

| Tier | GitHub Repo | Visibility | Purpose |
|------|-------------|-----------|---------|
| **Starter** | `GuiRho/Grey-Eye-start` | Public | New-user entry point — clone, setup.bat, run |
| **Internal** | `GuiRho/GRAI` | Public | Workspace governance, docs, all project code (except GE) |
| **Private** | `GuiRho/Grey-Eye` | Private | Your full GE environment with data + models + config |
| **Reference** | `GuiRho/opencode-work-version` | Private | OpenCode config snapshot |

---

## 1. `GuiRho/Grey-Eye-start` — New User Starter

**Source:** `Repos/GE_light/` (cleaned subset)

**For:** Anyone who wants to try Grey Eye. Clone → `setup.bat` → running.

### Included

```
GE_light/
├── ge_core/              Core engine (session manager, RAG, LLM, router, etc.)
├── ge_utils/             Utilities (stream handler, aggregator, logger, etc.)
├── tests/                366 passing tests
├── tools/                Backup, DB inspect, memory tools
├── main.py               Entry point
├── requirements.txt      Python dependencies
├── .env.example          Configuration template
├── .gitignore            Ignores data, models, .env, etc.
├── .coveragerc           Coverage config
├── README.md             Setup guide + what is Grey Eye
├── setup.bat             One-command set up + launch
└── AGENTS.md             Brain protection rules
```

### Excluded

| Path | Reason |
|------|--------|
| `data/` | Session databases, telemetry, FAISS indexes, .hardware_id |
| `models/` | GGUF files (4.4 GB), SentenceTransformer weights |
| `backups/` | Brain backup snapshots |
| `.env` | Local runtime config (user creates from .env.example) |
| `.venv/` | Virtual environment (user creates via setup.bat) |
| `coverage_html/` | Local coverage reports |
| `.coverage` | Binary coverage data |
| `.pytest_cache/` | Test cache |
| `__pycache__/` | Python bytecode |
| `*.db`, `*.db-shm`, `*.db-wal` | SQLite databases |
| `docs/` | Internal architecture docs (in GRAI repo) |
| `next_build.md` | Internal task queue (in GRAI repo) |

---

## 2. `GuiRho/GRAI` — Workspace / Internal

**Source:** `Active/` (top-level workspace)

**For:** Team collaboration on governance, planning, project code (Blue Bet, job-finder, superclean).

### Included

```
Active/
├── AGENTS.md              Workspace identity + protocols
├── GOVERNANCE.md          Rules, vision, hub
├── Next_build.txt         Priority queue
├── Future.txt             Long-term roadmap
├── startup.md             Session startup notes
├── governance/            ADRs, arrival protocol, brain protection, bridge spec, etc.
├── docs/                  Plans, backlog, findings, execution guides
│   ├── plans/             Track A/B/C plans, historical
│   ├── findings/          Gap analyses, handoff docs
│   ├── compaction-report/ Session compaction logs
│   └── BACKLOG.md         Auto-generated backlog
├── scripts/               Workspace utilities (bridge, backlog, transcript)
├── task-completed/        All task completion logs
├── fallback/              Fallback system (architecture, router, auto-connect)
├── Repos/
│   ├── Blue Bet/          Football match analysis project
│   ├── job-finder/        Autonomous job application pipeline
│   └── superclean/        Notebook cleanup + omni analyst (git repo → GuiRho/ponytail)
```

### Excluded

| Path | Reason |
|------|--------|
| `Repos/GE_light/` | Lives in Grey-Eye-start + Grey-Eye repos |
| `Repos/opencode_work_version/` | Lives in opencode-work-version (private) |
| `rag_docs/` | Reference PDFs/images — too large, not code |
| `Provider_API.txt` | API secrets — kept local only |
| `governance/Provider_*.txt` | API secrets — kept local only |
| `gemini_api_key.sh` | API secrets |
| `ollama_API_key.sh` | API secrets |
| `*.db` | Any stray database files |
| `.hardware_id` | Machine fingerprint |
| `data/` (any) | Local session data |

---

## 3. `GuiRho/Grey-Eye` — Your Full Environment (Private)

**Source:** `Repos/GE_light/` + local data

**For:** Your personal development environment — everything needed to run GE with your data.

### Included

Everything from Grey-Eye-start, plus:

| Path | Purpose |
|------|---------|
| `data/` | All databases (telemetry, memory, FAISS indexes) |
| `models/` | GGUF weights + SentenceTransformer |
| `backups/` | Brain backup snapshots |
| `.env` | Your runtime config with model, humor, etc. |
| `.venv/` | Your virtual environment (optional — can recreate) |

### Still Excluded (even in private repo)

| Path | Reason |
|------|--------|
| `Provider_API.txt` | Never pushed to any repo |
| `governance/Provider_*.txt` | Never pushed to any repo |
| `gemini_api_key.sh` | Never pushed |
| `ollama_API_key.sh` | Never pushed |

---

## 4. `GuiRho/opencode-work-version` — OpenCode Config Snapshot (Private)

**Source:** `Repos/opencode_work_version/`

**For:** Reference snapshot of OpenCode configuration (skills, commands, scripts, tools).

### Included

```
opencode_work_version/
├── skills/       Skill definitions
├── commands/     Custom commands
├── config/       Configuration files
├── docs/         Documentation
├── prompts/      Prompt templates
├── scripts/      Utility scripts
├── tools/        Tool definitions
├── plugins/      Plugins
└── mcp-configs/  MCP server configs
```

---

## Visual Dependency Map

```
┌─────────────────────────────────────────────────────┐
│  Local Disk (C:\Users\gui\Documents\Grey Eye\Active\) │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Repos/GE_light/          ───→ Grey-Eye-start (pub) │
│  (stripped)                ───→ Grey-Eye (priv)     │
│  (full copy)                                        │
│                                                     │
│  Active/ (workspace)       ───→ GRAI (pub)          │
│  (minus GE_light, secrets)                          │
│                                                     │
│  Repos/opencode_work_ver/ ───→ opencode-work (priv) │
│                                                     │
│  Provider_API.txt etc.      ✗  None — stay local    │
└─────────────────────────────────────────────────────┘
```

## Push Order

```
Phase 1: Security sweep (protect secrets across all sources)
    ↓
Phase 2: Prepare Grey-Eye-start  |  Phase 3: Prepare GRAI
    ↓                                      ↓
Phase 4: Init + push all 4 repos
    ↓
Phase 5: Fresh clone → sandbox → verify
```
