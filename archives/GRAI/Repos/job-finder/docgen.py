# ponytail: simplified functions, less redundant formatting code
import re
from datetime import date
from pathlib import Path


def _sluggify(text: str) -> str:
    return re.sub(r"[^a-z0-9-]", "", text.lower().replace(" ", "-")).strip("-")


def write_plan(milestone: str, title: str, description: str, dependencies: list[str] | None = None, sections: list[tuple[str, str]] | None = None, output_dir: str | Path = "docs/plans", dry_run: bool = False) -> Path | None:
    lines = [f"# {milestone} Plan: {title}", "", description, ""]
    if dependencies:
        lines.append(f"Dependencies: {', '.join(dependencies)}\n")
    if sections:
        for heading, body in sections:
            lines.extend([f"## {heading}", "", body, ""])
    content = "\n".join(lines).strip() + "\n"
    if dry_run:
        print(content)
        return None
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{milestone}-{_sluggify(title)}-plan.md"
    path.write_text(content)
    return path


def write_task_log(milestone: str, summary: str, changes: list[tuple[str, str]] | None = None, decisions: list[tuple[str, str]] | None = None, log_dir: str | Path = "docs/task-completed", dry_run: bool = False) -> Path | None:
    log_dir = Path(log_dir)
    existing = [p.name for p in log_dir.glob("*.md")] if log_dir.exists() else []
    today = date.today().isoformat()
    today_nums = [int(re.search(r"_(\d+)-", f).group(1)) for f in existing if f.startswith(today) and re.search(r"_(\d+)-", f)]
    counter = (max(today_nums) + 1) if today_nums else 1
    slug = _sluggify(summary.split(".")[0]) or _sluggify(milestone)
    filename = f"{today}_{counter:03d}-{slug}.md"
    lines = [f"# 1-line: {milestone} — {summary}", ""]
    if changes:
        lines.extend(["## Changes", ""] + [f"- **{t}:** {d}" for t, d in changes] + [""])
    if decisions:
        lines.extend(["## Decisions", ""] + [f"- **{d}:** {c}" for d, c in decisions] + [""])
    content = "\n".join(lines).strip() + "\n"
    if dry_run:
        print(content)
        return None
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / filename
    path.write_text(content)
    return path


def write_code_review(milestone: str, verdict: str, findings: list[dict], output_dir: str | Path = "docs/code-review", dry_run: bool = False) -> Path | None:
    lines = [f"# {milestone} Code Review", "", f"**Verdict:** {verdict}", "", "## Findings", ""]
    for f in findings:
        sev, file, line, issue, fix = f.get("severity", "INFO"), f.get("file", ""), f.get("line", ""), f.get("issue", ""), f.get("fix", "")
        lines.append(f"- **{sev}** `{file}{':' + str(line) if line else ''}` — {issue}. Fix: {fix}.")
    lines.append("")
    content = "\n".join(lines).strip() + "\n"
    if dry_run:
        print(content)
        return None
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{milestone}-code-review.md"
    path.write_text(content)
    return path


if __name__ == "__main__":
    from pathlib import Path
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = write_plan("M1", "Test", "Desc", output_dir=d)
        assert p and p.exists()
        content = p.read_text()
        assert "M1 Plan: Test" in content
    assert write_plan("M1", "Test", "Desc", dry_run=True) is None
    assert _sluggify("Docs Automation") == "docs-automation"
    print("docgen.py: ok")
