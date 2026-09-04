*plumbrule v12.0.1*

# Operator findings — the assigned tier is reported after the round, never enforced while the round can still change

**Generated:** 2026-09-04 09:32:07 CEST
**Toolkit version:** 12.0.1
**Source:** operator review of `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-01` on 2026-09-04 — that finding's outcome is a reading plus a sentence in a skill, and the operator observed this is one of the most important findings for economy and speed, so detection after the fact does not close it
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

`…-0840#OP-01` measured the failure correctly — 23 of 23 agents launched at one tier, two of them
assigned `standard` by the guide's own plan — and its outcome is *"a reading reports
assigned-versus-launched tier per agent for a completed round, and the orchestrating skills state
that the plan's tier is the launch value rather than a suggestion."* That is detection plus prose,
and prose is precisely what already existed and failed: `impl-guide` resolved the tiers correctly,
`references/runtime-execution.md:537-539` carries the table, and the execution plan listed the tier
for every agent. All three were present and the launch typed a literal anyway, twenty-three times.
This finding asks for the enforcement point that would have refused it.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | the wave-integration boundary in `start-impl`, against the launch records the protected-admission producer already consumes | **Nothing compares a launched agent's resolved model and effort against the tier its card was assigned, at a moment when the round can still act on the difference.** Measured: **0** tracked files compare a launch record to an assigned tier. Both halves of the comparison already exist and are already machine-readable — the guide's execution plan states a tier per agent, and each agent's own `agent-*.jsonl` carries `message.model` and a top-level `effort`, which `tools/protected_runtime_record.py` already reads as `accepted_model` and `accepted_effort` for a different purpose. Measured on this repository's own launches: the overnight round's records read `claude-opus-5` / `high` for all 23 agents against a plan assigning `economy`, `standard` and `high`; the wave launched immediately after this was measured reads `claude-opus-5`/`xhigh` twice, `claude-sonnet-5`/`xhigh` three times and `claude-sonnet-5`/`low` once, matching its plan exactly. So the reading is available, discriminating, and currently consumed by nobody. The cost is paid on every agent of every round in both directions at once: the same single literal overspent Opus on six mechanical cards and **under-powered** the hardest ones, because `high` in the `default` profile resolves to Opus 5 at `xhigh` and the launch sent `high`. Outcome: wave integration refuses when a launched agent's resolved model or effort differs from the tier its card was assigned, naming the agent, the assigned tier and the two resolved coordinates — a refusal at the wave boundary, where the round can still relaunch, rather than a report after it. |

## Expected effects

The reading is a proxy and says so. It carries **two** named negative controls rather than one,
because a looser first draft returned `1` twice, each time on a different real file: the
protected-admission producer, which reads the very same two coordinates from the very same records
for verifier admission, and a runtime-contract test that genuinely refuses a wave over a tier —
but over delegation scope, not over the plan. Both were executed at emission. The command is
pipe-free by construction, since a `|` in a Markdown table must be escaped and Python then reads it
as a literal pipe rather than alternation.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260904-0932-tier-enforced-at-the-wave.md#OP-01` | how many tracked files compare an agent's launch record against the tier its card was assigned | `python3 -c "import pathlib,re;ps=list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md'))+list(pathlib.Path('tests').glob('*.py'))+list(pathlib.Path('tools').glob('*.py'));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');pats=[r'launch record[^.]{0,90}assigned',r'assigned tier[^.]{0,90}launch record',r'resolved model[^.]{0,90}differs[^.]{0,90}plan',r'plan[^.]{0,60}tier[^.]{0,60}differs[^.]{0,60}launched'];h=[str(p) for p in ps if any(re.search(x,g(p),re.I) for x in pats)];print({'files_comparing_launch_record_to_assigned_tier':len(h),'control_admission_producer_excluded':'tools/protected_runtime_record.py' not in h,'control_delegation_wave_test_excluded':'tests/test_runtime_execution_contract.py' not in h})"` — run from the repository root. proxy: regex co-occurrence of launch-record and assigned-tier vocabulary stands for "compares them"; negative control 1: `tools/protected_runtime_record.py`, which reads `accepted_model` and `accepted_effort` from the same records for admission and must not count → excluded; negative control 2: `tests/test_runtime_execution_contract.py`, whose `test_a_wave_mixing_an_unadmitted_tier_with_delegation_splits_or_refuses` refuses a wave on a tier property but for delegation scope → excluded | `{'files_comparing_launch_record_to_assigned_tier': 0, 'control_admission_producer_excluded': True, 'control_delegation_wave_test_excluded': True}` |

## Handoff
- Source: `operator review of …-0840#OP-01, 2026-09-04`; launch records under `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `364a309eca9e44c1479fba0117654eefee9d45a0`. The reading re-run at that commit returns the recorded value and both negative controls pass. **Why this is not a duplicate of `…-0840#OP-01`:** that finding asks for a reading over a completed round and a sentence in the orchestrating skills; this one asks for a refusal at the wave boundary. Its own subject is the reason — the information was already stated in three places and a literal was typed anyway, so a fourth statement changes nothing, and a report that arrives after the round cannot spend the tokens back. Both may be closed by one card; neither closes the other. **What must not be over-corrected:** a wave whose plan and launch agree must integrate without ceremony, and a legitimate uplift — a card the plan itself resolves upward with its reason recorded, as four agents of the v6 round were — is not a mismatch. The refusal is for a launch that ignores its plan, not for a plan that resolved a tier deliberately. **What is already available and needs no new machinery:** both halves of the comparison exist, are machine-readable, and one of them is already parsed by `tools/protected_runtime_record.py`.
- Next: `/impl-guide docs/audits/operator-findings-20260904-0932-tier-enforced-at-the-wave.md medium`
