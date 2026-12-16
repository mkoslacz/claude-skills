# Goal — B-16 shared memory and session quality

**Toolkit version:** 16.12.92
**Generated:** 2026-12-16 11:12:00 CET
**Goal doc:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112-goal.md`
**First guide:** `docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261216-1111.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Stall window:** 2
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md`

## Goal

Users on either host can select the same semantic memory service, catch invalid session notes immediately and refresh the session index without changing the notes.

## Business acceptance criteria

These criteria remain fixed across repairs. Exercise the real entry points in temporary homes and fixture vaults. Use local substitutes for clients and a controlled HTTP endpoint. Measure each source command at the closing verification head and check the resulting behaviour independently.

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | Claude Code and Codex can use an explicitly configured `brain-vault` server on loopback or over HTTPS. Both clients explain the same four memory tools. Operators can check registration offline and request a bounded read-only status check. Previous stdio and SSH installations still work. | Require OP-01 to print `True`. Exercise dry-run, skip and real registration paths against fixtures for both clients. Read back their JSON and TOML, inspect both startup contexts and pointers, and reject a remote plain HTTP URL. Trace local and network doctor calls, including a failed probe, and confirm the HTTP route never invokes SSH. Repeat the legacy profile contracts. |
| BC-2 | Claude receives actionable feedback immediately after writing or editing a failing session note. Valid notes and unrelated writes stay silent, and no hook blocks a tool or changes a note. Codex receives the exact post-write validation reminder. | Require OP-02 to print `True`. Apply twice beside foreign settings, inspect doctor, invoke the installed hook on valid and invalid v3 notes and excluded paths, then uninstall. Compare exit statuses, JSON, note bytes and foreign settings. Inspect the Codex startup output and managed pointer. Compare `ALLOWED_STATES` with the planning base. |
| BC-3 | A Phase 1 refresh builds an accurate, reproducible topic index with a recent slice and reports malformed notes by name. Users can preview the result or skip a refresh below the lag threshold. No note or curation decision changes. | Require OP-03 to print `True`. Run the CLI and doctor on the same fixtures, including broken YAML, tied dates and lag on either side of 25. Compare the index count, cluster membership, recent order, date and malformed list. Check the directory before and after a repeat, dry run and simulated replacement failure. Confirm the Phase 1 instructions preserve the separation from later phases. |

All three criteria also require the complete local gate and all `test_brain_memory*` and `test_memory_curate*` modules to pass. Retain the 4,420,000 B orchestration cap, per-skill budgets, tests and coverage floors. Deliver only in the authorized feature worktree. No real home, vault, other checkout, release file, merge, tag or push is part of delivery.

## Loop playbook

1. Use `references/prototype-delivery-phase-machine.md` and `references/review-cycle-phase-contract.py` to derive the legal next phase. Admit the exact guide and cards through `begin_implementation_attempt` before dispatch. One `/start-impl` attempt plus its fresh independent verification consumes one delivery round. Waves, observations, planning, report acceptance and outcomes consume none.
2. Start with `/start-impl docs/impl-guides/b16-brain-memory-impl-guide-20261216-1112.md`. Verify only a newer matching implementation report with `/impl-verify <guide> <exact-impl-report>`. Preserve the verification chain and every open IV. Repair cumulatively dirty cards first with `/start-impl <guide> <repair-IDs> <exact-verify-report>`. Once clean, plan any remaining target IVs from their exact report. Every IV or EFF guide copies the same Goal doc, First guide, Parent cycle, severity floor and Start profile. Keep the default profile.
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
