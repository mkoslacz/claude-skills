# Implementation guide — EFF decision closure, a wholly refused delegated workstream, and receiptless blocked cards

**Toolkit version:** 16.7.0
**Source:** `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md`
**Generated:** 2026-10-25 22:42 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261025-2229.md`
**Acceptance sweep:** none

## Subject history and triage

Mateusz's mandate of 2026-10-25, "uruchom nową sesję claude code opus 5.5 high, bypass permissions i remote controllktóra zrobi 16.8.0 zgodnie z zakresem powyżej, za pomocą review cycle delegując standard i niżej do luny i będzie przyjmować nowe zgłoszenia tak jak ta (pragmatic review i add to cycle)", opens 16.8.0 (the root's `**Source:**`). The one root is `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md`: `OP-01` (high, the phase contract admits no decision closure for an `EFF-nn`), `OP-02` (medium, `close` without `--cards` hands `collect` a wholly refused delegated workstream's capture) and `OP-03` (high, asystent-2's consumer report relayed before planning: receiptless `blocked` cards stop `launch-verify` at `before-verifier`). The severity filter is `low`, so every finding clears it and each becomes one card. No finding is a persisting recurrence of an open ref: `finding_guard.py open` at the guide base lists 59 refs, this root's three and 56 others, none on these subjects. This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row; the decisions it relies on are already committed (`## Triage notes`). The root's proposal P1 (the measure-only-admitted shape) is not carded (G-102).

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany": every card's Definition of Done ends in the production effect its finding's `Read how` measures at the round's result commit, never in a unit test alone, and each card's new test fails against the guide's base, so reverting the fix turns a named test red.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| `OP-01`, an `EFF-nn` closed by a committed decision row | `8d48353a` (2026-09-29) admitted a committed decision closing a held target IV (`TargetIVDecisionClosure`), a direct commit; 16.7.0 `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md#IMPL-1` added the discharged-card closure on the same reader; no card named an effect finding | `IMPL-1` `verified` at `…-2135-verify-report-20261024-2150.md` (converged); the EFF gap is fresh (G-97 names it) | 0 |
| `OP-02`, a wholly refused delegated workstream at `close` | 16.7.0 `…-2135.md#IMPL-6` (`close` hands `collect` only an explicit card subset's captures, `docs/audits/pragmatic-review-report-v10.md#CR-04`); `docs/audits/pragmatic-review-report-v12.md#CR-02` (a partly admitted workstream's capture at its admitted prefix), closed `landed` by G-82 in `docs/audits/operator-decisions-20261024-0926-landed-rows.md` | `IMPL-6` `verified` at `…-2150.md`; v12 `CR-02` landed (both converged); v12 `CR-02` itself names the wholly refused shape as not measured (E-08), so it is fresh | 0 |
| `OP-03`, receiptless `blocked` cards at `before-verifier` | `docs/audits/pragmatic-review-report-v7.md#CR-02` (`a958094d`, the receiptless `failed` arm), closed `landed` by G-58/G-60 in `docs/audits/operator-decisions-20261023-1405-landed-rows-and-op-09-reading.md` | converged; no cycle weighed a `blocked` card (E-13), so it is fresh | 0 |

No subject reaches three attempted cycles or two attempted cycles each ending in a fresh finding, so the non-converging gate does not fire; every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. Every card is `standard`: none repeats a card that recorded `failed` or `partial`, and none names an architectural change. IMPL-2 (`OP-01`) was weighed against the architectural arm and stays `standard`: it widens one existing typed closure and its one reader (`_decision_closures`) to a second ref prefix and adds one consumer in the effect queue, as G-99 approves ("through the existing decision-closure reader; no second mechanism"); it creates no shared mechanism another card depends on, and `record_iteration`'s `decision_closures` argument keeps its type, so no contract between modules is rewritten. IMPL-1 (`OP-03`) is a one-predicate change and IMPL-3 (`OP-02`) a 24-line `close` change plus two tests. Standard cards run on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06` (economy and standard); no card is `high`, so nothing runs natively.

Wave derivation. Relation 1 is read as `cross_owner_import_relation_defects` reads it, over the module-scope imports of every owned test module:
- `tests/test_delivery_flow_e2e.py` (IMPL-3) imports `tools.round_close` (IMPL-2) and `tools.report_preflight` (IMPL-1) at module scope, and `tests/test_wave_driver.py` (IMPL-3) imports `tools.round_close`. So IMPL-3's tests read files two siblings change, and IMPL-3 must run after both.
- `tests/test_resume_closures.py` (IMPL-2) imports `tools.round_close` alone, and `tests/test_report_preflight.py` (IMPL-1) imports `tools.report_preflight` and `tools.round_evidence`, which no card changes.
- The relation is satisfied either by two ordered waves (IMPL-1 and IMPL-2 in wave 1, IMPL-3 in wave 2) or by one agent running IMPL-1, IMPL-2, IMPL-3 in that order. All three cards are `standard` and delegated, so one agent carries them at one tier and one executor; one wave saves a whole wave boundary (a second `close-round`, its integration lane over the importer closure of `tools/round_close.py`, `references/review-cycle-phase-contract.py` and `tools/report_preflight.py`, and a barrier) at the cost of running the two small cards serially before IMPL-3. The plan is one wave, one agent, writer-first order.
- Order inside the agent is also the delegated admission prefix: if IMPL-2 is refused in the executor without a `Fixed-by` commit, IMPL-3 "follows refused IMPL-2" and is refused with it, and both return as an exact repair. IMPL-1 first costs nothing: it is one predicate.

