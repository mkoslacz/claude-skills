# Operator decisions — stale tests found by the self-closing delivery cycle's final close

**Generated:** 2026-10-20 23:50:47
**Source:** operator instruction in session, 2026-10-20 — Mateusz: "Wydanie może być 16.5.0 nie pytaj tylko działaj" (proceed on the recommended option without asking), applied when the final close of wave 3 (run `sc-w3`) of `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md` failed its integration lane
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `559955f7732113353745ee7cdf3eb06ddef2e4d8`

## Context

The integration lane of the final close at `3595b50e` failed three readers: `tests.test_workflow_codex` `test_a_failed_delegated_card_retries_once_through_prepare` (`WAVE_DRIVER_RETRY: Agent 1 predecessor record is not bound by its run's launch-input.json`) and `test_a_reattached_launcher_leaves_one_retainable_launcher_transcript` (`WAVE_DRIVER_RETAIN: Agent 1 launcher has no parsable receipt or wrapper return`), whose fixtures predate IMPL-20's launch-input scope and its refusal of a launcher with neither receipt nor wrapper files; and `tests.test_lightweight_contract` `ProseAssertionSubjectTests`, naming fourteen prose-presence assertions that wave 3 added to `tests/test_wave_driver.py` (IMPL-15, IMPL-16, IMPL-17, IMPL-20, IMPL-22, IMPL-27) and `tests/test_falsifiable_card_contract.py` (IMPL-28). A read-only diagnosis found every failure a stale test and no production regression. `tests/test_workflow_codex.py` is owned by no card; the other two files are card-owned, and their delegated re-delivery would re-run workstream G's whole Codex pipeline for mechanical assertion rewrites.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-20 | Who repairs the stale tests the final close's integration lane found? | the orchestrator, in the fix-stage role | One integration commit `559955f7732113353745ee7cdf3eb06ddef2e4d8` touching only `tests/test_workflow_codex.py`, `tests/test_wave_driver.py` and `tests/test_falsifiable_card_contract.py`: the two fixtures carry the launch input and launcher return IMPL-20 requires, and the fourteen assertions assert exact values or declare the prose subject. No production file changes. The recommended option under "nie pytaj tylko działaj", by the G-15 precedent; a one-time exception to the delegated-writer rule that the independent verifier measures with IMPL-15..IMPL-17, IMPL-20, IMPL-22, IMPL-27 and IMPL-28. | Mateusz | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-20`
- Scope: none — this register decides no finding; it records one integration exception for the cycle's final close
- State: `reviewed`
- Evidence: run `sc-w3` `close-round/06-integration-lane.err` at `3595b50e`; `559955f7`
- Next: `wave_driver.py close-round 3 sc-w3 --final` for the guide
