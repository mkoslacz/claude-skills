# Same-guide measurement repair — IMPL-13, IMPL-14, IMPL-29

Guide: `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md`.

Exact current independent feedback: `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-0310.md`. This supplement adopts only the complete IV-01, IV-02 and IV-03 Recommendations for the existing dirty cards IMPL-13, IMPL-14 and IMPL-29, with each unchanged product requirement and all remaining acceptance. The committed guide and verification report remain immutable.

## Repair measurement corrections

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-37` | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-13` | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-0310.md#IV-01` | `docs/readings/op37_collection_reach.py`, a committed copy of OP-37's reading whose last clause starts where the product's operator-acts step does | source requirement; at_target; all other acceptance conjuncts |
| `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-38` | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-14` | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-0310.md#IV-02` | `docs/readings/op38_duplicate_reading.py`, a committed copy of OP-38's reading that reads the rows `guide_readings` returns | source requirement; at_target; all other acceptance conjuncts |
| `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-01` | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-29` | `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-0310.md#IV-03` | `docs/readings/iv01_terminal_owner_answer_a.py`, a committed reader of DoD 1 under answer A that measures this round's own bytes of `tools/terminal_owner.py` | source requirement; at_target; all other acceptance conjuncts |
