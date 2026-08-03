# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-03 08:57:05
- **Branch:** codex/lightweight-text-pipeline
- **Commit:** 82fc93f — docs: implementation report for the downgrade-coverage fix [IMPL-1]
- **Impl guide:** `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md`
- **Implementation report:** `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-impl-report-20260803-0844.md`
- **Source reports:** `docs/audits/latest-changes-review-20260803-0822.md`
- **Reviewer:** Claude (impl-verify skill) — independent agent that neither planned nor implemented
- **Toolkit version:** 5.3.1

Session-independence note: planning and implementation ran in one operator session with the
implementation delegated to a separate agent; this verification is a third, fresh agent context.
The skill's fresh-session requirement is satisfied through that fresh context, not through a
separate operator session.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 6 |
| DoD points met | 6 (100%) |
| Tests required | 4 (3 unit scenarios + 1 live-repo integration) |
| Tests existing | 5 (125% — one extra pins the grouped-ref edge) |
| Tests passing | 98 / 98 |
| Branch coverage (changed files) | N/A — no Python coverage tooling configured |
| Mutation score (changed files) | N/A tooling — 3 hand-built mutants measured instead, all killed |
| New findings (holistic audit) | 1 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md#IMPL-1` | verified | `4548bb1` verified at `82fc93f`. I rebuilt the whole matrix as my own CLI fixtures in scratch git repos (not the shipped ones): two downgrades with one IV row → exit 1 naming exactly the uncovered `…plan.md#IMPL-02`; both named (full ref + bare ID) → exit 0; bare mention only outside `## Findings` → exit 1; grouped `path#{IMPL-01,IMPL-02}` row → exit 0; `not checked` with zero findings → exit 0; downgrade with zero findings → exit 1; findings naming a different card (`IMPL-99`) → exit 1 naming both uncovered cards. Three planted mutants (bare-ID fallback dropped; refs collected from all lines; full revert to `ce00f0f`) are all killed by the shipped suite. All gates green: 98/98 unittest, `check --base HEAD` ok (17 findings / 17 cards), payload budget, ruff format/check, mypy. See IV-01: one adjacent corner is looser than before the fix |

---

## Per-card verification

### IMPL-1 — Require the downgrading report's findings to cover every downgraded card ✅

**Status:** The guard now derives coverage from the invariant per downgraded card — a finding row
for one regression no longer licenses a second — and every mandated scenario reproduces
independently; one adjacent corner (zero finding rows, prose mention) got looser and is carried as
IV-01.

**DoD checklist:**
- [x] Two-card downgrade with an IV row covering only one fails naming the uncovered card —
      `references/finding_guard.py:487-498`; shipped test
      `test_rejects_a_downgrade_whose_findings_cover_only_one_card`
      (`tests/test_finding_guard.py:652`) plus my own fixture A: exit 1, stderr names exactly
      `docs/impl-guides/plan.md#IMPL-02` and not `#IMPL-01`.
- [x] Both cards covered, one full ref and one bare ID, passes —
      `test_accepts_a_downgrade_whose_findings_name_every_card` (`tests/test_finding_guard.py:677`)
      plus my fixture B: exit 0. The bare form matches the committed precedent
      (`docs/impl-guides/runtime-and-contract-closure-impl-guide-20260802-2311-verify-report-20260803-0010.md:291`
      names its card as bare `IMPL-2` in the Source column).
- [x] A bare card ID only outside `## Findings` does not count —
      `_parse_findings` collects `finding_refs` solely from `_finding_sections` lines
      (`references/finding_guard.py:166-168`);
      `test_ignores_a_card_mention_outside_the_findings_section`
      (`tests/test_finding_guard.py:708`) plus my fixture C: exit 1.
- [x] `not checked` on a verified card passes with no finding required —
      `test_treats_not_checked_as_an_abstention_not_a_downgrade`
      (`tests/test_finding_guard.py:608`) plus my fixture E: exit 0.
