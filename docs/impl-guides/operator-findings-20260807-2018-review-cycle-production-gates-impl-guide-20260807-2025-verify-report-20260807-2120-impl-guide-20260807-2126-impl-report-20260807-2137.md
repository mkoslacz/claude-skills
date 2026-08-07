# Implementation Report — npm-audit provenance reconciliation

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md`
- **Source finding:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md#IV-01`
- **Result commit:** `2865c72`
- **Toolkit version:** `7.1.1`
- **Runtime and workspace mode:** one high-reasoning Codex agent implemented the isolated card in the shared working directory; the orchestrator alone staged and committed its declared files.
- **Reasoning tier applied:** the guide requested `high`; the implementing agent ran on `gpt-5.6-sol` at `xhigh`, with no downgrade or mixed bundle.
- **Agent base:** `90da9d24f53666f5ec93f44d060e9790399ec542`, matching the repair-guide handoff state.
- **Final tests:** the focused audit-policy suite is `20/20`; full Node behavior is `230` passed, `0` failed, `4` skipped; the exact Node 22 coverage receipt passed for `234` tests. The actual sandboxed npm 11 transport response normalizes to `unavailable`, and an outside-sandbox live audit normalizes to clean.
- **Branch coverage (changed files):** the Node 22 native coverage receipt passed for `234` tests. The repository coverage checks remain `93%` for `references/finding_guard.py` and `89%` for `tools/*`.
- **Mutation score (changed files):** N/A — no mutation runner is configured. Removing either the reconciliation boundary or npm 11-envelope recognition independently makes its named policy test fail.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Version:** not bumped; this is a focused repair and version-bump authority remains with the operator.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md#IMPL-01` | implemented | `2865c72`; `clean` plus captured `1` and npm-11-unavailable plus captured `0` both persist `invalid`/`AUDIT_INVALID`; npm-11-unavailable plus `1` persists `unavailable`/`AUDIT_UNAVAILABLE`; vulnerable reports remain policy-driven for both `0` and nonzero status. |

## Architectural changes

- Observation classification now reconciles the retained canonical exit status before policy evaluation: a complete clean report requires status `0`, while canonical unavailability requires a nonzero status.
- The fail-closed npm 11 transport envelope is deliberately bounded to its exact key, type, and single-line message shape; lookalikes remain invalid rather than being mistaken for a service outage.
- Normalized v2 evidence is still written before every stable error return, and keeps raw stderr and outage text out of the normalized artifact.

## Validation

- `cd design-prototype/tools && node --test test/quality/npm-audit-policy.test.js` — `20/20` passed.
- `cd design-prototype/tools && npm run test` — `230` passed, `4` skipped, `0` failed.
- `cd design-prototype/tools && PATH=/opt/homebrew/opt/node@22/bin:$PATH npm run test:coverage` — passed, receipt for `234` tests.
- `npm run format:check`, `npm run lint`, and `git diff --check` — passed.
- The sandboxed retained capture returned `npm=1`, checker `AUDIT_UNAVAILABLE`, and normalized `observation: unavailable`; a live outside-sandbox capture returned `npm=0` and normalized `observation: clean`.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91`, `python3 -m coverage report --include='tools/*' --fail-under=83`, `finding_guard.py check`, payload budget, Ruff, mypy, and ShellCheck — passed.

## Warnings

- `tests.test_version_consistency.VersionConsistencyTests.test_version_copies_agree_on_the_live_tree` remains the pre-existing scope-gated drift: `version.txt` and `CHANGELOG.md` are `7.1.1`, while the committed `CLAUDE.md` Current state line is `7.1.0`. This repair did not alter it.

## Deviations from plan

None. The additional negative fixtures only pin the bounded npm 11 shape required by the card; CI, documentation, policy exceptions, public command interface, coverage baseline, and lifecycle artifacts were not changed.

## Failed / skipped cards

None. The four Node skips are the existing environment-dependent integration cases, not skipped implementation work.

## Follow-up

- Re-run independent measurement of the original production-gates guide. The prior red card is `IMPL-02`; the other prior-verified cards remain outside the remeasurement slice unless regression gates find a new in-scope issue.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md`
- Scope: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md#IMPL-01`
- State: `implemented`
- Evidence: `2865c72`; retained sandbox outage and live clean audit captures; Node 22 coverage receipt; focused policy suite
- Next: `/impl-verify docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`
