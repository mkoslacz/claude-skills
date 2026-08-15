# Operator findings — prospective impl-verify `Read how` guard

**Date:** 2026-08-15 09:12:33 +0200
**Route:** direct-change
**Source context:** `docs/audits/outcome-review-operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-20260815-0106.md#EFF-01`
**Toolkit version:** 7.3.0

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Add a prospective, testable guard so future `impl-verify` IV findings carry a self-contained `Read how` with an exact command or named manual observation and any required fresh fixture/root setup; do not alter closed historical reports. | E-01, E-02, E-03 | OP-01 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-15 | The operator approved both the prospective guard and the later explicit decision for the immutable historical EFF. | observed | B-01, OP-01 |
| E-02 | local | `docs/audits/outcome-review-operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-20260815-0106.md#EFF-01` | The fresh outcome review found the two historical IV `Read how` cells inadmissible because neither names an independently executable test/command and fixture setup. It explicitly forbids editing the closed source report. | observed | B-01, OP-01 |
| E-03 | local | `impl-verify/SKILL.md:412-425`; `tests/test_skill_behaviour.py:1351-1560` | The live verification-report template has an Expected effects table but does not require a self-contained `Read how`; the current expected-effect wiring test checks only section presence, not this semantic template boundary. | observed | B-01, OP-01 |
| E-04 | history | `24278fb8e79179890174009858237fe91005e956`; `fe612d44b5ef23b1578c6a43359486d7b0b1070f` | The repaired managed-worktree cards are independently verified; the remaining finding is documentation-emission quality, not a functional regression of the teardown mechanism. | observed | OP-01 |

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, E-03 | Exact mutable locus is the `impl-verify` verification-report template and its focused behavioral contract. | cleared |
| G-ACCEPTANCE | E-01, E-03 | A named focused test can prove that vague wording and a missing fixture/root clause are rejected while unrelated wording remains accepted. | cleared |
| G-REFERENCE | E-02, E-03, E-04 | The supplied outcome report and current local template/tests are readable and sufficient. | cleared |
| G-CONFLICT | E-01 through E-04 | No material evidence conflicts. | not-triggered |
| G-EVIDENCE | E-01 through E-04 | The finding is supported by current observed local evidence, not model prior. | cleared |
| G-WEB | E-01 through E-04 | Web: skip — the target and acceptance condition are entirely repository-local and no external claim controls scope. | not-triggered |
| G-DECISION | E-01, E-02 | The operator selected the prospective-guard path; the later historical decision remains a separate approved lifecycle action. | cleared |

## Findings

| ID | Severity | Area | Location | Problem | Recommendation |
|---|---|---|---|---|---|
| OP-01 | ⚠️ med. | delivery evidence | `impl-verify/SKILL.md:412-425`; focused expected-effect template contracts | A future `impl-verify` report can emit an IV with a vague `Read how` such as “Run that test” or “Run the runtime/integration contract”, leaving a later outcome reviewer unable to reproduce the observation or prepare its required disposable fixture. | Make the verification-report template require an exact command or named manual observation and, when the reading needs it, an explicit fresh fixture/root setup; add a mutation-resistant contract over the live template. Keep closed reports immutable. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md#OP-01` | The live `impl-verify` verification-report template and its focused contract reject vague IV `Read how` wording and a missing required fixture/root setup, while accepting an unrelated wording-only control. | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_skill_behaviour.ImplVerifyExpectedEffectReadHowContractTests` | No such focused contract class exists; the live template allows the vague examples recorded by E-02. |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Clarify `impl-verify`'s IV Expected-effects template and add one focused template contract with in-memory vague/missing-fixture mutations. | Run the named focused test, the existing expected-effects/probe-template contracts, quality gates, then fresh verify and outcome review. | E-02, E-03; local-only. | Editing any committed historical report, changing `finding_guard.py` semantic parsing, new lifecycle stores, or managed-worktree behavior. |

## Handoff

- Source: `operator request`; `docs/audits/outcome-review-operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-20260815-0106.md`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: E-01 through E-04; current local template and focused-contract inspection
- Next: `/impl-guide docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md medium`
