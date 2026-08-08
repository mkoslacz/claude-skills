# Implementation Verification Report — target-IV replan lineage binding

## Verification moment

- **Date:** 2026-08-08 22:47:49 +0200
- **Branch:** main
- **Commit:** `94ec144300a7166724a1a06cb11b8ead19476c76` — `docs: verify immutable named-model carry-forward`
- **Impl guide:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md` — the exact dirty predecessor which rooted this IV replan; the replanned guide has no earlier local verification.
- **Attempted cards:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md#IMPL-01`
- **Source reports:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent session
- **Toolkit version:** 7.2.0
- **Reasoning tier applied:** verifier: `gpt-5.6-sol` at `high`; implementation report records the workstream tier as `high` but truthfully records no execution model. That immutable current-report omission is the failed global gate below; it is not silently inferred.

**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md`; `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md`; predecessor dirty verification-chain head: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`.

`Implementation report under test: docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md`

The target invocation interface is open. This fresh, independent measurement used exactly:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md
```

Git lineage is valid and was independently checked: the guide is committed at
`36696ef4d80aadc635001fca55fa73a77fe16d57`, its implementation commit is
`b5d7e9e115955d2bc8857f3474df242e7b13d42e`, and the exact implementation
report is committed later at `5f82bd66c9ba87ce84aa3031085f2dfe44a35121`.
Both ancestry checks succeed. The result commit changes only
`references/review-cycle-phase-contract.py` and
`tests/test_review_cycle_phase_contract.py`; the guide's single attempted-card
set is exact and duplicate-free.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 1 |
| ✅ Verified | 0 (0%) |
| ⚠️ Partial | 1 (100%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 6 |
| DoD points met | 5 (83.3%) |
| Targeted tests | 5 / 5 passing |
| Full Python discovery | 713 / 715 passing; 2 global content-gate failures |
| Branch coverage (changed files) | N/A; global floors pass: 93% `references/finding_guard.py`, 89% `tools/*` |
| Mutation score (changed files) | N/A; the card's in-process association mutations pass independently |
| New target findings (holistic audit) | 1 (`IV-01`) |

## Completion score: 50.0%

`(0 × 1.0 + 1 × 0.5) / 1 × 100`. The card's behavioral surface is correct, but its
quality-gate DoD is not met. The global gate makes this a terminal `blocked` verification,
not a clean chain and not an outcome admission.

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md#IMPL-01` | partial | The target-IV association and mutation suite is independently green at `b5d7e9e115955d2bc8857f3474df242e7b13d42e`, but the required full Python quality gate fails on the exact immutable implementation report under test; `IV-01` carries the legal repair route. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md`
- Predecessor dirty verification-chain head: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
- Local IV-guide previous verification: `none` — this is its first implementation-to-fresh-verification attempt.
- Candidate new report: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md` — blocked by the global gate and therefore not a clean outcome-closing head.
- Attempted set: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md#IMPL-01`
- Re-measured set: the one attempted IV-guide card.
- Cumulative verified set in this IV guide: `[]`.
- Preserved predecessor evidence: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#{IMPL-01,IMPL-03}` remains verified through `...verify-report-20260808-2200.md`; `IMPL-02` and its `...verify-report-20260808-2200.md#IV-01` remain open until this branch can be independently clean.

---

## Per-card verification

### IMPL-01 — Prove target-IV guide and card lineage before admitting the branch

**Status:** ⚠️ Partial. The implementation independently satisfies the identity, source-set,
card-source, reset, and mutation requirements. It cannot receive `verified`, because the card
also requires the entire regression and quality-gate block to remain green and the exact
implementation report fails the post-rule named-model content gate.

**DoD checklist:**

- [x] Immutable caller-derived evidence is frozen in memory, with exact guide/source/card refs and no discovery, registry, serializer, or sidecar — `references/review-cycle-phase-contract.py:612-651`.
- [x] The complete guide source set equals the current dirty head; every admitted target or invocation-interface card is mapped and belongs to the proposed guide — `references/review-cycle-phase-contract.py:1249-1260`.
- [x] Mapped sources name only current target IVs and target-card sources cover all current IVs before `_reset_for_replanned_guide` can run — `references/review-cycle-phase-contract.py:1261-1280`.
- [x] Valid one-IV and multi-IV paths reset only local chain state and preserve the counter until the next admitted `/start-impl` — `references/review-cycle-phase-contract.py:1281-1292`; targeted reset/bound tests pass.
- [x] Direct adversarial and failure-oriented mutation tests prove each association guard is necessary — `tests/test_review_cycle_phase_contract.py:1208-1499`.
- [ ] Full regression and all quality gates remain green — **MISSING**: `tests.test_report_content_contract.NamedModelInReportsTests` fails twice because the exact committed `...impl-report-20260808-2233.md` has a resolved `Reasoning tier applied` field with no model and no exact field-scoped carry-forward entry.

**Independent tests:**

- `python3 -m unittest -v tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_rejects_cross_guide_or_unproven_source tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_association_mutations_redden tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_resets_chain_then_its_first_attempt_starts_next_round tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_guide_after_five_attempts_blocks_its_first_implementation` — 4 / 4 passing.
- `python3 -m unittest -v tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_replan_cannot_discard_a_pending_attempt_or_accept_its_repair_report` — 1 / 1 passing.
- `python3 -m unittest discover -s tests -t . -q` — 715 run, 2 failures, both named exactly below; 713 pass.

**Edge cases:**

- ✅ Foreign target cards and foreign invocation-interface cards are refused before reset.
- ✅ Stale, foreign, and additional guide sources are refused; one guide source must equal the dirty head exactly.
- ✅ Unmapped cards, extra card-source refs, and a two-IV replan omitting one IV are refused.
- ✅ A frozen evidence instance does not change when caller-owned source/card collections mutate afterwards.
- ✅ A pending prior admission cannot be discarded through target-IV replanning.
- ✅ The fifth verification stays legal and the sixth prospective start is refused before agents or report evidence.

**Architecture:** ✅ The code is in the declared phase-contract layer and remains an ephemeral oracle. It does not read Markdown itself or persist lifecycle state.

**Blocking note:** The report-content failure is not a reason to edit the committed report or weaken the test. The legal follow-up is a separately sourced, field-exact carry-forward mechanism that preserves the report bytes and keeps the exception self-invalidating.

---

## Phase snapshot and queue accounting

| Pointer / queue | Exact value at the blocked boundary |
|---|---|
| entry projection | `none` |
| ordered root sources | [`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`] |
| work source | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md` |
| effect source / current effect source | `none` / `none` |
| closure guide | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md` |
| current guide | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md` |
| pending implementation attempt | `none` |
| latest implementation report | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md` |
| predecessor verification-chain head | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md` |
| clean verification-chain head | `none` — this blocked report cannot admit outcome |
| outcome pending | [`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`] |
| effect queue | `[]` |
| repair cards / invocation-interface cards | `[]` / `[]` |
| open target subset before this report | [`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`] |
| newly entered target IV | `IV-01` in this report; its exact identity is `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01` |
| target subset after this report | [`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`] |
| delivery round | `2/5` — the original semantics attempt was round 1; this IV-guide `/start-impl` → fresh verification attempt is round 2, regardless of the global-gate block. |

The preceding committed global observation is `O(n-1)=205` at
`94ec144300a7166724a1a06cb11b8ead19476c76`. Before this report is staged, the exact
current `finding_guard.py open` derivation is the same 205-ref set. Once this report is staged,
its one new canonical IV row makes `O(n)=206`; `left(n)=[]`; and
`entered(n)=[docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01]`.
The full exact `O(n)` set remains derived solely by
`python3 references/finding_guard.py open --root .`; it is global evidence, not adoption of legacy
backlog or SPA CZ Admin work.

| Entering ref | Subject | Prior cycle count | Current cycle cost |
|---|---|---:|---:|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01` | immutable post-rule report named-model carry-forward | 1 | 2 |

The prior cycle is the independently verified historical named-model carry-forward. The current
cost is the second admitted implementation-to-fresh-verification attempt that exposed the new
immutable report surface. It remains below the three-cycle recurrence gate, but this global gate
already terminates the current run as `blocked`.

---

## Holistic audit

### Consistency across cards — ⚠️

The code and its direct tests now consistently prove the target-IV association boundary. The same
round's immutable implementation report, however, violates the repository-wide report-content
contract. A card that claims all quality gates green cannot be marked clean while that report is a
tracked post-rule artifact.

### Regressions — ❌

`python3 -m unittest discover -s tests -t . -q` ran 715 tests and failed exactly two:

1. `NamedModelInReportsTests.test_every_post_rule_report_names_the_model_its_tier_resolved_to` — the exact `...impl-report-20260808-2233.md` field names no model.
2. `NamedModelInReportsTests.test_the_recorded_exception_still_names_a_live_defect` — the same report has no exact `TIER_FIELD_EXCEPTIONS` entry carrying its defect forward.

All other measured global gates are green:

- branch coverage floors: 93% for `references/finding_guard.py` and 89% for `tools/*`;
- `python3 references/finding_guard.py check --root . --base HEAD`, payload budget, Ruff format/check, MyPy, ShellCheck, and `git diff --check` pass before this new report is staged;
- with Node `v22.23.2`, `npm ci`, audit through `quality/check-npm-audit.js` (0 advisory paths, 0 exceptions), `npm run test` (285 pass, 3 skip, 0 fail / 288), `npm run test:coverage`, `npm run format:check`, and `npm run lint` pass.

### Missed aspects — ❌

The exact implementation report truthfully recorded an unavailable runtime-model observation, but
the current-report path entered the post-rule corpus without a named model and without the field
exception that immutable historical defects require. The earlier carry-forward covers only its
one byte-exact historical field and intentionally cannot waive this different report.

### Implementation cleanliness — ✅

The implementation commit changes only the two declared phase-contract files. No legacy backlog,
SPA CZ Admin path, mutable source report, or unrelated product scope was changed. The correct
repair must preserve the report's committed bytes and add no broad waiver or test weakening.

### Quality metrics — ❌

The changed phase-contract suite includes meaningful association mutations and passes. The complete
quality gate does not: the named-model content test is a global tracked-artifact gate, so its two
failures are material and block the branch despite the targeted suite being green.

### Security & performance of new code — ✅

The target-IV admission now rejects foreign lineage before branch reset or implementation admission.
The remaining defect is lifecycle integrity rather than a new network, data, or runtime-performance
exposure.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| IV-01 | Global quality-gate / immutable-report carry-forward gap | ⚠️ medium | IMPL-01 | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md` `Reasoning tier applied`; `tests/test_report_content_contract.py:465-475,535-545` | The exact committed post-rule implementation report resolves a tier but names no model. Its bytes cannot be edited, and the self-invalidating `TIER_FIELD_EXCEPTIONS` mechanism has no canonical carry-forward finding or exact field entry for this distinct report, so the full Python gate fails twice. | Run `/impl-guide` on this report at `low`; its mandatory OP admission must preserve the immutable report, add a separately sourced field-exact carry-forward only if its canonical OP finding, Expected effect, Handoff, and bijection tests prove it, and must not weaken the report-content rule. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01` | The exact immutable `...impl-report-20260808-2233.md` is either a field-exact, canonical-finding-linked carry-forward defect or the named-model test fails; no broad waiver can make an unrelated report pass. | `python3 -m unittest -v tests.test_report_content_contract.NamedModelInReportsTests` | 2 failures: the report names no model and no exact field exception records its carry-forward. |

## Recommendation

❌ **Blocked** — the full quality gate is red. No outcome review is legal. This report also emits
target `IV-01`, so the only repair route is a new exact IV guide; do not perform a same-guide repair,
edit the immutable implementation report, or weaken its content test.

## Next step

```text
/impl-guide docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md low
```

That guide's admission must emit its normal OP report before cards. It must use the current
verification report only as IV input, preserve the report under test unchanged, and require a
fresh implementation report plus full independent verification before any later outcome.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md`, predecessor dirty head `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md#IMPL-01`, `IV-01`
- State: blocked
- Evidence: `b5d7e9e115955d2bc8857f3474df242e7b13d42e`; five independent target-IV transition/mutation tests pass; full Python discovery is 713 / 715 with the two exact named-model failures above; all non-Python full gates pass.
- Next: `/impl-guide docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md low`
