# Pragmatic Review — v26

## Review moment
- **Date:** 2026-10-27 17:40:00
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** f9ca69db12c077a6a04e1b5a4a96b628de7e92e1 — test: name the re-recorded context figures' measurement commit [integration]
- **Scope:** one delivery-pipeline defect this 16.9.0 cycle measured in its own wave 2 close (`attempt1-wave2`), judged under G-48.
- **Evidence:** readings are under `R26` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v26/out/`.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.8.3

## Summary

The delegated pipeline gives its integrator stage the commit-subject card-list grammar `[IMPL-8, IMPL-9]` and gives its fix stage none. In this cycle's wave 2 the fix stage wrote `[IMPL-4][IMPL-6][IMPL-8][IMPL-13]`. The admission reader matches only a trailing bracket, so it credited the commit to `IMPL-13` alone. That refused `IMPL-6`, and `IMPL-13` with it as the following card, and it costs one re-delivery run. The cheapest fix is to state the sentence once, for both stages.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 2 | ⚠️ med. | `tools/workflow_codex.py` stage brief: the integrator branch carries "End each commit subject with its card list" and the fix branch does not; the reader is the `card_list` match in the delegated admission | **Two of 13 wave-2 cards refused and one re-delivery run.** Fix commit `e1d07269` has the subject `… [IMPL-4][IMPL-6][IMPL-8][IMPL-13]` (`R26/02-fix-commit.txt`). Admission read it as `IMPL-13` only and refused `IMPL-6` with `DELEGATED_REMEASUREMENT_REQUIRED: IMPL-6 python3 -m unittest tests.test_lightweight_contract row was not measured at that card's commit`, then `IMPL-13` as following it (`R26/03-close-handover.txt`). The sentence appears once in the module, in the integrator branch only (`R26/04-grammar-sentence.txt`). | **Nothing.** The reader and its single grammar stay. | none found: the sentence was written for the integrator, which commits per card, before the fix stage could credit several cards with one `Fixed-by` commit (16.6.0). | **Move the sentence out of the integrator branch into the text both stages receive**, so it exists once. Rejected: teaching the reader a second grammar for repeated brackets. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v26.md#CR-01` | Whether the fix-stage brief states the card-list grammar | From the repository root: `python3 -m unittest tests.test_workflow_codex.DelegatedStageTests.test_the_fix_brief_names_the_card_list_grammar`. The observable is the exit status. | Exit 1, `FAILED (errors=1)`: the test is absent at `f9ca69db` (`R26/01-absent-test.txt`) |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The one-grammar `[IMPL-a, IMPL-b]` reader | One refusal per wrongly written subject | One grammar keeps attribution exact; the brief is the defect. | `R26/03-close-handover.txt` |

## Additive recommendations found and dropped

none

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `f9ca69db12c077a6a04e1b5a4a96b628de7e92e1`
- Next: `/add-to-cycle` for the running 16.9.0 Review Cycle, beside v23 (Q-01), v24 and v25
