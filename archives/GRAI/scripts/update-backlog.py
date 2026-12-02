import re
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).parent.resolve()
ROOT = HERE.parent.resolve()
GREY_EYE = ROOT.parent.resolve()
ARCHIVES = GREY_EYE / "Archives"
BACKLOG = ROOT / "docs" / "BACKLOG.md"
SKIP_FILES = {"TEMPLATE.md"}
EXCLUDE_PREFIXES = {"ponytails/"}

TABLE_HEADER = "| # | Date | What & Why | Project | Tag | Stats | Key Decision |\n|---|------|-----------|---------|-----|-------|-------------|\n"
COL_LIMITS = {"what_why": 220, "tag": 15, "stats": 50, "key_decision": 50}

SECTION_ALIASES = {
    "decisions": ["Decisions", "Key Decisions", "Decision"],
    "changes": ["Changes", "Changes Made", "Changes Made:"],
    "task": ["Task", "What", "Goal", "Objectives", "Session Summary"],
}

TAG_ORDER = ["compaction", "audit", "feat", "refactor", "fix", "docs", "infra", "chore"]
TAG_KEYWORDS = {
    "feat": ["created", "built", "added", "integrated", "implemented", "new", "scaffolded", "initialized", "established", "established"],
    "refactor": ["refactored", "restructured", "rewrote", "replaced", "extracted", "simplified", "reduced", "migrated", "promoted", "converted", "cleaned", "consolidated"],
    "fix": ["fixed", "bug", "patched", "corrected", "resolved"],
    "docs": ["documented", "documentation", "readme", "docs update"],
    "chore": ["cleanup", "removed", "deleted", "archived", "pruned", "tidied"],
    "infra": ["configured", "setup", "pipeline", "deployed", "installed", "provisioned", "backup"],
    "compaction": ["compaction report", "session boundary", "checkpoint"],
    "audit": ["audited", "reviewed", "analyzed", "inventoried", "scanned"],
}


def truncate(text: str, max_chars: int) -> str:
    stripped = re.sub(r"[`*_~]", "", text or "")
    if len(stripped) <= max_chars:
        return stripped
    return stripped[: max_chars - 1] + "…"


def extract_1line(text: str) -> str | None:
    for prefix in ("# 1-line:", "# Task:"):
        for line in text.splitlines():
            if line.startswith(prefix):
                return line.removeprefix(prefix).strip()
    return None


def extract_section(text: str, aliases: list[str]) -> str | None:
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        for alias in aliases:
            stripped = line.strip()
            if re.match(rf"^##\s+{re.escape(alias)}\s*$", stripped, re.IGNORECASE):
                start = i + 1
                break
        if start is not None:
            break
    if start is None:
        return None
    end = len(lines)
    for i in range(start, len(lines)):
        if re.match(r"^##\s", lines[i]) and i > start:
            end = i
            break
    chunk = lines[start:end]
    while chunk and not chunk[0].strip():
        chunk.pop(0)
    while chunk and not chunk[-1].strip():
        chunk.pop()
    return "\n".join(chunk) if chunk else None


def extract_what_why(text: str) -> str:
    """~25 word natural description: what was done, key numbers, why."""
    lines = text.splitlines()

    # Compaction reports: pull from Session Summary section
    if lines and lines[0].startswith("# Compaction Report"):
        summary_sec = extract_section(text, ["Session Summary"])
        if summary_sec:
            tasks = []
            for line in summary_sec.splitlines():
                s = line.strip()
                if s.startswith("**Goal:**"):
                    goal = s.removeprefix("**Goal:**").strip()
                    # Get just the first sentence of the goal
                    goal_short = goal.split(".")[0].strip()
                    tasks.append(goal_short)
            if tasks:
                combined = ". ".join(tasks)
                if len(combined.split()) >= 3:
                    return truncate(combined, COL_LIMITS["what_why"])
        base = lines[0].strip("# ").strip()
    else:
        base = extract_1line(text)

    if not base:
        base = "(no summary)"

    # If already rich (>=12 words), use as-is
    if len(base.split()) >= 12:
        return truncate(base, COL_LIMITS["what_why"])

    # Enrich from task/goal section
    task_sec = extract_section(text, SECTION_ALIASES["task"])
    if task_sec:
        for line in task_sec.splitlines():
            s = line.strip()
            if not s or s.startswith(("- ", "* ", "|", "#", "**")) or re.match(r"^\d+[\.\)]", s):
                continue
            if len(s.split()) >= 5:
                combined = f"{base}. {s}"
                return truncate(combined, COL_LIMITS["what_why"])

    return truncate(base, COL_LIMITS["what_why"])


