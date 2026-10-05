# Implementation guide — outcome recovery eligibility for partially selected historical sources

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md`
**Generated:** 2026-10-05T23:21:47
**Severity filter:** medium
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Both source findings (`OP-01` high, `OP-02` medium) clear the `medium` filter, and one card carries both. None is proposed for rejection, `landed` or discharge. The subject is the root-coverage pair of predicates in `_source_subject`, shipped with the not-read recovery producer (`c13300a8`). No earlier guide carded it: the producer's own verification used a fixture whose seven roots are fully selected, and the consumer failure was first measured on 2026-10-05 (retained `prepare.stderr`). Attempted-cycle count 0, paperwork-cycle count 0; neither convergence gate fires.

## Requirement trace

| Card | Sources | Production caller and owner | Observable | Integration owner |
|---|---|---|---|---|
| IMPL-1 | `OP-01`, `OP-02` | `references/outcome-measurement-recovery.md` `## Public producer` → `python3 tools/outcome_measurement_recovery.py prepare` → `prepare` → `_source_subject` (also reached by `collect` and `validate_report`, and through them by `round_close.py resume` replay of a recovery report). The owner is IMPL-1 through the root loop and coverage check of `_source_subject`. | OP-01's public `prepare` on the unchanged consumer; OP-02's partial-source tests passing and failing on revert | orchestrator:integration (integrated whole-tree gate, once) |

## Cards

### IMPL-1: Derive recovery root eligibility from the selected subset

**Source:** `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01`, `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02`
**Severity/Priority:** high (OP-01), medium (OP-02)
**Workstream:** A — Recovery eligibility
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4750 tests across 98 modules; `python3 tools/concurrent_test_run.py`; measured at `0ee9ed9b351c57053970adef99d59d4169286a35` by the merged-review v8 independent verifier, exit 0. `e17524a6` adds only that verification report. Modules: `tests.test_outcome_measurement_recovery_refusals`, `tests.test_round_close_outcome_recovery`, `tests.test_round_close_outcome_recovery_2`, `tests.test_round_close_effect_branch`, `tests.test_terminal_effect_branch` unmeasured seconds.

#### Context

`_source_subject` (`tools/outcome_measurement_recovery.py:586-649` at base) requires each original closing outcome's Measurements to equal every finding of its historical source, and verified-card coverage of every source finding. The ordinary replay that must later accept the same reports (`round_close.resume_machine` → `findings` = first-guide card sources; `_replay_outcome_group` → `required` = `terminal_target_lineage` restricted to the source) requires Measurements to equal exactly the selected refs. A Goal that selects a subset of a historical source (Asystent roots 2 and 3) therefore can never prepare a recovery, although its outcomes replay. The recovery fixture's roots are all fully selected, so no test saw it.

#### Reading at guide time

`docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01` — `python3 tools/outcome_measurement_recovery.py prepare --request <fresh request.json> --context <new context.json>`

Value at emission: exit 1, `root outcome measurements are incomplete`. Re-read at guide time at `e17524a6` against the unchanged consumer `97efea1a` with the retained request whose `directory` alone points to the fresh external directory `~/.local/share/plumbrule/delivery-evidence/asystent-alpha-acceptance-20261001/continuation-20261005-claude-opus55/prepare-compat-base-e17524a6/`: exit 1, the same message, no context written.

`docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02` — `python3 -m unittest tests.test_outcome_measurement_recovery_refusals tests.test_round_close_outcome_recovery_2.PartialSourceRecoveryTests`; then revert the producer change and re-run: the partial-source tests fail

Value at emission: no such tests

#### What to do