- [x] Reverting only the guard change turns the new tests red — I ran the shipped suite against the
      `ce00f0f` guard in a scratch tree: exactly 4 tests redden, including both new reject-path
      tests (`…cover_only_one_card`, `…outside_the_findings_section`); the other two red are the
      pre-existing exact-match assertions updated to the new wording. The two new accept-path tests
      stay green under revert by design (they assert an empty error list).
- [x] Full Python gates pass at `82fc93f`, run by me: `python3 -m unittest discover -s tests -t .`
      98/98 OK; `finding_guard.py check --root . --base HEAD` ok (17 findings, 17 cards);
      `ruff format --check .` 369 files formatted; `ruff check .` clean; `mypy` clean
      (3 source files); `tools/skill_payload_budget.py` ok (largest 38,729 B, under the cap).

**Tests:**
- Unit: ✅ 4 new tests exist (confirmed against `ce00f0f` by method-name diff:
  `…cover_only_one_card`, `…name_every_card`, `…grouped_findings_ref…`, `…outside_the_findings_section`) —
  the 3 mandated scenarios plus the grouped-ref edge; all pass.
- Integration: ✅ `check --root . --base HEAD` green on the live repository at `82fc93f`.
- Non-vacuity: ✅ 3 hand-planted mutants, all killed by the shipped suite:

| Mutant (scratch copy, never the repo) | Result | Red tests |
|---|---|---|
| bare-ID fallback dropped from `_silent_downgrades` | killed | `…name_every_card` |
| `finding_refs` collected from all lines instead of `## Findings` sections | killed | 5 red, incl. `…outside_the_findings_section` |
| full revert of the guard change (`ce00f0f` version, current tests) | killed | 4 red, incl. both new reject-path tests |

**Edge cases:**
- ✅ Grouped `` `path#{IMPL-01,IMPL-02}` `` in a findings row counts for both —
  `test_counts_a_grouped_findings_ref_for_every_listed_card` plus my fixture D (exit 0).
- ✅ Findings naming a *different* card only — my fixture G (bare `IMPL-99` in the IV row): exit 1
  with two errors, each naming its own uncovered card.
- ✅ Downgrade with zero findings still fails —
  `test_rejects_a_reopening_verification_that_emits_no_finding` plus my fixture F (exit 1).
- ⚠️ Zero finding *rows* with a prose mention inside `## Findings` — accepted, though the pre-fix
  guard rejected it and the contract requires an emitted `IV-nn` finding. Carried as IV-01 below.

**Architecture:** ✅ The card's changes live in exactly the two owned files
(`references/finding_guard.py`, `tests/test_finding_guard.py`); the module stays dependency-free
stdlib (import block unchanged), and both new docstrings state the invariant and the why
(`_parse_findings` at `references/finding_guard.py:160-165`, `_silent_downgrades` at `:459-474`).
The orchestrator-level doc alignment (`references/review-lifecycle.md`, CLAUDE.md, CHANGELOG,
`version.txt` → 5.3.1) is outside the card's file list and disclosed as a deviation in the
implementation report — consistent with how prior rounds handled integration work.

**Notes:** The error message was tightened to "…requires an IV finding row naming it" and the
`REGRESSION_ROW` fixture now names its card — both disclosed deviations, both verified present.

---

## Holistic audit

### Consistency across cards — ✅
Single-card round; no cross-workstream surface. The new `finding_refs` field is populated in one
place and consumed in one place; no duplication introduced.

### Regressions — ⚠️
The full suite passes (98/98) and all committed lifecycle artifacts still check out
(`check --base HEAD` ok, 17/17). One behavioral corner regressed versus the pre-fix guard, found by
my own probe: a report that downgrades a committed-`verified` card and whose `## Findings` section
contains a prose mention of that card but **zero finding rows** now passes `check` (exit 0), while
the `ce00f0f` guard rejected exactly that document (exit 1, "requires an IV finding row"). With the
document accepted, `open` derives 0 open findings — the observed regression is tracked nowhere.
Recorded as IV-01; the realistic two-card loss class LCR-01 named is genuinely closed.

