# Operator decisions — 16.7.0 cycle: routing pragmatic review v13 into this release

**Generated:** 2026-10-24 04:25:00
**Source:** Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"; standing instruction "nie pytaj tylko działaj"; `docs/audits/pragmatic-review-report-v13.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `78ae034d`

## Context

Between waves 2 and 3, pragmatic review v13 confirmed two defects in files no card of `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md` owns: `tools/context_budget_rerecord.py apply --advance-provenance` refused a re-record that moved only the mandated delivery round (CR-01; the integration owner had used the plain `apply` at `0bca4b07`), and `tools/outcome_measurement_recovery.py` looked a recovery card body up by its raw id (CR-02). Both patches landed as integration-owner commits before wave 3 was prepared, by the G-81 route.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-84 | How do pragmatic review v13's findings enter 16.7.0? | by the integration owner, closed `landed` at their delivery commits | `docs/audits/pragmatic-review-report-v13.md#CR-01` landed at `4aa29ccf` (`tools/context_budget_rerecord.py`) and `docs/audits/pragmatic-review-report-v13.md#CR-02` at `78ae034d` (`tools/outcome_measurement_recovery.py`), each with its owning test module green at that commit; each closes by a `landed` row whose reading is v13's own `Read how` at its delivery commit, recorded with the other mid-delivery findings before the protected verification launches. | Mateusz (cycle rule quoted above; standing instruction) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-84 routes v13's two findings into this cycle's delivery
- State: `reviewed`
- Evidence: `4aa29ccf`; `78ae034d`
- Next: `wave_driver.py prepare docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md 3 <head>`
