"""OpenCode to GE Bridge

Reads task-completed/ entries and OpenCode session artifacts,
formats as structured JSON, and writes to GE's knowledge_artificial channel.

Usage:
    python scripts/opencode_bridge.py                        # Read all task-completed and update
    python scripts/opencode_bridge.py --file <path>           # Read a single file
    python scripts/opencode_bridge.py --watch                 # (future) watch for new files
"""

import argparse
import glob
import json
import os
import re
import sys
import time

PARENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASK_COMPLETED_DIR = os.path.join(PARENT, "task-completed")
KNOWLEDGE_ARTIFICIAL_DIR = os.path.join(
    PARENT, "Repos", "GE_light", "data", "knowledge_artificial"
)


def parse_task_completed(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    filename = os.path.basename(filepath)
    session_id = re.sub(r"\.md$", "", filename)

    one_line = ""
    what_section = ""
    decisions = []
    files_changed = []

    lines = content.split("\n")
    current_section = None

    for line in lines:
        if line.startswith("# 1-line:"):
            one_line = line.replace("# 1-line:", "").strip()
        elif line.startswith("## What"):
            current_section = "what"
        elif line.startswith("## Decisions"):
            current_section = "decisions"
        elif line.startswith("## Next"):
            current_section = None
        elif line.startswith("## Files"):
            current_section = "files"
        elif line.startswith("## "):
            current_section = None
        elif current_section == "what" and line.strip():
            what_section += line + "\n"
        elif current_section == "decisions" and line.strip():
            decisions.append(line.strip().lstrip("- "))
        elif current_section == "files" and line.strip():
            files_changed.append(line.strip().lstrip("- "))

    return {
        "session_id": session_id,
        "one_line": one_line,
        "content": content,
        "what": what_section.strip(),
        "decisions": decisions,
        "files_changed": files_changed,
    }


_AGENT_OVERRIDE = ""
_PROJECT_OVERRIDE = ""

def set_overrides(agent="", project=""):
    global _AGENT_OVERRIDE, _PROJECT_OVERRIDE
    if agent:
        _AGENT_OVERRIDE = agent
    if project:
        _PROJECT_OVERRIDE = project


def _parse_agent_from_content(content):
    m = re.search(r"## Agent\s*\n(.+)", content)
    if m:
        return m.group(1).strip()
    m = re.search(r"Agent:\s*(.+)", content)
    if m:
        return m.group(1).strip()
    return ""


def _parse_project_from_path(filepath):
    parts = filepath.replace("\\", "/").split("/")
    # If file is within a project directory like Repos/<project>/task-completed/
    repos_idx = None
    for i, p in enumerate(parts):
        if p == "Repos" and i + 1 < len(parts):
            repos_idx = i
            break
    if repos_idx is not None and repos_idx + 1 < len(parts):
        return parts[repos_idx + 1]
    return ""


def format_for_ge(parsed, source_file):
    agent = _AGENT_OVERRIDE or _parse_agent_from_content(parsed["content"]) or "unknown"
    project = _PROJECT_OVERRIDE or _parse_project_from_path(source_file) or "workspace"
    return {
        "source": "opencode",
        "session_id": parsed["session_id"],
        "type": "task_completed",
        "agent": agent,
        "project": project,
        "timestamp": os.path.getmtime(source_file),
        "content": parsed["content"],
        "tags": ["opencode", "task-completed"],
        "one_line": parsed["one_line"],
        "decisions": parsed["decisions"],
        "files_changed": parsed["files_changed"],
    }


def write_to_knowledge_artificial(entries):
    os.makedirs(KNOWLEDGE_ARTIFICIAL_DIR, exist_ok=True)

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    outfile = os.path.join(KNOWLEDGE_ARTIFICIAL_DIR, f"opencode_bridge_{timestamp}.json")

    with open(outfile, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)

    print(f"Wrote {len(entries)} entries to {outfile}")
    return outfile


def main():
    parser = argparse.ArgumentParser(description="OpenCode to GE Bridge")
    parser.add_argument("--file", help="Single task-completed file to process")
    parser.add_argument("--agent", default="", help="Agent name override")
    parser.add_argument("--project", default="", help="Project name override")
    args = parser.parse_args()
    set_overrides(agent=args.agent, project=args.project)

    if args.file:
        filepath = os.path.abspath(args.file)
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}", file=sys.stderr)
            sys.exit(1)
        files_to_process = [filepath]
    else:
        pattern = os.path.join(TASK_COMPLETED_DIR, "*.md")
        files_to_process = sorted(glob.glob(pattern))

    if not files_to_process:
        print("No task-completed files found.")
        sys.exit(0)

    entries = []
    for fp in files_to_process:
        try:
            parsed = parse_task_completed(fp)
            entry = format_for_ge(parsed, fp)
            entries.append(entry)
            print(f"  [OK] {os.path.basename(fp)}") if parsed["one_line"] else print(f"  [~] {os.path.basename(fp)} (no 1-line)")
        except Exception as e:
            print(f"  [ERR] {os.path.basename(fp)}: {e}")

    if entries:
        write_to_knowledge_artificial(entries)
        print(f"\nTotal: {len(entries)} entries bridged to GE knowledge_artificial")
        print(f"Next: Run `python scripts/index_knowledge_artificial.py` to rebuild FAISS index")
    else:
        print("No entries to bridge.")


if __name__ == "__main__":
    main()
