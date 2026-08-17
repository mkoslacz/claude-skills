# Operator findings — wave dispatch wastes a run, and every agent re-runs the whole suite

**Generated:** 2026-08-17 23:39:42
**Source:** operator request during the `review-cycle-delivery-20260817-2209` run, after guide execution wave 1 dispatched four workstreams and three of them produced nothing
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` — `start-impl/SKILL.md` and `references/runtime-execution.md`

## What happened

Guide execution wave 1 of `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
dispatched four parallel workstreams in isolated worktrees against expected base
`d0a4ab0411acd5da494b35cb302788eaba24bcc8`. Every worktree was provisioned at
`02e17924ddf07acdeeb2e4a6626334635b62e648` — an ancestor twelve commits behind, in whose tree the
guide file does not exist at all.

One agent (workstream A) investigated, confirmed the expected base was a pure fast-forward descendant
and its tree clean, ran `git merge --ff-only`, and completed both its cards. The other three
(workstreams C, D, F) followed the procedure as written — which prescribes only "stop" — and
returned having read nothing and written nothing.

Cost of that dispatch: **2,283,970 ms wall time and 547,175 subagent tokens, of which three of four
workstreams produced no work product.** The whole wave had to be dispatched a second time.

This is the **second recorded occurrence of the same failure**.
`references/runtime-execution.md` already documents the first, on 2026-08-02: "two of three agents
were provisioned worktrees checked out at `8c86eae` — a lineage-era commit in which the guide being
implemented and `references/finding_guard.py` do not exist. Both detected it only because they
happened to look." The fix that round was a **detection** rule. Detection fired correctly this time
and the run was still wasted, because detection is not prevention and "stop" is not recovery.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ critical | 11. DevOps / 8. Defensive | The wave-dispatch procedure verifies the agent's base **after** dispatch and prescribes a single outcome. `references/runtime-execution.md`'s `## Mandatory HEAD precondition` has the orchestrator name the expected base, each agent report `git rev-parse HEAD`, and the orchestrator compare — at which point the agent "**stops** until the base is resolved". `start-impl/SKILL.md` restates it the same way ("A mismatch stops that agent's work until it is resolved"). Nothing checks the base **before** agents are launched, and nothing authorises the one recovery that is always safe. The contract *is* guarded, but only on its detection half: `tests/test_runtime_execution_contract.py::RuntimeExecutionContractTests::test_the_head_precondition_is_mandatory_and_evidenced` extracts that section and asserts it contains `rev-parse HEAD` and the 2026-08-02 incident commit — so the guard pins that agents must *look*, and pins the evidence for the first occurrence, while pinning nothing about acting before dispatch or recovering after. Measured this round: three of four dispatched agents produced nothing, at 547,175 subagent tokens, while a fourth recovered unaided by fast-forwarding a clean tree to a descendant base. Requested outcome: the orchestrator verifies each agent workspace's base **before** launching that agent; the procedure carries an authorised recovery — clean tree plus HEAD an ancestor of the expected base means fast-forward and proceed, divergent or dirty still stops; and the guard is extended to pin both, so a second wasted dispatch of this shape is impossible rather than merely visible. |
| OP-02 | ⚠️ medium | 17. Quality Feedback Loop / 6. Performance | `start-impl/SKILL.md`'s `HOW TO IMPLEMENT A CARD` block — which the skill instructs the orchestrator to **copy verbatim into every agent prompt** — tells each agent "Run tests — all must pass (not just new ones)". The orchestrator is then separately told to "Run the full test suite to catch cross-workstream issues" after each wave and again in the final check. So a wave of N agents executes the same full suite N + 1 times, N of them concurrently on one machine. Measured this round: the full Python suite is `Ran 921 tests in 1684.628s` — 28 minutes — and wave 1 had four agents, so the procedure as written asks for five executions of it, four of them competing for the same CPU. Requested outcome: an agent in a wave runs **targeted** tests — its own modules plus the modules its declared file scope can reach — and is **forbidden** from running the whole suite; the orchestrator runs the complete suite once at integration and fixes what it finds. The full-suite obligation moves, it does not disappear. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-01` | the contract test asserting that the wave-dispatch procedure carries a pre-dispatch base verification and an authorised fast-forward recovery | `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_head_precondition_prescribes_pre_dispatch_verification_and_recovery`; once it exists, revert the recovery clause from `references/runtime-execution.md`'s `## Mandatory HEAD precondition` and confirm that same test reddens | no such test exists — the command errors with `AttributeError`. The one test that does read that section, `test_the_head_precondition_is_mandatory_and_evidenced`, asserts only that it contains `rev-parse HEAD` and the 2026-08-02 incident commit: detection and first-incident evidence, never prevention or recovery |
| `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-02` | whether the block `start-impl/SKILL.md` copies into every agent prompt still instructs the agent to run the whole suite, and whether a contract test pins the prohibition | `python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_text();b=s[s.index('## HOW TO IMPLEMENT A CARD'):s.index('## PROGRESS TRACKING')];print(len(re.findall(r'all must pass|full test suite|full unit/integration/e2e', b)))"` plus `grep -rlc 'targeted' tests/test_runtime_execution_contract.py tests/test_skill_behaviour.py` | `1` — the copied block carries one whole-suite instruction; no test pins any prohibition |

