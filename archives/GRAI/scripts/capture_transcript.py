"""
Capture subagent reasoning transcripts and persist to Active/transcripts/.
Usage:
    python scripts/capture_transcript.py --agent planner --session 2026-06-27_001
    (reads transcript from stdin or a file)

Also called via: /transcript <agent_name> during a session to save current context.
"""

import argparse
import os
import sys
from datetime import datetime

TRANSCRIPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "transcripts")

def save_transcript(content: str, agent: str, session_id: str = "") -> str:
    os.makedirs(TRANSCRIPTS_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_part = f"_{session_id}" if session_id else ""
    filename = f"{ts}_{agent}{session_part}.md"
    filepath = os.path.join(TRANSCRIPTS_DIR, filename)
    header = f"# Agent: {agent}\n# Captured: {datetime.now().isoformat()}\n# Session: {session_id or 'unknown'}\n\n"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(header + content)
    return filepath

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", required=True, help="Agent name")
    parser.add_argument("--session", default="", help="Session identifier")
    parser.add_argument("--file", help="Read transcript from file instead of stdin")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            content = f.read()
    else:
        content = sys.stdin.read()

    if not content.strip():
        print("ERROR: No transcript content provided (stdin was empty)")
        sys.exit(1)

    path = save_transcript(content, args.agent, args.session)
    print(f"Transcript saved: {path}")
