# Operator decisions — 16.8.0 cycle: two closing-pipeline defects queued for 16.9.0

**Generated:** 2026-10-26 04:15:00
**Source:** Mateusz's mandate for this cycle (verbatim, 2026-10-25): "uruchom nową sesję claude code opus 5.5 high, bypass permissions i remote controllktóra zrobi 16.8.0 zgodnie z zakresem powyżej, za pomocą review cycle delegując standard i niżej do luny i będzie przyjmować nowe zgłoszenia tak jak ta (pragmatic review i add to cycle)"; standing instruction "nie pytaj tylko działaj"; the cycle's cut-off G-64 rule (from protected verification launch onward only verification-, outcome- or release-blocking defects enter the version being built)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a477ec6c2a91b87f5e242266f339edc4e9df219e`

## Context

After the first guide's clean verification (`docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242-verify-report-20261026-0311.md`) and its closing outcome review (`docs/audits/outcome-review-operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-20261026-0343.md`, all three effects achieved), the coordinator met two defects in the closing pipeline. Both arrived after the cut-off, and neither blocks the cycle: each has a working route, and `round_close.py resume --outcome` over the committed outcome review already reports `cycle_complete: true` at `a477ec6c`.

1. `wave_driver.py launch-outcome` without `--collection` derives its own capture from the last close-round records and collects it with no integration adoption. It refused `writer 'orchestrator:outcome-…' changed outside guide ownership: ['tests/test_brain_memory_contract.py']`, the path the integration owner landed under G-103/G-104 and that the wave's own collection had already adopted with `--integration-path`. `launch-outcome` takes no `--integration-path`. The route that works is to pass the wave's recorded collections with `--collection`. 16.7.0 met the same refusal.
2. `round_close.py observe --outcome` writes the closing observation prospectively and dates it at HEAD. When the closing outcome review is the HEAD commit, the final outcome replay finds the report "added" at its own observation's commit and refuses `resume/outcome: report precedes its observation or prior outcome`. The row is committed in the commit after HEAD, so the report does precede it. Any commit between the outcome review and the observation lets it through; in 16.7.0 a landed decision commit happened to do so.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-105 | Does the `launch-outcome` integration-adoption defect enter 16.8.0? | no — queued for 16.9.0 | Post-cut-off and non-blocking: `launch-outcome --collection <wave collect.json> --collection <launch-verify collect-final.json>` assembled the closing outcome launch at `ac0450c2`. In 16.9.0 it enters through `/pragmatic-review` → `/add-to-cycle`: the derived route carries the wave collection's integration adoption, or the derived route is removed in favour of `--collection` | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |
| G-106 | Does the prospective-observation ordering defect enter 16.8.0? | no — queued for 16.9.0 | Post-cut-off and non-blocking: `resume --outcome` already reports `cycle_complete: true`, and this register's own commit separates the outcome review from the closing observation, so the closing `observe` runs unchanged. In 16.9.0 it enters through `/pragmatic-review` → `/add-to-cycle`: a prospective observation is ordered after HEAD, not at it | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-25`
- Scope: none — this register decides no finding; G-105 and G-106 queue two observed pipeline defects for 16.9.0
- State: `reviewed`
- Evidence: `a477ec6c2a91b87f5e242266f339edc4e9df219e`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/launch-outcome-1-refused-derived.json`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/observe-2.err`
- Next: `round_close.py observe` O(2), phase `outcome`, terminator `floor met`, then the 16.8.0 release
