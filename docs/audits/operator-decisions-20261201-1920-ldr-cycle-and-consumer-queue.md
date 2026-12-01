# Operator decisions — the layout-differential lane cycle, the 16.12.58 hotfix route and the consumer queue (2026-12-01)

**Generated:** 2026-12-01 19:20:23
**Source:** the layout-differential lane cycle (G-408 item 2, cycle_complete at `5a2ef636`), Mateusz's answers in this session on 2026-12-01 quoted per row, and the coordinator's continuous-mode defaults for his review. The v159 hotfix route itself is G-424 (`0c67ab78` on `main`, merged here in `faa8ddc3cd58cfeebccce19d8b931fc98ff53634`).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `faa8ddc3cd58cfeebccce19d8b931fc98ff53634`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-422-Q1 | `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837.md#IMPL-6`: how do the six worked templates carry the `First found by:` clause? | option A, byte-neutral (trim each row's own example prose), fallback B per file; C refused. Met byte-neutrally | that card | coordinator under continuous mode, for Mateusz's review | approved |
| G-422-Q2 | `…-0837.md#IMPL-7`: how does `review-cycle/SKILL.md` claim `tools/first_found_by.py`? | option A, byte-neutral claim, fallback B (+27 B); C refused. Met byte-neutrally (47,764 B) | that card | coordinator under continuous mode, for Mateusz's review | approved |
| G-422-Q3 | IMPL-7's DoD expects `'reports': 28`, but its own 35-row seed covers 27 reports (v140 has no class row) | the guide's arithmetic is the discrepancy; the seed is kept; the verifier adjudicated IMPL-7 verified (`…-0837-verify-report-20261201-1815.md`) | that card | coordinator under continuous mode, for Mateusz's review | approved |
| G-422-Q4 | Where does the lane widen next? | to all lifecycle modules (the specification's P1), queued after G-408 item (4) as the last item | the queue | Mateusz, 2026-12-01, "D1-A" | approved |
| G-422-Q5 | When is `docs/audits/pragmatic-review-report-v158.md#CR-01` fixed? | as the next P1 right after the layout-differential cycle (16.12.60), before G-423; the fix also removes its 26 `KNOWN_DIFFERENTIAL` entries; if sized large, ask again | that finding | Mateusz, 2026-12-01, "D2-A" | approved |
| G-422-Q6 | `…-0837-verify-report-20261201-1815.md#IV-01` (low, below the floor): `CLAUDE.md` says the clause is enforced by `tools/first_found_by.py` | fixed in the same P1 as Q5 (one `CLAUDE.md` sentence naming `finding_classes` as the enforcer) | that finding | coordinator under continuous mode, for Mateusz's review | approved |
| G-423 | Consumer travelio: verification never runs the real application; every PR and Jira task from a skill changing a foreign repository should say which part of the system it touches and what to check by hand | queued right after the v158 fix as one toolkit cycle over learn-project, impl-guide, impl-verify, outcome-review and pr-export: a critical-business-path field with its risk from traced callers, a running-app smoke lane delivered as a CI job (not local-only; with no CI, an owner gate), the QA depth rule (class A/B/C × usage, Required/Optional tables, no attack rows) and rule 4b (paste-ready requests with STAGING/VAULT slots for non-clickable paths) | that cycle | Mateusz, 2026-12-01: "wlasnie super by przy każdym PR lub zadaniu na jirze było to krótkie streszczenie na co zerknąć i której części systemu to dotyka jak wlasnie skille robia zmiany w \"obcym\" repo" and "ok tylko niech to nie bedzie lokalny smoke lane tylko zeby dodac do projektu w ci" | approved |
| G-425 | Consumer abdiag: a blocked writer's out-of-scope repair has no adoption route; ledger-init's refusal invites shortening the Goal; the `landed` guard fires only at verification; a below-floor Probe-defect IV cannot admit the measurement repair its verifier prescribes; v159 Q3 (a parallel verification fork on first and target-IV guides) | one scoped pragmatic review of this admission-parity family, queued after G-423 (abdiag's cycles are not blocked) | that review | coordinator under continuous mode, for Mateusz's review | approved |
| G-426 | How does a consumer-blocking toolkit defect run? | blocker mode: the reviewer returns report and patches as soon as they are final and their targeted tests pass, extended sweeps go to the gates and the verifier; while a hotfix is in flight no new heavy background step (wave, final close, full gate, verifier) starts | every hotfix | Mateusz, 2026-12-01, "Tak" | approved |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837.md`
- Scope: none
- State: `reviewed`
- Evidence: `faa8ddc3cd58cfeebccce19d8b931fc98ff53634`
- Next: `none`
