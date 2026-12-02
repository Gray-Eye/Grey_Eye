# Graphify Integration Strategy — Grey Eye Workspace

## Architecture Overview

We will use Graphify as an **external CLI tool** to generate per-project knowledge graphs from the Grey Eye workspace. Each project gets its own `graphify-out/` directory, which we commit to git. A workspace-level **global graph** aggregates cross-project entities.

### Decision: Graphify as CLI, not library

Graphify is a tool-first project (CLI command + AI skill). We invoke `graphify` (or `uvx graphifyy`) as a subprocess rather than importing it as a Python library. This:
- Avoids dependency conflicts (Graphify pins specific tree-sitter versions)
- Keeps our projects decoupled
- Enables CI/CD pipelines without Python virtualenv management

### Decision: File-based storage, not Neo4j/FalkorDB

For the workspace scale (5-6 projects, hundreds of files), file-based `graph.json` is sufficient. Graphify's built-in MCP server provides the query interface. We can migrate to Neo4j if query volume grows.

---

## Schema Design

### Blue Bet — `Active/Blue Bet/`

**Entities:**

| Entity | Source | Graphify node | Example |
|--------|--------|---------------|---------|
| League | Data files, config | `node: league_<name>` | `league_world_cup_2026` |
| Match | Match data | `node: match_<team_a>_<team_b>_<date>` | `match_argentina_brazil_20260618` |
| Team | Team config | `node: team_<name>` | `team_argentina` |
| Analysis | Analysis scripts output | `node: analysis_<type>` | `analysis_formationalysis` |
| Prediction | Prediction models | `node: prediction_<model>` | `prediction_matchwinner` |
| Odds | Odds data sources | `node: odds_<source>` | `odds_bet365` |

**Relationships:**
- `league → match` (`contains`, EXTRACTED)
- `team → match` (`participates_in`, EXTRACTED)
- `match → analysis` (`has_analysis`, INFERRED)
- `match → prediction` (`has_prediction`, INFERRED)
- `team → analysis` (`analyzed_by`, INFERRED)
- `odds → match` (`prices_for`, EXTRACTED)

### GE_light — `Active/GE_light/`

**Entities:**

| Entity | Source | Graphify node |
|--------|--------|---------------|
| VoiceCommand | Command definitions | `node: vcmd_<name>` |
| STTModel | Model config | `node: stt_<model>` |
| Workflow | Pipeline definitions | `node: wf_<name>` |
| Config | Configuration files | `node: cfg_<key>` |
| Session | Session data | `node: session_<id>` |

**Relationships:**
- `voicecommand → workflow` (`triggers`, EXTRACTED)
- `workflow → sttmodel` (`uses_model`, EXTRACTED)
- `session → voicecommand` (`records`, EXTRACTED)
- `config → sttmodel` (`configures`, INFERRED)

### superclean — `Active/superclean/`

**Entities:**

| Entity | Source | Graphify node |
|--------|--------|---------------|
| Notebook | .ipynb files | `node: nb_<name>` |
| CleanupScript | cleanup scripts | `node: script_<name>` |
| Analyst | analysis modules | `node: analyst_<name>` |
| Dataset | data files | `node: dataset_<name>` |
| Output | generated outputs | `node: output_<name>` |

### project-0 — `Active/project-0/`

**Entities:**

| Entity | Source | Graphify node |
|--------|--------|---------------|
| Blueprint | blueprint docs | `node: bp_<name>` |
| AgentSpec | agent specifications | `node: agent_<name>` |
| Rule | rule definitions | `node: rule_<name>` |
| Milestone | milestone tracking | `node: ms_<name>` |

### job-finder — `Active/job-finder/`

**Entities:**

| Entity | Source | Graphify node |
|--------|--------|---------------|
| Application | application entries | `node: app_<id>` |
| Pipeline | pipeline config | `node: pipe_<name>` |
| Target | job targets | `node: target_<company>` |
| Status | status tracking | `node: status_<state>` |

### Workspace Layer — `Active/`

**Entities:**

| Entity | Source | Graphify node |
|--------|--------|---------------|
| Project | project directories | `node: proj_<name>` |
| Task | task logs | `node: task_<id>` |
| Decision | decision logs | `node: dec_<id>` |
| AgentsConfig | AGENTS.md files | `node: agents_<proj>` |

**Cross-project edges:**
- Multiple projects may share a `proj_<name>` node pointing at the workspace root
- Tasks referencing a specific project → `proj_<name>` edge
- Decisions affecting a project → `proj_<name>` edge

---

## Storage & Dating Scheme

### File Format

Graphify's native JSON output. One `graphify-out/` per project, plus one workspace-level global graph.

### Directory Layout

```
Active/
├── Blue Bet/
│   └── graphify-out/          # committed to Blue Bet repo
│       ├── graph.json
│       ├── graph.html
│       └── GRAPH_REPORT.md
├── GE_light/
│   └── graphify-out/          # committed to GE_light repo
├── superclean/
│   └── graphify-out/
├── project-0/
│   └── graphify-out/
├── job-finder/
│   └── graphify-out/
└── .graphify/                 # workspace-level, NOT committed
    └── global.json            # aggregated cross-project graph
```

### Dating / Versioning

**Append-only with timestamps** for provenance, **overwrite-in-place** for the live graph.

| Artifact | Strategy | Rationale |
|----------|----------|-----------|
| `graph.json` | Overwrite on each rebuild | Always reflects current state |
| `graphify-out/<date>/` | Backup auto-created by Graphify | Snapshot before LLM-cost overwrites |
| `GRAPH_REPORT.md` | Overwrite on each rebuild | Always current |
| `graph.html` | Overwrite on each rebuild | Always current |
| Git commits | Graph snapshot on meaningful changes | PR granularity |

