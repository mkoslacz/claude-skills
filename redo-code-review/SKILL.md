---
name: redo-code-review
description: >
  Re-audit of the codebase with comparison to the previous version. Generates a delta report.
  Trigger when user says: "redo code review", "re-review", "review again",
  "next review iteration", "check again", "compare with previous audit".
  IMPORTANT: This skill MUST analyze code from scratch — do not rely on context
  from the current session. The user expects code changes between iterations.
---

# Redo Code Review — Delta Audit

Perform a full re-audit of the codebase and compare results with the previous iteration.

## CRITICAL REQUIREMENT

**DO NOT rely on memory from the current session.** The user has made code changes between audits. You must:
- Read all code from scratch
- Read the previous audit report from file (not from memory)
- Evaluate the current state independently

## PROCEDURE

### Step 1: Find the previous audit

1. Check `docs/audits/` — find the `code-review-report-v*.md` file with the highest version number.
2. Read it in FULL. Extract:
   - Number of findings per severity (critical, medium, low)
   - List of findings with their ID, area, and severity
   - Commit SHA from which it was generated
   - Audit statistics
3. If no previous audit exists — inform the user and suggest running `/extended-code-review` instead.

### Step 2: Perform a full audit

Run a full audit following the IDENTICAL template as `/extended-code-review` — all 25 areas. Do not skip, do not shorten. This must be a full-fledged audit, not a diff.

### Step 3: Compare with the previous audit

For each finding in the new audit, determine its status:
- **NEW** — did not exist in the previous audit
- **PERSISTS** — existed before and still exists (same problem, same location)
- **WORSENED** — existed before but became more severe (e.g., low -> medium)
- **IMPROVED** — existed before but severity decreased

For each finding from the PREVIOUS audit that DISAPPEARED:
- **FIXED** — the problem was resolved
- **REMOVED WITH CODE** — the file/function was deleted (does not count as a fix)

### Step 4: Generate the report

Save as `docs/audits/code-review-report-v{N+1}.md` and display to the user.

---

## REPORT FORMAT

```
# Code Review — Full Audit v{N} (Delta)

## Audit metadata
- **Date:** YYYY-MM-DD HH:MM:SS
- **Branch:** {branch}
- **Commit:** {SHA} — {message}
- **Previous audit:** v{N-1} from {date} (commit {SHA})
- **Reviewer:** Claude (redo-code-review skill)

## Change Dashboard

### Severity breakdown

| Metric                   | v{N-1} | v{N} | Delta  | Trend |
|--------------------------|--------|------|--------|-------|
| Critical                 | X      | Y    | +/-Z   | ↑/↓/→ |
| Medium                   | X      | Y    | +/-Z   | ↑/↓/→ |
| Low                      | X      | Y    | +/-Z   | ↑/↓/→ |
| **Total findings**       | X      | Y    | +/-Z   | ↑/↓/→ |

### Overall trend

Based on the delta of critical and medium findings, assess the overall direction:
- **Improving** — critical and medium counts decreased
- **Stable** — critical and medium counts unchanged (or changes cancel out)
- **Degrading** — critical and medium counts increased

**Overall trend: {Improving / Stable / Degrading}**

### Flow of statuses

| Status         | Count | Findings                          |
|----------------|-------|-----------------------------------|
| Fixed          | N     | #1 (desc), #5 (desc), ...        |
| New            | N     | #12 (desc), #14 (desc), ...      |
| Persists       | N     | #3 (desc), #7 (desc), ...        |
| Worsened       | N     | #4: low->medium (desc), ...      |
| Improved       | N     | #9: medium->low (desc), ...      |
| Removed w/code | N     | #6 (file deleted), ...           |

### Additional metrics

| Metric                           | v{N-1} | v{N} | Delta |
|----------------------------------|--------|------|-------|
| Files analyzed                   | X      | Y    | +/-Z  |
| Areas OK                         | X      | Y    | +/-Z  |
| Areas needing improvement        | X      | Y    | +/-Z  |
| Areas with problems              | X      | Y    | +/-Z  |
| Files >500 lines                 | X      | Y    | +/-Z  |
| Files >1000 lines                | X      | Y    | +/-Z  |
| Fix rate (fixed/previous total)  | —      | X%   | —     |
| Regression rate (new/total)      | —      | X%   | —     |
| Tech debt (estimate)             | X items| Y items | +/-Z |

---

## Summary

3-5 sentences: what improved, what degraded, whether the direction is right.

## Findings (sorted by severity)

| # | Area | Severity | Status | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | ...  | Critical | New/Persists/Worsened | file:line | ... | ... |
| 2 | ...  | Medium   | New/Persists | file:line | ... | ... |

## Fixed since v{N-1}

| # (prev) | Area | Was | What was fixed |
|-----------|------|-----|----------------|
| #1        | ...  | ... | ...            |

## Details per area
[full details as in extended-code-review]

## Quick wins
3-5 changes that can be implemented immediately.

## Strategic recommendations
Larger changes that require planning.

## Tech debt
What does not hurt now but will in 3-6 months.

## Audit statistics
[as in extended-code-review + delta metrics]
```

---

## GUIDELINES

- **Be honest** — if new code introduced new problems, say so plainly. A delta audit is not meant to praise.
- **Acknowledge progress** — if something was fixed, highlight it clearly. Motivation matters.
- **Do not inflate** — if a finding disappeared because the entire file was deleted, that is not a "fix" — it is "removed with code."
- **Stable IDs** — match findings from the previous audit by location and description, not by number (numbers may shift).
