# Implementation guide — B-21 Claude protected launches dispatch the canonical pair their envelope binds

**Toolkit version:** 16.13.3
**Source:** `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md`
**Generated:** 2026-12-21 22:40:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240-goal.md`
**First guide:** `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261221-2224.md`
**Acceptance sweep:** none

## Triage notes

Both source findings are medium and unplanned: `finding_guard.py open` at `e10360fbd743e071d0f170f0202be84156071bbe` lists `OP-01` and `OP-02` as `unplanned`, `no guide`. The `medium` filter selects both. The same command also lists `docs/audits/pragmatic-review-report-v175.md#CR-01` (⚠️ med.) as `unplanned`, `no guide`. It is the class form of the same subject: the source used it as evidence (E-03) without re-minting it. The recurrence rule in `CLAUDE.md` therefore makes it an additional `**Source:**` ref of the card that addresses the subject. `e10360fb` adds only the source report to `b48f4d4c`, which adds only v175 to `83bdcf4378768a2aa1b395aa14af97adf0d7c832`. The planner re-ran all three `Read how` cells verbatim at `e10360fb` from the toolkit root. Each exited 0 and printed its recorded `Value at emission`. No row warrants a rejection, a decision, a `landed` claim or a change of scope. `docs/plumbrule/repo-conventions.md` does not exist.

| Finding | Disposition | Why standard |
|---|---|---|
| OP-01 | IMPL-1: `launch_outcome`'s two Claude `agent()` argument dicts carry the canonical model the envelope binds, and the shared validator requires it. | The change, the files and a deterministic test for each claim are fixed here. No design choice is left open. The card changes a verification launch, so it does not go below `standard`. |
| OP-02 | IMPL-1: `launch_verify`'s two Claude `agent()` argument dicts carry the canonical model the launch resolved, under the same validator rule. | As OP-01. |
| `docs/audits/pragmatic-review-report-v175.md#CR-01` | IMPL-1: the class sweep reads 0 once the four instances are gone. | The class has exactly the four instances OP-01 and OP-02 name. |

The three refs share one card. `validate_verify_call` is shared by both launches. The source's separability probe (E-07) changed it for `launch_outcome` alone. The unchanged `launch_verify` dispatch was then refused before `launch-context.json` was written, so the validator and the four builder sites must land in one commit. Each finding keeps its own reading, so the verifier and the closing outcome still measure both outcomes separately.

### Prior cycles and scope

- Cycle 1: `docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-03` put the family alias into the Workflow `agent()` arguments. It was carded as `docs/impl-guides/merged-review-v8-impl-guide-20261005-1045.md#IMPL-3` and closed by `docs/impl-guides/merged-review-v8-verify-report-20261005-2104.md`. It converged, so it counts zero.
- Cycle 2: `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md#OP-06` required canonical IDs in Claude launch and `tier-resolution-v1` records. It was carded as `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231.md#IMPL-4`, `#IMPL-5` and `#IMPL-8`, and closed by `docs/impl-guides/operator-findings-20261008-2231-routing-binding-repair-impl-guide-20261008-2231-verify-report-20261009-0912.md`. It converged and counts zero.
- Cycle 3: `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-04` gave `launch-verify` its command. That card's DoD added the validator's alias rule (`4a80224b`). `docs/impl-guides/operator-findings-20261013-0618-delivery-overhead-cuts-impl-guide-20261013-0625.md#IMPL-4` recorded `partial`, for an integration-path gap unrelated to the alias. `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-impl-guide-20261013-1622.md#IMPL-1` then closed the finding in `docs/impl-guides/operator-findings-20261013-1616-verifier-gate-reuse-effect-verify-report-20261013-2116.md`. It converged and counts zero.
- Cycle 4: `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05` made `launch-outcome`'s preflight inventory name the canonical model. It was carded as `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017.md#IMPL-5` (`d85ac8a2`) and `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431.md#IMPL-12`. It closed in `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261015-2031.md`. It converged. The `agent()` arguments it left on the alias (relation `c`) are this cycle's fresh growth, counted from now on.
- The subject has zero unconverged attempts. Every earlier cycle changed `tools/` and `tests/`, so there is no paperwork run, and no ratification or operator gate is pending. The parked-branch read lists `chore/claude-5-6-calibration-20261221` (Release 16.13.4 candidate, not on `main`). It does not carry this subject. It adds `claude-opus-5-6` and `claude-sonnet-5-6` to `tests/claude_model_fixture.py`'s default catalogue and moves the `claude-opus-5-5` literals beside two of this card's test edits. The card's tests therefore read the dispatched model against the launch's own envelope or inventory, never against a typed release.

