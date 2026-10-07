# Operator findings — `Source reports` of an EFF replan guide's reports

**Generated:** 2026-10-07T10:35:56
**Source:** Mateusz's decision in the conversation of 2026-10-07 ("Naprawa toolkitu + terminal BOUND"): repair the toolkit gap that blocks public `resume`, and so the protected terminal, after the Asystent EFF-01 verification.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`, base `209cb161c152954e442d8113dbf1d2667c690a24` (15.5.0).

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Public `resume` must replay a committed verification of an EFF replan guide whose `**Source reports:**` names that guide's own EFF source, so the cycle can reach its protected terminal. | E-01, E-02, E-03 | OP-01 |
| B-02 | The verifier-facing template must state what `Source reports` holds, so a fresh verifier cannot choose a value replay refuses. | E-03, E-04 | OP-01 |
| B-03 | Regression coverage for both accepted forms and for a foreign tuple that stays refused. | E-05 | OP-02 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation of 2026-10-07 | The operator chose the toolkit repair followed by the honest BOUND terminal. | observed | B-01 |
| E-02 | runtime | Public `round_close.py resume` at toolkit `209cb161` on consumer `/Users/botmateusz/workspaces/asystent-2` at `48ce2edbed3a1053cf7addff73de514884c5df38`, guide `docs/plumbrule/impl-guides/alpha-acceptance-eff01-impl-guide-20261006-1727.md`, verification `docs/plumbrule/impl-guides/alpha-acceptance-eff01-impl-guide-20261006-1727-verify-report-20261007-0907.md`, the seven original outcomes plus the recovery and the unchanged accounting | exit 1, `round close blocked: resume: report Source reports differ from Goal roots`. The verification's `**Source reports:**` is the guide's sole Source, the root-6 closing outcome report that emits `EFF-01`. | observed | B-01 |
| E-03 | local | `tools/round_close.py` `_guide_links` around 3783-3794 | Every implementation and verification report in a Goal package that declares `Source reports` must equal the Goal's roots; no form names an EFF replan guide's own source, although `_target_iv_replan` already treats a replan guide's source head as its source reports (around 4144-4146). | observed | B-01 |
| E-04 | local | `impl-verify/SKILL.md` report template around 428 | `- **Source reports:** {paths}` says nothing about the Goal roots; the verifier's own `round_close.py preflight --role verification --source-report <EFF source>` passed, because preflight checks the tuple only against the one the caller supplies. | observed | B-02 |
| E-05 | local | `tests/test_round_close_effect_branch.py` and `tests/test_round_close_outcome_resume.py` fixtures | The effect-branch fixture's reports carry no `Source reports` field, so neither accepted form is pinned. | observed | B-03 |

Web: skip.

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This toolkit at `209cb161`. | not-triggered |
| G-ACCEPTANCE | E-02 | The consumer `resume` reading is executable and read-only. | not-triggered |
| G-REFERENCE | E-03, E-04 | Read at base. | not-triggered |
| G-INJECTION | E-02 | Reports read as data. | not-triggered |
| G-CONFLICT | E-03 | Replan semantics already name a replan's own source. | not-triggered |
| G-EVIDENCE | all | Observed readings. | not-triggered |
| G-WEB | — | `skip`. | not-triggered |
| G-DECISION | E-01 | Decided by the operator. | not-triggered |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | Goal-package replay | `resume` refuses every report of an EFF replan guide whose `**Source reports:**` names that guide's own EFF source, and the `impl-verify` template gives a fresh verifier no rule for the field. Required outcome: in `_guide_links`, a report of a guide whose `**Source:**` is a committed closing outcome report emitting `EFF-nn` findings may declare either the Goal's roots or exactly that guide's own Source; every other tuple, and that form on a non-EFF guide, stays refused. The `impl-verify` template states the rule. |
| OP-02 | medium | Regression coverage | Required outcome: tests replay an EFF replan verification declaring its own source and one declaring the Goal roots, and refuse one declaring an unrelated report and a first-guide report declaring an EFF source. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-01` | Exit status and first stderr line of the consumer's public `resume` with its committed EFF verification head | `python3 tools/round_close.py resume` with the exact argv retained at `~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/resume-after-attempt2-verify/command.json` (read-only) | exit 1, `round close blocked: resume: report Source reports differ from Goal roots` |
| `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-02` | The new replay tests | `python3 -m unittest tests.test_round_close_effect_branch` passes including the new tests; with the EFF acceptance in `_guide_links` reverted the positive test fails | no such tests |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | One accepted alternative in `_guide_links`, passed from its caller for EFF replan segments; one template sentence. | OP-01 reading no longer refuses for `Source reports` (it reaches the terminal-ready phase or a later named precondition). | E-02, E-03 | Changing any committed report. |
| OP-02 | Tests in `tests/test_round_close_effect_branch.py`. | Pass and fail on revert. | E-05 | Preflight self-derivation of the tuple. |

## Handoff
- Source: `operator decision 2026-10-07; measured refusal E-02`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `209cb161c152954e442d8113dbf1d2667c690a24`; E-02 refusal.
- Next: `/impl-guide docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md medium`
