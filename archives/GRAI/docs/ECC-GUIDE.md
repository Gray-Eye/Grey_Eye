# ECC (Everything Claude Code) — OpenCode Integration Guide

**Version:** 2.0.0 | **Installed:** 2026-06-15 | **Author:** Affaan Mustafa

ECC is an open-source (MIT) agent harness operating system with 211K+ GitHub stars, 64+ agents, 262+ skills, and cross-harness support for Claude Code, OpenCode, Codex, Cursor, Gemini, Zed, and more.

---

## 1. Installation Process

### Step 1: Install Node.js
Node.js v24.16.0 LTS was installed via `winget`:
```
winget install OpenJS.NodeJS.LTS
```

### Step 2: Install ECC npm package globally
```
npm install -g ecc-universal
```
Installs to: `%APPDATA%\npm\node_modules\ecc-universal\`

### Step 3: Run ECC installer for OpenCode target
```
npx ecc-install --target opencode --profile opencode
```
This copied commands, skills, plugins, prompts, tools, and MCP configs into the opencode home directory.

### Step 4: Create global opencode config
`~/.config/opencode/opencode.json` was created with absolute paths pointing to the installed ECC files, registering 26 agents, 26 commands, and 80+ skills.

---

## 2. File Structure

```
~/.config/opencode/
├── opencode.json              ← Global config (you edit this)
└── node_modules/              ← opencode-ai plugin deps

~/.opencode/
├── opencode.json              ← ECC reference config
├── commands/                  ← 80+ command template .md files
├── prompts/agents/            ← 25 agent prompt .txt files
├── skills/                    ← 80+ skill directories with SKILL.md
├── dist/                      ← Compiled plugin (JS)
├── plugins/                   ← Plugin TypeScript source
├── tools/                     ← Custom tool TypeScript source
├── scripts/                   ← Utility JS scripts
├── instructions/              ← INSTRUCTIONS.md
├── mcp-configs/               ← MCP server configs
└── ecc-install-state.json     ← Install tracking file
```

---

## 3. What's Available

### Plugin (loaded globally via `"plugin": ["ecc-universal"]`)
- **Hook events:** security scanning before tool execution, auto-formatting after edits, type-checking, console.log warnings, desktop notifications
- **Custom tools:** `run-tests`, `check-coverage`, `security-audit`, `format-code`, `lint-check`, `git-summary`

### Primary Modes

| Mode | Model | Purpose |
|---|---|---|
| **Plan** (`planner` agent) | `opencode/deepseek-v4-flash-free` | Planning, architecture, feature design |
| **Build** (`build` agent) | `opencode/big-pickle` | Primary coding, development work |

### Subagents

| Agent | Model | Purpose |
|---|---|---|
| `architect` | Opus | System design |
| `code-reviewer` | Opus | Code quality review |
| `security-reviewer` | Opus | Security analysis |
| `tdd-guide` | Opus | Test-driven development |
| `build-error-resolver` | Opus | Build/TS error fixes |
| `e2e-runner` | Opus | Playwright E2E tests |
| `doc-updater` | Opus | Documentation |
| `refactor-cleaner` | Opus | Dead code cleanup |
| `go-reviewer` | Opus | Go code review |
| `go-build-resolver` | Opus | Go build errors |
| `database-reviewer` | Opus | PostgreSQL/Supabase |
| `cpp-reviewer` | Opus | C++ code review |
| `cpp-build-resolver` | Opus | C++ build errors |
| `java-reviewer` | Opus | Java/Spring Boot |
| `java-build-resolver` | Opus | Java build errors |
| `kotlin-reviewer` | Opus | Kotlin/Android |
| `kotlin-build-resolver` | Opus | Kotlin build errors |
| `python-reviewer` | Opus | Python code review |
| `php-reviewer` | Opus | PHP code review |
| `rust-reviewer` | Opus | Rust code review |
| `rust-build-resolver` | Opus | Rust build errors |
| `docs-lookup` | Sonnet | Documentation lookup (MCP) |
| `harness-optimizer` | Sonnet | Harness config optimization |
| `loop-operator` | Sonnet | Autonomous agent loops |

### 26 Slash Commands

| Command | Delegates To | Purpose |
|---|---|---|
| `/plan` | planner | Implementation plan |
| `/tdd` | tdd-guide | TDD workflow |
| `/code-review` | code-reviewer | Code review |
| `/security` | security-reviewer | Security review |
| `/build-fix` | build-error-resolver | Fix build errors |
| `/e2e` | e2e-runner | E2E tests |
| `/refactor-clean` | refactor-cleaner | Dead code cleanup |
| `/orchestrate` | planner | Multi-agent orchestration |
| `/learn` | — | Extract patterns |
| `/checkpoint` | — | Save progress |
| `/verify` | — | Verification loop |
| `/eval` | — | Evaluation |
| `/update-docs` | doc-updater | Update docs |
| `/update-codemaps` | doc-updater | Update codemaps |
| `/test-coverage` | tdd-guide | Coverage analysis |
| `/setup-pm` | — | Package manager config |
| `/go-review` | go-reviewer | Go code review |
| `/go-test` | tdd-guide | Go TDD |
| `/go-build` | go-build-resolver | Go build fix |
| `/skill-create` | — | Generate skills |
| `/instinct-status` | — | View instincts |
| `/instinct-import` | — | Import instincts |
| `/instinct-export` | — | Export instincts |
| `/evolve` | — | Cluster instincts |
| `/promote` | — | Promote to global |
| `/projects` | — | List projects |

### 80+ Skills (loaded via `skills.paths`)

Core skills auto-loaded in `instructions`:
- tdd-workflow, security-review, verification-loop, eval-harness, strategic-compact, e2e-testing, error-handling, api-design
- Plus 70+ more available at `~/.opencode/skills/` (coding-standards, continuous-learning, deep-research, brand-voice, content-engine, seo, docker-patterns, deployment-patterns, and many more)

---

## 4. Shell Setup

To make `opencode` available in every Git Bash session without manual `export`, the following files were created:

**`~/.bashrc`** — contains the PATH export:
```bash
export PATH=/C/Users/gui/.opencode/bin:$PATH
```

**`~/.bash_profile`** — sources `~/.bashrc` for login shells:
```bash
if [ -f ~/.bashrc ]; then
  source ~/.bashrc
