# Must Decide Area (MDA) Analysis: mda-analyst — Self-Analysis

- **Total Iterations Completed:** 3
- **Emergent Gaps Resolved During Loops:**
  - **Loop 1→2:** Initial analysis focused only on surface-level prompt structure. Expanded to identify contradictions between permission model and write requirements, missing domain coverage, and insufficient output formats.
  - **Loop 2→3:** Realized that the Dual-Agent Confrontation and the Operational Constraints sections are tightly coupled — both control *how* the analysis is produced. Merged several dependency chains and added profiles for the confrontation redesign.
  - **Note:** This document is a meta-analysis of the agent's own prompt file (`mda-analyst.txt`, 193 lines). Each gap maps to a specific component of that prompt.

---

## Dual-Agent Confrontation Summary

**Agent A (The Builder):** "The mda-analyst prompt is already comprehensive — 45 domains, 5-loop iteration, dual-agent confrontation, 4 implementation profiles. Most teams would kill for this level of structure. The gaps are real but many are edge cases that don't matter for 80% of usage. Don't bloat it."

**Agent B (The Sceptic):** "Hard disagree. The prompt has structural contradictions (edit:deny yet required to write files), missing critical domains (hardware, security hardening, self-improvement), and no convergence criteria means the loop can cycle uselessly. The output template has no prioritization — everything is flat. This thing will produce 50-page documents that nobody reads. The confrontation is underdefined and optional when it should be mandatory."

**Resolution:** Both agree on the top-tier gaps (permission model, missing domains, missing priorities). Builder concedes that the "challenge redundancy" (3 nearly identical critique-adjust steps) is wasteful. Sceptic concedes that not all 45 domains need expansion — some are appropriately scoped. The analysis below prioritizes high-impact, high-likelihood gaps.

---

## Tier 1: Identity, Frontmatter & Operational Constraints

*This tier covers Components 1 and 7 of the analysis brief: the frontmatter metadata and the operational rules that govern how the agent executes.*

### Gap 1: Permission Model Contradiction — `edit: deny` vs. Mandatory File Output

*Upstream: The prompt defines `permission: { edit: "deny", bash: "ask" }` in the frontmatter. Downstream: Step 7 requires producing structured markdown output. The user of this analysis has explicitly requested file output. The prompt itself says "Do not overwrite configuration or code files unless explicitly instructed."*

#### 1. Decision Path

##### Q1: Should the mda-analyst have write permission by default or only when invoked?

- [ ] **YES — Grant write permission by default**
    - *Why/Because:* The agent's primary output is a structured gap analysis document. Saving to `docs/plans/` is its core deliverable. Without write, every invocation requires the caller to separately handle file output, breaking agent composability.
- [ ] **NO — Keep `edit: deny` as the default**
    - *Why/Because:* Safety-first design. An analyst should never mutate project files. If the caller wants file output, they can redirect stdout or have the orchestrating agent handle persistence.
- *Alternative:* **`permission: { edit: "ask", bash: "ask" }`** — Ask before every write rather than blanket deny.
    - *Alternative Why/Because:* Balances safety with usability. The agent asks for permission to write files but can proceed if granted. Matches how subagents typically operate in multi-agent systems.

##### Q2: How should the frontmatter `mode` field be scoped?

- [ ] **A) Keep `mode: subagent`**
    - *Why/Because:* The mda-analyst is designed to be invoked by another orchestrating agent. It should never be a primary entry point.
- [ ] **B) Change to `mode: agent`**
    - *Why/Because:* A user should be able to run gap analysis directly on a project without requiring an orchestrator.
- [ ] **C) Support both via `mode: dual`**
    - *Why/Because:* Same prompt, different invocation patterns. When called by an orchestrator, it returns structured data. When called directly, it produces user-facing output.
- *Alternative:* No change — document the invocation pattern clearly.
    - *Alternative Why/Because:* Subagent mode is correct; the user's complaint is about missing documentation, not the mode itself.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | Keep `edit: deny` but accept stdout-only output. Caller handles file persistence. | Fastest path to working subagent. No permission complexity. | Caller must implement file write wrapper. Breaks if caller expects file output. |
| **2. The Smart Default** | Change to `edit: "ask"` with a clear constraint: "Only write to `docs/plans/` unless explicitly instructed." | Balances safety with autonomy. Agent can persist its own output. | Requires a write-prompt filter to prevent writes to code/config files.  |
| **3. The Robust Choice** | `edit: "ask"` + explicit directory allowlist in the frontmatter. | Production-grade safety. Agent writes only to approved directories. | More frontmatter complexity. Allowlist must be maintained across environments. |
| **4. Max Performance** | Full write permission, no guardrails. Trust the orchestrator. | Maximum autonomy for long-running multi-agent analysis sessions. | High risk. A single hallucinated write could corrupt project files. Not recommended. |

