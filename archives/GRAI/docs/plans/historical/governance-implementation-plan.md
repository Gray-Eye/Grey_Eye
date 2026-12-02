# Implementation Plan: Backlog User-Story Conversion + Governance Folder

## Overview

Two independent workspace-governance tasks:
1. Convert the 15-entry `BACKLOG.md` to user-story format
2. Create `Active/governance/` with ADR template, proposal template, and seed ADR

## Task 1: Backlog → User Stories

### Step 1.1: Create workspace-level task-completed template (`Active/docs/task-completed/TEMPLATE.md`)
New template mirroring superclean's format, adding:
- `# User Story:` line at top
- `## User Story` section with Role / Action / Benefit

### Step 1.2: Update superclean's local template to match
Add `# User Story:` field and reference to workspace master.

### Step 1.3: Update `update-backlog.py` to generate user-story summaries
- Check for `# User Story:` line (preferred source)
- Fallback: construct from Actor + 1-line: `"As a {actor}, I want {verb_phrase}"`

### Step 1.4: Regenerate BACKLOG.md
Run script; verify user-story format.

## Task 2: Create `governance/` Folder

### Step 2.1: Create `Active/governance/` directory

### Step 2.2: Create `ADR-template.md`
Sections: Status, Date, Context, Decision, Alternatives Considered, Consequences, Compliance

### Step 2.3: Create `proposal-template.md`
Sections: Scope, Problem, Proposed Solution, Affected Projects, Impact Analysis, Decision

### Step 2.4: Create `ADR-001-workspace-layer-protocol.md`
Seed ADR documenting the three-layer architecture (Layer 0/1/2).

## Success Criteria

### Task 1
- [ ] `Active/docs/task-completed/TEMPLATE.md` exists with `# User Story:` field
- [ ] All 15 BACKLOG.md entries have user-story-format Summaries
- [ ] `update-backlog.py` reads `# User Story:` from entries, falls back to constructing from Actor + 1-line
- [ ] Regenerated BACKLOG.md preserves user-story format
- [ ] superclean's TEMPLATE.md references workspace master

### Task 2
- [ ] `Active/governance/` exists
- [ ] `ADR-template.md` with all sections
- [ ] `proposal-template.md` with all sections
- [ ] `ADR-001-workspace-layer-protocol.md` documents three-layer architecture

## Execution Order

```
[Parallel]
Track 1 ─── Step 1.1 ──→ Step 1.2 ──→ Step 1.3 ──→ Step 1.4
Track 2 ─── Step 2.1 ──→ Step 2.2/2.3 ──→ Step 2.4

[Then]
──→ Update Next_build.txt ──→ Write task logs
```
