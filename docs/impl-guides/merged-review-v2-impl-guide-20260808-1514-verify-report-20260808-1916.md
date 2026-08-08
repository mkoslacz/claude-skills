# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-08 19:16:40 +0200
- **Branch:** main
- **Commit:** `ce4f580b9642d7d636dd6ad3503640b133d434d2` — docs: record merged review implementation evidence
- **Impl guide:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`
- **Implementation report:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-impl-report-20260808-1859.md`
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`
- **Source reports:** `docs/audits/merged-review-v2.md`, `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md`, `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md`
- **Reviewer:** Codex (impl-verify skill), fresh independent verification
- **Toolkit version:** 7.2.0
- **Reasoning tier applied:** verifier: GPT-5 at the card-required `high` floor (the session does not expose a numeric effort); implementation: every card `high`, GPT-5 with orchestrating-session default effort.

**Source:** `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`; `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-impl-report-20260808-1859.md`; previous verification-chain head: `none`.

The report under test is committed at `ce4f580b9642d7d636dd6ad3503640b133d434d2`. Its result
commit `d362781eaf4703cd0bd1c2b9359bd63e9f6a559b` is newer than guide commit
`c658815ba2047011e7e6e93a42d08b29cb1405c9`. Its attempted set is exactly all eleven initial
cards and its previous chain head is `none`. This pass correctly uses the active bootstrap interface.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 11 |
| ✅ Implemented | 10 (90.9%) |
| ⚠️ Partial | 1 (9.1%) |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 44 |
| DoD points met | 43 (97.7%) |
| Test scenarios required | 22 |
| Test scenarios fully evidenced | 21 (95.5%) |
| Tests passing | 441 / 441 targeted; Node 22: 285 passed + 3 intentional skips / 288; global Python: 697 discovered, 2 failures + 1 error |
| Branch coverage (changed files) | N/A unified metric; Python gates: `finding_guard.py` 93%, `tools/*` 89%; Node coverage receipt passed |
| Mutation score (changed files) | N/A — no mutation-score gate |
| New findings (holistic audit) | 0 target `IV-nn` |

## Completion score: 95.5%

`(10 * 1.0 + 1 * 0.5) / 11 * 100`.

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-01` | verified | cumulative phase contract; targeted Python green |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-02` | verified | repair invocation contract and mutation tests |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-03` | verified | verification invocation and chain tests |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-04` | verified | phase-machine pointers, queues, terminal gates |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-05` | partial | `impl-guide` lacks mandatory research dispatch |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-06` | verified | canonical validator/schema and Node suite |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-07` | verified | projections, refresh, merge and Node suite |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-08` | verified | real-action behavior engine and Node suite |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-09` | verified | readiness builder/validator and drift/safety suite |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-10` | verified | fail-closed admission and OP/spec-ref tests |
| `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-11` | verified | active projection and seven-ref chain tests |

## Verification chain

- Report under test: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-impl-report-20260808-1859.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-verify-report-20260808-1916.md`
- Attempted set: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`
- Re-measured set: the full initial set
- Cumulative verified set: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`

---

## Per-card verification

### IMPL-01 — Add an executable delivery-phase and cumulative-closure contract

**Status:** ✅ Verified in the intended in-memory layer.

**DoD checklist:**

- [x] Cumulative `verified` survives later `not checked` — `references/review-cycle-phase-contract.py:1118-1141`; `tests/test_review_cycle_phase_contract.py:193-228`.
- [x] Dirty outcome, stale/no evidence, non-target scope, and terminal success are rejected — `review-cycle-phase-contract.py:996-1027,1040-1169,1268-1284`.
- [x] Regression, quality, and holistic gates remain global — `review-cycle-phase-contract.py:123-147,1068-1077`; `tests/test_review_cycle_phase_contract.py:627-665`.
- [x] Markdown remains authoritative with no persisted sidecar — `review-cycle-phase-contract.py:1-7`; guard tests pass.

**Tests:** unit and chain integration are in the 441/441 targeted Python run.

**Architecture:** ✅ shared `references/` contract; Markdown/Git remains state.

### IMPL-02 — Bind repair invocation to explicit verification feedback

**Status:** ✅ Verified; bootstrap and gate-open signatures are distinct and fail closed.

**DoD checklist:**

- [x] Exact target repair grammar exists — `start-impl/SKILL.md:43-79`; executable planning `review-cycle-phase-contract.py:239-294`.
- [x] Repair reports bind exact feedback, new evidence, and permitted subset — `start-impl/SKILL.md:359-392`; `review-cycle-phase-contract.py:996-1038`.
- [x] Bootstrap is retained until the interface cards are independently verified — `start-impl/SKILL.md:81-100`.
- [x] Positive/mutation tests reject stale, unrelated, and broadening feedback — `tests/test_review_cycle_phase_contract.py:397-440`; `tests/test_lightweight_contract.py:1447-1697`.

**Tests:** direct probe produced bootstrap `/start-impl {guide} IMPL-02`; gate-open adds the exact verification report.

**Architecture:** ✅ policy lives in `start-impl` plus the phase contract.

### IMPL-03 — Bind fresh verification to newer implementation evidence

**Status:** ✅ Verified; this run properly remains bootstrap.

**DoD checklist:**

- [x] Target two-argument grammar fails closed for stale/missing/unlinked evidence — `impl-verify/SKILL.md:37-89`; `review-cycle-phase-contract.py:297-340,1040-1141`.
- [x] The report under test and chain head are explicit — `impl-verify/SKILL.md:260-316` and this report's chain section.
- [x] `not checked` abstains; actual prior-verified regression requires `IV-nn` — `impl-verify/SKILL.md:153-175` and phase tests.
- [x] Selective verification keeps global sweep requirements — `impl-verify/SKILL.md:181-243`; `tests/test_review_cycle_phase_contract.py:627-665`.

**Tests:** direct probe produced `Implementation report under test: …` then `/impl-verify {guide}`; gate-open adds the report path.

**Architecture:** ✅ verification policy lives in `impl-verify` plus the phase contract.

### IMPL-04 — Make Review Cycle and Goal handoffs execute the phase machine

**Status:** ✅ Verified.

**DoD checklist:**

- [x] Combined sources dispatch outcomes only after a clean cumulative chain — `prototype-delivery-phase-machine.md:129-149`; `tests/test_review_cycle_phase_contract.py:1189-1429`.
- [x] EFF replaces only its own branch and achieved effects do not requeue — `review-cycle-phase-contract.py:1171-1242`.
- [x] Bound, recurrence, operator, and stall paths finish `blocked` — `review-cycle-phase-contract.py:854-931,1244-1284`; `tests/test_goal_loop_contract.py:232-305`.
- [x] Snapshot pointer, queue, ledger, and no-legacy-expansion tests exist — `prototype-delivery-phase-machine.md:11-41`; phase tests.

**Tests:** 441/441 targeted Python, including phase/goal integration.

**Architecture:** ✅ delivery skills dispatch to one phase model.

### IMPL-05 — Research conversational input before emitting operator findings

**Status:** ⚠️ Partial; shared reference and Review Cycle work, but `impl-guide` is not wired to them.

**DoD checklist:**

- [ ] Both entry points dispatch before OP emission — **missing**: `references/operator-intake-research.md:9-19` names `impl-guide conversation`, but `impl-guide/SKILL.md` has no `references/operator-intake-research.md` reference and `impl-guide/SKILL.md:97-101` creates OP rows directly.
- [x] Brief → evidence → finding → expected effect → preview exists — `operator-intake-research.md:144-188`; `tests/test_operator_intake_research_contract.py:144-180`.
- [x] Local/web/reference/injection/decision/Polish cases exist — `operator-intake-research.md:190-203`; intake and Review Cycle tests pass.
- [x] Generic bypass and a second lifecycle emitter are forbidden — `operator-intake-research.md:3-5,201-203`.

**Tests:** 441/441 targeted tests pass, but they do not exercise this `impl-guide` caller; that integration scenario is absent.

**Architecture:** ⚠️ a dirty current-guide card, not a regression of prior verified work. No `IV-nn` is emitted.

### IMPL-06 — Establish the canonical, versioned product contract

**Status:** ✅ Verified.

**DoD checklist:**

- [x] One editable canonical source and metadata vocabulary — `product-contract.schema.json:4-134`; `product-contract.js:14-108,277-311`.
- [x] Validator rejects missing/dangling traces, material unresolved values, unsafe input, and non-additive history — `product-contract.js:289-300,679-1008,1092-1138`.
- [x] API-backed fixture round-trips data/API/relationship semantics — `test/product-contract/fixtures/api-backed-v1/product-contract.json`; `tests/test_design_prototype_product_contract.py:35-57`.
- [x] Mutation-oriented Node tests prove failure paths — `test/product-contract/product-contract.test.js`; global Node suite passes.

**Tests:** Python contract and Node 22 suites green.

**Architecture:** ✅ schema, validator, normalizer, and projection API are in `design-prototype/tools`.

### IMPL-07 — Generate cumulative product and technical views from the contract

**Status:** ✅ Verified.

**DoD checklist:**

- [x] Product and technical projections carry one revision/digest/stable-ID set — `build-implementation-spec.js:119-178,330-381`; Node tests 199-201.
- [x] Refresh validates regenerated outputs, captures, `.fig`, Markdown, and package history — `refresh.js:371-437,505-609`; Node tests 202 and 207-211.
- [x] Workshop merge preserves union and rejects divergent same-ID edits — `build-implementation-spec.js:401-480`; Node tests 205-206.
- [x] Legacy use cases are a compatibility projection, not a competing editable source — `build-usecases.js:425-452,634-683`; Node test 203.

**Tests:** global Node 22 suite: 285 passed, 3 intentional skips, 0 failures.

**Architecture:** ✅ generated views derive only from the canonical contract.

### IMPL-08 — Enforce real, tested effects for every visible prototype action

**Status:** ✅ Verified.

**DoD checklist:**

- [x] Visible inventory equals canonical action/use-case bindings — `product-contract.js:893-952`; `proto-tools.js:421-558`.
- [x] Static/browser checks reject dead, terminal, no-op, stale, and toast-only controls — `proto-tools.js:736-763`; `action-behavior.test.js:481-809`.
- [x] Navigation, mutation, validation, download, and rendered result execute across variants — `action-behavior.test.js:337-478,811-911`.
- [x] Static/no-framework boundary remains — `design-prototype/SKILL.md:259`.

**Tests:** Node 22 behavior cases 1-15 are green.

**Architecture:** ✅ static behavior engine consumes canonical bindings.

### IMPL-09 — Emit and validate an implementation-readiness package

**Status:** ✅ Verified.

**DoD checklist:**

- [x] Package validity is deterministic and separate from lifecycle closure — `validate-implementation-package.js:24-52,621-769`.
- [x] `IMPLEMENTATION_READY` verifies target/API evidence beyond `SPEC_COMPLETE` — `validate-implementation-package.js:300-358,517-618,765-768`.
- [x] Drift, stale outputs, unsafe commands/secrets, unresolved decisions, assets/captures, and Figma binding fail closed — `validate-implementation-package.js:104-139,377-400,546-578,737-768`.
- [x] Fixture exposes safe explicit facts only — `tests/test_prototype_delivery_handoff_contract.py:456-496`; readiness Node suite passes.

**Tests:** `test/implementation-package/implementation-package.test.js` passes under Node 22.

**Architecture:** ✅ package is contract-derived evidence, never a lifecycle ID.

### IMPL-10 — Admit readiness packages into ordinary lifecycle findings and guide cards

**Status:** ✅ Verified.

**DoD checklist:**

- [x] Explicit rooted package input is validated before OP rows/cards — `impl-guide/SKILL.md:46-65,86-93`; `prototype-implementation-package.md:16-60`.
- [x] Cards use ordinary OP `Source:` and separate `Specification refs:` — `impl-guide/SKILL.md:150-154`; `prototype-implementation-package.md:128-147`.
- [x] Nine concern units are mapped once and gates stop drift/unresolved inputs — `prototype-implementation-package.md:94-126`; `tests/test_prototype_delivery_handoff_contract.py:611-826`.
- [x] Tests reject duplicate research, package identities, stale input, discovered paths, and source leakage — `tests/test_prototype_delivery_handoff_contract.py:514-826`.

**Tests:** targeted Python handoff/admission suite green.

**Architecture:** ✅ skill instructions own routing; the Node validator owns the data verdict.

### IMPL-11 — Preserve active findings through consolidation and combined outcome closure

**Status:** ✅ Verified.

**DoD checklist:**

- [x] Projection retains OP/IV/EFF identity/severity and is not an effect source — `merge-reviews/SKILL.md:49-50,65-77`; `tests/test_prototype_delivery_handoff_contract.py:829-880`.
- [x] One clean common chain triggers per-root outcomes; later EFF stays branch-local — `prototype-delivery-phase-machine.md:129-149`; `tests/test_review_cycle_phase_contract.py:1189-1430`.
- [x] Exact seven-ref fixture proves the traces and target diff contains no SPA CZ Admin or legacy path — `tests/test_review_cycle_phase_contract.py:1116-1430`.
- [x] Documentation delegates conditional dispatch to the single phase machine — `review-cycle/SKILL.md:109-113`; `prototype-implementation-package.md:168-169`.

**Tests:** seven-ref phase chain and handoff projection are in the 441/441 targeted run.

**Architecture:** ✅ merge remains presentation only; exact roots/effects stay in the phase model.

---

## Holistic audit

### Consistency across cards — ⚠️

IMPL-01–04 and IMPL-11 consistently use one Markdown-derived phase model. IMPL-06–10 keep the
product contract canonical and package evidence non-lifecycle. IMPL-05 conflicts with them: its
shared reference declares `impl-guide conversation` mandatory, but that caller omits the dispatch.

### Regressions — ❌

Targeted implementation evidence is green and the Node 22 global block is green. Full Python
discovery is non-green because of three historical failures outside this guide's seven source refs:

- `tests.test_probe_runner.SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore` — error: `command-group` is empty and cannot be parsed as an integer.
- `tests.test_report_content_contract.NamedModelInReportsTests.test_every_post_rule_report_names_the_model_its_tier_resolved_to` — the immutable historical `…-verify-report-20260807-1722.md` lacks a named model.
- `tests.test_report_content_contract.NamedModelInReportsTests.test_the_recorded_exception_still_names_a_live_defect` — that historical defect has no carry-forward exception.

These failures block the global gate, but are not target-card regressions and do not create target
`IV-nn` or `EFF-nn` work.

### Missed aspects — ⚠️

IMPL-05 does not realize the source-report promise that both conversational entry points research
before OP emission. No other source-report requirement was found missing from the delivery,
product-contract, readiness, or projection package.

### Implementation cleanliness — ✅

The focused implementation chain is `db9cb0d1` through `d362781e`. `git diff --check`, Ruff,
MyPy, ShellCheck, and Node format/lint are clean. The target diff has no SPA CZ Admin or legacy path.

### Quality metrics — ❌

- Targeted Python: 441 tests, all passed.
- Full Python discovery: 697 discovered; two failures and one error as listed above.
- Python branch coverage gates: `references/finding_guard.py` 93% (floor 91%); `tools/*` 89% (floor 83%).
- Node 22: `npm test` — 288 tests, 285 passed, 3 intentional skips; native coverage receipt passed:
  `sha256:e485288bbd5facb025f0100ed470116ff4e1370f5cf1a96dd292908e2b9205f8`.
- Mutation score: not configured.

### Security & performance of new code — ✅

The canonical/readiness validators reject incomplete traces, secret/PII, unsafe commands, stale
data, target/API drift, missing generated outputs, and material unresolved decisions
(`validate-implementation-package.js:104-139,517-618,737-768`). Static action behavior rejects
unbound/no-op/toast-only success rather than adding an uncontrolled transport.

## Global gate evidence

| Gate | Result |
|---|---|
| Targeted Python | ✅ 441/441 |
| Full Python discovery | ❌ 697 discovered; 2 failures, 1 error (historical blockers above) |
| Python coverage floors | ✅ 93% `finding_guard.py`; 89% `tools/*` |
| Node 22 `npm ci` | ✅ |
| Node 22 `npm audit` policy | ✅ 0 advisory paths, 0 approved exceptions |
| Node 22 `npm run test` | ✅ 285 passed, 3 skipped, 0 failed / 288 |
| Node 22 `npm run test:coverage` | ✅ 288-test receipt passed |
| Node 22 format and lint | ✅ |
| `finding_guard.py check --root . --base HEAD` before this untracked report | ✅ 498 findings, 269 cards, 207 open |
| `skill_payload_budget.py` | ✅ |
| Ruff format/check, MyPy, ShellCheck, `git diff --check` | ✅ |

## Recommendation

❌ **Blocked** — global Python regression is non-green and IMPL-05 remains partial. Do not dispatch
outcome-review, create `IV-nn`, or create `EFF-nn`. The named Python failures are historical and
outside this guide's target refs; they require their own authorized remediation, not target lineage.

## Next step

After the three named historical global blockers are independently cleared, print
`Verification feedback: docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-verify-report-20260808-1916.md`
and run the still-bootstrap repair command:

`/start-impl docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md IMPL-05`

The subsequent fresh verification uses the same guide plus its newer exact implementation report.
Outcome-review remains unavailable until cumulative cards and all global gates are green.

## Handoff

- Source: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`, `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514-impl-report-20260808-1859.md`, previous verification-chain head `none`
- Scope: `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`; no target `IV-nn` or `EFF-nn`
- State: `blocked`
- Evidence: `ce4f580b9642d7d636dd6ad3503640b133d434d2`; targeted Python 441/441; Node 22 `npm run test` 285 passed, 3 skipped, 0 failed / 288
- Next: clear the named historical global gates, then `/start-impl docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md IMPL-05` after printing this exact verification feedback
