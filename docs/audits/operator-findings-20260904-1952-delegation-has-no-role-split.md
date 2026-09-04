*plumbrule v12.0.1*

# Operator findings — a delegated runtime may be handed any part of the cycle, because nothing says which part is its own

**Generated:** 2026-09-04 19:52:50 CEST
**Toolkit version:** 12.0.1
**Source:** operator instruction on 2026-09-04 that the orchestrator writes the guide, the delegated runtime implements it, and the orchestrator verifies — and that the skill must ensure this rather than leave it to whoever writes the launch
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

`references/runtime-execution.md` `## Delegated execution` already binds the **substance** of what a
delegated runtime returns: a claim set to re-measure, never evidence, with exit status `0` and
well-formed output explicitly not admission. That rule is good and this finding does not touch it.
What it does not bind, and nothing else does either, is **which part of the cycle may be delegated
at all**.

## Findings
| ID | Sev | Area | Finding |
|---|---|---|---|
| OP-01 | high | `start-impl/SKILL.md` and `impl-guide/SKILL.md` against `references/runtime-execution.md` `## Delegated execution` | **The two skills that own planning and execution never mention a delegated executor, so nothing stops one being handed the planning, the execution and its own evidence in a single launch.** Measured: the string `delegat` appears **0** times in `start-impl/SKILL.md` and **0** times in `impl-guide/SKILL.md`, while `references/runtime-execution.md` names it and is the only file that does. The consequence was reached in one step on 2026-09-04: an orchestrator delegating a round wrote a launch asking an external runtime to author the implementation guide, implement every card **and** write the implementation report, which the operator stopped. Nothing in the toolkit would have refused it, and the resulting artifacts would have carried no marker distinguishing them from work the orchestrator planned. The separation that makes this lifecycle mean anything — a plan written by one party, executed by another, and verified by a third who did neither — is stated for **launched sub-agents** through the worker protocol's execution/verdict ownership, and is stated nowhere for a delegated external runtime. Outcome: `start-impl/SKILL.md` states that a delegated runtime executes cards and never authors the guide it executes or the verification of its own work, `impl-guide/SKILL.md` states that a guide is authored by the orchestrating session, and a report recording delegated cards names the runtime that executed them so a reader can see the split rather than infer it. |

## Expected effects

The reading is a proxy — the substring `delegat` stands for "this skill has anything to say about a
delegated executor" — and declares it. Its negative control is
`references/runtime-execution.md`, which certainly names delegation: without it, a zero in the two
skills would be indistinguishable from a search rooted in the wrong place or a vocabulary the
repository does not use at all.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md#OP-01` | whether the planning and execution skills say anything about a delegated executor | `python3 -c "import pathlib,re;si=pathlib.Path('start-impl/SKILL.md').read_text();ig=pathlib.Path('impl-guide/SKILL.md').read_text();rt=pathlib.Path('references/runtime-execution.md').read_text();pat=re.compile(r'delegat',re.I);print({'start_impl_names_a_delegated_executor':len(pat.findall(si)),'impl_guide_names_a_delegated_executor':len(pat.findall(ig)),'control_delegation_is_named_in_the_runtime_reference':len(pat.findall(rt))>0})"` — run from the repository root. proxy: the substring `delegat` stands for a skill having any rule about a delegated executor; negative control: `references/runtime-execution.md` must be found to name it, proving the two zeros are absence rather than a vocabulary the repository never uses → `True` beside two zeros | `{'start_impl_names_a_delegated_executor': 0, 'impl_guide_names_a_delegated_executor': 0, 'control_delegation_is_named_in_the_runtime_reference': True}` |

## Handoff
- Source: `operator instruction, 2026-09-04 19:52`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `d91c4bd`. The reading re-run verbatim at that commit returns its emission value with the control passing. **The event that produced this finding is recorded because it is the measurement:** a launch was written and started that gave an external runtime the guide, the implementation and the report together; it was stopped before it wrote anything, and its worktree is clean at `d91c4bd`, so nothing needs reconciling. **What must not be over-corrected:** this is not a rule against delegation. `## Delegated execution` deliberately permits it and this repository has a granted, sandboxed invocation for exactly that. The rule being asked for is narrower — that the party who wrote the plan is not the party who executes it, and neither is the party who verifies it — and it already exists for launched sub-agents, where the worker protocol makes the orchestrator's integrated run the verdict of record and an agent's own green run never one. **What must not be lost:** the delegated grant is pinned to a sandbox on purpose. A role rule is not a reason to relax it.
- Next: `/impl-guide docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md high`