Graphify's built-in backup mechanism (`backup_if_protected()`) creates dated folders (`graphify-out/2026-06-18/`) before overwriting graphs that cost LLM tokens. We rely on this for version history.

### Naming Convention

Standard Graphify output — no custom naming needed. The `built_at_commit` field in `graph.json` provides git linkage.

---

## Automation Plan

### Pipeline Script: `rebuild-graphs.sh`

```bash
#!/usr/bin/env bash
# Rebuild all project graphs. Run from workspace root.
# Usage: rebuild-graphs.sh [project]

set -euo pipefail

WORKSPACE="$(pwd)"
PROJECT="${1:-all}"

rebuild() {
  local dir="$1"
  local label="$2"
  echo "=== Building graph for $label ==="
  cd "$WORKSPACE/$dir"
  graphify extract . --force --no-viz 2>&1
  cd "$WORKSPACE"
}

if [ "$PROJECT" = "all" ] || [ "$PROJECT" = "blue-bet" ]; then
  rebuild "Active/Blue Bet" "blue-bet"
fi
if [ "$PROJECT" = "all" ] || [ "$PROJECT" = "ge-light" ]; then
  rebuild "Active/GE_light" "ge-light"
fi
if [ "$PROJECT" = "all" ] || [ "$PROJECT" = "superclean" ]; then
  rebuild "Active/superclean" "superclean"
fi
if [ "$PROJECT" = "all" ] || [ "$PROJECT" = "project-0" ]; then
  rebuild "Active/project-0" "project-0"
fi
if [ "$PROJECT" = "all" ] || [ "$PROJECT" = "job-finder" ]; then
  rebuild "Active/job-finder" "job-finder"
fi

# Build workspace-level global graph
if [ "$PROJECT" = "all" ] || [ "$PROJECT" = "global" ]; then
  echo "=== Building workspace global graph ==="
  graphify extract . --force --no-viz 2>&1
  graphify global add "Active/Blue Bet/graphify-out/graph.json" blue-bet
  graphify global add "Active/GE_light/graphify-out/graph.json" ge-light
  graphify global add "Active/superclean/graphify-out/graph.json" superclean
  graphify global add "Active/project-0/graphify-out/graph.json" project-0
  graphify global add "Active/job-finder/graphify-out/graph.json" job-finder
fi
```

### CI / Scheduled Rebuild

| Trigger | Action | Scope |
|---------|--------|-------|
| Git push to any project | Rebuild that project's graph | Single project |
| Daily cron (midnight) | Rebuild all projects + global | Full workspace |
| Manual | `rebuild-graphs.sh blue-bet` | Single project |
| Post-commit hook | `graphify update .` | AST-only, no API cost |

### Suggested cron schedule

```
# Daily workspace-wide rebuild at 03:00
0 3 * * * /path/to/rebuild-graphs.sh all >> /var/log/graphify-rebuild.log 2>&1
```

---

## Dependency Order

Graph building is **independent per project** — no cross-project dependency at build time. However, the **global graph** depends on all project graphs being built first.

| Order | Operation | Notes |
|-------|-----------|-------|
| 1 | Project graphs | Can run in parallel |
| 2 | Global graph aggregation | `graphify global add` after all project graphs exist |
| 3 | Cross-project query | MCP server on global.json |

### Partial rebuilds

- `graphify update .` (AST-only) when only code changed — no API key needed
- `graphify extract . --force` when docs/PDFs/images changed — requires LLM
- `graphify cluster-only .` to re-cluster without re-extracting

---

## Effort Estimates

| Phase | Task | Time | Dependencies |
|-------|------|------|--------------|
| Setup | Install Graphify (`uv tool install graphifyy`) | 5 min | Python 3.10+ |
| P0 | Blue Bet graph (first pass) | 30 min | Graphify installed |
| P0 | Blue Bet review + QA | 30 min | Graph data |
| P1 | GE_light graph | 15 min | — |
| P1 | superclean graph | 15 min | — |
| P1 | project-0 graph | 15 min | — |
| P1 | job-finder graph | 15 min | — |
| P2 | Workspace global graph | 15 min | All project graphs |
| P2 | Rebuild script + cron | 30 min | — |
| P2 | MCP server setup | 15 min | Global graph |
| P3 | OpenCode skill integration | 15 min | Workspace graph |
| P3 | CI integration | 45 min | Rebuild script |
| **Total** | | **~4 hours** | |

---

## Integration with OpenCode

When Graphify is installed as an OpenCode skill, this agent will:
1. Before exploring code, run `graphify query "<question>"` first
2. After modifying code files, run `graphify update .` to keep the graph current
3. Use `graphify explain "<concept>"` for deep dives on complex entities
4. The skill's AGENTS.md section and tool.execute.before plugin enforce this automatically

Install per project:
```bash
cd Active/Blue\ Bet/
graphify opencode install --project
```

---

## User Decisions (confirmed 2026-06-18)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Global graph location | **Commit to workspace root** | Zero-config clone for team members |
| LLM backend | **Gemini Free Tier** (Flash models) | Genuinely free, no CC required, sufficient rate limits for periodic extraction |
| Rebuild frequency | **Daily cron (03:00) + on-demand manual** | Automated freshness + manual trigger anytime |
| First build scope | **Blue Bet only (proof of concept)** | Build one graph first, validate, then expand to other projects
