# Implementation guide — delivery speed and quality

**Toolkit version:** 16.2.0
**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md`
**Generated:** 2026-10-15 00:17:00
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz delegated this round's selection on 2026-10-14 (`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md`, E-01) and fixed its scope with his codes: G13 and L5 on the Claude route only (D1-B) with G13 at `standard` (D2-A), the consumer final close in (D3-A), the Codex CLI parity gaps to round 16.4.0 (D7-B) and the PHPUnit probes to a round of their own (D8-C). Every finding is new to a card. One open finding of the 16.2.0 verification is carded as well: `docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831-verify-report-20261014-2305.md#IV-01` (low, `Reach: none`), a second source of IMPL-4, instead of the triage's default `rejected`: its trigger is an edit to the final `close-round` handover, which is that card's own change, so in this round the regression it guards against is reachable. Attempted cycles: 0 for every subject. Nothing is proposed as `rejected`, `discharged` or `landed`. Every card runs at `standard`: each is a bounded repair of, or addition to, an existing command or reader, and none repeats after a `failed` outcome.

The single wave is derived, not chosen: `cross_owner_import_relation_defects` over this plan reports no defect. Agent 2's tests live in the new `tests/test_delegated_pipeline_integrity.py` because `tests/test_workflow_codex.py` and `tests/test_delegated_routing.py` import `tools/wave_driver.py`, which Agent 1 owns, at module scope; any later card on `tools/probe_runner.py` joins Agent 3, whose `tests/test_falsifiable_card_contract.py` imports it at module scope.

Context budget: `outcome-review/SKILL.md` grows (IMPL-11); its invocation is far under the delivery family's maximum (`start-impl`), so no family maximum moves. `references/runtime-execution.md` keeps its byte count: the delivery family's 1.10 floor leaves it 440 B. The orchestrator re-records the context figures once, at the final integration.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-01` | `wave_driver.py close-round --final`'s `readings` step through `guide_readings`; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-02` | `wave_driver.py prepare --decisions` through `read_decisions` and `decision_lines`; IMPL-2, Agent 1 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-03` | `wave_driver.py close`, `close-round` and `launch-verify` through `close()` and `StepLog.command`; IMPL-3, Agent 1 | OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-04` | `wave_driver.py close-round --final` in a consumer repository; IMPL-4, Agent 1 | OP-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05` | the orchestrator following `round_close.py resume`'s closing-outcome next action (OP-07) through `wave_driver.py launch-outcome`; IMPL-5, Agent 1 | OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-06` | `wave_driver.py launch-verify`, whose envelope `protected_runtime_record.py --preflight` and admission judge; IMPL-6, Agent 1 | OP-06 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-07` | `round_close.py resume`, read by the orchestrator after a clean verification; IMPL-7, Agent 1 | OP-07 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-08` | `wave_driver.py close` through `workflow_codex.close_receipts`, and the generated delegated pipeline; IMPL-8, Agent 2 | OP-08 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-09` | `wave_driver.py close` through `workflow_codex.close_receipts` and `_close_agent`; IMPL-9, Agent 2 | OP-09 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-10` | `wave_driver.py prepare` for a delegated agent through `workflow_codex.stages`; IMPL-10, Agent 2 | OP-10 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-11` | the outcome owner running `/outcome-review` Step 6; IMPL-11, Agent 3 | OP-11 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-12` | `lifecycle_gate_dispatch.py --execute` on a staged source report in a consumer repository; IMPL-12, Agent 3 | OP-12 reading | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831-verify-report-20261014-2305.md#IV-01` | the final `close-round` handover's printed `launch-verify` command, run by the orchestrator; IMPL-4, Agent 1 | IV-01 reading | Orchestrator integrator |

## Cards