## Design constraints measured at emission

Both fixes are **rewrites, not additions**. The byte budgets leave no room for appended prose:

| Budget | Value | Headroom |
|---|---|---|
| `delivery` family invocation ceiling | 96,000 B | — |
| `impl-guide` live invocation | 95,448 B | **552 B** |
| `impl-verify` live invocation | 94,761 B | 1,239 B |
| `start-impl` live invocation | 92,037 B | 3,963 B |
| `start-impl/SKILL.md` per-file target | 29,982 B | 18 B, falling to **4 B** once `…-2209.md#IMPL-08` lands its +14 B template edit |

`references/runtime-execution.md` is read by `start-impl`, `impl-guide` **and** `impl-verify`, so any
growth there is paid three times and the binding constraint is `impl-guide`'s **552 B**. Growth in
`start-impl/SKILL.md` is paid once against 3,963 B of invocation headroom, but that file's own 30,000 B
target is nearly exhausted and it carries no `TARGET_EXEMPTIONS` entry.

`CLAUDE.md` ranks the two remedies: move detail off the mandatory path **before** recording a new
ceiling. Rewriting the existing `## Mandatory HEAD precondition` numbered list and the single
whole-suite sentence in the copied block is therefore the first thing to try, and is expected to
satisfy both findings without appending a section to either file.

**Growth is nonetheless permitted where it is justified — operator decision, 2026-08-17.** The
ranking above is a preference, not a prohibition, and this repository has already moved a ceiling
correctly once: `IMPL-9`'s +344 B on `references/untrusted-content.md` breached the same family and
the ceiling moved rather than the text, because that text *was* the capability the card existed to
add. A fix here may do the same. What it may **not** do is move a number without saying where the
number came from. Any implementation that raises a ceiling or adds a `TARGET_EXEMPTIONS` entry MUST
record, in its implementation report:

1. **Why the text could not move off the mandatory path** — specifically, why the rewrite-in-place
   route was insufficient, rather than merely less convenient.
2. **Which family actually bound it**, re-measured live rather than copied from this table, with the
   exact command. `CLAUDE.md` records that a recorded rationale was wrong once and that the fix is to
   measure: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes, load_fixture;b=load_fixture('context-budget.json')['families']['delivery'];print(b['ceiling_bytes']-invocation_bytes('impl-guide'))"`
3. **Why the new number is that number** — what it is derived from and what headroom it leaves, so a
   later reader can tell a measured ceiling from a convenient one. A ceiling set to "current usage
   plus a round number" is the shape to avoid.
4. **What the ceiling change costs the other readers.** `references/runtime-execution.md` is on the
   mandatory path of three skills, so a byte added there is paid three times; a `TARGET_EXEMPTIONS`
   entry in `tools/skill_payload_budget.py` goes stale by design and the tool fails when it does.

## Ordering constraint

`OP-02` edits `start-impl/SKILL.md`, which `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-08`
is editing in the currently running wave. `OP-02` must therefore land **after** `IMPL-08`, and must be
measured against the post-`IMPL-08` byte count, not against 29,982 B.

## Boundary

This report asks for prevention and for the full-suite obligation to move to the integrator. It does
**not** ask for the HEAD precondition to be weakened, for a divergent or dirty tree to be resolved
automatically, or for the full suite to stop being run — CLAUDE.md's measured gotcha that an agent
running only its own card's gates misses what it broke stays true, and is exactly why the obligation
moves to integration rather than disappearing.

## Handoff

- Source: `operator request during the review-cycle-delivery-20260817-2209 run, after wave 1 dispatched four workstreams and three produced nothing`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `0c9b2e4`; wave-1 dispatch `wt9nsktfm` — 4 agents, 2,283,970 ms, 547,175 subagent tokens, three workstreams returning no work product against expected base `d0a4ab0` while every worktree sat at `02e1792`; full Python suite measured at `Ran 921 tests in 1684.628s`
- Next: `/impl-guide docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md medium`
