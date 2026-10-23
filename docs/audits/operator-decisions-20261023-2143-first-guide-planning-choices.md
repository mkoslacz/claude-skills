# Operator decisions — 16.7.0 cycle: choices taken while planning the first guide

**Generated:** 2026-10-23 21:43:00
**Source:** standing instruction "nie pytaj tylko działaj"; Mateusz's 2026-10-23 rule for defects found on the way and his standing rule on tiers ("the cheaper model at every rung unless a card repeats after `failed` or is genuinely architectural"); the planning owner's choices for `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`, each the recommended option
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `50686448`

## Context

The first guide plans 13 cards over three waves from four roots. Five planning choices go beyond what the roots and the earlier registers fix; each took the recommended option and is recorded here, in the commit that carries the guide.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-76 | Does the end-to-end test carry one of pragmatic review v10's proposed chains? | the sibling-run close only | `IMPL-11` adds `test_sibling_runs_close` (two native `prepare --cards` runs closed together by `--with-run`), the cheap half of v10's proposal; the global-gate resumption chain is not added, as not cheap. Root 1's ten named paths are unchanged. | Mateusz (standing instruction; recommended option taken at planning) | approved |
| G-77 | May `IMPL-2` run at `high` beside `IMPL-1`? | yes | `IMPL-1` is `high` (a new typed decision input to the phase contract's dirty set). `IMPL-2` changes the scoped-admission predicate resume's replay shares and lands in the same agent; one agent carries one tier, so `IMPL-2` is `high` too. The cycle has two `high` cards, both native. | Mateusz (standing instruction; recommended option taken at planning) | approved |
| G-78 | Do the goal's business criteria go beyond the findings' own readings? | yes, three production checks | BC-2 also requires this cycle's own `launch-outcome` with no `--capture` to reach `status` `ok` at the closing chain head (G-68's production check); BC-3 adds a read-only `list` on the real evidence root; BC-5 is an integrity criterion (no whole-tree count below 5,674, the published quality block green, `finding_guard.py check` exit 0). | Mateusz ("Bez efektu produkcyjnego nie ma zmiany"; recommended option taken at planning) | approved |
| G-79 | How are the waves ordered so the cycle never depends on the sibling-run close it repairs? | a native wave first, then delegated waves only | Wave 1 is Agent 1 alone (native, `high`); waves 2 and 3 are delegated Codex runs with no native agent, so no wave is mixed. | Mateusz (standing instruction; recommended option taken at planning) | approved |
| G-80 | How does `launch-outcome` find each wave's close-round records? | through a new `--records-root` option | `IMPL-7` adds `--records-root` to `launch-outcome`, defaulting to `wave_driver.py`'s default records root, so a wave's captures derive from its own close-round records when none is passed (G-68). | Mateusz (standing instruction; recommended option taken at planning) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: none — this register decides no finding; G-76 to G-80 are approved criteria for the first guide's cards
- State: `reviewed`
- Evidence: `50686448`
- Next: `begin_implementation_attempt docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`
