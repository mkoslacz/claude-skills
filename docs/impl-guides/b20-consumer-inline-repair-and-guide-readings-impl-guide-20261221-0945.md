# Implementation guide — B-20 consumer-layout inline repair and one guide-time reading reader

**Toolkit version:** 16.13.2
**Source:** `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md`
**Generated:** 2026-12-21 09:45:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-goal.md`
**First guide:** `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261221-0945.md`
**Acceptance sweep:** none

## Triage notes

Both findings are medium and unplanned (`finding_guard.py open` at intake lists them as `unplanned`, `no guide`). The `medium` filter selects both refs in the Handoff. `9162f53fa01aedfede534fee05e985d145229811` adds only this source report to `2fe3ac800d836bdb54e8cd4a19143ebab2e7fc71`. The planner re-ran both source `Read how` cells verbatim at `9162f53f` from the toolkit root: each exited 0 and printed its recorded `Value at emission`. No row warrants a rejection, a decision, a `landed` claim or a change of scope. No other open finding names either subject. `docs/plumbrule/repo-conventions.md` does not exist.

| Finding | Disposition | Why standard |
|---|---|---|
| OP-01 | IMPL-1 generalizes Python test discovery and import reach in `tools/gate_depth.py` and runs reached test files outside `tests/` from `tools/lifecycle_gate_dispatch.py`. | The plan fixes the identifier form, the reach shapes, the execution shapes and the unchanged refusal. The writer implements them and pins each shape with tests. |
| OP-02 | IMPL-2 moves the guide-time reading reader to one owner, widens it to the two new shapes and has `references/finding_guard.py check` refuse a new guide whose reading block yields nothing. | The owner module, the accepted shapes and the prospective scope are fixed here. `_proxy_reading_errors` is the existing lazy-import and scoping precedent. |

### Prior cycles and scope

- OP-01 (test discovery hard-wired to `tests/`). The source's E-02 calls it a first sighting. `docs/audits/pragmatic-review-report-v148.md#CR-01` concerned the import reach inside this toolkit's own `tests/` layout (operator decision D11-B) and B-19's `OP-01` changed the inline line bound; neither carded this subject. **Not attempted**: zero attempted cycles.
- OP-02 (guide emission and the final close disagree on reading shapes). Cycle 1: `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-01` was carded as `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017.md#IMPL-1` and recorded `verified` in `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017-verify-report-20261015-1028.md` (integrated `90d322c0`). It converged, so it counts zero. Cycle 2: `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-1454-impl-guide-20261021-1535-verify-report-20261021-1924.md#IV-01` closed as `landed` (`21706400`) in `docs/audits/operator-decisions-20261021-2314-reading-lead-landed.md`. No card planned it, so it was **not attempted** and counts zero. This finding is the wider subject's fresh growth and is counted by the next cycle, not retroactively.
- Both subjects have zero unconverged attempts. Every earlier cycle changed `tools/` and `tests/`, so neither has a paperwork run. No ratification or operator gate is pending. The parked-branch read of this run lists no unmerged branch carrying either subject.

