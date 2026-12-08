# Redo code review — report template blocks

Read this file only when a step that cites it applies. `redo-code-review/SKILL.md` owns the
report format; this file holds static template text moved out of it unchanged, so the skill's
invocation stays inside its context budget.

## Change Dashboard block

Insert this block, from its `## Change Dashboard` heading through the last metrics row, at the
position the report template names.

```
## Change Dashboard

### Severity breakdown

| Metric                   | v{N-1} | v{N} | Delta  | Trend |
|--------------------------|--------|------|--------|-------|
| Critical                 | X      | Y    | +/-Z   | ↑/↓/→ |
| Medium                   | X      | Y    | +/-Z   | ↑/↓/→ |
| Low                      | X      | Y    | +/-Z   | ↑/↓/→ |
| **Total findings**       | X      | Y    | +/-Z   | ↑/↓/→ |

### Overall trend

**{Improving / Stable / Degrading}** — based on critical + medium finding counts.

### Flow of statuses

| Status                | Count | Findings                          |
|-----------------------|-------|-----------------------------------|
| Verified resolved     | N     | CR-01 (linked verification), ... |
| Not observed at ref   | N     | CR-05 (no closure claim), ...    |
| Improved              | N     | CR-09: medium->low (desc), ...   |
| Persists              | N     | CR-03 (desc), CR-07 (desc), ...  |
| Worsened              | N     | CR-04: low->medium (desc), ...   |
| Regression            | N     | CR-X was verified resolved, came back |
| New (in new code)     | N     | CR-12 (desc) — in code changed since v{N-1} |
| New (in old code)     | N     | CR-14 (desc) — deeper audit found in unchanged code |
| Removed w/code        | N     | CR-06 (file deleted), ...        |
| Adopted               | N     | CR-08 (new convention followed), ... |

### Additional metrics

| Metric                           | v{N-1} | v{N} | Delta |
|----------------------------------|--------|------|-------|
| Files analyzed                   | X      | Y    | +/-Z  |
| Areas OK                         | X      | Y    | +/-Z  |
| Areas needing improvement        | X      | Y    | +/-Z  |
| Areas with problems              | X      | Y    | +/-Z  |
| Branch coverage (changed files)  | X%     | Y%   | +/-Z  |
| Mutation score (if available)    | X%     | Y%   | +/-Z  |
| Verification rate (verified/previous total) | —   | X%   | —     |
| Regression rate (regressions/verified)  | —      | X%   | —     |
| New code defect rate (new-in-new/total) | —      | X%   | —     |
| Audit depth gain (new-in-old/total)     | —      | X%   | —     |
```

## Delta convention sub-sections

Insert these three sub-sections, unchanged, at the end of the report's `## Suggested CLAUDE.md Updates` section, before its omission line.

```
### Conventions That Worked
[Patterns in CLAUDE.md where code improved between audits — confirms documentation is effective.]

### Conventions That Were Ignored
[Patterns in CLAUDE.md still violated — documentation needs to be clearer or enforced via linting/tests.]

### New Patterns to Document
[Patterns that emerged organically in improved code but aren't in CLAUDE.md yet.]
```
