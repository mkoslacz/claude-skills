# Implementation Report — v10 critical closure

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md`
- **Source report:** `docs/audits/code-review-report-v10.md`
- **Result commit:** `8b9def9` (version bump `3f38ef7`)
- **Toolkit version:** 5.4.1
- **Runtime and workspace mode:** Claude Code; shared working directory — one implementation agent
  owning `references/finding_guard.py`, `tests/test_finding_guard.py`,
  `design-prototype/tools/quality/npm-audit-policy.json`; orchestrator integrated and committed
- **Reasoning tier applied:** standard (both workstreams); no degradation
- **Agent bases:** agent reported `d231b8dd…` on `main`, matching expected base `d231b8d`; no
  mismatch
- **Baseline tests:** 101 Python / 69 Node
- **Final tests:** 108 Python (+7) / 69 Node
- **Branch coverage (changed files):** N/A Python tooling; Node coverage ratchet passed with
  receipt
- **Mutation score (changed files):** N/A tooling; surgical revert-checks per card (below)
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md#IMPL-1` | implemented | `8b9def9`; `--no-renames` in `_changed_paths`; 2 new tests (pure rename, rename+edit) redden on surgical flag revert (2 red / 38 green) |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md#IMPL-2` | implemented | `8b9def9`; `_visible_lines()` fence filter wired into both read paths; 5 new tests redden on surgical unwire (5 red / 35 green); live corpus byte-identical (65 findings / 23 cards, all 45 `open` rows identical pre/post) |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md#IMPL-3` | implemented | `8b9def9`; exception 1119441 (owner, expires 2026-09-30); `check-npm-audit.js` on fresh audit → exit 0 "accepted 1 advisory paths with 1 approved exceptions"; Node 69/69 after the orchestrator decoupled the CLI policy tests from the live policy file |

Fix level: inline (each defect has a single enforcement point).

## Architectural changes
None. `finding_guard` gained a line-level fence filter (`_visible_lines`) applied on both artifact
read paths; the fence-opener rule (marker + at most one info token) is load-bearing and documented.

## Warnings
- The guide's IMPL-2 DoD cited "65 findings / 20 cards" — written before the guide itself added 3
  cards; the operative criterion ("live corpus unchanged by the code change") was applied at 65/23.

## CLAUDE.md Changes Made
Two gotchas added (fence-opener one-token rule; npm-audit CLI tests must never couple to the live
policy file); Current-state version aligned to 5.4.1; CHANGELOG entry for 5.4.1.

## Deviations from plan
- IMPL-2: naive any-rest fence openers swallowed the v10 guide's own wrapped prose lines starting
  with backticks (measured: its Handoff went inert); the implemented opener accepts the marker plus
  at most one info token, keeping the committed corpus byte-identical.
- IMPL-3: the guide scoped only the policy file, but `test/quality/npm-audit-policy.test.js` passes
  the LIVE policy to CLI cases with fixture audits, so any real exception reddens the suite
  (structural conflict found by the agent, who stopped at its ownership boundary). The orchestrator
  decoupled the four CLI cases onto a temp empty-policy fixture (comment explains why) and ran
  Prettier; CI still validates the live policy every run via the real audit step.

## Failed / skipped cards
None.

## Follow-up
- Independent `/impl-verify` for this guide.
- CR-04..CR-45 remain open in `docs/audits/code-review-report-v10.md` for owner triage.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md#{IMPL-1,IMPL-2,IMPL-3}`
- State: `implemented`
- Evidence: `8b9def9; 108/108 Python, 69/69 Node, guard ok (65/23), all format/lint/type gates clean`
- Next: `/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md`
