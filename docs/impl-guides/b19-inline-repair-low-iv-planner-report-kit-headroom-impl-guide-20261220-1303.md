# Implementation guide — B-19 inline repair, low-only IV planning, signer evidence and orchestration headroom

**Toolkit version:** 16.13.1
**Source:** `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md`
**Generated:** 2026-12-20 13:03:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303-goal.md`
**First guide:** `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261220-1303.md`
**Acceptance sweep:** none

## Triage notes

All four findings are medium and unplanned. The `medium` filter selects the four refs in the Handoff. `b977b872754df12f32af4a7ddd147a075283b372` adds only this source to `66b7066eeb530b8149cc1e8824fe3347ab6688eb`. The planner reran each source command at the new HEAD from the toolkit root. Each exited 0 with its recorded value below. No row warrants rejection, a decision, a claim of prior delivery or a change of scope.

| Finding | Disposition | Why standard |
|---|---|---|
| OP-01 | IMPL-1 changes the test allowance and checks the inline route before replanning. | The operator fixed the bound. The writer must align the guard, procedures and tests. |
| OP-02 | IMPL-2 adds one conditional planning route. | The routing grammar and runtime floors already exist. The writer must exercise both runtimes. |
| OP-03 | IMPL-3 supplies the signer with ordered evidence for every wave. | The evidence and missing-data rules are fixed. The writer chooses a compact deterministic rendering. |
| OP-04 | IMPL-4 reclaims code budget after the other changes. | The writer selects redundant prose while preserving operational contracts. |

### Prior cycles and scope

- OP-01 and OP-02. B-17 changed guardian and progress behavior. Its low IV for test coverage reached verification in `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-verify-report-20261219-1146.md`. Both B-19 subjects were **not attempted** there. The low IV exposed the cost of the old workflow, and no card changed the inline bound or low-only planning route.
- OP-03. The observed multi-wave run exposed missing evidence while drafting a report. **Not attempted** in that run because no signer-kit repair was carded. A corrected draft leaves the producer unchanged.
- OP-04. B-18 delivered simplifications in guardian, wave and resumption code and closed its own findings in `docs/impl-guides/b18-simplification-and-dedup-impl-guide-20261219-1730-verify-report-20261219-1957.md`. The new post-B-19 budget was **not attempted** there. Its own code and tests changed.
- All four have zero unconverged attempts and zero consecutive paperwork cycles in this source lineage. No ratification or operator gate is pending. Other open refs remain global integrity evidence. No predecessor guide or delivery attempt belongs to this package.

### Shared controls

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b19` on `codex/b19-inline-repair-low-iv-planner-report-kit-headroom-20261220`. Guardian is off for this toolkit target (P1). No merge, installation (`./install.sh`), version or changelog edit, release, tag or push. No legacy adoption. Prepend `$HOME/.claude/skills-runtime/bin:/opt/homebrew/bin:/Library/Developer/CommandLineTools/usr/bin` to `PATH` and unset `VIRTUAL_ENV` and `PYTHONPATH` before every toolkit command and gate.

`docs/plumbrule/critical-paths.md` records no running app. The historical count comes from `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-verify-report-20261220-0103.md`. The intervening guardian change renamed a test. Record a fresh command, count, commit, exit status and failing records at integration. Do not reuse the historical verdict.

Use the generated writer Test scope and `tools/writer_checks.py` for owned modules in both layouts and targeted reproductions. Final integration owns any pending checks, the complete local gate and all corpus checks below. Keep all tests, guardrails, coverage floors and payload limits intact. When a specified expectation changes, retain the negative controls. The integration writer owns context budget re-recording if required by `tools/context_budget_rerecord.py apply --advance-provenance`.

## Cards

### IMPL-1: Check inline eligibility before replanning and admit small test edits

**Source:** `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — Inline repair
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_change_brief_contract.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,573 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `94c8d4f992b65d25ab9839adcda284584f97d22c`, exit 0, empty `Failing records:`. Historical measurement, module timings unmeasured.

#### Context

The staged index and later decision checks both use `inline_repair_bound`. Its added-only rule sends even a short assertion edit down the production-file path. The delivery instructions also let a coordinator launch a new planner before checking the existing in-place route.

#### Reading at guide time

The command exercises `inline_repair_bound` in `references/finding_guard.py`.

`docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-01` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from references import finding_guard as F;a=F.inline_repair_bound([('2','1','tools/a.py'),('12','3','tests/test_a.py')],'tools/a.py');b=F.inline_repair_bound([('2','1','tools/a.py'),('12','4','tests/test_a.py')],'tools/a.py');print(a is None,b is not None)"` — from the toolkit root