def infer_tag(text: str) -> str:
    """Infer tag from content. Checks strongest signal first."""
    first_line = text.splitlines()[0] if text.splitlines() else ""

    # Compaction reports
    if first_line.startswith("# Compaction Report"):
        return "compaction"

    low = text.lower()

    # Scan ordered tag keywords — return first match
    for line in text.splitlines()[:10]:
        l = line.strip().lower()
        if l.startswith("# 1-line:"):
            first_words = l.split()[:6]
            for tag in TAG_ORDER:
                for kw in TAG_KEYWORDS[tag]:
                    if any(fw.startswith(kw) for fw in first_words):
                        return tag
            break

    # Fallback: scan whole text for section-level indicators
    if "## Changes" in text or "## Goal" in text:
        for tag in TAG_ORDER:
            for kw in TAG_KEYWORDS[tag]:
                if kw in low:
                    return tag

    return "chore"


def extract_stats(text: str, what_why: str = "") -> str:
    """Extract key metrics: numbers, percentages, counts.
    Scans the what_why text first (avoiding false positives from deep file body).
    """
    parts = []
    prio = what_why.lower() if what_why else ""
    full = text.lower()

    source = prio  # Prioritize the enriched summary (fewer false positives)
    if not source:
        source = full

    # Fractions like 15/15, 8/8 (highest priority — always meaningful)
    fractions = re.findall(r"(\d+)/(\d+)", source)
    if fractions:
        f = fractions[0]
        parts.append(f"{f[0]}/{f[1]}")

    # Nodes + edges (graph data)
    nodes = re.findall(r"(\d+)\s*nodes?", source)
    edges = re.findall(r"(\d+)\s*edges?", source)
    if nodes and edges and not parts:
        parts = [f"{nodes[0]}n {edges[0]}e"]

    # LOC patterns: "X→Y" or "X LOC"
    loc_m = re.findall(r"(\d[\d,]*)\s*(?:→|->|to)\s*(\d[\d,]*)", source)
    if loc_m and not parts:
        loc_str = f"{loc_m[0][0]}→{loc_m[0][1]}"
        parts.append(loc_str)
    if not parts:
        loc = re.findall(r"(\d+)\s*loc", source)
        if loc:
            parts.append(f"{loc[0]} LOC")

    # Percentages — only from what_why to avoid false positives
    pct = re.findall(r"(\d+)%", prio) if prio else []
    if pct and not parts:
        parts.append(f"{pct[0]}%")

    # Test coverage patterns: "X% coverage" from full text
    if not parts:
        cov = re.findall(r"(\d+)%\s*coverage", full)
        if cov:
            parts.append(f"{cov[0]}% coverage")

    # Files count
    files = re.findall(r"(\d+)\s*files?", source)
    if files and not parts:
        parts.append(f"{files[0]} files")

    # Functions
    funcs = re.findall(r"(\d+)\s*functions?", source)
    if funcs and not parts:
        parts.append(f"{funcs[0]} fns")

    # Fallback: compaction entries — look for entries count in full text
    if not parts:
        entries_m = re.findall(r"(\d+)\s*entries?", full)
        if entries_m:
            parts.append(f"{entries_m[0]} items")

    result = ", ".join(parts[:2]) if parts else "—"
    return truncate(result, COL_LIMITS["stats"])


