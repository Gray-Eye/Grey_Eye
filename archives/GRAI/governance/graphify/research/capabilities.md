# Graphify — Research & Capability Analysis

> **Repo**: https://github.com/safishamsi/Graphify
> **Version**: 0.8.41 | **PyPI**: `graphifyy` | **License**: MIT

## Overview

Graphify is a Y Combinator (S26) backed tool that turns any folder of code, docs, PDFs, images, and videos into a queryable knowledge graph. It operates as a CLI tool and AI coding assistant skill (Claude Code, OpenCode, Codex, Cursor, Gemini CLI, Aider, etc.).

## Language & Install

| Aspect | Detail |
|--------|--------|
| Language | Python ≥3.10 |
| Package manager | `uv` (recommended), `pipx`, or `pip` |
| Install command | `uv tool install graphifyy` |
| CLI entry point | `graphify` (or `python -m graphify`) |
| Core dependencies | networkx, numpy, rapidfuzz, tree-sitter (36 language grammars) |

## Architecture

### Pipeline

```
detect() → extract() → build_graph() → cluster() → analyze() → report() → export()
```

Each stage is a single function in its own module. They communicate through plain Python dicts and NetworkX graphs.

### Module Breakdown

| Module | Purpose |
|--------|---------|
| `detect.py` | File discovery, type classification (CODE/DOCUMENT/PAPER/IMAGE/VIDEO), ignore rules |
| `extract.py` | Tree-sitter AST extraction (36 languages), dispatches to language extractors |
| `build.py` | Assembles node+edge dicts into NetworkX graph, deduplication, ghost-node merging |
| `cluster.py` | Leiden community detection (graspologic) with Louvain fallback, cohesion scores |
| `analyze.py` | God nodes, surprising connections, suggested questions, knowledge gaps |
| `report.py` | Renders GRAPH_REPORT.md with findings |
| `export.py` | Outputs to JSON, HTML (vis.js), SVG, GraphML, Obsidian vault, Neo4j Cypher |
| `llm.py` | Semantic extraction via LLM backends (Claude, Gemini, OpenAI, Ollama, Kimi, etc.) |
| `serve.py` | MCP stdio/HTTP server for tool-call graph access |
| `cache.py` | Semantic extraction caching to avoid re-LLM-ing unchanged files |

## Data Model

### Node Schema

```json
{
  "id": "unique_canonical_id",
  "label": "Human Readable Name",
  "file_type": "code|document|paper|image|rationale|concept",
  "source_file": "relative/path",
  "source_location": "L42",
  "community": 0,
  "community_name": "API Layer",
  "_origin": "ast|semantic",
  "degree": 15
}
```

### Edge Schema

```json
{
  "source": "node_id_a",
  "target": "node_id_b",
  "relation": "calls|imports|uses|implements|cites|conceptually_related_to|...",
  "confidence": "EXTRACTED|INFERRED|AMBIGUOUS",
  "confidence_score": 1.0,
  "source_file": "relative/path"
}
```

### Confidence Labels

| Label | Meaning |
|-------|---------|
| `EXTRACTED` | Explicit in source (import, direct call) |
| `INFERRED` | Reasonable deduction (call-graph second pass, co-occurrence) |
| `AMBIGUOUS` | Uncertain — flagged for review |

## Key Capabilities

### Extraction (Code — AST, no API cost)

- **36 tree-sitter grammars**: Python, TypeScript, JavaScript, Go, Rust, Java, C, C++, Ruby, C#, Kotlin, Scala, PHP, Swift, Lua, Zig, PowerShell, Elixir, Julia, Fortran, Bash, JSON, etc.
- **Code analysis**: function definitions, calls, imports, class hierarchies, type references
- **Cross-file resolution**: call-graph second pass for INFERRED edges
- **100% local**: no network calls for code extraction

### Extraction (Docs/Media — LLM required)

- **Modes**: `--backend gemini|claude|openai|ollama|kimi|deepseek|bedrock|azure`
- **Document types**: Markdown, HTML, PDF (pypdf), Office (.docx/.xlsx), Google Workspace
- **Multimodal**: Images via vision LLMs, video/audio via faster-whisper + yt-dlp
- **Full offline**: `--backend ollama` with local models

### Community Detection

- Leiden algorithm (graspologic) with Louvain (networkx) fallback
- Resolution parameter: `--resolution 1.5` = more granular communities
- Cohesion scores per community
- Hub exclusion: `--exclude-hubs 99` = suppress utility super-hubs
- Split oversized communities (>25% of graph)

### Output Formats

| Format | Flag | Use Case |
|--------|------|----------|
| graph.json | (default) | Programmatic query, git-committable |
| graph.html | (default) | vis.js interactive browser visualization |
| GRAPH_REPORT.md | (default) | Highlights, god nodes, surprising connections |
| Obsidian vault | `--obsidian` | Navigable markdown wiki with [[wikilinks]] |
| SVG | `--svg` | Static vector graph export |
| GraphML | `--graphml` | Gephi/yEd import |
| Cypher | `--neo4j` | Neo4j/FalkorDB import |
| Wiki | `--wiki` | Agent-crawlable markdown pages |
| Canvas | via obsidian | Obsidian Canvas with community groupings |

### Query & Navigation

```
graphify query "what connects auth to database?"    # scoped subgraph
graphify path "UserService" "DatabasePool"           # dependency path
graphify explain "RateLimiter"                       # all neighbors + context
graphify query "..." --dfs --budget 1500             # depth-first with token budget
```

### MCP Server

- `python -m graphify.serve graphify-out/graph.json`
- Tools: `query_graph`, `get_node`, `get_neighbors`, `shortest_path`, `list_prs`, `get_pr_impact`
- Transports: stdio (default) or HTTP (`--transport http --port 8080`)
- API key auth for shared HTTP servers

### Storage Backends

| Backend | Meets:Feature | Requires |
|---------|--------------|----------|
| graph.json (file) | Local storage, git-committable | Nothing extra |
| Neo4j push | `--neo4j-push bolt://host:7687` | `graphifyy[neo4j]` |
| FalkorDB push | `--falkordb-push falkordb://host:6379` | `graphifyy[falkordb]` |

## Automation Features

| Feature | Command | Details |
|---------|---------|---------|
| Git hooks | `graphify hook install` | Post-commit + post-checkout auto-rebuild (AST-only) |
| File watching | `--watch` | Auto-sync as files change |
| Incremental update | `--update` | Re-extract only changed files |
| Merge driver | (hook install) | Union-merges graph.json on git merge conflicts |
| Global graph | `graphify global add` | Cross-project graph aggregation |
| Backup | `backup_if_protected()` | Dated snapshots before LLM-cost overwrites |

## Integration Points

- CI-friendly: `graphify extract . --backend gemini` (no IDE needed, headless)
- Docker: `Dockerfile` included, Docker MCP Toolkit + SQLite docs
- Cross-platform: macOS, Linux, Windows (PowerShell-aware)
- 20+ AI platforms supported via skill install commands

## Limitations

- No built-in persistent graph database (Neo4j/FalkorDB require `--push`)
- Graph capped at 512 MiB for graph.json (override via `GRAPHIFY_MAX_GRAPH_BYTES`)
- HTML viz capped at 5,000 nodes (aggregated community view beyond that)
- File-system based by default — no automatic cross-session persistence beyond committable `graph.json`
- LLM-based extraction requires API key or local model for docs/PDFs/images
