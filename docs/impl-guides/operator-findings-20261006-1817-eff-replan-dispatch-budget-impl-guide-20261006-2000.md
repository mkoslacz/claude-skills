# Implementation guide — dispatch budget for an EFF replan guide's first pass

**Toolkit version:** 15.5.0
**Source:** `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md`
**Generated:** 2026-10-06T20:00:21
**Severity filter:** medium
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

`OP-01` (high) and `OP-02` (medium) clear the filter; one card carries both because OP-02's tests execute OP-01's code. Nothing is proposed for rejection, `landed` or discharge. The subject is the internal redispatch admission for EFF replan guides. The target-IV replan route was added and verified earlier (`test_a_replan_guides_later_pass_is_fed_by_its_own_head`); no cycle attempted the EFF route. Attempted-cycle count 0, paperwork-cycle count 0.

## Requirement trace

| Card | Sources | Production caller and owner | Observable | Integration owner |
|---|---|---|---|---|
| IMPL-1 | `OP-01`, `OP-02` | `start-impl` → `tools/wave_driver.py prepare … --execution-budget` → `tools/round_evidence.py declare` → `tools/inner_redispatch.py admit` (and `_pending_row_owner` on later reads of the reserved row); also the public `tools/inner_redispatch.py` preflight CLI. Owner IMPL-1. | OP-01's pure preflight exits 0 for the consumer EFF guide | orchestrator:integration (integrated whole-tree gate, once) |

## Cards

### IMPL-1: Admit an EFF replan guide's first dispatch from its outcome source

**Source:** `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-01`, `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-02`
**Severity/Priority:** high (OP-01), medium (OP-02)
**Workstream:** A — EFF replan budget
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** 4764 tests across 98 modules; `python3 tools/concurrent_test_run.py`; measured at `df03b8ccc444e0bd544ca1fb20e422dc39e74e49` by the orchestrator's integrated run, exit 0; the independent verifier's run at `6eaf5c52` read 4764 with one load-sensitive failure in `tests.test_protected_measurement` (`docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-verify-report-20261006-1940.md`). Modules: `tests.test_inner_redispatch`, `tests.test_wave_driver`, `tests.test_round_close`, `tests.test_round_close_2` unmeasured.

#### Context

`tools/inner_redispatch.py` `admit` (around 593-625) accepts a non-`initial` feedback only when it is a committed report whose `**Source:**` has three members and valid card verifications — the guide's own verification head, or, for a target-IV replan guide's first pass, its replan source verification. An EFF replan guide's sole Source is a closing outcome report (`**Mode:** closing`, `## Findings` with `EFF-nn` rows), so its first pass can never be admitted, although `round_close.py resume` reports `admitted EFF replan: first attempt of the new guide`. The cycle-guide check (around 655-670) and `_pending_row_owner` (around 991-1015) repeat the verification-report assumption, and `tools/round_evidence.py declare` (around 2990) requires the budget feedback to equal `--verification` or `initial`.

#### Reading at guide time

`docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-01` — `python3 tools/inner_redispatch.py --root /Users/botmateusz/workspaces/asystent-2 --guide /Users/botmateusz/workspaces/asystent-2/docs/plumbrule/impl-guides/alpha-acceptance-eff01-impl-guide-20261006-1727.md --wave 1 --agent "Agent 1" --request <budget>`, budget `{"record":"docs/cycle-state/review-cycle-direct-change-20261001-1628-ledger-20261001-1637.md","feedback":"docs/plumbrule/audits/outcome-review-operator-findings-20260925-2126-i1-alpha-remainder-verify-report-20260926-0835-20261002-1403.md","kind":"planned","cycle":0,"dispatch":"attempt2-wave1"}`, without `--reserve`

Value at emission: exit 2, `INNER_REDISPATCH: feedback is not this guide's exact verification head`

`docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-02` — `python3 -m unittest tests.test_inner_redispatch` passes including the new tests; with the EFF acceptance reverted the positive tests fail

Value at emission: no such tests

#### What to do

1. In `admit`, accept a non-`initial` feedback that is not a verification report only for an EFF replan first pass: the feedback equals the guide's sole `**Source:**`; the committed feedback is a closing outcome report (`Mode` `closing`) with at least one `EFF-nn` finding; every card source of the guide is an `EFF-nn` ref of that report. Such a feedback is never the guide's own head. All other non-verification feedback keeps today's refusal.
2. Apply the same recognition where the cycle-guide check and `_pending_row_owner` validate a feedback, so the reserved row stays valid on later reads.
3. In `tools/round_evidence.py declare`, accept a budget feedback equal to the guide's EFF replan source for that first pass when no `--verification` is given; keep the existing equality rule otherwise.
4. State the EFF case in `references/execution-cost-controls.md` `### Internal redispatch bound` beside the target-IV replan sentence.
5. Add tests in `tests/test_inner_redispatch.py` (and `tests/test_round_evidence.py` or `tests/test_wave_driver.py` for `declare`, whichever already covers declare's budget check) for: EFF first pass admitted and reserved; its row accepted by pending validation; refused — a non-closing report, a closing report that is not the guide's Source, an outcome report with no `EFF-nn` finding, a guide with a card sourcing a non-EFF ref, and `initial` for that non-first guide.

Follow the pattern in: `test_a_replan_guides_later_pass_is_fed_by_its_own_head` and `test_replan_feedback_alias_also_preserves_pending_cost_admission`.

#### Scope
- Files: `tools/inner_redispatch.py`, `tools/round_evidence.py`, `references/execution-cost-controls.md`, `tests/test_inner_redispatch.py`, `tests/test_round_evidence.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-01`: the reading exits 0 and prints an admission for the consumer EFF guide without reserving (consumer status unchanged).
- [ ] `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-02`: the new tests pass; with the EFF acceptance in `admit` reverted the positive tests fail.
- [ ] Existing target-IV replan and own-head tests pass unchanged in assertion content.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes (`ruff format --check`, `ruff check`, `mypy`)

#### Edge cases
- An outcome report in `scoped` mode, or a recovery report (`Mode: not-read-recovery`), is not an EFF replan source and is refused.
- After the EFF guide's first verification, its later passes use that verification as feedback exactly as any guide's own head.
- A second planned dispatch for the same EFF guide and feedback is the existing repeated-wave rule, not a new allowance.

#### Test scenarios
- **Unit:** `admit` over a fixture cycle with a committed closing outcome report emitting `EFF-01` and an EFF guide sourcing it: admitted; each refusal case above refuses by name.
- **Integration:** `declare` with that budget and no `--verification` writes its declaration and reservation; the reserved row is accepted by `pending_records`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one `standard` agent; its fresh verify completes one round.

### Guide execution wave 1
- **Agent 1 — Workstream A: EFF replan budget** — IMPL-1 — files: `tools/inner_redispatch.py`, `tools/round_evidence.py`, `references/execution-cost-controls.md`, `tests/test_inner_redispatch.py`, `tests/test_round_evidence.py`, `tests/test_wave_driver.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Relation forced by: dependency — integration follows every card
- Integrate the writer's commit and run the integrated whole-tree gate once.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | S | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md`
- Scope: `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-01`, `docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md#OP-02`
- State: `planned`
- Evidence: `a74a6a18d61e961d0e67479b22188f4b063ee6e2`; source report committed through the staged-role gate; baseline 4764 tests at `df03b8cc`
- Next: `/start-impl docs/impl-guides/operator-findings-20261006-1817-eff-replan-dispatch-budget-impl-guide-20261006-2000.md`