def extract_key_decision(text: str) -> str:
    """Extract single most important decision in 2-5 words."""
    decisions_sec = extract_section(text, SECTION_ALIASES["decisions"])
    if not decisions_sec:
        return "—"

    best = None
    for line in decisions_sec.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        # Extract content from numbered or bullet list
        if re.match(r"^\d+[\.\)]\s", stripped):
            content = re.sub(r"^\d+[\.\)]\s+", "", stripped)
        elif stripped.startswith("- ") or stripped.startswith("* "):
            content = stripped[2:]
        else:
            continue

        if len(content) < 8 or any(kw in content.lower() for kw in ["see ", "refer to", "same as", "n/a", "unchanged"]):
            continue

        # Priority 1: Bold text — explicitly important
        bold_m = re.search(r"\*\*(.+?)\*\*", content)
        if bold_m:
            choice = bold_m.group(1).strip()
            if choice and len(choice) >= 3:
                return truncate(choice, COL_LIMITS["key_decision"])

        # Priority 2: Contrast pattern — capture CHOSEN approach (before the "over/instead of")
        contrast_m = re.search(r"(.+?)\s+(?:over|instead of|rather than)\s+.+?(?:$|[,.])", content, re.IGNORECASE)
        if contrast_m:
            chosen = re.sub(r"[`*]", "", contrast_m.group(1).strip())
            # Take first 6 words, strip parentheses content
            chosen = re.sub(r"\(.*?\)", "", chosen).strip()
            words = chosen.split()
            if words and len(words) >= 2:
                short = " ".join(words[:5])
                return truncate(short, COL_LIMITS["key_decision"])

        # Priority 3: "Used X" or "Kept X" — prefer the X, skip filler words
        used_m = re.search(r"(?:used|use|choose|chose|picked|selected|went with|kept)\s+(.+?)(?:\s+(?:over|instead of|rather than)\s+(.+?))?(?:$|[,.])", content, re.IGNORECASE)
        if used_m:
            candidate = re.sub(r"`", "", used_m.group(1))
            # Skip candidates that are just numbers/quantifiers
            if candidate.strip() and not re.match(r"^\d+(\s+\w+)?$", candidate.strip()):
                # Take first 4 words max for "kept" patterns
                words = candidate.strip().split()
                short = " ".join(words[:4])
                if len(words) > 4:
                    short += "…"
                return truncate(short, COL_LIMITS["key_decision"])

        # Store first meaningful line as fallback (min 5 chars)
        if best is None and len(content.strip()) >= 5:
            best = content[:40]

    if best:
        return truncate(best, COL_LIMITS["key_decision"])
    return "—"


def read_entry(f: Path, project_label: str) -> dict | None:
    m = re.match(r"(\d{4}-\d{2}-\d{2})_(\d+)-.+\.md$", f.name)
    if not m:
        return None
    date_str, seq_str = m.group(1), m.group(2)
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return None

    text = f.read_text(encoding="utf-8")

    what_why = extract_what_why(text)
    return {
        "date": date_obj,
        "seq": int(seq_str),
        "project": project_label,
        "what_why": what_why,
        "tag": infer_tag(text),
        "stats": extract_stats(text, what_why),
        "key_decision": extract_key_decision(text),
        "file": f.relative_to(GREY_EYE).as_posix(),
    }


def read_backlog_entries() -> list[dict]:
    entries = []
    seen = set()
    for task_dir in list(ROOT.rglob("task-completed")) + list(ARCHIVES.rglob("task-completed")):
        if not task_dir.is_dir():
            continue
        try:
            rel = task_dir.relative_to(ROOT).as_posix()
        except ValueError:
            rel = task_dir.relative_to(ARCHIVES).as_posix()

        # Skip ponytail snapshots (duplicate of originals)
        if any(rel.startswith(p) for p in EXCLUDE_PREFIXES):
            continue

        # Derive project label
        parts = rel.split("/")
        if len(parts) == 1:
            label = "workspace"
        elif parts[0] == "docs":
            label = "workspace"
        else:
            label = parts[0]

        for f in sorted(task_dir.iterdir()):
            if not f.is_file() or f.suffix.lower() != ".md":
                continue
            if f.name in SKIP_FILES:
                continue
            # Deduplicate by filename (skip if already seen from another path)
            if f.name in seen:
                continue
            seen.add(f.name)
            entry = read_entry(f, label)
            if entry:
                entries.append(entry)
    entries.sort(key=lambda e: (e["date"], e["seq"]))
    return entries


def per_project_summary(entries: list[dict]) -> str:
    from collections import Counter
    proj_entries: dict[str, int] = Counter(e["project"] for e in entries)
    lines = ["## Per-Project Summary", "", "| Project | Entries |", "|---------|---------|"]
    for proj in sorted(proj_entries.keys()):
        lines.append(f"| {proj} | {proj_entries[proj]} |")
    return "\n".join(lines)


def generate_backlog(entries: list[dict]) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    sections = [
        "# Grey Eye — Workspace Backlog",
        "",
        f"Auto-generated by `scripts/update-backlog.py` on {now}.",
        "",
        f"**Total:** {len(entries)} entries",
        "",
        per_project_summary(entries),
        "",
        TABLE_HEADER,
    ]
    for i, e in enumerate(entries, 1):
        date_str = e["date"].strftime("%m-%d")
        sections.append(
            f"| {i} | {date_str} | {e['what_why']} | {e['project']} | {e['tag']} | {e['stats']} | {e['key_decision']} |"
        )
    sections.append("")
    return "\n".join(sections)


def main():
    entries = read_backlog_entries()
    content = generate_backlog(entries)
    BACKLOG.write_text(content, encoding="utf-8")
    print(f"Written {len(entries)} entries to {BACKLOG}")


if __name__ == "__main__":
    main()
