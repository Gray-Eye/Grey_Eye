# Execution Orchestration Guide

**Purpose:** Self-contained execution plan. Follow this step-by-step. All file paths are absolute. All commands are exact.

**Last updated:** 2026-06-27

**CWD:** `C:\Users\gui\Documents\Grey Eye\Active\` (OpenCode working directory)

---

## Table of Contents

- [Track A: GE Hardware Monitoring](#track-a-ge-hardware-monitoring)
- [Track B: Prove + Fix OpenCode Logging](#track-b-prove--fix-opencode-logging)
- [Track C: Documentation Cross-References](#track-c-documentation-cross-references)
- [Verification Summary](#verification-summary)

---

# Track A: GE Hardware Monitoring

**Goal:** Add `cpu_percent`, `ram_percent`, `temperature_cpu`, `hardware_id` to every `telemetry` row, matching V2/V3 behavior. Port hardware monitoring code from `History/GE_V3/`.

## A1 — Install psutil

**File:** `C:\Users\gui\Documents\Grey Eye\Repos\GE_light\requirements.txt`

Add line:
```
psutil>=5.9.0
```

**Command:**
```bash
cd C:\Users\gui\Documents\Grey Eye\Repos\GE_light
.venv\Scripts\python -m pip install psutil
```

**Verify:**
```bash
.venv\Scripts\python -c "import psutil; print(psutil.__version__)"
# Should print >=5.9.x
```

## A2 — Write Schema Migration Script

**File:** `C:\Users\gui\Documents\Grey Eye\Repos\GE_light\tools\add_hardware_monitoring.py` (NEW)

Purpose: Add hardware columns to existing ge_memory.db without data loss. Backs up first.

```python
"""
Migration script: add hardware monitoring columns and tables to ge_memory.db.
Backs up the existing database before modifying.
Safe to re-run (uses IF NOT EXISTS / idempotent ALTER).
"""

import os
import shutil
import sqlite3
import sys
from datetime import datetime

PARENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN_PATH = os.path.join(PARENT, "data", "memory", "ge_memory.db")
BACKUP_DIR = os.path.join(PARENT, "backups", "ge_memory")

def backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(BACKUP_DIR, f"ge_memory_pre_hw_migration_{ts}.db")
    shutil.copy2(BRAIN_PATH, backup_path)
    print(f"Backup: {backup_path}")
    return backup_path

def migrate():
    print(f"Opening: {BRAIN_PATH}")
    conn = sqlite3.connect(BRAIN_PATH)
    c = conn.cursor()

    # 1. Add columns to telemetry (idempotent via try/except)
    new_cols = [
        ("hardware_id", "TEXT"),
        ("cpu_percent", "REAL DEFAULT 0"),
        ("ram_percent", "REAL DEFAULT 0"),
        ("temperature_cpu", "REAL DEFAULT 0"),
    ]
    for col_name, col_type in new_cols:
        try:
            c.execute(f"ALTER TABLE telemetry ADD COLUMN {col_name} {col_type}")
            print(f"  Added column: {col_name}")
        except sqlite3.OperationalError as e:
            if "duplicate column" in str(e):
                print(f"  Column exists (skipped): {col_name}")
            else:
                raise

    # 2. Create hardware_profiles table
    c.execute("""
        CREATE TABLE IF NOT EXISTS hardware_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hardware_id TEXT UNIQUE,
            first_seen REAL,
            last_seen REAL,
            session_count INTEGER DEFAULT 0,
            total_tokens INTEGER DEFAULT 0,
            avg_tps REAL,
            cpu_name TEXT,
            cpu_arch TEXT,
            cpu_bits INTEGER,
            cpu_cores INTEGER,
            cpu_physical_cores INTEGER,
            cpu_freq_mhz INTEGER,
            ram_total_gb REAL,
            ram_available_gb REAL,
            os_type TEXT,
            os_version TEXT,
            os_release TEXT,
            python_version TEXT,
            gpu_name TEXT,
            gpu_memory_total_mb INTEGER,
            gpu_available BOOLEAN,
            hardware_json TEXT
        )
    """)
    print("  Created table: hardware_profiles")

    # 3. Create hardware_performance table
    c.execute("""
        CREATE TABLE IF NOT EXISTS hardware_performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL,
            hardware_id TEXT,
            cpu_percent REAL,
            ram_percent REAL,
            cpu_temp REAL,
            tokens_per_second REAL,
            response_time REAL,
            model_name TEXT,
            FOREIGN KEY (hardware_id) REFERENCES hardware_profiles(hardware_id)
        )
    """)
    print("  Created table: hardware_performance")

    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    if not os.path.exists(BRAIN_PATH):
        print(f"Brain DB not found at {BRAIN_PATH}. Run GE once to create it.")
        sys.exit(1)
    backup_path = backup()
    migrate()
    print(f"Backup saved at: {backup_path}")
