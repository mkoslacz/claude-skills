# Operator decisions — 16.7.0 cycle: evidence marker rules taken at authoring

**Generated:** 2026-10-23 21:45:00
**Source:** G-73 (`docs/audits/operator-decisions-20261023-2115-proposals-at-planning.md`); standing instruction "nie pytaj tylko działaj"; the conflicts C-01 and C-02 of `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md`, resolved at authoring by its judgment owner on the recommended option
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `b1bf7dfb`

## Context

Root 4 of this cycle (`docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md`) was authored with two choices G-73 did not settle. Each took the recommended option under the standing instruction; this register records them before the guide plans the cards.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-74 | Which cycle ends close an evidence run automatically? | only a `round-close-resume-v1` record with `cycle_complete: true` | A cycle that ends `BLOCKED` (stall, bound or gate) can be resumed and keeps its evidence. A cycle ended by a release decision without a closing outcome (as 16.6.0 under G-67) gets root 2's hand-written `Evidence status: closed` line. | Mateusz (standing instruction "nie pytaj tylko działaj"; recommended option taken at authoring) | approved |
| G-75 | How does `close` find the cycle's own wave runs under the waves root? | from each run's own `launch-input.json` `root` and `guide` | A wave run is the cycle's when its launch input names the cycle's repository and one of the resume record's guides. Rejected: an orchestrator-supplied run-id list (it can be forgotten) and moving `--records-root` into the evidence run (it leaves the existing waves root uncovered). | Mateusz (standing instruction; recommended option taken at authoring) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-74 and G-75 are approved criteria for the cards planning root 4
- State: `reviewed`
- Evidence: `b1bf7dfb`; the root 4 report's `## Conflicts`
- Next: `/impl-guide docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md low --goal` over every root