#### 3. Decision Tree Visualization

```
[Start: Permission Model]
          │
   Is agent composed in multi-agent system?
    ├── Yes ──► Does orchestrator handle I/O?
    │           ├── Yes ──► MVP (edit: deny)
    │           └── No  ──► Smart Default (edit: ask)
    └── No  ──► Is agent invoked directly by user?
                ├── Yes ──► Smart Default (edit: ask)
                └── No  ──► MVP (edit: deny)
```

---

### Gap 2: Missing Constraints & Underspecified Operational Rules

*Upstream: The prompt defines four operational rules (No Direct Writes, Dual-Agent Confrontation, Dependency Propagation). Downstream: Without clear rules, the agent produces inconsistent quality and potentially harmful outputs.*

#### 1. Decision Path

##### Q1: Should there be an explicit **token/output size budget** for the analysis?

- [ ] **YES**
    - *Why/Because:* Gap analyses can balloon to 100+ pages. A budget forces prioritization. E.g., "Output must not exceed 50 pages" or "Summarize each gap in < 200 words."
- [ ] **NO**
    - *Why/Because:* Quality gap analysis requires thoroughness. Truncating output could miss critical dependencies.
- *Alternative:* **Two-tier output: executive summary (1 page) + detailed appendix (unlimited).**
    - *Alternative Why/Because:* Gives the reader both quick insight and thorough coverage. Best of both.

##### Q2: Does the agent need a **no-code-generation** constraint?

- [ ] **YES**
    - *Why/Because:* The mda-analyst's job is to identify gaps, not implement solutions. Generating code snippets in an analysis blurs the boundary between analysis and implementation.
- [ ] **NO**
    - *Why/Because:* Code examples can clarify architectural options. Sometimes a 3-line code sketch communicates a trade-off better than a paragraph.
- *Alternative:* **Allow pseudo-code only. No executable code.**
    - *Alternative Why/Because:* Communicates intent without risking execution.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | No explicit budgets. One rule: "Keep analysis actionable, not exhaustive." | Fast. No overhead. | Risk of bloated output with no quality floor. |
| **2. The Smart Default** | Executive summary required (1 page) + detailed gaps. No code generation. | Forces prioritization while allowing depth. | Adds ~5% overhead for summary generation. Clean separation of analysis vs. implementation. |
| **3. The Robust Choice** | Executive summary + token budget per gap (e.g., 500 words). Pseudo-code allowed. | Predictable output size. Structured depth. | Requires word counting or token estimation. More rigid. |
| **4. Max Performance** | Unlimited output, full code examples, JSON+Markdown dual format. | Maximum expressiveness. | Output size becomes unmanageable. Maintenance burden. |

#### 3. Decision Tree Visualization

```
[Start: Output Constraints]
          │
  Is output consumed by humans?
   ├── Yes ──► Smart Default (summary + detail)
   │            │
   │            └── Is this a compliance audit?
   │                 ├── Yes ──► Robust Choice (token budgets)
   │                 └── No  ──► Smart Default
   └── No  ──► Is output consumed by another agent?
                ├── Yes ──► Max Performance (JSON + code)
                └── No  ──► MVP
```

---

## Tier 2: Domain Matrix Coverage & Structure

*This tier covers Component 2 of the analysis brief: the 45-domain matrix and its organization.*

### Gap 3: Missing Critical Domains

*The 45-domain matrix has significant blind spots. Domains that are essential for modern AI-assisted projects are entirely absent.*

#### 1. Decision Path

##### Q1: Should a **Hardware & Infrastructure Constraints** domain be added?

- [ ] **YES**
    - *Why/Because:* Every AI project has hardware implications: GPU/TPU availability, VRAM constraints, edge vs. cloud deployment, quantization requirements, inference latency budgets. Without this domain, hardware-unfriendly architecture decisions sail through analysis.
- [ ] **NO**
    - *Why/Because:* Domain 36 (Deployment Target) and Domain 6 (Operating Costs) partially cover hardware by proxy.
- *Alternative:* **Merge it into a broader "Infrastructure & Performance" domain** with existing Domain 36 and 40.
    - *Alternative Why/Because:* Avoids domain proliferation while ensuring hardware is considered alongside deployment and scaling.

##### Q2: Should a **Self-Improvement & Feedback Architecture** domain be added?

- [ ] **YES**
    - *Why/Because:* AI agents that don't improve from usage are static tools. This domain would cover: feedback loops, online learning, eval-driven improvement, A/B testing infrastructure, user feedback collection, and regression detection. Absent this, the matrix assumes systems are built once and never improved — counter to the Grey Eye GRAI philosophy.
- [ ] **NO**
    - *Why/Because:* This is a "nice to have" for mature systems, not a must-decide for early architecture.
