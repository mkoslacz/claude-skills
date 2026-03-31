---
name: extended-code-review
description: >
  In-depth, multi-area code review of an entire project with an audit saved to file.
  Trigger when the user says: "extended code review", "full audit", "code review",
  "project audit", "review the project", "review the whole project",
  "przegląd kodu", "audyt projektu", "sprawdź projekt", "review całego projektu".
  The skill analyzes 22 areas covering quality, security, architecture, performance,
  error handling, observability, clean code, and more. The result is displayed
  to the user and saved in docs/audits/.
---

# Extended Code Review

Perform an in-depth review of this project. Analyze ALL source code — do not limit yourself to a handful of files. Read, grep, explore.

## PREPARATION

1. **Understand the project** — read README, CLAUDE.md, package.json / pyproject.toml / Cargo.toml / go.mod or equivalent.
2. **Read memory context** — follow "How to Read Memory" in `references/memory-schema.md` (relative to this skill). Focus on `feedback` memories (review style preferences, areas to skip or emphasize).
3. **Collect audit metadata** — run `git log -1 --format="%H %s" && git branch --show-current && date "+%Y-%m-%d %H:%M:%S"`.
4. **Determine the audit version** — check `docs/audits/code-review-report-v*.md`. Save as `v(N+1)`. If none exist, start from `v1`.
5. **Scan the entire codebase** — use `find`, `glob`, `grep` to build a complete picture.

---

## REVIEW AREAS

**Read the full 22-area checklist from `references/review-areas.md` (relative to this skill).** That file is the canonical source of what to review.

For each area: rate ✅ OK | ⚠️ needs improvement | ❌ problem. Provide location (file:line) and concrete fix.

**Key principles:**
- Apply rules **proportionally** to project size and maturity — don't demand enterprise patterns in a 200-line CLI tool
- Areas 17-22 (LLM/Agentic) — mark as N/A if the project has no AI components

---

## RESULTS OUTPUT PROCEDURE

1. Create `docs/audits/` if it does not exist.
2. Save the full report to `docs/audits/code-review-report-v{N}.md`.
3. Display the full report to the user in chat.
4. Provide the path to the saved file.

---

## RESPONSE FORMAT

```
# Code Review — Full Audit v{N}

## Audit Metadata
- **Date:** YYYY-MM-DD HH:MM:SS
- **Branch:** {branch name}
- **Commit:** {SHA} — {message}
- **Reviewer:** Claude (extended-code-review skill)

## Summary

3-5 sentences: what is good, what needs immediate attention, overall maturity assessment.

## Findings (sorted by severity)

| # | Area | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | ...  | ❌ crit. | file:line | ...    | ...            |
| 2 | ...  | ⚠️ med.  | file:line | ...    | ...            |
| 3 | ...  | 💡 low   | file:line | ...    | ...            |

## Details per Area

### 1. Code Quality & Clean Code — ✅/⚠️/❌
[details...]

### 2. Architecture & Design — ✅/⚠️/❌
[details...]

[...etc. for every area that has findings...]

## Quick Wins
3-5 changes to implement immediately with high impact.

## Strategic Recommendations
Larger changes requiring planning (refactor, migration, new tools).

## Technical Debt
Things that are not urgent now but will hurt in 3-6 months.

## Audit Statistics
- Files analyzed: N
- Findings: X critical, Y medium, Z low
- Areas ✅: [list]
- Areas ⚠️: [list]
- Areas ❌: [list]

## Suggested CLAUDE.md Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for shared sub-sections (Known Issues Updates, PI Additions, Tool & Workflow References). Add these audit-specific sub-sections:]

### Audit Baseline
- Maturity: {MVP / growing / production / mature}
- Findings: {X critical, Y medium, Z low}
- Areas OK / needing attention

### Pattern Gaps to Document
[Findings stemming from UNDOCUMENTED conventions — what Key Conventions should specify.]

### Architecture Clarifications
[If audit found architectural confusion — what to clarify in Architecture section.]

[Omit this section entirely if no updates are needed.]

## Suggested Memory Updates
[Follow `references/suggested-updates-template.md` (relative to this skill) for format and scope. Only user/feedback observations from this audit.]

[Omit this section entirely if nothing personal/feedback-worthy was discovered.]
```

---

## POST-REPORT: APPLY CLAUDE.md UPDATES

After saving the report, **apply the "Suggested CLAUDE.md Updates" directly to CLAUDE.md** — do not leave them as suggestions only. Specifically:

1. Read the current CLAUDE.md.
2. Apply Known Issues Updates (RESOLVED → remove, ADD → add with severity).
3. Apply Project Intelligence Additions (merge into existing PI sub-sections).
4. Apply Tool & Workflow References.
5. Apply any audit-specific sub-sections (Pattern Gaps, Architecture Clarifications).
6. Commit CLAUDE.md changes together with the report.

The "Suggested CLAUDE.md Updates" section stays in the report as a **record of what was changed** — but the changes are applied immediately, not deferred to session-wrap-up.

**Do NOT touch memory** — memory suggestions stay as suggestions for session-wrap-up to harvest.

---

## TIPS FOR THE REVIEWER

- **Be specific** — "file X, line Y, change Z to W". Not "consider improving error handling".
- **Prioritize** — not everything is critical. Focus on what actually hurts.
- **Pragmatism** — a 20-line util doesn't need a Strategy pattern. Match requirements to project size.
- **Don't repeat** — same problem in 10 places? Mention once with a list of locations.
- **Acknowledge good things** — a review is not a list of complaints.

## NEXT STEP

Suggest to the user: `/impl-guide docs/audits/code-review-report-v{N}.md` in a **new session** to turn findings into actionable implementation cards. The user should review the report first and decide which findings to act on. If CLAUDE.md updates are suggested above, apply them via `/session-wrap-up` at the end of this session, or manually before the next session.
