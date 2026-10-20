# Operator decisions — the self-closing delivery cycle's integration repairs after wave 3

**Generated:** 2026-10-20 23:05:33
**Source:** operator answers in session, 2026-10-20 — Mateusz chose "Orkiestrator poprawia (G-18) (Recommended)" when this session reported that the mypy re-delivery of wave 1's cards was refused by the inner redispatch bound (`INNER_REDISPATCH: extra cycle 2 exceeds 1/1`), and then instructed "Wydanie może być 16.5.0 nie pytaj tylko działaj" (release 16.5.0 approved; proceed on the recommended option without asking), under which this session widened G-18 and recorded G-19
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `51179259508238f15d3f2ce6566a50fe0b3da43c`

## Context

The full gate at `bc50498d` and `python3 -m mypy` at `33d29ab1` read six type errors introduced by this cycle's waves (`tools/workflow_codex.py` 1366/1367 and `tools/report_kit.py:203` from wave 1/2, `tools/outcome_measurement_recovery.py:1931` from wave 1, `tools/wave_driver.py:6512` from wave 3) and two `StepOwnershipTests` failures in `tests/test_continuous_mode_contract.py`: the step table in `review-cycle/SKILL.md` names none of the three tools this cycle shipped (`tools/report_kit.py`, `tools/resource_resumption.py`, `tools/readiness_resumption.py`). `review-cycle/SKILL.md` is owned by no card of the guide `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md`, and the delegated re-delivery route for the card files was spent.

Wave 3's close (run `sc-w3`) integrated all fourteen writer commits and then refused four times: the staged ledger reservation blocked the integration capture (committed as `33d29ab1` by the gated dispatcher); the old closing step names `re-test`, `install` and `prepare-next` were no longer accepted once IMPL-15..IMPL-17 had landed; tier honouring found no runtime for `agent1-workstream-G.launcher.attempt-2.jsonl`, the Workflow harness's retry of workstream G's launcher (both wrappers' `.out` record `gpt-6-luna`/`max`); and the new non-final integration lane (IMPL-22) failed only on the recorded context figures, re-recorded in two passes as `c7c728ec` and `01409240`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-18 | Who fixes the cycle's type errors and the step-table gap once the re-delivery bound is spent? | the orchestrator, in the fix-stage role | One integration commit `51179259508238f15d3f2ce6566a50fe0b3da43c` by a fix-stage-role agent: the six mypy errors above fixed without behaviour change, and the two existing step-table rows in `review-cycle/SKILL.md` extended with the three tool paths. Widened from the four errors first reported to six errors plus the step table under the operator's "nie pytaj tylko działaj". A one-time exception to the delegated-writer rule; the independent verifier measures it with the cards whose files it changes (IMPL-2, IMPL-4, IMPL-11, IMPL-23..IMPL-26). | Mateusz | approved |
| G-19 | Is wave 3's close admitted with tier honouring skipped for the retried launcher? | yes | `close-round` with `--skip honouring=…` naming the retried launcher record and the wrappers' recorded pair; the residual honouring shape (a harness retry of a launcher the declared resolution does not name) is reported to the independent verifier as an IMPL-19 observation. The non-final integration lane's context-figure failure is carried to the final close, which reruns the lane before the full gate. Recorded under "nie pytaj tylko działaj". | Mateusz | approved |

## Handoff
- Source: `operator answers in session, 2026-10-20`
- Scope: none — this register decides no finding; it records two integration exceptions for the cycle's final close
- State: `reviewed`
- Evidence: `next-round-b/run/fullgate-bc50498d.log`; run `sc-w3` `close-round/` steps and `close-round-3.json`
- Next: `wave_driver.py close-round 3 sc-w3 --final` for the guide, then its implementation report