```

**Run:**
```bash
cd C:\Users\gui\Documents\Grey Eye\Repos\GE_light
.venv\Scripts\python tools\add_hardware_monitoring.py
```

**Verify:**
```bash
.venv\Scripts\python tools\db.py data/memory/ge_memory.db
# Confirm: telemetry now has hardware_id, cpu_percent, ram_percent, temperature_cpu columns
# Confirm: hardware_profiles table exists
# Confirm: hardware_performance table exists
```

## A3 — Extend memory_engine.py

**File:** `C:\Users\gui\Documents\Grey Eye\Repos\GE_light\ge_core\memory_engine.py`

### A3.1 — Add imports at top

After existing imports:
```python
import platform
import psutil
import uuid
```

### A3.2 — Add hardware methods to MemoryEngine class

Add these methods after `_setup()`:

```python
    def _get_hardware_id(self):
        hw_id_file = os.path.join(self.db_dir, ".hardware_id")
        if os.path.exists(hw_id_file):
            with open(hw_id_file) as f:
                return f.read().strip()
        hw_id = uuid.uuid5(
            uuid.NAMESPACE_DNS,
            f"{platform.node()}-{platform.machine()}-{psutil.cpu_count()}"
        ).hex[:16]
        os.makedirs(self.db_dir, exist_ok=True)
        with open(hw_id_file, "w") as f:
            f.write(hw_id)
        return hw_id

    def _get_system_metrics(self):
        cpu_percent = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory()
        ram_percent = ram.percent
        try:
            temps = psutil.sensors_temperatures()
            cpu_temp = 0.0
            for name, entries in temps.items():
                if name in ("coretemp", "cpu_thermal", "k10temp"):
                    cpu_temp = entries[0].current if entries else 0.0
                    break
        except AttributeError:
            cpu_temp = 0.0
        return cpu_percent, ram_percent, cpu_temp

    def _get_hardware_info(self):
        cpu_name = platform.processor()
        cpu_arch = platform.machine()
        cpu_bits = 64 if sys.maxsize > 2**32 else 32
        cpu_cores = psutil.cpu_count(logical=True)
        cpu_physical = psutil.cpu_count(logical=False)
        cpu_freq = psutil.cpu_freq()
        cpu_freq_mhz = int(cpu_freq.max) if cpu_freq and cpu_freq.max else 0
        ram = psutil.virtual_memory()
        ram_total_gb = round(ram.total / (1024**3), 2)
        ram_avail_gb = round(ram.available / (1024**3), 2)
        os_type = platform.system()
        os_version = platform.version()
        os_release = platform.release()
        py_ver = platform.python_version()
        try:
            import subprocess
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                parts = result.stdout.strip().split(", ")
                gpu_name = parts[0] if len(parts) > 0 else ""
                gpu_mem = parts[1].replace(" MiB", "") if len(parts) > 1 else "0"
                gpu_available = True
            else:
                gpu_name, gpu_mem, gpu_available = "", 0, False
        except Exception:
            gpu_name, gpu_mem, gpu_available = "", 0, False
        return {
            "hardware_id": self._get_hardware_id(),
            "cpu_name": cpu_name,
            "cpu_arch": cpu_arch,
            "cpu_bits": cpu_bits,
            "cpu_cores": cpu_cores,
            "cpu_physical_cores": cpu_physical,
            "cpu_freq_mhz": cpu_freq_mhz,
            "ram_total_gb": ram_total_gb,
            "ram_available_gb": ram_avail_gb,
            "os_type": os_type,
            "os_version": os_version,
            "os_release": os_release,
            "python_version": py_ver,
            "gpu_name": gpu_name,
            "gpu_memory_total_mb": int(gpu_mem) if gpu_mem else 0,
            "gpu_available": gpu_available,
        }

    def _update_hardware_profile(self):
        info = self._get_hardware_info()
        hw_id = info.pop("hardware_id")
        try:
            self.cursor.execute("""
                INSERT INTO hardware_profiles (
                    hardware_id, first_seen, last_seen, cpu_name, cpu_arch,
                    cpu_bits, cpu_cores, cpu_physical_cores, cpu_freq_mhz,
                    ram_total_gb, ram_available_gb, os_type, os_version,
                    os_release, python_version, gpu_name, gpu_memory_total_mb,
                    gpu_available, session_count, total_tokens, avg_tps
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,0,0.0)
            """, (hw_id,) + tuple(info.values())[:-1])
        except sqlite3.IntegrityError:
            self.cursor.execute("""
                UPDATE hardware_profiles SET
                    last_seen=?, ram_available_gb=?, os_version=?, os_release=?,
                    session_count = session_count + 1
                WHERE hardware_id=?
            """, (time.time(), info["ram_available_gb"], info["os_version"],
                  info["os_release"], hw_id))

    def _log_hardware_performance(self, cpu_percent, ram_percent, cpu_temp, tps=0.0, response_time=0.0, model_name=""):
        self.cursor.execute("""
            INSERT INTO hardware_performance (timestamp, hardware_id, cpu_percent,
                ram_percent, cpu_temp, tokens_per_second, response_time, model_name)
            VALUES (?,?,?,?,?,?,?,?)
        """, (time.time(), self._get_hardware_id(), cpu_percent, ram_percent,
              cpu_temp, tps, response_time, model_name))
