*plumbrule v12.0.1*

# Operator findings — six of seven gate readers still run whole, and no review subject would notice

**Generated:** 2026-09-04 08:00:24 CEST
**Toolkit version:** 12.0.1
**Source:** operator observation on 2026-09-04 that the previous round fixed one gate reader and left its siblings — "jeden poprawiony a drugi jest nadal problemem" — asking for the class rather than the instance
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

`IMPL-15` of `…-1405-staged-gate-runs-whole-modules.md#OP-01` gave `tests/test_report_content_contract.py`
a declared-class split so the staged-role gate runs only what can speak about the staged artifact.
It worked: that reader went from 240 tests / 368.9 s to 211 / 26.3 s across three real dispatcher
runs. It was also applied to exactly one module, and nothing in the toolkit notices that its six
siblings were left alone.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` against the seven reader modules it names | **The staged-role gate narrows exactly one of its seven readers, so adding one artifact still runs 745 tests that cannot say anything about it.** Measured at HEAD by parsing `GATE_COMMANDS` itself rather than a hand-written list: `FINDING_READER` 281 tests, `RUNTIME_READER` 205, `FALSIFIABILITY_READER` 107, `LIGHTWEIGHT_READER` 78, `REVIEW_CYCLE_READER` 40, `GOAL_READER` 34 — **six modules, 745 tests, none carrying any narrowing mechanism** — against `REPORT_READER`'s 263, which does. The cost is not evenly spread and the finding does not pretend otherwise: the same reader measured 292.3 s, 158.8 s, 101.5 s and 111.5 s across four dispatcher runs with no code change between them, so its wall clock is dominated by host contention and **no timing claim is made here**. The structural fact is what the finding rests on: 745 tests whose subject is the reader's own honesty run to certify one file's format, and the split that fixed the seventh is not applied to any of them. Outcome: every reader named in `GATE_COMMANDS` carries the same declared-class split — per-artifact checks on the staged path, corpus and reader-control checks in the whole-tree gate, corpus rules narrowed to the staged artifact where they apply — and an undeclared test runs in both gates, never neither. |
| OP-02 | high | `tests-review/SKILL.md` and `references/tests-review-areas.md` | **The tests-review skill measures five subjects and none of them is the gate, so a reader that runs whole against a staged artifact is invisible to the one review whose job is the suite's cost.** Measured: the areas file declares **5** subjects — pyramid shape, flakiness, per-test economics, host reproducibility, lane assignment — and `gate-scope` or narrowing-to-staged appears **0** times. The word `gate` occurs seven times in the skill, all of them either the admission gate or a passing mention of gate depths; subject 5 measures which lane a test runs in (`fast`/`wave`/`full`), never whether a gate reader can narrow to the artifact it certifies. This is why `OP-01` was possible: one module was fixed by hand, six were left, and no review would have reported the difference. Outcome: tests-review gains a gate subject whose reading is **derived from `GATE_COMMANDS`**, not from a list — so a reader added later without a split is reported the first time the skill runs, and fixing one module cannot close the subject while its siblings stay whole. |

## Expected effects

Both readings are proxies and say so, per `references/review-lifecycle.md`'s expected-effect rule,
which this round's own `IMPL-2` landed. Each carries a negative control that was executed at
emission. Both commands are pipe-free by construction: a `|` in a Markdown table must be escaped as
`\|`, which Python then reads as a literal pipe rather than alternation.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01` | how many of the dispatcher's own reader modules carry no narrowing mechanism, and how many tests they run whole | `python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"` — run from the repository root. proxy: the substring `gate_scope` in a module's source stands for "carries a narrowing mechanism"; negative control: `tests.test_report_content_contract`, which does carry one and must not be counted unscoped → `control_report_reader_excluded: True` | `{'unscoped_gate_readers': 6, 'tests_they_run_whole': 745, 'control_report_reader_excluded': True}` |
| `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-02` | whether tests-review declares a subject that measures gate scoping | `python3 -c "import re,pathlib;t=pathlib.Path('references/tests-review-areas.md').read_text();subj=len(re.findall(r'(?m)^### \d+\.',t));scope=len(re.findall(r'gate[- ]scope',t,re.I))+len(re.findall(r'narrow[^.]{0,40}staged',t,re.I));print({'subjects':subj,'gate_scope_subjects':scope,'control_admission_gate_not_counted':scope==0 and 'admission gate' in t.lower()})"` — run from the repository root. proxy: `gate-scope` and `narrow…staged` substrings stand for "a declared subject about gate scoping"; negative control: the file's existing `## The admission gate` heading, which is about finding admission and must not be counted → `control_admission_gate_not_counted: True` | `{'subjects': 5, 'gate_scope_subjects': 0, 'control_admission_gate_not_counted': True}` |

## Handoff
- Source: `operator observation, 2026-09-04`; the measured class table in this report's own `OP-01` reading
- Scope: `OP-01`, `OP-02`
- State: `reviewed`
- Evidence: `c3667171f6724bea1cc8404543077eff85aba766`. Both readings re-run at that commit return the recorded values, and both negative controls pass. **What must not be lost:** `IMPL-15`'s prize — the staged gate's cost stays proportional to the staged artifact. Re-running a reader's corpus sweeps whole on the staged path is the regression that split correctly removed; narrowing them to the staged artifact is what `OP-01` of `…-0559-guards-that-look-alive.md` established and what these six readers should copy. **What must not be claimed:** any wall-clock improvement. The same unchanged module measured 292.3, 158.8, 101.5 and 111.5 seconds across four dispatcher runs on this host, so timing here is contention, not cost; `OP-01` rests on the test count and the missing mechanism, both of which are deterministic. **Why `OP-02` is not a duplicate of `OP-01`:** fixing six modules by hand closes `OP-01` and leaves the toolkit exactly as blind to the seventh reader someone adds next month. `OP-02`'s reading must be derived from `GATE_COMMANDS` so that case is reported without anyone remembering to look.
- Next: `/impl-guide docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md medium`
