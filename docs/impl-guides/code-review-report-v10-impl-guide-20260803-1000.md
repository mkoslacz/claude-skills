# Implementation Guide — v10 critical closure

**Source report:** `docs/audits/code-review-report-v10.md`
**Generated:** 2026-08-03 10:00
**Severity filter:** critical — only ❌ findings become cards; CR-04..CR-45 remain open in the
source report and are deliberately not planned here.
**Toolkit version:** 5.4.0

### IMPL-1: Enumerate both ends of committed renames in the immutability guard

**Source:** `docs/audits/code-review-report-v10.md#CR-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — finding guard
**Reasoning tier:** standard

#### Context
`_changed_paths` runs `git diff --name-only -z --diff-filter=AMDR` with rename detection active, so
a committed `git mv` of a committed lifecycle artifact emits only the destination path;
`_active_at_ref` never sees the vanished source and `check --base <pre-rename>` exits 0. Two review
agents probe-verified the bypass and the fix independently. Uncommitted renames and committed
deletes are already caught.

#### What to do
1. Add `--no-renames` to the `git diff` invocation in `_changed_paths` so A+D pairs enumerate
   separately; the old path then trips the existing immutable-artifact error.
2. Add a committed-rename regression test beside the existing uncommitted-rename test (pattern:
   `test_rejects_a_committed_mutation_at_a_non_ascii_path` — commit the rename, run against the
   pre-rename base, expect the old path flagged immutable). Revert-check the guard change.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] Committed rename of a committed active artifact fails `check` naming the old path
- [ ] Uncommitted-rename and committed-delete behavior unchanged (existing tests green)
- [ ] Reverting only the flag turns the new test red
- [ ] Full Python gates pass

#### Edge cases
- Rename with content edits in the same commit (R + M semantics) must also enumerate both ends.
- Renames outside the guarded directories stay irrelevant.

#### Test scenarios
- **Unit:** committed pure rename → error; committed rename+edit → error; existing suite green.

#### Dependencies
- Blocked by: none · Blocks: nothing

### IMPL-2: Stop parsing fenced code blocks as lifecycle state

**Source:** `docs/audits/code-review-report-v10.md#CR-02`
**Severity/Priority:** ❌ critical
**Workstream:** A — finding guard
**Reasoning tier:** standard

#### Context
`parse_artifact` scans raw lines, so a document quoting a `## Card verification` table inside a
```` ```markdown ```` fence (with complete Handoff) passes `check` and silently closes the real
card — probe-verified (`open` 0/1 with no verification performed). Quoted `## Findings` /
`## Handoff` fail loud; the verification variant is silent closure.

#### What to do
1. In `parse_artifact` (or a helper on the read path), drop lines inside fenced regions before any
   section scanning: track fence state for ``` and ~~~ openers per CommonMark basics (a fence closes
   only on a matching-or-longer marker of the same character; an unclosed fence runs to EOF).
   Keep it stdlib and ~10 lines; docstring states the invariant (quoted text creates no identity).
2. Regression tests: fenced `## Card verification` closing a committed card → no closure and no
   outcomes parsed (open still lists the finding); fenced `## Findings` → no phantom identity;
   fenced `## Handoff` → not treated as the artifact's Handoff; an unclosed fence swallows the rest
   of the file rather than leaking state; a ~~~ fence variant.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] The probe document (quoted Card verification + real Handoff) no longer closes the card
- [ ] Fenced Findings/Handoff variants parse to nothing; unfenced behavior byte-identical on the
      live corpus (`check --base HEAD` still ok, 65 findings / 20 cards)
- [ ] Reverting only the fence filter turns the new tests red
- [ ] Full Python gates pass

#### Edge cases
- Indented (4-space) fences inside list items — follow the leading-whitespace tolerance CommonMark
  allows (up to 3 spaces); do not attempt full CommonMark, state the boundary in the docstring.
- A fence marker inside an inline code span is out of scope (line-level scan; document it).

#### Test scenarios
- **Unit:** the five fixtures above; **Integration:** live-repo `check` unchanged.

#### Dependencies
- Blocked by: none · Blocks: nothing

### IMPL-3: Unblock the npm-audit gate with a reviewed exception

**Source:** `docs/audits/code-review-report-v10.md#CR-03`
**Severity/Priority:** ❌ critical
**Workstream:** B — audit policy
**Reasoning tier:** standard

#### Context
Advisory 1119441 (`uuid` <11.1.1, moderate, buffer bounds in v3/v5/v6 generation) newly matches the
lockfile-pinned transitive `uuid@9.0.1` under `firebase-admin@13.10.0`; the policy's empty
exception list makes `check-npm-audit.js` exit 1, so the CI prototype job fails on the next push.
The alternative fix is a semver-major `firebase-admin@14` bump — a deliberate-pin decision the
protected design-prototype boundary reserves for the owner, so the exception path is the right
scope here.

#### What to do
1. Add one exception entry to `design-prototype/tools/quality/npm-audit-policy.json` in exactly the
   schema the policy checker and `test/quality/npm-audit-policy.test.js` enforce: advisory 1119441,
   the affected package/paths, a justification naming the transitive-only exposure and the blocked
   major, owner `Mateusz Koślacz`, and a review/expiry date of `2026-09-30` (before expiry the
   owner either bumps firebase-admin 14 or renews consciously).
2. Run the policy checker against a fresh `npm audit --json` capture and the policy test suite;
   both must pass. Do not touch package.json or the lockfile.

#### Scope
- Files: `design-prototype/tools/quality/npm-audit-policy.json`

#### Definition of Done
- [ ] `node quality/check-npm-audit.js <fresh audit json>` exits 0 with the exception recorded
- [ ] `npm run test` (includes the policy schema test) green; no dependency files changed
- [ ] The entry carries owner and expiry so the exception cannot rot silently

#### Edge cases
- If `npm audit` reports additional advisories beyond 1119441 at run time, stop and report instead
  of adding blanket exceptions.

#### Test scenarios
- **Unit:** policy schema test green; **Integration:** checker exit 0 on fresh audit output.

#### Dependencies
- Blocked by: none · Blocks: nothing

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.

### Round 1
- **Agent 1 — Workstream A: finding guard** — IMPL-1, IMPL-2 — files: `references/finding_guard.py`,
  `tests/test_finding_guard.py` — complexity: S — reasoning: standard
- **Workstream B: audit policy** — IMPL-3 — files:
  `design-prototype/tools/quality/npm-audit-policy.json` — complexity: S — reasoning: standard
  (disjoint files; may run in the same agent sequentially)

### Round 2 (sequential) — Integration
- Full Python + Node gates, lossless check, commit, version bump.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1     | 1 | IMPL-1, IMPL-2, IMPL-3 | S | standard | none |
| 2     | 1 sequential | integration | S | standard | Round 1 |

## Handoff
- Source: `docs/audits/code-review-report-v10.md`
- Scope: `docs/audits/code-review-report-v10.md#{CR-01,CR-02,CR-03}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md`
