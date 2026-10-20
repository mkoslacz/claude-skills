# Operator decisions — wave 2's partial admission of IMPL-13

**Generated:** 2026-10-20 20:08:06
**Source:** operator answer in session, 2026-10-20 — Mateusz chose "Przyjmij commit jako partial (Recommended)" when this session reported that wave 2 (run `sc-w2`) of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md` left IMPL-13 executor-`FAILED` after it carried out the card's steps 2 and 3
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `bc50498d9d5ef1211a4e74212de3d97c195aea8d`

## Context

IMPL-13 (`docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-13`) repaired the linked-attempt accounting in `tools/round_close.py` so a round resumed by a committed act counts once, with a regression test in `tests/test_resource_resumption.py` (executor commit `e9e60cd86e4346cf0d002042ea3020b051390b13`). OP-13's reading over the read-only SPA docs clone then passes the earlier stop (`linked completed attempts do not cover ledger baseline + 1 through current cost`) and stops at the next one, `EvidenceViolation: independent verification must check exactly the admitted measurement corrections; expected [], got ['docs/impl-guides/code-review-report-v1-impl-guide-20261008-2225-verify-report-20261017-1348.md#IV-07']`. The card's step 3 sends a reader gap outside the two resumption routes to the next round (B-07), so DoD 1 (`resume_ok keys=`) is unmet and the executor declared the card `FAILED`; the integrator confirmed the reading, and the fix stage correctly made no change. `wave_driver.py close-round` then refuses IMPL-13's commit (`DELEGATED_CARD_COMMIT: IMPL-13 failed in the executor and has no Fixed-by commit`), and without it IMPL-12's own test `tests/test_report_readiness_resumption.py` (`ledger_observed_spent_rounds`) fails, because only IMPL-13's commit emits that field.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-17 | Is IMPL-13's executor commit integrated although the executor declared the card `FAILED`? | yes, as partial | The executor's own commit `e9e60cd86e4346cf0d002042ea3020b051390b13` is integrated unchanged, with its Codex attribution, as `44da8654` by `round_close.py integrate` in wave 2's writer order; the close's partial admission for IMPL-13 alone is accepted. The implementation report records IMPL-13 `partial`, with the IV-07 measurement-corrections stop in `## Deviations from plan` for the next round to card (B-07). A one-time exception to the delegated card-commit admission; the independent verifier measures IMPL-13 with its siblings. | Mateusz | approved |

## Handoff
- Source: `operator answer in session, 2026-10-20`
- Scope: none — this register decides no finding; it records a one-time admission exception for one card's executor commit
- State: `reviewed`
- Evidence: run `sc-w2` integration table `codex-E.integration.md`, `codex-E.fix-return.txt` and `close-round/handover.md` (status `partial`, the IMPL-13 refusal only)
- Next: the context-ceiling re-floor commit (P-05), then `wave_driver.py prepare` for wave 3 of the guide
