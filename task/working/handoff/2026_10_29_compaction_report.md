<template>
## Objective
- Build the Grey_Eye_School reference spokes increment by increment: T1R.2b (Informatique) is done; the user's latest "I validate" was read as approval to start T1R.2c (Data sciences spoke, EN + FR).
Requirements
- One increment at a time: implement, show evidence, stop for validation (governance rules 3 and 4).
- Working note and hub/queue updates only after the user validates; no remote writes/pushes without approval in the same turn.
- Each spoke: ### <ID> section per chapter, one fenced YAML block per record satisfying schema\chapter-record.md, IDs/order/titles/domains from the catalogue of the spoke's language.
- contents 2–10 items from baseline part 2 §2 columns; key_knowledge 3–6 verb-first; mastery evidence doable at home (shell, Python, SQLite/PostgreSQL, browser) with pass criterion + retry; justification 3–6 sentences citing baseline part 2 §2 and part 4.
- spiral keys D7/D30/D90 in both languages (never J7); quarter stays Q1..Q4; youtube: []; internal_prereqs = - id: / why: matching the catalogue prerequisite set exactly.
- official_code is the subject reference on every record: T1R.2b U04, U14; T1R.2c U05, U15.
- No catalogue/schema/plan/register changes; if a chapter proves wrong, stop and report.
- Do not touch memory\ or backups\; no new AGENTS.md/.git outside a TOP2 project root; do not recreate Content\.
Decisions
- T1R.2 split per subject (owner, 2026-10-29): 2a Math (done, commit eaefc75), 2b Informatique (done, commit 85fda15), 2c Data (next).
- official_code = subject-level reference only, never a per-chapter code; the baseline never assigns chapter-level codes.
- SQLite at IN-BDD-01, PostgreSQL/PostGIS at IN-BDD-02; WSL2 or Linux container assumed for IN-ENV-01; Git evidence uses a local bare repo as remote to stay offline/private.
- Long concepts referenced, never created: IN-ALG-03/IN-BDD-02 are tools of L5; no IN chapter is a register home.
- Checker is a throwaway script rewritten per increment (to be formalised as verify_task1.py at T1R.8).
Work State
Completed
- T1R.2b Informatique spoke: en\03 (862 lines) and fr\03 (865 lines), 9 records, 166 h, validated by user, committed locally as 85fda15.
- Record check passed: ids in catalogue order, EN/FR parity, hours 166, ERRORS: none; a real YAML defect was found and fixed before presentation (misconception items starting with @property).
- Post-validation updates applied: both hubs' State column and §Next, School NEXT_BUILD.md, GeoData\Prepa\README.md, workspace NEXT_BUILD.txt, and working note working\task1R\2026-10-29_T1R.2b_informatique-spoke.md (Status: validated).
- python scripts/verify_environment.py → RESULT: all checks passed; School working tree clean, no remote configured.
Active
- T1R.2c Data sciences spoke: sources gathered (baseline part 2 §4 rows, part 4 DATA SCIENCE bullet, register\long-concepts.md L1/L5/L6, both catalogues). The 9 records, their content/evidence design, and hours (224; Q1 46 · Q2 46 · Q3 46 · Q4 86) are drafted in reasoning only. No file has been written yet.
Blocked
- (none)
Next Move
1. Write projects\Grey_Eye_School\GeoData\Prepa\reference\en\05_data-sciences.md: header (9 chapters, 224 h, Q1 2 · Q2 2 · Q3 2 · Q4 3), three domain sections, 9 records, traceability table.
2. Write the French companion reference\fr\05_data-sciences.md with the same IDs/keys and French catalogue titles/domains.
3. Write and run a T1R.2c checker in %TEMP%\opencode\ (generalise T1R.2b's: full-catalogue prereq resolution, quarter comparison allowing same-quarter prereqs when the record states the internal order, official_code: U05, U15, hours 224).
4. Present file stats + real checker output, state decisions taken, and stop for validation. Do not write the working note, hubs or queues before validation.
Relevant Files
- projects\Grey_Eye_School\GeoData\Prepa\curriculum\chapters.md and .fr.md: authoritative IDs, domains, titles, load, hours, quarters, prerequisites (DS rows at EN lines 71–79).
- projects\Grey_Eye_School\GeoData\Prepa\schema\chapter-record.md: the record contract every field must satisfy.
- projects\Grey_Eye_School\GeoData\Prepa\baseline.md: part 2 §4 (lines 109–119) content columns, part 4 DATA SCIENCE bullet (lines 399–400).
- projects\Grey_Eye_School\GeoData\Prepa\register\long-concepts.md: L1 (→DS-STA-03), L5 (→DS-MOD-03), L6 (→DS-MLA-03) with review schedules.
- projects\Grey_Eye_School\GeoData\Prepa\reference\en\03_informatique.md: the format to imitate (header, YAML fields, prose, traceability table).
- projects\Grey_Eye_School\GeoData\Prepa\reference\fr\03_informatique.md: the French register and vocabulary to imitate.
- working\task1R\2026-10-29_T1R.2b_informatique-spoke.md: the pattern for the 2c note, including decisions/evidence sections.
- C:\Users\Admin\AppData\Local\Temp\opencode\t1r2b_check.py: working checker to copy and adapt for 2c.
- projects\Grey_Eye_School\NEXT_BUILD.md, GeoData\Prepa\README.md, GeoData\Prepa\reference-document.md/.fr.md, NEXT_BUILD.txt: to update only after 2c validation.
Important Context
- DS-STA-03 depends on MP-ALG-01 and DS-MOD-01's prereq list is ordered DS-STA-01, MP-OPT-02; DS-MLA-01 DS-STA-01, IN-ALG-03; DS-MLA-03 DS-MLA-01, MP-ALG-04; DS-MOD-03 DS-MOD-01, GM-SIG-02 — keep this catalogue order in internal_prereqs.
- DS-MOD-01 sits in Q2 with MP-OPT-02 (also Q2): the record must state the internal order for the same-quarter prerequisite to be allowed.
- DS-MLA-03 is XL / 40 h — the only XL chapter in the subject.
- The checker's @-in-YAML trap was already hit once: never start a list item with @; quote such values.
- Git warns LF will be replaced by CRLF on new .md files; harmless, no action.
- The workspace root is not a git repo; only projects\Grey_Eye_School is versioned. Push is never performed without approval.
- Open items still unanswered from T1R.1: Q4 density, the 26 % math share, spreadsheet file names, empty working\task2\, user_note_do_not_build.txt.
</template>