### Shared controls

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope` on `claude/b21-claude-alias-envelope-20261221`. Run every toolkit command and gate there as `tools/plumbrule-env <command>`, never from the installed checkout. Guardian is off for this toolkit target, and blocker mode (G-426) applies. Do not merge to `main`, run `./install.sh`, edit `version.txt` or `CHANGELOG.md`, tag, push or release. The coordinator launches writers only through `tools/wave_driver.py prepare` and the Workflow tool, and the verifier and outcome owner through `wave_driver.py launch-verify` and `launch-outcome`. Once this card is integrated, those two launches run this worktree's own `tools/`, which then dispatch the canonical ID (source B-06). Report a refusal there verbatim and never route around it. No consumer repository is read or written: the source already holds the consumer evidence, and every case here uses the toolkit's own fixtures.

The remedy is subtractive. It adds no resolver, alias table, registry, sidecar, state or envelope field, and no `CHAIN_MATRIX` cell. It adds no class-history census: v175 lists one under "Additive recommendations found and dropped", and no census module for this class exists. The `--model` family-alias CLI contract and the new-admission pair check stay as they are. After this card, the closed expected effect of `docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md#OP-01` reads `verify=False;outcome=False`, because its alias conjunct mirrors the old validator. Source conflict C-02 records this as a defect of that reading, not a regression. Nothing is reopened or edited. Tests compare exact values and pin no new English refusal prose across modules. No `SKILL.md` or mandatory-path file changes, so no context figure moves. The final integration checks the 4,420,000 B orchestration cap (4,393,284 B at the base) and the 48,000 B skill target (largest `impl-guide/SKILL.md`, 47,490 B) once on the joined tree, with `python3 tools/skill_payload_budget.py`.

`docs/plumbrule/critical-paths.md` records no running application. The test baseline below is historical. The integration records a fresh command, count, commit, exit status and `Failing records:` set, and never reuses that verdict.

## Cards

### IMPL-1: Claude protected launches dispatch the canonical pair their envelope binds

**Source:** `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-01`, `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-02`, `docs/audits/pragmatic-review-report-v175.md#CR-01`
**Severity/Priority:** medium
**Workstream:** A — Claude judgment dispatch
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,626 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `f17429b224ef972a324fa5cc535baff6296ce78d`, exit 0, empty `Failing records:` (recorded in `docs/impl-guides/b20-consumer-inline-repair-and-guide-readings-impl-guide-20261221-0945-impl-report-20261221-1300.md`). `git diff --stat f17429b2 e10360fb -- tests tools references` lists only `tests/test_host_gate_lock.py`, where `bd2f1527` adds one test method. Historical measurement; module timings unmeasured.

#### Context

The path runs entry → call site → write → read. The entry is `wave_driver.py launch-outcome --model opus` or `launch-verify --model opus`. The family alias is the operator's input to `claude_models.newest(f"claude-{alias}-1", …)`, and each launch keeps the result as `canonical`. `launch_outcome` writes that ID into its envelope as `model` and `resolved_model`, into the inventory (`parameters.model`) and into the tier resolution. `launch_verify` writes it the same way, except that its envelope carries only `resolved_model`/`resolved_effort`. Each launch then builds a Claude `arguments` dict twice with `"model": inputs.model`, which is the alias. The first is in the bundle call, where `build_protected_launch_bundle` runs `validate_verify_call`. The second is the published dict, where `publish_bound_dispatch` runs it again and writes `dispatch-calls.json`. These are the dicts the CR-01 sweep prints as `tools/wave_driver.py:10802` and `:10903` (`launch_verify`) and `:11739` and `:12036` (`launch_outcome`). `render_judgment_script` renders the `.workflow.js` the Workflow tool launches from that same published dict. `test_a_claude_code_outcome_launch_writes_a_runnable_one_agent_workflow` in `tests/test_launch_outcome_routes.py` already ties the script's `agent()` options to the dispatched arguments. The client resolves the alias on its own: `claude-opus-5-5`, while the catalogue's newest is `claude-opus-5-6`.

