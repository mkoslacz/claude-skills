*plumbrule v12.0.1*

# Operator findings — the report-content sweep is re-derived per call and run three times per artifact

**Generated:** 2026-09-03 13:55:20 CEST
**Toolkit version:** 12.0.1
**Source:** operator observation that one report's gate takes over ten minutes, and that a sweep should touch new documents once
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The operator asked why gating one new report costs eleven minutes. It is not the report: the module
sweeps the whole corpus, re-derives that corpus on every call, and the whole module then runs three
separate times for the same tree state.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | `tests/test_report_content_contract.py`'s `tracked_report_corpus`, `paths_added_before` and `indexed_report_inventory` | **The report corpus is re-derived from Git on every call: 3.7 s a time, 42 call sites, and only 14 distinct results are possible.** Measured: `tracked_report_corpus('75a6362')` costs 3.91 s on a first call and 3.61 s on an immediate second — no memoisation between them — and it is called from **42** sites while the module declares only **14** distinct `*_RULE_COMMIT` boundaries. `paths_added_before` is a `git log --diff-filter=A` history walk costing 2.6 s and is likewise uncached; `indexed_report_inventory` is uncached. Only the innermost `_indexed_text_snapshot` carries `@functools.lru_cache`, so the expensive Git work above it repeats while the cheap text read below it does not. Timed individually, 40 of the module's 235 tests take 61 s, extrapolating to ~360 s isolated; the corpus derivation alone accounts for the bulk of it. The corpus is **immutable input** — pre-boundary reports are committed lifecycle artifacts that cannot change, and the boundary is a fixed commit — so a result keyed on (boundary, prefix, role, subtree, index state) is stable for the whole run by construction. Outcome: the corpus and its history walk are memoised on that key, so at most 14 derivations occur per run instead of 42-plus, and the module's wall clock falls without any assertion being removed. |
| OP-02 | medium | `tools/lifecycle_gate_dispatch.py` and `tools/concurrent_test_run.py` against a single staged artifact | **The same whole-corpus sweep runs three times for one new report, on one unchanged tree.** `tools/lifecycle_gate_dispatch.py:126` invokes `python3 -m unittest tests.test_report_content_contract` as a staged-role reader; `tools/concurrent_test_run.py` runs the same module as part of the whole-tree gate; and the authoring agent is briefed to run it too, because the module enforces the very rules the round added. Each pass re-derives the same 229-report corpus over the same index state and reaches the same verdict. Measured on this round: 235 tests over 229 reports and 6.0 MiB per pass, observed at 864 s, 1,508 s and 1,711 s in three separate wave runs under contention. Nothing distinguishes the three verdicts, so two of the three are re-establishing a fact the first already established. Outcome: one execution per artifact per tree state, with the later consumers reading that result rather than re-deriving it, and the duplication is either removed or recorded as a deliberate independent check with its reason. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-01` | whether the corpus derivation is memoised, and how many call sites share how few boundaries | `python3 -c "import sys,re,time,pathlib;sys.path.insert(0,'.');sys.argv=['x'];src=pathlib.Path('tests/test_report_content_contract.py').read_text();import tests.test_report_content_contract as m;t0=time.time();m.tracked_report_corpus('75a6362');t1=time.time();m.tracked_report_corpus('75a6362');t2=time.time();print({'first_call_s':round(t1-t0,2),'second_call_s':round(t2-t1,2),'call_sites':src.count('tracked_report_corpus('),'distinct_boundaries':len(set(re.findall(r'RULE_COMMIT = .([0-9a-f]+).',src)))})"` — run from the repository root | `{'first_call_s': 3.91, 'second_call_s': 3.61, 'call_sites': 42, 'distinct_boundaries': 14}` |
| `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-02` | how many independent commands run the module for one staged artifact | `python3 -c "import pathlib;d=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();c=pathlib.Path('tools/concurrent_test_run.py').read_text();print({'dispatcher_runs_it':'test_report_content_contract' in d,'whole_tree_runs_all_modules':'unittest' in c})"` — run from the repository root, and read alongside the launch brief that tells the authoring agent to run it | `{'dispatcher_runs_it': True, 'whole_tree_runs_all_modules': True}` |

## Handoff
- Source: `operator observation`, measured here
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `bd6263d44cd9ad7fc99a76ac0617377e15f4d02f`. Both readers re-run at that commit returning the recorded values. **The pre-boundary half of the sweep is not the waste and must not be removed to make this faster.** It is asserted as a floor precisely to prove the readers still fire on the legacy corpus — `IMPL-47` demonstrated that this round by removing its boundary in-process and observing 41 subtest failures across 21 committed reports. Legacy reports are immutable, so a violation in them can never be repaired; asserting them as a floor is the only way to keep the reader honest without demanding an impossible fix. The saving in `OP-01` comes from deriving that corpus once instead of 42 times, not from sweeping less of it.
- Next: plan both as cards. `OP-01` is a pure memoisation with no assertion removed and is safe to land immediately. `OP-02` must not simply delete a run: the three passes exist for different reasons (author self-check, staged-role gate, whole-tree regression), so the card either makes the later consumers read the earlier result for an unchanged tree state, or records the duplication as deliberate with its justification.