Relations 2 to 5. No card states a byte count, payload size or headroom over a sibling's path (relation 2). No card extends an artifact a sibling creates this round (relation 3). Relation 4 was derived by running `CLAUDE.md`'s context-budget one-liner, printing the whole list, over every scoped tracked path (`tools/report_preflight.py`, `tests/test_report_preflight.py`, `tools/round_close.py`, `references/review-cycle-phase-contract.py`, `tests/test_resume_closures.py`, `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_delivery_flow_e2e.py`): each prints `[]`, so no card reaches a mandatory path and no context figure moves; no fixture under `tests/fixtures/` binds a byte count to these files. No card's subject exists only after a sibling's removal (relation 5). No pair of Definition-of-Done claims is mutually unsatisfiable.

Wall clock. The release gate ran `tests.test_delivery_flow_e2e` (14 paths) in 664.6 s at `10e453e6`; IMPL-3's `test_refused_workstream` is one more delegated path of the same shape as `test_launcher_relaunch` plus `test_sibling_runs_close`, an estimated 40 to 60 s more on that host (sizing only; no card is measured against it).

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`; each card's own reading and tests are its measurement. Every card's test baseline is the 16.7.0 release gate's whole-tree run at `10e453e6`, whose `tools/`, `references/` and `tests/` trees equal the guide base.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated as decisions here: `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06` (economy and standard implementation in this session's invocation `claude-code:1258f657-43fe-4670-8028-1e2563a71196` runs on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline; `high` stays native; protected roles stay under the delegated capability floor); `docs/audits/operator-decisions-20261025-2250-root1-authoring-choices.md#G-98` (this cycle's own `cycle_complete: true` is its `floor met` acceptance, a production observation recorded in IMPL-2's card and the closing ledger, never `OP-01`'s emission value), `#G-99` (an EFF closed by a `rejected`, `discharged` or `landed` row leaves the effect queue at the first observation that omits it, read from a decision report already committed when that observation was first written, through the existing decision-closure reader, with no second mechanism; approved criteria for IMPL-2), `#G-100` (`close` / `close-round` without `--cards` derives the card selection itself, drops a wholly refused delegated workstream's capture, records the refused cards as not admitted and reaches `collect` ok with status `partial`; approved criteria for IMPL-3), `#G-101` (`OP-01`'s accounting input is the byte copy in this cycle's evidence root, SHA-256 `3c2ee2da5acf6ac9f098e44617bfeb0c603eef4c4d8cb7e6868c3be509f1402b`, present at both `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/inputs/outcome-accounting-16.7.0.json` and the reading's own `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/inputs/outcome-accounting-16.7.0.json`) and `#G-102` (proposal P1, the measure-only-admitted shape, is deferred and is no card).

One choice the source left to the planner, taken here and not an operator decision: `OP-01`'s execution preview says "The planner decides whether the existing closure record carries the `EFF-` prefix or a sibling of it does". IMPL-2 widens the existing `TargetIVDecisionClosure` record to carry an `EFF-` ref: one record, one reader, one store (`_decision_closures`), so the existing refusal of a closed ref re-entering the target lineage covers a closed EFF too, and no caller or test of the record changes.

