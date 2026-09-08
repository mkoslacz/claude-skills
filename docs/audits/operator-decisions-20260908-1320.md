*plumbrule v14.0.0*

# Operator decisions — 2026-09-08, round 21

**Generated:** 2026-09-08 13:20:00
**Toolkit version:** 14.0.0
**Source:** the operator's answer `D2-B` of 2026-09-08 in conversation, recorded in
`docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

This row could not be written before round 21. Every closure word refused it — the refusal is
recorded as `docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01` and repaired
by that guide's `IMPL-8`. This is the first row the repaired vocabulary admits.

## Finding decisions

| Finding | Decision | Delivery commit | Read how | Value at decision | Rationale | Revisit when |
|---|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-10` | rejected | n/a | `python3 -c "import subprocess,pathlib,time;fs=[f for f in subprocess.run(['git','ls-files','docs/audits','docs/impl-guides'],capture_output=True,text=True).stdout.split() if f.endswith('.md')];t=time.time();subprocess.run(['python3','references/finding_guard.py','check','--root','.','--base','HEAD'],capture_output=True);print({'parsed_files':len(fs),'bytes':sum(pathlib.Path(f).stat().st_size for f in fs),'wall_seconds':round(time.time()-t,2)})"` | `{'parsed_files': 988, 'bytes': 25691346, 'wall_seconds': 6.46}` measured 2026-09-08 at `41c5893939a899c8cd736acd828709897c34ca25` | The finding asks `finding_guard.py check` to stop decoding and parsing every committed lifecycle artifact on every run, by excluding a path set. Five cards across five committed guides have carded it — `merged-review-v5-impl-guide-20260901-1151/1244/1818/1905` as `IMPL-41` and `operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147` as `IMPL-50` — and no card ever recorded `verified`: the outcomes are `not checked`, `partial`, `blocked` and `failed`. Two independent writers and one independent verifier each measured every candidate exclusion as either pinned open by `tests/test_finding_guard.py::test_discovery_reaches_the_whole_corpus_in_this_repository` or forbidden by `CLAUDE.md` without a measured failure the guard cannot expose. The operator answered `D2-B` on 2026-09-08 conditional on the cost being about six seconds; re-measured at this commit the whole-corpus parse costs under seven seconds of wall clock over 988 artifacts. That does not buy an exception to the rule that every committed lifecycle artifact is parsed, which is the property the whole lifecycle rests on. Discovery stays whole; no test is widened and no ceiling is added. | the wall reading exceeds 30 s, or a failure is measured that whole-corpus discovery cannot expose |

## Handoff
- Source: `docs/cycle-state/review-cycle-delivery-20260904-2130-decisions-20260904-2130.md`, and the operator's answer `D2-B` of 2026-09-08
- Scope: `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-10`
- State: `reviewed`
- Evidence: measured at `41c5893939a899c8cd736acd828709897c34ca25`; the reading above re-run at this commit, and the five prior card outcomes read from their own verification reports
- Next: `docs/impl-guides/`
