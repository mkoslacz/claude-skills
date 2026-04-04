# Implementation Guide — Latest Changes Review Findings

**Source:** Conversation (latest-changes-review of merge-reviews skill + supporting file updates)
**Date:** 2026-04-04

---

### IMPL-1: Explicit severity mapping table for product review proposals

**Source:** conversation#1
**Severity/Priority:** ⚠️ medium
**Workstream:** A — merge-reviews skill

#### Context
The merge-reviews skill guidelines mention "P0 = medium, P1 = low, P2 = low" buried in a bullet point alongside the merge rule "take the higher severity". This creates ambiguity: the mapping applies to standalone items too (not just merged ones), but it reads like a merge-only rule. For impl-guide compatibility, every item in the unified findings table needs a clear severity icon, not a priority label.

#### What to do
1. In `merge-reviews/SKILL.md`, add a standalone severity mapping table in the PROCEDURE section (between Step 2 and Step 3, or at the start of Step 3) — before de-duplication happens:

   | Product review priority | Mapped severity |
   |------------------------|-----------------|
   | P0 | ⚠️ med. |
   | P1 | 💡 low |
   | P2 | 💡 low |

   Critical (❌) is reserved for code review findings with actual bugs/security issues.

2. Remove the severity mapping from the GUIDELINES section (the "Product proposals map to severity" bullet) — it's now in the procedure where it belongs.
3. Keep the "Severity is the max" guideline as-is — it's the merge rule, separate from the mapping.

#### Scope
- Files: `merge-reviews/SKILL.md`

#### Definition of Done
- [ ] Severity mapping is a visible table in the procedure section
- [ ] No duplicate mapping exists in guidelines
- [ ] "Severity is the max" guideline is unchanged

#### Edge cases
- Product review gaps (not proposals) don't have P0/P1/P2 — they have severity directly. The mapping only applies to development proposals.

#### Test scenarios
- **Manual:** Read the skill and verify a first-time user can unambiguously determine the severity of any product review item without cross-referencing guidelines.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: Clarify de-duplication scope across all collected items

**Source:** conversation#2
**Severity/Priority:** ⚠️ medium
**Workstream:** A — merge-reviews skill

#### Context
Step 3 collects items from 6 sources (findings, quick wins, strategic recs, technical debt, proposals, gaps, product quick wins). Step 4's de-duplication only describes merging "findings/proposals" — it's unclear whether quick wins from code review are de-duplicated against product quick wins, or whether strategic recommendations are checked against roadmap items.

#### What to do
1. In `merge-reviews/SKILL.md` Step 4, add an opening sentence: "De-duplication applies across ALL items collected in Step 3, regardless of their original section."
2. Add a note that merged items should appear in the Unified Findings table (the main table), not in the Quick Wins or Strategic Recommendations sections — those sections contain only non-duplicated items from their respective reports.

#### Scope
- Files: `merge-reviews/SKILL.md`

#### Definition of Done
- [ ] Step 4 explicitly states de-duplication covers all collected items
- [ ] The relationship between Unified Findings table and the sub-sections (Quick Wins, Strategic Recs) is clear — no item appears in both

#### Edge cases
- A code review quick win and a product quick win that address the same thing should merge into the Unified Findings table, not stay duplicated across both Quick Wins lists.

#### Test scenarios
- **Manual:** Given a code review with "extend .gitignore" as a quick win and a product review with "improve developer safety" as a gap — if they overlap, one merged entry in Unified Findings, not two entries in separate sections.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: Fix README workflow — separate heavy reviews into own sessions

**Source:** conversation#3
**Severity/Priority:** 💡 low
**Workstream:** B — README

#### Context
The "existing codebase" workflow shows Session 2 running both `/extended-code-review` and `/product-review`. Both are heavy context consumers — extended-code-review with 24-area parallel agents can fill the context window on larger projects. The README itself says "each skill gets its own session" in the paragraph below, contradicting the example.

#### What to do
1. In `README.md`, split Session 2 into two sessions:
   ```
   Session 2:  /extended-code-review → /session-wrap-up
   Session 3:  /product-review → /session-wrap-up
   Session 4:  /merge-reviews → /impl-guide → /session-wrap-up
   ```
2. Renumber subsequent sessions accordingly.

#### Scope
- Files: `README.md`

#### Definition of Done
- [ ] Each heavy review skill gets its own session in the workflow example
- [ ] Session numbering is consistent
- [ ] The explanatory paragraph below still makes sense

#### Edge cases
- For small projects, both reviews could fit in one session. The README shows the safe default — users can optimize.

#### Test scenarios
- **Manual:** Read the workflow and verify no session runs two context-heavy skills.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: merge-reviews skill** — IMPL-1, IMPL-2 — files: `merge-reviews/SKILL.md` — complexity: S
- **Agent 2 — Workstream B: README** — IMPL-3 — files: `README.md` — complexity: S

### Round 2 (sequential) — Integration
- Verify all changes, re-read both files to confirm consistency

| Round | Agents | Cards | Complexity | Dependencies |
|-------|--------|-------|------------|--------------|
| 1     | 2 parallel | 3 | S | none |
| 2     | 1 sequential | integration | S | Round 1 |
