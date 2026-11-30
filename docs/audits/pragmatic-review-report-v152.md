# Pragmatic Review — v152

## Review moment
- **Date:** 2026-11-30 10:15:49
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached shared clone)
- **Commit:** 4e6cbeb57c652aaca9e67187fc621143e7c608bf — docs: O(2) of the consumer-chain cycle — OP-03 left; IV-01 (med.) carried
- **Scope:** one consumer report, in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances"). The report: a dirty target card whose every Source an operator decision other than `discharged` closed, under abandoned planning, is never released, so the cycle cannot complete.
  - **Subject.** The card-release path of `round_close.py resume`: `_card_closures`, `_discharged_cards`, `_decisions_by_identity`, `_decision_closures` and `resume_machine` in `tools/round_close.py`. The phase oracle it drives: `DischargedCardClosure`, `TargetIVDecisionClosure`, `_check_card_closures`, `_dirty_target_cards`, `_cards_settled` and `record_iteration` in `references/review-cycle-phase-contract.py`. The guard rows they read: `_abandoned_findings`, the planned-work conflict rule and `_one_card_discharge` in `references/finding_guard.py`.
  - **Trigger.** A consumer report (szallas-cr-v5-cycle, toolkit 16.12.52), treated as data and reproduced before it was believed. No consumer repository was read.
  - **Toolkit text read:**
    - `references/review-lifecycle.md` (`## Card verification`, `## Finding decisions`) and `references/prototype-delivery-phase-machine.md` (`## Target lineage and open-set ledger`, `## Conformance phases`, `## Cumulative closure and selective repair`, `## Blocked ledger`, `## Terminal states`, the operator-gate adapter).
    - `review-cycle/SKILL.md` (`## Termination`, `## Operator gates`), `CLAUDE.md` (Lifecycle), `references/finding-class.md`, `references/inline-repair.md` and `references/untrusted-content.md`.
    - The recorded reasons: `docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01`, `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-02` and `docs/audits/pragmatic-review-report-v145.md`.
  - **Where readings ran.**
    - `…/c30-next-20261116/v152/base-clone`: a clean `git clone --shared` detached at the reviewed commit, for the base readings and the apply check.
    - `…/v152/clone`: the same, with `fix-CR-01.patch` in the working tree.
    - `…/v152/ctrl`: the revert controls.
    - `/private/tmp/claude-501/v152b` and `v152p`: short-root clones (base, patched) for the `DeliveryFlowFixture` cells, per open IV-01 of the D8-A cycle.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, and used a fresh `TMPDIR` from `mktemp -d` under the system per-user temp directory. Git was `2.54.0 (Apple Git-157)`, Python 3.14.10, ruff 0.16.2, mypy 2.3.0.
    - No real `claude` or `codex` was started. The readings are in `test.log` (R1–R11).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.52

## Summary

**The report is right. It is a toolkit defect, and it is one class.** The lifecycle closes the finding. The phase machine keeps its card dirty, and no legal exit remains.

- **Reproduced at `4e6cbeb5`**, in both layouts and three spellings (legacy, `docs/plumbrule/` folded, `docs/plumbrule/` physical), for `landed` and `rejected`:
  - **The consumer's EFF shape** (R1). The shipped `observe` records EFF-01 `left`. `resume` then reads `verify dirty`, `dirty [IMPL-1]`, `effect_pending []`, `outcome_pending []`, `cycle_complete: false` and "closing outcomes consumed; open target refs or dirty cards remain, so the cycle is not complete". That is the consumer's reading, line for line.
  - **An ordinary OP shape**, also through `DeliveryFlowFixture` and the staged-role dispatcher (R2). The result is `verify dirty`, `dirty [IMPL-1]`.
- **No exit is left.**
  - `discharged` is refused on a sole `blocked` card (R1).
  - Repairing the card to `verified` makes the guard refuse the committed decision (R1, `op-converge`).
  - Two more observations end the cycle in a manufactured STALL (R1c).
