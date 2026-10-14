# Implementation guide — session effort guard

**Toolkit version:** 16.1.0
**Source:** `docs/audits/operator-findings-20261014-1112-session-effort-guard.md`
**Generated:** 2026-10-14 12:23
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz chose on 2026-10-14 to repair the session effort guard right after the 16.1.0 release (`docs/audits/operator-findings-20261014-1112-session-effort-guard.md`). The finding is new (attempted cycles: 0) and the card runs at `standard`, a one-function narrowing with its tests and one reference paragraph. Nothing is proposed as `rejected`, `discharged` or `landed`. One card whose outcome is `implemented` gives the report one author on the `standard/default` rung.

Context budget: none of the card's files is on a mandatory context path.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261014-1112-session-effort-guard.md#OP-01` | `wave_driver.py prepare` (`_session_effort_override`, `_admit_session_effort`) before every Claude launch; IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |

## Cards

### IMPL-1: `prepare` refuses only an environment that replaces a requested effort

**Source:** `docs/audits/operator-findings-20261014-1112-session-effort-guard.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Session effort guard
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5176 tests in 1792.1s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `af49693332ca745703c23dd5c4b1319c365dde03` (log SHA-256 `0f84def4381270256ba077de7216bb54fd6b051e8bb2b30e16ce1373e0be11ad`), the guide's base itself: the 16.1.0 release gate. Modules: `tests.test_wave_driver` about 200 s (above the foreground bound: background it, then block once); `tests.test_claude_models` and `tests.test_terminal_owner` (about 700 s, background) only if a change reaches their files.

#### Context

`tools/wave_driver.py` `_session_effort_override` reads `CLAUDE_CODE_EFFORT_LEVEL` and `CLAUDE_EFFORT` alike, and `_admit_session_effort` refuses a Claude launch requesting more than that value (E-04 of `docs/audits/operator-findings-20261014-1112-session-effort-guard.md`). Four headless probes show that only `CLAUDE_CODE_EFFORT_LEVEL` replaces a requested effort; `CLAUDE_EFFORT` is the session's own exported effort and neither replaces nor caps one (E-02). In the Litoralul cycle the refusal moved a high-tier writer from Opus 5.5 `max` to Fable 5.1 `xhigh` on a false recorded reason (E-03). Mateusz's D-01 answer asks for an explicit effort that nothing inherits; the guard keeps refusing the variable that would replace it.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1112-session-effort-guard.md#OP-01` — From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tools.wave_driver import _session_effort_override as f;print(f({'CLAUDE_EFFORT':'xhigh'}), f({'CLAUDE_CODE_EFFORT_LEVEL':'xhigh'}))"`

Value at emission: At emission head `277ec1fd`: `xhigh xhigh`

The environment names `_session_effort_override` reads — from the repository root: `python3 -c "import ast;t=ast.parse(open('tools/wave_driver.py').read());f=[n for n in t.body if getattr(n,'name','')=='_session_effort_override'][0];print(sorted({c.value for c in ast.walk(f) if isinstance(c,ast.Constant) and isinstance(c.value,str) and c.value.startswith('CLAUDE_')}))"`

Value at guide time: `['CLAUDE_CODE_EFFORT_LEVEL', 'CLAUDE_EFFORT']`; after this card: `['CLAUDE_CODE_EFFORT_LEVEL']`.

#### What to do

1. In `tools/wave_driver.py`, make `_session_effort_override` read only `CLAUDE_CODE_EFFORT_LEVEL`, and remove the `WAVE_DRIVER_SESSION_EFFORT_CONFLICT` refusal, which has no second variable left to compare; keep `_admit_session_effort` and its two refusals unchanged.
2. In `references/implementation-report-authorship.md`, make the session effort paragraph name `CLAUDE_CODE_EFFORT_LEVEL` as the one override the launch input records, and say that `CLAUDE_EFFORT`, the session's own exported effort, replaces no requested effort and is not read.
3. In `tests/test_wave_driver.py`, replace the cases that treat `CLAUDE_EFFORT` as an override or test the conflict: with only `CLAUDE_EFFORT=xhigh`, `prepare` admits a high-tier Claude launch at Opus 5.5 `max` and records no `session_effort_override`; with only `CLAUDE_CODE_EFFORT_LEVEL=xhigh`, it still refuses `WAVE_DRIVER_SESSION_EFFORT_BELOW_REQUEST`.
4. Leave `tools/claude_models.py` and `tools/terminal_owner.py` dropping both variables from the `claude` children they start.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Search `CLAUDE_EFFORT` and `CLAUDE_CODE_EFFORT_LEVEL` separately across `tests/`, never as one pattern: a test can name them on separate lines. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator updates `CLAUDE.md` once, at the release step. `references/implementation-report-authorship.md` is on no mandatory context path.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `references/implementation-report-authorship.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `None xhigh` at the round's result commit.
- [ ] The environment-names reading prints `['CLAUDE_CODE_EFFORT_LEVEL']` at the round's result commit.
- [ ] The new `tests/test_wave_driver.py` cases pass at the round's result commit, and the one admitting Opus 5.5 `max` under only `CLAUDE_EFFORT=xhigh` fails against the code at the guide's base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- An empty `CLAUDE_CODE_EFFORT_LEVEL` is no override.
- A launch input recorded before this change keeps the `session_effort_override` it holds; honouring reads it as before.

#### Test scenarios
- **Unit:** `_session_effort_override` returns `None` for `{'CLAUDE_EFFORT': 'xhigh'}` and `'xhigh'` for `{'CLAUDE_CODE_EFFORT_LEVEL': 'xhigh'}`.
- **Integration:** `prepare` for a guide with a high-tier card, under only `CLAUDE_EFFORT=xhigh`, writes a launch input without `session_effort_override` and declares `claude-opus-5-5` at `max`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Session effort guard** — IMPL-1 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `references/implementation-report-authorship.md` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: the card's own readings plus `python3 -m unittest` of its `#### Scope` test module and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261014-1112-session-effort-guard.md`
- Scope: `docs/audits/operator-findings-20261014-1112-session-effort-guard.md#OP-01`
- State: `planned`
- Evidence: `af49693332ca745703c23dd5c4b1319c365dde03`; each reading re-run at that commit reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261014-1112-session-effort-guard-impl-guide-20261014-1223.md`
