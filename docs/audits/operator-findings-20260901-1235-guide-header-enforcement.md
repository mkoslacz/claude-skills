*plumbrule v12.0.1*

# Operator findings — guide header enforcement

**Generated:** 2026-09-01 12:35:19 CEST
**Toolkit version:** 12.0.1
**Source:** operator request after `/start-impl` refused `docs/impl-guides/merged-review-v5-impl-guide-20260901-1151.md` for a missing mandatory `**Start profile:**` row, on a guide that had already passed `finding_guard.py check` and the full `guide-goal-plan` staged-role gate
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The reader below was authored from the affected contract, run at `e6ebf18`, and proved to
discriminate by splicing a plausible fix into an in-memory copy and re-running the same AST walk.
It is pipe-free by construction, so the `Read how` cell runs verbatim.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `tests/test_runtime_execution_contract.py` — `guide_card_plan_assignments`, `implementation_card_assignments`, `execution_plan_assignments`; the `guide-goal-plan` staged role in `references/finding_guard.py` | **A complete guide-header checker already exists, already emits the exact defect, and is never pointed at a tracked guide — so a guide that violates the mandatory header contract is committed, made immutable, and only refused later at execution time.** `impl-guide/SKILL.md` Step 6.4 lists five mandatory guide-level rows and states `Start profile is mandatory, even with no standard card`; `references/runtime-execution.md` repeats it. `implementation_card_assignments` and `execution_plan_assignments` already append the literal defect `guide has no single mandatory Start profile`, and `guide_card_plan_assignments` composes both. Measured by AST at `e6ebf18`: those three functions are called **14** times across the module and **0** of those call sites pass the content of a tracked guide — every argument is a module-level fixture constant or an inline template string. The consequence is not hypothetical and not confined to one author: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1151.md` was authored without the row, passed `finding_guard.py check` (which contains zero occurrences of any of the five row names), passed the full `guide-goal-plan` role gate — `lossless` plus four Markdown readers, dispatcher exit `0` — was committed and became immutable, and was then refused by `/start-impl` before a single card was attempted, forcing a whole replacement guide. Calibration matters here and cuts against overstating it: of the 35 guides added since the rule landed in `f2ee32e` (2026-08-16), **34 comply and exactly one does not**, so the contract is upheld today by the authoring skill's own discipline rather than by any gate — the gap is the unwired checker, not a systematic breakdown. The 54-of-91 figure over all tracked guides is dominated by files predating the rule and is not evidence of a live defect. Outcome: the existing checker is swept over every tracked guide written since the rule's boundary commit, so a missing or duplicated mandatory row fails at the staged-role gate that already runs on a guide commit, before immutability closes over it. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md#OP-01` | call sites of the three guide-header checker functions, counted two-sided as all call sites against those whose argument is read from a tracked guide rather than from a fixture constant | `python3 -c "import ast,re;P=chr(124);FN={'guide_card_plan_assignments','implementation_card_assignments','execution_plan_assignments'};S=re.compile(P.join(['read_text','ls-files','tracked_','iterdir','rglob','open\\(']));t=open('tests/test_runtime_execution_contract.py',encoding='utf-8').read();c=[n for n in ast.walk(ast.parse(t)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in FN and n.args];print({'checker_call_sites':len(c),'call_sites_reading_a_tracked_guide':sum(1 for n in c if S.search(ast.unparse(n.args[0])))})"` | `{'checker_call_sites': 14, 'call_sites_reading_a_tracked_guide': 0}` |

## Handoff
- Source: `operator request` — cover the gap that let a guide missing a mandatory header row pass every gate and reach immutability
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `e6ebf18` — reader run at that commit, exit `0`; discrimination proved by splicing a tracked-guide sweep into an in-memory copy, moving the reading from `{'checker_call_sites': 14, 'call_sites_reading_a_tracked_guide': 0}` to `{'checker_call_sites': 15, 'call_sites_reading_a_tracked_guide': 1}`; boundary commit `f2ee32e` located with `git log -S`, post-boundary compliance measured at 34 of 35
- Next: `/impl-guide docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md low`