- **CR-01 (❌ crit.).** Two readers key the card release on the one word `discharged`: the resume reader `_card_closures`, and the oracle check `_check_card_closures`. Beside them, the target-ref release accepts every word the canonical reader admits. **Instances: 2.**
- **The patch.** `fix-CR-01.patch` adds +50/−20 lines in two non-test files and +299/−14 in one test module.
  - The consumer's shape reaches `verify clean`, `dirty []` and `cycle_complete: true`. `spent_rounds` is unchanged and the card stays `blocked` (R3, R6).
  - Every existing refusal holds (R5, R6).
  - 54 targeted modules, 3 chain-cell modules and lint are green (R7, R7b, R8).

**Lens note.** The subtraction is the second, one-word release rule. It sits beside the vocabulary that the target-ref release already reads. The patch also adds a per-word outcome map and the regression tests; that is the brief's direction.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_close.py` `_card_closures` (line 5066) matches each Source of a dirty card only against `discharged` rows that name the card (`for path, cited in discharged.get(analysis.canonical_finding(ref), ())`, line 5091). `references/review-cycle-phase-contract.py` `_check_card_closures` (line 5407) applies `discharged`'s residue rule to every card closure (`not in DISCHARGEABLE_OUTCOMES`, line 5424). The typed `DischargedCardClosure` carries no decision word, so the oracle cannot tell which rule applies. Beside them the target-ref release takes every word: `TargetIVDecisionClosure` checks `TARGET_IV_DECISION_WORDS`, and `_decision_closures` reads `_decisions_by_identity`. Class: every phase-machine or resume reader that releases a card or a target ref on a decision closure accepts every word the canonical finding reader admits, not one; sweep: `python3 -c "import ast,pathlib;[print(f'{p}:{n.lineno}') for p in sorted(map(str,pathlib.Path('tools').glob('*.py')))+['references/review-cycle-phase-contract.py'] for n in ast.walk(ast.parse(pathlib.Path(p).read_text())) if isinstance(n,ast.FunctionDef) and 'Closure' in (s:=ast.unparse(n)) and ('DISCHARGEABLE_OUTCOMES' in s or 'discharged.get(' in s or '.discharges.get(' in s) and 'decided' not in s and '.decision' not in s]"`; instances: 2 | **Paid by every cycle in which an operator closes a finding under abandoned planning while its planning card is still dirty.** The consumer's case: an EFF whose reader is blocked by external infrastructure, and whose sole card is verified `blocked`. After the decision and the observation that omits the finding, `resume` reads `verify dirty`, `dirty [IMPL-1]` and `cycle_complete: false`. It also routes a repair of that very card (`repair_selection [IMPL-1]`) (R1, R2). **There is no legal exit.** `discharged` is refused on a sole `blocked` card ("is blocked, not `partial` … that is ordinary open work"). A repair to `verified` makes the guard refuse the committed decision ("conflicts with … a rejection closes only work no active guide plans", R1 `op-converge`). What remains is a manufactured BLOCKED: two empty observations stall the cycle (R1c), or the remaining rounds are spent on decided work until BOUND. **Size:** +50 −20 lines in two non-test files | **Nothing.** Every existing refusal holds (R5, R6). A Source that O(n) still lists closes nothing (the oracle's `still open`). A decision committed after the observation closes nothing until a later observation, in all three spellings. A partially closed card stays dirty. A decision on live planning stays refused by the guard and releases nothing. `discharged` still refuses a `blocked` card, at the guard and at the oracle. The released card keeps its `blocked` outcome, is never verified, and `spent_rounds` is unchanged (R3, R6). The existing discharge-residue and landed chain cells pass in both layouts (R7b). All 54 targeted modules and lint are green (R7, R8). No `SKILL.md` or mandatory-path file changes | **For a one-word release: none found.** The `discharged` card closure came from `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-02` (`ceb356f2`, 2026-10-23). Its measured case was a `discharged` row, and its requested outcome names that word: "a card whose every Source ref is closed by a committed `discharged` decision naming it … leaves the dirty set". Nothing there weighs `landed` or `rejected`. The `blocked` exclusion (`9a63b91e`, v145) is `discharged`'s own residue rule, "a `blocked` card could not run and may still converge, so it stays dirty"; the patch keeps it for that word. **For releasing:** abandoned planning (`b609ed88`) exists for `docs/audits/operator-findings-20260908-1150-unclosable-finding.md#OP-01`, a finding "held open in perpetuity by its own abandoned cards". A dirty card holds the cycle open in exactly that way, one layer down. `TargetIVDecisionClosure` (`8d48353a`) already takes every word for a held ref. Searched: `git log -S'DischargedCardClosure'`, `git log -S'def _card_closures'`, `git log -S'DISCHARGEABLE_OUTCOMES'`, `git log -S'TARGET_IV_DECISION_WORDS'`, `git log -S'def _abandoned_findings'`, `CLAUDE.md` and the 16.7.0 guide | **Subtract the one-word release rule.** The survivor is the vocabulary the target-ref release already reads. (1) `_card_closures` also takes `decided` (`_decisions_by_identity`, every admitted word). A Source closes on a dirty card through a `discharged` row that names the card, or through any `landed` or `rejected` row on it. (2) `DischargedCardClosure` carries `decision`: `discharged` by default, and whenever any Source was discharged on the card. (3) `_check_card_closures` reads `CARD_CLOSURE_OUTCOMES[row.decision]`. `discharged` keeps `{partial, failed}`; `landed` and `rejected` admit any dirty card. Pins: `DecisionCardClosureContractTests` (3 tests) and `DecisionCardResumeTests` (5 tests) in `tests/test_resume_closures.py`; the positive cells and the partial and late controls run in all three spellings. Revert controls C1 (the outcome map) and C2 (the reader) each turn the positive cells red (R5). `fix-CR-01.patch` numstat: `31 13 references/review-cycle-phase-contract.py`, `299 14 tests/test_resume_closures.py`, `19 7 tools/round_close.py`. **Inline fit: no** (R9: "it changes more than one file plus one added-only test file"). Full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v152.md#CR-01` | phase-machine and resume functions that release a card on a decision closure under `discharged`'s rule alone | `python3 -c "import ast,pathlib;[print(f'{p}:{n.lineno}') for p in sorted(map(str,pathlib.Path('tools').glob('*.py')))+['references/review-cycle-phase-contract.py'] for n in ast.walk(ast.parse(pathlib.Path(p).read_text())) if isinstance(n,ast.FunctionDef) and 'Closure' in (s:=ast.unparse(n)) and ('DISCHARGEABLE_OUTCOMES' in s or 'discharged.get(' in s or '.discharges.get(' in s) and 'decided' not in s and '.decision' not in s]"` from the repository root; proxy: an AST reading of every function in `tools/*.py` and the phase contract that names a closure type and keys on the `discharged` rule (`DISCHARGEABLE_OUTCOMES`, `discharged.get(`, `.discharges.get(`) without reading the row's word (`decided`, `.decision`); negative control: the patched tree (`fix-CR-01.patch` at `4e6cbeb5`) → no output, and with two planted single-word siblings → `tools/round_close.py:9983` and `references/review-cycle-phase-contract.py:5472` (R4) | 2 instances: `tools/round_close.py:5066`, `references/review-cycle-phase-contract.py:5407`; target: 0 |