```

### A3.3 — Modify `_setup()` to add new hardware tables

Add to `_setup()` body after existing CREATE TABLE statements:
```python
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS hardware_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hardware_id TEXT UNIQUE,
                first_seen REAL,
                last_seen REAL,
                session_count INTEGER DEFAULT 0,
                total_tokens INTEGER DEFAULT 0,
                avg_tps REAL,
                cpu_name TEXT,
                cpu_arch TEXT,
                cpu_bits INTEGER,
                cpu_cores INTEGER,
                cpu_physical_cores INTEGER,
                cpu_freq_mhz INTEGER,
                ram_total_gb REAL,
                ram_available_gb REAL,
                os_type TEXT,
                os_version TEXT,
                os_release TEXT,
                python_version TEXT,
                gpu_name TEXT,
                gpu_memory_total_mb INTEGER,
                gpu_available BOOLEAN,
                hardware_json TEXT
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS hardware_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                hardware_id TEXT,
                cpu_percent REAL,
                ram_percent REAL,
                cpu_temp REAL,
                tokens_per_second REAL,
                response_time REAL,
                model_name TEXT
            )
        """)
```

### A3.4 — Modify `log_interaction()` signature and body

Change signature to:
```python
    def log_interaction(self, role, content, tokens=0, tps=0.0, response_time=0.0,
                        total_duration=0.0, ttft=0.0, thinking_tokens=0, answer_tokens=0,
                        cpu_percent=0.0, ram_percent=0.0, temperature_cpu=0.0, hardware_id=""):
```

Change body to:
```python
        if not hardware_id:
            hardware_id = self._get_hardware_id()
        self._insert("telemetry",
            timestamp=time.time(), role=role, content=content, tokens=tokens,
            tps=tps, response_time=response_time, total_duration=total_duration,
            ttft=ttft, thinking_tokens=thinking_tokens, answer_tokens=answer_tokens,
            cpu_percent=cpu_percent, ram_percent=ram_percent,
            temperature_cpu=temperature_cpu, hardware_id=hardware_id)
```

### A3.5 — Initialize hardware on first connect

Add at end of `__init__()` after `self._setup()`:
```python
        self._update_hardware_profile()
```

**Verify:**
- No syntax errors: `.venv\Scripts\python -c "from ge_core.memory_engine import MemoryEngine; print('OK')"`

## A4 — Modify session_manager.py to capture hardware metrics

**File:** `C:\Users\gui\Documents\Grey Eye\Repos\GE_light\ge_core\session_manager.py`

### A4.1 — Add hardware sampling before each log_interaction call

**Line 80-84** (assistant response logging):
```python
        cpu_pct, ram_pct, cpu_temp = self.memory._get_system_metrics()
        self.memory.log_interaction(
            "assistant", content, tokens=m["tokens"], tps=m["overall_tps"],
            total_duration=m["total_duration"], ttft=m["ttft"],
            thinking_tokens=m["thinking_tokens"], answer_tokens=m["answer_tokens"],
            cpu_percent=cpu_pct, ram_percent=ram_pct, temperature_cpu=cpu_temp)
```

**Line 103** (init prompt):
```python
        self.memory.log_interaction("user", init_prompt)
```

**Line 122** (user input):
```python
        self.memory.log_interaction("user", inp)
```

Also log hardware performance to the dedicated table after each assistant response:
```python
        self.memory._log_hardware_performance(
            cpu_pct, ram_pct, cpu_temp,
            tps=m["overall_tps"],
            response_time=m["total_duration"],
            model_name=self.config.model_name)
```

### A4.2 — Add import at top

Add if not present:
```python
import time
```

**Verify:**
```bash
.venv\Scripts\python -c "from ge_core.session_manager import SessionManager; print('OK')"
```

## A5 — Add /hardware command to command_processor

**File:** `C:\Users\gui\Documents\Grey Eye\Repos\GE_light\ge_core\command_processor.py`

Add a new command handler. Pattern follows existing commands like `/stats` or `/humor`.

```python
    def cmd_hardware(self, args):
        """Print current system hardware metrics."""
        try:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory()
            temps = psutil.sensors_temperatures()
            temp_str = ""
            for name, entries in temps.items():
                if entries:
                    temp_str = f", CPU temp: {entries[0].current}°C"
                    break
            lines = [
                f"CPU: {cpu}%",
                f"RAM: {ram.percent}% ({ram.used // (1024**3)}GB / {ram.total // (1024**3)}GB)",
                f"{temp_str}",
                f"CPU cores: {psutil.cpu_count(logical=True)} logical / {psutil.cpu_count(logical=False)} physical",
            ]
            return "\n".join(lines)
        except Exception as e:
            return f"Hardware info unavailable: {e}"
```

Register it in the command dispatch dict (around line where `/stats` is mapped).

**Verify:**
```bash
.venv\Scripts\python -c "from ge_core.command_processor import CommandProcessor; print('OK')"
```

## A6 — Prove It Works

**Steps:**
1. Ensure Ollama is running at `http://localhost:11434`
2. Backup: copy `data/memory/ge_memory.db` to a safe location
3. Run the migration script: `.venv\Scripts\python tools\add_hardware_monitoring.py`
4. Run GE: `.venv\Scripts\python main.py`
5. Send 3-4 messages: "Hello GE", "What's your hardware?", "Count to 3", "exit"
6. Inspect the database:
```bash
.venv\Scripts\python tools\db.py data/memory/ge_memory.db
# Or use sqlite3 directly
sqlite3 data/memory/ge_memory.db "SELECT id, role, substr(content,1,60) as msg, cpu_percent, ram_percent, temperature_cpu, hardware_id FROM telemetry ORDER BY id DESC LIMIT 10;"
```
7. Confirm: new rows have non-zero `cpu_percent`, `ram_percent`, `temperature_cpu`, and a non-empty `hardware_id`

---

# Track B: Prove + Fix OpenCode Logging

## B1 — Prove Current State

### B1.1 — Show task-completed/ contents

```bash
ls -la "C:\Users\gui\Documents\Grey Eye\Active\task-completed\"
cat "C:\Users\gui\Documents\Grey Eye\Active\task-completed\2026-06-19_003-fallback-system-build.md" | head -30
```

### B1.2 — Run the bridge

```bash
cd C:\Users\gui\Documents\Grey Eye\Active
.venv\Scripts\python scripts\opencode_bridge.py --file "C:\Users\gui\Documents\Grey Eye\Active\task-completed\2026-06-19_003-fallback-system-build.md"
```

### B1.3 — Show bridge output

```bash
cat C:\Users\gui\Documents\Grey Eye\Repos\GE_light\data\knowledge_artificial\opencode_bridge_*.json
# Verify: agent field is "unknown", project field is "workspace"
```

### B1.4 — Show FAISS state before

```bash
# Check metadata.db chunk count
sqlite3 C:\Users\gui\Documents\Grey Eye\Repos\GE_light\data\metadata.db "SELECT COUNT(*) FROM chunks_knowledge_artificial;"
```

### B1.5 — Build the index

```bash
.venv\Scripts\python scripts\index_knowledge_artificial.py
```

### B1.6 — Verify FAISS state after

```bash
sqlite3 C:\Users\gui\Documents\Grey Eye\Repos\GE_light\data\metadata.db "SELECT COUNT(*) FROM chunks_knowledge_artificial;"
# Should have increased
```

### B1.7 — Open GE and test recall

```bash
cd C:\Users\gui\Documents\Grey Eye\Repos\GE_light
.venv\Scripts\python main.py
# Send: /recall "What happened in the opencode session?"
# GE should return bridged data from the FAISS index
```

## B2 — Fix Prompt Templates

**Directory:** `C:\Users\gui\.opencode\prompts\agents\`

**Files to modify (all 26 `.txt` files):**
```
architect.txt
build-error-resolver.txt
code-reviewer.txt
cpp-build-resolver.txt
cpp-reviewer.txt
database-reviewer.txt
doc-updater.txt
e2e-runner.txt
general.txt
go-build-resolver.txt
go-reviewer.txt
harness-optimizer.txt
java-build-resolver.txt
java-reviewer.txt
kotlin-build-resolver.txt
kotlin-reviewer.txt
loop-operator.txt
php-reviewer.txt
pimp-my-task.txt
planner.txt
python-reviewer.txt
refactor-cleaner.txt
rust-build-resolver.txt
rust-reviewer.txt
security-reviewer.txt
tdd-guide.txt
```

### B2.1 — Append transcript request to every prompt template

For each file, append this paragraph at the end:

```
IMPORTANT — Transcript Requirement:
Return your FULL reasoning transcript including all intermediate findings,
file reads, code changes attempted or reverted, decision points, and
alternatives considered. Do NOT summarize or abbreviate. The raw transcript
is required for session persistence via the bridge pipeline.
```

**Implementation strategy:**
- Read each file
- Append the paragraph
- Write back

**Verify:**
```bash
grep -l "Transcript Requirement" C:\Users\gui\.opencode\prompts\agents\*.txt | wc -l
# Should output: 26
```

## B3 — Create Transcript Capture Mechanism

### B3.1 — Create transcripts/ directory

```bash
mkdir -p "C:\Users\gui\Documents\Grey Eye\Active\transcripts"
touch "C:\Users\gui\Documents\Grey Eye\Active\transcripts\.gitkeep"
```

### B3.2 — Create capture script

**File:** `C:\Users\gui\Documents\Grey Eye\Active\scripts\capture_transcript.py` (NEW)

```python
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
```

**Verify:**
```bash
echo "Test transcript" | python scripts/capture_transcript.py --agent test --session test-001
ls -la ../transcripts/
# Should show a new .md file
```

### B3.3 — Fix opencode_bridge.py agent/project parsing

**File:** `C:\Users\gui\Documents\Grey Eye\Active\scripts\opencode_bridge.py`

**Current bug:** `agent` hardcoded to `"unknown"`, `project` hardcoded to `"workspace"`.

Fix by:
1. Parsing agent name from task-completed file content (look for `Agent: <name>` or `## Agent` section)
2. Parsing project from the filename path (if file is in `task-completed/` within a project dir)
3. Accepting `--agent` and `--project` CLI arguments as override

Add to the argument parser:
```python
parser.add_argument("--agent", default="unknown", help="Agent name override")
parser.add_argument("--project", default="workspace", help="Project name override")
```

And use these values in the output JSON instead of hardcoded strings.

## B4 — Final Proof: End-to-End Trace

Run a complete cycle and show:
1. Agent writes task-completed entry
2. Bridge ingests it → JSON output
3. Index embeds it → FAISS
4. GE recalls it

```bash
cd C:\Users\gui\Documents\Grey Eye\Active

# Step 1: Create a test task-completed entry
cat > task-completed/2026-06-27_001-execution-guide-written.md << 'EOF'
# 1-line: Wrote the execution orchestration guide to test the pipeline end-to-end

## What
Created Active/docs/execution-orchestration-guide.md with 3 tracks of work:
- Track A: GE hardware monitoring
- Track B: OpenCode logging proof + fix
- Track C: Documentation cross-refs

## Decisions
- Use V3's non-blocking psutil sampling pattern
- Add transcript request to all 26 prompt templates
- Use same hardware_id generation as V3 (UUID5)

## Files
- Active/docs/execution-orchestration-guide.md (new)
EOF

# Step 2: Run bridge
python scripts/opencode_bridge.py --file task-completed/2026-06-27_001-execution-guide-written.md --agent orchestrator --project workspace

# Step 3: Show bridge JSON
cat ../GE_light/data/knowledge_artificial/opencode_bridge_*.json

# Step 4: Index it
python scripts/index_knowledge_artificial.py

# Step 5: Check FAISS
sqlite3 ../GE_light/data/metadata.db "SELECT COUNT(*) FROM chunks_knowledge_artificial;"
```

---

# Track C: Documentation Cross-References

## C1 — Add reference to Layer 1 AGENTS.md

**File:** `C:\Users\gui\Documents\Grey Eye\Active\AGENTS.md`

Add to the `## Key Directories` table:
```
| `docs/execution-orchestration-guide.md` | Self-contained execution plans |
```

Add to the `## Root Files` table:
```
| `docs/execution-orchestration-guide.md` | Track A-C execution plans for hardware monitoring + logging fix |
```

## C2 — Add reference to GOVERNANCE.md

**File:** `C:\Users\gui\Documents\Grey Eye\Active\GOVERNANCE.md`

Add to the `## Key Directories` table:
```
| `docs/` | Architecture docs, plans, backlog, execution guide |
```

---

# Verification Summary

## Track A Verification

```
[ ] psutil installed (psutil.__version__ >= 5.9)
[ ] Schema migration ran (telemetry has 4 new columns)
[ ] hardware_profiles table exists
[ ] hardware_performance table exists
[ ] memory_engine imports cleanly
[ ] session_manager imports cleanly
[ ] /hardware command prints CPU/RAM/temp
[ ] After GE chat: telemetry rows have cpu_percent > 0, ram_percent > 0, hardware_id != ""
```

## Track B Verification

```
[ ] 7 task-completed files exist, readable
[ ] Bridge pipeline: task-completed → JSON → FAISS works
[ ] agent & project fields no longer hardcoded
[ ] All 26 prompt templates have Transcript Requirement appended
[ ] transcripts/ directory exists with .gitkeep
[ ] capture_transcript.py accepts stdin/file
[ ] GE can /recall "what happened in opencode session" and get a result
```

## Track C Verification

```
[ ] AGENTS.md has reference to execution-orchestration-guide.md
[ ] GOVERNANCE.md has reference to execution-orchestration-guide.md
```

---

*End of execution guide. Follow each step in order. Use subagents for parallel work where dependencies allow.*
