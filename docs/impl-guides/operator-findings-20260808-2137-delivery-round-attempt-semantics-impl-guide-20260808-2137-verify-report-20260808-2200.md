# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-08 22:00:35 +0200
- **Branch:** main
- **Commit:** `0220d34eba69c7dabf0731fcbff3691b43e63736` — docs: verify IMPL-05 repair cumulatively
- **Impl guide:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md`
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02,IMPL-03}`
- **Source reports:** `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent session
- **Toolkit version:** 7.2.0
- **Reasoning tier applied:** verifier: `gpt-5.6-sol` at `high`; implementation read from the exact implementation report: `gpt-5.6-sol` at `high` for IMPL-01 through IMPL-03.

**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md`; `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md`; previous verification-chain head: none.

`Implementation report under test: docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md`

The interface gate is open, so this fresh verification used the required exact invocation:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md
```

Input lineage is valid: the guide was committed at
`466ee8d7af0acd888ff8c766b4dd1621aa2ab425`, its result commit is
`4a6eb157e2d73ddb993c30ddf966e04f965fe09c`, and the implementation report was
committed later at `de1e4de84965e40abb69fabf2910383e9bda29a8`. Git ancestry proves
that ordering. The report names exactly all three initial guide cards, has no duplicate or
out-of-guide card, and correctly records `Previous verification-chain head: none`.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 3 |
| ✅ Verified | 2 (66.7%) |
| ⚠️ Partial | 1 (33.3%) |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 18 |
| DoD points met | 17 (94.4%) |
| Targeted tests | 122 / 122 passing |
| Full Python discovery | 713 / 713 passing |
| Branch coverage (changed files) | N/A; global floors pass: 93% `references/finding_guard.py`, 89% `tools/*` |
| Mutation score (changed files) | N/A; no mutation-score reporter is configured; phase-contract and documentation mutations are executed in-process |
| New target findings (holistic audit) | 1 (`IV-01`) |

## Completion score: 83.3%

`(2 × 1.0 + 1 × 0.5) / 3 × 100`. The partial card prevents a cumulative clean chain and
therefore blocks outcome measurement for this source.

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#IMPL-01` | verified | `4a6eb157e2d73ddb993c30ddf966e04f965fe09c`; independent pre-start, repeated-dirty, fifth/sixth, and mutation tests pass. |
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#IMPL-02` | partial | Normal repair and pending-attempt bypasses are rejected, but `accept_target_iv_guide` admits a foreign guide paired with another guide's card before agents; `IV-01` carries the gap. |
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#IMPL-03` | verified | `4a6eb157e2d73ddb993c30ddf966e04f965fe09c`; static terminology/mutation coverage, runtime contracts, IMPL-05 regression contract, and payload gate pass. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
- Attempted set: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02,IMPL-03}`
- Re-measured set: the full initial set
- Cumulative verified set: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#{IMPL-01,IMPL-03}`

---

## Per-card verification

### IMPL-01 — Admit and bound delivery attempts before implementation evidence

**Status:** ✅ Verified. `ImplementationAttemptAdmission` is persisted only in the in-memory
phase pointer; `begin_implementation_attempt` creates it before work and advances the counter once,
while `accept_implementation` accepts only that pending selection and does not advance it again.

**DoD checklist:**

- [x] A pending admission is rendered in phase snapshots and is cleared only by matching evidence — `references/review-cycle-phase-contract.py:211-232, 512-545, 1224-1265`.
- [x] The initial attempt is round 1 and each dirty repair through fresh verification is a later round — `references/review-cycle-phase-contract.py:923-986`; `CumulativeClosureTests.test_repair_and_fresh_verify_consume_the_next_delivery_round`.
- [x] Guide execution waves, ledger observations, and clean outcome do not advance `delivery_round` — `references/review-cycle-phase-contract.py:1038-1111, 1381-1404`; `OutcomeAndTerminalTests.test_multi_wave_guide_keeps_one_delivery_round_across_ledger_observations`.
- [x] The fifth verification and clean outcome remain legal; bound preflight blocks a sixth attempt before guide/card validation, agents, or report evidence — `references/review-cycle-phase-contract.py:923-954`; `CumulativeClosureTests.test_repeated_dirty_repairs_consume_rounds_and_sixth_preflight_blocks`.
- [x] The phase-contract suite includes a failure-oriented identity mutation for workstream, counter, `O(n)`, and dirty-repair substitutions — `ContractShapeTests.test_delivery_round_identity_mutations_redden_subject_branch_contract`.
- [x] Regression and quality gates remain green.

**Independent tests:**

- `python3 -m unittest tests.test_review_cycle_phase_contract -v` — passing, including the pre-start, dirty-repair, fifth/sixth, and in-process mutation cases.
- `python3 -m coverage run --branch -m unittest discover -s tests -t . -q` — 713 / 713 passing.

**Edge cases:**

- ✅ A malformed prospective sixth command cannot evade the bound by omitting a hypothetical guide, card, or report.
- ✅ A dirty repair must use the exact repair selection and the current verification feedback.

**Architecture:** ✅ The module remains ephemeral: no serializer, registry, sidecar, or persistence
surface was introduced.

### IMPL-02 — Route every open target IV through its own replan

**Status:** ⚠️ Partial. The implementation blocks normal same-guide repair and accepts an IV branch
only after its IV appears in the target subset, but it does not bind the admitted target-IV guide to
its own card refs or prove that the guide is rooted solely in the dirty verification report.

**DoD checklist:**

- [x] An open target IV blocks ordinary same-guide repair until a replan transition — `references/review-cycle-phase-contract.py:955-960, 1114-1121, 1227-1230`; `EvidenceAndTransitionTests.test_open_target_iv_requires_its_guide_before_repair_preflight`.
- [ ] An IV guide can only name the dirty verification report and cards that plan its target IV refs — **MISSING**: `accept_target_iv_guide` checks the IV identity's path and fresh subset, but accepts an arbitrary `guide` path and cards whose path belongs to another guide (`references/review-cycle-phase-contract.py:1169-1218`).
- [x] A pending ordinary repair cannot be accepted past the IV replan boundary — `EvidenceAndTransitionTests.test_replan_cannot_discard_a_pending_attempt_or_accept_its_repair_report`.
- [x] The replan resets only the local chain and keeps `delivery_round` unchanged until the first admitted IV attempt — `references/review-cycle-phase-contract.py:997-1036, 1199-1218`; `EvidenceAndTransitionTests.test_target_iv_replan_resets_chain_then_its_first_attempt_starts_next_round`.
- [x] The fifth IV-branch verification/outcome path remains legal and the sixth start is blocked before agents/report — `EvidenceAndTransitionTests.test_target_iv_guide_after_five_attempts_blocks_its_first_implementation`.
- [x] Existing transition tests and full quality gates pass without weakening the selective/global rules.

**Independent reproduction:**

```text
python3 - <<'PY'
from tests import test_review_cycle_phase_contract as test
# Create a dirty verification with one target IV, record it in O(n), then:
subject.accept_target_iv_guide(
    guide="docs/impl-guides/unrelated-guide.md",
    target_cards=frozenset({"docs/impl-guides/other-guide.md#IMPL-09"}),
    invocation_interface_cards=frozenset(),
)
handover = subject.begin_implementation_attempt(
    guide="docs/impl-guides/unrelated-guide.md",
    attempted_cards=frozenset({"docs/impl-guides/other-guide.md#IMPL-09"}),
)
assert handover is None
PY
```

The full in-memory reproduction completed with
`accepted=True current_guide=docs/impl-guides/unrelated-guide.md target_card=docs/impl-guides/other-guide.md#IMPL-09`.
It proves the pre-agent contract admits mismatched guide/card evidence; the existing tests cover
pending and same-guide bypasses but not this cross-guide path.

**Edge cases:**

- ✅ A target IV outside the fixed target subset is rejected.
- ✅ A fifth-attempt IV replan cannot start a sixth implementation attempt.
- ❌ A foreign guide/card pair is currently treated as an IV replan.

**Architecture:** ⚠️ The phase machine receives only `guide` and a raw card set, not verified
guide-source/card-source facts. It therefore cannot enforce the guide's exclusive dirty-head source
or prove its cards plan all target IV refs before preflight.

### IMPL-03 — Make operator and runtime terminology describe the same boundary

**Status:** ✅ Verified. The documentation now distinguishes an admitted
implementation-to-fresh-verify attempt from internal guide execution waves, and keeps the existing
IMPL-05 intake dispatch intact.

**DoD checklist:**

- [x] Delivery-facing instructions define one topic/subject/branch attempt and exclude guides, steps, workstreams, phases, waves, outcomes, and `O(n)` observations — `review-cycle/SKILL.md:104-111`; `references/prototype-delivery-phase-machine.md:66-78`; `references/goal-loop.md:67-75`.
- [x] Conditions and phase printouts name pre-start admission, pending attempt, exact evidence, the IV route, and fifth/sixth boundary — `references/prototype-delivery-phase-machine.md:35-57, 80-101`; `review-cycle/SKILL.md:329-365`.
- [x] Scheduling and tier resolution use guide execution waves rather than redefining the Review Cycle budget — `references/runtime-execution.md:9-12, 20-24, 70-118`; `tests.test_runtime_execution_contract.ExecutionPlanTierTests`.
- [x] The execution-plan template keeps all waves in the initial attempt and starts a dirty repair as the next round — `impl-guide/SKILL.md:171-176, 301-309`.
- [x] Static/mutation coverage and the payload fixture pass — `ContractShapeTests.test_delivery_round_identity_mutations_redden_subject_branch_contract`; `tests.test_runtime_execution_contract`; `tests/test_review_cycle_change_brief_contract.py`.
- [x] The separately authorized IMPL-05 intake behavior remains green — `python3 -m unittest tests.test_operator_intake_research_contract -v` — 11 / 11 passing.

**Edge cases:**

- ✅ A clean outcome after round 5 does not look like an attempt 6.
- ✅ An IV/EFF guide itself spends no round; only its admitted `/start-impl` does.
- ✅ Legacy refs remain visible but do not become target work.

**Architecture:** ✅ The terminology has one executable source of truth in the phase-contract
module and consistent operator/runtime descriptions; no new lifecycle state store was added.

---

## Phase snapshot and queue accounting

| Pointer | Exact value at this verification boundary |
|---|---|
| entry projection | `none` |
| ordered root sources | `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md` |
| work source | `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md` |
| effect source / current effect source | `none` / `none` |
| closure guide / current guide | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md` / same |
| pending implementation attempt | `none` |
| latest implementation report | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md` |
| verification-chain head | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md` |
| outcome pending / effect queue | the one root source remains unmeasured / `[]` |
| repair cards | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#IMPL-02` |
| invocation-interface cards | `[]` — this guide does not change the separate global interface-gate cards |
| delivery round | `1/5` — the initial implementation → fresh verify is one attempt; an IV replan guide would not increment it until its own admitted start |

The whole-repository observation is `O(n)=207` exact open refs from
`python3 references/finding_guard.py open --root .`. For this source branch, the target subset at
the dirty boundary is the emitted
`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`; `entered(n)` is that one `IV-01`, and no source
ref may leave the branch until its own target-IV guide, implementation, and fresh verification
close it. Unrelated global refs remain visible and out of scope.

---

## Holistic audit

### Consistency across cards — ⚠️

IMPL-01 and IMPL-03 agree on attempt-based accounting, but IMPL-02 leaves one edge of the same
branch identity unenforced: the IV replan can select a guide/card pair that no actual guide owns.

### Regressions — ✅

- `python3 -m unittest tests.test_review_cycle_phase_contract tests.test_runtime_execution_contract tests.test_review_cycle_change_brief_contract tests.test_operator_intake_research_contract -v` — 122 / 122 passing.
- `python3 -m coverage run --branch -m unittest discover -s tests -t . -q` — 713 / 713 passing.
- Coverage floors: 93% `references/finding_guard.py` (floor 91%) and 89% `tools/*` (floor 83%).
- `python3 references/finding_guard.py check --root . --base HEAD` — passing before this new report is staged: 505 findings, 276 cards, 207 open; 462 / 462 artifacts compared.
- `python3 tools/skill_payload_budget.py`, Ruff format/check, MyPy, ShellCheck, and `git diff --check` pass.
- Node.js 22 `npm ci`, audit through `quality/check-npm-audit.js` (0 advisory paths, 0 exceptions), `npm run test` (285 passed, 3 skipped, 0 failed / 288), `npm run test:coverage`, `npm run format:check`, and `npm run lint` pass.

### Missed aspects — ⚠️

The existing target-IV suite proves a legitimate replan, stale/pending bypasses, and the round
bound, but it never mutates the relationship between the IV-guide path, its card paths, and the
guide's dirty verification-head source. The protocol therefore admits a malformed replan before
any report is created.

### Implementation cleanliness — ✅

The implementation commit modifies only the declared phase-contract, documentation, contract-test,
and payload-fixture files. No legacy backlog, SPA CZ Admin path, immutable report, or IMPL-05 intake
scope was changed by it. The working tree was clean before this verification artifact was written.

### Quality metrics — ✅ with the target-IV contract gap above

There is no changed-file mutation-score reporter. The existing in-process mutations prove the
round identity and operator wording, while `IV-01` records the missing source/card association
mutation rather than treating a green suite as proof of that untested invariant.

### Security & performance of new code — ⚠️

The gap is an integrity/scope risk: a malformed orchestration input can cross a guide boundary
before agent launch. It does not expose a network or data-security path, but it can execute work
under an unproven target-IV lineage.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| IV-01 | DoD gap | ⚠️ medium | IMPL-02 | `references/review-cycle-phase-contract.py:923-986,1169-1218` | `accept_target_iv_guide` accepts any Markdown guide path and any exact IMPL ref, while `begin_implementation_attempt` later accepts that same mismatched pair. It cannot prove the IV guide is rooted solely in the dirty verification report or that all its cards belong to that guide and cite the emitted target IV refs. | Add explicit, immutable guide-source and per-card-source evidence to the target-IV admission; reject cross-guide card paths, non-dirty guide sources, and incomplete IV coverage before agents or an implementation report. Add a direct rejection/mutation test for each bypass. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01` | A target-IV admission rejects a foreign card path, a guide not rooted solely in the current dirty verification report, and a guide that omits one emitted target IV; a valid exact guide remains admissible. | `python3 -m unittest tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_rejects_cross_guide_or_unproven_source -v` | No such rejection test exists; the independent cross-guide reproduction above exits successfully with `accepted=True`. |

## Recommendation

⚠️ **New target IV planning required** — this report emitted `IV-01`. Do not repair the partial
card on the original semantics guide. Create its own exact target-IV guide rooted in this dirty
verification report, then implement and independently verify its first admitted attempt.

## Next step

```text
/impl-guide docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md low
```

No outcome review is legal for the source until the resulting IV branch reaches a fresh cumulative
clean verification chain with all global gates green.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md`, previous verification-chain head `none`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02,IMPL-03}`, `IV-01`
- State: partial
- Evidence: `4a6eb157e2d73ddb993c30ddf966e04f965fe09c`; independent 122-test targeted suite; successful cross-guide admission reproduction; full regression and quality gates above
- Next: `/impl-guide docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md low`
