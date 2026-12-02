# Ponytail Capabilities & Behavior Analysis

## What Is Ponytail?

Ponytail is **not** a code generator, template engine, transpiler, linter, or CLI tool. It is an **AI agent behavior ruleset** — a skill/plugin for AI coding assistants (Claude Code, Codex, Cursor, Windsurf, Cline, GitHub Copilot, OpenCode, Gemini CLI, Antigravity, Kiro, Aider, pi) that modifies how the agent writes code.

It encodes the persona of a "lazy senior developer" who writes the minimum code that works.

## Language & Implementation

- **Primary language**: JavaScript (Node.js hooks, plugin, config resolver) + Markdown (skill definitions, rulesets)
- **Config files**: JSON (opencode.json, config), TOML (command definitions), MJS (OpenCode plugin)
- **Shell**: Bash/PS1 (statusline scripts)
- **No compiled binaries, no runtime dependencies beyond Node.js**

## How It Works — The Ladder

Ponytail injects a decision ladder that the agent checks **before writing code**:

```
1. Does this need to exist?          → YAGNI — skip it
2. Standard library does it?         → use it
3. Native platform feature covers?   → <input type="date"> over picker lib
4. Already-installed dependency?     → use it, never add new deps
5. Can it be one line?               → one line
6. Only then: minimum that works
```

## Intensity Levels

| Level | Behavior |
|-------|----------|
| `lite` | Build what's asked, name lazier alternative in one line |
| `full` (default) | Ladder enforced — stdlib & native first, shortest diff |
| `ultra` | YAGNI extremist — deletion before addition, challenge requirements |
| `off` | Ponytail disabled |

## Commands

| Command | Function |
|---------|----------|
| `/ponytail [lite\|full\|ultra\|off]` | Set intensity level |
| `/ponytail-review` | Review current diff for over-engineering |
| `/ponytail-audit` | Audit whole repo for over-engineering |
| `/ponytail-debt` | Track `ponytail:` shortcut comments as a debt ledger |
| `/ponytail-help` | Quick reference |

## Distribution Format

- **Skills**: Markdown files in `skills/` directory (5 skills: ponytail, ponytail-review, ponytail-audit, ponytail-debt, ponytail-help)
- **Hooks**: JavaScript lifecycle hooks in `hooks/` (activation, config, instructions, mode tracking, runtime)
- **Commands**: TOML command definitions in `commands/`
- **Agent instructions**: `AGENTS.md` at repo root — works as always-on rules for agents that read it
- **Plugin adapters**: Per-agent adapters in `.claude-plugin/`, `.codex-plugin/`, `.opencode/plugins/`, `pi-extension/`, `.cursor/rules/`, etc.
- **OpenCode plugin**: `.mjs` file that injects ruleset every turn via `experimental.chat.system.transform`

## Key Rules Enforced

- No unrequested abstractions (interface with 1 impl, factory for 1 product)
- No boilerplate, no scaffolding "for later"
- Deletion over addition, boring over clever
- Fewest files possible, shortest working diff
- Mark intentional simplifications with `ponytail:` comments
- Non-trivial logic leaves ONE runnable check (assert-based, no frameworks)
- Never compromise: input validation, data-loss error handling, security, accessibility, hardware calibration

## What Ponytail *Does Not* Do

- Does not transform existing code (no transpilation, no refactoring engine)
- Does not generate code from templates
- Does not lint or format existing code
- Does not have its own CLI (only agent-internal commands)
- Does not parse or analyze files (except git diff for review commands)
- Does not produce output files

## How "Rebuild with Ponytail" Works

"Rebuilding code with ponytail" means: **feeding the same requirements/specs to an AI agent running ponytail mode, obtaining equivalent functionality in dramatically fewer lines of code.** The agent applies the ladder to each piece of functionality, resulting in shorter, simpler code that uses stdlib/native features instead of custom implementations.

The original code serves as the *specification* of what the system must do. The ponytail-driven rewrite produces a functionally equivalent but minimal implementation.
