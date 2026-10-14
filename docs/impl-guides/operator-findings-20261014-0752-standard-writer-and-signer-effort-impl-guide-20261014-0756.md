# Implementation guide — standard writer and report signer effort

**Toolkit version:** 16.0.0
**Source:** `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md`
**Generated:** 2026-10-14 07:56
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz decided on 2026-10-14 that standard-tier writers default to Sonnet 5.5 at `high` and the report signer runs at Opus 5.5 at `high` (`docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md`). Both findings are new (attempted cycles: 0) and both cards run at `standard`. They edit the same row of `references/runtime-execution.md`, so one agent carries both, IMPL-1 first. Nothing is proposed as `rejected`, `discharged` or `landed`. Two cards whose outcomes are all `implemented` give the report one author on the `standard/default` rung, which at the round's integrated tree is IMPL-1's own Sonnet 5.5 at `high`.

Context budget: `references/runtime-execution.md` is reached by review invocations of at most 191,378 B and delivery invocations of at most 237,714 B; the delivery family's 1.10 floor leaves about 467 B, so the two cards grow the file by at most 300 B. `references/implementation-report-authorship.md` is on no mandatory path. The orchestrator re-records the context figures once, at the final integration.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-01` | `wave_driver.py prepare` (`resolve_launch_pair`), the delegated pipeline's stage pairs and the single-author `report-route`; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-02` | `round_close.py report-route --role signer` and `report-author --role signer` (`resolve_route`, `record_author`, `_validate_author`); IMPL-2, Agent 1 | OP-02 reading | Orchestrator integrator |

## Cards

### IMPL-1: The standard tier's default rung launches Sonnet 5.5 at `high`

**Source:** `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — Effort calibration
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5167 tests in 1696.0s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `71008ca0690f192fd50073edf90ff80d59058c90` (log SHA-256 `2a50a750ed3f9bbb954e9f49d1ced26e4fc8abbdf69c7f8b7ea100f152458877`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_terminal_owner` 640.0 s, `tests.test_wave_driver` 202.4 s, `tests.test_workflow_codex` 169.4 s and `tests.test_runtime_execution_contract` 139.8 s (above the foreground bound: background each, then block once); `tests.test_launch_preconditions` 38.0 s, `tests.test_implementation_authorship` 27.5 s, `tests.test_protected_runtime_record` 23.2 s, `tests.test_tier_honouring` 3.4 s, `tests.test_delegated_routing` 1.6 s, `tests.test_claude_models` 1.5 s.

#### Context

Mateusz decided on 2026-10-14 that standard-tier writers default to Sonnet 5.5 at `high` (E-01 of `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md`), resting on the polish round's comparison of one card: `high` cost 0.59× and took 0.42× of the time of `xhigh`, with the same readings and tests met (E-02). The `standard` row of `references/runtime-execution.md` `## Advisory calibration` lists Sonnet 5.5 at `xhigh` as its default rung; `wave_driver.resolve_launch_pair` reads it for every standard writer, the delegated pipeline's integrator and fix stages take the card's writer pair, and the delegated coordination child and the single-author report signer resolve the same rung (E-03). The promoted rung, Opus 5.5 at `xhigh`, stays: it is the retry after a failed default rung and the `claude-code` judgment floor.

#### Reading at guide time

`docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-01` — From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools.wave_driver import resolve_launch_pair;print(resolve_launch_pair('standard','default',toolkit=Path('.')))"`

Value at emission: At emission head `71008ca0`: `('claude-sonnet-5-5', 'xhigh')`

The `standard` row as the column parser reads it — from the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tools.launch_preconditions import advisory_claude_column;print([[(a.model,a.efforts) for a in r] for r in advisory_claude_column(open('references/runtime-execution.md').read())['standard']])"`

Value at guide time: `[[('claude-sonnet-5-5', ('xhigh',))], [('claude-opus-5-5', ('xhigh',))]]`; after this card: `[[('claude-sonnet-5-5', ('high',))], [('claude-opus-5-5', ('xhigh',))]]`, unchanged by IMPL-2.

#### What to do

1. In `references/runtime-execution.md`, change the `standard` row's default rung from Sonnet 5.5 at `xhigh` to Sonnet 5.5 at `high`, and make the Claude half of the standard retry ladder note under `### Delegated Codex CLI calibration` read default Sonnet 5.5 `high` → sole retry Opus 5.5 `xhigh`. Change nothing else in the Claude column, the section heading or the Codex column.
2. Update every test whose expected value follows the live contract's standard default rung (Sonnet 5.5 `xhigh`), keeping each assertion exact: among them `tests/test_runtime_execution_contract.py` (the standard row's bindings and the standard retry ladder), `tests/test_workflow_codex.py` (stage pairs), `tests/test_wave_driver.py` and `tests/test_implementation_authorship.py` (the single-author route). A test asserting its own fixture contract keeps its fixture; run each module named in the Test baseline and change only what reads the live table.
3. Add one test to `tests/test_launch_preconditions.py` that resolves, from the live contract, `resolve_launch_pair('standard', 'default')` to `('claude-sonnet-5-5', 'high')` and `resolve_launch_pair('standard', 'promoted')` to `('claude-opus-5-5', 'xhigh')`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration. `references/runtime-execution.md` is on the review and delivery families' mandatory paths, whose 1.10 floor leaves the delivery family about 467 B: both cards together grow it by at most 300 B.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`, `tests/test_launch_preconditions.py`, `tests/test_workflow_codex.py`, `tests/test_wave_driver.py`, `tests/test_implementation_authorship.py`, `tests/test_delegated_routing.py`, `tests/test_protected_runtime_record.py`, `tests/test_terminal_owner.py`, `tests/test_tier_honouring.py`, `tests/test_claude_models.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `('claude-sonnet-5-5', 'high')` at the round's result commit.
- [ ] The new test in `tests/test_launch_preconditions.py` passes at the round's result commit and fails against the contract at the guide's base.
- [ ] For a draft whose card outcomes hold one `implemented` card, `implementation_authorship.resolve_route('signer', 'claude-code', report=draft)` resolves `claude-sonnet-5-5` at `high`, asserted by a test in `tests/test_implementation_authorship.py`.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The `high` and `economy` rows, and the drafter's `medium`, resolve as at the guide's base.
- A failed `standard/default` card still retries on Opus 5.5 at `xhigh`.

