# ADR-001: Three-Layer Workspace Architecture

**Status:** Accepted
**Date:** 2026-06-18

**Context:**
Agents arriving in the Grey Eye workspace had no structured navigation. The single AGENTS.md mixed user identity, workspace brief, and project details. Auto-loading was unpredictable. Agents asked different questions depending on which files happened to be read first.

**Decision:**
Adopt a three-layer architecture:
- Layer 0 (`~/.opencode/AGENTS.md`) — Always-loaded identity, project map, cross-project conventions
- Layer 1 (`Active/AGENTS.md`) — Workspace arrival brief, session protocol, user-level tasks
- Layer 2 (`<project>/AGENTS.md` + `next_build.md`) — Project-specific identity, rules, and task queue
- Arrival protocol: agent reads `Next_build.txt` → asks one context question → loads the right layer

**Alternatives Considered:**
- Single monolithic AGENTS.md — rejected: too large, mixed concerns
- opencode.jsonc auto-loading all layers — rejected: contradicts manual-but-easy design principle
- No hierarchy, let agents discover — rejected: inconsistent onboarding

**Consequences:**
- Positive: Clear agent arrival protocol; layered concerns; easy to extend with new projects
- Negative: Manual context loading requires one user interaction per session
- Mitigation: The "one question" pattern is lightweight and documented in Layer 0

**Compliance:**
The arrival protocol is enforced in Layer 0 AGENTS.md (auto-loaded every session). Layer 1 provides fallback details. Layer 2 files are optional per project.