- *Alternative:* **Add it as a sub-domain of Agent Behavior & Autonomy (Tier 2).**
    - *Alternative Why/Because:* Self-improvement is ultimately a behavior property, not a separate concern.

##### Q3: Should a **Security Hardening & Threat Modeling** domain replace or augment Domain 44?

- [ ] **YES — Replace Domain 44 with a broader Security domain**
    - *Why/Because:* "Security Vulnerability Scanning" (Domain 44) is narrow — just dependency scanning and SAST. Missing: threat modeling (STRIDE/PASTA), penetration testing strategy, zero-trust architecture, API security, supply chain security, incident response.
- [ ] **NO — Expand Domain 44's description**
    - *Why/Because:* No need for a whole new domain. Just broaden the scope of Domain 44 to cover the full security picture.
- *Alternative:* **Add Security as a new tier** (Tier 7) with 3-5 sub-domains.
    - *Alternative Why/Because:* Security is cross-cutting (touches infra, data, AI, delivery). A dedicated tier elevates its importance.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | Expand Domain 44 description to cover full security + add 1 new domain: Hardware Constraints. | Minimal domain count increase. Covers two biggest gaps. | Security still buried in Infra tier. Hardware covered but shallow. |
| **2. The Smart Default** | Add 3 new domains: Hardware Constraints (in Infra tier), Self-Improvement (in Agent tier), Security Hardening (replace Domain 44). | 45→47 domains. Covers the three critical blind spots. Balanced. | Requires renumbering. Some existing domains may shift tiers. |
| **3. The Robust Choice** | Add Security as a new 7th tier (5 domains). Add Self-Improvement and Hardware as new domains in existing tiers. 45→52 domains. | Comprehensive coverage. Security elevated to first-class concern. | Significantly more complex. Analysis overhead increases. |
| **4. Max Performance** | Dynamic domain generation: agent generates domains based on project context rather than selecting from a fixed matrix. | Maximum flexibility. No blind spots by design. | Requires high LLM capability. Unpredictable output quality. Hard to standardize across analyses. |

#### 3. Decision Tree Visualization

```
[Start: Domain Expansion]
          │
  Is this a security-critical project (fintech, health, auth)?
   ├── Yes ──► Robust Choice (new Security tier)
   │            │
   │            └── Also hardware-constrained (mobile, edge)?
   │                 ├── Yes ──► Robust + Hardware domain
   │                 └── No  ──► Robust Choice only
   └── No  ──► Smart Default (3 new domains, no new tier)
                │
                └── Is this an AI-first project (agent, LLM)?
                     ├── Yes ──► Smart Default + Self-Improvement
                     └── No  ──► MVP
```

---

### Gap 4: Domain Redundancy & Structural Organization

*Several domains overlap significantly. The 6-tier structure has logical inconsistencies. Domains 41/42, 23/24, and others could be merged or reorganized.*

#### 1. Decision Path

##### Q1: Should Domain 41 (Observability) and 42 (Alerting) be merged?

- [ ] **YES — Merge into "Observability, Alerting & Incident Response"**
    - *Why/Because:* Alerting is a subset of observability. They are always implemented together. Separating them causes redundant analysis.
- [ ] **NO — Keep separate**
    - *Why/Because:* Alerting has distinct upstream dependencies (thresholds, escalation policies) that deserve independent analysis.
- *Alternative:* **Keep Domains 41 and 42 but merge their analysis steps** — always analyze them together in the same gap section.
    - *Alternative Why/Because:* Preserves distinct definitions while preventing redundant text.

##### Q2: Should Domains 23 (Database Architecture) and 24 (Caching & Session State) be merged?

- [ ] **YES — Merge into "Data Storage & Access Patterns"**
    - *Why/Because:* Database and caching decisions are tightly coupled. Choosing a database (e.g., PostgreSQL) constrains caching options (e.g., Redis vs. in-memory). Analyzing them separately misses this coupling.
- [ ] **NO — Keep separate**
    - *Why/Because:* Caching is an operational concern (performance, cost) while database architecture is a data concern (schema, consistency). Different expertise.
- *Alternative:* **Keep domains separate but add a cross-reference dependency note** to each.
    - *Alternative Why/Because:* Lightest change. Maintains clarity while acknowledging coupling.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | Keep all 45 domains. No merges. Add cross-reference notes to overlapping domains. | No restructuring cost. Quick win. | Still forces analysis to repeat content across overlapping domains. |