1. In `_source_subject`, derive the selected subset as the canonical card sources of the request's guide, after requiring that guide to be the Goal's `First guide`; refuse when the subset's source paths differ from the Goal's `Source reports`.
2. Per root, compare its Measurements (refusing duplicate rows) with that root's selected refs. Read its own `## Excluded from measurement` rows (an absent section means none): they must name exactly the root's unselected source findings, once each, disjoint from the selected refs, with non-empty reason and evidence. Rows naming another source are that root's accounting and are not counted here.
3. Require verified-card coverage of the selected refs, not of every source finding.
4. State the rule in `references/outcome-measurement-recovery.md` `## Eligibility`.
5. Give `EffectBranchFixture` an `unselected` hook: unselected findings appear in their source report, are closed by an earlier operator `rejected` decision, and are excluded by name in their root outcome. Add a `PartialSourceFixture` (roots 2, 3 and 7, root 7 also carrying another root's exclusion row) and the tests the Definition of Done names.

Follow the pattern in: `round_close._replay_outcome_group` (selected-subset rule), `tests/test_outcome_measurement_recovery_refusals.py` existing refusal tests.

#### Scope
- Files: `tools/outcome_measurement_recovery.py`, `references/outcome-measurement-recovery.md`, `tests/outcome_recovery_fixture.py`, `tests/test_outcome_measurement_recovery_refusals.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_close_outcome_recovery.py`, `tests/test_round_close_outcome_recovery_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01`: the public `prepare` on the unchanged consumer `97efea1a` with the retained request redirected to a new external directory no longer refuses for root measurements or coverage; it exits 0 and writes a context, or any refusal it reaches is a later, separately named precondition that does not involve root accounting (recorded verbatim).
- [ ] `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02`: `tests.test_round_close_outcome_recovery_2.PartialSourceRecoveryTests` prepares, publishes and replays partially selected roots through public `resume` (exit 0, empty effect queue), and `tests.test_outcome_measurement_recovery_refusals` refuses: a lost selected ref, a duplicate measurement, a missing, invented, duplicate, blank or selected-overlapping exclusion, a measured ref the guide never selected, a selected ref without a verified card, and a guide selection outside the Goal roots. With the producer change reverted, the partial-source positive tests fail.
- [ ] `tests.test_outcome_measurement_recovery`, `tests.test_round_close_outcome_recovery`, `tests.test_round_close_effect_branch` and `tests.test_terminal_effect_branch` pass unchanged in assertion content.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes (`ruff format --check`, `ruff check`, `mypy` over the changed files included)

#### Edge cases
- An outcome without an `## Excluded from measurement` section is a root whose source is fully selected; it passes when its Measurements equal the selected refs, and refuses with the exclusion message when its source has an unselected finding.
- An exclusion row naming a finding of another Goal root changes neither this root's verdict nor that root's: the fixture's root 7 carries one and the positive tests pass.
- A blank Reason cell refuses even when the ref is exactly right.

#### Test scenarios
- **Unit:** `_source_subject` over committed fixture variants of root 7's outcome, each refusing with the measurement or exclusion message, and three fixture guides refusing with the measurement, coverage and scope messages.
- **Integration:** `PartialSourceRecoveryTests` runs `prepare` → native fixture launch → `collect` → publication → `round_close.main(["resume", …])`; it fails on the base producer with `root outcome measurements are incomplete`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. The single card carries both findings because OP-02's tests execute the file OP-01 changes (relation 1, a card's test reads a file it does not own). The one agent is `standard`. All waves remain inside this guide's initial `/start-impl` attempt, and its fresh verify completes one round.

### Guide execution wave 1
- **Agent 1 — Workstream A: Recovery eligibility** — IMPL-1 — files: `tools/outcome_measurement_recovery.py`, `references/outcome-measurement-recovery.md`, `tests/outcome_recovery_fixture.py`, `tests/test_outcome_measurement_recovery_refusals.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_close_outcome_recovery.py`, `tests/test_round_close_outcome_recovery_2.py` — complexity: M — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Relation forced by: dependency — integration follows every card
- Integrate the writer's commit and run the integrated whole-tree gate once.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md`
- Scope: `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01`, `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02`
- State: `planned`
- Evidence: `1e6035ef6ba2cf25e65d75e8a60187d73b9c7c01`; source report committed through the staged-role gate; baseline 4750 tests at `0ee9ed9b`
- Next: `/start-impl docs/impl-guides/operator-findings-20261005-2313-recovery-partial-source-eligibility-impl-guide-20261005-2321.md`
