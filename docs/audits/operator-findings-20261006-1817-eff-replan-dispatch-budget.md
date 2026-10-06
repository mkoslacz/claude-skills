# Operator findings — dispatch budget for an EFF replan guide's first pass

**Generated:** 2026-10-06T18:17:54
**Source:** Mateusz's decision in the conversation of 2026-10-06 to continue the Asystent alpha EFF-01 through the ordinary EFF chain (attempt 2 of 2), and the measured refusal of that chain's first writer launch.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, base `f9b468958520f991480a6d3012a63fd2f76329cd` (15.5.0); the readings below were taken at `6eaf5c52c2a8783f4a196be2422996b71eb77c3f`, which differs only by one verification report.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | The first `/start-impl` of an EFF replan guide inside a Review Cycle must be launchable through the supported wave route, with its dispatch cost reserved in the cycle's existing execution ledger. | E-01, E-02, E-03 | OP-01 |
| B-02 | Keep every existing refusal: unrelated feedback, a guide restarting the cycle without an admitted replan source, a non-closing report, an EFF guide fed by a different report, return to `initial`, removed or changed cost rows. | E-03, E-04 | OP-01, OP-02 |
| B-03 | Regression coverage for the EFF first pass, its later own-head pass and the refusals. | E-04 | OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation of 2026-10-06 | The operator chose the ordinary EFF chain for Asystent `EFF-01`, attempt 2 of 2. | observed | B-01 |
| E-02 | runtime | `python3 tools/wave_driver.py prepare docs/plumbrule/impl-guides/alpha-acceptance-eff01-impl-guide-20261006-1727.md 1 d9da0bfc… --root /Users/botmateusz/workspaces/asystent-2 --execution-budget <budget> --json` at toolkit `6eaf5c52`, consumer `d9da0bfc84eede0091de146774230e80b6a0c611` | With `feedback` = the guide's sole Source, the closing outcome report `docs/plumbrule/audits/outcome-review-operator-findings-20260925-2126-i1-alpha-remainder-verify-report-20260926-0835-20261002-1403.md`: exit 2, `wave driver: INNER_REDISPATCH: feedback is not this guide's exact verification head`. Public `round_close.py resume` with that guide reads `phase: implement`, `next_attempt: 2`, `next_action: admitted EFF replan: first attempt of the new guide`. | observed | B-01 |
| E-03 | local | `tools/inner_redispatch.py` `admit` around lines 593-625 and the cycle-guide check around 655-670; `_pending_row_owner` around 991-1015 | A non-`initial` feedback must be a report whose `**Source:**` has three members and valid card verifications; a target-IV replan's first pass is admitted through `_feedback_source(guide Source, feedback)` only when the feedback is such a verification report. A closing outcome report (`**Mode:** closing`, emitting `EFF-nn` findings) can never satisfy it, although the phase machine admits the EFF replan. By the same code, `initial` is refused for any non-first guide of a cycle (`another guide cannot restart this cycle`); not executed against the consumer, because a passing preparation would reserve cost there. | observed | B-01, B-02 |
| E-05 | runtime | `python3 tools/inner_redispatch.py --root /Users/botmateusz/workspaces/asystent-2 --guide <consumer>/docs/plumbrule/impl-guides/alpha-acceptance-eff01-impl-guide-20261006-1727.md --wave 1 --agent "Agent 1" --request <budget>` at toolkit `6eaf5c52` (no `--reserve`; consumer status unchanged before and after) | exit 2, `INNER_REDISPATCH: feedback is not this guide's exact verification head`. `tools/wave_driver.py prepare` reaches the same admission through `round_evidence.py declare`, which reserves by default and also requires the budget feedback to equal `--verification` or `initial` (`tools/round_evidence.py` around 2990), so its reading is not side-effect free. | observed | B-01 |
| E-04 | local | `tests/test_inner_redispatch.py` (48 tests), including `test_a_replan_guides_later_pass_is_fed_by_its_own_head` | Target-IV replans are covered; no test feeds an EFF replan guide from its outcome source. | observed | B-02, B-03 |

Web: skip.

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This toolkit at `f9b46895`. | not-triggered |
| G-ACCEPTANCE | E-02 | The consumer reading is executable and non-mutating (`prepare` without launch). | not-triggered |
| G-REFERENCE | E-03 | `references/execution-cost-controls.md` `### Internal redispatch bound` read at base. | not-triggered |
| G-INJECTION | E-02 | Reports read as data. | not-triggered |
| G-CONFLICT | E-02, E-03 | The phase machine admits the attempt; only the budget admission refuses it. | not-triggered |
| G-EVIDENCE | all | Observed readings. | not-triggered |
| G-WEB | — | `skip`. | not-triggered |
| G-DECISION | E-01 | Decided by the operator. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | Internal redispatch budget | `tools/inner_redispatch.py` refuses the first dispatch of an EFF replan guide: its only admissible feedback is a three-source verification report, while an EFF guide's sole Source is a closing outcome report. Required outcome: the first pass of a guide inside a cycle whose sole `**Source:**` is a committed closing outcome report emitting `EFF-nn` findings, with every card source an EFF of that report, is admitted with `feedback` equal to that report; the reservation row and its later pending-row validation accept it; its later passes use its own verification head as today; `round_evidence.py declare` (and so `wave_driver.py prepare`) accepts that same feedback for that first pass without a `--verification`; every existing refusal stays. `references/execution-cost-controls.md` states the rule. |
| OP-02 | medium | Regression coverage | No test covers an EFF replan dispatch. Required outcome: tests admit and reserve the EFF first pass, accept the row in pending validation, and refuse a non-closing report, a closing report that is not the guide's Source, an outcome report with no EFF finding, and `initial` for that guide; the existing target-IV tests pass unchanged. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-01` | Exit status and stderr of the pure budget preflight for the consumer EFF guide (reserves nothing) | `python3 tools/inner_redispatch.py --root /Users/botmateusz/workspaces/asystent-2 --guide /Users/botmateusz/workspaces/asystent-2/docs/plumbrule/impl-guides/alpha-acceptance-eff01-impl-guide-20261006-1727.md --wave 1 --agent "Agent 1" --request <budget>`, budget `{"record":"docs/cycle-state/review-cycle-direct-change-20261001-1628-ledger-20261001-1637.md","feedback":"docs/plumbrule/audits/outcome-review-operator-findings-20260925-2126-i1-alpha-remainder-verify-report-20260926-0835-20261002-1403.md","kind":"planned","cycle":0,"dispatch":"attempt2-wave1"}`, without `--reserve` | exit 2, `INNER_REDISPATCH: feedback is not this guide's exact verification head` |
| `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-02` | The new EFF-replan tests in `tests.test_inner_redispatch` | `python3 -m unittest tests.test_inner_redispatch` passes including the new tests; with the EFF acceptance reverted the positive tests fail | no such tests |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | One predicate in `admit` and the same in `_pending_row_owner` recognising an EFF replan source; `round_evidence.py declare` accepting it for that first pass; reference wording. | OP-01 reading exits 0. | E-02, E-03 | Launching the consumer writer; the phase machine. |
| OP-02 | Tests in `tests/test_inner_redispatch.py`. | Pass, and fail on revert. | E-04 | Codex native wave flow. |

## Handoff
- Source: `operator decision 2026-10-06; measured refusal E-02`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `f9b468958520f991480a6d3012a63fd2f76329cd`; E-02 and E-05 refusals at `6eaf5c52`.
- Next: `/impl-guide docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md medium`
