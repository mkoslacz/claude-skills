# Outcome Review — operator-findings-20260807-2018-review-cycle-production-gates

## Review moment

- **Date:** 2026-08-07 22:13:57
- **Branch:** main
- **Commit:** `abb5ff65dfabb3c449c10ef4ec2e714891eaa178` — docs: verify npm audit provenance repair
- **Source report:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`
- **Guide:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`
- **Findings:** 3 in source — 2 measured, 1 excluded (closing report marks its card `partial`: 1)
- **Reviewer:** Codex (outcome-review skill; fresh independent task)
- **Toolkit version:** 7.1.1

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-01` | `achieved` | the native coverage runner rejects an unsupported major before coverage comparison, while Node 22 produces the normal verified coverage receipt | no runtime-major contract exists; Node 26 reaches `COVERAGE_REGRESSION` at 74.86%, whereas Node 22 passes at 75.14% | `tests 17`, `pass 16`, `fail 0`, `skipped 1`; `the Node coverage wrapper rejects an unsupported runtime before evidence allocation or child spawn` passed; Node 22 emitted `{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":234,...}` and the command exited 0 | `cd design-prototype/tools && node --test test/quality/executable-quality.test.js && PATH=/opt/homebrew/opt/node@22/bin:$PATH npm run test:coverage` |
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-03` | `achieved` | a historical-only Class B with an exact verified prospective guard remains a visible settled baseline without a new EFF; an unresolved case emits a newly repairable EFF; legacy historical-only EFFs receive a proposed, never automatic, decision handoff | Class B blindly inherits the historical read; `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` and `#EFF-02` are open even though their observables can change only by editing immutable history | `Ran 289 tests in 24.537s` — `OK` | `python3 -m unittest tests.test_skill_behaviour tests.test_finding_guard` |

This table mints no identity. Both measured findings classified `achieved`, so no `EFF-nn` row is
owed. Every value above comes from the named command run against commit
`abb5ff65dfabb3c449c10ef4ec2e714891eaa178` during this review; no delivery or verification evidence
was reused as a measurement.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-02` | the paired closing report marks its claiming card `partial`, so this report carries no closure claim to measure; a later report closing the finding does not change eligibility for this exact source/closing pair | `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md#IMPL-02` |

The current `finding_guard.py open` reading lists none of the three source findings, but eligibility
for this run is constrained by the paired closing report: only `OP-01` and `OP-03` map to cards it
marks `verified`.

## Findings

None. Both measured findings classified `achieved`.

## Expected effects

None emitted this round — no `EFF-nn` row exists to carry one.

## Legacy historical-only EFF proposals

Proposal only: this block creates no lifecycle state, stays outside Handoff Scope, and records no
`## Finding decisions` row.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

The current open-set reading still lists both legacy refs as `unplanned`; no operator confirmation
was supplied in this run, so neither proposal was converted into a decision.

## Next step

None — every eligible observable moved as expected, and the excluded finding has no effect claim in
this closing report.

## Handoff

- Source: `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`, `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`
- Scope: none
- State: `reviewed`
- Evidence: commit `abb5ff65dfabb3c449c10ef4ec2e714891eaa178`; `python3 outcome-review/references/finding_guard.py open --root .`; `cd design-prototype/tools && node --test test/quality/executable-quality.test.js && PATH=/opt/homebrew/opt/node@22/bin:$PATH npm run test:coverage` — 16 passed, 1 skipped, then Node 22 receipt passed for 234 tests; `python3 -m unittest tests.test_skill_behaviour tests.test_finding_guard` — 289 tests, OK
- Next: none