| **2. The Smart Default** | Merge 41+42 → Observability & Alerting. Merge 23+24 → Data Storage. 45→43 domains. | Removes most redundant analysis burden. Simple merges. | Loss of granularity for caching-specific concerns. |
| **3. The Robust Choice** | Full restructuring: 6 tiers → 5 tiers (merge Scraping into Delivery). Merge all identified overlaps. 45→39 domains. | Clean structure. Every domain is distinct. | Major re-edit of the prompt. Existing users must re-learn the matrix. |
| **4. Max Performance** | Dynamic tier generation: agent generates tiers based on project type (e.g., "ML Project" gets a different tier structure than "Web App"). | Perfectly tailored analysis every time. | No standardization. Hard to compare analyses across projects. High LLM cost. |

#### 3. Decision Tree Visualization

```
[Start: Redundancy Reduction]
          │
  Is consistency across analyses important?
   ├── Yes ──► Smart Default (targeted merges)
   │            │
   │            └── Number of overlaps > 5?
   │                 ├── Yes ──► Robust Choice
   │                 └── No  ──► Smart Default
   └── No  ──► Max Performance (dynamic tiers)
```

---

## Tier 3: Loop Mechanics & Content Steps

*This tier covers Components 3 and 4 of the analysis brief: the LOOP_exec control flow and the LOOP_content steps.*

### Gap 5: No Convergence Criteria — Loop Can Cycle Wastefully

*The loop runs up to 5 iterations with only one evaluation question: "Did new gaps or missing domains emerge?" This is a weak convergence check. Without meaningful convergence criteria, the loop either terminates too early (missing gaps) or runs too long (wasting tokens on marginal improvements).*

#### 1. Decision Path

##### Q1: Should the loop have explicit **convergence criteria** beyond gap discovery?

- [ ] **YES**
    - *Why/Because:* "Did new gaps emerge?" is binary and negative — it only checks for MORE work, never for COMPLETENESS. Convergence should check: (a) analysis depth is sufficient (gaps have full decision trees), (b) cross-domain dependencies are traced, (c) prioritization is complete, (d) no new gaps emerged in last pass.
- [ ] **NO**
    - *Why/Because:* Gap analysis is inherently open-ended. Adding hard convergence criteria may cause the agent to stop early when there's still value to be found.
- *Alternative:* **Dual-phase loop: Phase 1 (discovery) for finding gaps, Phase 2 (deepening) for enriching them. Each phase has its own exit criteria.**
    - *Alternative Why/Because:* Separates breadth from depth. Prevents the loop from switching between finding new gaps and deepening existing ones in the same pass.

##### Q2: Should there be a **quality gate** between loop iterations?

- [ ] **YES — Each iteration must demonstrate improvement over the previous one**
    - *Why/Because:* Without a quality gate, the loop can produce the same output 5 times and "pass". Each iteration should show: (a) how it's different from the previous iteration, and (b) why that difference is an improvement.
- [ ] **NO**
    - *Why/Because:* Adds overhead. Sometimes the analysis is already complete after 1 pass and the remaining 4 are validation, not discovery.
- *Alternative:* **Checkpoint-based: After each pass, produce a 3-line delta summary. If delta is empty, terminate.**
    - *Alternative Why/Because:* Lightweight quality gate. Prevents wasted loops without heavy bureaucracy.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | Keep max 5 iterations. Add one convergence check: "Stop if no new gaps in last pass AND all existing gaps have at least one profile recommendation." | Minimal change. Catches the worst waste. | Still may produce shallow analyses. |
| **2. The Smart Default** | Dual-phase: 3 passes discovery (find gaps) → 2 passes deepening (enrich trees + trace deps). Each phase self-terminates when no meaningful changes occur. | Structured deepening. No wasted passes. | More complex loop logic. Requires state tracking across phases. |
| **3. The Robust Choice** | Full quality gate: each iteration produces a delta. If delta is empty for 2 consecutive passes, terminate (even if under 5). | Maximum efficiency. No unnecessary work. | Adds ~10% overhead for delta generation and comparison. |
| **4. Max Performance** | Dynamic iteration count (1-10) based on project complexity score. Simple projects get 1-2 passes, complex get 8-10. | Perfectly scaled effort. | Requires complexity estimation logic upfront. Risk of over-analysis on simple projects. |

#### 3. Decision Tree Visualization

```
[Start: Loop Convergence]
          │
  Is this a simple, well-defined project?
   ├── Yes ──► MVP (fixed 5, early exit if no new gaps)
   │            │
   │            └── All gaps have decision trees?
   │                 ├── Yes ──► Exit early (pass 2-3)
   │                 └── No  ──► Continue to 5
   └── No  ──► Smart Default (dual-phase)
                │
                └── Gaps have cross-domain deps mapped?
                     ├── Yes ──► Exit
                     └── No  ──► Continue deepening
```

---

### Gap 6: The "Challenge" Redundancy — 3 Identical Critique-Adjust Cycles

*Steps 2, 4, and 6 all follow the same pattern: Critique something, then Adjust it. Step 2 critiques domain selection, Step 4 critiques gap realism, Step 6 critiques question clarity. This creates a repetitive micro-loop within each macro-loop pass. After 5 passes, that's 15 critique-adjust sub-cycles.*

