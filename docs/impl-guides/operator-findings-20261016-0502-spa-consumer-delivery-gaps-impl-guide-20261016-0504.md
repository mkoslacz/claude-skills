# Implementation guide — the SPA consumer cycle's delivery gaps

**Toolkit version:** 16.2.0
**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md`
**Generated:** 2026-10-16T03:04Z
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz ordered every finding on 2026-10-15 (`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md`, E-01): his code D11-A placed the Sol-at-synthesis change after 16.3.0, "Popraw tego sola i tryb shared SPA dla sesji codex" gave this session the round, "Wszystko to daj do 16.3.1" moved the SPA cycle's PHP-probe, native-retry and multi-wave-union reports into it, and "Dodaj do najbliższej rundy" added its reader-overhead report; its later comment-detector report follows that instruction. Every finding is new to a card. Attempted cycles: 0 for every subject. Nothing is proposed as `rejected`, `discharged` or `landed`; the SPA's request for wave-qualified integration owners needs no card because they ship since 16.0.0 (C-02). Every card runs at `standard`: each extends an existing command, reader or data row, and none repeats after a `failed` outcome.

The waves are derived from relation 1, not chosen. `tools/wave_driver.py` imports `tools/tier_honouring.py` at module scope, `tools/codex_wave.py` imports both and `tools/round_evidence.py`, and every test module of IMPL-2, IMPL-7, IMPL-8, IMPL-9 and IMPL-10 imports `tools/wave_driver.py`, so those cards share Agent 1; IMPL-14, IMPL-15 and IMPL-16 change `tests/test_delegated_pipeline_integrity.py`, `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tools/wave_driver.py` and `tests/test_wave_driver.py`, which Agent 1 already owns. IMPL-1 joins them: its `tests/test_launch_preconditions.py` is imported at module scope by Agent 1's `tests/test_codex_wave.py`, `tests/test_round_evidence.py` and `tests/test_workflow_codex.py`, while its own test modules import `tools/wave_driver.py` or `tools/round_evidence.py`, so no wave order separates them. IMPL-11 and IMPL-13 (`tools/review_evidence.py`) and IMPL-3, IMPL-5 and IMPL-6 (`tools/probe_runner.py`, `references/scratch_workspace.py`) import nothing Agent 1 changes and run beside it. `tests/test_runtime_execution_contract.py`, which IMPL-4 and IMPL-12 change, imports `tools/round_evidence.py`, `tools/tier_honouring.py`, `tools/probe_runner.py` and `references/scratch_workspace.py`, so its agent runs in wave 2. `cross_owner_import_relation_defects` over this plan reports no defect.

Context budget: `references/runtime-execution.md` is the only mandatory-path file a card changes, and IMPL-1 keeps it byte-neutral, so no context figure moves; `references/codex-native-writer.md`, `references/managed-probe-worktrees.md` and `references/implementation-report-authorship.md` are on demand.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-01` | `tools/codex_thread.py --task-class verification` through `protected_codex.protected_pair`, `protected_runtime_record.py --preflight`, `round_close.py report-route --role signer --runtime codex` and the Codex terminal owner; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-02` | `wave_driver.py close` and `close-round` through the gate step's `worker_terminal_record.py`; IMPL-2, Agent 1 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-03` | `tools/probe_runner.py run-probes`, the sole generic probe route of `references/worker-execution-protocol.md` Step 4.11; IMPL-3, Agent 3 | OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-04` | the staged implementation and verification gates (`GateId.RUNTIME_READER`) over a consumer's report; IMPL-4, Agent 4 | OP-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-05` | `tools/probe_runner.py run-probes` for a declared project script; IMPL-5, Agent 3 | OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-06` | `references/scratch_workspace.py`'s managed probe checkout behind `tools/probe_runner.py run-probes --overlay`; IMPL-6, Agent 3 | OP-06 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-07` | `wave_driver.py prepare --native-capabilities --routing-retries` through `codex_native.bind` and `tier_honouring.py check`; IMPL-7, Agent 1 | OP-07 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-08` | `wave_driver.py prepare --routing-retries` and `codex_wave.py` retries through `codex_retry` and `tier_honouring.py check`; IMPL-8, Agent 1 | OP-08 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-09` | `codex_native.bind` read by `tier_honouring.read_record` and `codex_retry`; IMPL-9, Agent 1 | OP-09 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-10` | `wave_driver.py close-round --collection` and the `launch-verify` command its handover prints; IMPL-10, Agent 1 | OP-10 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-11` | `tools/review_evidence.py measure`, `build` and `validate-report`, and the readers that call `validate_record`; IMPL-11, Agent 2 | OP-11 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-12` | the staged guide gate (`GateId.RUNTIME_READER`) of every guide, a consumer's included; IMPL-12, Agent 4 | OP-12 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-13` | `tools/review_evidence.py measure`, `build` and `validate-report` through `source_metrics`; IMPL-13, Agent 2 | OP-13 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-14` | the integrator and fix briefs `tools/workflow_codex.py` `stages()` renders; IMPL-14, Agent 1 | OP-14 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-15` | `round_evidence.collection_card_coverage` inside `admitted_probe`, `admitted_state` and `collect`; IMPL-15, Agent 1 | OP-15 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-16` | `close-round --final`'s `integration-lane` step; IMPL-16, Agent 1 | OP-16 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261015-2031.md#IV-01` | the integrator and fix briefs `tools/workflow_codex.py` `stages()` renders; IMPL-14, Agent 1 | IV-01 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261016-0410.md#IV-01` | `close-round --final`'s `integration-lane` step; IMPL-16, Agent 1 | IV-01 reading | Orchestrator integrator |

## Cards

### IMPL-1: Codex judgment runs on Sol 6.1 by default, Astra on promotion

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_terminal_owner` 760.1 s, `tests.test_protected_codex_flow` 48.9 s, `tests.test_launch_preconditions` 42.1 s, `tests.test_implementation_authorship` 38.9 s, `tests.test_protected_runtime_record` 27.3 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`references/runtime-execution.md` → `## Independent judgment routing` holds the runtime floor table whose Codex row reads `high` / `promoted`; `launch_preconditions.read_runtime_contract` reads it, and `resolve_judgment_route` returns max(task-class or judged route, runtime floor) for `protected_runtime_record._judgment_floor` (preflight and admission), `protected_codex.protected_pair`, the report signer route `implementation_authorship.resolve_route` and the Codex terminal owner. The `## Advisory calibration` `high` row names Sol 6.1 at its strongest accepted effort for `default` and Astra for `promoted`. Measured with the byte-neutral row change in a scratch clone: 13 tests fail in `tests/test_launch_preconditions.py`, 16 in `tests/test_protected_runtime_record.py`, 9 in `tests/test_protected_codex_flow.py`, 8 in `tests/test_implementation_authorship.py` (the Codex signer route) and 2 in `tests/test_terminal_owner.py` (`test_codex_terminal_uses_astra_for_both_package_profiles`: a default-profile package's Codex terminal owner now resolves Sol, a promoted one keeps Astra); `tests.test_wave_driver`, `tests.test_round_evidence`, `tests.test_codex_thread`, `tests.test_codex_native_flow`, `tests.test_codex_runtime`, `tests.test_protected_gate_evidence`, `tests.test_report_route_launch_margin` and `tests.test_runtime_execution_contract` pass unchanged. The SPA cycle's draft (`/private/tmp/plumbrule-sol-high-judgment-20261015`, off `4a10f9c9`) edits the same row and three of these modules; it is uncommitted and not green, and 16.3.0 has since changed `tests/test_protected_codex_flow.py`.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-01` — From the repository root: `python3 -c 'import json,tempfile,pathlib;from tools import protected_runtime_record as r,protected_codex as p,launch_preconditions as lp,implementation_authorship as a;c=lp.read_runtime_contract();e=lambda t,s:{"task_class":"independent verification","reasoning_tier":t,"required_reasoning_tier":t,"start_profile":s};f=lambda t,s:"/".join(r._judgment_floor("codex",e(t,s),c));fx=lambda m:{"model":m,"supportedReasoningEfforts":[{"reasoningEffort":"max"},{"reasoningEffort":"ultra"}]};k={"runtime":{"version":"codex-cli 0.159.2"},"data":[fx("gpt-6-astra"),fx("gpt-6.1-sol"),{"model":"gpt-6-luna","supportedReasoningEfforts":[{"reasoningEffort":"max"}]}],"nextCursor":None};pair="/".join(p.protected_pair({"protected_dispatch":{"envelope":e("standard","promoted"),"instruction":"/impl-verify guide.md report.md"}},k,None,None));w=pathlib.Path(tempfile.mkdtemp())/"codex-preflight.json";w.write_text(json.dumps({"status":"ready","version":"codex-cli 0.159.2","catalogue":k}));s=a.resolve_route("signer","codex",catalogue=w)["arguments"];print("standard="+f("standard","promoted")+";high="+f("high","promoted")+";standard-pair="+pair+";signer="+s["model"]+"/"+s["reasoning_effort"])' references/runtime-execution.md`

