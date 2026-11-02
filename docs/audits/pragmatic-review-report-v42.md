# Pragmatic Review — v42

## Review moment
- **Date:** 2026-11-02 17:25:52
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 17440dc25d82ac00fe8de4121f4e3ea5fbd6f6e2 — docs: close the 16.9.0 closing outcomes G-124 and G-128 left owed (G-152)
- **Scope:** `tools/wave_driver.py` and its one wording twin in `tools/round_close.py`, limited to two delivery defects measured during 16.11.0: the final `close-round` handover and the `launch-outcome` collection refusal
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.11.0

## Summary

Both defects are about what an orchestrator is told, not about what the checks decide. Each refusal was correct, cheap and taken before any paid owner ran. Each one cost a retry and a diagnosis because the tool's own text pointed at the wrong input. The final `close-round` handover states that its collections "already reach" the integration base and hands a `--cards` list. For a multi-wave first attempt closed without `--collection`, both are false: the handed `launch-verify` command refuses `missing card receipts` for every earlier wave's card. The `launch-outcome` refusal and `resume`'s next action ask for "each wave's close-round collect.json", and a consumer read that as every wave of the cycle, including the replaced guide's round 1. The largest honest subtraction is to delete the false sentence and the redundant `--cards` from one handover branch and to narrow two strings. Deriving earlier collections from the records root is not proposed: a derived route was deleted in `08dae703` because every recorded derivation refused.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | ⚠️ med. | `tools/wave_driver.py` `close_round`, the `inputs.final` branch that builds `next_command` and `next_note` | One refused `launch-verify` and a diagnosis per multi-wave first attempt closed without `--collection`. Measured in this repository on 2026-11-01. The final handover `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex/c21-w2/close-round/handover.md` of a two-wave round carries one `--collection` (wave 2's `collect.json`) and `--cards IMPL-3,IMPL-5,IMPL-7,IMPL-8,IMPL-10`. Run as handed, `launch-verify-1.json` refused at `before-verifier`: `before-verifier writer provenance: missing card receipts: IMPL-1, IMPL-11, IMPL-2, IMPL-4, IMPL-6, IMPL-9`. The same call with both waves' `collect.json` and no `--cards` (`launch-verify-1b.json`) was admitted. `start-impl/SKILL.md`'s close line names no `--collection`; only `references/implementation-report-authorship.md` documents it | Nothing. The `--cards` flag the branch adds for a first attempt is redundant, because `launch-verify` derives the attempted set from the report (`launch-verify-1b` admitted without it). The sentence "The cumulative collections already reach --integration-base." is true only when `--collection` was passed. `--collection` itself stays, and a repair attempt that declared `--cards` keeps handing them (`launch-verify-2` with `--cards IMPL-6` was admitted) | `--collection` on `close-round` was added by `ae0a2387` (operator acts between waves, [IMPL-10] of 16.3). It is kept, and so is the explicit-collection design: `08dae703` deleted the derived `launch-outcome` route because every recorded derivation refused. `git log -S'already reach --integration-base'` returns only `ae0a2387`, which wrote the sentence beside `--collection`, where it is true. No record justifies it without that flag, or a first attempt's `--cards`; also searched `CLAUDE.md` and the declared audit roots | In the `--final` branch, delete `--cards` from the handed command when the run declared no `--cards`. When the guide plan has waves before `N` and no `--collection` was passed, replace the "already reach" sentence with one naming the earlier wave numbers whose `collect.json` the command lacks. No refusal, derivation, record or state is added |
| CR-02 | 5 | 💡 low | `tools/wave_driver.py` `launch_outcome` refusal "`--collection is required: pass each wave's close-round collect.json …`" and its twin in `tools/round_close.py` `resume`'s next action | One refused `launch-outcome` and a diagnosis in the Litoralul Flutter consumer on 2026-11-02. It passed the predecessor guide's round-1 collections too, and the gap collection read the IV replan guide at a round-1 commit: `path <IV guide> exists on disk, but not in d4707ee`. In that repository `d4707ee` is "reserve planned dispatch attempt1-wave2-codex for wave 2 of …-impl-guide-20261101-1105.md", the replaced guide. The same call with only the IV guide's round-2 collections was admitted, and its protected closing outcome measured 9 of 9 achieved | Nothing. The refusal is correct: a collection of another guide's round cannot be bound to `--guide`. Only the wording that sent the consumer there changes. Two pinned strings in `tests/test_round_close_outcome_resume.py` (lines 993, 1004) move with it | The required-collection refusal comes from `08dae703` ("name --collection in that refusal and in resume's next action"). That justifies naming `--collection`, not the "each wave's" scope; searched `git log -S"each wave's close-round collect.json"` | Narrow both strings to `--guide`'s own waves, for example "each close-round collect.json of --guide's own waves (an IV replan's predecessor rounds are not its waves)". No check is added |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v42.md#CR-01` | The final handover of a multi-wave first attempt closed without `--collection` hands no `--cards` and names the earlier waves it lacks; a single-collection repair keeps its `--cards` | From the repository root: `python3 -m unittest tests.test_wave_driver.CloseRoundTests.test_a_final_handover_names_the_earlier_waves_it_does_not_carry`. The observable is the exit status of a test the card writes over a two-wave fixture's real `close-round --final` handover | `FAILED (errors=1)` at `17440dc25d82ac00fe8de4121f4e3ea5fbd6f6e2`; the test is absent |
| `docs/audits/pragmatic-review-report-v42.md#CR-02` | Lines carrying the unscoped "each wave's" collection wording in each of the two refusal texts' files | From the repository root: `grep -c "each wave's close-round collect.json" tools/wave_driver.py tools/round_close.py`; proxy: the literal wording of the `launch-outcome` refusal and `resume`'s next action; negative control: `grep -c "each wave's close-round collect.json" tools/round_evidence.py` -> `0` | `tools/wave_driver.py:1` and `tools/round_close.py:1` at `17440dc25d82ac00fe8de4121f4e3ea5fbd6f6e2` |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `close-round --collection` | one `append` option, its handover use and one paragraph of `references/implementation-report-authorship.md` | It carries operator acts and earlier waves into the final handover. A derived replacement was the route `08dae703` deleted after every recorded derivation refused | `ae0a2387`, `08dae703` |
| `launch-verify`'s `missing card receipts` readiness refusal | one preflight step before the protected record | It caught the incomplete handover before any paid verifier, which is the refusal's job (`CLAUDE.md`: compare collected receipts with the report's attempted cards) | `launch-verify-1.json` |
| `launch-outcome`'s gap-collection guide read at the gap head | one `git show` per gap | It refuses a collection that does not belong to `--guide`; the consumer's admitted retry shows that the refusal was right | consumer report of 2026-11-02 |

## Additive recommendations found and dropped

- Deriving each earlier wave's `collect.json` from the records root inside `close-round --final`: an addition, and against the recorded deletion in `08dae703`.
- A new `close-round --final` refusal when earlier waves' collections are missing: an addition that would also misfire on a repair attempt whose cards sit in one later wave. The handover sentence in CR-01 covers the same need without a check.
- Adding `--collection` to `start-impl/SKILL.md`'s close line: an addition to a mandatory-path file with a context-budget cost. The handover is what a fresh session reads.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `17440dc25d82ac00fe8de4121f4e3ea5fbd6f6e2`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v42.md low`