## Questions answered

1. **(a) Reproductions** (`test.log` R1, R1c, R2; base `4e6cbeb5`).
   - **How the repository was built** (R1, R1c). `repro_chain.py` builds a synthetic Goal package the way the fixtures build one: a real `git init`, committed lifecycle artifacts, and a ledger with committed open-ref snapshots. It runs in `docs/` and in `docs/plumbrule/`, with refs spelled folded and physically.
   - **The EFF shape** (`eff`):
     1. The first guide's IMPL-1 is verified.
     2. A closing outcome emits EFF-01 (`not read`).
     3. A one-card EFF guide is committed. Round 2 records its IMPL-1 `blocked` in the implementation report and the verification.
     4. O(2) holds EFF-01, and the operator commits a `landed` or `rejected` row on it.
     5. The shipped `round_close.py observe` writes O(3), and the shipped `resume --guide <EFF guide> --verification <its verification> --outcome <outcome> --outcome-accounting <json>` reads it.

     The guard admits the row: `finding guard: ok (2 findings, 2 cards, 0 open)`. Base reading (layout `new`, physical spelling, `rejected`; all six EFF cells read the same):

     ```text
     == shipped observe O(3): exit 0
        left: ["docs/audits/outcome-review-source-20260101-1600.md#EFF-01"] entered: [] target_subset: null
     == EFF guide, rejected: resume exit 0
        phase: "verify dirty"
        dirty: ["docs/impl-guides/effect-impl-guide-20260101-1700.md#IMPL-1"]
        verified: []
        repair_selection: ["docs/impl-guides/effect-impl-guide-20260101-1700.md#IMPL-1"]
        effect_pending: []
        outcome_pending: []
        open_target_ivs: []
        spent_rounds: 2
        cycle_complete: false
        next_action: "closing outcomes consumed; open target refs or dirty cards remain, so the cycle is not complete"
     ```

   - **`discharged` on the same card** is refused in every layout, so `observe` and `resume` refuse too:

     ```text
     ERROR: docs/plumbrule/audits/operator-decisions-20260101-1900.md: discharged decision on docs/audits/outcome-review-source-20260101-1600.md#EFF-01: the sole planning card docs/impl-guides/effect-impl-guide-20260101-1700.md#IMPL-1 is blocked, not `partial`, so it is not a card that has converged as far as it can; that is ordinary open work
     ```

   - **The OP shape** (`op`): a one-card package, IMPL-1 verified `blocked`, a `landed` or `rejected` row on OP-01, and O(2) through the shipped `observe`. All six cells read `phase: "verify dirty"`, `dirty: ["docs/impl-guides/guide.md#IMPL-1"]` and `repair_selection: ["docs/impl-guides/guide.md#IMPL-1"]`.
   - **The OP shape through `DeliveryFlowFixture`** (R2; a temporary, uncommitted module in the short-root clones). Each cell runs the first chain round with IMPL-1 `blocked`, commits the decision through the staged-role dispatcher (role `outcome-decision-merge`, exit 0), writes O(2) through `observe_round`, then runs `resume`. Legacy and new layouts, `landed` and `rejected`, each about 45 s; all four base cells read:

     ```text
     "O(2)": {"left": ["docs/audits/fixture-e2e-findings.md#OP-01"], "entered": []}
     "resume after O(2)": {"phase": "verify dirty", "dirty": ["docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md#IMPL-1"], "repair_selection": ["docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md#IMPL-1"], "spent_rounds": 1, "cycle_complete": false, "next_action": "same-guide selective repair; validate any measurement-correction supplement before admitting the attempt"}
     ```

   - **The card cannot converge after the decision** (`op-converge`). A repair round that verifies IMPL-1 makes the guard refuse the committed row:

     ```text
     ERROR: docs/audits/operator-decisions-20260101-1900.md: decision on docs/audits/source.md#OP-01 conflicts with docs/impl-guides/guide.md#IMPL-1; a rejection closes only work no active guide plans
     ```

   - **The end the base leaves** (R1c, EFF shape, legacy, `landed`). Two further shipped observations with nothing left to move:

     ```text
     == after O(5): resume exit 0
        phase: "blocked"
        dirty: ["docs/impl-guides/effect-impl-guide-20260101-1700.md#IMPL-1"]
        repair_selection: []
        spent_rounds: 2
        stop_reason: "stall"
        cycle_complete: false
        next_action: "STALL: operator must re-scope or end the work; no further attempt is admitted"
     ```

   - **Controls on the base.**
     - The partially closed card (`op-partial`: OP-01 decided, OP-02 open) and the late decision (`op-late`) stay dirty, as they must.
     - `eff-late` meets the existing held-ref order refusal: "O(3) omits held target ref … but its decision … was not committed by …, the commit that first wrote it".

