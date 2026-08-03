# Implementation Guide — latest-changes-review 20260802-2214

**Source:** docs/audits/latest-changes-review-20260802-2214.md
**Generated:** 2026-08-02
**Severity filter:** none — all 7 findings (3 ⚠️, 4 💡) become cards
**Toolkit version:** 5.1.0

Context for all cards: the derived finding graph landed in `37c5d90` and the review confirmed the
architecture is sound ("warto"). These cards close the remaining semantic gaps, not redesign
anything. Respect the cost boundary in `references/review-lifecycle.md`: no new persisted state, no
new dependencies, and keep additions to `references/review-lifecycle.md` tight — that file ships
with every skill invocation (5,134 B today).

---

## Workstream A — guard semantics and hardening

All four cards touch `references/finding_guard.py` and/or `tests/test_finding_guard.py`, so they
run sequentially in one workstream. Suggested order: IMPL-7 (pure tests, safe baseline) → IMPL-5 →
IMPL-4 → IMPL-1 (semantic change last). No hard dependencies between them.

### IMPL-1: Close the verified-then-failed reopen gap

**Source:** `docs/audits/latest-changes-review-20260802-2214.md#LCR-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — guard semantics and hardening
**Model:** opus

#### Context
`open_findings()` in [finding_guard.py:454-459](references/finding_guard.py) unions verification
outcomes across reports with no ordering. Once any report marks a card `verified`, a later
re-verification marking it `failed`/`blocked` cannot reopen the source finding — the regression is
silently hidden unless the verifier also emits a new `IV-nn` row. This is the exact loss class the
system promises to prevent. The review chose the zero/small-code path: keep closure semantics as
they are, make the IV row mandatory on downgrade, and have the guard enforce that mandate.

#### What to do
1. In `references/review-lifecycle.md` (verification outcomes section): state that the outcome
   union is optimistic — `verified` closes even if other outcomes exist — and that a verification
   report which assigns `failed`/`blocked` to a card previously marked `verified` MUST emit at
   least one `IV-nn` finding carrying the regression. Keep it to a few lines.
2. In `impl-verify/SKILL.md`: one instruction line in the same spirit (near the `IV-nn` guidance
   at the top or in Step 3b Regressions): downgrading a previously verified card requires an IV
   finding row.
3. In `finding_guard.py`, enforce it in `guard_changes()` — the base comparison is what gives you
   temporal order, which the orderless union lacks. Predicate: a changed/new artifact whose
   `verifications` assign `failed` or `blocked` to a card that an **unchanged committed** artifact
   marks `verified` must have a non-empty `findings` list; otherwise error. Do NOT fire on the
   legitimate repair sequence (committed `failed` report + new `verified` report) and do not
   produce errors that point at immutable committed files — the error must always be fixable in
   the changed artifact.
4. Do not change the closure rule in `open_findings()` itself — the mandatory IV finding carries
   the regression forward as new open work; existing open-state tests must keep passing.

#### Scope
- Files: `references/finding_guard.py`, `references/review-lifecycle.md`, `impl-verify/SKILL.md`,
  `tests/test_finding_guard.py`

#### Definition of Done
- [ ] Contract documents optimistic union + mandatory IV on downgrade (≤5 added lines)
- [ ] impl-verify instructs emitting IV on downgrade (1–2 lines)
- [ ] Guard errors when a changed verification report downgrades a committed-verified card and
      emits zero findings; error message names the changed artifact
- [ ] No error for the committed-failed → new-verified repair flow
- [ ] New tests cover both directions; all existing tests, ruff, and mypy pass

#### Edge cases
- Both reports arrive in the same change set (no committed `verified` side) — the predicate stays
  silent; acceptable, document in the test if cheap.
- `blocked` counts as a downgrade exactly like `failed`.
- The guard checks findings *presence*, not content — a downgrading report with an unrelated
  finding passes mechanically. Accepted limitation; the contract text carries the intent.

#### Test scenarios
- **Unit:** git fixture — commit verify-report(verified), add second verify-report(failed) without
  findings → error; same with an IV Findings table + Handoff → ok; commit verify-report(failed),
  add verify-report(verified) → no error.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-4: `check` without `--base` must not silently skip guards

**Source:** `docs/audits/latest-changes-review-20260802-2214.md#LCR-04`
**Severity/Priority:** 💡 low
**Workstream:** A — guard semantics and hardening
**Model:** sonnet

#### Context
[finding_guard.py:494-497](references/finding_guard.py) — without `--base`, `check` skips both the
immutability guard and the "lifecycle rows require a complete Handoff" guard and prints a plain
`ok`, giving false comfort.

#### What to do
1. Default `--base` to `HEAD` when the root is a Git work tree (probe via the existing `_git`
   helper, e.g. `rev-parse --is-inside-work-tree`); when it is not, print a stderr warning that
   the immutability and Handoff guards were skipped, and keep exit 0.
