# Operator decisions — stale assertions outside wave 1's ownership

**Generated:** 2026-10-20 17:32:46
**Source:** operator answer in session, 2026-10-20 — Mateusz chose "G-15: orkiestrator poprawia (Recommended)" when this session reported that wave 1 (run `sc-w1`) of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md` left IMPL-1 and IMPL-4 executor-`FAILED` only because three assertions outside their owned files pinned the behaviour the cards remove
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `bbea605cbf57ca576310332638c8eb5e2e92c98c`

## Context

IMPL-1 (`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-1`) refuses a complete+blocked executor header pair as `duplicate terminal state`; two subtests of `tests/test_delegated_pipeline_integrity.py` (`ExecutorOutcomeTests`) still expected `missing terminal state`. IMPL-4 (`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-4`) validates a committed not-read recovery against its recorded evidence after the native rollout is pruned; `tests/test_outcome_measurement_recovery.py`'s `test_public_reading_is_draft_then_immutable_committed_proof` still expected a refusal. Neither file is owned by its card, so the executors declared the cards `FAILED`, the integrators re-measured `REMEASUREMENT=FAIL` on those rows only, and the fix stages correctly declined to edit unowned files. The cards' own readings (OP-01, OP-23, OP-24) print their after-values. The guide's ownership missed these two test files.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-15 | How are the three stale assertions corrected so IMPL-1 and IMPL-4 can be admitted? | the orchestrator corrects them | In run `sc-w1`'s worktrees A and B, one commit each changes only those assertions to the new behaviour (two expected strings to `duplicate terminal state`; the pruned-rollout `assertRaises` to a successful validation with the same achieved refs), carrying `Fixed-by: claude-sonnet-5-5 high (delegated fix stage)`: the orchestrator dispatched a claude-sonnet-5-5/high agent in the fix stage's role, because `_close_agent` admits only a generated stage's attribution. The two paths are admitted at close as integration adoptions with this row as their reason. A one-time exception to the cards' file ownership; the independent verifier checks both edits with IMPL-1 and IMPL-4. | Mateusz | approved |

## Handoff
- Source: `operator answer in session, 2026-10-20`
- Scope: none — this register decides no finding; it records a one-time ownership exception for two cards' stale assertions
- State: `reviewed`
- Evidence: run `sc-w1` integration tables `codex-A.integration.md`, `codex-B.integration.md` and fix returns
- Next: `wave_driver.py prepare` for wave 2 of the guide