Value at emission: `False True` at `66b7066e`; target: `True True`

#### What to do

1. In `references/finding_guard.py` classify a matching test path by numeric removals up to `INLINE_REPAIR_LINES`. Keep additions uncapped in the test. Update the stale refusal and docstring. Keep the existing named production limit, binary refusal and path exclusions.
2. Align `references/inline-repair.md`. In `references/goal-loop.md` put the check before invoking `/impl-guide` on open IV/EFF work. Keep exact dirty-card repair first. Check all open target items under the existing subject, eligibility, timing, independence and escalation rules. When all fit, use `--inline-repair` for each eligible finding in place, one attempt per ref. Otherwise select `--variant standard` exclusively for a nonempty all-low IV replan, `--variant default` otherwise, retaining `--variant high` for redesign under judgment routing. Keep the severity floor and implementation profile unchanged. Add a tight pre-replan pointer in `review-cycle/SKILL.md`.
3. Add focused guard cases in `tests/test_finding_guard.py` and update the one-line test-edit expectation and wording contract in `tests/test_finding_guard_2.py`. Cover the decision order with relevant goal or review-cycle contract tests. Avoid tying tests to unrelated wording.

Reuse: `_INLINE_TEST_PATH`, `INLINE_REPAIR_LINES` and `inline_repair_bound` are shared by existing commit and closure routes. The second test shard pins the old text and rejection. Workstream B supplies the route at integration.

#### Scope

- Files: `references/finding_guard.py`, `references/inline-repair.md`, `references/goal-loop.md`, `review-cycle/SKILL.md`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_change_brief_contract.py`
- Pinned text: `it changes more than one file plus one added-only test file`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys;sys.path.insert(0,'.');from references import finding_guard as F;a=F.inline_repair_bound([('2','1','tools/a.py'),('12','3','tests/test_a.py')],'tools/a.py');b=F.inline_repair_bound([('2','1','tools/a.py'),('12','4','tests/test_a.py')],'tools/a.py');print(a is None,b is not None)"`
- [ ] judgment: The source command prints `True True`. The test file admits 0, 1, 2 and 3 removed lines, with additions unbounded. Four removed lines refuse, including a test-only fix. The production file remains optional, named and limited to three added and three removed lines.
- [ ] judgment: The pre-replan route is explicit in both procedures. It preserves one attempt, executable `Read how`, targeted checks, the existing trailer, changed reading, independent re-verification of touched cards and closing outcome. A failed gate, unchanged reading or judgment call escalates. `review-cycle/SKILL.md` stays at most 48,000 bytes.
- [ ] judgment: Pass the scoped tests and the live checks in `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_falsifiable_card_contract` and `tests.test_runtime_execution_contract`. Include `tests.test_goal_loop_contract`, `tests.test_report_content_contract_2` and `tests.test_review_cycle_phase_contract`. Run the published local block at final integration.

#### Edge cases

- Two test files, two production files, an unnamed production file, binary numstat rows, lifecycle paths and dependency manifests remain refused.
- An EFF, mixed severities or a non-low IV cannot select the low-only planner. An already planned finding cannot take inline repair.

#### Test scenarios

- **Unit:** The same `+2/-1` named production edit passes with `+12/-3` in one test and fails with `+12/-4`. A production edit of `+4/-1` or `+2/-4` still fails.
- **Integration:** Workstream A checks the shared guard and procedure. Final integration follows the decision order against B’s routing table. An eligible IV or EFF takes the inline route first, while an out-of-bound low-only IV replan selects standard.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-4

### IMPL-2: Route a low-only IV replan through the existing conditional grammar

**Source:** `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — Planning route
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,573 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `94c8d4f992b65d25ab9839adcda284584f97d22c`, exit 0, empty `Failing records:`. Historical measurement, module timings unmeasured.

#### Context

The planning cell defines the unqualified and redesign routes. The caller must select a condition explicitly. Both the CLI resolver and its refusal help derive variants from the same row.

#### Reading at guide time

`docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-02` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import launch_preconditions as L;c=P.Path('references/runtime-execution.md').read_text(encoding='utf-8');rs=[(r.variant,r.tier,r.profile,r.when) for r in L._task_class_routes(c,'planning')];print(rs)"` — from the toolkit root