#### Test scenarios
- **Unit:** the parsed `standard` row holds Sonnet 5.5 at `high` then Opus 5.5 at `xhigh`.
- **Integration:** `wave_driver.py prepare` for a standard card declares `claude-sonnet-5-5` at `high`, and its delegated integrator and fix stages carry the same pair.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2 (same row of `references/runtime-execution.md`; same agent)

### IMPL-2: The report signer runs at Opus 5.5 `high`, an effort only report signing reads

**Source:** `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — Effort calibration
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5167 tests in 1696.0s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `71008ca0690f192fd50073edf90ff80d59058c90` (log SHA-256 `2a50a750ed3f9bbb954e9f49d1ced26e4fc8abbdf69c7f8b7ea100f152458877`); the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_implementation_authorship` 27.5 s, `tests.test_launch_preconditions` 38.0 s, `tests.test_protected_runtime_record` 23.2 s; `tests.test_runtime_execution_contract` 139.8 s (above the foreground bound: background it, then block once).

#### Context

Mateusz decided on 2026-10-14 that the report signer runs at Opus 5.5 at `high` (E-01 of `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md`). A multi-card report's signer resolves `synthesis/integration`, the `standard/promoted` rung (Opus 5.5 at `xhigh`); `_validate_author` admits a Claude signer only where `_signer_placement` finds its exact pair at or above that rung, and an operator pair on a `final` route must be a calibrated rung (E-04). Lowering the promoted rung itself would lower planning, semantic review, synthesis, the gate owner, the standard retry and the protected judgment floor too. The drafter shows the scoped form: `_drafter_arm` reads `report drafter effort` from the `economy` row, and only the drafter path reads it.

#### Reading at guide time

`docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-02` — From the repository root: `python3 -c "import json,subprocess,sys;subprocess.run([sys.executable,'tools/claude_models.py','refresh'],capture_output=True);r=json.loads(subprocess.run([sys.executable,'tools/round_close.py','report-route','--role','signer','--runtime','claude-code'],capture_output=True,text=True,check=True).stdout);print(r['resolved'],r['tier'],r['profile'])"`

Value at emission: At emission head `71008ca0`: `{'effort': 'xhigh', 'model': 'claude-opus-5-5'} standard promoted`

The role-scoped report efforts the contract names — from the repository root: `python3 -c "import re;print(re.findall(r'report (\w+) effort', open('references/runtime-execution.md').read()))"`