Value at emission: At emission head `ee685d5f`: `standard=high/promoted;high=high/promoted;standard-pair=gpt-6-astra/ultra;signer=gpt-6-astra/ultra`; after this card: `standard=high/default;high=high/promoted;standard-pair=gpt-6.1-sol/ultra;signer=gpt-6.1-sol/ultra`.

#### What to do

1. In `references/runtime-execution.md`, change the Codex row of the runtime floor table so its minimum profile reads `default`, padding the cell with one extra space so the file keeps its byte count.
2. Update every test in the five Scope test modules that pins the Codex floor at `high/promoted` or a standard-tier or default-profile Codex judgment owner (verification, outcome, report signer, terminal owner) at Astra, to the new floor: Sol 6.1 at its strongest accepted effort for `high/default`, Astra for a judged `high/promoted` route and a promoted-profile package. Use the SPA draft only as a reference.
3. Add tests: a standard-tier Codex independent verification resolves `high/default` and Sol 6.1; `round_close.py report-route --role signer --runtime codex` resolves Sol 6.1 for a multi-card report; a judged `high/promoted` route still resolves Astra; a catalogue without Sol 6.1 refuses by name and never falls back to Astra; Luna and an effort below the strongest accepted one still refuse.
4. Change no Python source: the floor is data `read_runtime_contract` already reads.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `tests/test_protected_codex_flow.py`, `tests/test_implementation_authorship.py`, `tests/test_terminal_owner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `standard=high/default;high=high/promoted;standard-pair=gpt-6.1-sol/ultra;signer=gpt-6.1-sol/ultra` at the round's result commit.
- [ ] `references/runtime-execution.md` keeps its byte count.
- [ ] The new tests pass at the round's result commit, and the standard-tier Sol case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A judged `high/promoted` route, a promoted-profile package's terminal owner and the Claude floor are unchanged.
- A catalogue without Sol 6.1 refuses by name; it never falls back to Astra.

#### Test scenarios
- **Unit:** `_judgment_floor`, `protected_pair` and `implementation_authorship.resolve_route` per tier and profile.
- **Integration:** A protected Codex verification admission over a standard-tier guide, and the Codex terminal owner per package profile.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: `close` and `close-round` forward the shared-mode attribution flags

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_wave_driver` 351.7 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`close`'s gate step (`tools/wave_driver.py` near 3124) runs `worker_terminal_record.py --manifest … --terminal-records … --changed-inventory … --expected-base … --workspace-mode <mode> --root …`; `CloseInputs` (near 2588) carries `workspace_mode` and no attribution flag, and the `close` parser (near 6403) offers `--workspace-mode` only. `worker_terminal_record.py` accepts `--shared-serial` and `--authoritative-attribution` (1058-1059) and refuses shared mode with neither (918). `close-round` builds `CloseInputs` for its own close step. The SPA evidence is under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/spacz_web-code-review-v1-20261008/runs/attempt1-wave8/close-inputs`.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-02` — From the repository root: `python3 -c 'import sys;sys.path.insert(0,".");import tests.test_wave_driver as m;c=m.CloseSinglePassTests("test_the_gate_reads_the_manifest_and_terminal_records_close_collected");c.setUp();skips=[a for s in c.DEFAULT_SKIP_STEPS for a in ("--skip",s+"=fixture omits "+s)];args=[*skips,"--workspace-mode","shared","--shared-serial"];exec("try:\n code=c.close_without_defaults(*args)[0]\nexcept SystemExit as error:\n code=error.code");gate=[x["argv"] for x in c.calls() if x["tool"]=="worker_terminal_record.py"];c.doCleanups();print((code,[a for a in (gate[-1] if gate else []) if a in ("--shared-serial","--authoritative-attribution")]))' tools/wave_driver.py`

Value at emission: At emission head `ee685d5f`: `(2, [])`; after this card: `(0, ['--shared-serial'])`.

#### What to do

1. In `tools/wave_driver.py`, add `shared_serial` and `authoritative_attribution` to `CloseInputs`, `--shared-serial` and `--authoritative-attribution` to the `close` and `close-round` parsers (each refused by name without `--workspace-mode shared`), and pass them into `CloseInputs`.
2. Append each set flag to the gate step's `worker_terminal_record.py` argv; isolated mode's argv is unchanged.
3. In `tests/test_wave_driver.py`, add: `close --workspace-mode shared --shared-serial` passes its gate with the flag in the gate argv; `--authoritative-attribution` likewise; `close-round` forwards both; a flag without `--workspace-mode shared` refuses; isolated mode carries neither.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `(0, ['--shared-serial'])` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the shared close case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Shared mode without either flag still refuses at the gate, as `worker_terminal_record.py` decides.
- Isolated mode is byte-identical in its gate argv.

#### Test scenarios
- **Unit:** `close` gate argv per mode and flag.
- **Integration:** `close-round` over a shared-mode delegated close.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: The managed probe runner admits and counts PHPUnit

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-03`
**Severity/Priority:** medium
**Workstream:** P — PHP probes and dependency transport
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_managed_probe_entrypoint_contract` 137.4 s, `tests.test_probe_runner` 32.5 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`tools/probe_runner.py` allowlists `python`, `node`, `npm`, `npx` and `pytest` (423-431); `command_argv` refuses any other program (1808-1816) and `validate_probe_content` calls it before measurement (1845-1857); `reported_test_count` reads unittest and Node TAP summaries (1609-1628) and an unreadable summary takes the `probed-uncollected:` refusal (1631-1680); the failing-test reader handles `FAIL`/`ERROR` lines and Node TAP (1568-1583); `_run` starts each command in its own session and `Run` keeps no exit status (603-616, 2802-2836). The SPA cycle's BC-1 and BC-6 run `php -d display_errors=stderr ./lib/vendor/bin/phpunit -c phpunit-mobile.xml --no-coverage` (`/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web/docs/impl-guides/code-review-report-v1-impl-guide-20261008-2225-goal.md`). PHPUnit prints `OK (N tests, M assertions)` on success, `Tests: N, Assertions: M, Failures: F` (with `Errors:`/`Skipped:` as they apply) otherwise, and numbers each failure as `1) Namespace\\Class::method`, a data-provider case ending ` with data set …`.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-03` — From the repository root: `python3 -B -c 'from pathlib import Path; from tools import probe_runner as p; assert Path("tools/probe_runner.py").resolve() == Path(p.__file__).resolve(); output=("OK (7 tests, 19 assertions)", "Tests: 4, Assertions: 9, Failures: 1", "PHPUnit output without a summary"); print((p.command_argv("php -d display_errors=stderr ./lib/vendor/bin/phpunit -c phpunit-mobile.xml --no-coverage")[1], tuple(p.reported_test_count(line) for line in output)))'`

Value at emission: At emission head `ee685d5f`: `((), (None, None, None))`; after this card: `((('php', '-d', 'display_errors=stderr', './lib/vendor/bin/phpunit', '-c', 'phpunit-mobile.xml', '--no-coverage'),), (7, 4, None))`.

#### What to do

1. In `tools/probe_runner.py`, admit a PHPUnit invocation: a command whose program is a path inside the checkout whose basename is `phpunit`, or `php` followed only by `-d key=value` options and then such a path; any other `php` program, `composer`, generic scripts and shell operators other than `&&` stay refused with the existing refusal shape.
2. Make `reported_test_count` read PHPUnit's collected count N from `OK (N tests, M assertions)` and from `Tests: N, Assertions: M, …`; a zero count, two summaries that disagree, or none take the existing `probed-uncollected:` refusal. In an `&&` chain each PHPUnit step needs its own summary and the counts add.
3. Make the failing-test reader read PHPUnit's numbered failure entries as reddened identities `Namespace\\Class::method`, keeping a ` with data set …` suffix, compared with the probe's predictions as unittest identities are.
4. Retain the child's exit status in `Run`; a PHPUnit step whose exit status is non-zero beside an `OK` summary, or zero beside listed failures, refuses as contradictory.
5. In `tests/test_probe_runner.py`, add cases for both summary forms, an absent, zero or contradictory summary, the PHP command forms and a refused non-PHPUnit `php` program, failure identities with and without a data set, and exit-status disagreement. In `tests/test_managed_probe_entrypoint_contract.py`, add a managed probe whose checkout holds an executable fixture `vendor/bin/phpunit` printing a PHPUnit summary, proving the existing guarded worktree, timeout and process-group route collects its count.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`, `tests/test_managed_probe_entrypoint_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `((('php', '-d', 'display_errors=stderr', './lib/vendor/bin/phpunit', '-c', 'phpunit-mobile.xml', '--no-coverage'),), (7, 4, None))` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the PHPUnit invocation case fails against the guide's base.
- [ ] Every existing unittest, pytest and Node probe test passes unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A zero-test run stays uncollected; `--list-tests` is an inventory, never a run.
- A summary contradicting the exit status refuses; it never becomes a pass or a count.

