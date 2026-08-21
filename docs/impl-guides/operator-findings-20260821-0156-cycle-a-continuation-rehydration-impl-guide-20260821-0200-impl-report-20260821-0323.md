# Implementation Report — typed Cycle A continuation rehydration

**Delivery round:** 1 of 5

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
- **Source report:** `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-capability-20260821-0200.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01`, `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02`
- **Result commit:** `def4376d4bccbe837a64b343ff5234c9a69c0c0f`
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Codex collaboration API; shared working directory; one sequential high-tier workstream because both cards share the phase contract and its only legal dispatcher path.
- **Reasoning tier applied:** Workstream A: `high` / `default`, resolved by the session runtime to `gpt-5.6-sol` at `ultra` effort; session-derived with no explicit child override.
- **Agent bases:** `12624eb22542775417613404bcd090307fa1392f`; exact clean expected base, so recovery was not needed.
- **Baseline tests:** 99/99 existing phase-contract tests; the two source observables were missing-class errors before implementation.
- **Final tests:** 119/119 phase-contract tests (+20); runtime 77/77; context cost 9/9; change brief 27/27.
- **Branch coverage (changed files):** 85% for `references/review-cycle-phase-contract.py` at its 85% floor.
- **Mutation score (changed files):** N/A — no project mutation-score tool is configured; seven controlled source mutations made their named continuation tests fail and restored byte-identically.
- **Managed-probe capacity evidence:** not applicable.
- **Managed-probe owner closeout:** not applicable.
- **Source-integrity evidence:** `git worktree list --porcelain` measured 0 worktrees beyond the primary checkout; `git tag -l 'impl-save/*'` measured 0 impl-save tags; `git branch --list 'worktree-wf_*'` measured 0 worktree-wf branches. Before the report write, `HEAD` was `def4376d4bccbe837a64b343ff5234c9a69c0c0f` and status was empty. The worker made no Git-state operation; this code commit is the result commit.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` returned zero registered owners, paths, logical/allocated bytes, private object stores, and violations.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — IMPL-01 creates the typed boundary and IMPL-02 makes that boundary dispatchable, with independent assertions for each.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | implemented | `def4376d4bccbe837a64b343ff5234c9a69c0c0f`; `CycleAContinuationTests` demonstrates the six-record `6/12` state and attempt 7, including private-round, collision, and scope regressions. |
| `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | implemented | `def4376d4bccbe837a64b343ff5234c9a69c0c0f`; `CycleAContinuationDocumentationTests` keeps all four dispatch surfaces on the typed divergent route and rejects superficial or serial wording. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|---|---|---|---|---|
| IMPL-01 action 1 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `CycleAContinuationTests.test_six_immutable_attempts_rehydrate_and_admit_attempt_seven` | no typed continuation value → immutable `ContinuationPackageIdentity`, `FrozenPredecessorAttempt`, and `ContinuationResumeScope` | `match` — six ledger-shaped records produce a clean `6/12` machine and admit all 19 cards as round 7. |
| IMPL-01 action 2 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `CycleAContinuationTests.test_direct_constructor_refuses_manual_round_six` | manual nonzero constructor state → dedicated `rehydrate_continuation` factory as sole nonzero entry | `match` — direct round-six construction reddened the named assertion; typed factory remained accepted. |
| IMPL-01 action 3 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `CycleAContinuationTests.test_rehydration_rejects_gaps_duplicate_numbers_and_reordering` | unconstrained predecessor sequence → exact continuous `1..n` sequence | `match` — gap, duplicate, and reordered mutations each rejected. |
| IMPL-01 action 4 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `CycleAContinuationTests.test_rehydration_rejects_bad_sha_and_mismatched_package_tuple` | loose caller fields → canonical commit, copied package identity, and evidence-owned scope/bound | `match` — uppercase SHA, foreign tuple, `6/99`, and singleton-scope mutations reddened their continuation assertion. |
| IMPL-01 action 5 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `CycleAContinuationTests.test_rehydration_rejects_foreign_future_and_self_predecessor_heads` | predecessor topology could leak into current state → earlier-or-none provenance only, with no inherited chain head | `match` — foreign, future, and self heads each rejected; resumed verification still refused a predecessor head. |
| IMPL-01 action 6 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `CycleAContinuationTests.test_historical_paths_cannot_become_resume_or_new_evidence` | historical artifacts withheld only after construction → resume and active-role collision rejection before admission | `match` — predecessor guide/report reuse reddened; intentional closure-guide/first-guide overlap remained legal. |
| IMPL-01 action 7 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `CycleAContinuationTests.test_visible_pointer_round_mutation_is_inert_for_admission_and_rendering` | transitions read mutable `pointers.delivery_round` → private authoritative spent-round snapshot | `match` — forged `0/6/99` left ordinary `0/12` and resumed `6/12` snapshots and admissions unchanged. |
| IMPL-01 integration | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `CycleAContinuationTests.test_serial_constructor_and_resumed_new_verification_keep_head_rules` | divergent provenance could be serialized → serial history stays ordinary replay and resumed branch starts with no prior head | `match` — serial evidence rejected from rehydration and attempt-seven verification rejected an invented predecessor head. |
| IMPL-02 action 1 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `CycleAContinuationDocumentationTests.test_all_dispatchers_require_typed_rehydration_for_a_divergent_ledger` | serial-only continuation guidance → one typed divergent route in phase reference, Goal loop, Review Cycle, and start-impl | `match` — all four scoped sections name fresh `O(0)`, typed rehydration, cost-only adoption, and attempt 7. |
| IMPL-02 action 2 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `CycleAContinuationDocumentationTests.test_each_dispatcher_clause_is_local_and_cannot_be_satisfied_elsewhere` | broad prose could satisfy a missing dispatcher rule → required clauses must occur in their own dispatch section | `match` — deleting a clause and appending it elsewhere reddened only the affected surface assertion. |
| IMPL-02 action 3 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `CycleAContinuationDocumentationTests.test_cost_only_dispatch_mutation_is_not_a_serial_replay` | cost-only wording could drift to serialized state → explicit non-serial adoption clauses | `match` — changing the local clause to serialized predecessor state reddened the documentation contract. |
| IMPL-02 action 4 | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `CycleAContinuationDocumentationTests.test_phase_reference_keeps_the_ordinary_constructor_as_the_prohibited_shortcut` | direct/manual route ambiguous → ordinary constructor and direct `/start-impl` explicitly refuse a divergent ledger | `match` — required local prohibitions remain present and independently asserted. |
| IMPL-02 integration | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `tests.test_skill_behaviour.ContextCostTests`; `tests.test_runtime_execution_contract` | unmeasured dispatcher additions → compacted text below the recorded delivery-family maximum and relinked skills | `match` — context 9/9, runtime 77/77, payload budget green, and `./install.sh` completed with 54 links. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|

