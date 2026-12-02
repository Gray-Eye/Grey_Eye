# Codebase Audit Report

## Project 1: Blue Bet — Football Match Analysis

| Metric | Value |
|--------|-------|
| **Path** | `Active/Blue Bet/` |
| **Purpose** | Football match analysis for World Cup 2026, then league analysis |
| **Language** | Python |
| **Source LOC** | ~8,921 (scripts/) |
| **Source files** | 14 Python files + 4 Jupyter notebooks |
| **Entry points** | Notebooks: `00_exploration.ipynb`, `01_prediction_T1.ipynb`, `02_first_exploration.ipynb`, `03_world_cup_main.ipynb` |
| **Test files** | None |
| **Dependencies** | No requirements.txt (uses notebook environment) |
| **Structure** | Flat `/scripts/` with subdirs: `clean/`, `features/`, `merge/`, `utils/` |
| **Code style** | Script-oriented, pandas/xlsx data pipelines |
| **Git status** | Has `.git` — Python venv committed (.venv/) |
| **Config** | `opencode.jsonc`, `AGENTS.md` |
| **Notable** | Large dataset files (.xlsx, .csv). Heavy use of pandas for data munging. No modular package structure — scripts loaded as loose files. |

## Project 2: GE_light — Grey Eye Voice Assistant

| Metric | Value |
|--------|-------|
| **Path** | `Active/GE_light/` |
| **Purpose** | Local voice/STT interface — Ollama-powered voice assistant |
| **Language** | Python |
| **Source LOC** | ~4,431 (ge_core/ + ge_utils/ + main.py + tools/) |
| **Source files** | 8 core modules + 7 utils + main.py + 10 tools/scripts |
| **Entry point** | `main.py` |
| **Test files** | None |
| **Dependencies** | `requirements.txt` (ollama, sentence-transformers, faiss-cpu, pypdf, etc.) |
| **Structure** | `ge_core/` (modules), `ge_utils/` (utilities), `tools/` (benchmarks, experimental, utils), `docs/`, `models/`, `data/` |
| **Code style** | Modular Python with `__init__.py` packages, OOP classes |
| **Git status** | Has `.gitignore` but no `.git/` |
| **Config** | `opencode.jsonc`, `AGENTS.md`, `.env` |
| **Notable** | Has local ML models (all-MiniLM-L6-v2 sentence transformer, gemma-4-E2B-it GGUF). Uses FAISS for RAG. SQLite for memory. Well-documented with reference docs. No tests at all. |

## Project 3: superclean — Multi-Repo Cleaning Factory

| Metric | Value |
|--------|-------|
| **Path** | `Active/superclean/` |
| **Purpose** | Pull repos → clean code → add tests → document → report |
| **Language** | Python |
| **Source LOC** | ~6,994 across all repos (not counting v1 history) |
| **Source files** | ~50+ Python files across 3 sub-repos + pipeline |
| **Entry points** | `pipeline/pull-and-clean.py` |
| **Test files** | Yes — each sub-repo has tests/ (pytest) |
| **Dependencies** | Per-repo (requirements.txt, pyproject.toml) |
| **Structure** | `repos/credit_scoring/`, `repos/energy/`, `repos/NLP_CV_Classification/` — each with `src/`, `tests/`, `docs/`, `v1/history/` |
| **Code style** | Cleaned/restructured — typed Python, packages with `__init__.py`, modular |
| **Git status** | Has `.git/` — git repo |
| **Config** | `opencode.jsonc`, `AGENTS.md`, `.opencode/` |
| **Notable** | This is *itself* a cleaning pipeline. The repos inside have already been through superclean's cleaning process. Has real test suites (credit_scoring: 6 test files, energy: 3, NLP_CV: 2). The closest thing to a production-code project in the workspace. |

### Sub-repo Detail

| Repo | LOC (src) | Tests | Dependencies |
|------|-----------|-------|-------------|
| credit_scoring | ~2,500 | 6 test files | sklearn, pandas, numpy, imbalanced-learn |
| energy | ~2,200 | 3 test files | pandas, numpy, catboost, scipy |
| NLP_CV_Classification | ~2,000 | 2 test files | torch, transformers, sklearn, opencv-python |

## Project 4: project-0 — Agentic Development Blueprint

| Metric | Value |
|--------|-------|
| **Path** | `Active/project-0/` |
| **Purpose** | Meta-project — blueprint & templates for agentic development |
| **Language** | Python (scripts) + Markdown (blueprint) + Jinja2 (templates) |
| **Source LOC** | ~400 (scripts/) |
| **Source files** | 4 Python scripts + 7 blueprint docs + 12 Jinja templates + example hello-world |
| **Entry points** | `scripts/render.py`, `scripts/pimp-my-task.py`, `scripts/init.sh` / `scripts/init.ps1` |
| **Test files** | None |
| **Dependencies** | Dev dependencies only (`@kilocode/sdk` for OpenCode plugin) |
| **Structure** | `blueprint/` (philosophy docs), `templates/` (Jinja2 project templates), `scripts/` (utilities), `examples/hello-world/` |
| **Code style** | Template-driven, documentation-heavy |
| **Git status** | Has `.git/` — git repo |
| **Config** | `opencode.jsonc`, `AGENTS.md`, `.opencode/` |
| **Notable** | Blueprint/meta project — not application code. Primarily docs+Jinja templates for scaffolding new projects. The `render.py` script generates project scaffolds from templates. |

## Project 5: job-finder — Autonomous Job Application Pipeline

| Metric | Value |
|--------|-------|
| **Path** | `Active/job-finder/` |
| **Purpose** | Scrape job boards, score offers, prepare applications, submit |
| **Language** | Python |
| **Source LOC** | ~1,765 (src/ + tests/) |
| **Source files** | 12 source modules + 8 test files + Alembic migrations |
| **Entry point** | `src/cli/__init__.py` (Typer CLI) — exposes `job-finder` console command |
| **Test files** | **Yes** — 8 test files (pytest + pytest-cov + pytest-mock) |
| **Dependencies** | `requirements.txt` (SQLAlchemy, Alembic, Playwright, sentence-transformers, FAISS, scikit-learn, Streamlit, etc.) |
| **Structure** | `src/` (package: boards/, cli/, db/, models/), `tests/` (with fixtures/), `db/migrations/` |
| **Code style** | Modern Python — typed, packages, CLI framework (Typer), ORM (SQLAlchemy), migrations (Alembic) |
| **Git status** | Has `.git/` — git repo. Has `.coverage` data. |
| **Config** | `pyproject.toml`, `opencode.jsonc`, `AGENTS.md`, `.env.template` |
| **Notable** | Most professionally structured project. Has actual test coverage data. Alembic migrations for schema management. Typer CLI with `job-finder` entry point. Well-organized package layout. |

## Cross-Project Summary

| Project | Lang | LOC | Tests | Dependencies | Structure Quality |
|---------|------|-----|-------|-------------|-------------------|
| Blue Bet | Python | ~8,921 | None | pandas, openpyxl | Script-oriented, flat |
| GE_light | Python | ~4,431 | None | ollama, sentence-transformers, FAISS | Modular, well-organized |
| superclean | Python | ~6,994 | Yes (11 files) | sklearn, catboost, torch | Cleaned/restructured |
| project-0 | Python/MD | ~400 | None | None significant | Template/docs project |
| job-finder | Python | ~1,765 | Yes (8 files) | SQLAlchemy, Playwright, Streamlit | Professional, modern |
| **Total** | | **~22,511** | **19 test files** | | |
