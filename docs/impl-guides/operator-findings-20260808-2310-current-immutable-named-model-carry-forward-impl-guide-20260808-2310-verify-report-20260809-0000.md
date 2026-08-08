# Implementation Verification Report — current immutable named-model carry-forward

## Verification moment

- **Date:** 2026-08-09 00:00:02 +0200
- **Branch:** main
- **Commit:** `3962ae9609c04d37f126f2a99096cfa93b7f9b23` — `docs: record current metadata carry-forward implementation`
- **Impl guide:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md#IMPL-01`
- **Source reports:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`; `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent session
- **Toolkit version:** 7.2.0
- **Reasoning tier applied:** verifier: `gpt-5.6-sol` at `high`; implementation report: `gpt-5.6-sol` at `high` for Workstream A.

**Source:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md`; `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md`; previous verification-chain head: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`.

`Implementation report under test: docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md`

The target interface is open. This independent measurement used exactly:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md
```

Git lineage is valid: the guide is committed at
`80671189f98349b06cdaf60ffdbe92fd48cf6ee8`, the implementation result at
`2d5062da19a3cdcf8362ed586363d6cd5a24c7d4`, and the exact implementation
report at `3962ae9609c04d37f126f2a99096cfa93b7f9b23`. The guide and prior
dirty head (`48133f6bfbcf7dfbe439701ceeb2083fe3380ffa`) are ancestors of the
report commit. The report names the guide's only card once, with the exact
previous chain head and no substituted implementation evidence.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Verified | 0 (0%) |
| ⚠️ Partial | 1 (100%) |
| ❌ Not implemented | 0 |
| Total DoD points | 5 |
| DoD points met | 3 (60%) |
| Targeted tests | 14 / 14 passing |
| Full Python discovery | 719 / 719 passing |
| Branch coverage (changed files) | Global floors green: 93% `references/finding_guard.py`, 89% `tools/*` |
| Mutation score (changed files) | N/A — no score-producing runner; six carried-lineage guards and the field exception have failure-oriented mutations |
| New target findings (holistic audit) | 1 (`IV-01`) |

## Completion score: 50.0%

`(0 × 1.0 + 1 × 0.5) / 1 × 100`. The direct-root and exact-field mechanisms work, but the
canonical OP source can be left open while the phase oracle accepts outcome. This is not a clean
verification chain and no outcome review is legal.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md#IMPL-01` | partial | The exact direct-current → carried-predecessor → canonical-OP admission and named-model exception tests pass, but an independent valid-path reproduction leaves the canonical OP outside `target_findings` and permits `enter_outcome()` while that OP remains open; `IV-01` carries the repair. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`
- New head: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md` — dirty; it cannot admit outcome.
- Attempted set: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md#IMPL-01`
- Re-measured set: that exact attempted card.
- Cumulative verified set in this guide: `[]`.
- Preserved prior closure: the original semantics guide's `IMPL-01` and `IMPL-03` remain cumulatively verified through `...verify-report-20260808-2200.md`; its `IMPL-02`, the carried `...2200.md#IV-01`, the direct `...2247.md#IV-01`, and the canonical OP remain open until an independently clean target-IV branch closes them.

---

## Per-card verification

### IMPL-01 — Admit only proven carried-IV and canonical-OP provenance, then carry the exact field

**Status:** ⚠️ Partial. The implementation narrows direct roots correctly and keeps both immutable
reports unchanged, but it models the canonical OP as card provenance only. It does not add that
OP to `next_target_findings` or `target_open_refs`; a later phase observation can therefore leave
the OP open and still allow `enter_outcome()`.

**DoD checklist:**

- [ ] Direct target-IV root stays exclusive, but the canonical transitive OP is not retained in the target lifecycle set — `references/review-cycle-phase-contract.py:1407-1424` builds `carried_card_sources` with the OP yet sets `next_target_findings` to only the two IV refs.
- [ ] The replan cannot close the full three-ref target scope: an independently constructed valid carried path reaches `Phase.OUTCOME` with `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01` still in `target_open_refs`.
- [x] The exact committed target report is unchanged and its complete field is the only current field exception, bound to the canonical OP — byte-identical Git blob `dd63c4259333b3875e9467e650be6259d1bb4bc1`; `NamedModelInReportsTests` 10 / 10.
- [ ] Unit and failure-oriented mutations prove carried IV mechanics, but no test makes a still-open canonical OP block outcome; the existing carried test asserts a two-IV target set at `tests/test_review_cycle_phase_contract.py:1722-1727`.
- [x] Full regression, quality gates, lifecycle guard, Node 22 test/coverage/format/lint, and the current-HEAD dependency audit are green without a weakened gate.

**Independent tests:**

- `python3 -m unittest -v tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_rejects_cross_guide_or_unproven_source tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_association_mutations_redden tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_carried_target_iv_replan_requires_one_direct_chain_and_parented_op tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_carried_target_iv_guards_have_failure_oriented_mutations tests.test_report_content_contract.NamedModelInReportsTests` — 14 / 14 passing.
- Independent adversarial integration: construct the valid current IV, carried predecessor IV, and canonical OP; verify the one card, retain only the OP in the next global/target observation, then call `enter_outcome()` — current code accepts `Phase.OUTCOME`. This must refuse until the OP is independently closed.
- `python3 -m coverage run --branch -m unittest discover -s tests -t .` — 719 / 719 passing.

**Edge cases:**

- ✅ A second direct source, a foreign predecessor, a missing/wrong OP parent, incomplete card sources, and a mixed current-IV set are rejected.
- ✅ The exact target field has no broad, stale, shortened, foreign, or unbacked waiver.
- ❌ The one valid canonical OP can disappear from phase target tracking after admission even though the guide card cites it.

**Architecture:** ⚠️ The defect is inside the in-memory phase oracle, not a Markdown parser or a second state store. The repair must add the canonical OP only to the same in-memory target set and prove it participates in outcome admission; it must preserve the one-direct-root rule and the existing immutable-report exception.

---

## Phase snapshot and queue accounting

| Pointer / queue | Exact value at this verification boundary |
|---|---|
| entry projection | `none` |
| ordered root sources | [`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`] |
| work source | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md` |
| effect source / current effect source | `none` / `none` |
| closure guide | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md` |
| current guide | `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md` |
| pending implementation attempt | `none` |
| latest implementation report | `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md` |
| previous verification-chain head | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md` |
| new verification-chain head | this report — partial, never a clean outcome-closing head |
| outcome pending | [`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`] |
| effect queue | `[]` |
| repair cards / invocation-interface cards | `[]` / `[]` |
| target subset after this report | [`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`, `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`, `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01`] |
| delivery round | `3/5` — this initial carried-IV implementation → fresh verification is round 3; the emitted target-IV guide itself spends no round. |

Before this report is staged, `python3 references/finding_guard.py open --root .` derives
`O(n-1)=207` exact open refs. Staging this report enters its one canonical target IV, so
`O(n)=208`, `left(n)=[]`, and
`entered(n)=[docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01]`.
The complete global set remains the guard's derived output; it does not adopt legacy backlog or
SPA CZ Admin scope.

| Entering ref | Subject | Prior cycle count | Current cycle cost |
|---|---|---:|---:|
| `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01` | canonical OP target-state omission | 0 | 1 |

---

## Holistic audit

### Consistency across cards — ⚠️

The implementation records the OP in the guide-card evidence and uses it to bind the content-field
exception, but the phase oracle's target state omits that same OP. The two representations disagree
on whether the finding must close before outcome.

### Regressions — ✅

- Full Python: 719 / 719 passing.
- Coverage floors: 93% for `references/finding_guard.py` and 89% for `tools/*`.
- `python3 references/finding_guard.py check --root . --base HEAD` — 508 findings, 278 cards, 207 open; 473 / 473 tracked artifacts compared before this report is staged.
- Payload budget, Ruff format/check, MyPy, ShellCheck, and `git diff --check` pass.
- Node 22: `npm ci`, `npm run test` (285 passed, 3 intentional skips, 0 failed), `npm run test:coverage`, `npm run format:check`, and `npm run lint` pass.
- Current-HEAD Node dependency audit: 0 advisory paths and 0 exceptions; normalized receipt was independently recorded at this same clean commit.

### Missed aspects — ❌

The canonical OP is not merely descriptive provenance. It is a real `OP-01` finding with an
expected effect and a guide-card source, so leaving it open must block outcome just as leaving an
IV open does. The current tests prove every rejection around the three-source admission but not
the closed-loop condition after a valid admission.

### Implementation cleanliness — ✅

The implementation result changes only the three declared phase-contract/content-test files. The
two immutable reports remain byte-for-byte unchanged; no legacy backlog, SPA CZ Admin path, or
unrelated product code changed.

### Quality metrics — ⚠️

All configured gates are green, but their passing result is insufficient evidence for this card:
the suite does not make the missing OP-target-state invariant fail. `IV-01` requires that specific
adversarial regression test, not a lower floor or a waiver.

### Security & performance of new code — ⚠️

This is lifecycle-integrity exposure, not a network-path change: a source finding can be silently
excluded from the outcome gate after being admitted as canonical provenance.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| IV-01 | Target lifecycle omission | ⚠️ medium | IMPL-01 | `references/review-cycle-phase-contract.py:1407-1424`; `tests/test_review_cycle_phase_contract.py:1722-1727` | A valid carried-IV replan puts the canonical OP in card sources but not `next_target_findings` or the target-open set. A subsequent observation can retain only that OP and `enter_outcome()` still succeeds. | Replan this exact IV. Retain the exact canonical OP in the in-memory target finding/open subset and add a failure-oriented test that `enter_outcome()` rejects while it remains open; preserve direct-only compatibility, one direct current root, and exact field exception behavior. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01` | A valid current-IV → predecessor-IV → canonical-OP path cannot enter outcome while `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01` remains in the target-open set. | Add/run an adversarial phase-contract test that leaves only this OP open after a verified carried card, then calls `enter_outcome()`. | Current independent reproduction reaches `Phase.OUTCOME` with that OP still open. |

## Recommendation

⚠️ **New target IV planning required** — this report emits `IV-01`. Run the exact `/impl-guide`
route below; do not perform outcome review or a same-guide repair. The previous two IVs and the
canonical OP remain in the target scope until this new branch is independently clean.

## Next step

```text
/impl-guide docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md low
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md`, `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md`, previous verification-chain head `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md#IMPL-01`, `IV-01`
- State: partial
- Evidence: independent valid-path reproduction reaches `Phase.OUTCOME` while canonical OP-01 remains open; all full Python and Node 22 gates above are green.
- Next: `/impl-guide docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md low`