#### 1. Decision Path

##### Q1: Should Steps 2, 4, and 6 be collapsed into a single "Review & Refine" step?

- [ ] **YES — Replace 3 challenge steps with 1 unified review step**
    - *Why/Because:* The 3 steps are structurally identical. A single step that reviews "domains, gaps, and questions" together is more efficient and avoids the artificial separation of concerns.
- [ ] **NO — Keep separate**
    - *Why/Because:* Each challenge step targets a different level of abstraction. Merging them would cause the agent to conflate domain choice with question clarity, producing muddled analysis.
- *Alternative:* **Merge steps 2+4 (domain + gap review) but keep step 6 separate (question review).**
    - *Alternative Why/Because:* Domain choice and gap realism are closely related — your domain set determines what gaps you find. Question clarity is a downstream concern.

##### Q2: Should the challenge steps have **structured criteria** instead of open-ended critique?

- [ ] **YES — Each challenge step should use a rubric**
    - *Why/Because:* "Critique this" is vague. A rubric gives the agent specific things to check. E.g., Step 2 rubric: "Are there >3 domains? Is each domain mutually exclusive? Does each domain have at least one project-relevant gap?"
- [ ] **NO — Keep open-ended**
    - *Why/Because:* Rubrics constrain thinking. The best insights come from unconstrained analysis.
- *Alternative:* **Rubric as starting point, open-ended exploration as enhancement.**
    - *Alternative Why/Because:* Ensures baseline quality while allowing for novel insights.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | Keep all 3 challenge steps but give each a 3-point checklist instead of open-ended "Critique/Adjustment." | Light structure. Reduces cognitive load without collapsing. | Still 3 steps, but each is faster. |
| **2. The Smart Default** | Merge steps 2+4 into "Review Domain & Gap Selection." Keep step 6 as "Review Question Clarity." 6 steps → 5 steps. | Removes the most redundant pair. Keeps question review separate (different granularity). | Steps are now: Identify → Review → Draft → Simplify → Refine → Output. Cleaner. |
| **3. The Robust Choice** | Single "Review & Refine" step with a structured rubric covering domains, gaps, and questions. | Maximum efficiency. Rubric ensures coverage. | Risk of conflating levels of abstraction. Needs careful rubric design. |
| **4. Max Performance** | Dynamic step generation: agent chooses how many challenge steps based on analysis complexity. Simple: 1 review step. Complex: 3 separate ones. | Perfectly scaled review effort. | High cognitive load to decide the review structure. |

#### 3. Decision Tree Visualization

```
[Start: Challenge Structure]
          │
  How large/complex is the project?
   ├── Small (< 10 domains) ──► Robust Choice (1 merged step + rubric)
   ├── Medium (10-25 domains) ──► Smart Default (2 steps, merged domain/gap)
   └── Large (> 25 domains) ──► Keep 3 steps, add rubric to each
```

---

### Gap 7: Missing Steps — No Data Gathering, No Prioritization, No Validation

*The Step 1→7 flow jumps directly into "Identify Key MDAs" without first gathering context. There is no step for prioritizing gaps by impact. There is no step for validating the analysis against the original requirements.*

#### 1. Decision Path

##### Q1: Should a **Step 0: Context Gathering & Requirements Review** be added?

- [ ] **YES — Add before Step 1**
    - *Why/Because:* You can't identify gaps without understanding the project. Step 0 should: (a) read project documentation, (b) extract explicit requirements, (c) identify implicit assumptions, (d) determine analysis scope and depth.
- [ ] **NO — Step 1 already covers this**
    - *Why/Because:* "Extract project goals, technical stacks, and operational requirements" is already in Step 1. Dedicated step isn't needed.
- *Alternative:* **Expand Step 1's description to include explicit data gathering actions.**
    - *Alternative Why/Because:* No new step needed. Just make Step 1 more detailed.

##### Q2: Should a **Prioritization Step** be added?

- [ ] **YES — Add after gap identification, before output**
    - *Why/Because:* Without prioritization, the output is a flat list of gaps. Readers don't know what to address first. Each gap should be ranked: Critical/High/Medium/Low based on impact and likelihood.
- [ ] **NO — Prioritization is implicit in the profiles**
    - *Why/Because:* The 4 profiles (MVP→Max) implicitly show priorities by recommending different paths for different velocities. Adding explicit ranking is redundant.
- *Alternative:* **Add a single "Priority" field to each gap (Critical/High/Medium/Low) without a dedicated step.**
    - *Alternative Why/Because:* Lightweight prioritization. Adds ~5 words per gap.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | Expand Step 1 description. Add "P0/P1/P2" priority tag to each gap. No new steps. | Fast. Adds prioritization without restructuring. | Priority may be inconsistently applied. |