Source assumptions carried into cards: A-01 (the reading scripts, controls and inputs under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/` stay byte-identical until the closing outcome; `shasum -a 256 -c SHA256SUMS` there read every file `OK` at planning, `SHA256SUMS` SHA-256 `c466b31089af9dfced171f484c45014466f9e562f3dec84d8d3c50fc8576c616`), A-02 (`OP-01`'s arms replay only committed 16.7.0 data), A-03 (`OP-02`'s reading reaches the path's steps through the module's `run_toolkit_step`, so IMPL-3 keeps that helper's positional signature and step log), A-04 (`OP-02`'s `target=met` branch is first exercised by the delivered path), A-05 (an inadmissible decision row is a guard identity error, so the `inadmissible` arm refuses at `observe/open`), A-06 (`OP-03`'s acceptance reads the shared predicate; the consumer's `launch-verify` rerun is a production observation).

No card introduces a new shared mechanism (Step 5), so the guide carries no `## New Patterns This Guide Introduces` table: IMPL-2 widens an existing typed closure, IMPL-1 widens one predicate, and IMPL-3 derives a selection `close` already accepts from `--cards`.

Outside this guide's scope, and named so their absence is not read as completion: every other ref `finding_guard.py open` lists at the guide base (56 at `882d9b26`, among them `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-02` to `#EFF-05` and the legacy `IV-nn` refs of 2026-08); the scope gate admits none of them without an operator answer.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-03` | `wave_driver.py launch-verify` → `report_preflight.receiptless_cards` → its default card selection, and `--before-verifier` → `verifier_readiness_errors` → `round_evidence.collection_reaches` and `_skipped_card_errors`; IMPL-1, Agent 1 | `OP-03` reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-01` | `round_close.py resume` → `resume_machine` → the observation replay's `_decision_closures` → the phase contract's `record_iteration` → the effect queue and `cycle_complete`; IMPL-2, Agent 1 | `OP-01` reading; this cycle's own closing `resume` (G-98, production observation) | Orchestrator integrator |
| `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-02` | `wave_driver.py close-round` → `close` → `collect_and_write` → `round_evidence.py collect`; the published gate block → `tools/concurrent_test_run.py` at depth `full` → `tests/test_delivery_flow_e2e.py` `test_refused_workstream`; IMPL-3, Agent 1 | `OP-02` reading | Orchestrator integrator |

## Cards

### IMPL-1: A `blocked` card that no collected writer names is exempt from receipt coverage, as a `failed` one is

**Source:** `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-03`
**Severity/Priority:** high
**Workstream:** A — Delivery closure seams
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5750 tests in 2484.1s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `10e453e6b5c61bf31ef9c86b2713ae4c2f723858` (the 16.7.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/release-gate.log`, SHA-256 `11a9b069c13251e3b1bbb8570259c5b276622265493d7e1ffe14e380908da71e`); the guide's base `882d9b26dd257999e4e5567b2e2ad3f19c3b6a19` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 10e453e6 882d9b26 -- tools references tests` prints nothing). Modules: `tests.test_report_preflight` 103.1 s; the seconds figures are retained only to size the run.

#### Context

`report_preflight.receiptless_cards` (`tools/report_preflight.py` near 1471) names the cards exempt from receipt coverage: every `skipped` card, and every `failed` card that no collected receipt names. `blocked` is an allowed card outcome (`start-impl/SKILL.md`: "Allowed outcomes: `implemented`, `failed`, `skipped`, `blocked`"), and a card that was never launched, or a decision-needed card with no writer, cannot carry a receipt, yet the predicate never exempts it. Both callers follow the predicate: `verifier_readiness_errors` (near 1500) demands `collection_reaches` coverage for every non-exempt card and runs `_skipped_card_errors`' origin check over the exempt set, and `wave_driver.launch_verify` (`tools/wave_driver.py` near 6542) drops the exempt set from its default card selection. `docs/audits/pragmatic-review-report-v7.md#CR-02` (`a958094d`) added the `failed` arm and weighed no `blocked` card. asystent-2 keeps `blocked` deliberately, as the true state that drives exact repair selection, so relabelling an outcome is not a fix (B-06).

#### Reading at guide time

`docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-03` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/blocked_receiptless.py tools/report_preflight.py` — from the toolkit repository root; script SHA-256 `4fe9f77633d07758d3e42d4716d417af10efa4c4eb655446a0964dcfd9345a5d`. It imports `tools.report_preflight` from the tree that holds the named file and calls `receiptless_cards` on literal inputs. **Arm `i0b1`** uses the 15 Card results of the consumer's report at `57cdc68` and the card lists of the four receipts in that launch's `readiness.json`. **Arm `blocked-with-writer`** is a `blocked` card that a collected receipt names. **Arm `implemented-without-receipt`** is an `implemented` card that no receipt names. `missing` is computed as `collection_reaches` computes it: the non-exempt cards minus every card a receipt names. The reading is exact and structural: a returned set and a set difference. Positive control: `controls/standin-blocked-like-failed.diff` applied in a disposable clone → `i0b1: receiptless=[IMPL-163,IMPL-164,IMPL-167,IMPL-169,IMPL-170,IMPL-171,IMPL-172,IMPL-173,IMPL-174,IMPL-175,IMPL-176,IMPL-177] missing=[]; blocked-with-writer: receiptless=[] missing=[]; implemented-without-receipt: receiptless=[] missing=[IMPL-2]`

Value at emission: At `178550df`: `i0b1: receiptless=[IMPL-163] missing=[IMPL-164,IMPL-167,IMPL-169,IMPL-170,IMPL-171,IMPL-172,IMPL-173,IMPL-174,IMPL-175,IMPL-176,IMPL-177]; blocked-with-writer: receiptless=[] missing=[]; implemented-without-receipt: receiptless=[] missing=[IMPL-2]`; after this finding: `i0b1: receiptless=[IMPL-163,IMPL-164,IMPL-167,IMPL-169,IMPL-170,IMPL-171,IMPL-172,IMPL-173,IMPL-174,IMPL-175,IMPL-176,IMPL-177] missing=[]; blocked-with-writer: receiptless=[] missing=[]; implemented-without-receipt: receiptless=[] missing=[IMPL-2]`

Recorded at emission by the root's drafter at `178550df006d30f69e07148f1f9ad5323e79840d` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/out/op03.txt` (SHA-256 `8918b4dac45e6d74c6ed823844d7e1528dde56fc4ec3603b88172a27254fb284`), and the positive control in `out/op03-positive-control.txt` (`f093a31c27b43644bfb3b667cdc2b9394cd9f2008eaca3209e0432013fcf3d35`), both pinned in that directory's `SHA256SUMS`, which reads every file `OK` at planning. The bytes the reading measures are unchanged at the guide base (`git diff --stat 178550df 882d9b26 -- tools references tests` prints nothing), so the emission value is the guide-time value and the reading was not re-run.

#### What to do

1. In `receiptless_cards`, exempt a `blocked` card exactly as a `failed` one: only when no collected receipt names it. Leave the `skipped` arm, the `failed` arm and `_skipped_card_errors`' origin check unchanged, and update the two docstrings that say "skipped or failed" (`receiptless_cards`, `_skipped_card_errors`) so they name `blocked` too.
2. Leave `launch_verify` and `verifier_readiness_errors` byte-unchanged: both read the predicate.
3. Follow the pattern in: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/controls/standin-blocked-like-failed.diff` (one line, `outcome in {"failed", "blocked"}`).
4. Add the tests below to `tests/test_report_preflight.py`, beside `test_a_failed_receiptless_card_cannot_hide_bytes_before_the_collection`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/report_preflight.py`, `tests/test_report_preflight.py`
- New files: none
- Dependencies: none
- Named by the source's Area cell and changed by no step: `tools/wave_driver.py` (`launch_verify` calls `receiptless_cards` and follows it with no byte change; IMPL-3 owns the file in this agent)

#### Definition of Done
- [ ] A test shows `receiptless_cards` exempts a `blocked` card that no collected receipt names, leaves a `blocked` card that a collected receipt names out of the exempt set, and never exempts an `implemented` card without a receipt; the first case fails against the guide's base `882d9b26`.
- [ ] A test shows `verifier_readiness_errors` reports no `missing card receipts` error for a committed implementation report whose only uncollected card is `blocked`, and still returns the origin error when product bytes lie before the collection's origin, as `test_a_failed_receiptless_card_cannot_hide_bytes_before_the_collection` shows for a `failed` card.
- [ ] Every existing `tests.test_report_preflight` test passes unchanged at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-03`'s reading, run from the toolkit repository root at the round's result commit, prints exactly `i0b1: receiptless=[IMPL-163,IMPL-164,IMPL-167,IMPL-169,IMPL-170,IMPL-171,IMPL-172,IMPL-173,IMPL-174,IMPL-175,IMPL-176,IMPL-177] missing=[]; blocked-with-writer: receiptless=[] missing=[]; implemented-without-receipt: receiptless=[] missing=[IMPL-2]`.

#### Edge cases
- A `blocked` card that a collected receipt names stays among `collection_reaches`' required cards, so a missing commit for it is still reported (the `blocked-with-writer` arm reads `receiptless=[]`).
- A receiptless `blocked` card whose attempt has product bytes before the collection's origin is refused by `_skipped_card_errors`' origin check exactly as a receiptless `failed` card is.
- The report's `blocked` outcomes are read as recorded; no outcome is rewritten or relabelled.
- `launch-verify` without `--cards` leaves a receiptless `blocked` card out of its selected cards because it calls this predicate; not tested in this card's modules, and why: its acceptance reads the shared predicate (A-06), and the consumer's rerun of `launch-verify` on the I0b-1 report is the production observation.

#### Test scenarios
- **Unit:** `receiptless_cards` over results `{IMPL-3: blocked, IMPL-4: blocked, IMPL-5: implemented}` and one collected receipt naming `IMPL-4` returns exactly `{IMPL-3}`; at the guide's base it returns the empty set.
- **Integration:** `verifier_readiness_errors` over a committed report with one `implemented` card a collected writer names and one `blocked` card no writer names returns no `missing card receipts` error; the same report with a product byte committed before the collection's origin returns the origin error.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3

### IMPL-2: A committed decision row closes a queued `EFF-nn` at the first observation that omits it

**Source:** `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — Delivery closure seams
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5750 tests in 2484.1s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `10e453e6b5c61bf31ef9c86b2713ae4c2f723858` (the 16.7.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/release-gate.log`, SHA-256 `11a9b069c13251e3b1bbb8570259c5b276622265493d7e1ffe14e380908da71e`); the guide's base `882d9b26dd257999e4e5567b2e2ad3f19c3b6a19` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 10e453e6 882d9b26 -- tools references tests` prints nothing). Modules: `tests.test_resume_closures` 62.6 s, `tests.test_review_cycle_phase_contract` 25.1 s; the seconds figures are retained only to size the run.

#### Context

`round_close.resume` (`tools/round_close.py` near 6933) reports `cycle_complete` true only when closing outcomes ran, `machine.outcomes.empty`, no target ref is open, no card is dirty and nothing stopped (near 6828). In `references/review-cycle-phase-contract.py`, an `EffectBatch` (near 1120) leaves `OutcomeQueue.effect_pending` (near 4114) only through an effect outcome that emits no EFF (`finish_outcome`, near 6936), a not-read recovery (`finish_not_read_recovery`) or an effect replan (`accept_effect_guide`); no decision path exists. The decision-closure reader already exists: `_decisions_by_identity` (near 4320) returns every decision row the canonical reader admitted, EFF identities included, and `_decision_closures` (near 4523) turns the held target IVs an observation, verification or replan omits into typed `TargetIVDecisionClosure` rows (contract near 1215), read from a lifecycle corpus identical to HEAD and from decision reports that held their committed bytes at the omitting artifact's first write; `record_iteration` (near 5331) consumes them. `TargetIVDecisionClosure` accepts only `IV-` refs and `DischargedCardClosure` closes cards, so on the 16.7.0 chain G-96 closes `EFF-01` `landed`, the closing O(3) written after it omits `EFF-01`, and `resume` still holds it queued; 16.7.0 was released by decision (G-97). G-99 approves the mechanism: the held target-IV rule unchanged, through the existing reader, no second mechanism. This card's triage line weighed the architectural arm and stays `standard` (`## Subject history and triage`).

Production observation (G-98), not a Definition-of-Done bullet and not `OP-01`'s acceptance reading: this 16.8.0 cycle's own closing `round_close.py resume`, with its ledger and closing outcomes, reports `cycle_complete: true` (its `floor met` terminator); the orchestrator records it in the closing ledger.

#### Reading at guide time

`docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-01` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/resume_eff_decision.py tools/round_close.py` — from the toolkit repository root; script SHA-256 `f73345f1976e3936ef24083bb4010d8ae6174c119c122fb5658cff377604ecd6`. Its input `inputs/outcome-accounting-16.7.0.json` (SHA-256 `3c2ee2da5acf6ac9f098e44617bfeb0c603eef4c4d8cb7e6868c3be509f1402b`) is a byte copy of the accounting the closing outcome cited, `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/outcome-accounting.json`. The measured tree's `tools/round_close.py` runs `resume`, with the 16.7.0 ledger, RESUME-01 and the four closing outcomes, against `git clone --shared` data clones pinned at `10e453e6` (`decided`, and `inadmissible` plus one scratch commit that replaces G-96's `Delivery commit` cell with an unresolvable SHA) and at `cdaac682` (`no-decision`). The reading is exact and structural: `resume`'s exit status and its JSON fields `cycle_complete` and `effect_pending[].refs`. `phase` and refusal text are display. It takes about 4 min.

Value at emission: At `178550df`: `decided: complete=no cycle_complete=false effect_pending=[EFF-01] (phase=effect plan); no-decision: complete=no cycle_complete=false effect_pending=[EFF-01] (phase=effect plan); inadmissible: complete=no refused exit=1 (round close blocked: observe/open: exit 1: ERROR: docs/audits/operator-decisions-20261025-2010-eff01-landed.md: landed decision on docs/audits/outcome-review-operator-findings-20261023-1707-e2e-delivery-flow-gate-20261025-1958.md#EFF-01 names deadbeefdeadbeefdeadbeefdeadbeefdeadbeef in delivery commit, which is not a commit in this repository; a commit-shaped token is not a commit)`; after this finding: `decided: complete=yes cycle_complete=true effect_pending=[]`, while the `no-decision` and `inadmissible` arms read exactly as at emission

Recorded at emission by the root's drafter at `178550df006d30f69e07148f1f9ad5323e79840d` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/out/op01.txt` (SHA-256 `44f2cde819f6bf0386737751884f063538a7ba7e3bfed4da5dc1374eb93fac4b`, 221 s), with each arm's raw `resume` stdout and stderr in `out/op01-raw/`; the `decided` arm's stdout is byte-identical to the coordinator's 16.7.0 baseline `c18-20261025/baseline/resume-16.7.0.json` (E-03). All are pinned in that directory's `SHA256SUMS`, which reads every file `OK` at planning. The bytes the reading measures are unchanged at the guide base (`git diff --stat 178550df 882d9b26 -- tools references tests` prints nothing), so the emission value is the guide-time value and the reading was not re-run.

#### What to do

1. In `references/review-cycle-phase-contract.py`, let the existing `TargetIVDecisionClosure` record carry an `EFF-` ref as well as an `IV-` ref: the same four fields and the same validation of the canonical `docs/audits/` decision report, the decision word and the full commit SHA. Keep the class name and every public function name, so no caller changes; the corpus sweep `tests.test_review_cycle_change_brief_contract` reads each entry point's `def` line from the phase contract. This is the planner's choice the source's execution preview left open (`## Triage notes`).
2. In `record_iteration`, admit an `EFF-` closure only for a ref queued in `outcomes.effect_pending` (never the outcome currently running) and only at an observation whose O(n) omits it (the existing `decision_closed & snapshot.open_set` refusal). Remove each closed ref from its batch, drop a batch left empty, and keep the queue's order. When the queue drains and no root is pending, leave `Phase.EFFECT_PLAN` for `Phase.OUTCOME` and sync the effect pointers as `finish_outcome` does when its last batch drains. Otherwise the next batch's source stays the effect source. The ref leaves the target open set; it keeps its place in the cycle's target lineage, and the outcome reports, spent rounds and cost stay as they are. A closed EFF is recorded in the same `_decision_closures` store, so the existing re-entry refusal covers it.
3. Keep the verification and replan boundaries releasing held IVs only: an `EFF-` closure handed to `accept_verification` or `accept_target_iv_guide` is refused.
4. In `tools/round_close.py`'s `resume_machine`, the observation replay's existing `_decision_closures` call (near 6478) receives the omitted queued EFF refs as well as the omitted held IVs: `effect_pending_refs(machine)` minus the observation's open set, with the same O(n) first-write anchor. Adjust that function's docstring, and its "held target IV" refusal wording, so it names a held target ref. Add no second reader, registry or state.
5. Add the tests below to `tests/test_resume_closures.py`, which imports `tools.round_close` alone at module scope and loads the phase contract through `round_close`'s own loader. For the resume-level fixture (a closing outcome that emits `EFF-01`, with its entering-ref accounting), extend this module's `Cycle` fixture. Follow `ScopedNotCheckedResumeTests.closing_report` here and `OutcomeResumeFixture` in `tests/test_round_close_outcome_resume.py`, which you read but do not edit.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tests/test_resume_closures.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A contract test shows a machine in `effect plan` with `EFF-01` queued, given an observation that omits it and a `TargetIVDecisionClosure` for it, reaches `outcome` with `outcomes.empty` true, while the same observation without the closure leaves it in `effect plan` with `EFF-01` queued; the closure case fails against the guide's base `882d9b26`.
- [ ] A contract test shows one batch of two queued EFF refs with a closure for only one keeps the other queued, at the queue's head, in `effect plan`.
- [ ] A contract test shows the contract raises `EvidenceViolation` for an EFF closure of a ref the observation's O(n) still lists, for one of a ref not queued, and for one handed to `accept_verification`, and refuses a closed EFF re-entering the target lineage at a later observation.
- [ ] A resume-level test shows `resume` over a fixture cycle whose closing outcome emitted `EFF-01`, then a committed `landed` decision row for it, then an observation omitting it, prints `"cycle_complete": true` and an empty `effect_pending` with `spent_rounds` unchanged, and the same fixture checked out at the commit before the decision prints `EFF-01` in `effect_pending` and `"cycle_complete": false`.
- [ ] A resume-level test shows a decision committed after the first write of the observation that omits `EFF-01` makes `resume` refuse with `_decision_closures`' "was not committed by" refusal, and an uncommitted decision report makes it refuse under the lifecycle-corpus-identical-to-HEAD rule, as for a held IV.
- [ ] `tests.test_review_cycle_phase_contract` (its `TargetIVDecisionClosureTests` among them), `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_round_close_outcome_resume`, `tests.test_round_close_effect_branch` and `tests.test_global_gate_resumption` pass unchanged at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-01`'s reading, run from the toolkit repository root at the round's result commit, prints `decided: complete=yes cycle_complete=true effect_pending=[]` (its `(phase=…)` suffix is display), `no-decision: complete=no cycle_complete=false effect_pending=[EFF-01] (phase=effect plan)` and `inadmissible: complete=no refused exit=1 (round close blocked: observe/open: exit 1: ERROR: docs/audits/operator-decisions-20261025-2010-eff01-landed.md: landed decision on docs/audits/outcome-review-operator-findings-20261023-1707-e2e-delivery-flow-gate-20261025-1958.md#EFF-01 names deadbeefdeadbeefdeadbeefdeadbeefdeadbeef in delivery commit, which is not a commit in this repository; a commit-shaped token is not a commit)`, the two controls exactly as at emission.

#### Edge cases
- An EFF with no decision row stays queued whether or not an observation omits it, and `resume` prints it in `effect_pending`.
- A decision row the canonical reader refuses makes `resume` exit 1 at `observe/open` before any replay, as the `inadmissible` arm reads at emission (A-05).
- A closed EFF verifies no card, refunds no round and keeps its outcome report's accounting; `spent_rounds` and `verified` read the same with and without the closure.
- Held target-IV closures behave exactly as before: every `TargetIVDecisionClosureTests` test passes unchanged.
- An EFF of the second batch closed while the first batch stays queued leaves the first batch's source as the effect source and the phase `effect plan`.

#### Test scenarios
- **Unit:** the phase contract, given an `effect plan` machine whose queue holds `…#EFF-01`, an observation omitting it and `TargetIVDecisionClosure(ref="…#EFF-01", decision="landed", …)`, reaches `outcome` with an empty queue; without the closure it stays `effect plan`; a closure for an EFF the O(n) lists raises `EvidenceViolation`.
- **Integration:** `round_close.py resume --outcome … --outcome-accounting …` over a fixture cycle (closing outcome emitting `EFF-01`, committed `landed` decision, later observation omitting it) prints `"cycle_complete": true`; the same fixture where an observation listing `EFF-01` precedes the decision and the next observation omits it prints `"cycle_complete": true` too; checked out at the commit before the decision, it prints `EFF-01` in `effect_pending`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3

### IMPL-3: `close` without `--cards` leaves a wholly refused delegated workstream out of `collect`, proved by a release-gate path

**Source:** `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — Delivery closure seams
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5750 tests in 2484.1s across 116 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `10e453e6b5c61bf31ef9c86b2713ae4c2f723858` (the 16.7.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/release-gate.log`, SHA-256 `11a9b069c13251e3b1bbb8570259c5b276622265493d7e1ffe14e380908da71e`); the guide's base `882d9b26dd257999e4e5567b2e2ad3f19c3b6a19` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 10e453e6 882d9b26 -- tools references tests` prints nothing). Modules: `tests.test_delivery_flow_e2e` 664.6 s, `tests.test_wave_driver` 628.5 s; the seconds figures are retained only to size the run.

#### Context

`close` (`tools/wave_driver.py` near 3234) admits each delegated run of the close (`_admit_delegated_run`). Its `collect_and_write` (near 3379) filters writer captures only by an explicit `--cards` (`inputs.cards`), and re-derives a capture at the admitted prefix only for a workstream whose receipt has commits (`admitted_heads`, `docs/audits/pragmatic-review-report-v12.md#CR-02`). `workflow_codex.close_receipts` (`tools/workflow_codex.py` near 1602) appends no receipt for a workstream with no admitted card, so that workstream's capture reaches `collect` unchanged, and `round_evidence.py collect` refuses whenever the workstream committed bytes. The close-round handover's `next_command` then repeats the failing call, so only an operator who types `--cards` recovers (asystent-2 run 4, then runs 5 and 6, E-06). G-100 approves the route: `close` derives the card selection itself when `--cards` is absent. `tests/test_delivery_flow_e2e.py`, the release-gate flow module at depth `full`, sends every toolkit step through the module-level `run_toolkit_step` and has no refused-workstream path; its one delegated path is `test_launcher_relaunch`, and that helper treats any JSON `status` other than `ok` as a failure.

#### Reading at guide time

`docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-02` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/refused_workstream_reading.py tests/test_delivery_flow_e2e.py` — from the toolkit repository root; script SHA-256 `ab243f8475d69f10260b5217ff1d6aa19a805a56e752b58a3c15e8e03579627a`. It imports the measured tree's module and runs exactly `DeliveryFlowE2ETests.test_refused_workstream` in-process, wrapping the module's `run_toolkit_step`. After each `wave_driver.py close-round` step of that path, pass or fail, it reads that step's own records from disk: the newest `close-round-<wave>-run-<n>.json`, close's JSON (`close-round/NN-close.out`), the `close-round/capture-*.json` writer captures and, after a successful collect, `collect.json`. The reading is exact and structural over JSON fields. Its verdict `target=met` needs the test to pass and one step without `--cards`, over a wholly refused workstream with bytes, that either reaches `collect=ok` with the capture not handed to collect and every refused card absent from the collected manifest, or hands a differing `next_command` whose own close-round step reaches `collect=ok`. Negative control: `--path collect_adoption` → `collect_adoption=pass target=unmet; close-round[1] cards=no wholly-refused=none to-collect=False collect=ok not-admitted=[] next=differs/collect=not-run`. Extraction control over asystent-2's run-6 records (`controls/observe_consumer_records.py`) → `run-6: close-round[1] cards=yes wholly-refused=Agent 1(IMPL-163 IMPL-164; bytes=True) to-collect=False collect=ok not-admitted=[IMPL-163,IMPL-164] next=rerun-same target=unmet`

Value at emission: At `178550df`: `refused_workstream=missing target=unmet`; after this finding: `refused_workstream=pass target=met; close-round[1] cards=no wholly-refused=<the path's refused workstream>(<its cards>; bytes=True)` followed by either `to-collect=False collect=ok not-admitted=[<every refused card>]` or `next=differs/collect=ok`

Recorded at emission by the root's drafter at `178550df006d30f69e07148f1f9ad5323e79840d`, from a clean `git clone --shared` whose `git status --porcelain` was empty afterwards, in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/out/op02.txt` (SHA-256 `131711c0c53e0515c223c593d10117783262623391c053e9932220daaa323e07`), with the negative control in `out/op02-negative-control.txt` (`03056e46eef1494baa367fc327afd63d2f9f60f3aed7c41e323c8c7f67448b54`). The mechanism readings this card's Context relies on are E-09 of the root, run by `controls/mechanism_refused_workstream.py` (`68edd2ef39b63cb909a1c3ca2d97f2d9ea32732b0892882827d935e726204bb5`) on `tests.test_wave_driver.DelegatedAndSiblingCloseTests`' fixture: at the head, `mechanism[wholly-refused]: status=failed collect=failed(round evidence blocked: admitted tree changed paths differ from terminal writer union) admission=partial capture-to-collect=[Agent 1,Agent 2,integration] refused=[IMPL-1,IMPL-2]` (`out/op02-mechanism-at-178550df.txt`); dropping the capture alone, `collect=failed(round evidence blocked: captures do not cover every wave agent exactly once; retry with --cards <card ids> to collect only the affected agents)` (`out/op02-mechanism-drop-capture-only.txt`); with the card-selection stand-in, `mechanism[wholly-refused]: status=partial collect=ok admission=partial capture-to-collect=[Agent 2,integration] refused=[IMPL-1,IMPL-2]` (`out/op02-mechanism-with-standin.txt`). All are pinned in that directory's `SHA256SUMS`, which reads every file `OK` at planning. The bytes these readings measure are unchanged at the guide base (`git diff --stat 178550df 882d9b26 -- tools references tests` prints nothing), so the emission values are the guide-time values and the readings were not re-run.

#### What to do

1. In `close`, when no `--cards` is given and delegated admission refused every card of a workstream, select the cards of every other declared agent of the close's runs, exactly as an explicit `--cards` would. A workstream counts as wholly refused when it appears in a run's refusals and in no receipt of any run of the close. Use that selection for the capture filter in `collect_and_write` and for `collect_flags`. Follow the pattern in: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/controls/standin-select-admitted-cards.diff` (`close`: 24 added lines, 1 removed; E-09).
2. Keep everything else as it is:
   - an explicit `--cards` wins unchanged;
   - a partly admitted workstream keeps its admitted-prefix capture;
   - a close whose every delegated workstream is refused still raises its admission error;
   - the refused cards stay in close's `delegated_admission.refusals`;
   - `collect`'s union equality and the retry route for refused cards stay unchanged.

   The measure-only-admitted shape (P1) is out of scope (G-102).
3. Add a `DelegatedAndSiblingCloseTests` test to `tests/test_wave_driver.py`, in the shape of `test_partial_admission_collects_each_writer_at_its_last_admitted_commit` as `controls/mechanism_refused_workstream.py` builds it: Agent 1 commits bytes and is refused for every card, Agent 2 is admitted, and no `--cards` is given.
4. Add `test_refused_workstream` to `DeliveryFlowE2ETests` in `tests/test_delivery_flow_e2e.py`. Put both agents in one wave (`_rewrite_plan(both_in_wave_one=True)`) and prepare them through the Workflow delegated pipeline (`_workflow_prepare` and the fixture executor act). Stub Agent 1's executor return as a failure of its card after committing bytes in its worktree, with no `Fixed-by` commit. Stub Agent 2's as a success with a commit, with the wrapper outputs, launcher returns, integrator tables, records and Workflow transcripts that `_delegated_measure_only_return` and `_workflow_transcript` build. Then run `close-round 1 <run>` with no `--cards` through `self.close_round`, so the step goes through `run_toolkit_step`, and assert its status `partial`, its collect step `ok`, and Agent 1's card absent from `collect.json`'s manifest.
5. Give `run_toolkit_step` an explicit expected-status keyword for this path. Keep its positional signature `(case, path, step, script, arguments, …)`, its exit and JSON checks for every other path, and its `PLUMBRULE_E2E_STEP_LOG` record unchanged, because `OP-02`'s reading wraps it (A-03). No real Codex or Claude call; every fixture, run and records directory lives under the module's temporary directory.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_delivery_flow_e2e.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new `DelegatedAndSiblingCloseTests` test shows `close` with no `--cards`, over a wave whose Agent 1 was refused for every card after committing bytes, returns status `partial`, a `collect` step `ok` whose `--capture` arguments omit Agent 1's capture, and Agent 1's cards in `delegated_admission.refusals`; it fails against the guide's base `882d9b26`.
- [ ] Every existing `DelegatedAndSiblingCloseTests` and `CloseRoundTests` test passes unchanged, among them `test_partial_admission_collects_each_writer_at_its_last_admitted_commit` and `test_the_final_readings_follow_the_round_s_declared_card_subset`.
- [ ] `tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_refused_workstream` passes at the round's result commit and fails against the guide's base `882d9b26` with a failure message naming `refused_workstream/close-round`; every other path of the module passes unchanged.
- [ ] Every logged step of the new path is a completed subprocess of this checkout's `tools/wave_driver.py` or `tools/round_close.py` run through `run_toolkit_step` with its exit asserted; the module imports no `unittest.mock` and launches no `claude` or `codex` executable; `git status --porcelain` of the toolkit checkout reads the same before and after a run of the module.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit; the implementation report records `tests.test_delivery_flow_e2e`'s own seconds from that run (sizing only).
- [ ] Production effect: `OP-02`'s reading, run from the toolkit repository root at the round's result commit, prints `refused_workstream=pass target=met; close-round[1] cards=no wholly-refused=<the path's refused workstream>(<its cards>; bytes=True) to-collect=False collect=ok not-admitted=[<every refused card>]` (its `next=` segment is not part of the target), and its negative control `--path collect_adoption` prints `collect_adoption=pass target=unmet; close-round[1] cards=no wholly-refused=none to-collect=False collect=ok not-admitted=[] next=differs/collect=not-run`, as at emission.

#### Edge cases
- With `--cards` given, `close` hands `collect` exactly the captures of that selection's writers, as before.
- A partly admitted workstream's capture still reaches `collect` at its last admitted commit (v12 `CR-02`).
- When every delegated workstream of the close is refused, `close` still raises its admission error rather than selecting an empty card set.
- A workstream refused for every card that committed no bytes is left out the same way, and `collect` passes.
- No refused card is admitted: each stays in `delegated_admission.refusals` and is absent from `collect.json`'s manifest.

#### Test scenarios
- **Unit:** `close` with no `--cards`, given captures for Agent 1 and Agent 2 and an admission that refuses Agent 1's `IMPL-1` and `IMPL-2` and admits Agent 2's `IMPL-3`, returns status `partial` and a `collect` argv whose `--capture` agents are exactly Agent 2 and the integration capture.
- **Integration:** `test_refused_workstream` drives `prepare` → stub delegated returns → `close-round` with no `--cards`; with `PLUMBRULE_E2E_STEP_LOG` set, its close-round record is a completed toolkit subprocess, and `collect.json`'s manifest names Agent 2's card and not Agent 1's.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. The one agent is `standard` and runs through the Claude Workflow delegated pipeline on Codex `gpt-6-luna` at `max` under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06` (economy and standard); no card is `high`, so no agent runs natively and the wave is unmixed. Within the agent, cards run in the listed order. No commit lands between the wave cut and its close.

### Guide execution wave 1
- Relation forced by: a card's test reads a file it does not own — IMPL-3's `tests/test_delivery_flow_e2e.py` imports `tools.round_close` (IMPL-2) and `tools.report_preflight` (IMPL-1) at module scope, and its `tests/test_wave_driver.py` imports `tools.round_close`; packed into one agent in writer-first order instead of two ordered waves (`## Subject history and triage`)
- **Agent 1 — Workstream A: Delivery closure seams** — IMPL-1, IMPL-2, IMPL-3 — files: `tools/report_preflight.py`, `tests/test_report_preflight.py`, `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tests/test_resume_closures.py`, `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_delivery_flow_e2e.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 3 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests, never a whole slow module. Run `python3 -m unittest tests.test_report_preflight` for IMPL-1 and `python3 -m unittest tests.test_resume_closures` for IMPL-2. For IMPL-3, run `python3 -m unittest tests.test_wave_driver.DelegatedAndSiblingCloseTests tests.test_wave_driver.CloseRoundTests` and `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_refused_workstream tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_launcher_relaunch tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_collect_adoption tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_sibling_runs_close`. `OP-01`'s reading takes about 4 min and `OP-02`'s runs one e2e path: run each once, serially, from a clean `git clone --shared` of the result, never in the primary checkout. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, through `round_evidence.py gate-run`, under the host lock, with `ASYSTENT_REPRO_ROOT` set to the frozen clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`. This wave is the last, so its `close-round --final` skips the integration lane and runs the official gates. The run is named `c18-w1` and prepared with `--executor-choice docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06 --cycle-invocation claude-code:1258f657-43fe-4670-8028-1e2563a71196 --orchestrator-runtime claude-code`. Its integration owner is `orchestrator:integration-final`. No card reaches a mandatory-path file, so no context figure is re-recorded; `CLAUDE.md`'s current-state lines (among them "exempts receiptless skipped/failed cards") are updated at the release step, after running `CLAUDE.md`'s readers.

## Handoff
- Source: `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md`
- Scope: `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-01`, `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-02`, `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `882d9b26dd257999e4e5567b2e2ad3f19c3b6a19` (its `tools/`, `references/` and `tests/` trees equal the baseline `10e453e6b5c61bf31ef9c86b2713ae4c2f723858`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242.md`