2. **(b) Classification: a toolkit defect.** No contract requires the card to stay dirty, or the run to end BLOCKED, once the lifecycle has closed every Source by an admitted decision. The texts that bear on it:
   - `references/review-lifecycle.md`, abandoned planning: "A finding every one of whose planning cards ran and stopped short of `verified` is closable by an operator decision, because nothing is still doing that work." Also: "every card that is not superseded must carry a `partial`, `failed` or `blocked` outcome". And: "This narrows the rule above rather than excepting it, so it reaches `landed` on the same terms; `discharged` remains the only declared exception." The lifecycle says no one is doing the card's work. The machine keeps routing it as repair work (`repair_selection [IMPL-1]`).
   - The same file, `discharged`: "`resume` releases each named unverified card at the first O(n) omitting the finding; it keeps its outcome and refunds no round." This is the only release sentence, and it sits in the one bullet whose row names cards. A `landed` or `rejected` row has no card cell. The text says nowhere that those words leave a card dirty.
   - `references/prototype-delivery-phase-machine.md`, the conformance table's `verify clean` row requires "every target card cumulatively verified, no target IV open, global checks complete". The selection rule: "After a dirty pass, select exactly: 1. target cards whose latest non-abstaining measurement is `partial`, `failed`, or `blocked`". Read literally, both would also hold a discharged card. The oracle already narrows both: `_cards_settled` says "Every target card is verified or closed by a discharged-card closure", and `required_implementation_cards` subtracts `_card_closures`. Neither text names a word.
   - The same document, held target refs: "unless an admitted `## Finding decisions` row committed no later than the first ledger row, verification or guide omitting it closed it (the IV stays closed, verifies no card, refunds no round)". The ref release takes any admitted row. The card release is the sibling that does not.
   - `references/review-cycle-phase-contract.py`: "One target card whose every Source a committed `discharged` row closed on it." This docstring describes the implemented path. It is not a rule against the other words.
   - The one text that keeps a card dirty on purpose is `ParkedDecisionCard`: "A parked card leaves the repair selection while it stays a target and dirty, so it is never dropped and it still blocks SUCCESS." That is a card parked behind an unanswered decision-register question, not one whose Source the guard holds closed.
   - `CLAUDE.md`, Lifecycle, on `landed`: "It is no exception to the planned-work rule, so it can never drop planned work." Under abandoned planning the card is not planned work, which is why the guard admits the row. Releasing the card drops nothing: the guard refuses a decision on live planning (R6).

