# Operator decisions — 16.7.0 cycle: routing pragmatic review v12 into this release

**Generated:** 2026-10-24 01:15:00
**Source:** Mateusz's rule for this cycle (verbatim, 2026-10-23): "naprawiając znalezione po drodze nowe problemy od razu odsiewając je przez pragmatic review i dodając przez add to cycle"; standing instruction "nie pytaj tylko działaj"; `docs/audits/pragmatic-review-report-v12.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `2605fb78`

## Context

Wave 2's first `close-round` (run `attempt1-wave2`) admitted 7 of 10 cards and failed at `collect`; pragmatic review v12 found the delegated close's corpus-sweep row rule contradicting the append-only integrator and fix stages (CR-01), a partial delegated admission that can never pass `collect` (CR-02) and a single-pass admitted-prefix cut (CR-03). The rerun of the same `close-round`, executed from a shared clone carrying v12's patch to `tools/workflow_codex.py`, admitted all 10 cards, collected and passed its integration lane at `e798038c`; the patch itself landed at `e402e136` as an integration-owner path. The same route as G-81 applies.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-82 | How do pragmatic review v12's findings enter 16.7.0? | CR-01 and CR-03 by the integration owner, CR-02 by a re-delivery of its nearest card | `docs/audits/pragmatic-review-report-v12.md#CR-01` and `#CR-03` landed at `e402e136` (`tools/workflow_codex.py`, owned by no card); the wave 2 rerun of `close-round` used a shared clone carrying exactly that patch as its toolkit, recorded in its close records. `docs/audits/pragmatic-review-report-v12.md#CR-02` (`tools/wave_driver.py` `close` hands `collect` a capture at the last admitted commit) goes to a delegated re-delivery of IMPL-6 (`prepare 2 --cards IMPL-6 --decisions`) before wave 3, with v12's reference diff as an approved criterion. Each closes by a `landed` row whose reading is v12's own `Read how` at the delivery commit. | Mateusz (cycle rule quoted above; standing instruction) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-82 routes v12's three findings into this cycle's delivery
- State: `reviewed`
- Evidence: `e402e136`; `e798038c`
- Next: `wave_driver.py prepare docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md 2 <head> --cards IMPL-6 --decisions <json>`