| **2. The Smart Default** | Add Step 0 (Context Gathering, 3 sub-steps). Add priority field to output template. Steps become 0-7 instead of 1-7. | Structured context gathering. Clear priorities. | Adds ~5 minutes per analysis for context gathering. |
| **3. The Robust Choice** | Step 0 (Context) + Step 4.5 (Prioritization & Dependency Mapping). Full 7→9 steps. | Thorough. Dependencies explicitly mapped before output. | Longer analysis time. More complex instruction set. |
| **4. Max Performance** | Dynamic step map: agent selects from a library of 12 possible steps based on project needs. | Maximum flexibility. Each analysis gets exactly the steps it needs. | Unpredictable output structure. Hard to standardize. |

#### 3. Decision Tree Visualization

```
[Start: Step Expansion]
          │
  Is the project well-documented?
   ├── Yes ──► Step 0 can be lightweight (read key docs)
   │            │
   │            └── Are there > 5 stakeholders?
   │                 ├── Yes ──► Robust Choice (full prioritization)
   │                 └── No  ──► MVP (tags only)
   └── No  ──► Smart Default (thorough context gathering)
                │
                └── Output consumed by decision-makers?
                     ├── Yes ──► Prioritization required
                     └── No  ──► Tags sufficient
```

---

## Tier 4: Output Format & Confrontation Design

*This tier covers Components 5 and 6 of the analysis brief: the Step 7 output template and the Dual-Agent Confrontation rule.*

### Gap 8: Output Template — No Executive Summary, No Priority, No JSON

*The current output template launches directly into "Tier X: Domain Name → Gap N → Decision Path → Profiles → Tree." There is no executive summary, no TL;DR, no prioritization, and no machine-readable format. For a document that can span 50+ pages, this is a significant usability gap.*

#### 1. Decision Path

##### Q1: Should the output template include a **front-page executive summary**?

- [ ] **YES — Add before Tier 1**
    - *Why/Because:* Decision-makers need a 1-page overview: project name, top 3-5 critical gaps, overall risk assessment, recommended action plan. Without it, they have to read the entire document to understand what matters.
- [ ] **NO — Keep current structure**
    - *Why/Because:* The analysis IS the executive summary. Adding another summary layer is redundant.
- *Alternative:* **Add a "TL;DR" box at the top with 3 bullet points and a risk score (1-5).**
    - *Alternative Why/Because:* Minimal overhead. Gives readers immediate orientation.

##### Q2: Should the template support **structured JSON output** alongside markdown?

- [ ] **YES — Add JSON schema and dual-output requirement**
    - *Why/Because:* Machine consumption. When the mda-analyst outputs to another agent (e.g., an orchestrator), JSON is parseable while markdown is not. A JSON schema allows the orchestrator to automatically process gap priorities, dependencies, and recommendations.
- [ ] **NO — Markdown only**
    - *Why/Because:* The primary consumer is human. JSON adds complexity to both the prompt and the implementation.
- *Alternative:* **JSON output when invoked as subagent, markdown when invoked directly.**
    - *Alternative Why/Because:* Best of both. The invocation context determines the format. Requires mode detection in the prompt.

##### Q3: Should each gap have an **overall risk score** (Likelihood × Impact)?

- [ ] **YES — Add Risk field to each gap**
    - *Why/Because:* Without risk scoring, all gaps appear equally important. A gap with high impact but low likelihood needs different attention than one with medium impact and high likelihood.
- [ ] **NO**
    - *Why/Because:* Risk scoring is subjective and may give false confidence. The profiles already communicate impact through implementation cost.
- *Alternative:* **Simple tag-based: "ACT NOW" / "PLAN" / "WATCH" / "IGNORE"**
    - *Alternative Why/Because:* Four clear action labels. Less subjective than numeric scoring. Maps to the 4-profile system.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | Add 3-bullet TL;DR at top. Add ACT NOW/PLAN/WATCH/IGNORE tag to each gap. No JSON. | Lightweight. Decision-makers get orientation. Actionable gaps. | No machine-readability. Summary is minimal. |
| **2. The Smart Default** | Add Executive Summary (1 page: scope, key findings, recommended actions). Add risk score (High/Med/Low) to each gap. No JSON. | Comprehensive human-readable output. Clear priorities. | ~15% longer output. Still no machine-readability. |
| **3. The Robust Choice** | Executive Summary + Risk scores + JSON dual-output. JSON schema defined in prompt frontmatter. | Both human and machine consumption. Future-proof. | ~25% longer output. JSON schema maintenance burden. |
| **4. Max Performance** | Executive Summary + Dynamic output format (agent chooses markdown, JSON, or both based on recipient). Risk scores + confidence intervals. | Maximum flexibility and expressiveness. | Unpredictable output. Hard to standardize consumption. |