At the read, new admission in `tools/protected_runtime_record.py` (`_require_judgment_floor`) compares the native pair with the envelope pair. It refuses the outcome owner, which is the consumer's block (E-08). The verify envelope carries no pair, so a verifier one release older is admitted (E-09). `validate_verify_call`'s Claude branch enforces the alias with `model != resolved.family`. Its Codex branch already requires `model == resolved_model`. No new input, writer or reader is needed. The fix only changes which of two values each launch already holds reaches its existing dicts.

The alias is pinned by tests in two files. In `tests/test_wave_driver_2.py` these are `LaunchVerifyTests.test_launch_verify_writes_every_launch_input_and_the_dispatch_call` (`"opus"`), `LaunchVerifyTests.test_a_dispatch_call_with_an_agent_key_an_inherited_effort_or_a_canonical_model_is_refused` (its good call and its `canonical model` subcase) and `LaunchOutcomeTests.test_shared_builder_assembles_both_protected_launches` (`dispatch_model` `"opus"`). In `tests/test_wave_driver.py` it is the `VerifyInventoryInstructionRoutingTests` bundle (`arguments={"model": "opus", …}` beside `resolved_model="claude-opus-5-5"`). `test_a_judgment_script_hands_a_hostile_prompt_over_byte_identical` keeps its `"model": "opus"`: it is data in a rendering test that validates nothing (v175 "Priced and kept").

#### Reading at guide time

The two launch readings exercise `launch_outcome`, `launch_verify` and `validate_verify_call` in `tools/wave_driver.py` through the `LaunchOutcomeTests` and `LaunchVerifyTests` fixtures of `tests/test_wave_driver_2.py`. The class sweep reads `tools/*.py`, including `tools/wave_driver.py`.

`docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-01` — Read how: `python3 -c "import json,sys;sys.path.insert(0,'.');from tests.claude_model_fixture import write_cache;from tests import test_wave_driver_2 as t;c=t.LaunchOutcomeTests(methodName='run');c.setUp();write_cache(c.claude_catalogue,extra={'claude-opus-5-6':['low','medium','high','xhigh','max']});r=c.launch_outcome();g=lambda n,d:json.loads((c.out/n).read_text()) if (c.out/n).exists() else d;e=g('launch-context.json',{}).get('protected_dispatch',{}).get('envelope',{});a=g('dispatch-calls.json',[{}])[0].get('arguments',{});c.doCleanups();print({'exit':r[0],'envelope':[e.get('model'),e.get('effort')],'agent()':[a.get('model'),a.get('effort')]})"` — from the repository root

Value at emission: `{'exit': 0, 'envelope': ['claude-opus-5-6', 'high'], 'agent()': ['opus', 'high']}` at `b48f4d4c` (source), re-measured `{'exit': 0, 'envelope': ['claude-opus-5-6', 'high'], 'agent()': ['opus', 'high']}` at `e10360fb`; target: `{'exit': 0, 'envelope': ['claude-opus-5-6', 'high'], 'agent()': ['claude-opus-5-6', 'high']}`

`docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-02` — Read how: `python3 -c "import json,sys;sys.path.insert(0,'.');from tests.claude_model_fixture import write_cache;from tests import test_wave_driver_2 as t;c=t.LaunchVerifyTests(methodName='run');c.setUp();write_cache(c.claude_catalogue,extra={'claude-opus-5-6':['low','medium','high','xhigh','max']});r=c.launch_verify();g=lambda n,d:json.loads((c.out/n).read_text()) if (c.out/n).exists() else d;e=g('launch-context.json',{}).get('protected_dispatch',{}).get('envelope',{});a=g('dispatch-calls.json',[{}])[0].get('arguments',{});c.doCleanups();print({'exit':r[0],'resolved':[e.get('resolved_model'),e.get('resolved_effort')],'agent()':[a.get('model'),a.get('effort')]})"` — from the repository root

Value at emission: `{'exit': 0, 'resolved': ['claude-opus-5-6', 'xhigh'], 'agent()': ['opus', 'xhigh']}` at `b48f4d4c` (source), re-measured `{'exit': 0, 'resolved': ['claude-opus-5-6', 'xhigh'], 'agent()': ['opus', 'xhigh']}` at `e10360fb`; target: `{'exit': 0, 'resolved': ['claude-opus-5-6', 'xhigh'], 'agent()': ['claude-opus-5-6', 'xhigh']}`

