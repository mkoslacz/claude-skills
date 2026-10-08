# Implementation guide — `Source reports` of an EFF replan guide's reports

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md`
**Generated:** 2026-10-07T10:39:47
**Severity filter:** medium
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

`OP-01` (high) and `OP-02` (medium) clear the filter; one card carries both because OP-02's tests execute OP-01's code. Nothing is proposed for rejection, `landed` or discharge. The subject is the Goal-root rule on reports' `Source reports` in `resume`; no earlier cycle attempted it. Attempted-cycle count 0, paperwork-cycle count 0.

## Requirement trace

| Card | Sources | Production caller and owner | Observable | Integration owner |
|---|---|---|---|---|
| IMPL-1 | `OP-01`, `OP-02` | `round_close.py resume` → `resume_machine` → guide segment walk → `_guide_links` (and the protected terminal, which replays through the same path). Owner IMPL-1. | OP-01's consumer `resume` reading no longer refuses for `Source reports` | orchestrator:integration (integrated whole-tree gate, once) |

## Cards

### IMPL-1: Accept an EFF replan guide's own source as its reports' Source reports

**Source:** `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-01`, `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-02`
**Severity/Priority:** high (OP-01), medium (OP-02)
**Workstream:** A — EFF report roots
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4768 tests across 98 modules; `python3 tools/concurrent_test_run.py`; measured at `ccc6786085ff4db89fe43f7ad87da89f478dc473` by the independent verifier of `docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-verify-report-20261006-2336.md`, exit 0. Modules: `tests.test_round_close_effect_branch`, `tests.test_round_close`, `tests.test_round_close_2` unmeasured.

#### Context

`_guide_links` in `tools/round_close.py` (around 3783-3794) requires every implementation and verification report in a Goal package that declares `**Source reports:**` to list exactly the Goal's roots. An EFF replan guide's sole `**Source:**` is the closing outcome report that emitted its `EFF-nn`; a fresh verifier of that guide reasonably names it, and the `impl-verify` template (`- **Source reports:** {paths}`) does not say otherwise. The Asystent EFF-01 verification did exactly that, and `resume` now refuses the whole package (`report Source reports differ from Goal roots`), which also blocks the protected terminal. Target-IV replans already treat a replan guide's source head as its source reports (`_target_iv_replan`).

#### Reading at guide time

`docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-01` — `python3 tools/round_close.py resume` with the exact argv retained at `~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/resume-after-attempt2-verify/command.json` (read-only)

Value at emission: exit 1, `round close blocked: resume: report Source reports differ from Goal roots`

`docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-02` — `python3 -m unittest tests.test_round_close_effect_branch` passes including the new tests; with the EFF acceptance in `_guide_links` reverted the positive test fails

Value at emission: no such tests

#### What to do

1. Give `_guide_links` the guide's own canonical Source tuple when the guide is an EFF replan (its predecessor segment carries a source outcome, or equivalently its sole Source is a committed closing outcome report with `EFF-nn` findings), and accept a report's declared `Source reports` when it equals either the Goal roots or that tuple. Keep the refusal for every other tuple and for a non-EFF guide's reports naming anything but the Goal roots.
2. In `impl-verify/SKILL.md`'s report template, state that `Source reports` lists the Goal's roots for an in-loop report, or the guide's own Source for an EFF replan guide, and `none`-free paths otherwise; keep the template's byte budget (`tools/skill_payload_budget.py`).
3. Add tests in `tests/test_round_close_effect_branch.py` replaying the effect-branch fixture with its effect verification and implementation report declaring (a) the EFF guide's own source, (b) the Goal roots — both replay; (c) an unrelated report — refused; and a first-guide report declaring an EFF source — refused.

Follow the pattern in: the existing effect-branch replay tests in `tests/test_round_close_effect_branch.py`.

#### Scope
- Files: `tools/round_close.py`, `impl-verify/SKILL.md`, `tests/test_round_close_effect_branch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-01`: the consumer `resume` reading no longer exits with `report Source reports differ from Goal roots`; its result (exit status and summary or its next named refusal) is recorded verbatim.
- [ ] `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-02`: the new tests pass and the positive one fails with the acceptance reverted.
- [ ] `python3 tools/skill_payload_budget.py` exits 0.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes (`ruff format --check`, `ruff check`, `mypy`)

#### Edge cases
- A first guide's report declaring the EFF source is refused: only an EFF replan guide's own reports may use its Source.
- A report without a `Source reports` field is unaffected.

#### Test scenarios
- **Unit:** none beyond the replay tests.
- **Integration:** the four replay cases above through `round_close.main(["resume", …])`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one `standard` agent; its fresh verify completes one round.

### Guide execution wave 1
- **Agent 1 — Workstream A: EFF report roots** — IMPL-1 — files: `tools/round_close.py`, `impl-verify/SKILL.md`, `tests/test_round_close_effect_branch.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Relation forced by: dependency — integration follows every card
- Integrate the writer's commit and run the integrated whole-tree gate once.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md`
- Scope: `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-01`, `docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md#OP-02`
- State: `planned`
- Evidence: `856afc0654c22fef7cb67136160fa065d1b54758`; source report committed through the staged-role gate; baseline 4768 tests at `ccc67860`
- Next: `/start-impl docs/impl-guides/operator-findings-20261007-1035-eff-report-source-reports-impl-guide-20261007-1039.md`
