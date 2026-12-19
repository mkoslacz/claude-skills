# Goal — B-17 guardian idle wait, self-evidenced chain shape and pre-verify progress

**Toolkit version:** 16.12.95
**Generated:** 2026-12-19 08:28:00 CET
**Goal doc:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-goal.md`
**First guide:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261219-0820.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md`

## Goal

An idle guardian wakes its LLM ten times less often. Option A/B toolkit-repair releases need no hand-written chain-shape exemption, and a cycle resumed after a pre-verify stop no longer reports a round as running once it is verified.

## Business acceptance criteria

These criteria remain fixed across repairs. Exercise the real entry points against temporary fixtures and repositories, never a live guardian session, inbox or consumer repository. Measure each source command at the closing verification head and check the resulting behaviour independently.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | An idle `receive --wait` lasts up to 300 seconds and returns empty output on timeout. A message arriving during the wait is claimed within one 1 s tick, and a guardian whose caller or binding changed is refused on wake. The `receive --wait` arguments are unchanged. `references/guardian-mode.md` documents the 300-second wait and asks for a foreground tool timeout above it. | Require OP-01 to print `True True`. Drive `receive --wait` through the wrapper with patched time, once idle past the deadline, once with an arrival on the first tick (counting sleeps) and once with a changed pane. Replay the existing argument refusals. Compare the wrapper prompt's SHA-256 with the edited reference. |
| BC-2 | A consumer pragmatic-review report whose own Findings rows all declare `**Chain shape:** option A` or `option B` passes the newest-release check with no `CHAIN_MATRIX` cell and no hand-written reason. Any other consumer report without a terminal `legacy`+`new` pair is still flagged. Only the frozen historical table remains, the v171/v172 entries are gone, and it cannot grow without a test failing. | Require OP-02 to print `True True`. Run `unshaped_consumer_reports` on synthetic repositories covering a single-row and a mixed A/B report, a missing row declaration, `option C`, a Summary-only declaration and an HTML-commented one. Then run it on the live `CHANGELOG.md` sections 16.12.95, 16.12.94 and 16.12.51 with and without `CHAIN_MATRIX`. Confirm `NO_CHAIN_SHAPE_REPORTS` is gone and `toolkit-repair/SKILL.md` step 6 names the declaration. |
| BC-3 | `round_close.py progress` shows the stopped round of a completed pre-verify-resumed cycle as `stopped`: `1 done / 0 running`, "no round is running", repair round `1` of `1`. An in-progress resumed cycle still shows `1 running` and "a verification is owed", and chains without a resumption act render as before. | Require OP-03 to print `True True`. Render the completed and in-progress fixtures and an act-free chain, reading the rounds row, ELI5, repair-round row, `Rounds detail:`, `spent_rounds` and `next_attempt`. Repeat with the canonical and bulleted act shapes and with a `Blocked verification` naming a report. Confirm `progress-status/SKILL.md` names `stopped`. |

All three criteria also require the complete local gate, including `tests.test_guardian_host`, `tests.test_consumer_chain_e2e`, `tests.test_toolkit_repair_contract`, `tests.test_round_close` and `tests.test_round_close_2`, to pass. Retain the 4,420,000 B orchestration cap, the 48,000 B per-skill target, all tests and coverage floors. Deliver only on the authorized feature branch. No merge, tag, push, `./install.sh`, `version.txt` or `CHANGELOG.md` change is part of delivery.

## Loop playbook

1. Use `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py` to derive the legal next phase. Admit the exact guide and cards through `begin_implementation_attempt` before dispatch. One `/start-impl` attempt plus its fresh independent verification consumes one delivery round. Waves, observations, planning, report acceptance and outcomes consume none.
2. Start with `/start-impl docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md`. Verify only a newer matching implementation report with `/impl-verify <guide> <exact-impl-report>`. Preserve the verification chain and every open IV. Repair cumulatively dirty cards first with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Once clean, plan any remaining target IVs from their exact report. Every IV or EFF guide copies the same Goal doc, First guide, Parent cycle, severity floor and Start profile. Keep the default profile.
3. Require a clean cumulative chain, empty branch target set and complete global checks before closing outcome. Run `/outcome-review <current-source> <verification_chain_head>` for each ordered root against the same closing head. Process emitted effects in order, replacing only the emitting branch head. An achieved outcome emits no further finding. Use a fresh independent no-history owner for every verification and outcome, with protected admission and original evidence.
4. Require the complete BC pass/fail table, green regression, quality and holistic checks, all roots measured, and empty target and effect queues before success. Keep unrelated legacy refs visible outside this cycle.

## Evidence and guardrails

Persist each full phase snapshot, package identity, test counts, gate readings, target deltas, routing, admission and costs in the authoritative report or ledger. After the staged role check, commit and digest, project only `artifact_path`, `artifact_commit`, `artifact_sha256`, `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector` and `next_action`. Count all admitted cycle refs cumulatively.

Round 5 can complete its verification and outcomes. Block before attempt 6, after two consecutive globally empty `left(n)` observations, on zero implemented cards, weakened tests, falling test count, incomplete checks, unavailable independent admission, scope change, recurrence, paperwork or an unresolved operator decision. A blocked run retains the immutable handover and cannot succeed.

At termination write the complete terminal ledger once, check its staged role, commit and digest it. Use the exact `"cycle_complete":true` from `round_close.py resume` for ordinary closure. Only an explicit operator request calls for the protected frozen v1 attestation and the exact matched line from `terminal_goal_handoff`.

## Iteration ledger

Each row represents an open-set observation. Accumulate rows in the authoritative evidence and issue the complete ledger once at termination.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|
