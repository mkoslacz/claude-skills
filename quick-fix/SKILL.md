---
name: quick-fix
description: >
  Fast review of recent changes (diff/staged/last N commits) — not the whole project.
  Checks only the changed code against the relevant subset of review areas.
  Trigger when the user says: "quick fix", "check my changes", "review the diff",
  "review what I wrote", "quick review", "check this", "look at my changes",
  "sprawdź zmiany", "szybki przegląd", "quick check".
  Optional argument: scope — "staged", "unstaged", "last 3 commits", a branch name,
  or a file path. Defaults to all uncommitted changes (staged + unstaged).
---

# Quick Fix — Diff Review

Fast review of ONLY the changed code. Not a full project audit — that's `/extended-code-review`. This skill checks what you just wrote.

## SCOPE DETECTION

Determine what to review based on the argument or default:

| Argument | Git command | What's reviewed |
|----------|-------------|-----------------|
| (none) | `git diff HEAD` | All uncommitted changes (staged + unstaged) |
| `staged` | `git diff --cached` | Only staged changes |
| `unstaged` | `git diff` | Only unstaged changes |
| `last N commits` | `git diff HEAD~N..HEAD` | Last N commits |
| branch name | `git diff main..{branch}` | All changes on branch vs main |
| file path | `git diff HEAD -- {path}` | Changes in specific file(s) |

If the diff is empty — tell the user and stop.

## PROCEDURE

### Step 1: Get the diff

1. Run the appropriate git diff command based on scope.
2. Also run `git diff --stat` (same scope) to get the file list and change size.
3. If CLAUDE.md exists — read it to understand project conventions.

### Step 1b: Read memory context (if exists)

If `~/.claude/projects/{project}/memory/MEMORY.md` exists, scan it for `feedback` memories (review preferences, known acceptable patterns) that should influence what you flag or skip.

### Step 2: Read full context of changed files

For each changed file, read the FULL file (not just the diff) — you need surrounding context to judge whether the change fits.

### Step 3: Review against relevant areas

**Read `references/review-areas.md` from the skill directory.** Do NOT review all 22 areas — only the ones relevant to the changes:

| If the diff contains... | Review areas |
|-------------------------|-------------|
| Business logic | 1 (Quality), 7 (Errors), 9 (Readability) |
| API endpoints | 5 (Security), 15 (Data Integrity), 9 (Readability) |
| Database queries/models | 6 (Performance), 14 (Concurrency), 15 (Data Integrity) |
| Tests | 4 (Tests) |
| Config / env | 10 (Configuration) |
| CI/CD / deploy | 11 (DevOps) |
| Dependencies | 13 (Dependencies) |
| Prompts / LLM code | 17-22 (LLM areas) |
| UI components | 6 (Performance), 9 (Readability) |
| Any new file | 1 (Quality), 3 (Duplication), 16 (Bloat) |

Always include: **1 (Quality)** and **7 (Error Handling)** — they apply to every change.

### Step 4: Check for common diff-specific issues

Beyond the area checklist, specifically look for:
- **Forgot something** — changed a function signature but didn't update all callers
- **Debug leftovers** — console.log, print(), debugger, TODO without context
- **Incomplete error handling** — new happy path without error path
- **Missing tests** — new logic without tests (check project conventions for when tests are expected)
- **Convention drift** — new code doesn't match existing patterns in the file
- **CLAUDE.md pattern deviation** — if CLAUDE.md was read in Step 1, compare new code against documented conventions. Flag: "CLAUDE.md says X (section), but this code does Y"
- **Security** — new inputs without validation, new endpoints without auth

### Step 5: Output

Display findings inline — no file saved (this is a quick check, not an audit).

---

## RESPONSE FORMAT

```
## Quick Fix — {scope description}

**Diff size:** {N files changed, +X/-Y lines}
**Areas reviewed:** {list of relevant area numbers}

### Findings

| # | Severity | File:Line | Problem | Fix |
|---|----------|-----------|---------|-----|
| 1 | ❌ | src/api/users.ts:42 | SQL injection — user input in raw query | Use parameterized query |
| 2 | ⚠️ | src/auth.ts:15 | Empty catch block swallows error | Log error with context |
| 3 | 💡 | src/utils.ts:8 | Magic number 86400 | Extract to SECONDS_PER_DAY constant |

### Pattern Deviations (if CLAUDE.md exists)

| # | CLAUDE.md Section | Documented Convention | Actual Code | File:Line |
|---|-------------------|----------------------|-------------|-----------|
| 1 | Key Conventions > Error Handling | Use AppError class | Raw throw new Error() | src/api/users.ts:42 |

[Only include if deviations found. Omit section entirely if code follows all documented conventions.]

### Summary
{1-3 sentences: is this change safe to commit/merge, or does it need fixes first}

[One of:]
- ✅ **Looks good** — no critical issues, safe to proceed.
- ⚠️ **Minor issues** — {N} items to consider. Proceed with awareness.
- ❌ **Needs fixes** — {N} issues to address before committing.
```

---

## GUIDELINES

- **Speed > completeness.** This is a 2-minute check, not a 30-minute audit. Focus on what matters.
- **Only review changed code.** Don't flag pre-existing issues in unchanged parts of the file unless the change makes them worse.
- **Be actionable.** Every finding must say exactly what to fix and where.
- **Don't nitpick.** Style preferences that aren't in the project's linter config are not findings.
- **No file output.** Print to chat only — this is ephemeral feedback, not an audit record.

## NEXT STEP

Suggest based on findings:
- **Looks good:** commit and carry on — **this session**.
- **Minor issues:** fix them now and re-run `/quick-fix` — **this session**.
- **Systemic problems found:** consider `/extended-code-review` in a **new session** for a full audit.
- If this review revealed a recurring pattern or user preference worth remembering, save it via `/session-wrap-up` at end of session.