#### Test scenarios
- **Unit:** `command_argv`, `reported_test_count` and the failure reader per PHPUnit form.
- **Integration:** A managed probe over a fixture PHPUnit binary through `references/scratch_workspace.py`'s child.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: A PHPUnit probe row may name its reddened tests

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-04`
**Severity/Priority:** medium
**Workstream:** R — Report and guide readers
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_runtime_execution_contract` 137.3 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`tests/test_runtime_execution_contract.py`: `_TEST_ID` (3097) and `NAMED_MEMBER` (3098) are the Python test-id vocabulary, `NODE_TEST_COMMAND` (3160) keys the Node title vocabulary on the row's own `Command` cell, and `rows_recording_a_count` (3498-3538) reports each Probe results row whose `Reddened` cell names no admitted member. `references/finding_guard.py` `_ROLE_GATES` runs this module (`GateId.RUNTIME_READER`) for every staged implementation, verification and guide, a consumer's included. PHPUnit names a test `Namespace\\Class::method`, with ` with data set …` for a data-provider case (OP-03).

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-04` — From the repository root: `python3 -c 'from tests.test_runtime_execution_contract import rows_recording_a_count as f;b=chr(96);s=chr(92);m=b+"Tests"+s+"Unit"+s+"AccountTest::testRejectsExpiredToken"+b;h=["Probe","Command","Reddened"];rows=[["P1","php ./lib/vendor/bin/phpunit -c phpunit-mobile.xml",m],["P2","python3 -m unittest tests.test_x",m]];print([r[0] for r in f(h,rows)])' tests/test_runtime_execution_contract.py`

Value at emission: At emission head `ee685d5f`: `['P1', 'P2']`; after this card: `['P2']`.

#### What to do

1. In `tests/test_runtime_execution_contract.py`, add a PHPUnit vocabulary keyed on the row's own `Command` cell: a command pattern matching a PHPUnit run (`phpunit` as a word) and a member pattern matching a code span that holds `Namespace\\Class::method` (identifier segments separated by single backslashes, then `::` and an identifier), optionally followed by ` with data set …`.
2. In `rows_recording_a_count`, a row whose `Command` cell runs PHPUnit and whose `Reddened` residue names at least one PHPUnit member is not an offender; a Python or Node row keeps its own vocabulary, so a Python row naming a PHPUnit identity stays an offender.
3. Add tests: a PHPUnit row naming one identity passes, with and without a data set; a PHPUnit row reporting only a count is an offender; a Python row naming a PHPUnit identity is an offender; the existing Python and Node tests stay unchanged.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading prints `['P2']` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the PHPUnit-row case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The empty-set markers keep their meaning for a PHPUnit row.
- A PHPUnit identity inside prose without a code span names nothing.

#### Test scenarios
- **Unit:** `rows_recording_a_count` per row kind.
- **Integration:** The staged implementation gate over a report whose Probe results row runs PHPUnit.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: A declared project script is a managed probe with a scenario scope

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-05`
**Severity/Priority:** medium
**Workstream:** P — PHP probes and dependency transport
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_managed_probe_entrypoint_contract` 137.4 s, `tests.test_probe_runner` 32.5 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`bash` is refused like any program outside the allowlist (`tools/probe_runner.py` 423-431, 1808-1816), and `tests/test_probe_runner.py` 703-725 keeps `bash -c` refused. The SPA cycle's `ci/test-mobile-mysql-smoke.sh` validates its port, runs the smoke harness in two prepare modes and the concurrency harness's four scenarios, one PASS line each (`/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web/ci/test-mobile-mysql-smoke.sh`, `tests/support/mobile-mysql-smoke.php`, `tests/support/mobile-mysql-concurrency.php`); its BC-7 starts and stops the disposable MySQL container outside the script. `references/managed-probe-worktrees.md` 49-56 and 116-125: the boundary is macOS-only, owns foreground children, excludes detached services from its cleanup and forbids synthetic test counters.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-05` — From the repository root: `python3 -B -c 'import json; from pathlib import Path; from tools import probe_runner as p; assert Path("tools/probe_runner.py").resolve() == Path(p.__file__).resolve(); row={"probe_id":"mysql-smoke","target_path":"tests/support/mobile-mysql-smoke.php","payload_old":"// old","payload_new":"// new","command":"bash ci/test-mobile-mysql-smoke.sh","predicted_reddened_tests":["mobile-mysql-smoke"],"scenario_identity":"mobile-mysql-smoke","scenario_count":6}; parsed=p.parse_spec_bytes(json.dumps({"probes":[row]}).encode(),"memory.json"); argv_reader=getattr(p,"scenario_command_argv",None); result_reader=getattr(p,"script_scenario_result",None); argv=p.command_argv(parsed.probes[0].command)[1] if argv_reader is None else argv_reader(parsed.probes[0])[1]; outcomes=None if result_reader is None else (result_reader(0,parsed.probes[0]),result_reader(1,parsed.probes[0])); print((tuple(parsed.errors), tuple((q.probe_id,getattr(q,"scenario_identity",None),getattr(q,"scenario_count",None),argv) for q in parsed.probes), outcomes))'`

Value at emission: At emission head `ee685d5f`: `((), (('mysql-smoke', None, None, ()),), None)`; after this card: `((), (('mysql-smoke', 'mobile-mysql-smoke', 6, (('bash', 'ci/test-mobile-mysql-smoke.sh'),)), ((0, 6, ()), (1, 6, ('mobile-mysql-smoke',))))`.

#### What to do