Value at emission: `[('default', 'high', 'promoted', None), ('high', 'high', 'promoted', 'architecture/security/lifecycle redesign')]` at `66b7066e`; target: `[('default', 'high', 'promoted', None), ('standard', 'standard', 'promoted', 'low-only IV replan'), ('high', 'high', 'promoted', 'architecture/security/lifecycle redesign')]`

#### What to do

1. In `references/runtime-execution.md` insert `standard/promoted` for `low-only IV replan` between the current default and redesign clauses of the planning row. Use the existing conditional syntax. Preserve `final`, `high/promoted` for both existing arms, the independent judgment floor, and every implementation profile.
2. In `references/judgment-routing.md` keep an executable default command and document selection after the inline check. Use `--variant standard` only for a replan whose nonempty open target set consists entirely of low IVs, `--variant high` for architecture/security/lifecycle redesign and `--variant default` otherwise. Keep the runtime capability checks and the fresh planner requirement.
3. In `tests/test_launch_preconditions.py` and `tests/test_runtime_execution_contract.py` exercise the live row, the resolved pairs and both runtimes’ missing/unknown-variant controls. Keep the single-route control genuinely single by removing both conditional clauses in its fixture.

Reuse: `_CONDITIONAL_CLAUSE`, `_task_class_routes`, `_select_route`, `resolve_cardless_rung` and the existing model catalogue fixture already express all three arms. No parser code, new flag or model override is needed.

#### Scope

- Files: `references/runtime-execution.md`, `references/judgment-routing.md`, `tests/test_launch_preconditions.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import launch_preconditions as L;c=P.Path('references/runtime-execution.md').read_text(encoding='utf-8');rs=[(r.variant,r.tier,r.profile,r.when) for r in L._task_class_routes(c,'planning')];print(rs)"`
- [ ] judgment: The source prints the exact target list above in default, standard, high order. Claude resolves standard to `standard/promoted`, `claude-opus-5-5` at `high`. Codex applies its live final-action floor to `standard/promoted` (currently `high/default`). Default and redesign keep `high/promoted` and their existing `xhigh` resolutions on both runtimes.
- [ ] judgment: The planning instructions exclude initial planning, any EFF and any non-low IV from standard. Missing and unknown selectors still refuse and list the available routes. The documented CLI command remains valid.
- [ ] judgment: Pass the scoped tests and the live checks in `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_falsifiable_card_contract` and `tests.test_runtime_execution_contract`. Run the published local block at final integration.

#### Edge cases

- One low IV plus one low EFF uses default. An empty set cannot establish a low-only replan. A redesign retains its stronger route.
- A stronger applicable floor wins without changing the guide’s Start profile.

#### Test scenarios

- **Unit:** Resolve the three variants through `resolve_cardless_rung` for Claude and Codex. The intermediate arm has the low-only condition. The other arms retain their original conditions and pairs.
- **Integration:** Workstream B checks the documented command through the CLI against the live contract. Final integration follows A’s pre-replan decision at the same time and confirms that mixed targets never receive standard.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-3: Report the durable gate evidence of every collected wave

**Source:** `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-03`
**Severity/Priority:** medium
**Workstream:** C — Signer brief
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,573 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `94c8d4f992b65d25ab9839adcda284584f97d22c`, exit 0, empty `Failing records:`. Historical measurement, module timings unmeasured.

#### Context

`generate` resolves explicit runs separately from collection inputs. A signer receiving both collections and only the last run lacks earlier run evidence. The producer’s handover table, rather than a directory name or a successful collection, records a step’s exit.

#### Reading at guide time

The command generates a two-wave signer brief through `tools/report_kit.py`.

`docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-03` — Read how: `python3 -c "import json,pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tests.test_launch_preconditions import model_catalogue_fixture as MC;from tools import report_kit as K;b,q=chr(124),chr(96);d=P.Path(tempfile.mkdtemp()).resolve();[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'docs/impl-guides').mkdir(parents=True);g=d/'docs/impl-guides/g.md';g.write_text('# G\n\n### IMPL-1: a\n\n**Wave:** 1\n\n### IMPL-2: b\n\n**Wave:** 2\n');w1=d/'runs/w1';w2=d/'runs/w2';(w1/'close-round').mkdir(parents=True);(w2/'close-round').mkdir(parents=True);(w1/'launch-input.json').write_text(json.dumps({'wave':1,'agents':[{'cards':['docs/impl-guides/g.md#IMPL-1']}]}));(w2/'launch-input.json').write_text(json.dumps({'wave':2,'agents':[{'cards':['docs/impl-guides/g.md#IMPL-2']}]}));(w1/'collect.json').write_text(json.dumps({'receipts':[{'cards':['docs/impl-guides/g.md#IMPL-1'],'terminal_state':'complete'}]}));(w2/'collect.json').write_text(json.dumps({'receipts':[{'cards':['docs/impl-guides/g.md#IMPL-2'],'terminal_state':'complete'}]}));(w1/'close-round/06-gate.log').write_text('x'*120);(w2/'close-round/06-gate.log').write_text('y'*240);(w1/'close-round/handover.md').write_text(f'# Handover: wave 1 close-round\n\n- Wave: 1 (run w1)\n\n## Steps\n\n{b} # {b} Step {b} Status {b} Exit {b} Detail {b}\n{b}---{b}---{b}---{b}---{b}---{b}\n{b} 6 {b} gate {b} ok {b} 0 {b} ok {b}\n');(w2/'close-round/handover.md').write_text(f'# Handover: wave 2 close-round\n\n- Wave: 2 (run w2)\n\n## Steps\n\n{b} # {b} Step {b} Status {b} Exit {b} Detail {b}\n{b}---{b}---{b}---{b}---{b}---{b}\n{b} 6 {b} gate {b} ok {b} 0 {b} ok {b}\n');cat=d/'cat.json';cat.write_text(json.dumps({'status':'ready','version':'codex-cli 0.177.3','catalogue':MC()}));S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);out=d/'kit';K.generate(root=d,guide=g,run_dirs=[w2],collections=[w1/'collect.json',w2/'collect.json'],output_dir=out,runtime='codex',catalogue=cat);lines=(out/'signer-brief.md').read_text(encoding='utf-8').splitlines();has_w1=any(l.strip()==f'- {q}runs/w1{q}' for l in lines);has_sec=any(l=='## Wave gate evidence' for l in lines);print(has_w1,has_sec)"` — from the toolkit root

Value at emission: `False False` at `66b7066e`; target: `True True`

#### What to do

1. In `tools/report_kit.py` combine resolved explicit run directories with the parent of each resolved collection when it has `launch-input.json` or `close-round/`. Deduplicate by resolved path, retain explicit runs and preserve wave order even when only wave 2 is explicit. Apply the complete set consistently to the existing attempt-context, readings, coverage and brief flow.
2. Read each run’s `close-round/handover.md` Steps table and the matching gate log when present. Put a compact, deterministic `## Wave gate evidence` section in `signer-brief.md` with the displayed directory, gate exit and actual log byte count per wave. Keep missing data explicit. Preserve signer ownership, hashes, route and publication protocol.
3. In `tests/test_report_kit.py` exercise the real two-collection call with one explicit run. Check exact exits and byte counts in addition to the heading. Include an unclosed wave and a nonzero exit.

Reuse: `_input_path` and `_display` resolve and render inputs. `verify_collections_cover_runs` and the existing signer brief builder own the coverage and text paths. Consult the handover and gate writers in `tools/wave_driver.py` as read-only evidence.

#### Scope

- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import json,pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tests.test_launch_preconditions import model_catalogue_fixture as MC;from tools import report_kit as K;b,q=chr(124),chr(96);d=P.Path(tempfile.mkdtemp()).resolve();[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'docs/impl-guides').mkdir(parents=True);g=d/'docs/impl-guides/g.md';g.write_text('# G\n\n### IMPL-1: a\n\n**Wave:** 1\n\n### IMPL-2: b\n\n**Wave:** 2\n');w1=d/'runs/w1';w2=d/'runs/w2';(w1/'close-round').mkdir(parents=True);(w2/'close-round').mkdir(parents=True);(w1/'launch-input.json').write_text(json.dumps({'wave':1,'agents':[{'cards':['docs/impl-guides/g.md#IMPL-1']}]}));(w2/'launch-input.json').write_text(json.dumps({'wave':2,'agents':[{'cards':['docs/impl-guides/g.md#IMPL-2']}]}));(w1/'collect.json').write_text(json.dumps({'receipts':[{'cards':['docs/impl-guides/g.md#IMPL-1'],'terminal_state':'complete'}]}));(w2/'collect.json').write_text(json.dumps({'receipts':[{'cards':['docs/impl-guides/g.md#IMPL-2'],'terminal_state':'complete'}]}));(w1/'close-round/06-gate.log').write_text('x'*120);(w2/'close-round/06-gate.log').write_text('y'*240);(w1/'close-round/handover.md').write_text(f'# Handover: wave 1 close-round\n\n- Wave: 1 (run w1)\n\n## Steps\n\n{b} # {b} Step {b} Status {b} Exit {b} Detail {b}\n{b}---{b}---{b}---{b}---{b}---{b}\n{b} 6 {b} gate {b} ok {b} 0 {b} ok {b}\n');(w2/'close-round/handover.md').write_text(f'# Handover: wave 2 close-round\n\n- Wave: 2 (run w2)\n\n## Steps\n\n{b} # {b} Step {b} Status {b} Exit {b} Detail {b}\n{b}---{b}---{b}---{b}---{b}---{b}\n{b} 6 {b} gate {b} ok {b} 0 {b} ok {b}\n');cat=d/'cat.json';cat.write_text(json.dumps({'status':'ready','version':'codex-cli 0.177.3','catalogue':MC()}));S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);out=d/'kit';K.generate(root=d,guide=g,run_dirs=[w2],collections=[w1/'collect.json',w2/'collect.json'],output_dir=out,runtime='codex',catalogue=cat);lines=(out/'signer-brief.md').read_text(encoding='utf-8').splitlines();has_w1=any(l.strip()==f'- {q}runs/w1{q}' for l in lines);has_sec=any(l=='## Wave gate evidence' for l in lines);print(has_w1,has_sec)"`
- [ ] judgment: The source command prints `True True`. With `run_dirs=[w2]` and both collections, the input list and evidence section each name w1 then w2 once. The source fixture reports exits 0 and log lengths 120 and 240 bytes. Repeating the same inputs yields the same evidence.
- [ ] judgment: Supported shapes are the durable `## Steps` table with the producer’s number, Step, Status, Exit and Detail columns, a `gate` or `target-gate` step and a numeric exit, including nonzero. Read the corresponding log, including the source’s numbered `06-gate.log` and the driver’s `target-gate.log`. Where the driver emits an explicit `full-gate` row its matching `full-gate.log` also represents real gate evidence. Exercise each supported shape with a positive and missing or invalid neighbour.
- [ ] judgment: Out-of-scope shapes are free-text gate claims, unrelated rows, headings outside Steps and unbound logs as a source of exit status. Missing, unreadable or ambiguous exit evidence reads `unavailable`. A missing log has unavailable size. An actual zero-byte log is distinguishable from an absent one.
- [ ] judgment: Pass `tests.test_report_kit`, including attempt-context and coverage refusals, and the live test-file sweeps in `tests.test_lightweight_contract` and `tests.test_falsifiable_card_contract`. Run the published local block at final integration.

#### Edge cases

- An alias of a run already listed adds no duplicate. A collection parent with neither run marker adds no run. A run with only a close directory still contributes.
- A completed non-gate step cannot supply exit 0. An unclosed wave remains visible with unavailable evidence independently of the other wave’s result.

#### Test scenarios

- **Unit:** A gate with an empty exit and an existing log reports unavailable exit. A real failure with nonzero exit and multibyte log reports that exit and the file’s byte size.
- **Integration:** Workstream C drives `generate` through the two-wave fixture and inspects the actual brief. Final integration gives the signer all collections and checks the resulting wave list and evidence against the handovers.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-4

### IMPL-4: Recover at least 35,000 bytes of headroom after integration

**Source:** `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-04`
**Severity/Priority:** medium
**Workstream:** D — Orchestration headroom
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,573 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `94c8d4f992b65d25ab9839adcda284584f97d22c`, exit 0, empty `Failing records:`. Historical measurement, module timings unmeasured.

#### Context

The budget reader counts all Python under the two orchestration roots. The acceptance limit applies after A and C edit production files. The source allows clean subtraction of duplicated historical comments and docstrings. These candidate files provide ample material without changing the measurement or any sibling’s code.

#### Reading at guide time

The byte count includes `tools/round_close.py`, `tools/round_evidence.py` and `tools/probe_runner.py` alongside the rest of the two measured roots.

`docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-04` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import skill_payload_budget as B;n=B.measure_orchestration_code(P.Path('.'));print(n,n<=4385000)"` — from the toolkit root

Value at emission: `4403618 False` at `66b7066e`; target: `<= 4385000` (`True`)

#### What to do

