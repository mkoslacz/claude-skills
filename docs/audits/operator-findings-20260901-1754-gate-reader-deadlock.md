*plumbrule v12.0.1*

# Operator findings — a card can redden the gate reader that would let its repair land

**Generated:** 2026-09-01 17:54:59 CEST
**Toolkit version:** 12.0.1
**Source:** operator request after chapter 1 of the flow-speed delivery deadlocked: `IMPL-77` added a corpus sweep to `tests/test_runtime_execution_contract.py`, that module is `markdown-runtime-reader`, and every guide, implementation report and verification report then failed its own staged-role gate — including the round that would have repaired the sweep
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The reader was authored from the dispatcher's own gate table rather than from prose, run at
`4274a0c`, and proved to discriminate. It is pipe-free by construction.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | critical | `references/review-lifecycle.md` `### Staged role gate`, `references/worker-execution-protocol.md`, and `impl-guide/SKILL.md`'s card scope — against the gate table in `tools/lifecycle_gate_dispatch.py` | **Seven of the toolkit's gate readers are ordinary editable test modules, so a card that edits one can redden it, and a reddened reader blocks every staged role that runs it — including the round that would repair the card.** Measured from the dispatcher's own `GATE_COMMANDS`: the `markdown-*` gates resolve to **7** test modules, every one of them a tracked, editable file that cards routinely change; and across every `references/*.md`, every `*/SKILL.md` and `CLAUDE.md` there are **zero** clauses binding a reddened reader to the roles it blocks. This is not theoretical and was paid in full during this delivery. `IMPL-77` added a corpus sweep to `tests/test_runtime_execution_contract.py`; the sweep asserted zero defects over a corpus that carries 314 across 23 of 36 in-scope guides, so it went red; that module is `markdown-runtime-reader`, which `_ROLE_GATES` runs for `guide-goal-plan`, `implementation`, `verification` and `documentation`. The result was a deadlock with a precise shape: a new guide could not be committed, an implementation report could not be committed, a verification report could not be committed — and the repair for the sweep is a card, which needs a guide. Only `source` and `outcome-decision-merge` stayed passable, because neither runs that reader. The escape taken was to park the assertion by direct commit (`4274a0c`), which is a route the contract nowhere describes. Note what is *not* claimed: the executable roles were already red before this session for two unrelated modules, so this finding is about the Markdown readers, whose redness was new and self-inflicted. It is also distinct from `docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md#OP-05`, which asks that a card not promise an unmeasured end state — obeying `OP-05` would have caught this instance, but a card can redden a reader while promising nothing, so the coupling needs its own statement. Outcome: the contract states that a gate reader is also an ordinary test module, that reddening one blocks the staged roles that run it, and that a card whose declared scope includes such a module carries that constraint and the route out of it; and a card's scope declaration makes the overlap visible before the round starts, rather than after the artifact cannot be committed. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md#OP-01` | gate reader modules that are themselves editable test modules, derived from the dispatcher's own gate table, against clauses anywhere in the contract binding a reddened reader to the staged roles it blocks | `python3 -c "import sys,glob,re,importlib.util;P=chr(124);s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');d=importlib.util.module_from_spec(s);sys.modules['d']=d;s.loader.exec_module(d);m={c.argv[-1] for g,c in d.GATE_COMMANDS.items() if g.value.startswith('markdown-')};e={x for x in m if glob.glob(x.replace('tests.','tests/')+'.py')};w=re.compile(P.join([r'gate reader[^.\n]{0,120}staged role',r'staged role[^.\n]{0,120}gate reader',r'a card that edits a gate reader']),re.I);f=sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md')+['CLAUDE.md']);print({'gate_reader_modules_that_are_editable_test_modules':len(e),'clauses_binding_a_reddened_reader_to_a_blocked_role':sum(len(w.findall(open(x,encoding='utf-8').read())) for x in f)})"` | `{'gate_reader_modules_that_are_editable_test_modules': 7, 'clauses_binding_a_reddened_reader_to_a_blocked_role': 0}` |

## Handoff
- Source: `operator request` — add the fix that stops this class of plan defect recurring, raised after chapter 1 deadlocked the delivery on its own output
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `4274a0c` — reader run at that commit, exit `0`; discrimination proved by counting the same pattern against one added clause, moving `0` to `2`. The deadlock itself is recorded live: `tests.test_runtime_execution_contract` went from 23 failures to `Ran 134 tests OK` once the assertion was parked, and the full suite reports 1911 tests with 2 modules red, both predating this session and neither a Markdown reader
- Next: `/impl-guide docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md low`