1. In `tools/probe_runner.py`, let a probe declare `scenario_identity` (a non-empty string) and `scenario_count` (a positive integer), both or neither; `parse_spec_bytes` refuses one without the other, a non-positive count, and either on a probe whose command is not a declared script.
2. Add `scenario_command_argv(probe)`, returning `(errors, argv)` like `command_argv`, that admits, for a probe declaring a scenario, exactly `bash <relative script path>`, `php` with only `-d key=value` options then a relative script path, or a relative path to an executable inside the checkout with its arguments (for example `vendor/bin/phpstan analyse --no-progress`), the program or script a regular, non-symlink file inside the managed checkout; generic `bash`, `bash -c`, other interpreter options, shell operators and undeclared commands refuse with the existing refusal shape.
3. Add `script_scenario_result(status, probe)`, returning `(status, count, reddened)`: the actual exit status, the declared count, and the declared identity as the reddened set for a non-zero status (empty for 0). Record it as a scenario result, never as a collected test count; a timeout, a launch error or a signal stays a refusal with no scenario result.
4. In `references/managed-probe-worktrees.md`, add one paragraph: a declared script probe; the services it needs are started and stopped by the orchestrator outside the managed child, and a detached service the script starts is outside the cleanup contract.
5. Add tests in `tests/test_probe_runner.py` (declared `bash`, `php` and in-checkout executable commands and their undeclared forms, `bash -c`, containment, schema errors, status 0 and non-zero, a static analyser's exit 1 recorded as reddened, the scenario result kept apart from test counts) and in `tests/test_managed_probe_entrypoint_contract.py` (a declared fixture script runs through the existing guarded worktree, timeout and process-group route).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`, `tests/test_managed_probe_entrypoint_contract.py`, `references/managed-probe-worktrees.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-05's reading prints `((), (('mysql-smoke', 'mobile-mysql-smoke', 6, (('bash', 'ci/test-mobile-mysql-smoke.sh'),)), ((0, 6, ()), (1, 6, ('mobile-mysql-smoke',))))` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the declared-script case fails against the guide's base.
- [ ] Generic `bash` and `bash -c` stay refused.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A script's exit status is not a count of completed scenarios; the declared count is scope only.
- A symlinked or escaping script path refuses.

#### Test scenarios
- **Unit:** `parse_spec_bytes`, `scenario_command_argv` and `script_scenario_result`.
- **Integration:** A managed probe over a declared fixture script.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: A declared dependency directory is copied into the scratch checkout

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-06`
**Severity/Priority:** medium
**Workstream:** P — PHP probes and dependency transport
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_managed_probe_entrypoint_contract` 137.4 s, `tests.test_scratch_workspace_contract` 131.5 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`references/scratch_workspace.py`: declared overlays are checked for duplicates and prefix collisions (3626-3635); `_snapshot_declared_overlays` snapshots missing paths, symlinks and regular files and refuses a directory (2758-2765, 2823-2849); `_OverlaySnapshot` is leaf-shaped (742-752); `_copy_overlay_snapshot` materializes a file or a symlink (2367-2395); the reset removes leaves (4235-4264); the capacity estimate and post-allocation check (2907-2916, 3818-4020, 4138-4166); exact cleanup and stale recovery (1783-1875, 1927-2007); the child sandbox denies file cloning (156-171); `--overlay` help (6584-6600). The SPA cycle's `lib/vendor` is ignored (`/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web/.gitignore`), and its Composer autoload derives its base directory from `__DIR__` (`lib/vendor/composer/autoload_real.php`), so only a real copy inside the scratch checkout makes the mutated scratch code the code that runs.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-06` — From the repository root: `python3 -B -c 'from pathlib import Path; from tempfile import TemporaryDirectory; from references import scratch_workspace as s; assert Path("references/scratch_workspace.py").resolve() == Path(s.__file__).resolve(); exec("with TemporaryDirectory() as d:\n root=Path(d)/\"source\"\n file=root/\"lib\"/\"vendor\"/\"composer\"/\"autoload_real.php\"\n file.parent.mkdir(parents=True)\n file.write_bytes(b\"x\")\n try:\n  snapshots, estimate=s._snapshot_declared_overlays(root,(Path(\"lib/vendor\"),),Path(d))\n except s.ScratchWorkspaceSafetyError as error:\n  print((type(error).__name__,))\n else:\n  print((tuple((item.relative.as_posix(),item.kind) for item in snapshots),estimate.logical_bytes >= 1))")'`

Value at emission: At emission head `ee685d5f`: `('ScratchWorkspaceSafetyError',)`; after this card: `((('lib/vendor', 'directory-tree'),), True)`.

#### What to do

1. In `references/scratch_workspace.py`, let `_snapshot_declared_overlays` take a declared directory as one `directory-tree` snapshot: an immutable manifest of its directories, regular files (bytes and mode) and relative symlinks whose targets stay inside the tree, taken before allocation; special files, absolute or escaping links, unreadable entries and a tree that changes during the snapshot refuse by name. The leaf kinds and the duplicate and prefix-collision rules stay.
2. Count every file's bytes and every directory and symlink entry in the capacity estimate before allocation; the post-allocation size check stays.
3. Make `_copy_overlay_snapshot` materialize the tree as independent copies under the same relative path in the scratch checkout, never a link to the source; the reset removes exactly the declared tree, and the existing exact cleanup and stale recovery remove it.
4. Update the `--overlay` help and `references/managed-probe-worktrees.md`: an overlay may be a declared dependency directory, copied in full and counted in full.
5. Add tests in `tests/test_scratch_workspace_contract.py` (a small tree's snapshot, byte and mode preservation, no link to the source, contained against escaping links, a source changed during the snapshot, a special file, the full estimate, the reset of exactly the declared tree; a test pinning the refusal of every directory overlay changes to pin the refusal of an unsafe tree) and in `tests/test_managed_probe_entrypoint_contract.py` (`--overlay lib/vendor` end to end, a capacity refusal before allocation, cleanup and stale recovery of the copied tree).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_managed_probe_entrypoint_contract.py`, `references/managed-probe-worktrees.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-06's reading prints `((('lib/vendor', 'directory-tree'),), True)` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the directory-tree case fails against the guide's base.
- [ ] The coverage floor of `references/scratch_workspace.py` (83) holds at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A dependency tree too large for the checkout's capacity refuses before allocation.
- A symlink inside the tree pointing outside it refuses; one pointing inside it is copied as a link.

#### Test scenarios
- **Unit:** `_snapshot_declared_overlays` and `_copy_overlay_snapshot` per tree shape.
- **Integration:** A managed probe with `--overlay lib/vendor`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: A native Codex workstream takes its calibrated retry

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-07`
**Severity/Priority:** medium
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_round_evidence` 224.6 s, `tests.test_workflow_codex` 212.7 s, `tests.test_codex_native_flow` 63.8 s, `tests.test_tier_honouring` 3.7 s, `tests.test_delegated_routing` 1.9 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`references/runtime-execution.md` grants a failed card one calibrated rung up; `standard/default` uses `standard/promoted` when calibrated (Luna max → Sol 6.1 ultra). `wave_driver.prepare` rejects `--routing-retries` for an agent outside the delegated set with `WAVE_DRIVER_RETRY` (`tools/wave_driver.py` 1347-1396); native preparation resolves only the initial pair (1445-1465, 1498-1517) and native calls carry no retry field (1697-1717); native declaration requires the initial pair (`tools/round_evidence.py` 3515-3529) and `codex_native.bind` verifies it (`tools/codex_native.py` 175-197); `codex_retry` (`tools/delegated_routing.py`) resolves rungs through `resolve_codex_pair` with the default CLI transport, which refuses a native capabilities catalogue, although `resolve_codex_pair` has a native branch (`tools/launch_preconditions.py` 653-708). `tests/test_workflow_codex.py` 1907-1912 pins the `WAVE_DRIVER_RETRY` text.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-07` — From the repository root: `python3 -B -c 'from pathlib import Path; from types import SimpleNamespace; from unittest.mock import patch; from tools import tier_honouring; from tools.delegated_routing import codex_retry; catalogue={"schema":"codex-native-capabilities-v1","models":{"gpt-6-luna":["low","max"],"gpt-6.1-sol":["high","ultra"]}}; previous=SimpleNamespace(model="gpt-6-luna",effort="max",cards=("IMPL-56","IMPL-57","IMPL-58")); patcher=patch.object(tier_honouring,"read_record",lambda *args:previous); patcher.start(); retry={"record":"prior.jsonl","reason":"targeted failure"}; exec("try:\n result=codex_retry(tier=\"standard\",profile=\"default\",cards=previous.cards,retry=retry,catalogue=catalogue)\nexcept ValueError as error:\n result=str(error)"); print(("tools/wave_driver.py","tools/delegated_routing.py",result)); patcher.stop()'`

Value at emission: At emission head `ee685d5f`: `('tools/wave_driver.py', 'tools/delegated_routing.py', "ROUTING_RETRY_INVALID: prior launch is not this card's starting rung")`; after this card: `('tools/wave_driver.py', 'tools/delegated_routing.py', ('standard', 'promoted', 'gpt-6.1-sol', 'ultra'))`.

#### What to do

1. In `tools/delegated_routing.py`, make `codex_retry` resolve each rung with `transport="native"` when the catalogue's `schema` is `codex-native-capabilities-v1`, and with the CLI transport otherwise; make `recheck_retry` do the same for a native call.
2. In `tools/wave_driver.py`, admit `--routing-retries` for a native agent: select the retry rung through `codex_retry` with the native catalogue, record its `routing_retry` on the native call and launch at the retry pair; keep `WAVE_DRIVER_RETRY` for an agent with neither a delegated nor a native route, narrowing its message to say so.
3. In `tools/round_evidence.py`'s native declaration and `tools/codex_native.py`'s `bind`, accept the retry pair when, and only when, the call carries a `routing_retry` that re-derives to it; every other pair mismatch still refuses.
4. In `references/codex-native-writer.md`, describe the native retry route: one calibrated step, the `routing_retry` record, the re-derivation at declaration, bind and tier honouring.
5. Add tests: native retry prepare, declaration and bind (`tests/test_codex_native_flow.py`, `tests/test_round_evidence.py`), transport-aware `codex_retry` (`tests/test_delegated_routing.py`), the narrowed refusal (`tests/test_workflow_codex.py`) and the native recheck (`tests/test_tier_honouring.py`).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/delegated_routing.py`, `tools/wave_driver.py`, `tools/round_evidence.py`, `tools/codex_native.py`, `references/codex-native-writer.md`, `tests/test_codex_native_flow.py`, `tests/test_round_evidence.py`, `tests/test_delegated_routing.py`, `tests/test_workflow_codex.py`, `tests/test_tier_honouring.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-07's reading prints `('tools/wave_driver.py', 'tools/delegated_routing.py', ('standard', 'promoted', 'gpt-6.1-sol', 'ultra'))` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the native retry case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A skipped rung, a second retry, a retry after the top rung and an unavailable native rung refuse.
- A failure caused by a plan or dependency defect goes back to the guide, not up a rung.

#### Test scenarios
- **Unit:** `codex_retry` and `recheck_retry` per transport.
- **Integration:** Native prepare, declaration, bind and tier honouring over one retried native workstream.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: A retry names exactly the predecessor's failed cards

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-08`
**Severity/Priority:** medium
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_round_evidence` 224.6 s, `tests.test_codex_wave` 131.4 s, `tests.test_codex_native_flow` 63.8 s, `tests.test_delegated_pipeline_integrity` 7.6 s, `tests.test_tier_honouring` 3.7 s, `tests.test_delegated_routing` 1.9 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`codex_retry` and Claude's `validate_request` (`tools/delegated_routing.py` 610-637, 772-803) require `set(previous.cards) == set(cards)`. Per-card evidence exists: the delegated executor's `IMPL-n: OK` and `IMPL-n: FAILED` lines are read by `workflow_codex._executor_result` and `completed()` returns `failed_cards` (`tools/workflow_codex.py` 465-536, 592-620); the generated writer report asks every writer for one status per card (`tools/wave_driver.py` 1119-1134); native bind reads the child's terminal event (`tools/codex_native.py` 279-304). The general repair selector `--cards` already narrows plan cards and native scope (`tools/wave_driver.py` 470-513, 671-688), and `merge_collections` refuses a duplicate owner (`tools/round_evidence.py` 4524-4565).

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-08` — From the repository root: `python3 -B -c 'from types import SimpleNamespace; from unittest.mock import patch; from tools import tier_honouring; from tools.delegated_routing import codex_retry; catalogue={"data":[{"model":"gpt-6-luna","supportedReasoningEfforts":[{"reasoningEffort":"max"}]},{"model":"gpt-6.1-sol","supportedReasoningEfforts":[{"reasoningEffort":"ultra"}]}],"nextCursor":None}; previous=SimpleNamespace(model="gpt-6-luna",effort="max",cards=("IMPL-56","IMPL-57","IMPL-58"),card_statuses={"IMPL-56":"OK","IMPL-57":"OK"}); patcher=patch.object(tier_honouring,"read_record",lambda *args:previous); patcher.start(); retry={"record":"prior.jsonl","reason":"targeted failure"}; exec("try:\n result=codex_retry(tier=\"standard\",profile=\"default\",cards=(\"IMPL-58\",),retry=retry,catalogue=catalogue)\nexcept ValueError as error:\n result=str(error)"); print(("tools/delegated_routing.py",result)); patcher.stop()'`

Value at emission: At emission head `ee685d5f`: `('tools/delegated_routing.py', "ROUTING_RETRY_INVALID: prior launch is not this card's starting rung")`; after this card: `('tools/delegated_routing.py', ('standard', 'promoted', 'gpt-6.1-sol', 'ultra'))`.

#### What to do

1. Make `tier_honouring.read_record` return the predecessor's per-card statuses from its own terminal report, read with the existing status reader of its route (the delegated executor's output through `workflow_codex`'s reader; a native child's final message), or none when that report is unreadable.
2. In `tools/delegated_routing.py`, let `codex_retry` and `validate_request` admit a retry whose cards are a strict non-empty subset of the predecessor's cards, each `FAILED` or unreported in a readable report; an equal set keeps today's behaviour; a reported `OK` card, a card outside the predecessor, and a subset over an unreadable report refuse by name.
3. Make tier honouring recheck the retry's own cards from its launch record, and let the predecessor's collection, holding its other cards' delivery, merge with the retry's under distinct writer owners; apply the same subset rule to `tools/codex_wave.py`'s CLI retry.
4. In `references/codex-native-writer.md`, state that a retry names exactly the failed or unreported cards.
5. Add tests: failed, OK, unreported and unknown cards (`tests/test_delegated_routing.py`), the status read and an unreadable report (`tests/test_delegated_pipeline_integrity.py`, `tests/test_tier_honouring.py`), a native and a CLI subset retry (`tests/test_codex_native_flow.py`, `tests/test_codex_wave.py`), and predecessor-plus-subset collection merge (`tests/test_round_evidence.py`).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/delegated_routing.py`, `tools/tier_honouring.py`, `tools/workflow_codex.py`, `tools/codex_wave.py`, `tools/codex_native.py`, `references/codex-native-writer.md`, `tests/test_delegated_routing.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_codex_native_flow.py`, `tests/test_codex_wave.py`, `tests/test_tier_honouring.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-08's reading prints `('tools/delegated_routing.py', ('standard', 'promoted', 'gpt-6.1-sol', 'ultra'))` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the subset case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- When every predecessor card failed, the retry names them all, which is the equal-set case.
- A reported `OK` card is never retried; an unreadable report is not an unreported card.

#### Test scenarios
- **Unit:** `codex_retry` and `validate_request` per card status.
- **Integration:** A predecessor plus a one-card retry collected and merged under distinct owners.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: Native bind writes the card metadata a retry reads

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-09`
**Severity/Priority:** low
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_codex_native_flow` 63.8 s, `tests.test_tier_honouring` 3.7 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`codex_native.bind` validates the binding and writes only the binding JSON to `call["record"]` (`tools/codex_native.py` 309-321); `tier_honouring._sidecar_description` reads the sibling `.meta.json` description and `read_record` derives the cards from it (`tools/tier_honouring.py` 436-475); `codex_retry` reads the predecessor through `read_record`. `tests/test_tier_honouring.py` 1307-1337 pins the malformed and non-object sidecar errors.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-09` — From the repository root: `python3 -B -c 'import atexit,json,tempfile; from pathlib import Path; from tools import codex_native; from tools.tier_honouring import _sidecar_description,cards_named; temp=tempfile.TemporaryDirectory(); atexit.register(temp.cleanup); d=Path(temp.name); child_dir=d/"children"; child_dir.mkdir(); root=d/"repo"; root.mkdir(); parent=d/"parent.jsonl"; caps=d/"capabilities.json"; record=d/"binding.json"; base="0"*40; cards=["IMPL-56","IMPL-57","IMPL-58"]; write=lambda p,rows:p.write_text("".join(json.dumps(row)+chr(10) for row in rows)); write(parent,[{"type":"session_meta","payload":{"id":"parent","cwd":str(root)}}]); caps.write_text(json.dumps({"schema":codex_native.SCHEMA,"tool":codex_native.TOOL,"selectors":["model","reasoning_effort"],"fork_turns":"none","evidence":"parent-call-and-child-rollout","parent_record":str(parent),"child_records":str(child_dir),"models":{"gpt-6-luna":["low","max"],"gpt-6.1-sol":["high","ultra"]}})); call={"agent":"Agent 1","runtime":"codex","transport":"native","catalogue":str(caps),"record":str(record),"writer_dispatch":{"base":base,"test_scope":{"cards":cards,"owned_files":["src.py"]}},"arguments":{"fork_turns":"none","model":"gpt-6-luna","reasoning_effort":"max","message":"work"},"launcher":{"tool":codex_native.TOOL,"parent_record":str(parent)}}; call["arguments"]["task_name"]=codex_native.task_name(call); declaration=d/"tier-resolution.json"; declaration.write_text(json.dumps({"declared_at":"2029-01-01T00:00:00+00:00","agents":[{"agent":"Agent 1","assigned_tier":"standard","start_profile":"default","declared_model":"gpt-6-luna","declared_effort":"max","native_call":call}]})); task="/root/"+call["arguments"]["task_name"]; parent_rows=codex_native.rows(parent); parent_rows.extend([{"type":"response_item","timestamp":"2030-01-01T00:00:01+00:00","payload":{"type":"function_call","namespace":"collaboration","name":"spawn_agent","call_id":"call-1","arguments":json.dumps(call["arguments"])}},{"type":"response_item","timestamp":"2030-01-01T00:00:02+00:00","payload":{"type":"function_call_output","call_id":"call-1","output":json.dumps({"task_name":task})}}]); write(parent,parent_rows); child=child_dir/"child.jsonl"; write(child,[{"type":"session_meta","payload":{"id":"child","parent_thread_id":"parent","git":{"commit_hash":base},"agent_path":task,"cwd":str(root)}},{"type":"event_msg","payload":{"type":"task_started","turn_id":"turn-1"}},{"type":"turn_context","timestamp":"2030-01-01T00:00:03+00:00","payload":{"model":"gpt-6-luna","effort":"max","cwd":str(root),"turn_id":"turn-1"}},{"type":"event_msg","payload":{"type":"task_complete","turn_id":"turn-1"}}]); codex_native.bind(declaration,"Agent 1",child); description=_sidecar_description(record); print(("tools/codex_native.py",description,cards_named(description) if description else ()))'`

Value at emission: At emission head `ee685d5f`: `('tools/codex_native.py', None, ())`; after this card: `('tools/codex_native.py', 'IMPL-56, IMPL-57, IMPL-58', ('IMPL-56', 'IMPL-57', 'IMPL-58'))`.

#### What to do

1. In `tools/codex_native.py`, after `bind`'s checks pass, write the sibling `.meta.json` whose `description` lists the declaration's admitted `writer_dispatch.test_scope.cards` (comma and space separated), creating both files exclusively and leaving neither when either write fails.
2. In `references/codex-native-writer.md`, state that bind writes that card metadata from the admitted scope.
3. Add tests: a valid bind writes the sidecar naming exactly the admitted cards, a failed bind writes neither file (`tests/test_codex_native_flow.py`), and `read_record` derives those cards with no hand-written sidecar (`tests/test_tier_honouring.py`).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/codex_native.py`, `references/codex-native-writer.md`, `tests/test_codex_native_flow.py`, `tests/test_tier_honouring.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-09's reading prints `('tools/codex_native.py', 'IMPL-56, IMPL-57, IMPL-58', ('IMPL-56', 'IMPL-57', 'IMPL-58'))` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the sidecar case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An empty admitted scope refuses; an existing sidecar is never overwritten.
- A shared-workspace native record gains no `worktreePath`.

#### Test scenarios
- **Unit:** `bind` with and without a writable sidecar.
- **Integration:** `tier_honouring.read_record` over a bound native record.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: `close-round` captures operator commits between waves and carries the union forward

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-10`
**Severity/Priority:** medium
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_wave_driver` 351.7 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`worker_terminal_record.validate_writer_provenance` takes the common origin of every receipt base and requires the tree change from it to the admitted head to equal the union of receipt paths; `round_evidence.merge_collections` refuses a duplicate owner; `launch-verify` merges repeated `--collection` inputs after checking that their integration heads form one ancestry chain (`tools/wave_driver.py` near 3370-3410). `round_evidence.capture` already records a cardless integration receipt for a clean checkout (`--integration-owner`). `close-round` captures only its own wave and its handover asks for every earlier `--collection` by hand (near 4545). Wave-qualified integration owners (`orchestrator:integration-wN`) exist since `7167b4cb`. The SPA cycle's evidence: `/private/tmp/spacz-initial64-report-publication-plan.md` (306 net paths against 304 receipt paths; acts `db2654dd` and `04d22144`).

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-10` — From the repository root: `python3 -c 'import subprocess,tempfile,pathlib;from tools import wave_driver as w;d=pathlib.Path(tempfile.mkdtemp());g=lambda *a:subprocess.run(["git","-C",str(d),"-c","user.name=t","-c","user.email=t@t","-c","commit.gpgsign=false",*a],check=True,capture_output=True,text=True).stdout.strip();g("init","-q");c=lambda n:(d.joinpath(n).write_text(n),g("add",n),g("commit","-qm",n),g("rev-parse","HEAD"))[3];a=c("wave1");b=c("act1");h=c("act2");f=getattr(w,"operator_act_commits",None);print("absent" if f is None else [(x["owner"]=="orchestrator:operator-act-"+x["commit"],x["expected_base"],x["paths"]) for x in f(d,a,h)]==[(True,a,["act1"]),(True,b,["act2"])])' tools/wave_driver.py`

Value at emission: At emission head `ee685d5f`: `absent`; after this card: `True`.

#### What to do

1. In `tools/wave_driver.py`, add `operator_act_commits(root, previous_head, base)`: the first-parent commits after `previous_head` up to and including `base`, oldest first, each a dict with `commit`, `expected_base` (its first parent), `owner` (`orchestrator:operator-act-<commit>`) and `paths` (its sorted changed paths); `previous_head` not an ancestor of `base` and a merge commit in the interval refuse by name.
2. Let `close-round` take repeatable `--collection <earlier wave's collect.json>`, check that their integration heads form one ancestry chain as `launch-verify` does, and take the latest as the previous admitted head; capture each operator-act commit with `round_evidence.py capture --expected-base <first parent> --integration-owner <owner>` in a temporary detached checkout at that commit, removed afterwards, and collect those captures into `operator-acts.json` beside the wave's `collect.json`, admitted at this wave's base. No earlier collection or no act writes no file.
3. Make the handover's `launch-verify` command list every `--collection` cumulatively: the earlier collections, `operator-acts.json` when written, then this wave's `collect.json`; drop the instruction to add them by hand.
4. In `references/implementation-report-authorship.md`, beside the wave-owner sentence, name the `orchestrator:operator-act-<commit>` owner and the receipt it carries.
5. Add tests in `tests/test_wave_driver.py`: discovery order, owners, bases and paths; refusals for a non-ancestor and a merge; `close-round` writing `operator-acts.json` and the cumulative command; a single-wave close unchanged; and `round_evidence.collection_reaches` over the merged earlier, operator-act and current collections passing provenance, refusing when the act collection is left out.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `references/implementation-report-authorship.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-10's reading prints `True` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the operator-act discovery case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An act that changes a path a later wave reverts still has its exact receipt; the validator judges the union.
- Historical collections are read, never rewritten.

#### Test scenarios
- **Unit:** `operator_act_commits` over a temporary repository.
- **Integration:** `close-round` with an earlier collection and two operator acts, then `launch-verify`'s merge over the cumulative list.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: Report measurement reads Git in one batch

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-11`
**Severity/Priority:** medium
**Workstream:** M — Report measurement reads Git once
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_review_evidence` 34.6 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`tools/review_evidence.py`: `_tracked_source_metrics` (317-328) runs `git ls-tree -r -z --name-only` and then `_blob` (`git show <commit>:<path>`, 110-111) per tracked source; `measure` (331-362) also reads each changed source through `_blob`; `_blob_identity` (114-121) adds a `git rev-parse` per path; `validate_record` (385 onward) recomputes `measure` to compare. `tests/test_report_content_contract.py` imports the module. The SPA measurement `/private/tmp/spacz-final-diff-measurement.json`: 364 changed paths, 237 changed sources, a repository distribution of 5,887 source files.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-11` — From the repository root: `python3 -c 'import subprocess as s,tempfile,pathlib;from unittest import mock;from tools import review_evidence as r;exec("def repo(n):\n d=pathlib.Path(tempfile.mkdtemp())\n g=lambda *a:s.run([\"git\",\"-C\",str(d),\"-c\",\"user.name=t\",\"-c\",\"user.email=t@t\",\"-c\",\"commit.gpgsign=false\",*a],check=True,capture_output=True,text=True).stdout.strip()\n g(\"init\",\"-q\")\n for i in range(n): d.joinpath(\"m%d.py\" % i).write_text(\"x = %d\\n\" % i)\n g(\"add\",\"-A\")\n g(\"commit\",\"-qm\",\"base\")\n base=g(\"rev-parse\",\"HEAD\")\n d.joinpath(\"m0.py\").write_text(\"x = -1\\n\")\n g(\"commit\",\"-qam\",\"head\")\n return d,base,g(\"rev-parse\",\"HEAD\")\ndef calls(n):\n d,b,h=repo(n)\n seen=[]\n class P(s.Popen):\n  def __init__(self,*a,**k):\n   seen.append(1)\n   super().__init__(*a,**k)\n with mock.patch.object(s,\"Popen\",P):\n  r.measure(d,b,h)\n return len(seen)\nprint(calls(4) == calls(24))")' tools/review_evidence.py`

Value at emission: At emission head `ee685d5f`: `False`; after this card: `True`.

#### What to do

1. In `tools/review_evidence.py`, read the head's tree once with `git ls-tree -r -z <head>` (mode, type, object ID, path; gitlinks skipped as today) and every needed blob — the tracked sources and the changed sources — through one `git cat-file --batch` process fed their object IDs; `_blob_identity` takes the object ID from the same tree read instead of a `rev-parse` per path.
2. Keep the measurement byte-identical: the same keys, order and values for the same base and head.
3. Add tests in `tests/test_review_evidence.py`: the process count `measure` starts is the same for 4 and 24 tracked sources; the measurement equals the per-path implementation's on a fixture with a path holding spaces, a non-UTF-8 name, a symlink and a deleted source; a `cat-file` failure refuses with the existing error.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/review_evidence.py`, `tests/test_review_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-11's reading prints `True` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the process-count case fails against the guide's base.
- [ ] `tests.test_report_content_contract` passes unchanged at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A blob the batch cannot read refuses; it never yields an empty file.
- Symlinks and gitlinks keep today's treatment.

#### Test scenarios
- **Unit:** `measure` process count and measurement identity.
- **Integration:** `build` then `validate_record` over a fixture repository.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: A staged guide with a cut guide-time reading is refused

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-12`
**Severity/Priority:** low
**Workstream:** R — Report and guide readers
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_runtime_execution_contract` 137.3 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`tools/wave_driver.py` `guide_readings` (3435-3462) takes each card's `#### Reading at guide time` line (`READING_BLOCK`, `READING_LEAD`, 3328-3333) and closes the command at the first backtick run equal to its opening one, so a single-backtick command that itself holds backticks is cut. `references/finding_guard.py` `_ROLE_GATES` runs `tests.test_runtime_execution_contract` for a staged guide (`GateId.RUNTIME_READER`); its guide readers already read a card's `Reading at guide time` subsection (near 2247). The SPA guide's IMPL-62 reading (`/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web/docs/impl-guides/code-review-report-v1-impl-guide-20261008-2225.md` line 4499) was committed cut inside a shell quote (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/spacz_web-code-review-v1-20261008/runs/attempt1-wave11/impl62-actual-reader-evidence.json`).

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-12` — From the repository root: `python3 -c 'from tests import test_runtime_execution_contract as t;b=chr(96);q=chr(39);n=chr(10);e=chr(8212);card=lambda i,c:"### IMPL-"+i+": card"+n+n+"#### Reading at guide time"+n+n+b+"docs/audits/a.md#OP-0"+i+b+" "+e+" From the repository root: "+b+c+b+n+n;g=card("1","python3 -c "+q+"print(1)"+q)+card("2","python3 -c "+q+"print("+b+"x"+b+")"+q);f=getattr(t,"cut_reading_cards",None);print("absent" if f is None else f(g))' tests/test_runtime_execution_contract.py`

Value at emission: At emission head `ee685d5f`: `absent`; after this card: `['IMPL-2']`.

#### What to do

1. In `tests/test_runtime_execution_contract.py`, add `cut_reading_cards(guide_text)`: the card IDs, in guide order and spelled as `round_evidence.card_sections` normalises them, whose command readings from `tools.wave_driver.guide_readings` (imported inside the function) `shlex.split` refuses.
2. Add a staged-artifact test that reads each staged guide subject the guide readers already select and fails naming every card `cut_reading_cards` returns, with the remedy: fence the command with a backtick run longer than any run inside it. Committed guides are not swept.
3. Add tests: a complete reading passes; a cut reading is named; a double-backtick fence around a command holding single backticks passes; a manual reading is ignored.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-12's reading prints `['IMPL-2']` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the cut-reading case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A command with an escaped quote that splits is complete.
- A guide without guide-time readings yields nothing.

#### Test scenarios
- **Unit:** `cut_reading_cards` per reading shape.
- **Integration:** The staged guide gate over a guide with one cut reading.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: The comment detector ignores comment markers inside string literals

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-13`
**Severity/Priority:** medium
**Workstream:** M — Report measurement reads Git once
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_review_evidence` 34.6 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`tools/review_evidence.py` `_approximate_metrics` (203-252) is the labelled line-prefix approximation every non-Python source takes (`source_metrics`, 255-273): a C-family line counts `//` and `/* … */`, PHP adds `#` line comments and keeps `#[` attributes as code, and its docstring already records why a hash-comment language reads no `/*` (a shell glob once swallowed a file). `"/*" in line` opens a block wherever it appears. The SPA cycle's observations (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/spacz_web-code-review-v1-20261008/runs/attempt1-wave11/comment-detector-observations-20261015/spacz-comment-detector-observations.md`, SHA-256 634daf02…) hold the exact `ecs.php` and `MigrationSchemaParityTest.php` fragments. No C-family file is tracked in this repository at or after the review-evidence rule commit `2c8dbf64`, so no committed report's recomputed measurement changes.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-13` — From the repository root: `python3 -c 'from tools import review_evidence as r;q=chr(39);n=chr(10);src=("<?php"+n+"$paths = [__DIR__ . "+q+"/lib/*/"+q+"];"+n+"/* a real block comment */"+n+"foo();"+n+"// a real line comment"+n+"bar();"+n).encode();m=r.source_metrics(src,"ecs.php");print((m["comment_lines"],m["code_lines"],m["longest_comment_block"]["lines"]))' tools/review_evidence.py`

Value at emission: At emission head `ee685d5f`: `(3, 3, 2)`; after this card: `(2, 4, 1)`.

#### What to do

1. In `tools/review_evidence.py` `_approximate_metrics`, scan each C-family or PHP line by character: track single-quoted, double-quoted and backtick strings with backslash escapes, count `//`, `/*` and PHP `#` (not `#[`) only outside a string, and inside a block only `*/`; a string left open at a line's end stays open on the next line.
2. Keep the hash-comment branch, Python tokenization, the `#[` attribute rule and the `line-prefix-approximation` parser label, and keep the docstring's record of why each rule exists, adding the string rule with the SPA measurement.
3. Add tests in `tests/test_review_evidence.py`: a quoted glob in single, double and backtick quotes; an escaped quote inside a string; a real block comment after a string on the same line; a multi-line string holding `/*`; `#` inside a PHP string; the SPA's two shapes reduced to fixtures; Python and shell measurement unchanged.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/review_evidence.py`, `tests/test_review_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-13's reading prints `(2, 4, 1)` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the quoted-glob case fails against the guide's base.
- [ ] `tests.test_report_content_contract` passes unchanged at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A `/*` inside a string followed by code is code.
- A block comment opened after a closed string on the same line closes normally.

#### Test scenarios
- **Unit:** `source_metrics` per string and comment shape.
- **Integration:** `measure` over a fixture repository holding the SPA's two shapes.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-14: The owned-files rule is pinned by an exact test

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-14`, `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261015-2031.md#IV-01`
**Severity/Priority:** low
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_delegated_pipeline_integrity` 7.6 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`tools/workflow_codex.py` `_owned_files_section` (633) renders the owned-files section of the integrator and fix briefs, ending with the rule sentence; `tests/test_delegated_pipeline_integrity.py` `StageBriefTests.test_integrator_and_fix_briefs_bind_every_command_to_worktree` (608) asserts `text.count(_owned_files_section(agent.files)) == 1` per writer brief and `0` for the launcher brief, and `test_owned_files_section_handles_backticks_spaces_and_empty_scope` pins the listing and the empty-scope sentence only. The 16.3.0 verification's VPROBE-32 deleted the rule from the helper and every test stayed green (IV-01, low).

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-14` — From the repository root: `d=$(mktemp -d ../iv01-reading.XXXXXX) && git clone -q --shared . "$d/r" && (cd "$d/r" && python3 -c "import pathlib;p=pathlib.Path('tools/workflow_codex.py');t=p.read_text();o='Report any change needed outside these files with its path and reason; ';n='never make it in this stage.';assert t.count(o)==1 and t.count(n)==1;p.write_text(t.replace(o,'').replace(n,''))" && python3 -c "import unittest;s=unittest.defaultTestLoader.loadTestsFromName('tests.test_delegated_pipeline_integrity');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(s);print(len(r.failures)+len(r.errors))"); s=$?; rm -rf "$d"; exit $s`

Value at emission: At emission head `ee685d5f`: `0`; after this card: `1`.

`docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261015-2031.md#IV-01` — From the repository root: `d=$(mktemp -d ../iv01-reading.XXXXXX) && git clone -q --shared . "$d/r" && (cd "$d/r" && python3 -c "import pathlib;p=pathlib.Path('tools/workflow_codex.py');t=p.read_text();o='Report any change needed outside these files with its path and reason; ';n='never make it in this stage.';assert t.count(o)==1 and t.count(n)==1;p.write_text(t.replace(o,'').replace(n,''))" && python3 -c "import unittest;s=unittest.defaultTestLoader.loadTestsFromName('tests.test_delegated_pipeline_integrity');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(s);print(len(r.failures)+len(r.errors))"); s=$?; rm -rf "$d"; exit $s`

Value at emission: At `664371aa`: `0`; at this guide's head `fad2687d`: `0`; after this card: `1`.

#### What to do

1. In `tests/test_delegated_pipeline_integrity.py`, add one test that compares `_owned_files_section` for a fixed list of two paths (one holding a space) with its exact expected text, the listing and the rule sentence included, by `assertEqual` (an exact value, not a prose-presence assertion).
2. Keep the briefs' single-occurrence checks and the launcher's zero count; change no production code.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_delegated_pipeline_integrity.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-14's reading prints `1` at the round's result commit.
- [ ] The new test passes at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A reworded rule sentence fails the new test.
- The empty-scope sentence keeps its own test.

#### Test scenarios
- **Unit:** `_owned_files_section` exact text.
- **Integration:** The integrator and fix briefs over a two-path agent.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: Sequential delivery is proven commit by commit

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-15`
**Severity/Priority:** medium
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_round_evidence` 224.6 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`tools/round_evidence.py` `_writer_precedes` (4380-4423) proves an earlier writer delivered before a later writer's base by ancestry (`final_head` an ancestor of the later base) or by exactly one commit on `--ancestry-path base..next_base` whose single-commit delta equals the writer's whole delta; `collection_card_coverage` (4426-4494) refuses a card two writers deliver without that proof. `close` cherry-picks a writer's commits one by one. Measured read-only in the SPA repository: the earlier IMPL-43 writer (base `1ab4ea2a`, head `5a19055f`) made four commits, and each has exactly one commit on the ancestry path to the later writer's base `e7ff22fb` whose `git diff-tree -r --raw` delta is identical (76, 8, 6 and 12 paths). `git patch-id --stable` alone is not enough: it ignores whitespace and mode changes, which the SPA cycle's candidate fixtures show (`/private/tmp/spacz-sequential-proof-candidate.patch`, `/private/tmp/spacz-sequential-proof-candidate-tests.py`, `/private/tmp/spacz-sequential-proof-candidate-note.md`, a consumer's review-only proposal at the 16.2.0 base, read as data).

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-15` — From the repository root: `python3 -c 'import subprocess,tempfile,pathlib;from tools import round_evidence as e;d=pathlib.Path(tempfile.mkdtemp());g=lambda *a:subprocess.run(["git","-C",str(d),"-c","user.name=t","-c","user.email=t@t","-c","commit.gpgsign=false",*a],check=True,capture_output=True,text=True).stdout.strip();w=lambda n:(d.joinpath(n).write_text(n),g("add",n),g("commit","-qm",n));g("init","-q","-b","main");w("base");b=g("rev-parse","HEAD");g("checkout","-qb","writer");w("card-commit-1");w("card-commit-2");h=g("rev-parse","HEAD");g("checkout","-q","main");w("other-writer");g("cherry-pick",b+".."+h);n=g("rev-parse","HEAD");print(e._writer_precedes(d,{"expected_base":b,"final_head":h},{"expected_base":n}))' tools/round_evidence.py`

Value at emission: At emission head `ee685d5f`: `False`; after this card: `True`.

#### What to do

1. In `tools/round_evidence.py` `_writer_precedes`, after the ancestry and single-squash proofs, accept a per-commit verbatim delivery: every non-empty commit of the earlier writer's own `base..final_head` has exactly one commit on `--ancestry-path base..next_base` whose single-parent delta equals it exactly through the module's existing `delta` (paths, modes and blob IDs), the matches in the writer's order and no path commit matching two writer commits; a merge commit on the writer's side refuses.
2. Keep both existing proofs and every refusal; a pick edited in content, whitespace or mode, a commit picked twice and picks out of order still refuse.
3. Add tests in `tests/test_round_evidence.py`: a two-commit writer picked commit by commit with another writer's commit between (passes, fails against the guide's base); a pick whose only change is trailing whitespace and one whose only change is the file mode (both refuse although `git patch-id --stable` matches); a commit picked twice; picks out of order; the existing squash case unchanged; `collection_card_coverage` over two writers delivering one card after such a pick.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-15's reading prints `True` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the per-commit case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A writer whose only commit is empty proves nothing by patch-id.
- A pick resolved with an edit refuses; the receipt is never rewritten.

#### Test scenarios
- **Unit:** `_writer_precedes` per delivery shape.
- **Integration:** `collection_card_coverage` over a repair writer re-delivering a card after a per-commit pick.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-16: The integration lane sees both sides of a rename

**Source:** `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-16`, `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261016-0410.md#IV-01`
**Severity/Priority:** low
**Workstream:** A — The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5324 tests in 1940.4s across 107 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5d75dd2250edb7be01b8e2f00637b14d9b234ea7` (log SHA-256 `78c70aefaf726b55716b562f949363fe04fa9937eff0f2b87bc0a98f81654675`), the 16.3.0 extended round's official gate; the tree at the guide's base differs from it only in 16.3.0's lifecycle and release documents. Modules: `tests.test_wave_driver` 351.7 s; seconds from the 16.3.0 extended round's official gate at `5d75dd22`, retained only to size the run.

#### Context

`tools/wave_driver.py`'s `integration-lane` step (near 4109) runs `git diff --name-only <base>..<final head> --` and hands the lines to `run_integration_lane`, which calls `concurrent_test_run.integration_modules`; since 16.3.0's repair a deleted `.py` path selects its importers. Git's default rename detection reports a renamed module once, under its new path. The 16.3.0 verification's IV-01 (low) measured the miss with `CloseRoundTests`' deleted-module fixture renamed instead of deleted.

#### Reading at guide time

`docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#OP-16` — From the repository root: `python3 -c 'import subprocess,tempfile,pathlib;from tools import wave_driver as w;d=pathlib.Path(tempfile.mkdtemp());g=lambda *a:subprocess.run(["git","-C",str(d),"-c","user.name=t","-c","user.email=t@t","-c","commit.gpgsign=false",*a],check=True,capture_output=True,text=True).stdout.strip();g("init","-q");d.joinpath("pkg").mkdir();d.joinpath("pkg","old.py").write_text("x = 1\n");g("add","-A");g("commit","-qm","a");b=g("rev-parse","HEAD");g("mv","pkg/old.py","pkg/new.py");g("commit","-qm","b");h=g("rev-parse","HEAD");f=getattr(w,"lane_inventory",None);print("absent" if f is None else f(d,b,h))' tools/wave_driver.py`

