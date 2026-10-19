# Operator decisions — delegation, readiness and cost cycle gates

**Generated:** 2026-10-19 08:15:00
**Source:** operator answer in session, 2026-10-19 — Mateusz replied `all-recommended` to the four-decision `guide-me` walkthrough (D1–D4) this session displayed for the cycle `docs/impl-guides/review-cycle-delivery-20261019-0416.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `c8a93e96bc2d2c01766aa270df517401382d58a7`

## Context

The walkthrough offered one recommendation per decision and the bulk token; the answer selects D1-A, D2-A, D3-A and D4-A. Each row records the approved scope exactly; nothing here closes a finding.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-01 | How is workstream B of wave 1 (`docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-6`, `#IMPL-7`, `#IMPL-8`) unblocked after `workflow_codex.py collect` refused three unambiguous executor reports (`### IMPL-n: OK` headings, a bold header ending `complete.`, an identical repeated status)? | D1-A | The orchestrator itself edits `tools/workflow_codex.py` `_executor_report_lines` and `tests/test_workflow_codex.py` only: accept a leading Markdown heading marker, sentence punctuation after `complete`/`blocked` in the header fallback, and an identical repeated card status; a conflicting status, a malformed or unknown card, a missing card, two terminal states and a missing terminal state still refuse. Committed through `--commit-index`; then only workstream B's integrator stage is resumed. `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-10` receives the approved criterion that its delivery keeps and tests this tolerance, so the independent verifier checks it. A one-time exception to the rule that a card's file is changed only by a delegated writer. | Mateusz | approved |
| G-02 | Decision A-27 (`docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-25`): re-floor the delivery family's context ceiling before the mandatory-path growth, or keep it byte-neutral? | D2-A | The delivery family's ceiling is re-floored in its own commit, before `IMPL-25`'s growth lands, to the 1.10 floor over the measured maximum, as commit `3d8e8bf` did; the cards then write ordinary text. | Mateusz | approved |
| G-03 | Decision on `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-01` (`docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-29`): Sol for both Codex profiles, or Astra for a promoted package? | D3-A | A Codex judgment owner resolves to Sol (`high/default`) for both the default and the promoted package, the mirror of the Claude route where neither profile reaches the promoted high rung; Astra stays the promoted rung after an actual recorded failure (16.3.1 decision D11-A). `IMPL-29` implements this branch and pins the parity in a test. | Mateusz | approved |
| G-04 | Scope change: carry the `launch-verify` gap the SPA session reported (`tools/wave_driver.py` verify inventory dispatch omits `instruction`, so `inner_redispatch.protected_hunt` treats formal verification of a guide with a real Parent cycle as a hunt and refuses `INNER_REDISPATCH: launch needs exact execution_budget`) into this cycle? | D4-A | Admitted into this cycle as an approved criterion of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-13` (Agent 4, wave 2, which owns `launch-verify`): the verify inventory dispatch carries `instruction`, with a test on the real `launch-verify → launch_preconditions → protected_hunt` path and no mocked subprocess. The SPA session's own standalone fix is review material only. | Mateusz | approved |

## Handoff
- Source: `operator answer in session, 2026-10-19`
- Scope: none — this register decides no finding; it records gate answers and approved criteria for the guide's execution
- State: `reviewed`
- Evidence: `c8a93e96bc2d2c01766aa270df517401382d58a7`; the collect refusals of runs `dlg-w1` and `dlg-w1b`
- Next: `wave_driver.py prepare docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md 2 <head> --decisions <json carrying G-01, G-02, G-04 criteria>`