#### 3. Decision Tree Visualization

```
[Start: Output Format]
          │
  Who is the primary consumer?
   ├── Human decision-maker ──► Smart Default (summary + risk)
   │                           │
   │                           └── Needs quick action?
   │                                ├── Yes ──► Add action labels (MVP)
   │                                └── No  ──► Smart Default
   ├── Another agent (orchestrator) ──► Robust Choice (JSON required)
   │                                    │
   │                                    └── Also human-read?
   │                                         ├── Yes ──► Dual format
   │                                         └── No  ──► JSON only
   └── Both ──► Robust Choice (dual format)
```

---

### Gap 9: Dual-Agent Confrontation — Underdefined and Optional

*The confrontation rule says "When planning complex system architectures, instantiate or simulate two instances." The "when" makes it optional. The structure is undefined (how do they debate? who goes first? how are conflicts resolved?). Two voices (Builder + Sceptic) may be insufficient for thorough analysis.*

#### 1. Decision Path

##### Q1: Should the confrontation be **mandatory** for all analyses?

- [ ] **YES — Always require Builder + Sceptic debate**
    - *Why/Because:* Gap analysis without debate is just listing. The confrontation is what uncovers hidden dependencies and blind spots. Making it optional means it will be skipped most of the time.
- [ ] **NO — Keep optional, expand criteria**
    - *Why/Because:* For simple projects, the confrontation adds overhead without proportional value. Keep the "complex" threshold but define it: "> 10 domains" or "> 3 stakeholders" or "critical system."
- *Alternative:* **Mandatory for Tier 1 (Strategic) and Tier 2 (Agent Behavior) gaps. Optional for the rest.**
    - *Alternative Why/Because:* Strategic and behavioral gaps have the most ambiguity. Technical gaps are more deterministic and benefit less from debate.

##### Q2: Should additional voices be added beyond Builder and Sceptic?

- [ ] **YES — Add User Advocate and Maintainer**
    - *Why/Because:* Builder and Sceptic cover "can we build it?" and "should we build it?" but miss: User Advocate ("will they use it?") and Maintainer ("can we keep it running?"). Four voices cover the full spectrum.
- [ ] **NO — Two voices are sufficient**
    - *Why/Because:* Builder and Sceptic represent the fundamental tension (progress vs. caution). Adding more voices creates noise and extends the analysis without proportional insight.
- *Alternative:* **Builder + Sceptic as mandatory. Third voice optional based on gap type.**
    - *Alternative Why/Because:* Flexibility without bloat. A security gap might benefit from a Security Expert voice. An API integration gap might benefit from a Developer Experience voice.

##### Q3: Should the debate have a **structured format** (who speaks when, how conflicts resolve)?

- [ ] **YES — Add turn-based debate with resolution rules**
    - *Why/Because:* Without structure, the debate is a free-form paragraph that may not cover key points. Structured format: (1) Builder presents position, (2) Sceptic challenges, (3) Builder responds, (4) Joint resolution with rationale.
- [ ] **NO — Keep free-form**
    - *Why/Because:* Rigid structure kills creativity. The best debaters find unexpected angles.
- *Alternative:* **Semi-structured: guided questions (3 per voice) with free-form discussion.**
    - *Alternative Why/Because:* Ensures coverage of key points while allowing exploration. Practical midpoint.

#### 2. Technical Recommendations & Profiles

| Profile | Recommendation | Why / Because | Downstream Impacts |
| :--- | :--- | :--- | :--- |
| **1. The MVP Level** | Builder + Sceptic, mandatory for all analyses. Free-form debate. Resolution in 2-3 sentences. | Simple upgrade. Confrontation always happens. | Free-form may miss structured points. No additional voices. |
| **2. The Smart Default** | Builder + Sceptic + User Advocate, mandatory. Semi-structured: 3 guided questions per voice, then free discussion. Resolution paragraph. | Three voices cover build/should/use. Semi-structured ensures depth. | More output per gap. Slightly longer analysis. |
| **3. The Robust Choice** | Builder + Sceptic + User Advocate + Maintainer, mandatory. Fully structured: turn-based (2 rounds each), then joint resolution with dissenting opinion recorded if no consensus. | Comprehensive. Every perspective captured. Dissent preserved. | Significantly longer output. May over-analyze simple gaps. |
| **4. Max Performance** | Dynamic voice selection: agent chooses voices based on gap type. Structured debate with automated facilitator. | Perfectly matched to each gap. Maximum insight per voice. | Complex to implement. High LLM cost for voice orchestration. |

#### 3. Decision Tree Visualization

