# Operator findings — Review Cycle production gates

**Generated:** 2026-08-07 20:18:02 +0200
**Source:** operator request 2026-08-07 to correct the three production-readiness gaps while exercising `review-cycle` as a `capability` entry; `review-cycle/SKILL.md`; `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702-verify-report-20260807-1722.md`; `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md`
**Target:** `.` — Review Cycle delivery contract and `design-prototype/tools` quality gates

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | native coverage runtime | `npm run test:coverage` calculates V8 branch coverage using whichever Node binary invokes it. The supported Node 22 runtime reports `proto-comments.js` at 390/519 branches (75.14%), while Node 26 reports the same 390 covered branches over a 521 denominator (74.86%) and falsely fails the baseline. Make the supported native coverage runtime explicit and fail an incompatible runtime before it can be reported as a coverage regression; do not lower the coverage floor or change product behavior merely to satisfy an instrumentation difference. |
| OP-02 | critical | dependency-audit evidence | The CI audit step discards `npm audit`'s exit status with `|| true`, and the normalized evidence does not distinguish an unavailable npm service from malformed, missing, contradictory, or tampered evidence. Preserve raw stdout, stderr, and exit provenance; normalize a complete audit into `clean`, `vulnerable`, `unavailable`, or `invalid`; keep advisory policy enforcement; and fail closed with persisted evidence for unavailable or invalid input. The validator must also reject inconsistent vulnerability totals and dangling string-form advisory references. |
| OP-03 | medium | outcome measurement convergence | `outcome-review` makes every Class B row inherit its original observable. When that observable reads only a committed historical lifecycle artifact, the emitted `EFF-nn` cannot ever observe a legal repair, yet it re-enters the delivery loop. Separate historical baseline evidence from repairable expected effects: settle a historical-only Class B in `Measurements` when an exact independently verified prospective guard already exists, emit a repairable EFF when it does not, and expose a proposed operator-decision handoff for already-open historical-only EFFs without writing or closing that decision automatically. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-01` | the native coverage runner rejects an unsupported major before coverage comparison, while Node 22 produces the normal verified coverage receipt | `cd design-prototype/tools && node --test test/quality/executable-quality.test.js && PATH=/opt/homebrew/opt/node@22/bin:$PATH npm run test:coverage` | no runtime-major contract exists; Node 26 reaches `COVERAGE_REGRESSION` at 74.86%, whereas Node 22 passes at 75.14% |
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-02` | audit capture retains raw stdout, stderr, and integer exit provenance; normalization distinguishes `clean`, `vulnerable`, `unavailable`, and `invalid`, and unavailable or invalid input exits nonzero after persisting normalized evidence | `cd design-prototype/tools && node --test test/quality/npm-audit-policy.test.js && cd ../.. && python3 -m unittest tests.test_npm_audit_workflow_contract` | CI uses `npm audit --json > /tmp/npm-audit.json || true`; the checker conflates transport unavailability with invalid evidence and does not retain capture provenance |
| `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md#OP-03` | a historical-only Class B with an exact verified prospective guard remains a visible settled baseline without a new EFF; an unresolved case emits a newly repairable EFF; legacy historical-only EFFs receive a proposed, never automatic, decision handoff | `python3 -m unittest tests.test_skill_behaviour tests.test_finding_guard` | Class B blindly inherits the historical read; `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` and `#EFF-02` are open even though their observables can change only by editing immutable history |

## Handoff

- Source: `operator request 2026-08-07`; `review-cycle/SKILL.md`; `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702-verify-report-20260807-1722.md`; `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md`
- Scope: `OP-01`, `OP-02`, `OP-03`
- State: `reviewed`
- Evidence: commit `9b8c4e6a85f95e2e8074dca0842ce01cc40eff7d`; Node 22/26 branch-denominator comparison, current CI audit capture, `design-prototype/tools/quality/check-npm-audit.js`, and the open historical-only `EFF-01`/`EFF-02` measurements
- Next: `/impl-guide docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md medium`