### Missed aspects — ✅
LCR-01 is the only finding in the source report and its recommended fixture ("downgrade both, emit
an IV row for one, expect an error naming the uncovered card") exists verbatim in spirit as
`DOUBLE_DOWNGRADE`. Note the origin of IV-01: the source report's fix text says the card must
appear "in the text of the downgrading report's `## Findings` section **rows**", while the guide's
step 1 relaxed that to `_finding_sections` **lines**; the implementation followed the guide
faithfully. The relaxation, not the implementation, opened the corner.

### Implementation cleanliness — ✅
No debug leftovers, commented-out code, or TODOs in the `4548bb1` diff. CHANGELOG entry for 5.3.1
present and accurate; `version.txt` bumped in a separate post-impl commit (`9d12293`); the
implementation report cites both. Commits carry the `[IMPL-1]` marker.

### Quality metrics — ⚠️ (tooling, not the change)
No Python coverage or mutation tooling is configured, so the dashboard values are N/A; the three
hand-built mutants stand in and all die. One accuracy note on the implementation report, not a
defect: its mutation-score line says "4 new tests redden without the guard change" — 4 tests do
redden, but only 2 of them are new (the reject-path pair); the other 2 are the pre-existing
exact-match assertions the report itself lists under deviations. The card-results cell
("revert-check reddens 4 tests") is exact.

### Security & performance of new code — ✅
No new I/O, subprocess, or input surface; the guard adds set lookups per downgraded card and two
regex passes per findings-section line. Suite runtime is unchanged (~5 s). No untrusted-input
handling changed.

### Contract-document consistency — ⚠️
`references/review-lifecycle.md:57-61` and the CLAUDE.md gotcha now both state the per-card rule,
and for every scenario with at least one finding row the checker enforces exactly what they say
(exact ref or bare ID, inside `## Findings`, per card). The one divergence is IV-01's corner: both
documents say an `IV-nn` finding/row **must be emitted**, but the checker only verifies the naming,
not that any finding row exists. The documents state the intended invariant correctly; the checker
under-enforces it by one step.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression | ⚠️ med. | IMPL-1 | `references/finding_guard.py:166-168`, `:492-497` | Downgrade coverage counts a mention on any line of a `## Findings` section, so a changed report that downgrades a committed-`verified` card and mentions it only in prose — with zero finding rows — passes `check` while emitting no `IV-nn` identity; `open` then derives the regression as closed, the exact silent-loss class. The pre-fix guard (`ce00f0f`) rejected that document; the fix inverted this corner while closing the two-card one. A realistic slip suffices: "## Findings — no new findings beyond the IMPL-2 regression." The contract (`references/review-lifecycle.md:58-60`) and the CLAUDE.md gotcha both require an emitted IV row, and the source fix text said section *rows*; the guide's step 1 relaxed rows to lines and the implementation followed the guide. | Count coverage only from finding rows: collect `finding_refs` from lines whose first cell matches `FINDING_ID` (the same rows that create identity). All committed reports and shipped fixtures name cards inside rows, so every current accept-path (bare, full, grouped) keeps passing while the zero-row rejection returns. Pin it with a fixture: downgrade + prose-only findings section → exit 1. |

## Recommendation

- ⚠️ **Requires fixes** — 1 finding to address. The card itself is verified: every DoD point holds
  under independent reproduction, the mandated loss class is closed, and the tests are proven
  non-vacuous by mutation. IV-01 is an adjacent corner the round reopened; run
  `/impl-guide docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md`
  to turn it into a fix card.

## Next step

`/impl-guide docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md`
in a new session to generate the IV-01 fix card, then `/start-impl` to execute it.

## Handoff
- Source: `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md`, `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-impl-report-20260803-0844.md`
- Scope: `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833.md#IMPL-1`, `IV-01`
- State: `verified`
- Evidence: `4548bb1 verified at 82fc93f; 98/98 python3 -m unittest discover -s tests -t .; finding_guard check --base HEAD ok (17/17); payload budget, ruff format/check, mypy clean; seven independent CLI fixtures reproduce every DoD scenario and three planted mutants (incl. full revert to ce00f0f) are killed by the shipped suite`
- Next: `/impl-guide docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md`
