*plumbrule v12.0.1*

# Operator findings — nothing bounds how many times an agent re-runs its own gates

**Generated:** 2026-09-03 14:44:20 CEST
**Toolkit version:** 12.0.1
**Source:** operator observation that one implementation report spent over an hour in its gates while the work was already finished
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | `references/worker-execution-protocol.md` and `start-impl/SKILL.md`'s gate instructions | **A launched agent is told which gates to run and never how many times, so a conscientious agent re-runs the whole contract suite after every revision and the cost is unbounded.** Measured on this round's implementation-report agent: **24** executions of `tests.test_report_content_contract` and **12** of `tools/lifecycle_gate_dispatch.py` — 36 runs of the repository's slowest module, which was independently measured at 864 s, 1,508 s and 1,711 s per run. The runs were **passing**: the sampled results read `Ran 58 tests ... OK` and `Ran 27 tests ... OK`, so this was not a repair loop chasing a failure but a re-verification loop confirming an unchanged verdict. `references/worker-execution-protocol.md` mentions gates 15 times and states no bound on repetition; the phrase does not appear in it at all. The work itself had been complete for most of that hour — the delivered report carries 75 of 75 card rows and an `Attempted card subset` that parses to exactly the 75 refs under `finding_guard`'s own pattern. The cost is paid twice over, because the orchestrator must re-run the same gates on the integrated tree regardless: an agent's green run on its own worktree is never the verdict of record. Outcome: the protocol bounds gate execution to once per artifact at the end of the card, states that the orchestrator's run on the integrated tree is the verdict of record, and a re-run is admissible only after a change that could alter the result. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260903-1444-agents-reverify-in-a-loop.md#OP-01` | whether the worker protocol bounds how often a gate may be re-run | `python3 -c "import re,pathlib;t=pathlib.Path('references/worker-execution-protocol.md').read_text(encoding='utf-8');print({'gate_mentions':len(re.findall(r'gate',t,re.I)),'repetition_bounds':len(re.findall(r'once per (?:card|artifact)|only once|do not re-?run',t,re.I))})"` — run from the repository root | `{'gate_mentions': 15, 'repetition_bounds': 0}` |

## Handoff
- Source: `operator observation`, measured from the agent's own transcript
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `79914bd81075e8b240ea8e3804539ff05a948391`. The reader re-run at that commit returns the recorded value. The 24/12 counts were derived by parsing the agent's transcript for `tool_use` bash commands and classifying them, not estimated. **What must not be over-corrected:** an agent that never verifies is worse than one that verifies twice — five cards this round broke guards in modules they did not own, and the fix for those was agents running a module outside their named set. The bound belongs on repetition of an unchanged verdict, never on breadth of a single pass.
- Next: plan as a card, together with `docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md#OP-01`. The two compound: that finding makes one pass cheap, this one makes the number of passes finite, and the operator's complaint needs both.
