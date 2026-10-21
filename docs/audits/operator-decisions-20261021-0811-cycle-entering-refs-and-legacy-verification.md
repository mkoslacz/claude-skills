# Operator decisions — a finding outside a running cycle, and the legacy card grammar verification

**Generated:** 2026-10-21 08:11:08
**Source:** operator instruction in session, 2026-10-20 (Claude Code session `2a383cbd-3e54-4d39-a855-11768c63f1f9`) — Mateusz wrote "Wydanie może być 16.5.0 nie pytaj tylko działaj" (release 16.5.0 approved; proceed on the recommended option without asking and record each choice); every row below was taken under that instruction, after the protected verification `docs/impl-guides/operator-findings-20261020-2232-legacy-card-grammar-impl-guide-20261020-2240-verify-report-20261021-0758.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `78548f19212a143e58731f56f9230d2905ac6024`

## Context

Cycle B's next observation refused the legacy grammar report's `OP-01` — a finding of an unrelated source committed mid-cycle — as an entering subject with no IV evidence (`entering subject needs explicit IV finding evidence`), contrary to the cycle-scoped rule that an open finding outside the cycle is reported, never refused. The register `docs/audits/operator-decisions-20261021-0651-repair-scope-and-legacy-grammar.md` left this repair out until it was committed.

The protected verification `docs/impl-guides/operator-findings-20261020-2232-legacy-card-grammar-impl-guide-20261020-2240-verify-report-20261021-0758.md` records the legacy card grammar's `IMPL-1` `verified` (closing `OP-01` and `OP-02` of `docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md`) and emits one finding, `IV-01` (low, `Reach: none`): the fixtures do not reproduce the consumer guides' blank line between a legacy heading and its `- Source:` bullet, so a regression in where a legacy card body ends would pass the class. The real consumer guides read correctly at the verified commit.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-22 | May a finding outside a running cycle, committed mid-cycle, enter that cycle's next observation? | yes, reported and never refused | One commit `78548f19212a143e58731f56f9230d2905ac6024`: `tools/round_close.py` `resume_machine` classifies each entering ref with the reconcile's own `cycle_membership` predicate and declares the refs outside the cycle to `references/review-cycle-phase-contract.py` `DeliveryPhaseMachine.record_iteration(outside_cycle_refs=…)`, which refuses a declared ref that belongs to the cycle and keeps exact accounting and the scope gate for every other entering ref. Four tests fail on the old code. The cycle's own refs lose no check. An orchestrator repair outside any card, as G-21 was; cycle B's next verification measures it with the tree. | Mateusz | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20261020-2232-legacy-card-grammar-impl-guide-20261020-2240-verify-report-20261021-0758.md#IV-01` | rejected | Mateusz | A missing-test finding with `Reach: none`: the reader reads both real consumer guides correctly at the verified commit (OP-01's reading on their bytes); only the fixtures' layout is weaker; under "nie pytaj tylko działaj" only findings with a production effect are carded. | a legacy guide with a blank line after its card heading plans no finding at the branch head |  |  |  |

## Handoff
- Source: `operator instruction in session, 2026-10-20`
- Scope: `docs/impl-guides/operator-findings-20261020-2232-legacy-card-grammar-impl-guide-20261020-2240-verify-report-20261021-0758.md#IV-01`
- State: `reviewed`
- Evidence: `78548f19`, `17880e9c`
- Next: `/start-impl docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md IMPL-13,IMPL-27 docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-0254.md`
