# Blue Bet Graphify PoC Report

## Install Method
`pip install graphifyy` (Python 3.14, Windows). `uv` was not available on PATH.
Binaries installed to `C:\Users\gui\AppData\Roaming\Python\Python314\Scripts\`.

## Graphify Version
0.8.41

## Build Command
```bash
graphify update . --force
```

Run from `C:\Users\gui\Documents\Grey Eye\Active\Blue Bet\`.
Used `update` (code-only, no LLM) because `GEMINI_API_KEY` was not set in the environment and no `.env` file was found in the workspace.

The `extract` command (AST + semantic LLM) also attempted and failed with `"no LLM API key found (51 doc/paper/image file(s) need semantic extraction)"`. Update mode gracefully processes only code files.

## Graph Stats

| Metric | Value |
|--------|-------|
| Nodes | 300 |
| Edges | 448 |
| Communities | 49 (19 shown, 30 thin omitted) |
| Extraction type | 97% EXTRACTED, 3% INFERRED, 0% AMBIGUOUS |
| INFERRED edges | 13 (avg confidence: 0.8) |
| Token cost | 0 input / 0 output (code-only mode) |
| Code files scanned | 17 |
| Doc/paper/image files | 46 docs, 5 images (skipped — no LLM) |
| Corpus size | ~27M words across 54 files |
| Isolated nodes | 62 (≤1 connection) |
| Import cycles | None detected |

## Entity Types Captured
- **Functions**: All Python functions/methods in Blue Bet scripts (e.g., `run_full_regression_pipeline()`, `evaluate_model()`, `get_feature_importances()`)
- **Classes/Objects**: `DataFrame`, `Series`, `StandardScaler`, `RobustScaler`, `PowerTransformer`, `CatBoostRegressor`, `Path`
- **Files**: Every `.py` file as a node (e.g., `config.py`, `player.py`, `country.py`)
- **Document sections**: Notes from `docs/knowledge.md` (e.g., "Leakage columns", "Domain rules")
- **Plan entities**: From `restructure_plan.md` (e.g., "Phase 1: Infrastructure")

## Relationship Types Detected
- `calls` — function-to-function call relationships (EXTRACTED + INFERRED)
- `imports` — module/file import relationships (EXTRACTED)
- `contains` — directory-to-file containment (EXTRACTED)
- `references` — code-to-documentation cross-references (INFERRED)

## Top God Nodes (Most Connected)
1. `DataFrame` — 34 edges
2. `Series` — 15 edges
3. `CatBoostRegressor` — 14 edges
4. `run_full_regression_pipeline()` — 13 edges
5. `run_full_catboost_pipeline()` — 13 edges

## Quality Assessment

### What Looks Good
- **Complete function-level graph**: All Python functions and their call relationships are captured.
- **File structure preserved**: The graph mirrors the `scripts/` directory hierarchy.
- **Cross-community bridges detected**: `_apply_scaling_transformation()` and `StandardScaler` correctly identified as connectors between communities.
- **Documentation integration**: Content from `docs/knowledge.md` and `restructure_plan.md` was extracted into the graph despite being non-code files — these appear as file nodes.
- **Cohesion scores**: Community cohesion scores range from 0.05 (weak, needs splitting) to 0.50 (tight), giving actionable refactoring signals.
- **Zero import cycles**: The codebase has clean dependency structure.

### What's Missing (Code-Only Mode)
- **No semantic enrichment**: No INFERRED edges from documentation, no entity disambiguation, no LLM-labeled communities (communities are "Community 0".."Community 40" instead of named topics).
- **No PDF/image extraction**: 5 images and 46 doc files (`.md`, `.xlsx`, `.csv`) were skipped — these include match data, World Cup schedules, and player valuation data.
- **62 isolated nodes**: Many nodes have ≤1 connection due to missing semantic context.
- **`.md` content as plain nodes**: Documentation text was extracted as raw text nodes rather than structured entities like League, Match, Team (as planned in strategy.md).

To achieve the rich entity graph described in `strategy.md` (League, Match, Team, Analysis, Prediction, Odds entities with `contains`, `participates_in`, `has_analysis` relationships), we need LLM-based semantic extraction.

## Gemini API Usage
**Not used.** No `GEMINI_API_KEY` was available:
- Not set in environment variables
- No `.env` file found at workspace root or `~/.opencode/`
- No credentials file found

The build was fully offline (code-only mode = zero token cost).

### To Enable LLM Mode
1. Get a Gemini API key from https://aistudio.google.com/apikey (free tier: 60 req/min, 1500 req/day)
2. Set `GEMINI_API_KEY` env var or add to `~/.opencode/.env`
3. Re-run: `graphify extract . --force --backend gemini`

## Next Steps
1. **Obtain Gemini API key** and re-run with LLM mode to get semantic enrichment (named communities, INFERRED relationships, entity extraction)
2. **Expand to other projects**: Run `graphify update .` on GE_light, superclean, project-0, job-finder
3. **Build workspace global graph**: Use `graphify global add` to aggregate all project graphs
4. **Install OpenCode skill**: `graphify opencode install` to integrate with the agent workflow
5. **Set up daily cron** for graph rebuilds (strategy.md recommends 03:00 daily)
6. **Create `rebuild-graphs.sh`** as designed in strategy.md §Automation Plan