`docs/audits/pragmatic-review-report-v175.md#CR-01` — Read how: `python3 -c "import ast,pathlib as P;[print(s) for s in sorted(f'{p}:{n.lineno}' for p in sorted(map(str,P.Path('tools').glob('*.py'))) for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Dict) and {'phase','model'}<={k.value for k in n.keys if isinstance(k,ast.Constant)} and ast.unparse(n.values[[getattr(k,'value',None) for k in n.keys].index('model')]) in {'inputs.model','args.model'})]"` — from the toolkit root. proxy: a dict literal in `tools/*.py` with constant keys `phase` and `model` whose `model` value's source text is `inputs.model` or `args.model`; negative control: `launch_outcome`'s Codex `protected_pair` envelope dict (`"model": inputs.model`, no `phase` key) and a planted `tools/y.py` returning `{"model": inputs.model, "effort": "high"}` → not printed, while a planted `tools/x.py` returning `{"phase": "Verify", "model": inputs.model}` → printed `tools/x.py:2` (R-5)

Value at emission: 4 instances: `tools/wave_driver.py:10802`, `tools/wave_driver.py:10903`, `tools/wave_driver.py:11739`, `tools/wave_driver.py:12036` at `83bdcf43` (source), re-measured as the same 4 instances at `e10360fb`; target: 0

#### What to do