### IMPL-1: Close-round readings accept both reading forms the card template admits

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — Wave close and launch
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 272.5 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`READING_COMMAND` in `tools/wave_driver.py` is `^`[^`]+` — From the repository root: `([^`]+)`\s*$`: it admits only a command introduced by `From the repository root:`, holding no backtick, ending its line. `guide_readings` applies it to each card, and `close-round --final`'s `readings` step refuses a selected card with no command. `impl-guide/SKILL.md` (`#### Reading at guide time`) tells a card to copy the source's `Read how` cell verbatim, and `references/review-lifecycle.md` lets that cell carry a `proxy:` and `negative control:` tail after the command or name a manual observation. A cell written `Read how: …` (Litoralul) or carrying a tail (six of this toolkit's own 16.2.0 readings) is never measured.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-01` — From the repository root: `python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tools.wave_driver import guide_readings;assert guide_readings.__code__.co_filename.endswith('tools/wave_driver.py');print(len(guide_readings(pathlib.Path('docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831.md').read_text())))"`

Value at emission: At emission head `4a10f9c9`: `11`; after this card: `17`.

#### What to do

1. In `tools/wave_driver.py`, replace `READING_COMMAND`'s single pattern with a parser of each card's reading lines: the command is the first code span after `From the repository root:` or `Read how:`; a code span opened by a run of N backticks closes only at a run of exactly N (CommonMark), so a command may hold a backtick; whatever follows the closing run (a `— proxy: …` or `negative control: …` tail, a `;`) is never part of the command.
2. A reading that names a manual observation (no command code span after either lead) is returned as manual and never passed to `shlex.split`; the `readings` step records it as `manual — <its text>` with no execution.
3. Keep the refusal for a selected card with neither a command nor a manual reading, naming the card.
4. In `tests/test_wave_driver.py`, add `guide_readings` cases for both leads, a double-backtick span holding a backtick, a proxy tail, two readings in one card and a manual observation, plus a close-round `readings` case over a guide written only in the `Read how:` form.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `17` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the `Read how:` close-round case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A command code span with a longer delimiter, and a tail after it.
- A manual observation is recorded, never executed; a card with no reading still refuses by name.

#### Test scenarios
- **Unit:** `guide_readings` over each accepted form.
- **Integration:** `close-round --final`'s `readings` step over a `Read how:` guide.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: `prepare --decisions` keys are read in card identity

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-02`
**Severity/Priority:** low
**Workstream:** A — Wave close and launch
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 272.5 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`wave_driver.py prepare --cards` reaches `read_wave_agents`, which selects cards through `round_evidence.wave_card_subset` and so `tier_honouring.normalise_card` (`IMPL-09` is `IMPL-9`). `read_decisions` compares the raw JSON keys of `--decisions` with the plan's IDs and refuses `WAVE_DRIVER_DECISIONS: <key> is outside wave <n>`; `decision_lines` then looks the plan's IDs up in the returned lines.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-02` — From the repository root: `python3 -c "import sys,pathlib,types;sys.path.insert(0,'.');from tools.wave_driver import read_decisions;assert read_decisions.__code__.co_filename.endswith('tools/wave_driver.py');g=pathlib.Path('docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831.md').read_text();p=types.SimpleNamespace(read_bytes=lambda:b'{\"IMPL-09\":[\"approved\"]}');exec('try:\\n d=read_decisions(p,g,1,None);print(d.lines)\\nexcept Exception as e:print(str(e))')"`

Value at emission: At emission head `4a10f9c9`: `WAVE_DRIVER_DECISIONS: IMPL-09 is outside wave 1`; after this card: `{'IMPL-9': ('approved',)}`.

#### What to do

1. In `tools/wave_driver.py` `read_decisions`, normalise every key with `tier_honouring.normalise_card` before both membership checks, and return `Decisions.lines` keyed by the normalised ID, so `decision_lines` finds it.
2. Refuse two keys that normalise to one card with `WAVE_DRIVER_DECISIONS: <key> and <key> name one card`; keep the outside-wave and outside-selection refusals for genuinely absent cards.
3. In `tests/test_wave_driver.py`, add padded-key, alias-collision and outside-wave cases, and a `prepare` case whose brief carries the decision line for a card selected as `--cards IMPL-09`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints `{'IMPL-9': ('approved',)}` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the padded-key case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `IMPL-9` and `IMPL-09` together refuse.
- A card outside the wave still refuses with its own name.

#### Test scenarios
- **Unit:** `read_decisions` with padded, aliased and outside keys.
- **Integration:** `prepare --cards IMPL-09 --decisions` reaching the brief.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: A refused collection leaves no artifact

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-03`
**Severity/Priority:** low
**Workstream:** A — Wave close and launch
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 272.5 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`close()` in `tools/wave_driver.py` writes `collect.json` from the collect subprocess's stdout before reading its exit status, and `StepLog.command` writes every step artifact (`collect-final.json` in `launch-verify`) before checking success or parsing. The final handover names `collect.json` as a `--collection` input and `launch-verify`'s merge parses each collection as JSON. `tools/workflow_codex.py` `_publish` already publishes atomically.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-03` — From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from types import SimpleNamespace;from unittest.mock import patch;import tools.wave_driver as w;assert w.StepLog.command.__code__.co_filename.endswith('tools/wave_driver.py');log=w.StepLog.__new__(w.StepLog);log.directory=Path('virtual/close-round');log.steps=[];written=[];a=patch.object(w.subprocess,'run',return_value=SimpleNamespace(returncode=1,stdout='',stderr='refused'));b=patch.object(Path,'write_text',lambda self,*args,**kwargs:written.append(self.name) or None);c=patch.object(Path,'unlink',lambda self,*args,**kwargs:None);a.start();b.start();c.start();step,_=log.command('collect',['collect'],cwd=Path('.'),artifact=Path('virtual/collect-final.json'),parse=True);c.stop();b.stop();a.stop();print('present' if 'collect-final.json' in written else 'absent')"`

Value at emission: At emission head `4a10f9c9`: `present`; after this card: `absent`.

#### What to do

1. In `tools/wave_driver.py`, remove a stale `collect.json` before each collect attempt and publish it only after exit 0 and a valid JSON parse, through a temporary sibling and `os.replace`; on refusal the target stays absent and the temporary is removed.
2. Give `StepLog.command`'s artifacts the same success-only atomic publication (exit 0, and a valid parse when `parse=True`), so `collect-final.json` follows the same rule; the step record keeps the refused output for the handover.
3. In `tests/test_wave_driver.py`, add a `close()` refusal and rerun case asserting `collect.json` is absent, and `StepLog.command` cases for a non-zero exit and for invalid JSON asserting the artifact is absent.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `absent` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the `close()` refusal case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Non-zero exit with empty or partial stdout; exit 0 with invalid JSON.
- A stale artifact from an earlier run is removed before the attempt.

#### Test scenarios
- **Unit:** `StepLog.command` refusal paths.
- **Integration:** `close()` with a refusing collect, then a rerun.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: A consumer's final close runs its own gate and readings

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-04`, `docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831-verify-report-20261014-2305.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — Wave close and launch
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 272.5 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`close_round_plan` appends `CLOSE_ROUND_FINAL_STEPS` (`clone`, `full-gate`, `quality-gate`, `readings`) for `--final`; `full-gate` is `tools/concurrent_test_run.py` and `quality-gate` a generated script of this toolkit's commands, and `close`'s `context` and `install` substeps run `context_budget_rerecord.py apply` and `install.sh`. `round_evidence.py gate-run` already runs an exact target argv in a clean checkout and records it with its environment file (`references/full-measurements.md`). Operator decision D3-A puts this in 16.3.0.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-04` — From the repository root: `python3 -B -c "import inspect,tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;p=w.close_round_plan;kw={k:v for k,v in {'target_gate':('./check.sh',),'has_context_budget':False,'has_install':False}.items() if k in inspect.signature(p).parameters};print(p({'agents':[]},True,**kw))"`

Value at emission: At emission head `4a10f9c9`: `['retain', 'close', 'clone', 'full-gate', 'quality-gate', 'readings']`; after this card: `['retain', 'close', 'clone', 'target-gate', 'readings']`.

`docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831-verify-report-20261014-2305.md#IV-01` — From the repository root: `d=$(mktemp -d) && git clone -q --shared . "$d/r" && cd "$d/r" && python3 -c "import pathlib;p=pathlib.Path('tools/wave_driver.py');t=p.read_text();o='--integration-base {base} {handed}';assert t.count(o)==1;p.write_text(t.replace(o,'--integration-base {integrated} {handed}'))" && python3 -c "import unittest;s=unittest.defaultTestLoader.loadTestsFromName('tests.test_wave_driver');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(s);print(len(r.failures)+len(r.errors))"`

Value at emission: At `3ba0ba39`: `0`; after this card: at least `2` (the two tests this card adds redden on the reverted handover).

#### What to do

1. In `tools/wave_driver.py`, give `close-round` `--gate-command <argv>` (a `shlex` string), `--no-context-budget` and `--no-install`; `close_round_plan` takes `target_gate`, `has_context_budget` and `has_install`, and with a target gate its final steps are `clone`, `target-gate`, `readings`.
2. `target-gate` runs `round_evidence.py gate-run` with that argv in the final clone under the host gate lock and records its `full-gate-run-v1` record and environment file as `full-gate` does; a failing gate fails the close with its record.
3. `--no-context-budget` and `--no-install` record `close`'s `context` and `install` substeps as skipped with the reason `the target declares no context budget` and `the target declares no install`.
4. The final handover prints the gate argv, its exit status, record and environment file, and one row per reading with its command and exact output, and its next `launch-verify` command carries `--gate-environment` and `--required-readings`.
5. Without these options the toolkit's own final close is byte-identical. In `references/full-measurements.md`, add one paragraph on the target gate.
6. Add the two tests `IV-01` names to `tests/test_wave_driver.py`: a final `close-round` whose `next_command`, parsed with `wave_driver._parser().parse_known_args`, carries `--integration-base` equal to the run's launch-input base and not its integration head; and a real-tool single wave (an integration commit, a ledger row and a report) admitted at that printed base through `round_evidence.generate_round` and the admitted-state probe. Keep the source fragment `--integration-base {base} {handed}` exactly once in `tools/wave_driver.py`: `IV-01`'s reading reverts it.
7. In `tests/test_wave_driver.py`, add plan, target-gate (stubbed `gate-run`), skip-record, failing-gate and handover cases, keeping the default-mode assertions.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `references/full-measurements.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading prints `['retain', 'close', 'clone', 'target-gate', 'readings']` at the round's result commit.
- [ ] `IV-01`'s reading prints at least `2` at the round's result commit: both tests this card adds redden when the handover prints the integrated head.
- [ ] The new tests pass at the round's result commit, and the target-gate plan case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A shell-syntax gate is declared as `sh -c …`; the argv is never re-split by a shell.
- A failing target gate never produces a success handover; default mode is unchanged.

#### Test scenarios
- **Unit:** `close_round_plan` with and without a target gate.
- **Integration:** `close-round --final --gate-command … --no-context-budget --no-install` with stubbed steps.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: `launch-outcome` assembles a closing outcome owner's protected launch

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — Wave close and launch
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 272.5 s, `tests.test_report_preflight` 77.2 s, `tests.test_report_content_contract` 407.9 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`launch_verify` in `tools/wave_driver.py` runs eleven steps (`capture`, `collect`, `merge`, `readiness`, `before-verifier`, `launch-preconditions`, `admitted-state`, `preflight`, `launch-context`, `payload`, `dispatch-calls`) and writes the dispatch call a protected verifier is launched from. A closing outcome owner (`/outcome-review <source report> <verification report>`) has no such command; Litoralul built one by hand. `round_close.py` reads the ledger's observations (`_resume_observations`) and their first commits (`_historical_outcome_snapshots`) and refuses at replay an outcome report not committed after its observation. `report_preflight` binds `Protected admission` only under `## Verification moment`; the outcome template puts it under `## Review moment`. The staged closing-reuse corpus in `tests/test_report_content_contract.py` scans only `docs/audits/`. `references/runtime-execution.md` keeps its byte count: the delivery family's 1.10 floor leaves it 440 B.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-05` — From the repository root: `python3 -B -c "import tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;c=w._parser()._subparsers._group_actions[0].choices;f=getattr(w,'outcome_launch_plan',None);print(('launch-outcome' in c,'missing' if f is None else f()))"`

Value at emission: At emission head `4a10f9c9`: `(False, 'missing')`; after this card: `(True, ('observation', 'capture', 'collect', 'merge', 'launch-preconditions', 'admitted-state', 'preflight', 'launch-context', 'payload', 'dispatch-calls'))`.

#### What to do

1. In `tools/wave_driver.py`, add `outcome_launch_plan()` returning `('observation', 'capture', 'collect', 'merge', 'launch-preconditions', 'admitted-state', 'preflight', 'launch-context', 'payload', 'dispatch-calls')` and a `launch-outcome` subcommand running it with `launch-verify`'s helpers: `--source <report>`, `--verification <report>`, `--guide`, `--head`, `--ledger` (optional), `--model`, `--effort`, `--run-nonce`, `--target`, `--out`, and the same capture and collection inputs.
2. `observation`: with `--ledger`, refuse before any other step unless the ledger's latest `O(n)` is continuous, has an empty target subset and its row's first commit is an ancestor of `--head`; without a ledger, record it skipped as a standalone guide.
3. `launch-context`: instruction `/outcome-review <source> <verification>`, sources `[source, verification, guide]`, task class `outcome measurement`, `invocation_mode: closing`, `reasoning_tier` and `required_reasoning_tier` at the strongest `**Reasoning tier:**` of the verified cards and never below `standard/promoted`, phase `Outcome`, provenance `verification`; `dispatch-calls` as `launch-verify` writes them.
4. In `tools/report_preflight.py`, bind `Protected admission` under `## Review moment` for an outcome report, keeping the verification binder's errors byte-identical.
5. In `tests/test_report_content_contract.py`, widen the staged closing-reuse corpus to `docs/plumbrule/audits/` as well, never all of `docs/plumbrule/`.
6. Tests: in `tests/test_wave_driver.py` the plan, the refusal before any artifact for an absent, uncommitted or non-empty latest observation, and the context and dispatch fields; in `tests/test_report_preflight.py` the `## Review moment` binding; in `tests/test_report_content_contract.py` a `docs/plumbrule/audits/` report in the corpus.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-05's reading prints `(True, ('observation', 'capture', 'collect', 'merge', 'launch-preconditions', 'admitted-state', 'preflight', 'launch-context', 'payload', 'dispatch-calls'))` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the non-empty-observation refusal case fails against the code at the guide's base.
- [ ] `references/runtime-execution.md` keeps its byte count.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A verification report naming several guides refuses; the source tuple is unique and canonical.
- Replay still refuses an outcome report committed before its observation.

#### Test scenarios
- **Unit:** `outcome_launch_plan`, the observation precondition and the `## Review moment` binder.
- **Integration:** `launch-outcome` end to end with stubbed steps, writing the dispatch call.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: `launch-verify` carries the strongest judged tier into the protected envelope

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-06`
**Severity/Priority:** high
**Workstream:** A — Wave close and launch
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 272.5 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`launch_verify` builds the protected runtime preflight inventory and the launch context with model and effort only. `tools/protected_runtime_record.py` defaults the floor to `standard` when the envelope names no tier, and `references/runtime-execution.md` requires `reasoning_tier` and `required_reasoning_tier` at the strongest rung. For a committed report, `finding_guard.effective_attempted_cards` reads the attempted set from its Card results.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-06` — From the repository root: `python3 -B -c "import tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;w._parser();f=getattr(w,'judgment_tier_fields',None);g='### IMPL-1: base\n\n**Reasoning tier:** standard\n\n### IMPL-2: judged\n\n**Reasoning tier:** high\n';print('missing' if f is None else f(g,('IMPL-1','IMPL-2')))"`

Value at emission: At emission head `4a10f9c9`: `missing`; after this card: `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}`.

#### What to do

1. In `tools/wave_driver.py`, add `judgment_tier_fields(guide_text, cards)` returning `{'reasoning_tier': T, 'required_reasoning_tier': T}` for the strongest `**Reasoning tier:**` among `cards` in the judgment order the runtime uses; an unknown card or a missing or invalid tier raises.
2. `launch-verify` applies it to the report's effective attempted cards, never below `standard/promoted`, and writes both fields into the preflight `execution_context` and the launch context.
3. In `tests/test_wave_driver.py`, add cases: a `high` attempted card raises both envelopes' fields; a `high` card outside the attempted set does not; an all-`economy` set keeps the task-class minimum; a missing tier refuses.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-06's reading prints `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the `high`-attempted-card case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An unattempted high card never raises the floor.
- The minimum stays `standard/promoted`.

#### Test scenarios
- **Unit:** `judgment_tier_fields` over mixed tiers.
- **Integration:** `launch-verify`'s preflight inventory and launch context carrying both fields.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: `resume` at a clean verification names the owed closing outcome

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-07`
**Severity/Priority:** low
**Workstream:** A — Wave close and launch
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_round_close_outcome_resume` 89.2 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`resume_machine` in `tools/round_close.py` exposes `machine.outcomes.root_pending`, but its next-action expression handles pending roots only when `outcomes` is non-empty, so a clean chain with no outcome supplied falls through to the selective-repair action. The outcome skill takes `<source report> <verification report>`; resume already refuses an outcome report not committed after its observation.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-07` — From the repository root: `python3 -c 'import tempfile;from pathlib import Path;from tests.test_round_close_outcome_resume import OutcomeResumeFixture,git;from tools import round_close;assert Path("tools/round_close.py").is_file();tmp=tempfile.TemporaryDirectory();fixture=OutcomeResumeFixture(Path(tmp.name));(fixture.root/fixture.outcome).unlink();git(fixture.root,"add","--all","--");git(fixture.root,"commit","--quiet","--message","remove closing outcome");_,result=round_close.resume_machine(root=fixture.root,guide=fixture.guide,verification=fixture.verification,ledger=fixture.ledger,outcomes=());print(result["next_action"]);tmp.cleanup()'`

Value at emission: At emission head `4a10f9c9`: `same-guide selective repair; validate any measurement-correction supplement before admitting the attempt`; after this card: `after the committed post-verification O(n) observation, launch /outcome-review docs/audits/source.md docs/impl-guides/first-guide-verify-report-20260101-1100.md with wave_driver.py launch-outcome`.

#### What to do

1. In `tools/round_close.py` `resume_machine`, before the effect and repair branches, return for a `VERIFY_CLEAN` machine with pending roots: `after the committed post-verification O(n) observation, launch /outcome-review <first pending source> <verification head> with wave_driver.py launch-outcome`.
2. Keep the stop handling, the root order and the effect branch; an exhausted round budget never hides the owed outcome.
3. In `tests/test_round_close_outcome_resume.py`, add the clean-verification case with a committed observation and no outcome, and a two-root case naming the next pending root after the first outcome.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-07's reading prints `after the committed post-verification O(n) observation, launch /outcome-review docs/audits/source.md docs/impl-guides/first-guide-verify-report-20260101-1100.md with wave_driver.py launch-outcome` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the clean-verification case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Several roots: the first pending one is named.
- A dirty-card machine keeps its selective-repair action (`tests/test_round_close_2.py` pins it).

#### Test scenarios
- **Unit:** `resume_machine`'s next action at verify-clean.
- **Integration:** Resume over the fixture's committed history.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: An executor-declared failure starts the fix stage and needs a `Fixed-by` commit

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-08`
**Severity/Priority:** high
**Workstream:** B — Delegated pipeline integrity
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_delegated_pipeline_integrity` (new); seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

The delegated pipeline in `tools/workflow_codex.py` starts `fix` only on the integrator's `REMEASUREMENT=FAIL` line (the generated pipeline and `delegated_routing.stage_due` read it the same way). `completed()` validates the executor's final block but never parses its per-card `OK`/`FAILED` lines or its `Terminal state`, which the launcher brief in `tools/wave_driver.py` requires. Close admits a card on its `Executed-by` or `Fixed-by` trailer alone.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-08` — From the repository root: `python3 -c "import sys,json,hashlib;sys.path.insert(0,'.');from pathlib import Path;from unittest.mock import patch;import tools.workflow_codex as w;assert w.__file__.endswith('tools/workflow_codex.py');data=('CODEX-EXIT=0\nCODEX-MODEL=m\nCODEX-EFFORT=e\nCODEX-SANDBOX=workspace-write\nCODEX-USAGE='+json.dumps({'type':'turn.completed','usage':{}})+'\nCODEX-DELIVERY=[\"src/a.py\"]\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\nIMPL-15: FAILED\nTerminal state: blocked\nCODEX-FINAL-END\n').encode();spec={'prefix':'virtual/codex-A','model':'m','effort':'e','worktree':'virtual/worktree'};patch.object(Path,'is_file',return_value=True).start();patch.object(Path,'read_bytes',return_value=data).start();patch.object(Path,'read_text',return_value=hashlib.sha256(data).hexdigest()).start();receipt=w.completed(spec);print(receipt.get('failed_cards',[]));patch.stopall()"`

Value at emission: At emission head `4a10f9c9`: `[]`; after this card: `['IMPL-15']`.

#### What to do

1. In `tools/workflow_codex.py` `completed()`, parse exactly one `IMPL-n: OK` or `IMPL-n: FAILED` line per declared card and one `Terminal state: complete|blocked` from the executor's final block, returning `failed_cards` and `terminal_state`; a missing, duplicate or unknown status refuses.
2. The generated pipeline starts `fix` when the executor declared a failed card or `blocked`, whatever the integrator returns; `tools/delegated_routing.py` `stage_due` owes `fix` on the same condition, read from the retained executor record.
3. Close refuses an executor-failed card that has no `Fixed-by` commit, naming the card.
4. In the new `tests/test_delegated_pipeline_integrity.py` (import only `tools.workflow_codex`, `tools.delegated_routing` and test fixtures, never `tools.wave_driver` at module scope): parsing, the route with integrator `PASS`, `stage_due` parity and the close refusal.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/delegated_routing.py`, `tests/test_delegated_pipeline_integrity.py`
- New files: `tests/test_delegated_pipeline_integrity.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-08's reading prints `['IMPL-15']` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the integrator-`PASS`-still-fixes case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- All cards `OK` but `blocked` still starts `fix`.
- CR, CRLF and JavaScript line terminators read alike in the pipeline and in `stage_due`.

#### Test scenarios
- **Unit:** `completed()` status parsing.
- **Integration:** The generated route and `stage_due` over an executor failure with an integrator `PASS`; close's refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: Integration-table rows keep escaped pipes and refuse a wrong cell count by name

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-09`
**Severity/Priority:** medium
**Workstream:** B — Delegated pipeline integrity
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_delegated_pipeline_integrity` (new); seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`_table_rows` in `tools/workflow_codex.py` splits each line on every pipe and `_close_agent` keeps only seven-cell rows, so a pipe in a command cell, raw or backslash-escaped as GFM allows, drops the row silently. The integrator and fix briefs name the table header but no escaping rule.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-09` — From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');import tools.workflow_codex as w;assert w.__file__.endswith('tools/workflow_codex.py');p=chr(124);b=chr(92);row=lambda cells:p+p.join(cells)+p;a=row([' IMPL-1 ',' test ',' python3 -c print(1 '+b+p+' 2) ',' 0 ',' PASS ',' abc ',' def ']);c=row([' IMPL-1 ',' test ',' python3 -c print(1 ',' 2) ',' 0 ',' PASS ',' abc ',' def ']);r=w._table_rows(a)[0];exec('try:\\n s=len(w._table_rows(c)[0])\\nexcept ValueError as e:\\n s=str(e).split(chr(58))[0]');print([len(r),r[2]==('python3 -c print(1 '+p+' 2)'),s])"`

Value at emission: At emission head `4a10f9c9`: `[8, False, 8]`; after this card: `[7, True, 'DELEGATED_INTEGRATION_ROW']`.

#### What to do

1. In `tools/workflow_codex.py` `_table_rows`, split cells only on pipes not preceded by a backslash and turn a backslash-escaped pipe into a literal pipe inside the cell; refuse a row whose cell count is not seven with `DELEGATED_INTEGRATION_ROW: row N has M cells` (N counts table lines from 1).
2. Add one sentence to both briefs: escape a literal pipe inside a cell with a backslash. Keep every sentence `tests/test_workflow_codex.py` pins byte-identical.
3. In `tests/test_delegated_pipeline_integrity.py`, add an escaped-pipe row, a raw extra pipe refusal naming its row, and a valid table admitted unchanged.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_delegated_pipeline_integrity.py`
- New files: `tests/test_delegated_pipeline_integrity.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-09's reading prints `[7, True, 'DELEGATED_INTEGRATION_ROW']` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the escaped-pipe case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Header and separator rows stay admitted.
- An escaped pipe in any cell, not only the command.

#### Test scenarios
- **Unit:** `_table_rows` over escaped and raw pipes.
- **Integration:** `close_receipts` over a table holding an escaped command.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: Integrator and fix briefs keep every command in their own worktree

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-10`
**Severity/Priority:** medium
**Workstream:** B — Delegated pipeline integrity
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_delegated_pipeline_integrity` (new); seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`stages()` in `tools/workflow_codex.py` renders the integrator and fix briefs with "Assigned workspace: isolated executor worktree at `<worktree>` … never the primary checkout" and "using the project's admitted commit route". The Workflow tool resets a stage's shell to the orchestrator's checkout between commands, so a stage that commits without naming its worktree commits there (16.2.0: integrators C and D). Close already refuses table commits outside the worktree's base..HEAD.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-10` — From the repository root: `python3 -c "import sys,tempfile,pathlib;sys.path.insert(0,'.');from tests.test_wave_driver import LAUNCHABLE_GUIDE;from tests.claude_model_fixture import write_cache;from tools import claude_models,wave_driver,workflow_codex as w;assert w.__file__.endswith('tools/workflow_codex.py');d=pathlib.Path(tempfile.mkdtemp());wt=str(d/'worktrees'/'A');x=d/'codex-A';spec={'prefix':str(x),'stdin':str(x)+'.brief.txt','brief_source':str(x)+'.generated.txt','interpreter':sys.executable,'model':'gpt-6-luna','effort':'max','worktree':wt,'base':'0'*40,'guide':'guide.md'};s=w.stages(agent=wave_driver.read_wave_agents(LAUNCHABLE_GUIDE,1)[0],spec=spec,spec_path=pathlib.Path(str(x)+w.SPEC_SUFFIX),model_evidence=claude_models.capture(write_cache(d/'c.json')),toolkit=pathlib.Path('.').resolve());print([(r['role'],('cd '+wt+' && ') in pathlib.Path(r['brief']).read_text()) for r in s if r['role']!='launcher'])"` — proxy: the literal `cd <worktree> && ` prefix in each generated integrator and fix brief; negative control: the briefs `stages()` renders at the emission head, which mention the worktree path only as the assigned workspace -> `[('integrator', False), ('fix', False)]`

Value at emission: At emission head `4a10f9c9`: `[('integrator', False), ('fix', False)]`; after this card: `[('integrator', True), ('fix', True)]`.

#### What to do

1. In `tools/workflow_codex.py` `stages()`, add to the integrator and fix briefs: start every shell command with `cd <worktree> && `, because the Workflow tool resets the working directory between commands; pass `--root <worktree>` to any commit route; before each commit check that `git -C <worktree> rev-parse --show-toplevel` prints the worktree.
2. Keep every sentence `tests/test_workflow_codex.py` pins byte-identical; the launcher brief is unchanged.
3. In `tests/test_delegated_pipeline_integrity.py`, render `stages(..., write=True)` into a temporary run directory and assert both briefs carry the three rules for that worktree, and the launcher brief does not.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_delegated_pipeline_integrity.py`
- New files: `tests/test_delegated_pipeline_integrity.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-10's reading prints `[('integrator', True), ('fix', True)]` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the brief case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A worktree path with spaces is quoted.
- The brief digests change; `validate_stages` re-renders, so no stored digest goes stale.

#### Test scenarios
- **Unit:** `stages()` brief text.
- **Integration:** `validate_stages` over a freshly prepared call.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: Outcome review's Step 6 matches padded and unpadded card IDs

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-11`
**Severity/Priority:** medium
**Workstream:** C — Outcome review and consumer readers
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_outcome_review_achieved_contract` 4.6 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

Step 6 of `outcome-review/SKILL.md` ships a script that extracts card IDs from the plan's agent rows and from commit subjects (`%s` only) and compares them as written. `tools/tier_honouring.py` `normalise_card` maps `IMPL-07` to `IMPL-7`. `tests/test_outcome_review_achieved_contract.py` runs the shipped block against real Git histories (`SubjectOrSharedFileCollisionTests`).

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-11` — From the repository root: `python3 -c 'import tempfile;from pathlib import Path;from tests.test_outcome_review_achieved_contract import PackingCollisionRepo,PACKING_FIXTURE_GUIDE,extract_reading_block,run_reading_block;skill=Path("outcome-review/SKILL.md");plan=PACKING_FIXTURE_GUIDE.replace("IMPL-1 — files","IMPL-01 — files").replace("IMPL-2 — files","IMPL-02 — files");tmp=tempfile.TemporaryDirectory();repo=PackingCollisionRepo(Path(tmp.name)/"repo");guide=Path(tmp.name)/"guide.md";guide.write_text(plan,encoding="utf-8");repo.write("c.txt","after\n");head=repo.commit("fix [IMPL-1, IMPL-2]");result=run_reading_block(extract_reading_block(skill.read_text(encoding="utf-8")),guide,f"{repo.base}..{head}",cwd=repo.root);print(result.stdout.strip().splitlines()[0]);tmp.cleanup()'`

Value at emission: At emission head `4a10f9c9`: `0 collisions`; after this card: `1 collisions`.

#### What to do

1. In `outcome-review/SKILL.md` Step 6's script, normalise every ID from agent rows and subjects with `tools.tier_honouring.normalise_card` before building `pairs`, `owned` and `named`, and count distinct normalised IDs in `subject arm`; commit bodies stay out.
2. In `tests/test_outcome_review_achieved_contract.py` `SubjectOrSharedFileCollisionTests`, add the padded-plan, unpadded-subject case through the shipped block, and a subject naming both spellings of one card counting once.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-11's reading prints `1 collisions` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the padded-plan case fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Two agents listing aliases of one card make no self-pair.
- Same-agent sequential cards stay out of concurrent pairs.

#### Test scenarios
- **Unit:** The shipped block over a padded plan.
- **Integration:** The shipped block over a subject naming both spellings.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: The staged proxy reader reads a consumer's source report from the bound target

**Source:** `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-12`
**Severity/Priority:** medium
**Workstream:** C — Outcome review and consumer readers
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 5236 tests in 1823.6s across 106 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `4a10f9c9c3ba787515af475e76c97402b6dfc728` (log SHA-256 `4f1f67f6ccc2d55f776df7f0a11959fd1364a797c4ea335552a244677fc474aa`), the 16.2.0 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_falsifiable_card_contract` 21.4 s; seconds from the 16.2.0 release gate's own runner, retained only to size the run.

#### Context

`StagedSourceProxyReadingTests.staged_source_reports` in `tests/test_falsifiable_card_contract.py` checks `(ROOT / path).is_file()` and the test reads `(ROOT / path)`, so a report staged in a consumer repository is skipped. `tests/test_runtime_execution_contract.py` `artifact_target_root()` returns the dispatcher-bound target, and the staged IV reach reader in the same module already uses it.

#### Reading at guide time

`docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-12` — From the repository root: `python3 -c 'import tempfile,pathlib;from unittest.mock import patch;import tests.test_falsifiable_card_contract as m;import tests.test_runtime_execution_contract as r;assert pathlib.Path("tests/test_falsifiable_card_contract.py").is_file();t=pathlib.Path(tempfile.mkdtemp());p="docs/audits/operator-findings-20991231-2359-target-only.md";(t/p).parent.mkdir(parents=True);(t/p).write_text("# target-only\n",encoding="utf-8");patches=[patch.object(m,"staged_subject_paths",return_value=frozenset({p})),patch.object(r,"artifact_target_root",return_value=t),patch.object(m,"artifact_target_root",return_value=t,create=True)];[x.start() for x in patches];print(m.StagedSourceProxyReadingTests.staged_source_reports());patch.stopall()'`

Value at emission: At emission head `4a10f9c9`: `()`; after this card: `('docs/audits/operator-findings-20991231-2359-target-only.md',)`.

#### What to do

1. In `tests/test_falsifiable_card_contract.py`, make `staged_source_reports` resolve `artifact_target_root()` and use it for the existence check, and the proxy test read each report from that root; keep the audit-root and Markdown filters and `None` for no bound subject.
2. Add a target-only staged report case asserting the report is selected and its target text reaches `proxy_reading_defects`, keeping the no-subject and non-audit cases.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the final integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-12's reading prints `('docs/audits/operator-findings-20991231-2359-target-only.md',)` at the round's result commit.
- [ ] The new test passes at the round's result commit and fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A path present in both roots is read from the target.
- An absent target file is never read.

#### Test scenarios
- **Unit:** `staged_source_reports` with a mocked binding.
- **Integration:** The dispatcher's source-role plan still names this reader.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. The writers run through the delegated Codex pipeline under the operator's executor act `docs/audits/operator-decisions-20261014-1844-codex-delegation.md#X-01` (economy and standard).

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Wave close and launch** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `references/full-measurements.md`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_report_content_contract.py`, `tools/round_close.py`, `tests/test_round_close_outcome_resume.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: Delegated pipeline integrity** — IMPL-8, IMPL-9, IMPL-10 — files: `tools/workflow_codex.py`, `tools/delegated_routing.py`, `tests/test_delegated_pipeline_integrity.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: Outcome review and consumer readers** — IMPL-11, IMPL-12 — files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py`, `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 12 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md`, `docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831-verify-report-20261014-2305.md`
- Scope: `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10,OP-11,OP-12}`, `docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831-verify-report-20261014-2305.md#IV-01`
- State: `planned`
- Evidence: `694ffc8432552408a9c3a832836be83bae1e2c05`; each reading re-run at that commit reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017.md`
