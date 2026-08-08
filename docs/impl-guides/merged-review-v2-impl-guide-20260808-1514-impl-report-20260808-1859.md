# Implementation Report — merged-review-v2-impl-guide-20260808-1514

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`
- **Source report:** `docs/audits/merged-review-v2.md`
- **Invocation mode:** `initial/full` — `/start-impl docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`
- **Result commit:** `d362781eaf4703cd0bd1c2b9359bd63e9f6a559b`
- **Toolkit version:** `7.2.0`
- **Runtime and workspace mode:** shared working directory; bounded, disjoint-file workstreams ran in five guide-defined rounds, with root integration between dependent rounds.
- **Reasoning tier applied:** every card specified `high`; implementation and independent preflights ran on GPT-5 with the orchestrating session's default effort. No card was downgraded or resolved off-table.
- **Agent bases:** IMPL-01/05/06 `c658815ba2047011e7e6e93a42d08b29cb1405c9`; IMPL-02/03/07 `db9cb0d17b25e8448bb2edec1ebd43f0ebe0ae1f`; IMPL-04/08 `8f59efa5ba7675100fd4873889c9a2c00bee0304`; IMPL-09 `6fecfc7b0de155fd922f6f436df3979a3f23f338`; IMPL-10 `7847c7e4628c92825f534aac94136b731af9ad98`; IMPL-11 `c2f0fd008f9fc8c6f8fce79b5448617f42ad0b61`. Each shared-tree handoff was committed before its dependent round.
- **Baseline tests:** no full suite was claimed at planning baseline; `finding_guard` recorded 498 findings, 258 cards, and 207 open items before this guide.
- **Final tests:** 441 targeted Python tests passed; Node 22 quality gate passed at 288 tests (285 passed, 3 intentional skips); full Python discovery ran 697 tests but has 2 historical failures and 1 historical error listed under Warnings.
- **Branch coverage (changed files):** Node receipt passed: `sha256:f97ffb53b873929451d1cce67ec7d35e96ecb8c875426c2f120582b024e31cb5`, 288 tests. Python changed-file coverage was not represented as green because full discovery is blocked by pre-existing failures.
- **Mutation score (changed files):** N/A — no repository mutation-score gate.
- **Total cards:** 11 | ✅ 11 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none; cards sharing a phase-contract, product-contract, or package boundary retain separate results below.

The exact invocation-interface card set is `IMPL-02` and `IMPL-03`. It is not independently
verified yet, so the bootstrap invocation forms remain active.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-01` | implemented | `db9cb0d1`; executable `DeliveryPhaseMachine`, cumulative chain tests, and guard union test. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-02` | implemented | `8f59efa5`; bootstrap/future `/start-impl` contract and mutation tests. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-03` | implemented | `8f59efa5`; exact newer implementation-evidence and `/impl-verify` contract tests. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-04` | implemented | `6fecfc7b`; executable phase orchestration, bounded/stall blocking, queues, and snapshot tests. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-05` | implemented | `db9cb0d1`; research-before-OP intake contract and change-entry fixtures. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-06` | implemented | `db9cb0d1`; canonical versioned `product-contract.json` validator/schema and mutation suite. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-07` | implemented | `8f59efa5`; contract-derived use cases, technical specification, freshness, captures, and Figma binding tests. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-08` | implemented | `6fecfc7b`; real visible-action effects and live URL/DOM variant tests. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-09` | implemented | `7847c7e4`; deterministic readiness package/validator, target/API drift, safe evidence, assets/captures/Figma tests. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-10` | implemented | `c2f0fd00`; fail-closed readiness-package admission, ordinary OP-first route, nine-concern trace fixture. |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-11` | implemented | `d362781e`; OP/IV/EFF-preserving projection and seven-ref phase-machine E2E with selective repair and branch-local EFF. |

## Architectural changes

- One executable, Markdown-authoritative delivery-phase contract now binds reports, repairs,
  cumulative verification, outcomes, queues, and terminal blocking without a second state store.
- One canonical `product-contract.json` now drives data/API/action traces, product/technical views,
  visible prototype behavior, and readiness evidence.
- A readiness package is technical evidence only: it can become ordinary OP findings through a
  guarded admission route but never receives lifecycle or effect-source identity.

## Warnings

- The targeted implementation gates are green, but full Python discovery is not: `tests.test_probe_runner.SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore` errors with `ValueError: invalid literal for int() with base 10: ''` while reading `command-group`.
- The immutable historical report `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702-verify-report-20260807-1722.md` has no named model in `Reasoning tier applied`. It causes both `NamedModelInReportsTests.test_every_post_rule_report_names_the_model_its_tier_resolved_to` and `NamedModelInReportsTests.test_the_recorded_exception_still_names_a_live_defect` to fail.
- These failures are outside the seven target refs and no test, lifecycle rule, or historical artifact was weakened to hide them. They must remain a global quality gate in independent verification.

## CLAUDE.md Changes Made

`CLAUDE.md` now names the conditional projection/phase-machine boundary introduced by IMPL-11. No SPA CZ Admin or legacy-backlog convention changed.

## Deviations from plan

None. The IMPL-11 singleton-projection-root guard was a necessary narrow completion of the guide's
existing projection-not-effect-source requirement, found by independent preflight and covered by a
negative executable test.

## Failed / skipped cards

None. The global failures above are not card outcomes; their independent quality-gate effect is
deliberately left for verification.

## Follow-up

- **Bootstrap gate closed:** in a fresh verification session, first print and open `Implementation report under test: docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-impl-report-20260808-1859.md`, then invoke `/impl-verify docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md` with no implementation-report argument.
- The gated two-argument verification form is prohibited until IMPL-02 and IMPL-03 are independently verified and phase-contract tests are green.
- Independent verification must rerun the global regression, quality gates, and holistic audit. A non-green global gate is BLOCKED and cannot dispatch outcome review.

## Handoff

- Source: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`
- Scope: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`
- State: `implemented`
- Evidence: `d362781eaf4703cd0bd1c2b9359bd63e9f6a559b`; 441 targeted Python tests; Node 22 coverage/test/format/lint passed at 288 tests; `python3 references/finding_guard.py check --root . --base HEAD` passed.
- Next: bootstrap gate closed — print/open this exact implementation report, then `/impl-verify docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md` in a fresh session.