1. Measure the integrated tree, then inspect redundant history, repeated implementation narration and superseded explanations in `tools/round_close.py`, `tools/round_evidence.py` and `tools/probe_runner.py`. These are candidate paths within the broad Area. Use only as many as needed. Keep concise invariant, rationale and safety documentation where it matters.
2. Remove or compress unpinned redundant prose. Preserve executable behavior, CLI and help text, directives and every tested contract. Prefer subtraction that leaves the executable AST equivalent after excluding documentation strings. Do not shift bytes elsewhere, minify code, trim useful evidence or alter any test, gate or budget reader.
3. Remeasure after the subtraction and allow room for any pending integration work. Inspect the diff against the wave base and provide per-file savings and behavior-preservation evidence to final integration.

Reuse: `measure_orchestration_code` already reads the entire required population. The scope limits edits to candidate files. The measurement still covers both complete roots.

#### Scope

- Files: `tools/round_close.py`, `tools/round_evidence.py`, `tools/probe_runner.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import skill_payload_budget as B;n=B.measure_orchestration_code(P.Path('.'));print(n,n<=4385000)"`
- [ ] judgment: The source command reports at most 4,385,000 bytes and `True` on the joined delivery. This is at least 18,618 bytes net below the source baseline and at least 35,000 below the unchanged 4,420,000-byte cap.
- [ ] judgment: The diff removes redundant material and preserves executable behavior, check coverage, useful contracts and all externally read text. No exclusions, cap changes or coverage changes are introduced.
- [ ] judgment: Final integration passes the complete 11-stage block in `CLAUDE.md`, keeping all five coverage floors and every `SKILL.md` at or below 48,000 bytes. Keep the existing 7,573 tests and any added cases green. Include `tests.test_lightweight_contract` and `tests.test_skill_behaviour`.

#### Edge cases

- A total of 4,385,001 bytes fails the source reading even though it remains below the published cap.
- A docstring consumed as CLI help or read by a contract remains intact wherever consumed.

#### Test scenarios

- **Unit:** Compare the candidate modules before and after each prose edit. The executable structure and user-facing CLI help must agree. Changing a real branch or a help string violates the preservation check.
- **Integration:** Workstream D runs the source reading on top of wave 1. Final integration repeats it on the combined tree and compares all published gate outcomes and the test count with the recorded baseline.

#### Dependencies

- Blocked by: IMPL-1, IMPL-3
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. Both waves belong to one admitted `/start-impl` attempt. Its fresh verification completes one delivery round. A dirty exact repair starts another. Parallel agents own disjoint files. Workstreams A and B implement the same already specified decision order in separate procedures. Their joint check belongs to integration. No pair extends a newly created artifact, shares an editable baseline or depends on a removal. The mandatory context figures are the integration writer’s responsibility.

### Guide execution wave 1 (parallel)

- **Agent 1 — Workstream A: Inline repair** — IMPL-1 — files: `references/finding_guard.py`, `references/inline-repair.md`, `references/goal-loop.md`, `review-cycle/SKILL.md`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_change_brief_contract.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: Planning route** — IMPL-2 — files: `references/runtime-execution.md`, `references/judgment-routing.md`, `tests/test_launch_preconditions.py`, `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: Signer brief** — IMPL-3 — files: `tools/report_kit.py`, `tests/test_report_kit.py` — complexity: M — reasoning: standard

### Guide execution wave 2 (after wave 1)

- Relation forced by: records a measurement over another card's bytes — IMPL-4 measures both `references/finding_guard.py` from IMPL-1 and `tools/report_kit.py` from IMPL-3. It needs the integrated wave 1 tree.
- **Agent 4 — Workstream D: Orchestration headroom** — IMPL-4 — requires: Workstream A, Workstream C — files: `tools/round_close.py`, `tools/round_evidence.py`, `tools/probe_runner.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 3 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b19` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-b19` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

`references/gate-depth.md` supplies the lane admission. Project commands require normal per-invocation opt-in. The nonfinal close checks reached modules, lint and its own readings under `references/execution-cost-controls.md`. Final integration checks ownership and all collections, reruns the four source readings, reconciles context figures and checks the full published local block in `CLAUDE.md`. Require green results with no test-count drop or weakened assertions and inspect the completed signer evidence. A subsequent fresh independent verifier owns the verdict and the closing outcome remeasures the effects.

## Handoff

- Source: `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md`
- Scope: `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-01`, `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-02`, `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-03`, `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-04`
- State: `planned`
- Evidence: `uncommitted` at planning base `b977b872754df12f32af4a7ddd147a075283b372`
- Next: `/start-impl docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303.md`