```
[Start: Confrontation Design]
          │
  Is this a strategic/ambiguous gap?
   ├── Yes ──► Robust Choice (4 voices, structured)
   │            │
   │            └── Multiple stakeholders?
   │                 ├── Yes ──► Include User Advocate
   │                 └── No  ──► Builder + Sceptic sufficient
   └── No  ──► MVP (2 voices, free-form)
                │
                └── Security or compliance gap?
                     ├── Yes ──► Upgrade to Smart Default (3 voices)
                     └── No  ──► MVP
```

---

## Top 10 Prioritized Improvements (Ranked by Impact)

| Rank | Gap | Component | Impact Summary | Recommendation |
|:----:|-----|-----------|----------------|----------------|
| **1** | **Permission model contradiction** | Identity/Frontmatter | Agent cannot save its output without violating its own rules. Blocking. | Change `edit: deny` → `edit: "ask"` with directory allowlist for `docs/plans/`. |
| **2** | **Missing domains: Hardware, Security Hardening, Self-Improvement** | Domain Matrix | Critical architectural concerns invisible to analysis. | Add 3 new domains (or Security as new tier). Smart Default profile. |
| **3** | **No prioritization — flat gap list** | Output Template | Readers can't distinguish critical gaps from minor ones. | Add ACT NOW/PLAN/WATCH/IGNORE labels to each gap. Priority tag per gap. |
| **4** | **No convergence criteria — wasteful loop cycles** | Loop Control | Up to 5 passes even when no improvement after pass 2. | Add delta-based termination: exit if no meaningful changes in 2 consecutive passes. |
| **5** | **No executive summary** | Output Template | 50-page document with no TL;DR. Decision-makers can't skim. | Add 1-page executive summary: scope, top 5 gaps, risk score, action plan. |
| **6** | **Challenge step redundancy (3 identical critique loops)** | Content Steps | 15 critique-adjust sub-cycles per analysis. ~30% wasted effort. | Merge Steps 2+4 (domain/gap review). Keep Step 6 separate. 6→5 steps. |
| **7** | **No data gathering step** | Content Steps | Analysis begins without structured context gathering. | Expand Step 1 with explicit data gathering actions. Or add Step 0. |
| **8** | **Confrontation is optional and underdefined** | Confrontation | Most analyses will skip it. No structure for productive debate. | Make mandatory. Add 3 guided questions per voice. Include resolution paragraph. |
| **9** | **Missing JSON output format** | Output Template | No machine-readable output for agent-to-agent consumption. | Add JSON schema. Dual-format: JSON for agents, markdown for humans. |
| **10** | **No token/output size budget** | Operational Constraints | No limit on output size. Risk of 100+ page unreadable documents. | Add "Executive summary ≤ 1 page, detailed gap analysis ≤ 30 pages" guideline. |

---

## Summary of Component Health

| Component | Health | Critical Gaps | Action Required |
|-----------|--------|---------------|-----------------|
| 1. Identity & Frontmatter | ❌ Failing | Permission contradiction; description too generic | Reformat frontmatter, fix permission model |
| 2. Domain Matrix (45 domains) | ⚠️ At risk | 3 missing domains (hardware, security hardening, self-improvement); multiple overlaps | Add 3 domains, merge 2 pairs |
| 3. Loop Execution Control | ⚠️ At risk | No convergence criteria; no quality gate | Add delta-based termination |
| 4. Loop Content Steps | ⚠️ At risk | Challenge redundancy; missing data gathering and prioritization steps | Merge steps, add Step 0, add priority |
| 5. Output Template | ⚠️ At risk | No summary, no JSON, no priority, verbose | Add summary + JSON + priority labels |
| 6. Dual-Agent Confrontation | ⚠️ At risk | Optional; underdefined; 2 voices insufficient | Make mandatory, add structure, add User Advocate voice |
| 7. Operational Constraints | ✅ Passing (with gaps) | No token budget; dependency propagation format underspecified | Add size guidelines, format spec for deps |

---

## Final Recommendation

The mda-analyst prompt is **structurally sound but has critical usability and coverage gaps**. The #1 blocker is the permission model contradiction — the agent cannot persist its work without violating its own frontmatter. #2 is the missing domains that cause entire categories of risk to go unanalyzed. #3 is the lack of prioritization, which makes the output hard to act on.

**Immediate action (MVP upgrade):** Fix the permission model, add priority tags, add convergence criteria. This addresses 3 of the top 5 gaps with minimal prompt changes.

**Short-term (Smart Default upgrade):** Add the 3 missing domains, merge the 2 redundant domain pairs, add executive summary, make confrontation mandatory, merge the redundant challenge steps. This addresses all top 10 gaps but requires rewriting ~60% of the prompt.

**Long-term (Robust upgrade):** Add JSON output, add Step 0, add full prioritization framework, implement structured debate with 4 voices. This is a complete rewrite and should be treated as mda-analyst v2.0.
