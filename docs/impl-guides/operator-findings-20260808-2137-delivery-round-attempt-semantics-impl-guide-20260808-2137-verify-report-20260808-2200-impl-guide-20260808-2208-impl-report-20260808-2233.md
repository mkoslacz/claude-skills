# Implementation Report — target-IV replan lineage binding

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md`
- **Source report:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
- **Invocation mode:** initial/full — the first admitted attempt of the replanned IV branch, not a repair invocation.
- **Verification feedback:** `none — initial/full IV-branch attempt`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
- **Newest prior implementation evidence:** `none — initial/full IV-branch attempt`; the preceding original-branch implementation report remains lineage only: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md`.
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md#IMPL-01`
- **Result commit:** `b5d7e9e115955d2bc8857f3474df242e7b13d42e` — `fix: bind target-IV replan evidence [IMPL-01]`
- **Toolkit version:** 7.2.0
- **Runtime and workspace mode:** shared working directory; one sequential workstream. The runtime launch call was not independently retained in the execution record.
- **Reasoning tier applied:** Workstream A: high. No execution record independently names a model or effort, so neither is inferred here.
- **Agent bases:** recorded start `36696ef4d80aadc635001fca55fa73a77fe16d57`; no separate agent-base field was retained.
- **Baseline tests:** no separate baseline recount was recorded for this initial IV branch.
- **Final tests:** 715/715 Python tests passing. The changed suite adds the direct lineage-rejection and association-mutation coverage.
- **Branch coverage (changed files):** N/A — no changed-file metric is configured; global floors passed at 93% for `references/finding_guard.py` and 89% for `tools/*`.
- **Mutation score (changed files):** N/A — no mutation-score reporter is configured; the changed phase-contract suite executes failure-oriented in-process mutations.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md#IMPL-01` | implemented | `b5d7e9e115955d2bc8857f3474df242e7b13d42e`; `EvidenceAndTransitionTests.test_target_iv_replan_rejects_cross_guide_or_unproven_source` and `...test_target_iv_replan_association_mutations_redden` pass. |

### IMPL-01 implementation evidence

- Added frozen `TargetIVReplanEvidence`: exact guide path, complete guide-source set, and immutable per-card `Source:` mapping derived by the caller from Markdown. The executable oracle validates only those facts in memory; it neither opens paths nor stores lifecycle state.
- `accept_target_iv_guide` now refuses non-exact dirty-head source sets, unmapped or cross-guide cards, foreign target-IV sources, and incomplete multi-IV coverage before `_reset_for_replanned_guide`.
- The legitimate one-IV and multi-IV paths remain admissible. A reset leaves the delivery counter unchanged until this report's pre-admitted initial IV-branch implementation attempt, which is delivery round 2/5.
- Direct tests cover the valid path plus foreign target-card, foreign invocation-interface card, stale/foreign/extra source, and omitted-IV refusals. Targeted association mutations remove each necessary relation guard in turn and redden the matching assertion.

## Gate results

The complete gates below ran against the exact final working-tree code immediately before staging and committing `b5d7e9e115955d2bc8857f3474df242e7b13d42e`. The runner began at `36696ef4d80aadc635001fca55fa73a77fe16d57`; the result commit contains exactly the two tested code/test files.

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` — 715/715 passing in 75.637 s.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` — 93%.
- `python3 -m coverage report --include='tools/*' --fail-under=83` — 89%.
- `python3 references/finding_guard.py check --root . --base HEAD` — passed: 506 findings, 277 cards, 205 open; 468 artifacts compared, with the named-model verification report staged.
- `python3 tools/skill_payload_budget.py` — passed.
- `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy`, ShellCheck, and `git diff --check` — passed.
- Node.js 22 `npm run test` — 288 tests: 285 passed, 3 skipped, 0 failed.
- Node.js 22 `npm run test:coverage` — passed; receipt digest `sha256:82c38fe918b4ce5dfb743cee5d5ba20739a3fc648f6f5b58a52d370f01584145`.
- Node.js 22 `npm run format:check` and `npm run lint` — passed.
- Node.js 22 `npm audit --json` through `quality/check-npm-audit.js` — passed: 0 advisory paths, 0 approved exceptions.
- Post-write targeted confirmation: `python3 -m unittest -v tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_rejects_cross_guide_or_unproven_source tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_association_mutations_redden tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_replan_resets_chain_then_its_first_attempt_starts_next_round tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_target_iv_guide_after_five_attempts_blocks_its_first_implementation` — 4/4 passing.

## Architectural changes

`TargetIVReplanEvidence` is the narrow, typed boundary between committed Markdown facts and the ephemeral phase machine. It closes the cross-guide admission path without adding a registry, sidecar, serializer, filesystem discovery, or a second lifecycle store.

## Warnings

None.

## CLAUDE.md Changes Made

None. The guide's declared scope is limited to the phase-contract implementation and its contract tests; the durable operator rule remains documented in the existing delivery-phase references.

## Deviations from plan

None. The result commit changes only `references/review-cycle-phase-contract.py` and `tests/test_review_cycle_phase_contract.py`, exactly as declared.

## Failed / skipped cards

None.

## Phase snapshot and queue accounting

The local IV replan intentionally reset its current verification chain. The exact dirty head is retained above as branch lineage, not incorrectly presented as the new branch's current head. The global ledger compares the last committed phase boundary `b4858fbd7c2433e60d184c517704dc61cd48cb1d` to the current boundary; it includes the separately staged named-model verification artifact and does not adopt it into this branch.

| Pointer / ledger | Exact value |
|---|---|
| entry projection | `none` |
| root sources | [`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`] |
| work source | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md` |
| effect source / current effect source | `none` / `none` |
| outcome pending | [`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`] |
| effect queue | `[]` |
| closure guide | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md` |
| current guide | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md` |
| pending implementation attempt | `none` |
| latest implementation report | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md` |
| verification-chain head | `none — local IV branch reset; preserved predecessor: docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md` |
| repair cards / invocation-interface cards | `[]` / `[]` |
| target open refs / target subset | [`docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`] / same |
| global `O(n)` | 205 exact open refs from `python3 references/finding_guard.py open --root .` |
| global `left(n)` | [`docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md#OP-01`] |
| global `entered(n)` | `[]` |
| entering-ref accounting | `[]` in this phase; `...verify-report-20260808-2200.md#IV-01` entered at the preceding dirty-verification boundary |
| subject / prior cycles / current cost | target-IV replan identity binding / 1 / 2 |
| delivery round | `2/5` |

## Follow-up

The invocation-interface gate is open. In a fresh independent session, print and open exactly:

```text
Implementation report under test: docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md
```

Then run:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md`; previous verification-chain head `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md#IMPL-01`
- State: implemented
- Evidence: `b5d7e9e115955d2bc8857f3474df242e7b13d42e`; 715/715 full Python suite and the named direct/mutation tests
- Next: `/impl-verify docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208.md docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md`
