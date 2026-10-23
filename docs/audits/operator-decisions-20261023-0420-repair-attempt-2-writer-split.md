# Operator decisions — 16.6.0: repair attempt 2's writer split

**Generated:** 2026-10-23 04:20:00
**Source:** operator instructions in session, 2026-10-22 (Mateusz): standing instruction "nie pytaj tylko działaj" and "czysto, szybko, oszczednie i jakosciowo"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `21bc5bc860bdca7a2f32300af1226e49c2823d27`

## Context

G-56 and G-58 (`docs/audits/operator-decisions-20261023-0336-round-1-verification-triage-and-repair-round.md`) composed repair attempt 2 before `docs/audits/pragmatic-review-report-v7.md` existed. v7 holds six rows, CR-01..CR-04 in `tools/wave_driver.py`, which the guide gives Agent 2 (Workstream B, `IMPL-8`'s owner) together with `tests/test_wave_driver_routes.py` (`IV-01`'s file) and `tools/inner_redispatch.py` (v6 `CR-03`'s file). Handing all fourteen items to the Workstream C writer would put three cards and eleven rows, across both agents' files, on one serial writer.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-60 | Which writer carries each row of repair attempt 2? | split by the guide's file ownership, both writers in one wave-2 run | Agent 3 (Workstream C) carries `IMPL-14`..`IMPL-16` with `docs/audits/pragmatic-review-report-v6.md` `CR-01`, `CR-02` and `CR-04` (`tools/workflow_codex.py`). Agent 2 (Workstream B) carries `IMPL-8` as a measure-only card (no product byte, the G-54 reader) with `docs/audits/pragmatic-review-report-v7.md` `CR-01`..`CR-06`, `docs/audits/pragmatic-review-report-v6.md#CR-03` and `IV-01`. This amends G-56 for `IMPL-8` only (`IMPL-22` stays an orchestrator measure-only card) and G-58's single writer; every other term of G-56..G-58 holds, including `landed` closure, collect adoption of paths outside an agent's ownership, and the independent verifier's holistic audit of the diff. | Mateusz (standing instruction; recommended option) | approved |

## Handoff
- Source: `operator instructions in session, 2026-10-22`
- Scope: none — this register decides no finding; it assigns repair attempt 2's rows to its two writers
- State: `reviewed`
- Evidence: `21bc5bc860bdca7a2f32300af1226e49c2823d27`; `docs/audits/pragmatic-review-report-v7.md`
- Next: `wave_driver.py prepare` wave 2 `--cards IMPL-8,IMPL-14,IMPL-15,IMPL-16`