Value at emission: At emission head `ee685d5f`: `absent`; after this card: `['pkg/new.py', 'pkg/old.py']`.

`docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261016-0410.md#IV-01` — From the repository root: `python3 -c 'import sys;sys.path.insert(0,".");from types import SimpleNamespace as N;from unittest.mock import patch;import tests.test_wave_driver as m;from tools import concurrent_test_run as r;c=m.CloseRoundTests("test_close_round_runs_the_lane_and_full_gate_for_a_deleted_python_module");c.setUp();m.git(c.root,"mv","--","src/deleted.py","src/renamed.py");m.git(c.root,"commit","--quiet","--message","rename module");sel=[];c.run_integration_lane.side_effect=c.real_run_integration_lane;p=[patch.object(r,"run_modules",side_effect=lambda root,modules,**k:(sel.append(list(modules)),[N(module=x,ok=True) for x in modules])[1]),patch.object(r,"report"),patch.object(r.host_gate_lock,"call",side_effect=lambda n,run:run())];[x.start() for x in p];code,res,err=c.close_round("--final");[x.stop() for x in p];c.doCleanups();print("status="+str(res.get("status"))+";consumer-selected="+str(bool(sel) and "tests.test_deleted_consumer" in sel[0]))'`

Value at emission: At `c6c25941`: `status=ok;consumer-selected=False`; at this guide's head `fad2687d`: `status=ok;consumer-selected=False`; after this card: `status=ok;consumer-selected=True`.