2. Rationale for defaulting rather than warn-only: every documented flow already passes
   `--base HEAD` explicitly (README, CLAUDE.md, AGENTS.md, lifecycle contract, open-threads), so
   the default only changes bare human invocations — the exact case the finding calls false
   comfort. Explicit `--base` behavior is unchanged.
3. Update the argparse help text to reflect the default.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] Bare `check` inside a Git repo catches mutation of a committed artifact (test via `main()`
      or a small testable entry refactor)
- [ ] Bare `check` on a non-Git root warns on stderr and exits 0 on a clean tree
- [ ] Existing tests, ruff, mypy pass

#### Edge cases
- Repo with zero commits: `HEAD` does not resolve — treat like non-Git (warn, skip) rather than
  erroring out.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-5: Parse `git status` renames and quoted paths correctly

**Source:** `docs/audits/latest-changes-review-20260802-2214.md#LCR-05`
**Severity/Priority:** 💡 low
**Workstream:** A — guard semantics and hardening
**Model:** sonnet

#### Context
[finding_guard.py:392](references/finding_guard.py) parses porcelain v1 lines as `line[3:]`.
Rename entries (`R  old -> new`) and quoted paths (spaces, special characters) yield bogus path
strings that silently miss dictionary lookups — an untracked findings file with a quoted path
escapes the Handoff guard.

#### What to do
1. Switch `_changed_paths()` to `git status --porcelain=v1 -z --untracked-files=all` and parse
   NUL-separated records: `-z` disables quoting, and for `R`/`C` entries the record is followed by
   one extra NUL-separated ORIG_PATH record.
2. Add both the new and the original path of a rename to the changed set (the new file needs the
   Handoff check; the old path is a disappearing committed artifact).

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] Untracked findings file with a space in its name and no Handoff → "complete Handoff" error
- [ ] `git mv` of a committed lifecycle artifact (staged rename) → "immutable" error
- [ ] Existing tests, ruff, mypy pass

#### Edge cases
- Trailing empty record after the final NUL — skip empties when splitting.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-7: Test coverage for projection parsing and open-states

**Source:** `docs/audits/latest-changes-review-20260802-2214.md#LCR-07`
**Severity/Priority:** 💡 low
**Workstream:** A — guard semantics and hardening
**Model:** sonnet

#### Context
[test_finding_guard.py:93-215](tests/test_finding_guard.py) never exercises `## Finding
projection` parsing/validation, and the `unplanned` / `not attempted` open-states are never
asserted. The merge-reviews/open-threads enforcement path is live but untested.

#### What to do
1. Add a merge-report fixture (presentation artifact with a `## Finding projection` table and a
   Handoff whose Scope holds the projection refs, mirroring the merge-reviews output shape) and
   assert both error paths: duplicate projection refs, and a projection ref to a nonexistent
   finding ("missing projected finding").
2. Add one `open_findings()` assertion covering `unplanned` (finding with no guide) and
   `not attempted` (guide exists, no implementation/verification rows). Follow the existing
   fixture-string style in the file.

#### Scope
- Files: `tests/test_finding_guard.py`

#### Definition of Done
- [ ] Both projection error paths asserted; both open-states asserted
- [ ] Test suite, ruff, mypy pass

#### Edge cases
- Keep the duplicate-ref and dangling-ref cases in separate fixtures so one error does not mask
  the other.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Workstream B — CI guard base

### IMPL-2: Guard the full pushed range in CI, not just the last commit

**Source:** `docs/audits/latest-changes-review-20260802-2214.md#LCR-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — CI guard base
**Model:** sonnet

#### Context
[tests.yml:28](.github/workflows/tests.yml) runs the guard with `--base HEAD^` under
`fetch-depth: 2`. On `push` events this guards only the last commit: a multi-commit push with a
buried edit of a committed lifecycle artifact passes CI, and later local checks compare against
the new HEAD, so the mutation is never caught. PR events are already covered (merge ref's `HEAD^`
is the base branch). Note: `tests/test_lightweight_contract.py::test_ci_runs_the_lossless_guard`
pins the exact current command string and must move with this change.

#### What to do
1. In the `markdown-toolkit` job, compute the guard base in a step before running it: on `push`
   use `github.event.before`; fall back to `HEAD^` when `before` is all zeros (branch-creation
   push) or when the SHA is not reachable after fetching (force push that discarded it); keep
   `HEAD^` for `pull_request` and `workflow_dispatch`.
2. Make sure the base commit is actually present: either deepen the checkout (`fetch-depth: 0` —
   this repo's history is small, and the current depth-2 shallowness is the root of the bug) or
   fetch the `before` SHA explicitly with a fallback.
3. Update the pinned assertion in `tests/test_lightweight_contract.py` so it still proves CI runs
   the guard with a base, without pinning a base that no longer exists.

#### Scope
- Files: `.github/workflows/tests.yml`, `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] Push events guard the whole pushed range; branch-creation and force-push fall back cleanly
      instead of failing the job on a missing SHA