fi
```

Git Bash starts as a login shell — it reads `~/.bash_profile`, which loads `~/.bashrc`, which sets `PATH`. Every new terminal gets `opencode` on `PATH` automatically.

---

## 5. How to Use

### In any OpenCode session:
```
/plan "Build a user authentication system"
/tdd "Write tests for the API endpoints"
/code-review "Review my latest changes"
/security "Scan for vulnerabilities"
```

### Daily workflow (recommended):

```
1. /plan <feature>      ← break down complex work before coding
2. Implement            ← work through Next_build.md tasks
3. /code-review         ← review changes after implementation
4. /verify              ← verify build/lint/tests before commit
5. /learn               ← extract patterns at session end
```

### ECC skills are context-aware:
- `@tdd-workflow` — enforced TDD methodology
- `@verification-loop` — checkpoint-driven verification
- `@strategic-compact` — intelligent context window management

---

## 6. How to Customize

### Global config (`~/.config/opencode/opencode.json`)

Edit this file to enable/disable agents and commands globally:

```json
// Disable an agent you don't need:
"agent": {
  "go-reviewer": { "disable": true },
  "rust-build-resolver": { "disable": true }
}
```

### Per-project override

In any project's `opencode.json`, your project settings deep-merge over global. For example, add project-specific skills:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": [
    "skills/my-project-skill/SKILL.md"
  ]
}
```

Override an agent's model or permissions:
```json
{
  "agent": {
    "planner": {
      "model": "anthropic/claude-sonnet-4-5",
      "permission": { "edit": "deny" }
    }
  }
}
```

### Blue Bet example (`Documents/Grey Eye/Active/Blue Bet/opencode.jsonc`)

The existing project config has its own `instructions` (AGENTS.md, knowledge.md, Next_build.md) and custom commands (context, pipeline, explore). Model settings were removed from the project config so it inherits `big-pickle` (build) and `deepseek-v4-flash-free` (planner) from global:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "instructions": [
    "AGENTS.md",
    "docs/knowledge.md",
    "docs/agent/Next_build.md"
  ],
  "commands": {
    "context": { "description": "Generate dataframe context files" },
    "pipeline": { "description": "Run full player data pipeline" },
    "explore":  { "description": "Open exploration notebook" }
  }
}
```

---

## 7. Project Config Architecture

### File resolution chain (loaded top-to-bottom, merged):

```
Global config (always loaded)
  └── ~/.config/opencode/opencode.json
        • Models (opencode/big-pickle for build, opencode/deepseek-v4-flash-free for planner)
        • Agent definitions (26 agents)
        • Skill paths (80+ skills in ~/.opencode/skills/)
        • Command definitions (26 slash commands)

Project config (nearest opencode.json[c] from cwd, deep-merged into global)
  └── <project>/opencode.json[c]
        • Project-specific instructions
        • Project-specific commands
        • Permission overrides

Project context (loaded via config's instructions array)
  ├── AGENTS.md         ← project identity, rules, conventions
  ├── Next_build.md     ← current task queue (work one task at a time)
  └── Additional docs   ← knowledge, domain rules, blueprints
```

### Merge rules:
- **Objects** are deep-merged (project keys extend global)
- **Arrays** are replaced, not merged — project arrays replace global arrays
- **Unknown keys** are rejected with `ConfigInvalidError`

### Bash startup:
```
~/.bash_profile → sources ~/.bashrc → export PATH includes ~/.opencode/bin
```

---

## 8. Related Files

| File | Purpose |
|---|---|
| `~/.config/opencode/opencode.json` | Global config (edit to customize) |
| `~/.opencode/opencode.json` | ECC reference config (read-only reference) |
| `~/.opencode/commands/*.md` | Command templates |
| `~/.opencode/prompts/agents/*.txt` | Agent system prompts |
| `~/.opencode/skills/*/SKILL.md` | Skill definitions |
| `~/.opencode/mcp-configs/mcp-servers.json` | MCP server configurations |
| `%APPDATA%\npm\node_modules\ecc-universal\` | npm package (plugin source) |
| `~/.opencode/ecc-install-state.json` | ECC install tracking |

---

## 9. Uninstalling / Resetting

To remove ECC:

```bash
# Remove plugin from global config
# Edit ~/.config/opencode/opencode.json and remove "plugin": ["ecc-universal"]

# Uninstall via ECC
npx ecc-install uninstall --target opencode

# Remove npm package globally
npm remove -g ecc-universal
```

---

## 10. Updating

ECC v2.0.0 is installed. To update when new versions ship:

```bash
npm update -g ecc-universal
npx ecc-install --target opencode --profile opencode
```

The install-state tracks what was installed, so updates are incremental.
