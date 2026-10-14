# Implementation guide — transcript retain

**Toolkit version:** 16.1.1
**Source:** `docs/audits/operator-findings-20261014-1405-transcript-retain.md`
**Generated:** 2026-10-14 14:38
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

The consumer's wave 3 close stopped at retain on 2026-10-14, and this repair follows Mateusz's standing instruction to fix what blocks delivery without a further question (`docs/audits/operator-findings-20261014-1405-transcript-retain.md`). The finding is new (attempted cycles: 0) and the card runs at `standard`, a one-predicate change with its tests. Nothing is proposed as `rejected`, `discharged` or `landed`. One card whose outcome is `implemented` gives the report one author on the `standard/default` rung.

Context budget: none of the card's files is on a mandatory context path.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261014-1405-transcript-retain.md#OP-01` | `wave_driver.py retain` and `close-round`'s retain step (`retain_workflow_records`, `_workflow_transcript_complete`); IMPL-1, Agent 1 | OP-01 reading | Orchestrator integrator |

## Cards

### IMPL-1: Retain admits a completed transcript that ends with harness attachment rows

**Source:** `docs/audits/operator-findings-20261014-1405-transcript-retain.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Transcript retain
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5178 tests in 1883.3s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c35ad0b8f843bdccd42f6f1f0d4d1e95ee7f59b9` (log SHA-256 `8a6660d89b0586ae1bdc12609f647dfab9c6a187a2f43a62c8571878275141b7`), the 16.1.1 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` about 200 s (above the foreground bound: background it, then block once).

#### Context

`tools/wave_driver.py` `_workflow_transcript_complete` reads only a transcript's last row: an assistant message with a text block and no `tool_use` stop (E-03 of `docs/audits/operator-findings-20261014-1405-transcript-retain.md`). The harness now appends an `attachment` row of type `prompt_snapshot` after a Workflow agent's final reply (E-02), so `retain_workflow_records` finds no completed transcript for that brief and refuses the whole run; the consumer's wave 3 close stopped there, with honouring deferred behind it.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1405-transcript-retain.md#OP-01` — From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tools.wave_driver import _workflow_transcript_complete as f;a={'type':'assistant','message':{'stop_reason':'end_turn','content':[{'type':'text','text':'done'}]}};s={'type':'attachment','attachment':{'type':'prompt_snapshot'}};u={'type':'user','message':{'content':'more'}};print(f([a,s]), f([a]), f([a,u]))"`

Value at emission: At emission head `c35ad0b8`: `False True False`

A completed reply followed by two non-message rows, read from `tools/wave_driver.py` — from the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tools import wave_driver as m;assert m.__file__.endswith('tools/wave_driver.py');a={'type':'assistant','message':{'stop_reason':'end_turn','content':[{'type':'text','text':'done'}]}};print(m._workflow_transcript_complete([a,{'type':'attachment'},{'type':'system'}]))"`

Value at guide time: `False`; after this card: `True`.

#### What to do

1. In `tools/wave_driver.py`, make `_workflow_transcript_complete` skip trailing rows whose `type` is neither `assistant` nor `user` before its existing check, and say so in its docstring. A trailing user row keeps the transcript incomplete; an empty transcript, or one with no assistant or user row, stays incomplete.
2. In `tests/test_wave_driver.py`, add tests: a completed reply followed by a `prompt_snapshot` attachment row, and by two non-message rows, is complete; one followed by a user row is not; `retain_workflow_records` keeps a run whose transcript ends with a `prompt_snapshot` row, built on the module's existing retain fixtures.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator updates `CLAUDE.md` once, at the release step. Neither card file is on a mandatory context path.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `True True False` at the round's result commit.
- [ ] The two-row reading prints `True` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and those with trailing attachment rows fail against the code at the guide's base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A transcript whose last assistant row stopped for `tool_use`, or carries no text block, stays incomplete whatever follows it.
- The brief-digest binding and the one-completed-transcript-per-prompt rule are unchanged.

#### Test scenarios
- **Unit:** the predicate over the four row shapes above.
- **Integration:** `retain_workflow_records` over a run directory whose writer transcript ends with a `prompt_snapshot` row retains it under its records directory.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Transcript retain** — IMPL-1 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: the card's own readings plus `python3 -m unittest` of its `#### Scope` test module and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261014-1405-transcript-retain.md`
- Scope: `docs/audits/operator-findings-20261014-1405-transcript-retain.md#OP-01`
- State: `planned`
- Evidence: `daa10509da4be4cc8cf567b1dc71f0c8cbec3264`; each reading re-run at that commit reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438.md`
