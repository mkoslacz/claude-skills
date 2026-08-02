# Implementation Verification Report — latest-changes-review 20260802-2214 impl-guide

## Verification moment
- **Date:** 2026-08-02 23:06:10
- **Branch:** `codex/lightweight-text-pipeline`
- **Commit:** `f291119` — docs: implementation report for latest-changes review [IMPL-1..IMPL-7]
- **Impl guide:** `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md`
- **Implementation report:** `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-impl-report.md`
- **Source reports:** `docs/audits/latest-changes-review-20260802-2214.md`
- **Reviewer:** Claude (impl-verify skill), session that did not implement any card
- **Toolkit version:** 5.2.0

**Independence boundary.** The implementation report's "Independent verification performed by the
orchestrator" section is implementer evidence and was not treated as lifecycle closure. Every
outcome below rests on fixtures built and run in this session against throwaway Git repositories,
plus a mutation pass that removed each claimed behaviour from a copy of the checker to prove the
committed tests are not vacuous. The file name carries a minute stamp so a later re-verification
round cannot rewrite it.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Implemented | 6 (86%) |
| ⚠️ Partial | 1 (14%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 20 |
| DoD points met | 20 (100%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | 47 / 47 |
| Independent adversarial cases run | 36 (36 passed) |
| Mutants planted / killed | 6 / 5 |
| Branch coverage (changed files) | N/A — no Python coverage tooling configured |
| Mutation score (changed files) | N/A — no mutation tooling configured; ad-hoc pass reported inline |
| New findings (holistic audit) | 4 |

## Completion score: 93%

`(6 * 1.0 + 1 * 0.5) / 7 * 100 = 92.9%`

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-1` | verified | `40872a1`; 9/9 independent fixtures — both rejections, both IV escape hatches, three repair directions, same-changeset silence, error names only the changed artifact; removing `_silent_downgrades` from `guard_changes` fails the suite |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-2` | verified | `a58b902`; the workflow step run verbatim against a real 4-commit repo — 8/8 base cases, and the computed base widens the guarded range from 1 file to 3 where `HEAD^` saw one |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-3` | verified | `7043072`; two same-day minute-stamped snapshots both pass with the first left intact, and the day-only name still deadlocks — the fix is non-vacuous |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-4` | verified | `dbcecff`; bare `check` catches a mutated committed artifact and matches explicit `--base HEAD` byte for byte, bare `open` stays a pure derivation on the same tree, zero-commit and non-Git roots warn and exit 0 |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-5` | verified | `dfa7cbe`; 8/8 fixtures across **both** path sources — `git mv`, rename destination with a space, `new finding.md`, `przegląd.md`, and a committed-diff-only edit of `przegląd raportu.md`; the legacy `line[3:]` parse provably mangles what `-z` preserves. See IV-02: the diff half carries no regression test |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-6` | partial | `7043072`; both named files carry the instruction and the card's 2/2 DoD is met, but the defect class is not closed — see IV-03 |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-7` | verified | `a314fe2`; both projection error paths and both open-states asserted, and deleting either projection guard from a copy of the checker turns the suite red |

---

## Per-card verification

### IMPL-1 — Close the verified-then-failed reopen gap — ✅

**Status:** The downgrade rule is enforced exactly where temporal order exists, and it does not
misfire on repairs.

**DoD checklist:**
- [x] Contract documents optimistic union + mandatory IV — `references/review-lifecycle.md:57-59`, 3 added lines against a cap of 5
- [x] impl-verify instructs emitting IV on downgrade — `impl-verify/SKILL.md:99-100`
- [x] Guard errors on a changed downgrade of a committed-verified card with zero findings — `references/finding_guard.py:447-481`
- [x] No error for the committed-failed → new-verified repair flow
- [x] Both directions tested; suite, ruff, mypy pass

**Adversarial fixtures (9/9):** committed `verified` → new `failed` with no findings rejected;
same for `blocked`; both accepted once the report carries an `IV-01` row; committed `failed`,
`blocked`, and `partial` → new `verified` all accepted, so a repair is never read as a downgrade;
both verifications in one uncommitted change set stays silent, matching the documented limitation;
the error line names `docs/impl-guides/v2.md` and never the immutable committed file, so it is
always fixable in the artifact being written.

**Non-vacuity:** deleting the `_silent_downgrades(...)` call from `guard_changes` fails 2 tests.

**Notes:** one gap outside the card — see IV-01. `partial` is the same contradiction as `failed`
and is neither rejected nor carried forward.

---

### IMPL-2 — Guard the full pushed range in CI — ✅

**Status:** The base computation is correct for every event shape and demonstrably widens coverage.

**DoD checklist:**
- [x] Push events guard the whole pushed range; branch-creation and force-push fall back cleanly
- [x] PR and manual dispatch behaviour unchanged
- [x] Contract test updated and passing — `tests/test_lightweight_contract.py:94-100` pins both the guard command and `id: guard-base`

**Adversarial fixtures (8/8):** the workflow's shell block was lifted verbatim, with only the two
`${{ }}` expressions bound to variables, and run against a real four-commit repository. Multi-commit
push resolves to `github.event.before`; single-commit push likewise; the all-zero SHA, an
unreachable SHA left by a force push, an empty `before`, `pull_request`, and `workflow_dispatch` all
fall back to `HEAD^`. The unreachable case was built from a real dangling commit object, not a
made-up SHA, so `git cat-file -e` was exercised the way CI exercises it.

**Range proof:** at the computed base `git diff --name-only` reports 3 changed files under
`docs/audits` where `HEAD^` reports 1 — the buried-mutation hole LCR-02 described is closed.

**Architecture:** ✅ `fetch-depth: 0` makes the base reachable; the repo's history is small.

---

### IMPL-3 — Minute-stamp the open-threads snapshot filename — ✅

**Status:** Both call sites carry the minute stamp and no active-skill reference to the day-only
name survives.

**DoD checklist:**
- [x] `open-threads/SKILL.md:32` and `README.md:100` show `open-threads-YYYYMMDD-HHMM.md`
- [x] Payload budget and contract tests pass

**Adversarial fixtures (3/3):** two same-day snapshots twelve minutes apart both pass the guard and
the first file is left byte-identical; the day-only name reproduces the original deadlock
(`committed lifecycle artifact is immutable`), which proves the change is load-bearing rather than
cosmetic. A grep across the repository outside `docs/` and history returns no day-only reference —
the two remaining hits are the audit and guide that describe the defect.

**Residual (not a finding):** two runs inside the *same minute* still collide. That case fails
closed with the immutability error rather than silently overwriting, so it is visible and
recoverable; the card's edge cases did not claim otherwise.

---

### IMPL-4 — `check` without `--base` must not silently skip guards — ✅

**Status:** Defaulting is correctly scoped to `check`, and the deviation on `open` is the right call.

**DoD checklist:**
- [x] Bare `check` inside a Git repo catches mutation of a committed artifact
- [x] Bare `check` on a non-Git root warns on stderr and exits 0
- [x] Existing tests, ruff, mypy pass

**Adversarial fixtures (6/6):** bare `check` on a mutated committed artifact exits 1 with
`committed lifecycle artifact is immutable`; bare `open` on that same tree exits 0 and emits no
guard error, so the documented in-progress-draft flows keep working; a repo with zero commits and a
non-Git root both print `warning: no Git HEAD to compare with; the immutability and Handoff guards
were skipped` and exit 0 — a warning, not a hollow `ok`; bare `check` and explicit `--base HEAD`
produce identical stderr and exit codes; `--help` advertises the default.

**Deviation assessed:** defaulting `check` but not `open` is correct, not a shortfall. `open` is
documented without a base in both `references/review-lifecycle.md` and `open-threads/SKILL.md`;
defaulting it would turn a pure derivation into a gate that fails on any in-progress draft. The
finding and the card title both scope to `check`.

**Non-vacuity:** disabling the default in a copy fails 3 tests.

---

### IMPL-5 — Parse `git status` renames and quoted paths correctly — ✅

**Status:** Both path sources are fixed and both were checked independently.

**DoD checklist:**
- [x] Untracked findings file with a space and no Handoff → `lifecycle rows require a complete Handoff`
- [x] `git mv` of a committed lifecycle artifact → `committed lifecycle artifact is immutable`
- [x] Existing tests, ruff, mypy pass

**Adversarial fixtures (8/8), separating the two sources the card conflated:**
- *status side* — `git mv` of a committed report reports the committed origin as immutable; the
  rename **destination** `renamed report.md` (with a space) enters the changed set and is guarded
  for a complete Handoff, which is what "add both ends" actually buys; `new finding.md` and
  `przegląd.md` both raise the Handoff error.
- *diff side, isolated from status* — a committed-then-mutated `przegląd raportu.md` (space **and**
  non-ASCII, clean worktree so `git status` is empty) raises the immutability error and the message
  prints the real path, not a `\304\205` escape. This exercises `git diff --name-only -z` alone.
- *non-vacuity* — the legacy parse yields `"docs/audits/new finding.md"` with the quotes embedded,
  which misses every dictionary lookup, where `_status_paths` yields the real path.

**Notes:** the diff-side fix works but is unguarded by the suite — see IV-02.

---

### IMPL-6 — Cards for persisting findings must cite all open recurrences — ⚠️ Partial

**Status:** The card's own DoD is met in full; the defect class it belongs to is not closed, and
the source finding stays open.

**DoD checklist:**
- [x] Both skills carry the instruction — `impl-guide/SKILL.md:73-74`, `redo-code-review/SKILL.md:237`
- [x] Wording names the multi-source mechanism, the `finding_guard.py open` enumeration, and the
      already-closed exclusion
- [x] Payload budget and contract tests pass

**Why not `verified`:** the consumer-side line in `impl-guide` Step 1.6 is conditional — it fires
only when *"a source row is persisting/worsened/regression vs. an earlier audit"*. That condition
needs the source report to mark the row. Only two producers make that mark:
`redo-code-review/SKILL.md:237` (added by this card) and `conversion-review` via
`references/conversion-review-modes.md:37`, which already qualifies every prior `CONV-nn` as
persists/improved/worsened/new. `ux-review/SKILL.md:29` (*"keep matching `UX-nn` IDs"*) and
`legal-review/SKILL.md:33` (*"a rerun preserves matching `LEG-nn` IDs"*) preserve identity across
reruns with no instruction to mark persistence, so a guide author reading their v2 report has
nothing to key the trigger on and the older identities keep accumulating as `unplanned`. That is
the exact mechanism LCR-06 describes, still live in two producers. Recorded as IV-03; the card is
not a failure, its scope was narrower than its class.

---

### IMPL-7 — Test coverage for projection parsing and open-states — ✅

**Status:** All four assertions exist, are isolated, and are load-bearing.

**DoD checklist:**
- [x] Both projection error paths asserted — `tests/test_finding_guard.py:270`, `:289`
- [x] Both open-states asserted — `tests/test_finding_guard.py:301-324` returns exactly
      `not attempted` for `CR-01` and `unplanned` for `CR-02`
- [x] Test suite, ruff, mypy pass

**Edge case honoured:** the duplicate-ref and dangling-ref cases use separate fixtures derived from
`MERGE`, so neither error masks the other. The happy-path test
(`test_accepts_a_projection_of_every_source_finding`) pins that a well-formed merge report produces
zero errors, which stops the error tests from passing for the wrong reason.

**Non-vacuity:** removing the duplicate-projection detection, and separately corrupting the
`missing projected finding` message, each turn the suite red.

---

## Holistic audit

### Consistency across cards — ✅
The three workstreams touched disjoint files, and the two that share `references/finding_guard.py`
(IMPL-1, IMPL-4, IMPL-5, IMPL-7) added three independent helpers — `_status_paths`,
`_default_base`, `_silent_downgrades` — with no overlapping call paths. No duplication was
introduced; `_status_paths` is the only new shared mechanism and it has exactly one caller.

### Regressions — ✅
47/47 tests pass (30 at baseline, +17). `python3 references/finding_guard.py check --root . --base
HEAD` → `ok (11 findings, 7 cards)`. `ruff format --check` → 335 files formatted; `ruff check` →
all checks passed; `mypy` → no issues in 3 source files. `skill_payload_budget.py` → total
239,219 B, largest `design-prototype` 38,729 B, no skill at or over the 50,000 B cap. The
optimistic-union closure is pinned by a dedicated test, so IMPL-1 did not drift `open_findings()`.

### Missed aspects — ⚠️
LCR-06's class is wider than IMPL-6's scope (IV-03). LCR-01's class is wider than IMPL-1's outcome
set (IV-01). Both are recorded below rather than silently absorbed. Independently of the guide,
running this verification exposed IV-04: the report format `impl-verify` prescribes cannot pass the
check `impl-verify` mandates.

### Implementation cleanliness — ✅
No TODO, FIXME, debug print, or commented-out block in the 4d6a783..HEAD diff; the only added
`print(` is the intentional `_print_open` / warning output. `CHANGELOG.md`, `CLAUDE.md`,
`AGENTS.md`, and `README.md` were updated in the same round, and `version.txt`, `AGENTS.md:70`, and
`CLAUDE.md:123` agree on `5.2.0`. No migrations exist in this repository.

### Quality metrics — ⚠️
No Python coverage or mutation tooling is configured, so the dashboard rows are `N/A`, matching the
implementation report. In place of a gate, six mutants were planted in a throwaway copy of the
checker, one per behaviour the round claimed to add; five were killed by the committed suite and
one survived (IV-02).

### Security & performance of new code — ✅
No new inputs, endpoints, or network calls. The three helpers shell out to `git` through the
existing `_git` wrapper with argument lists, never a shell string. `_status_paths` walks a bounded
record list once; `_silent_downgrades` is O(artifacts × cards). `check --base HEAD` on this
repository stays sub-second.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Incomplete class | ⚠️ medium | IMPL-1 | `references/finding_guard.py:474-476`; `references/review-lifecycle.md:57-59` | The downgrade rule covers only `failed` and `blocked`. A later verification marking a committed-`verified` card `partial` is the same contradiction — an independent verifier stating the DoD is not met — yet it passes `check` and vanishes from `open`, which reports the finding closed. Reproduced end to end: committed `verified`, new report `partial`, `check` exits 0, `open` prints `0 / 1`. | Add `partial` to the downgrade set in `_silent_downgrades` and to the contract sentence. Leave `not checked` out — abstention is not contradiction. |
| IV-02 | Missing test | 💡 low | IMPL-5 | `references/finding_guard.py:405-420`; `tests/test_finding_guard.py` | The `-z` fix on the `git diff` side has no regression test. Deleting `"-z"` from the diff invocation leaves all 47 tests green, while the same deletion on the status side turns 5 tests red. The behaviour is correct today (proved independently against a committed non-ASCII path) but unguarded, in the one defect class whose defining property is that misses are silent. | Add one test that commits a report at a path holding a space and a non-ASCII character, mutates and commits it, and asserts the immutability error on a clean worktree so only the diff side can produce it. |
| IV-03 | Incomplete class | 💡 low | IMPL-6 | `ux-review/SKILL.md:29`; `legal-review/SKILL.md:33` | `impl-guide` Step 1.6 only fires when the source report marks a row as persisting. `ux-review` and `legal-review` instruct preserving matching IDs across reruns but never instruct marking persistence, so their re-audits emit new identities with no recurrence signal and the older ones stay `unplanned`. `redo-code-review` and `conversion-review` already carry the mark; these two do not. | Add the one-line producer instruction from `redo-code-review/SKILL.md:237` to `ux-review` and `legal-review`, or make `impl-guide` Step 1.6 unconditional by having it consult `finding_guard.py open` for every versioned source report. |
| IV-04 | Contract deadlock | ⚠️ medium | holistic | `impl-verify/SKILL.md:193`; `references/finding_guard.py:21` | The report template this skill prescribes opens each per-card section with `### IMPL-1: {title}`, and `CARD_HEADING` (`^###\s+(IMPL-\d+):`) reads that as a **card definition**. A verification report written exactly as documented is therefore rejected by the mandatory lossless check with `IMPL-n has no exact source finding reference`, once per card — a documented workflow deadlocking against its own integrity gate, the same class as LCR-03 and `…2226.md#LCR-02`. Hit while writing this very report; isolated afterwards in a two-case fixture where the only difference between a passing and a failing report is that heading. | Change the template's detail heading to a non-colliding form (`### IMPL-n — {title}`, no colon, as used below) so card identity is created only by a guide. Add a contract test asserting that a report following the template passes the guard, so the template and the parser cannot drift apart again. |

## Recommendation

⚠️ **Requires fixes** — 6 of 7 cards verified, 1 partial, 4 new findings. The round's substance
holds up under adversarial testing: every mandated behaviour was reproduced independently, and
every claimed fix except one is pinned by a test that fails when the fix is removed. IV-01 to IV-03
are scope edges of what was built; IV-04 is a pre-existing skill/parser collision this
verification was the first to execute into.

## Next step

`/impl-guide` over this report together with the two unplanned audits, so the four remaining
originals and these three findings are planned in one pass.

## Handoff
- Source: `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md`, `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-impl-report.md`
- Scope: `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7}`, IV-01, IV-02, IV-03, IV-04
- State: `partial`
- Evidence: `f291119; 47 unit tests, 36 independent adversarial fixtures, 6 planted mutants (5 killed), finding_guard check --base HEAD ok`
- Next: `/impl-guide docs/impl-guides/latest-changes-review-20260802-2214-impl-guide-verify-report-20260802-2306.md`