Value at guide time: `['drafter']`; after this card: `['drafter', 'signer']`.

#### What to do

1. In the `standard` row of `references/runtime-execution.md` `## Advisory calibration`, add the note report signer effort `high` inside the promoted rung's parenthetical, so the rung reads Opus 5.5 at `xhigh` (`promoted`; report signer effort `high`). The column parser must keep reading that rung as Opus 5.5 at `xhigh` only.
2. In `tools/implementation_authorship.py`, add `_signer_arm(contract)` beside `_drafter_arm`: the promoted rung's model with the effort that note names, or none when the contract carries no such note. For a Claude signer outside the single-author class, `resolve_route` resolves that model at that effort (model evidence required as today), keeping `task_class`, `authority`, `tier` `standard`, `profile` `promoted` and `source` `contract`; with no note it resolves as at the guide's base.
3. Make `_signer_placement` place a Claude signer at `standard/promoted` when its model meets the promoted rung's model (`model_at_or_above`) and its effort equals the note's effort; every other pair keeps today's placement. Do not change `_calibrated_rungs`, `resolve_cardless_rung`, `judgment_pairs_at_or_above`, `floor_efforts` or `tools/protected_runtime_record.py`: the note reaches no route but report signing.
4. In `references/implementation-report-authorship.md`, state that a Claude signer resolves the promoted rung's model at the contract's report signer effort, which is its floor; the single-author paragraph is unchanged.
5. Add tests to `tests/test_implementation_authorship.py`: the live contract's signer route resolves Opus 5.5 at `high`, `standard/promoted`; `record_author` admits a signer launched at Opus 5.5 `high` for a three-card report and refuses one at Opus 5.5 `medium` with `REPORT_SIGNER_BELOW_FLOOR`; a contract without the note resolves and admits the signer at Opus 5.5 `xhigh` as today; the column still reads the promoted rung as Opus 5.5 at `xhigh` only and `resolve_cardless_rung` for `synthesis/integration` still resolves it.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records context figures and updates `CLAUDE.md` once, at the final integration. `references/runtime-execution.md` is on the review and delivery families' mandatory paths, whose 1.10 floor leaves the delivery family about 467 B: both cards together grow it by at most 300 B.

#### Scope
- Files: `references/runtime-execution.md`, `tools/implementation_authorship.py`, `references/implementation-report-authorship.md`, `tests/test_implementation_authorship.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: IMPL-1

#### Definition of Done
- [ ] OP-02's reading prints `{'effort': 'high', 'model': 'claude-opus-5-5'} standard promoted` at the round's result commit.
- [ ] `python3 tools/launch_preconditions.py rung --task-class synthesis/integration --runtime claude-code --selectors model,effort` and the same command with `--task-class planning --variant default` still resolve `claude-opus-5-5` at `xhigh` at the round's result commit.
- [ ] The new tests in `tests/test_implementation_authorship.py` pass at the round's result commit, and those asserting the `high` signer fail against the code at the guide's base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A committed report signed at Opus 5.5 `xhigh` under a contract without the note still validates against its recorded contract.
- A signer at Opus 5.5 `xhigh` or `max` is still admitted; a Codex signer and the single-author class are unchanged.

#### Test scenarios
- **Unit:** `_signer_arm` reads the note from the `standard` row only, and returns none without it.
- **Integration:** `report-route --role signer` followed by `report-author --role signer` over a native launch at Opus 5.5 `high` records a signer whose placement is `standard/promoted`.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Effort calibration** — IMPL-1, IMPL-2 — files: `references/runtime-execution.md`, `tools/implementation_authorship.py`, `references/implementation-report-authorship.md`, `tests/test_runtime_execution_contract.py`, `tests/test_launch_preconditions.py`, `tests/test_workflow_codex.py`, `tests/test_wave_driver.py`, `tests/test_implementation_authorship.py`, `tests/test_delegated_routing.py`, `tests/test_protected_runtime_record.py`, `tests/test_terminal_owner.py`, `tests/test_tier_honouring.py`, `tests/test_claude_models.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md`
- Scope: `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-01`, `docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md#OP-02`
- State: `planned`
- Evidence: `e7176b8b9560e793261229fae6ee5496eaaa174a`; each reading re-run at that commit reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261014-0752-standard-writer-and-signer-effort-impl-guide-20261014-0756.md`
