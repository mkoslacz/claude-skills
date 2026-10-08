# Operator findings — terminal owner for a stall or bound after an EFF branch

**Generated:** 2026-10-08T12:08:23
**Source:** Mateusz's decision in the conversation of 2026-10-08 ("Naprawa toolkitu teraz"): repair the toolkit gap that keeps the protected terminal owner from recording the stall the public `resume` reports for the Asystent alpha acceptance cycle after its EFF branch.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, base `0c7c5e6587c95e38898cbc423a6c18719e389dde` (15.5.0).

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | The protected terminal owner must reach the terminal stop that public `resume` derives for a cycle whose replay needs its closing outcomes (an EFF branch), so the cycle gets its terminal ledger. | E-01, E-02, E-03 | OP-01 |
| B-02 | No closing outcome may turn a stall or bound into success, and an operator gate still cannot ride on a derived stop. | E-03, E-04 | OP-01, OP-02 |
| B-03 | Regression coverage replaces the two tests that pin the refusal. | E-04 | OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation of 2026-10-08 | The operator chose to repair the toolkit before the terminal and the successor cycle. | observed | B-01 |
| E-02 | runtime | Public `round_close.py resume` at toolkit `0c7c5e65` on consumer `/Users/botmateusz/workspaces/asystent-2` at `c05dd60b69f9b00ea3619042073b2c3add7015b9`, argv retained at `~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/resume-after-o5/command.json` | exit 0, `phase: blocked`, `stop_reason: stall`, `budget_state: exhausted`, `next_action: STALL: operator must re-scope or end the work; no further attempt is admitted`, with the seven original outcomes and the recovery replayed. | observed | B-01 |
| E-03 | runtime | `python3 ~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/terminal-subject-probe/probe.py <that command.json> with` and `… without` (read-only; calls `tools/terminal_owner.py` `_subject` with the same inputs, launches nothing) | `with`: `ValueError terminal owner: a stall stop cannot consume closing outcomes`. `without`: `RoundCloseError resume/outcome: committed recovery omitted from explicit replay: docs/plumbrule/audits/outcome-review-alpha-acceptance-not-read-recovery-20261005-2252.md`. No input reaches the owner. | observed | B-01 |
| E-04 | local | `tools/terminal_owner.py` `_subject` around 318-333; `tests/test_terminal_effect_branch.py` `test_dirty_effect_verification_cannot_become_success` and `test_unavailable_effect_outcome_cannot_become_success` | A `BLOCKED` machine refuses any `outcomes`, and the BOUND branch refuses them too, although replay already consumed them before the stop was derived. `round_close.py` `_replay_outcome_group` separately refuses an outcome group after a stop, which is correct and out of scope. The two tests assert the refusal messages instead of a non-success terminal stop. | observed | B-01, B-02, B-03 |

Web: skip.

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This toolkit at `0c7c5e65`. | not-triggered |
| G-ACCEPTANCE | E-03 | The `_subject` reading is executable and read-only. | not-triggered |
| G-REFERENCE | E-04 | Read at base. | not-triggered |
| G-INJECTION | E-02 | Reports read as data. | not-triggered |
| G-CONFLICT | E-04 | Replay order already places outcomes before the derived stop. | not-triggered |
| G-EVIDENCE | all | Observed readings. | not-triggered |
| G-WEB | — | `skip`. | not-triggered |
| G-DECISION | E-01 | Decided by the operator. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | Terminal owner | `tools/terminal_owner.py` `_subject` refuses closing outcomes for a derived stall and for a bound, so a cycle whose replay needs them (an EFF branch) can never reach its protected terminal. Required outcome: when the replay itself consumed exactly the supplied outcomes (the order public `resume` accepts) and the replay derived a stall, or the bound condition holds, the owner proceeds to that non-success stop; it never declares success from them, a `BLOCKED` stop with an `operator_gate` stays refused, and outcomes the replay did not consume stay refused by replay. |
| OP-02 | medium | Regression coverage | Required outcome: the two effect-branch tests assert the stall and the bound stop reached through the owner with outcomes, not success and not the old refusal; a new test refuses an `operator_gate` on the derived stall; the existing success-path and missing-outcome tests stay unchanged. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` | First output line of the `with` reading | From the consumer root, `TOOLKIT=<measured toolkit checkout> python3 ~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/terminal-subject-probe/probe.py ~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/resume-after-o5/command.json with` (read-only) | `with REFUSED ValueError terminal owner: a stall stop cannot consume closing outcomes` |
| `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02` | The effect-branch terminal tests | `python3 -m unittest tests.test_terminal_effect_branch` passes including the changed and new tests; with the acceptance in `_subject` reverted the changed tests fail | the two tests assert the refusal |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | The outcome refusals in `_subject` become an admission of the replay-consumed outcomes for a derived stop. | OP-01 reading prints `with OK stall`. | E-03, E-04 | `_replay_outcome_group`; success rules; operator-gate evidence. |
| OP-02 | Tests in `tests/test_terminal_effect_branch.py`. | Pass and fail on revert. | E-04 | Launching a real owner. |

## Handoff
- Source: `operator decision 2026-10-08; measured refusal E-03`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `0c7c5e6587c95e38898cbc423a6c18719e389dde`; E-02 resume, E-03 refusal.
- Next: `/impl-guide docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md medium`
