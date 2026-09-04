*plumbrule v12.0.1*

# Operator findings — the continuous mode names where its durable state lives, this run wrote seventy-six kilobytes of it outside the repository instead, and nothing noticed

**Generated:** 2026-09-04 19:25:11 CEST
**Toolkit version:** 12.0.1
**Source:** operator instruction on 2026-09-04 that a repository being worked on should carry a folder holding the current review cycle's failures, decisions and related running state
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

`references/continuous-mode.md` `## Durable run state` already answers half of this, and answers it
well: **R14/P2** requires the mode's state to live in files rather than in the conversation, so a
context reset resumes a run instead of restarting it, and each record is its own minute-stamped file
under `docs/impl-guides/`. The contract is not missing. What is missing is that anything makes a run
use it, and that the place it names is the right place.

## Findings
| ID | Sev | Area | Finding |
|---|---|---|---|
| OP-01 | high | `references/continuous-mode.md` `## Durable run state` against what a continuous run actually produces | **One of the three contracted records is used and has been for a month; the other two have never existed; and this run produced none of them while writing the same material outside the repository.** Measured on this tree, excluding this guide's own files whose names collide with the record shapes: **11** ledgers exist across all runs, dated from 2026-08-04 to 2026-08-30, so the mechanism works and has been adopted before. **0** of them belong to this run. **0** decision registers have ever been produced and **0** failure registers, so two thirds of the contracted state has no instance anywhere in the repository's history. The same run wrote **76,182 B across eight files** into `~/claude-evidence/round2-loop/` — a wave log, a decision register carrying seven deferred operator decisions, twenty measured guard-failure instances, an admission brief and three analyses. None is tracked, none is in the graph `finding_guard.py` derives, and `finding_guard.py open` returns **0** references to it. Two tests guard the contract's **prose** and none checks that a run produced a record, so a continuous run can end having written its entire durable state to a directory no reader opens and every gate stays green. That is the failure `…-1408-failure-register.md#OP-01` measured from the outside — twelve guard failures surviving only because a human hand-wrote notes into a scratch directory — recurring inside the very session that carded it, and by the end of that session the count of hand-written instances was twenty. Outcome: a continuous run's terminal step refuses to report completion while its named records are absent, naming each missing one, and the decision and failure registers get their first instance. |
| OP-02 | medium | the directory the durable records are named into | **The records are named into `docs/impl-guides/`, which holds immutable lifecycle artifacts, so live run state and committed evidence share one namespace and neither reads as what it is.** Measured: `docs/` has **5** subdirectories — `audits`, `impl-guides`, `learnings`, `proposals`, `specs` — and **0** is named for a running cycle's own state. A ledger, a decision register and a failure register are none of those five things: they are live, appended during a run, and superseded by the next run, while everything in `docs/impl-guides/` is immutable once committed and everything in `docs/audits/` owns finding identity. Mixing them puts a file that is meant to grow beside files the immutability guard forbids rewriting. Outcome: the durable records move to their own directory, the contract names it, and the distinction between live run state and committed lifecycle evidence is visible from the path alone. |

## Expected effects

`OP-01`'s reading is exact and structural — a file count by glob, no substring or proxy — so it
declares none. Its control is `docs/audits/`, which certainly holds artifacts: a reading that found
zero everywhere would be mis-rooted rather than informative.

`OP-02`'s reading is exact over directory names, and its control is the five directories that do
exist, for the same reason.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-01` | how many durable continuous-mode records of each contracted shape exist, and how many this run produced | `python3 -c "import pathlib;g=pathlib.Path('docs/impl-guides');art=lambda n:('-impl-guide-' in n or '-impl-report-' in n or '-verify-report-' in n);rec=lambda pat:[x.name for x in g.glob(pat) if not art(x.name)];led=rec('*-ledger-*.md');dec=rec('*-decision-register-*.md');fail=rec('*-failure-register-*.md');today=[n for n in led if '20260904' in n.split('-ledger-')[1]];print({'ledgers_all_runs':len(led),'ledgers_this_run':len(today),'decision_registers_ever':len(dec),'failure_registers_ever':len(fail),'control_lifecycle_artifacts_excluded':len([x for x in g.glob('*-failure-register-*.md')])>len(fail)})"` — run from the repository root. proxy: the filename shape stands for "a durable record of that kind"; negative control: this guide's own `-impl-guide-` and `-impl-report-` files match the `failure-register` glob by name and must be excluded — `control_lifecycle_artifacts_excluded` is `True` only when the raw glob finds more than the filtered one, proving the filter is doing work | `{'ledgers_all_runs': 11, 'ledgers_this_run': 0, 'decision_registers_ever': 0, 'failure_registers_ever': 0, 'control_lifecycle_artifacts_excluded': True}` |
| `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02` | whether any `docs/` subdirectory is named for a running cycle's own state | `python3 -c "import pathlib,re;ds=sorted(p.name for p in pathlib.Path('docs').iterdir() if p.is_dir());loop=[d for d in ds if re.search(r'loop|cycle|run-state|incident',d,re.I)];print({'docs_subdirectories':len(ds),'named_for_live_loop_state':len(loop),'control_subdirectories_exist':len(ds)>0})"` — run from the repository root | `{'docs_subdirectories': 5, 'named_for_live_loop_state': 0, 'control_subdirectories_exist': True}` |

## Handoff
- Source: `operator instruction, 2026-09-04 19:25`
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `0ff5b5db48b754a31b93b61346ead3f5a61e30be`, the base seven concurrent verifications are pinned to. Both readings re-run verbatim at that commit return their recorded values with both controls passing. **What must not be built:** not a second lifecycle state store, not a registry, not an event log. `references/review-lifecycle.md` forbids those without a measured failure the existing check cannot expose, and this is not one — the records are already contracted, already file-based, and already minute-stamped; only their directory and their enforcement are at issue. **What must not be lost:** `R14/P2`'s reason for existing, which is resumability across a context reset, and the minute-stamp convention that keeps a same-day rerun from rewriting a committed file. **The material this finding is about already exists and should be migrated rather than re-derived:** the eight files in `~/claude-evidence/round2-loop/` are this run's real ledger, decision register and failure register, written in the wrong place, and the decision register in particular carries seven deferred operator decisions that are open work today.
- Next: `/impl-guide docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md high`