### Shared controls

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b20` on `claude/b20-consumer-inline-repair-and-guide-readings-20261221`. Guardian is off for this toolkit target. Do not merge to `main`, run `./install.sh`, edit `version.txt` or `CHANGELOG.md`, tag, push or release. Prepend `$HOME/.claude/skills-runtime/bin:/opt/homebrew/bin:/Library/Developer/CommandLineTools/usr/bin` to `PATH` and unset `VIRTUAL_ENV` and `PYTHONPATH` before every toolkit command and gate. The coordinator launches writers only through `tools/wave_driver.py prepare` and the Workflow tool. The verifier and outcome owner launch through `wave_driver.py launch-verify` and `launch-outcome`.

No consumer repository is read or written: every consumer-layout case uses a temporary repository built inside the test. No code or test names a consumer repository, and nothing adds a bypass flag or a second reading regex. `impl-guide/SKILL.md` lies on the `delivery` family's mandatory path, so the integration writer owns any context-budget re-record through `tools/context_budget_rerecord.py apply --advance-provenance`. The 4,420,000 B orchestration cap (4,383,254 B at the base) and the 48,000 B skill target are rules the final integration checks once on the joined tree, with `python3 tools/skill_payload_budget.py`. Tests compare exact values (`assertEqual` on a whole line or return value) and pin no new English refusal prose across modules.

`docs/plumbrule/critical-paths.md` records no running application. The test baseline below is historical: the integration records a fresh command, count, commit, exit status and `Failing records:` set and never reuses that verdict.

## Cards

### IMPL-1: Discover and run Python tests outside `tests/` for the targeted gate

**Source:** `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — Consumer test layout
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,582 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `f454556e7dc2162eb73dacca3bb20ca4189ecfce`, exit 0, empty `Failing records:` (recorded in `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303-impl-report-20261220-1653.md`). `git diff --stat f454556e 9162f53f -- tests tools references` lists no file. Historical measurement, module timings unmeasured.

#### Context

The path is entry → call site → write → read. `lifecycle_gate_dispatch.py --commit-index --inline-repair` derives the staged plan and calls `targeted_gate(root, plan, inline=True)`. That function asks `gate_depth.test_reach(root, (path,))["default"]` for each staged `.py` path. `test_reach` collects test identifiers only from `(root / "tests").glob("test_*.py")` and import edges only from `(root / "tests").glob("*.py")`. A staged `scripts/test_audit_triage.py` therefore reaches nothing and the dispatcher refuses with `TARGETED_GATE_SELECTS_NOTHING` before running any test. `_targeted_gate_status` can only run `tests.<stem>` modules through `tools/concurrent_test_run.py --module`. The every-module list in `targeted_gate` repeats the same `tests/test_*.py` glob, which is a second site of this class.

The other consumers of `test_reach` are `writer_test_scope` (pinned messages; converts an identifier back to a path with `module.replace(".", "/") + ".py"`), the toolkit-only wave reach in `close_round_plan` and `tools/plan_facts.py`. They stay read-only for this card. This repository keeps its tests in top-level `tests/`, so its own selections must not move.

#### Reading at guide time

The command exercises `test_reach` in `tools/gate_depth.py` and `targeted_gate` in `tools/lifecycle_gate_dispatch.py` inside a temporary consumer repository.

`docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md#OP-01` — Read how: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import gate_depth as G,lifecycle_gate_dispatch as D;d=P.Path(tempfile.mkdtemp()).resolve();[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'scripts').mkdir();(d/'scripts/widget.py').write_text('def val():\n    return 1\n');(d/'scripts/test_widget.py').write_text('import unittest,widget\nclass T(unittest.TestCase):\n    def test_v(self): self.assertEqual(widget.val(),1)\nif __name__==\"__main__\": unittest.main()\n');(d/'scripts/orphan.py').write_text('X=1\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);rt=bool(G.test_reach(d,('scripts/test_widget.py',))['default']);rc=bool(G.test_reach(d,('scripts/widget.py',))['default']);ro=bool(G.test_reach(d,('scripts/orphan.py',))['default']);ns={'D':D,'d':d,'S':S,'nl':chr(10)};exec('def run_gate(p,txt):\n (d/p).write_text(txt)\n S.run([\"git\",\"add\",p],cwd=d,check=True)\n try:\n  r=D.targeted_gate(d,D.derive_staged_gate_plan(d),inline=True)\n except D.DispatchRefused as e:\n  r=str(e).split(\":\")[0]\n S.run([\"git\",\"reset\",\"-q\",\"--hard\",\"HEAD\"],cwd=d,check=True)\n return r\nbase=(d/\"scripts/test_widget.py\").read_text()\nok=run_gate(\"scripts/test_widget.py\",base+\"# ok\"+nl)==0\nrf=run_gate(\"scripts/test_widget.py\",base.replace(\"1)\",\"2)\"))\nfail=isinstance(rf,int) and rf!=0\norph=run_gate(\"scripts/orphan.py\",\"X=2\"+nl)==\"TARGETED_GATE_SELECTS_NOTHING\"\n',ns);print(rt,rc,ro,ns['ok'],ns['fail'],ns['orph'])"` — from the toolkit root

Value at emission: `False False False False False True` at `2fe3ac80` (source), re-measured `False False False False False True` at `9162f53f`; target: `True True False True True True`

#### What to do

1. In `tools/gate_depth.py` give `test_reach` one discovery of Python test files, exposed as one function the dispatcher also uses. It finds every `test_*.py` and `*_test.py` file under `root`. It does not descend into a directory whose name starts with or contains `.`, into `__pycache__`, `node_modules`, `site-packages`, `build` or `dist`, or into a directory holding `pyvenv.cfg`. A top-level `tests/test_*.py` file keeps its `tests.<stem>` identifier. Every other discovered file is identified by its dotted root-relative module path (`scripts/test_widget.py` → `scripts.test_widget`, `tests/unit/test_x.py` → `tests.unit.test_x`). That form round-trips through `writer_test_scope`'s existing conversion, so `tools/wave_driver.py` needs no change.
2. Keep today's import edges from every top-level `tests/*.py` file and add edges from each other discovered test file. Resolve each imported name both root-relative (today's rule) and relative to the test file's own directory, so `import widget` in `scripts/test_widget.py` reaches `scripts.widget`. File-loader path strings stay root-relative as today, and requested messages are also searched in the newly discovered files. A staged test file reaches its own identifier. Keep the `tests/` prose sweep, the `new` lane computation and `discover_python_modules`/`modules_for_depth` (the runner's universe) unchanged.
3. In `tools/lifecycle_gate_dispatch.py` split the selected identifiers by runner membership. Identifiers in the concurrent runner's universe (top-level `tests/test_*.py`) still run in one `concurrent_test_run.py --module …` invocation. That invocation starts only when at least one such module is selected, because an empty `--module` list would select every module. Each other identifier runs as its own file: `_PYTHON` interpreter, `cwd=root`, `PYTHONDONTWRITEBYTECODE=1`, the gate-selector variables removed as today, and `PYTHONPATH` prefixed with the file's parent directory and `root`. A file defining a `unittest.TestCase` subclass runs through `-m unittest <identifier>`. A module without an `if __name__ == "__main__":` block therefore still executes its tests, and unittest's "no tests ran" status fails. A file with only a `__main__` block runs as a script. A file with neither returns non-zero and writes one stderr line naming it. Return the first non-zero status as today. The every-module list used when `runs_every_test_module` holds takes the same discovery.
4. Keep the inline refusal and its exact text. A staged `.py` path that reaches no discovered test file still raises `TARGETED_GATE_SELECTS_NOTHING: <path> reaches no test module; take the full route`.
5. Add focused cases to `tests/test_gate_depth.py` and `tests/test_lifecycle_gate_dispatch.py` that build temporary consumer repositories without a `tests/` package. Cover the shapes and edge cases below. Also show that this repository's `tests.*` modules are still routed through the runner, by checking the argv handed to the process runner.

Reuse: `_loads_by_path`, `_path_strings` and the importer-closure loop in `tools/gate_depth.py`; `_to_stderr`, `_held_run`, `_GATE_SELECTORS`, `_PYTHON` and `host_gate_lock.call` in `tools/lifecycle_gate_dispatch.py`; `DISCOVER_PATTERN` and `discover_modules` in `tools/concurrent_test_run.py` as the runner universe. `search` for an existing walker that skips hidden and virtualenv directories found none in `tools/`.

#### Scope

- Files: `tools/gate_depth.py`, `tools/lifecycle_gate_dispatch.py`, `tests/test_gate_depth.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import gate_depth as G,lifecycle_gate_dispatch as D;d=P.Path(tempfile.mkdtemp()).resolve();[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'scripts').mkdir();(d/'scripts/widget.py').write_text('def val():\n    return 1\n');(d/'scripts/test_widget.py').write_text('import unittest,widget\nclass T(unittest.TestCase):\n    def test_v(self): self.assertEqual(widget.val(),1)\nif __name__==\"__main__\": unittest.main()\n');(d/'scripts/orphan.py').write_text('X=1\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);rt=bool(G.test_reach(d,('scripts/test_widget.py',))['default']);rc=bool(G.test_reach(d,('scripts/widget.py',))['default']);ro=bool(G.test_reach(d,('scripts/orphan.py',))['default']);ns={'D':D,'d':d,'S':S,'nl':chr(10)};exec('def run_gate(p,txt):\n (d/p).write_text(txt)\n S.run([\"git\",\"add\",p],cwd=d,check=True)\n try:\n  r=D.targeted_gate(d,D.derive_staged_gate_plan(d),inline=True)\n except D.DispatchRefused as e:\n  r=str(e).split(\":\")[0]\n S.run([\"git\",\"reset\",\"-q\",\"--hard\",\"HEAD\"],cwd=d,check=True)\n return r\nbase=(d/\"scripts/test_widget.py\").read_text()\nok=run_gate(\"scripts/test_widget.py\",base+\"# ok\"+nl)==0\nrf=run_gate(\"scripts/test_widget.py\",base.replace(\"1)\",\"2)\"))\nfail=isinstance(rf,int) and rf!=0\norph=run_gate(\"scripts/orphan.py\",\"X=2\"+nl)==\"TARGETED_GATE_SELECTS_NOTHING\"\n',ns);print(rt,rc,ro,ns['ok'],ns['fail'],ns['orph'])"`
- [ ] judgment: The source command prints `True True False True True True`: the staged test file reaches itself, the sibling import reaches `scripts/widget.py`, the orphan reaches nothing, the passing run returns 0, the broken assertion returns a non-zero integer and the orphan still refuses with `TARGETED_GATE_SELECTS_NOTHING`.
- [ ] judgment: Supported shapes, each pinned by a positive and a negative test. Discovery: `test_*.py` and `*_test.py` anywhere outside the skipped directories. Identifiers: `tests.<stem>` for top-level `tests/test_*.py`, otherwise the dotted root-relative module path. Reach: `import X`, `import X.Y`, `from X import Y` and `from X.Y import Z`, resolved root-relative and relative to the test file's directory, plus root-relative repository path strings under a file loader. Execution: a module defining a `unittest.TestCase` subclass, with or without a `__main__` block, and a script with a `__main__` block only.
- [ ] judgment: Out-of-scope shapes: `from . import x` without a module name, `importlib.import_module` strings, `sys.path` edits to other directories, same-directory bare-filename loader paths, non-Python test runners, and files under a skipped directory, including any directory name containing a dot. A module with neither a `TestCase` subclass nor a `__main__` block (for example pytest-only functions) fails closed with a non-zero status, never 0.
- [ ] judgment: On this repository's own tree `test_reach` returns exactly what the base implementation (`git show 9162f53f:tools/gate_depth.py`, loaded from a file) returns for `tools/gate_depth.py`, `references/finding_guard.py`, `tests/test_gate_depth.py` and `README.md`, in both halves. Its `tests.*` modules still run only through `concurrent_test_run.py --module`.
- [ ] judgment: In one pass, run `tests.test_gate_depth`, `tests.test_lifecycle_gate_dispatch`, `tests.test_reach_census`, `tests.test_plan_facts`, `tests.test_wave_close_reach_chain_e2e`, `tests.test_wave_close_reach_chain_e2e_2`, `tests.test_foreign_repo_gate`, `tests.test_host_gate_lock` and `tests.test_lightweight_contract`. The published local block in `CLAUDE.md` runs once at final integration, with `tools/*` coverage at or above 83%.

#### Edge cases

- `scripts/orphan.py`, imported by no discovered test file, raises the unchanged `TARGETED_GATE_SELECTS_NOTHING` text, so no bypass appears.
- A `test_x.py` inside `.venv/`, a `pyvenv.cfg` directory, `node_modules/`, `__pycache__/`, `build/`, `dist/` or `pkg.egg-info/` is never discovered. A product file imported only by that test stays refused.
- A `TestCase` module without a `__main__` block whose assertion fails returns non-zero. A `TestCase` class with no test methods returns non-zero.
- A staged set reaching only non-runner test files never starts `concurrent_test_run.py`. `tests/unit/test_x.py` runs directly, not through the runner.
- `import widget` in `scripts/test_widget.py` reaches `scripts/widget.py` and not `other/widget.py`.

#### Test scenarios

- **Unit:** In a temporary repository, `test_reach(root, ("scripts/test_widget.py",))["default"]` equals `["scripts.test_widget"]`. `("scripts/widget.py",)` yields the same list, `("scripts/orphan.py",)` yields `[]`, and a copy of `scripts/test_widget.py` placed under `.venv/` changes none of the three.
- **Integration:** `targeted_gate(root, derive_staged_gate_plan(root), inline=True)` returns 0 for the passing staged test and a non-zero integer when its assertion is broken. It refuses `scripts/orphan.py` with `TARGETED_GATE_SELECTS_NOTHING`. On this repository a staged `tools/gate_depth.py` still yields one runner argv carrying only `tests.*` `--module` values.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: One guide-time reading reader for guide commit and the final close

**Source:** `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — Guide reading owner
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_runtime_execution_contract.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,582 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `f454556e7dc2162eb73dacca3bb20ca4189ecfce`, exit 0, empty `Failing records:` (recorded in `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303-impl-report-20261220-1653.md`). `git diff --stat f454556e 9162f53f -- tests tools references` lists no file. Historical measurement, module timings unmeasured.

#### Context

The path runs from guide commit to the final close. A guide is committed through the staged gate, whose lossless check is `references/finding_guard.py check --root . --base HEAD`. Hours later `close-round --final` calls `final_readings`, which calls `tools/wave_driver.py::guide_readings`. It refuses a selected card without a reading. Only this toolkit's own staged-artifact test (`unrecognised_reading_cards` in `tests/test_runtime_execution_contract.py`) checks parseability at commit, so a consumer's guide passes `check` and fails at the close. `READING_LEAD` does not match `**Read how** (the source's cell, verbatim):`. `guide_readings` never reads a fenced block on the following lines, and an empty-tail lead yields an empty `manual — ` reading.

Committed guides predate this rule, and older ones carry readings today's reader cannot parse. The new rule therefore reads only guides that are not committed history.

#### Reading at guide time

The command exercises `guide_readings` in `tools/wave_driver.py` and `check` in `references/finding_guard.py` inside a temporary consumer repository.

`docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md#OP-02` — Read how: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import wave_driver as W;b,f=chr(124),chr(96)*3;src=f'# Operator findings\n\n## Findings\n\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} OP-01 {b} medium {b} a {b} gap {b}\n\n## Handoff\n- Source: op\n- Scope: OP-01\n- State: reviewed\n- Evidence: seed\n- Next: plan\n';mk=lambda body:f'# Implementation guide\n\n**Source:** docs/audits/src.md\n\n## Cards\n\n### IMPL-1: a\n\n**Source:** docs/audits/src.md#OP-01\n**Wave:** 1\n\n#### Reading at guide time\n{body}\n\n#### Definition of Done\n- [ ] judgment: ok\n\n## Handoff\n- Source: docs/audits/src.md\n- Scope: docs/audits/src.md#OP-01\n- State: planned\n- Evidence: seed\n- Next: /start-impl docs/impl-guides/g.md\n';good=mk(f'**Read how** (the source cell, verbatim):\n{f}bash\necho ok\n{f}');bad=mk('prose without any reading lead');d=P.Path(tempfile.mkdtemp()).resolve();[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'docs/audits').mkdir(parents=True);(d/'docs/impl-guides').mkdir(parents=True);(d/'docs/audits/src.md').write_text(src);S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);g=d/'docs/impl-guides/g.md';g.write_text(good);S.run(['git','add',str(g)],cwd=d,check=True);rc_good=S.run([sys.executable,'references/finding_guard.py','check','--root',str(d),'--base','HEAD'],capture_output=True).returncode;g.write_text(bad);S.run(['git','add',str(g)],cwd=d,check=True);rc_bad=S.run([sys.executable,'references/finding_guard.py','check','--root',str(d),'--base','HEAD'],capture_output=True).returncode;print(W.guide_readings(good),W.guide_readings(bad),rc_good==0,rc_bad!=0)"` — from the toolkit root

Value at emission: `[] [] True False` at `2fe3ac80` (source), re-measured `[] [] True False` at `9162f53f`; target: `[('IMPL-1', 'echo ok')] [] True True`

#### What to do

1. Move the guide-time reading reader into `tools/report_preflight.py` beside `dod_readings`, which it already composes and which `references/finding_guard.py` already imports lazily. The block pattern, the lead pattern and the per-card loop of today's `guide_readings` move there, along with one function returning, in card order, each card whose `#### Reading at guide time` block yields no reading (today's `unrecognised_reading_cards` contract). Keep today's card split. `tools/wave_driver.py` keeps `guide_readings` importable as a delegation to that owner for `final_readings`, the non-final close and the source reading, and defines no reading pattern of its own. `cut_reading_cards` and `unrecognised_reading_cards` in `tests/test_runtime_execution_contract.py` read through the owner.
2. Widen the one lead pattern to accept `**Read how**`, optionally followed by ` (<qualifier>)`, before the colon, with or without a list marker, beside every existing lead. When a lead's tail is empty, read a fenced block (three or more backticks or tildes, optional info string such as `bash` or `sh`) that opens on the next line or after blank lines only. Its exact content is the command: lines keep their newlines and the final newline is dropped. An empty tail with no such fence, or with an unclosed fence, yields no reading instead of today's empty manual reading. A non-empty tail is read exactly as today, and a fence after it is ignored.
3. In `references/finding_guard.py` add a prospective rule beside `_proxy_reading_errors`, scoped the way that rule is scoped. Read each path changed against `--base` that the guard reads as carrying `### IMPL-nn:` cards and that `_active_at_head` reports as not committed history. Import the owner lazily through the same toolkit-root `sys.path` route. Refuse every card whose block yields no reading and whose Definition of Done carries no `reading:` command. Each error names the path and the card, lists the accepted shapes and gives the exact absent sentence `source carries no expected-effect row`. Committed guides are never read by this rule.
4. In `impl-guide/SKILL.md` `#### Reading at guide time` add one sentence naming the accepted shapes and stating that `finding_guard.py check` refuses a new guide whose block yields none. The file must stay at or below 48,000 B.
5. Add the shape cases below to `tests/test_wave_driver.py`, and to `tests/test_finding_guard.py` the temporary-consumer-repository refusal, admission and historical-guide cases. Update the accepted-lead list in the staged-guide defect message of `tests/test_runtime_execution_contract.py`.

Reuse: `report_preflight.dod_readings`, `round_evidence.card_sections`, `MarkdownIt("commonmark")` (already imported by `tools/report_preflight.py`) for CommonMark fence grammar, and `_proxy_reading_errors`'s lazy import with `_active_at_head` scoping in `references/finding_guard.py`. `search` for a second reading-lead pattern in `tools/` and `references/` found only `tools/wave_driver.py`.

#### Scope

- Files: `tools/report_preflight.py`, `tools/wave_driver.py`, `references/finding_guard.py`, `impl-guide/SKILL.md`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import wave_driver as W;b,f=chr(124),chr(96)*3;src=f'# Operator findings\n\n## Findings\n\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} OP-01 {b} medium {b} a {b} gap {b}\n\n## Handoff\n- Source: op\n- Scope: OP-01\n- State: reviewed\n- Evidence: seed\n- Next: plan\n';mk=lambda body:f'# Implementation guide\n\n**Source:** docs/audits/src.md\n\n## Cards\n\n### IMPL-1: a\n\n**Source:** docs/audits/src.md#OP-01\n**Wave:** 1\n\n#### Reading at guide time\n{body}\n\n#### Definition of Done\n- [ ] judgment: ok\n\n## Handoff\n- Source: docs/audits/src.md\n- Scope: docs/audits/src.md#OP-01\n- State: planned\n- Evidence: seed\n- Next: /start-impl docs/impl-guides/g.md\n';good=mk(f'**Read how** (the source cell, verbatim):\n{f}bash\necho ok\n{f}');bad=mk('prose without any reading lead');d=P.Path(tempfile.mkdtemp()).resolve();[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'docs/audits').mkdir(parents=True);(d/'docs/impl-guides').mkdir(parents=True);(d/'docs/audits/src.md').write_text(src);S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);g=d/'docs/impl-guides/g.md';g.write_text(good);S.run(['git','add',str(g)],cwd=d,check=True);rc_good=S.run([sys.executable,'references/finding_guard.py','check','--root',str(d),'--base','HEAD'],capture_output=True).returncode;g.write_text(bad);S.run(['git','add',str(g)],cwd=d,check=True);rc_bad=S.run([sys.executable,'references/finding_guard.py','check','--root',str(d),'--base','HEAD'],capture_output=True).returncode;print(W.guide_readings(good),W.guide_readings(bad),rc_good==0,rc_bad!=0)"`
- [ ] judgment: The source command prints `[('IMPL-1', 'echo ok')] [] True True`: the fenced guide is read and admitted, and the prose-only guide yields no reading and is refused at commit.
- [ ] judgment: One owner holds the block pattern, the lead pattern and the parse loop. `tools/wave_driver.py` and `tests/test_runtime_execution_contract.py` compile no reading pattern of their own, and the close and the commit check both call the owner.
- [ ] judgment: Supported shapes, each pinned by a positive and a negative test: `` `ref` — Read how: `` and `` `ref` — From the … root …: `` (or `` root run `cmd` ``) leads; `Read how:` and `Read how (verbatim):` with an optional list marker and optional bold around label and colon; `**Read how**` with an optional ` (<qualifier>)` before the colon; tails that are an inline backtick run of any length, manual text, or empty with a closed backtick or tilde fence (optional info string) on the next line or after blank lines only; the exact line `source carries no expected-effect row`; a Definition of Done `reading:` bullet.
- [ ] judgment: Out-of-scope shapes yield no reading: other labels (`Lead:`, `Source:`, `Corrected:`), an empty tail followed by prose, an unclosed fence, an indented code block, and a fence whose content holds a line starting with `### ` or `#### ` (the block ends there). A fence after a non-empty tail is ignored. Multi-line fence content is returned with its inner newlines and runs through `run_guide_reading`.
- [ ] judgment: `python3 references/finding_guard.py check --root . --base HEAD` still exits 0 on this repository, and the new rule reads no committed guide. A staged consumer guide card with no `#### Reading at guide time` section, or with an unreadable block but a DoD `reading:` command, is admitted. `references/finding_guard.py` coverage stays at or above 91%.
- [ ] judgment: `impl-guide/SKILL.md` names the accepted shapes and the commit-time refusal in its reading template and stays at or below 48,000 B. In one pass, run `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_wave_driver_routes`, `tests.test_finding_guard`, `tests.test_finding_guard_2`, `tests.test_runtime_execution_contract`, `tests.test_report_preflight`, `tests.test_codex_wave`, `tests.test_dod_reading_chain_e2e`, `tests.test_foreign_repo_gate`, `tests.test_refusal_route_census`, `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract` and `tests.test_gate_reader_scope_contract`. The published local block in `CLAUDE.md` runs once at final integration.

#### Edge cases

- `**Read how** (the source's cell, verbatim):` followed by a ` ```bash ` fence holding `echo ok` yields exactly `('IMPL-n', 'echo ok')`, and a `~~~sh` fence yields the same.
- An inline backticked command after `**Read how** (verbatim):` is read as today, and a fence on the following lines adds no second reading.
- An empty-tail `**Read how:**` followed by a prose line yields no reading (not `manual — `), and a staged guide carrying it is refused by `check`.
- A guide card carrying no `#### Reading at guide time` section is not refused by the new rule.
- A committed guide with an unreadable card is never refused by the rule, whatever `--base` is.
- Fixture guides elsewhere in `tests/` that pass through `check` stay green. One that relied on an unreadable block being admitted becomes a `## Deviations from plan` entry for the integration writer, never a weakened rule.

#### Test scenarios

- **Unit:** For each supported shape `guide_readings` returns the exact `(card, command)` tuple, and for each out-of-scope shape it returns `[]` for that card. A three-line fenced command comes back as one string with two inner newlines.
- **Integration:** In a temporary consumer repository a staged fenced guide passes `finding_guard.py check --base HEAD` with exit 0. A staged prose-only guide fails with an error naming its path and `IMPL-1`. `final_readings` on a clone holding the fenced guide runs the command and records `ok`.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Layout-independent Python test discovery shared by import reach and targeted execution | IMPL-1 | `tools/gate_depth.py` | IMPL-1 (`tools/lifecycle_gate_dispatch.py`) |
| One guide-time reading reader shared by the commit check and the final close | IMPL-2 | `tools/report_preflight.py` | IMPL-2 (`tools/wave_driver.py`, `references/finding_guard.py`, `tests/test_runtime_execution_contract.py`) |

Each pattern's creator and users sit in the same card, so no ordering follows from them.

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. The one wave belongs to this guide's initial `/start-impl` attempt, and its fresh verification completes one delivery round. A dirty exact repair starts the next round. Each agent owns its listed files and carries one tier. The two cards own disjoint paths. Neither records a measurement over the other's bytes, extends an artifact the other creates, moves a value recorded for the other's files, or depends on a removal. Neither card's Definition of Done can be made false by the other's change. The orchestration cap and skill target are rules read once on the joined tree. The `delivery` context figures moved by `impl-guide/SKILL.md` belong to the integration writer.

### Guide execution wave 1 (parallel)

- **Agent 1 — Workstream A: Consumer test layout** — IMPL-1 — files: `tools/gate_depth.py`, `tools/lifecycle_gate_dispatch.py`, `tests/test_gate_depth.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: Guide reading owner** — IMPL-2 — files: `tools/report_preflight.py`, `tools/wave_driver.py`, `references/finding_guard.py`, `impl-guide/SKILL.md`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b20` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

`references/gate-depth.md` supplies the lane admission. Project commands need the normal per-invocation opt-in. Final integration checks ownership and both collections and re-runs both source readings. It reconciles the context figures, runs `python3 tools/skill_payload_budget.py` and the full published local block in `CLAUDE.md`, and requires green results with no test-count drop from the recorded 7,582 and no weakened assertion. A subsequent fresh independent verifier owns the verdict, and the closing outcome re-measures both effects.

## Handoff

- Source: `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md`
- Scope: `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md#OP-01`, `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md#OP-02`
- State: `planned`
- Evidence: `uncommitted` at planning base `9162f53fa01aedfede534fee05e985d145229811`
- Next: `/start-impl docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945.md`