3. **(c) The class finding (CR-01).**
   - **Invariant.** A dirty card leaves the dirty set when the canonical finding reader holds every one of its Sources closed by an admitted decision row (any admitted word), committed before the observation that omits those Sources. It keeps its recorded outcome, is never verified, and refunds no round. A Source still open, or a decision committed after the observation, closes nothing. A decision on actively planned work stays refused by the guard.
   - **Sweep** (R4): the AST command in the row. Base: **2**, `tools/round_close.py:5066` (`_card_closures`) and `references/review-cycle-phase-contract.py:5407` (`_check_card_closures`). Patched: **0**. With two planted single-word siblings: **2** (`tools/round_close.py:9983`, `references/review-cycle-phase-contract.py:5472`).
   - **Read by hand and out of the class** (every one accepts all three words, or releases nothing):
     - `round_close._decision_closures` (`:4945`) and `_closed_after_stop` (`:5013`) build `TargetIVDecisionClosure` rows from `_decisions_by_identity`.
     - The oracle's `_check_decision_closures` (`:5303`) checks the word against `TARGET_IV_DECISION_WORDS`.
     - `wave_driver._validate_outcome_observation` (`:6334`, launch-outcome's observation check) drops decision-closed target refs through `_decisions_by_identity`.
     - `round_close._discharged_cards` (`:4719`) lists the residue cards a `discharged` row names; only that word names cards, and it releases nothing itself.
     - launch-outcome's gap-commit admission (`append_gap`, `wave_driver.py:7539`) reads `artifact.landed` because only `landed` carries a `Delivery commit`, and it admits a commit, not a card.
     - The progress display (`_progress_chain`) counts verified cards and releases nothing.
   - **Patch and tests.** `fix-CR-01.patch` is described in the row. Added tests:
     - `DecisionCardClosureContractTests`: the vocabulary equality; `landed` and `rejected` closures releasing a `blocked` card; the kept refusals (still open, `discharged` on `blocked`, a verified card, an unknown word).
     - `DecisionCardResumeTests`: the sole-Source OP cell; the consumer's EFF cell; and the controls for a partially closed card, a late decision and live planning.
   - **Does the consumer's unchanged resume reach `cycle_complete`?** On its shape, yes. The same `resume --outcome … --outcome-accounting …` call reads (R3; layout `new`, physical spelling, `rejected` shown, and all six EFF cells read the same):

     ```text
     == EFF guide, rejected: resume exit 0
        phase: "verify clean"
        dirty: []
        verified: []
        repair_selection: []
        effect_pending: []
        outcome_pending: []
        open_target_ivs: []
        spent_rounds: 2
        cycle_complete: true
        next_action: "cycle complete: clean verification chain and achieved closing outcomes; no terminal is owed (an attestation runs only on operator request)"
     ```

     The consumer's own history was not read, so its other state was not checked (see `## What was not done`).

4. **(d) A BLOCKED terminal would not have been the legal end.**
   - `references/prototype-delivery-phase-machine.md` (`## Terminal states`) lists what BLOCKED is: "Round bound, two-observation global stall, subject recurrence, scope, material-decision, operator, and global-check gates are terminal `blocked` states with the immutable handover above. They are not successful exhaustion."
   - `review-cycle/SKILL.md`: "**`stall`, `bound` and `gate` are each a `BLOCKED` terminal state; only `floor met` is not**". Its `floor met` row has the condition "no open ref of the cycle's own at or above the severity floor", and the report "converged at a clean verification chain plus achieved closing outcomes (`round_close.py resume` reports `cycle_complete`)".
   - In the consumer's report, O(10) leaves no target ref open ("`finding_guard.py open` holds no target ref"), no outcome is pending, and the decision is committed; R1 reproduces that state. So the floor's condition holds, and none of the BLOCKED stops' conditions does.
   - The operator gate the decision raised — "A proposed decision row (`rejected`, `discharged`, or `landed`). Only an operator-confirmed row closes a finding" — was answered by the committed row.
   - The transfer adapter requires "`Transfer cards` and `Target-open refs` … must exactly match the replayed dirty cards and open target refs". It is "for an operator decision that transfers the cycle's remaining work elsewhere". Using it would restate a decided card as moved work.
   - The same document bounds the gate route: "An open EFF and this proved gate can support `BLOCKED` with the real cost, never a fabricated stall or bound."
   - Every BLOCKED end the base leaves is the defect's artifact: a STALL after two observations with nothing to move (R1c), or BOUND after spending the budget on a card whose `verified` the guard would refuse (R1).

## Readings

- **Base:** R1 (reproduction matrix, 25 cells, both shapes and all three spellings), R1c (the stall), R2 (`DeliveryFlowFixture` cells, base half).
- **Patched:** R2 (patched half), R3 (the matrix), R4 (the sweep and its planted siblings), R5 (revert controls C0, C1, C2), R6 (the new and neighbouring closure tests), R7 and R7b (targeted modules and chain cells), R8 (lint), R9 (inline bound), R10 (`git apply --check` on the clean base clone), R11 (this report's staged gate).
- **Targeted tests** on the patched clone: 54 named modules and TestCases, one process and a fresh `TMPDIR` each, all exit 0 (R7). They are every module that names `round_close` or the phase contract outside the e2e matrix, plus `tests.test_finding_guard_2.AbandonedPlanningTests` and `tests.test_git_spawn_census`. Among them:
  - `tests.test_resume_closures` 43 (35 before), `tests.test_review_cycle_phase_contract` 277, `tests.test_round_close` 187, `tests.test_round_close_2` 130;
  - `tests.test_round_close_effect_branch` 23, `tests.test_round_close_outcome_resume` 53, `tests.test_round_evidence` 234;
  - `tests.test_wave_driver` 180, `tests.test_wave_driver_2` 112, `tests.test_terminal_owner` 47, `tests.test_terminal_owner_3` 47;
  - `tests.test_lifecycle_gate_dispatch` 125, `tests.test_lightweight_contract` 130 (the prose-assertion sweep included), `tests.test_skill_behaviour` 293.
- **Chain cells** on the patched short-root clone, one module per process (R7b): `tests.test_consumer_chain_e2e_3` (new discharge-residue, legacy target-IV replan) 162.3 s, `tests.test_delivery_flow_e2e_3` (legacy discharge-residue) 81.4 s and `tests.test_consumer_chain_e2e_4` (legacy and new landed) 141.5 s, all OK.
- **Revert controls** (R5).
  - C0 (the tests on base code): 15 failures and 4 errors. Every positive cell fails, and so does the late-decision test at its final release step; the partially closed and live-planning controls pass.
  - C1 (`landed` and `rejected` mapped to `DISCHARGEABLE_OUTCOMES`): 15 failures and 2 errors. Resume refuses with "a discharged-card closure closes a card recorded partial or failed, once … got …#IMPL-1".
  - C2 (the reader's `decided` rows removed): 15 failures, with the cards still dirty.
- **Lint** on the patched clone, all exit 0: `ruff format --check .` ("341 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files").
- **Staged gate** (R11). With the patch unstaged beside the draft, the dispatcher refuses before any subprocess (exit 1: "unstaged path tools/round_close.py: worktree status 'M' would differ from the staged measurement", and the same for the other two patched paths). With the patch's three paths restored to the reviewed commit and only the draft staged, it exits 0. Role `source`; gates `lossless`, `markdown-finding-reader`, `markdown-lightweight-reader`, `markdown-falsifiability-reader` and `markdown-report-reader`. The patch was then re-applied.

## What was not done

- **The consumer's repository was not read, and its own `resume` was not rerun.** Only its shape was reproduced. Whether its history holds anything else (another dirty card, an earlier stop, a ref outside the cycle) was not checked.
- **The EFF shape was not driven through `wave_driver.py prepare`, `close-round` and `launch-verify`.** The e2e harness has no EFF branch, and `prepare` takes no `--outcome`. The EFF cells ran on the synthetic repository through the shipped `observe` and `resume`; the OP cells also ran through `DeliveryFlowFixture`.
- **The whole suite was not run**, because the brief forbids the runner. The touched modules, every module naming the touched files, and three chain-cell modules were run.
- **`round_close.py terminal` was not run**, because it launches a protected owner. Whether a SUCCESS attestation follows from the released state is unmeasured; `resume` says "no terminal is owed".
- **The rule text was not amended.** `references/review-lifecycle.md` and `references/prototype-delivery-phase-machine.md` are mandatory-path files, so any byte change moves recorded context figures. The patch changes no mandatory-path bytes; see the open question below.
- **Out of this finding:** on the patched tree, two observations taken after `cycle_complete` still stall the cycle (R1c, patched arm). The loop ends at `cycle_complete`, so no driver takes them.
- **The sweep is static.** A release reader that receives its word set through a callable or another module's constant is not followed. The planted controls show the shapes it does see.

## Open operator questions

1. **Route.** `fix-CR-01.patch` does not fit the inline bound (R9). Take the full `/impl-guide` route, or the P1 integration route with `--targeted-gate`?
2. **Rule text.** Should the abandoned-planning bullet of `references/review-lifecycle.md` gain a byte-neutral sentence matching the `discharged` one: "`resume` releases each such card at the first O(n) omitting the finding; it keeps its outcome and refunds no round"? The alternative is to leave the release implied by "nothing is still doing that work".
3. **The consumer cycle.** Once the fix lands, should its unchanged step-4 `resume` be rerun there to confirm `cycle_complete: true`?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `DISCHARGEABLE_OUTCOMES` for the `discharged` word | one outcome set | the recorded `discharged` residue rule ("a `blocked` card could not run and may still converge"); the patch keeps it for that word only | `9a63b91e`; `test_a_failed_and_a_partial_card_close_together_and_blocked_is_refused` |
| `discharged`'s cited-card requirement (`_discharged_cards`) | 1 helper | the guard requires a `discharged` row to name every non-verified planning card; the reader keeps matching the named card | `_discharge_errors`, `test_a_discharge_naming_another_card_leaves_this_card_dirty` |
| `ParkedDecisionCard` staying dirty | 1 rule | it parks a card behind an unanswered question; no Source is closed | its docstring |
| The held-ref order refusal (`eff-late`) | 1 refusal | a held EFF may leave O(n) only once its decision is committed by that observation's first write | R1 `eff-late`; `test_resume_requires_the_decision_at_the_omitting_observations_first_write` |
| The guard's planned-work conflict after a later `verified` | 1 refusal | it is what makes a decided card unable to converge, and so why releasing it is right | R1 `op-converge`; `AbandonedPlanningTests` |

## Additive recommendations found and dropped

- **A byte-neutral sentence in `references/review-lifecycle.md`** naming the release for `landed` and `rejected`. It is documentation; routed to open question 2.
- **An EFF-branch cell in the `DeliveryFlowFixture` chain matrix.** The in-process EFF regression covers the reader. An e2e EFF branch would also need `prepare` to replay closing outcomes.
- **Renaming `DischargedCardClosure` and its `discharges` field to word-neutral names.** It is cosmetic, and it would rewrite existing tests and messages.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `4e6cbeb57c652aaca9e67187fc621143e7c608bf`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v152.md`