- [ ] PR and manual dispatch behavior unchanged
- [ ] Contract test updated and passing; YAML is valid (job runs on this branch's push)

#### Edge cases
- `github.event.before` == `0000…0` (new branch), unreachable `before` after force push, and
  `workflow_dispatch` (no `before` at all) — all must resolve to the `HEAD^` fallback.

#### Test scenarios
- **Integration:** CI run on this branch's push passes; the updated contract test fails if the
  guard step or its base computation is removed.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Workstream C — skill contract docs

### IMPL-3: Minute-stamp the open-threads snapshot filename

**Source:** `docs/audits/latest-changes-review-20260802-2214.md#LCR-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — skill contract docs
**Model:** sonnet

#### Context
[open-threads/SKILL.md:32](open-threads/SKILL.md) saves `docs/audits/open-threads-YYYYMMDD.md`
while mandating rebuild on every run and a lossless check after saving — a second run on the same
day rewrites a committed artifact and the guard correctly fails with "immutable". A documented
workflow deadlocks against its own integrity gate.

#### What to do
1. Change the snapshot filename to `open-threads-YYYYMMDD-HHMM.md` in `open-threads/SKILL.md`
   (step 5), consistent with latest-changes-review naming.
2. Update the same pattern in the artifact table at [README.md:100](README.md).
3. Grep for any remaining day-only `open-threads-YYYYMMDD` reference outside `docs/` and history.

#### Scope
- Files: `open-threads/SKILL.md`, `README.md`

#### Definition of Done
- [ ] Both files show the minute-stamped pattern; no active-skill reference to the day-only name
      remains (existing committed snapshots in `docs/audits/` stay untouched)
- [ ] Payload budget and contract tests pass

#### Edge cases
- The `# Open review threads — YYYY-MM-DD` H1 inside the output template is presentation only —
  leave as is.

#### Dependencies
- Blocked by: none. Blocks: nothing.

### IMPL-6: Cards for persisting findings must cite all open recurrences

**Source:** `docs/audits/latest-changes-review-20260802-2214.md#LCR-06`
**Severity/Priority:** 💡 low
**Workstream:** C — skill contract docs
**Model:** sonnet

#### Context
[redo-code-review/SKILL.md:20-24](redo-code-review/SKILL.md) — a persisting finding is re-emitted
in each audit under the same label but a new identity (`…-v{N}.md#CR-nn`). Unless the follow-up
guide cites every open recurrence, older identities stay `unplanned` forever and `open` output
accumulates one duplicate per re-audit round. The multi-source card mechanism (a card may carry
several `**Source:**` refs) already supports the fix; no skill instructs anyone to use it this way.

#### What to do
1. In `impl-guide/SKILL.md` Step 1 (parse the source report): add one instruction — when a source
   row is marked as persisting/worsened/regression relative to earlier audits, bind the card to
   every open recurrence of that finding as additional exact `path#ID` sources; enumerate open
   recurrences with `finding_guard.py open`.
2. In `redo-code-review/SKILL.md` (GUIDELINES "Stable IDs" bullet or Step 5): add one line noting
   that a preserved label is still a new identity per audit version, and downstream guides must
   cite all open recurrences.
3. Keep both additions to 1–2 lines each — both files are under the byte budget but every line
   costs context on each invocation.

#### Scope
- Files: `impl-guide/SKILL.md`, `redo-code-review/SKILL.md`

#### Definition of Done
- [ ] Both skills carry the instruction; wording names the multi-source mechanism
- [ ] Payload budget and contract tests pass

#### Edge cases
- A recurrence already closed by verification must NOT be cited — only open recurrences.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: guard semantics and hardening** — IMPL-7, IMPL-5, IMPL-4, IMPL-1
  (sequential, in that order) — files: `references/finding_guard.py`,
  `references/review-lifecycle.md`, `impl-verify/SKILL.md`, `tests/test_finding_guard.py` —
  complexity: M — model: opus
- **Agent 2 — Workstream B: CI guard base** — IMPL-2 — files: `.github/workflows/tests.yml`,
  `tests/test_lightweight_contract.py` — complexity: S — model: sonnet
- **Agent 3 — Workstream C: skill contract docs** — IMPL-3, IMPL-6 — files:
  `open-threads/SKILL.md`, `README.md`, `impl-guide/SKILL.md`, `redo-code-review/SKILL.md` —
  complexity: S — model: sonnet

### Round 2 (sequential) — Integration
- Full Python gate suite from CLAUDE.md: unittest discover, `finding_guard.py check --root .
  --base HEAD`, `tools/skill_payload_budget.py`, ruff format/check, mypy. The Node suite is
  untouched by these cards; CI covers it.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 3 parallel | 7 | M + S + S | opus, sonnet, sonnet | none |
| 2     | 1 sequential | integration | S | opus | Round 1 |

## Handoff
- Source: `docs/audits/latest-changes-review-20260802-2214.md`
- Scope: `docs/audits/latest-changes-review-20260802-2214.md#{LCR-01,LCR-02,LCR-03,LCR-04,LCR-05,LCR-06,LCR-07}`
- State: `planned`
- Evidence: `planned at 1e99076; lossless check passed`
- Next: `/start-impl docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md`
