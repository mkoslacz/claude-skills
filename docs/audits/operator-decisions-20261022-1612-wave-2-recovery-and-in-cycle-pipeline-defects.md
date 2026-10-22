# Operator decisions — 16.6.0 wave 2 recovery, cycle B's EFF-01 and in-cycle pipeline defects

**Generated:** 2026-10-22 16:12:20
**Source:** operator instructions in session, 2026-10-22 (Mateusz): "a da rade to do kolejnej rundy aby nie czekac na kolejny release?" (on the partial-admission conflict), "tak samo G-45", and "od teraz jak wychodzi jakakolwiek wada toolkitu podczas tego naprawiania sprawdzaj co zrobic przez pragmatic-review aby upraszczac a nie przekombinowywac w celu zwiekszenia jakosci, szybkosci, oszczednosci tokenow, niezawodnosci i dodawaj do tej wersji przez add-to-cycle"; standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `b81d29b8fd695a763e4de24b9e30d42d6595a658`

## Context

Wave 2 of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md` (run `c16-w2`) integrated workstream B (`IMPL-3`..`IMPL-13`), and its repair `c16-w2s` fixed `IMPL-12`'s fixture (`6d801216`, `e9b5416d`). Workstream C could not be integrated: the executor's `IMPL-14` was refused, and `IMPL-15`/`IMPL-16` were committed on top of it, so their cherry-picks conflict. Its retry `c16-w2r` (`04a50d97`) turned three tests red at integration (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/c16-w2r/close-round/05-integration-lane.out`), and a second repair of Agent 3 is refused: `INNER_REDISPATCH: repeated hunt/repair needs the next cycle; no extra launch in a spent pass`. Workstream D (`IMPL-17`, `IMPL-18`) passed but sits behind C in the close. Cycle B's closing outcomes are committed in `b81d29b8`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-43 | Is cycle B's `EFF-01` (OP-13's reading cannot reach its after-value) repaired? | no — rejected, see Finding decisions | The defect is the observable, not the product: G-23 designated SPA's full path as OP-13's evidence and it prints `resume_ok keys=` at `be960ff5`. `landed` is inadmissible because the reading still prints `EvidenceViolation`; a re-emission would cost a delivery round for a low finding whose effect is already evidenced. | Mateusz (standing instruction; recommended option) | approved |
| G-45 | May the orchestrator correct a delegated integration table whose fix stage wrote its own commit into every row's `Commit` cell? | yes, once, recorded | `records.noindex/c16-w2s/codex-B.integration.md`: the brief defines `Commit` as the card's own commit; rows 1–3 now name the executor's `acfe5f91` and rows 4–5 the fix stage's `41dfa6c3`; every `Measured at` cell is unchanged and the stage's table is kept beside it as `codex-B.integration.fix-stage-original.md`. The defect itself enters this version under G-46. | Mateusz ("tak samo G-45") | approved |
| G-46 | Do the pipeline defects found while delivering this cycle wait for the next release (G-33)? | no — they enter 16.6.0 | Each defect is judged first by a scoped `/pragmatic-review` (simplify or delete, never add machinery; goals: quality, speed, token cost, reliability), and its rows enter this cycle through `/add-to-cycle` at the next round boundary. Batch so far: partial-admission integration of a refused card under admitted ones; the fix stage overwriting `Commit` cells; a second repair of one agent within a round refused by the attempt limit; a writer fixture name only the whole-tree lifecycle sweep classifies; a guide-time reading built on records the fix itself makes unreachable (`OP-09`); `launch-outcome`'s integration capture spanning later unrelated commits (G-42). G-33 still governs a pipeline-only `IV-nn` the verification emits. | Mateusz (2026-10-22 instructions above) | approved |
| G-47 | How does wave 2 finish without a second Agent 3 repair? | revert `04a50d97` (`61803a7f`); re-deliver workstream D in its own repair run; `IMPL-14`, `IMPL-15` and `IMPL-16` go to the cycle's next repair round | The tree stays green for waves 3 and 4. `IMPL-14`..`IMPL-16` are reported attempted and not integrated, so the verification records them and the repair round re-delivers them from the retained diffs (`8bd4fdd6`, `a89f0206`, `fb654ed0`, `04a50d97`). | Mateusz (standing instruction; recommended option) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-20261022-1359.md#EFF-01` | rejected | operator | OP-13's own reading cannot reach its after-value on the unmodified SPA clone (G-23 measured the omission as SPA's own); the product effect is evidenced by the designated full path, which prints `resume_ok keys=` at `be960ff5`, and a re-emitted OP-13 would spend a delivery round on a low measurement defect | SPA's own closing outcome, or a consumer report, shows OP-13's full path refusing |

## Handoff
- Source: `operator instructions in session, 2026-10-22`
- Scope: `docs/audits/outcome-review-operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-20261022-1359.md#EFF-01`
- State: `reviewed`
- Evidence: `b81d29b8fd695a763e4de24b9e30d42d6595a658`; `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/c16-w2r/close-round/05-integration-lane.out`
- Next: re-deliver workstream D; scoped `/pragmatic-review` of the G-46 batch; `/add-to-cycle` at the round boundary
