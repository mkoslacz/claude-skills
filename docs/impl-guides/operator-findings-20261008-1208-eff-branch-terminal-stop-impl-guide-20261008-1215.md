# Implementation guide — terminal owner for a stall or bound after an EFF branch

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md`
**Generated:** 2026-10-08T12:15:00
**Severity filter:** medium
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

`OP-01` (high) and `OP-02` (medium) clear the filter; one card carries both because OP-02's tests execute OP-01's code. Nothing is proposed for rejection, `landed` or discharge. The subject is the terminal owner's outcome refusal for derived stops. No earlier cycle attempted it. Attempted-cycle count 0, paperwork-cycle count 0. Tier `standard`: the change touches terminal stop semantics, so it does not earn `economy`; it has an exact DoD and revert-checkable tests.

## Requirement trace

| Card | Sources | Production caller and owner | Observable | Integration owner |
|---|---|---|---|---|
| IMPL-1 | `OP-01`, `OP-02` | `round_close.py terminal --context` → `terminal_owner.validate_context` → `_subject` (also the `--collect` path, which revalidates through `_subject`). Owner IMPL-1. | OP-01's `_subject` reading prints `with OK stall` for the consumer | orchestrator:integration (integrated whole-tree gate, once) |

## Cards

### IMPL-1: Let the terminal owner record a derived stop after replay consumed its outcomes

**Source:** `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01`, `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02`
**Severity/Priority:** high (OP-01), medium (OP-02)
**Workstream:** A — EFF branch terminal stop
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4771 tests across 98 modules; `python3 tools/concurrent_test_run.py`; measured at `424fe14d0d492f8f5f9060addbaefb695913e271` by the orchestrator's integrated run, exit 0 (the base `0c7c5e65` adds only lifecycle reports). Modules: `tests.test_terminal_effect_branch`, `tests.test_outcome_measurement_recovery` unmeasured.

#### Context

`tools/terminal_owner.py` `_subject` replays committed history through `round_close.resume_machine` with the context's `outcomes` and `outcome_accounting`, then, when the machine is `BLOCKED`, raises `a {reason} stop cannot consume closing outcomes` if any outcomes were supplied, and in the BOUND branch raises `BOUND cannot consume closing outcomes`. For a cycle with an EFF branch the outcomes are mandatory replay inputs (without them replay refuses `committed recovery omitted from explicit replay`), and the replay consumes them before the stop is derived. So no input reaches the owner, although public `resume` reports the stall. `round_close.py` `_replay_outcome_group` separately refuses an outcome group offered after a stop; that rule is correct and stays.

#### Reading at guide time

`docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` — From the consumer root, `TOOLKIT=<measured toolkit checkout> python3 ~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/terminal-subject-probe/probe.py ~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/resume-after-o5/command.json with` (read-only)

Value at emission: `with REFUSED ValueError terminal owner: a stall stop cannot consume closing outcomes`

`docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02` — `python3 -m unittest tests.test_terminal_effect_branch` passes including the changed and new tests; with the acceptance in `_subject` reverted the changed tests fail

Value at emission: the two tests assert the refusal

#### What to do

1. In `_subject`, admit supplied `outcomes` for a derived `BLOCKED` stop and for the BOUND branch when the replay consumed every one of them (the summary's replayed outcomes equal the supplied list in order). The owner then proceeds to that non-success stop exactly as without outcomes. Keep refusing an `operator_gate` on a `BLOCKED` stop, keep refusing success from such a replay, and leave `_replay_outcome_group` unchanged.
2. Change `test_dirty_effect_verification_cannot_become_success` and `test_unavailable_effect_outcome_cannot_become_success` in `tests/test_terminal_effect_branch.py` to assert the stall and the bound stop reached through the owner with outcomes: not success, the stop reason named, the replayed outcomes bound. Add a test that an `operator_gate` on the derived stall is still refused. Keep every other test's assertions unchanged.
3. Run the OP-01 reading against your worktree and record its first line verbatim.

Follow the pattern in: the existing effect-branch terminal tests in `tests/test_terminal_effect_branch.py` (their `bind`, `resumed_branch` and `assert_refused` helpers, and the owner-launch path the success tests use).

#### Scope
- Files: `tools/terminal_owner.py`, `tests/test_terminal_effect_branch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01`: the reading prints `with OK stall` (consumer unchanged); its exact first line is recorded.
- [ ] `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02`: the module passes; with the admission in `_subject` reverted the two changed tests fail.
- [ ] `tests.test_outcome_measurement_recovery` passes unchanged (its derived-stall launch refusal comes from replay, not from `_subject`).
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes (`ruff format --check`, `ruff check`, `mypy`)

#### Edge cases
- Outcomes the replay did not consume, or in another order, are refused by replay as today.
- A stall or bound reached through outcomes never yields success, whatever the owner returns.
- An `operator_gate` together with a derived stop stays refused.

#### Test scenarios
- **Unit:** none beyond the effect-branch tests.
- **Integration:** the stall and bound cases through the owner path of `tests/test_terminal_effect_branch.py`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one `standard` agent; its fresh verify completes one round. The operator delegated this card's execution to Codex in the dispatching turn (2026-10-08, "Naprawa toolkitu teraz" with a Codex `gpt-6-luna` `max` writer).

### Guide execution wave 1
- **Agent 1 — Workstream A: EFF branch terminal stop** — IMPL-1 — files: `tools/terminal_owner.py`, `tests/test_terminal_effect_branch.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Relation forced by: dependency — integration follows every card
- Integrate the writer's commit and run the integrated whole-tree gate once.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md`
- Scope: `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01`, `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-02`
- State: `planned`
- Evidence: `5901fcdd2bcccf431821d1b19339e35c497d0be8`; source report committed through the staged-role gate; baseline 4771 tests at `424fe14d`
- Next: `/start-impl docs/impl-guides/operator-findings-20261008-1208-eff-branch-terminal-stop-impl-guide-20261008-1215.md`