## Architectural changes

- Added a typed continuation evidence boundary: callers derive immutable facts from committed Markdown/Git;
  the pure phase oracle validates shape and relationships but performs no repository discovery.
- Divergent history contributes only derived spent-round cost and unreusable provenance. The resumed
  machine has fresh `O(0)`, no implementation report, verification head, outcomes, IVs, effect queue,
  or global checks from predecessors.
- `ContinuationResumeScope` owns package identity, bound, roots, cards, and findings; the factory has
  no separate card/finding knobs that can drift from it.

## Quality gates

- `python3 -m unittest tests.test_review_cycle_phase_contract` → 119/119.
- `python3 -m unittest tests.test_runtime_execution_contract` → 77/77.
- `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` → 9/9.
- `python3 -m unittest tests.test_review_cycle_change_brief_contract` → 27/27.
- Focused continuation/documentation recheck → 20/20, including independent-review reproductions.
- Phase coverage 85% at its documented floor; `py_compile`, Ruff format/check, mypy, payload budget,
  finding guard, and `git diff --check` passed.
- `./install.sh` relinked all 27 skills in both agent locations (54 links).

## Warnings

None.

## CLAUDE.md Changes Made

None.

## Deviations from plan

The first candidate passed its focused suite but the bounded independent review reproduced three real
gaps: mutable delivery-round admission, predecessor resume-path reuse, and an unbound
package/bound/card/finding scope. All were repaired before the result commit; the recheck reproduced
all three controls as closed. This remained one implementation attempt, not a retry or a separate
delivery round.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-impl-report-20260821-0323.md`.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
- Scope: `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01`, `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02`
- State: implemented
- Evidence: `def4376d4bccbe837a64b343ff5234c9a69c0c0f`; phase 119/119, runtime 77/77, focused independent recheck 20/20.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-impl-report-20260821-0323.md`
