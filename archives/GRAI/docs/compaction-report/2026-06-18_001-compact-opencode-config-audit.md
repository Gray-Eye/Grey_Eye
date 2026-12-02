Goal
- Create offline OpenCode backup, audit AGENTS.md project maps, and optimize skill loading

Constraints & Preferences
- On-demand skill loading over always-loaded instructions
- JSONC format for opencode.json
- .tar.gz for archives (GNU tar available in Git Bash)

Progress
Done
- Created offline-capable OpenCode v1.17.7 + ECC v2.0.0 snapshot at Documents/Software/Opencode_Backup/
  - opencode-v1.17.7-ecc-v2.0.0.tar.gz (67 MB, 4327 entries, full binary + node_modules + configs)
  - opencode-stable.sha256, RESTORE.md, restore.sh, restore.bat
- Updated ~/.opencode/AGENTS.md and Active/AGENTS.md project maps with job-finder entry
- Reduced opencode.json instructions from 14 → 2 items, saving ~11K tokens per session launch
- Renamed Active/root/ to Active/compaction-report/ with separate counter namespace

In Progress
- (none)

Blocked
- (none)

Key Decisions
- Archive includes node_modules for true offline restore
- .tar.gz format over .zip (GNU tar available in Git Bash)
- Active/root/ renamed to Active/compaction-report/ with separate counter namespace
- opencode.json instructions cleaned to 2 essential files

Next Steps
- Active/Next_build.txt: OpenCode portability marked [x]. Next: GE_light (STT/Handy), superclean (cleaning pipeline)

Critical Context
- Backup location: Documents/Software/Opencode_Backup/
- Config: clean instructions, on-demand skill loading
- Compaction report convention established at docs/compaction-report/

Relevant Files
- ~/.opencode/AGENTS.md — updated project map
- ~/.opencode/opencode.json — cleaned instructions
- Active/AGENTS.md — updated map + conventions
- Active/docs/compaction-report/ — new convention
