#!/usr/bin/env python3
"""Verify the Grey Eye environment against the rules the documents state.

Read-only. Exits 0 when every check passes, 1 otherwise.
Warnings do not fail the run; they name a decision that belongs to the owner.

Covers what ADR-001, ADR-002, ADR-005, the project template and GOVERNANCE.md
promise:
  - the TOP1 root holds its required entries, and no retired folder
  - `task\\` holds `working\\`, `task-completed\\` and `backlog.md`, and no
    `working\\` or `task-completed\\` sits at the root any more
  - every TOP2 project is named `GE_<Name>` and holds its four administration
    files, and no project owns a task folder
  - a tool folder carries a README, never an AGENTS.md or a nested .git
  - GE_Fly splits `liftoff\\` from `mecha\\`; GE_School groups its content under
    `Geodata\\` and holds its five empty folders
  - no AGENTS.md survives anywhere under archive\\ (rule 8)
  - the root .gitignore still excludes the denied paths

Usage:
    python scripts/verify_environment.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_ROOT = [
    "AGENTS.md",
    "GOVERNANCE.md",
    "NEXT_BUILD.txt",
    "opencode.jsonc",
    ".gitignore",
    "docs",
    "governance",
    "projects",
    "task",
    "archive",
    "scripts",
    "backups",
]

# Present before 2026-11-26, retired by ADR-005 or earlier.
FORBIDDEN_ROOT = [
    "Farm",
    "Fly",
    "School",
    "Default Project",
    "PREVIOUS",
    "Repos",
    "Active",
    "Content",
    "working",
    "task-completed",
]

PROJECT_FILES = ["AGENTS.md", "README.md", "NEXT_BUILD.md", ".gitignore"]

PROJECT_FORBIDDEN = ["task", "working", "task-completed"]

TASK_FILES = ["backlog.md"]
TASK_WORKING_FILES = ["README.md", "_TEMPLATE.md"]

# A tool folder: required files, and anything it must never contain.
TOOL_FOLDERS = {
    "projects/GE_School/GeoData/QGIS": {
        "files": ["README.md", "NOTES.md", "start/SPEC.md",
                  "start/qgis_to_excel.py", "start/qgis_to_excel.cpp"],
        "forbidden": ["AGENTS.md", ".git"],
    },
}

# Folders the refinement created or moved. A missing one means the move did not
# finish, not that the project is wrong.
EXPECTED_FOLDERS = [
    "task/working/handoff",
    "task/task-completed",
    "projects/GE_Brain/GE_Light",
    "projects/GE_Fly/liftoff",
    "projects/GE_Fly/liftoff/draft",
    "projects/GE_Fly/liftoff/dev",
    "projects/GE_Fly/liftoff/valid",
    "projects/GE_Fly/liftoff/data",
    "projects/GE_Fly/mecha",
    "projects/GE_School/GeoData",
    "projects/GE_School/GeoData/Prepa",
    "projects/GE_School/UTC",
    "projects/GE_School/INSA",
    "projects/GE_School/Math",
    "projects/GE_School/AI",
    "projects/GE_School/Info",
]

GITIGNORE_ENTRIES = ["memory/", "backups/"]

failures: list[str] = []
warnings: list[str] = []


def ok(message: str) -> None:
    print(f"  [ok]   {message}")


def fail(message: str) -> None:
    failures.append(message)
    print(f"  [FAIL] {message}")


def warn(message: str) -> None:
    warnings.append(message)
    print(f"  [warn] {message}")


def check_root() -> None:
    print("TOP1 root")
    for name in REQUIRED_ROOT:
        (ok if (ROOT / name).exists() else fail)(f"required entry present: {name}")
    for name in FORBIDDEN_ROOT:
        if (ROOT / name).exists():
            fail(f"retired or legacy folder at the root: {name}")
    # Rule 1: an agent may not create it, so its absence is the owner's decision.
    if (ROOT / "memory").exists():
        ok("memory\\ present, reserved")
    else:
        warn("memory\\ absent — reserved for the companion; rule 1 forbids an agent creating it")


def check_task() -> None:
    print("Task records")
    task = ROOT / "task"
    if not task.is_dir():
        fail("task\\ is missing")
        return
    for name in TASK_FILES:
        (ok if (task / name).is_file() else fail)(f"task\\{name} present")
    working = task / "working"
    if not working.is_dir():
        fail("task\\working\\ is missing")
    else:
        for name in TASK_WORKING_FILES:
            (ok if (working / name).is_file() else fail)(f"task\\working\\{name} present")
        tasks = sorted(p.name for p in working.iterdir() if p.is_dir() and p.name.startswith("task"))
        (ok if tasks else fail)(f"one folder per massive task: {', '.join(tasks) or 'none'}")
    completed = task / "task-completed"
    if not completed.is_dir():
        fail("task\\task-completed\\ is missing")
    else:
        entries = [p for p in completed.iterdir() if p.suffix == ".txt"]
        (ok if entries else fail)(f"{len(entries)} closed entries")


def check_projects() -> None:
    print("TOP2 projects")
    projects_dir = ROOT / "projects"
    if not projects_dir.is_dir():
        fail("projects\\ is missing")
        return
    found = sorted(p.name for p in projects_dir.iterdir() if p.is_dir())
    if not found:
        fail("projects\\ is empty")
        return
    ok(f"projects present: {', '.join(found)}")
    for name in found:
        project = projects_dir / name
        if not name.startswith("GE_"):
            fail(f"project not named GE_<Name>: {name}")
        missing = [f for f in PROJECT_FILES if not (project / f).is_file()]
        if missing:
            fail(f"{name}: missing {', '.join(missing)}")
        else:
            ok(f"{name}: four administration files present")
        for forbidden in PROJECT_FORBIDDEN:
            if (project / forbidden).exists():
                fail(f"{name}: owns a {forbidden}\\ folder (task records live at TOP1)")


def check_folders() -> None:
    print("Expected folders (ADR-005)")
    for rel in EXPECTED_FOLDERS:
        (ok if (ROOT / rel).is_dir() else fail)(f"{rel}")


def check_tool_folders() -> None:
    print("Tool folders (rule 7)")
    for rel, spec in TOOL_FOLDERS.items():
        tool = ROOT / rel
        if not tool.is_dir():
            fail(f"tool folder missing: {rel}")
            continue
        missing = [f for f in spec["files"] if not (tool / f).is_file()]
        if missing:
            fail(f"{rel}: missing {', '.join(missing)}")
        else:
            ok(f"{rel}: README, module and SPEC present")
        for forbidden in spec["forbidden"]:
            if (tool / forbidden).exists():
                kind = "a nested .git" if forbidden == ".git" else forbidden
                fail(f"{rel}: contains {kind} — a tool is not a project")


def check_archive() -> None:
    print("Archive (rule 8)")
    archive = ROOT / "archive"
    if not archive.exists():
        fail("archive\\ is missing")
        return
    offenders = [p for p in archive.rglob("AGENTS.md") if p.is_file()]
    if offenders:
        for p in offenders:
            fail(f"AGENTS.md would inject into a session: {p.relative_to(ROOT)}")
    else:
        ok("no AGENTS.md under archive\\ — old ones are AGENTS.previous.md")
    ok(f"archive versions: {', '.join(sorted(p.name for p in archive.iterdir() if p.is_dir()))}")


def check_gitignore() -> None:
    print("Root .gitignore")
    path = ROOT / ".gitignore"
    if not path.is_file():
        fail(".gitignore is missing")
        return
    lines = {line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines()}
    for entry in GITIGNORE_ENTRIES:
        (ok if entry in lines else fail)(f"excludes {entry}")
    for entry in ("secrets.env", "*.key", "*.pem"):
        (ok if entry in lines else fail)(f"excludes {entry}")
    if any(line.rstrip("/") == "Content" for line in lines):
        fail(".gitignore still mentions Content\\ — retired, remove the rule")


def main() -> int:
    print(f"Grey Eye environment — {ROOT}\n")
    check_root()
    print()
    check_task()
    print()
    check_projects()
    print()
    check_folders()
    print()
    check_tool_folders()
    print()
    check_archive()
    print()
    check_gitignore()
    print()
    if warnings:
        print(f"WARNINGS: {len(warnings)} — owner's decision, not a defect")
    if failures:
        print(f"RESULT: {len(failures)} check(s) failed")
        return 1
    print("RESULT: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