1. In `tools/wave_driver.py` `launch_verify`, both Claude `arguments` dicts take `canonical`, the model the launch resolved and its envelope's `resolved_model`, in place of `inputs.model`: the dict handed to `build_protected_launch_bundle` and the published dict handed to `publish_bound_dispatch`. Their `effort` stays as it is.
2. In `launch_outcome`, the Claude `call_arguments` dict of the preflight step takes `canonical`. The published Claude `arguments` dict takes `resolved["model"]`, because the publish step does not see `canonical`; the preflight step wrote it into `resolved`. Their `effort` stays as it is.
3. In `validate_verify_call`'s Claude branch, require `arguments.model` to equal `resolved_model`, the equality the Codex branch already checks. Still refuse a `resolved_model` that `claude_model` cannot parse. Reword that one refusal so it names the resolved model it requires in place of "the family alias". The Antigravity and Codex branches, the effort check and the remaining checks stay byte-identical.
4. Leave unchanged the `--model` family-alias checks of both launches (`WAVE_DRIVER_VERIFY: --model must be the family alias` and `launch_outcome`'s `--model must be the family alias`). Also leave unchanged `tools/protected_runtime_record.py`, `tools/claude_models.py`, `tools/launch_preconditions.py`, both launches' envelope keys, `render_judgment_script` and `launch_outcome`'s Codex `protected_pair` dict, which has no `phase` key.
5. Update the alias pins named in Context.
   - Each launch's dispatch assertion compares `arguments.model` with that launch's own envelope `resolved_model` or inventory `parameters.model`.
   - In `tests/test_wave_driver_2.py` the validator test is renamed to say that a family alias is refused. Its good call carries the canonical ID its `resolved_model` argument names. It refuses the `agent` key, the family alias, an older release of the same family, another family's canonical ID, an inherited effort and an unenumerated effort. Its CLI subcase (`launch_verify(model="claude-opus-5-5")` exits 2, names "family alias" and writes no call) is kept unchanged.
   - In `tests/test_wave_driver.py` the bundle's `arguments.model` and its `resolved_model` argument are one local value, not two literals.
6. Add `LaunchOutcomeTests.test_both_claude_launches_dispatch_the_pair_their_envelope_admits` to `tests/test_wave_driver_2.py`. It adds `claude-opus-5-6` to both fixtures' catalogues through `tests.claude_model_fixture.write_cache(..., extra=…)` and runs both launches. Each launch's dispatched `(model, effort)` must equal its envelope's `(resolved_model, resolved_effort)`, and the model must be `claude-opus-5-6`. The real `protected_runtime_record._require_judgment_floor("claude-code", model, effort, context)` must admit that pair against each launch's own context. Against the outcome launch's context, native `claude-opus-5-5` at the same effort must still raise `ProtectedAdmissionError`.
7. Re-run the CR-01 sweep before returning and record it in `## Class sweeps`. Declare no `CLASS_HISTORY_SEEDS` row: this class has no census module to carry one, and CR-01 drops adding one (Shared controls).

Reuse: `canonical` and `resolved["model"]` already computed in both launches; the `LaunchVerifyTests` and `LaunchOutcomeTests` fixtures and their cross-launch pattern in `test_shared_builder_assembles_both_protected_launches`; `write_cache(..., extra=…)`; `protected_runtime_record._require_judgment_floor` and `ProtectedAdmissionError`. A `search` for another Claude model resolver on the two launch paths finds only `claude_models.newest`, which stays the one resolver.

#### Scope

- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Pinned text: `WAVE_DRIVER_DISPATCH: arguments.model must be the family alias`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import json,sys;sys.path.insert(0,'.');from tests.claude_model_fixture import write_cache;from tests import test_wave_driver_2 as t;c=t.LaunchOutcomeTests(methodName='run');c.setUp();write_cache(c.claude_catalogue,extra={'claude-opus-5-6':['low','medium','high','xhigh','max']});r=c.launch_outcome();g=lambda n,d:json.loads((c.out/n).read_text()) if (c.out/n).exists() else d;e=g('launch-context.json',{}).get('protected_dispatch',{}).get('envelope',{});a=g('dispatch-calls.json',[{}])[0].get('arguments',{});c.doCleanups();print({'exit':r[0],'envelope':[e.get('model'),e.get('effort')],'agent()':[a.get('model'),a.get('effort')]})"`
- [ ] reading: `python3 -c "import json,sys;sys.path.insert(0,'.');from tests.claude_model_fixture import write_cache;from tests import test_wave_driver_2 as t;c=t.LaunchVerifyTests(methodName='run');c.setUp();write_cache(c.claude_catalogue,extra={'claude-opus-5-6':['low','medium','high','xhigh','max']});r=c.launch_verify();g=lambda n,d:json.loads((c.out/n).read_text()) if (c.out/n).exists() else d;e=g('launch-context.json',{}).get('protected_dispatch',{}).get('envelope',{});a=g('dispatch-calls.json',[{}])[0].get('arguments',{});c.doCleanups();print({'exit':r[0],'resolved':[e.get('resolved_model'),e.get('resolved_effort')],'agent()':[a.get('model'),a.get('effort')]})"`
- [ ] reading: `python3 -c "import ast,pathlib as P;[print(s) for s in sorted(f'{p}:{n.lineno}' for p in sorted(map(str,P.Path('tools').glob('*.py'))) for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Dict) and {'phase','model'}<={k.value for k in n.keys if isinstance(k,ast.Constant)} and ast.unparse(n.values[[getattr(k,'value',None) for k in n.keys].index('model')]) in {'inputs.model','args.model'})]"`
- [ ] judgment: The OP-01 reading prints `{'exit': 0, 'envelope': ['claude-opus-5-6', 'high'], 'agent()': ['claude-opus-5-6', 'high']}`. The OP-02 reading prints `{'exit': 0, 'resolved': ['claude-opus-5-6', 'xhigh'], 'agent()': ['claude-opus-5-6', 'xhigh']}`. The CR-01 sweep prints no line: 0 instances, target: 0.
- [ ] judgment: `validate_verify_call`'s Claude branch admits exactly `arguments.model == resolved_model`. It refuses the family alias (`opus`), an older release of the same family (`claude-opus-5-5` against resolved `claude-opus-5-6`) and another family's canonical ID. In `tools/wave_driver.py`, `git diff e10360fbd743e071d0f170f0202be84156071bbe` touches only that branch's comparison and refusal and the four argument dicts.
- [ ] judgment: `test_both_claude_launches_dispatch_the_pair_their_envelope_admits` passes. It fails when either launch's published dict goes back to `inputs.model`, and when the Claude branch goes back to `resolved.family`.
- [ ] judgment: The `--model` contract and the new-admission check are unchanged. `launch_verify(model="claude-opus-5-5")` still exits 2 naming the family alias, and a canonical `--model` to `launch_outcome` is still refused. `git diff --stat e10360fbd743e071d0f170f0202be84156071bbe -- tools/protected_runtime_record.py tools/claude_models.py tools/launch_preconditions.py` prints nothing. Neither launch's envelope gains a key.
- [ ] judgment: No edited or new test compares the dispatched model with a typed release where the launch's own envelope or inventory supplies it. The tests therefore hold on this base and on `chore/claude-5-6-calibration-20261221`, whose fixture catalogue also lists `claude-opus-5-6`. Explicit `resolved_model` arguments to `validate_verify_call` are exempt. The test count rises by the new test, and the only assertions replaced are the alias pins named in Context.
- [ ] judgment: The implementation report carries one `## Class sweeps` row for `docs/audits/pragmatic-review-report-v175.md#CR-01` with the sweep verbatim and `0` at result. No `CLASS_HISTORY_SEEDS` row is added.
- [ ] judgment: In one pass, run `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_wave_driver_routes`, `tests.test_launch_outcome_routes`, `tests.test_integration_gap_e2e`, `tests.test_protected_runtime_record`, `tests.test_protected_on_demand_e2e`, `tests.test_agy_routes` and `tests.test_refusal_route_census`. The published local block in `CLAUDE.md` runs once at final integration, with `tools/*` coverage at or above 83%.

#### Edge cases

- With `claude-opus-5-6` in the catalogue, `launch-outcome --model opus --effort high` dispatches `claude-opus-5-6`/`high`. That native pair passes `_require_judgment_floor` against the launch's own context, and native `claude-opus-5-5`/`high` is still refused there with `ProtectedAdmissionError`.
- With the default fixture catalogue, each launch's dispatched model equals its envelope's `resolved_model`. No release literal decides the result.
- `validate_verify_call({... "model": "claude-opus-5-5" ...}, "claude-opus-5-6", efforts)` raises `WaveDriverError`, and the same call with `"claude-opus-5-6"` returns `None`.
- A Codex or Antigravity verification or outcome dispatch is unchanged. `tests/test_agy_routes.py` and the Codex cases of `tests/test_launch_outcome_routes.py` stay green without edits.
- `launch_outcome`'s rendered `.workflow.js` hands `agent()` the canonical model. The unchanged `test_a_claude_code_outcome_launch_writes_a_runnable_one_agent_workflow` still equates the script's options with the dispatched arguments wherever `node` is on `PATH`.

#### Test scenarios

- **Unit:** `validate_verify_call` with `resolved_model` `claude-opus-5-6` returns for `arguments.model` `claude-opus-5-6`. It raises `WaveDriverError` for `opus`, `claude-opus-5-5` and `claude-sonnet-5-5`. Its Codex branch still raises for a model other than `resolved_model`.
- **Integration:** With `claude-opus-5-6` added to the catalogue, both fixture launches exit 0 `ok`. Each `dispatch-calls.json` pair equals its envelope's `(resolved_model, resolved_effort)`, and `_require_judgment_floor` admits it against that launch's own `launch-context.json`. The outcome context still refuses native `claude-opus-5-5`. With the production hunk reverted, the test reports `('opus', 'xhigh')` against `('claude-opus-5-6', 'xhigh')`.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. Writers and the verifier launch only through `tools/wave_driver.py prepare` and the Workflow tool, with explicit per-agent model and effort. The one wave belongs to this guide's initial `/start-impl` attempt, and its fresh verification completes one delivery round. A dirty exact repair starts the next round. The agent owns its listed files and carries one tier. There is one card, so no pair can record a measurement over another card's bytes, extend a sibling's artifact, move a value recorded for another card's files, depend on a removal or make another card's claims false. `tests/test_wave_driver.py` and its `_2` shard stay with one agent. No card's Scope names a lifecycle document, so no `corpus-sweep` reader owes a line. No scoped test module is a `markdown-*` gate reader.

### Guide execution wave 1

- **Agent 1 — Workstream A: Claude judgment dispatch** — IMPL-1 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpsl8_pvyx/b21-claude-alias-envelope` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

`references/gate-depth.md` supplies the lane admission, and project commands need the ordinary per-invocation opt-in. Final integration checks the writer's path ownership and re-runs all three readings on the joined tree, requiring their targets. It runs `python3 tools/skill_payload_budget.py` and the full published local block in `CLAUDE.md` once: coverage floors, lossless check, payload budget, formatting, lint, typing and shell checks. It requires every stage green, no test-count drop from the recorded 7,626 and no weakened assertion. After the implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification, following `references/full-measurements.md`. The independent verifier plants one class sibling in a managed probe worktree for `## Class negative controls`. It also runs the real `_require_judgment_floor` on both launches' dispatched pairs, and owns the verdict. The closing outcome re-measures both effects.

## Handoff

- Source: `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md`
- Scope: `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-01`, `docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md#OP-02`, `docs/audits/pragmatic-review-report-v175.md#CR-01`
- State: `planned`
- Evidence: `uncommitted` at planning base `e10360fbd743e071d0f170f0202be84156071bbe`. All three source readings reproduced their recorded values.
- Next: `/start-impl docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md`