#### What to do

1. In `tools/wave_driver.py`, add `lane_inventory(root, base, head)` returning the sorted changed paths of `git diff --no-renames --name-only <base>..<head> --` (refusing a non-zero exit as the step does today), and use it in the `integration-lane` step.
2. Add tests in `tests/test_wave_driver.py`: `lane_inventory` over a rename returns both paths; the real `close-round --final` plan over a wave renaming a module a test still imports selects that test (the IV-01 fixture shape).

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-16's reading prints `['pkg/new.py', 'pkg/old.py']` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the rename case fails against the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A copy is listed once, as an added path.
- A rename of a non-Python path adds nothing to the selection.

#### Test scenarios
- **Unit:** `lane_inventory` over a rename.
- **Integration:** `close-round --final` over a renamed module a test imports.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. The writers run through the delegated Codex pipeline under the operator's executor act `docs/audits/operator-decisions-20261014-1844-codex-delegation.md#X-01` (economy and standard).

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: The wave driver component: Codex judgment floor, shared close, native retry and inter-wave receipts** — IMPL-1, IMPL-2, IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-14, IMPL-15, IMPL-16 — files: `references/runtime-execution.md`, `tests/test_launch_preconditions.py`, `tests/test_protected_runtime_record.py`, `tests/test_protected_codex_flow.py`, `tests/test_implementation_authorship.py`, `tests/test_terminal_owner.py`, `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tools/delegated_routing.py`, `tools/round_evidence.py`, `tools/codex_native.py`, `references/codex-native-writer.md`, `tests/test_codex_native_flow.py`, `tests/test_round_evidence.py`, `tests/test_delegated_routing.py`, `tests/test_workflow_codex.py`, `tests/test_tier_honouring.py`, `tools/tier_honouring.py`, `tools/workflow_codex.py`, `tools/codex_wave.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_codex_wave.py`, `references/implementation-report-authorship.md` — complexity: XL — reasoning: standard
- **Agent 2 — Workstream M: Report measurement reads Git once** — IMPL-11, IMPL-13 — files: `tools/review_evidence.py`, `tests/test_review_evidence.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream P: PHP probes and dependency transport** — IMPL-3, IMPL-5, IMPL-6 — files: `tools/probe_runner.py`, `tests/test_probe_runner.py`, `tests/test_managed_probe_entrypoint_contract.py`, `references/managed-probe-worktrees.md`, `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py` — complexity: L — reasoning: standard

### Guide execution wave 2 (single agent)
- **Agent 4 — Workstream R: Report and guide readers** — IMPL-4, IMPL-12 — files: `tests/test_runtime_execution_contract.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 14 | XL | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 2 | S | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md`
- Scope: `docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10,OP-11,OP-12,OP-13,OP-14,OP-15,OP-16}`, `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261015-2031.md#IV-01`, `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431-verify-report-20261016-0410.md#IV-01`
- State: `planned`
- Evidence: `fad2687d020c39d960ca3281441d1b749b2b1ab3`; each reading re-run at that commit reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504.md`
