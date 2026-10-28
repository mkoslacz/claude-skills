# Implementation guide — 16.9.0 part 2: wave close, delegated admission, native continuation, writer provenance, one report author and evidence assembly (pragmatic reviews v23 to v30)

**Toolkit version:** 16.8.3
**Source:** `docs/audits/pragmatic-review-report-v23.md`, `docs/audits/pragmatic-review-report-v24.md`, `docs/audits/pragmatic-review-report-v25.md`, `docs/audits/pragmatic-review-report-v26.md`, `docs/audits/pragmatic-review-report-v27.md`, `docs/audits/pragmatic-review-report-v28.md`, `docs/audits/pragmatic-review-report-v29.md`, `docs/audits/pragmatic-review-report-v30.md`
**Generated:** 2026-10-28 08:30 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261028-0830.md`
**Acceptance sweep:** none

## Subject history and triage

This guide is the second part of 16.9.0. Its eight ordered roots are pragmatic reviews v23 (`CR-01`..`CR-04`), v24 (`CR-01`, `CR-02`), v25 (`CR-01`, `CR-02`), v26 (`CR-01`), v27 (`CR-01`..`CR-03`), v28 (`CR-01`), v29 (`CR-02`) and v30 (`CR-01`, `CR-02`): sixteen findings, each one card. One combined guide cites every root, the shape `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md` used for four roots; `references/goal-loop.md` carries them as the ordered `**Source reports:**` and the phase machine as `root_sources`. The severity filter is `low`, so every finding clears it. `docs/audits/pragmatic-review-report-v29.md#CR-01` is closed `landed` by `docs/audits/operator-decisions-20261028-0500-v29-measure-only-retain.md#G-119` and is not carded. No other root finding is closed by a decision row, none is a persisting recurrence of another open ref, and this guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row.

The scope enters by these committed decisions: `docs/audits/operator-decisions-20261027-1335-v23-lane-reversal-and-queue.md#Q-01` (v23), `docs/audits/operator-decisions-20261027-1945-v24-v28-queue.md#Q-02` (v24 to v28, one guide with ordered roots) and `docs/audits/operator-decisions-20261028-0500-v29-measure-only-retain.md#Q-03` (v29 `CR-02` as one more ordered root). Each queues its scope for the round boundary of the part-1 cycle (`docs/impl-guides/review-cycle-delivery-20261027-1057.md`), delivered through cards with independent verification and outcome before 16.9.0 is released. v30 was priced after Q-03 for the same release and the same route ("beside v23–v29" in its Handoff); its admission register lands in the package commit (`## Open at planning`). `#G-116` approves v23 `CR-04` as proposed, `docs/audits/operator-decisions-20261027-1945-v24-v28-queue.md#G-117` fixes how the closing outcome reads v23 `CR-03`, and `#G-118` approves v28 `CR-01` as proposed.

Card numbering follows the roots in order: IMPL-1..IMPL-4 plan v23 `CR-01`..`CR-04`, IMPL-5 and IMPL-6 plan v24 `CR-01` and `CR-02`, IMPL-7 and IMPL-8 plan v25 `CR-01` and `CR-02`, IMPL-9 plans v26 `CR-01`, IMPL-10..IMPL-12 plan v27 `CR-01`..`CR-03`, IMPL-13 plans v28 `CR-01`, IMPL-14 plans v29 `CR-02`, and IMPL-15 and IMPL-16 plan v30 `CR-01` and `CR-02`.

Mateusz's standing directions are "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany": every card's Definition of Done ends in the production effect its finding's `Read how` measures at the round's result commit, never in a unit test alone, and each card's new test fails against the guide's base. IMPL-4 and IMPL-13 are subtractions: each names, for every test method it deletes, the surviving test that covers what it pinned or states that the method's only subject is the deleted code; no test is weakened.

Evidence abbreviations, as the roots' `## Review moment` define them: `R23`..`R30` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v23/` .. `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v30/` (for v26, v27, v29 and v30 the root names the `out/` directory itself). Each root's `RESULT.md`, where it has one, holds the item's reproduction, prototype, rejected alternatives and breakage reading; the cards point at it rather than restating it.

Planning base. This guide was planned in a `git clone --shared` scratch copy at `cbd711f07502e8e2af6e225719ad33cefff755b6`, the part-1 cycle's final head (its closing outcome `33e83977`, `O(5)` `d278059d` with `cycle_complete: true`, and the v30 report). Every commit after `6d48a012` is a lifecycle commit. The package commit adds this guide, its Goal doc and cycle plan, and the register admitting v30. Every reading below was re-run at `cbd711f0` and prints the value at emission. Cards name functions and symbols, never line numbers.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| v23 `CR-01` the integration owner's ownership diagnosis | `b9975c14` (round 15 wave 1, the diagnosis) and `db486cac` (`IMPL-1`, the integration-owner repair route) built the parts; `e97f207f` added `receipt_roles` | each card closed the finding it named; no card targeted the diagnosis's integration-owner sentence | 0 |
| v23 `CR-02` PHPUnit predictions against the test inventory | 16.3.1 admitted PHPUnit (`_is_phpunit_argv`); part 1's `IMPL-14` (`f91baa27`) widened the Node half and is verified | no card targeted a PHPUnit prediction | 0 |
| v23 `CR-03` an executor-FAILED card with no Fixed-by commit | `dab1a2cc` (`IMPL-8`, 16.3.0) built the guard; pragmatic v3, v5, v6 priced and kept it (decisions, not cards) | converged; the re-measurement admission is fresh | 0 |
| v23 `CR-04` the per-wave integration lane | `b897d822` (`IMPL-4`) and 16.5.0 `OP-07`/`OP-08` built it | converged; `#G-116` reverses it | 0 |
| v24 `CR-01` native writer continuation | `b8af78c3` built first-write cleanliness outside any card | not attempted | 0 |
| v24 `CR-02` the amend refusal | `2c22bf27` outside any card; pragmatic v6 `CR-03` kept the precondition (decision) | not attempted | 0 |
| v25 `CR-01` the writer-union equality | `3bb6811b` (`IMPL-1`, `IMPL-2`, writer evidence, 2026-09-04) | converged; the net-zero repair case is fresh | 0 |
| v25 `CR-02` the signer brief | `7030f0ed` (the two-author contract) and `1769792d` (`IMPL-11`, 16.5.0 report-kit) | converged; the missing input line is fresh | 0 |
| v26 `CR-01` the fix stage's commit-subject grammar | 16.6.0 let one `Fixed-by` commit credit several cards; the sentence predates it | not attempted | 0 |
| v27 `CR-01` the no-delivery return | `e0685de7` (`IMPL-14`, the return) and `dcd2adc8` (`OP-04`, `--decisions`) | converged; naming the route is fresh | 0 |
| v27 `CR-02` the immutability bullet's scope | `37c5d90a` (2026-08-02) wrote both sentences | not attempted | 0 |
| v27 `CR-03` the identity-path message | `db9cb0d1` (2026-08-08) introduced the `kind` label | not attempted | 0 |
| v28 `CR-01` the report signer | `7030f0ed` (follow-up 6), `operator-findings-20261013-0618…` `OP-05` and `operator-findings-20261014-0752…` `OP-02` built and calibrated it; each converged | converged; `#G-118` reverses it | 0 |
| v29 `CR-02` the corpus row on a measure-only last card | 16.6.0 made measure-only a legal delegated outcome; the last-card rule predates it | not attempted | 0 |
| v30 `CR-01` multi-round outcome assembly | part 1's `IMPL-6` (`round_evidence.py gap`) built `gap_collection` and is verified | converged; deriving the gaps is fresh | 0 |
| v30 `CR-02` orchestrator commits before integration | the no-commits-between-cut-and-close rule (16.6.0 delivery) | not attempted | 0 |

No subject reaches three attempted cycles or two attempted cycles each ending in a fresh finding, so the non-converging gate does not fire; every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. Every card is `standard`: none repeats a card that recorded `failed` or `partial`, and none names an architectural change. Four were weighed against the architectural arm and stay `standard`:
- IMPL-5 (v24 `CR-01`) adds a continuation mode behind the existing first-start admission: one append-only per-launch record beside the existing writer-checks ledger, a `--continue` flag, a bind-time window check and one brief sentence. The finding spells out every binding and every refusal case (a–e), and no other card depends on it.
- IMPL-7 (v25 `CR-01`) replaces one comparison with a one-way inclusion plus attribution of the restored value: a measured +4/−1 prototype (`R25/out/07-item1-proposed.diff`).
- IMPL-13 (v28 `CR-01`) is a subtraction through an existing route: the single-author class already exists, is tested, and publishes signer-only records; the card widens its predicate and deletes the second role.
- IMPL-15 (v30 `CR-01`) reuses `gap_collection` and the existing per-head owner naming; it adds no store and no flag.

Standard cards run on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`. No card is `high`, so nothing runs natively and no wave mixes native and delegated agents. A card that records `failed` or `partial` is repaired one rung up by the runtime adapter's ladder, never re-tiered here.

Wave derivation. Relation 1 is read as `cross_owner_import_relation_defects` (`tests/test_runtime_execution_contract.py`) reads it, over the module-scope imports `_ast_import_modules` finds in every owned test module at the planning base:
- `tests/test_round_evidence.py` imports `tools/round_evidence.py` and `tools/worker_terminal_record.py`; `tests/test_runtime_execution_contract.py` imports `tools/probe_runner.py`, `tools/round_evidence.py` and `tools/worker_terminal_record.py`; `tests/test_codex_native_flow.py` imports `tools/codex_native.py`, `tools/inner_redispatch.py`, `tools/round_evidence.py` and `tools/wave_driver.py`; `tests/test_inner_redispatch.py` imports `tools/round_evidence.py` and `tools/wave_driver.py`; `tests/test_workflow_codex.py` imports `tools/round_evidence.py`, `tools/wave_driver.py` and `tools/workflow_codex.py`; `tests/test_wave_driver.py` imports `tools/round_close.py`, `tools/round_evidence.py` and `tools/wave_driver.py`. IMPL-1 and IMPL-5 change `tools/round_evidence.py`, IMPL-7 `tools/worker_terminal_record.py`, IMPL-2 `tools/probe_runner.py`, IMPL-6 `tools/inner_redispatch.py`, IMPL-3, IMPL-4, IMPL-5, IMPL-15 and IMPL-16 `tools/wave_driver.py`, IMPL-16 `tools/round_close.py`, and IMPL-3, IMPL-9, IMPL-10 and IMPL-14 `tools/workflow_codex.py`. Each importer reaches another card's file, mostly in both directions, so these twelve cards share one agent; an ordered wave in either direction would put an importer before its import's owner.
- `tests/test_worker_terminal_record.py` (IMPL-7) imports `tests/test_runtime_execution_contract.py` at module scope, and IMPL-13 changes that module (the `standard` cell pin and the authorship clause list) and `references/runtime-execution.md`, which IMPL-7 also changes. Relation 1 therefore admits no later owner of `tests/test_runtime_execution_contract.py` while IMPL-7 owns `tests/test_worker_terminal_record.py`, and IMPL-7 stays in wave 1 by the coordinator's constraint, so IMPL-13 joins IMPL-7's agent. IMPL-13 then owns `tools/report_kit.py` and `tests/test_report_kit.py`, which IMPL-8 changes after it, and `tests/test_report_kit.py` imports `tools/report_kit.py`, so IMPL-8 joins too. `tests/test_review_cycle_phase_contract.py` (IMPL-12) imports `tools/round_evidence.py` and `tools/worker_terminal_record.py`, so IMPL-12 shares that agent or takes a later wave; it joins the agent, which keeps the guide at one wave.
- Agent 1 therefore carries fifteen cards, over the twelve-card cap this package was asked to hold, and the cap cannot hold: the smallest agent relation 1 admits holds IMPL-1..IMPL-10, IMPL-13..IMPL-16 (fourteen cards). The only other valid shape moves IMPL-12 to a second wave; it still breaks the cap and adds a wave whose non-final close runs one more per-wave integration lane under the pre-IMPL-4 toolkit (3,119.9 s for a comparable change, `attempt1-wave1b`). This plan takes the one-wave shape (`## Open at planning`).
- IMPL-11 (`references/review-lifecycle.md`, `tests/test_finding_guard.py`) has no relation to any card: `tests/test_finding_guard.py` imports no owned module, and no owned test module imports it. It runs beside Agent 1 as Agent 2. `tests/test_delivery_flow_e2e.py` imports `tools/implementation_authorship.py` and `tools/round_close.py`, both Agent 1's, and IMPL-13 owns it there.

Relations 2 to 5. No card states a byte count, payload size or headroom over a sibling's path (relation 2): IMPL-7 and IMPL-11 bound their own file's growth. No card extends an artifact a sibling creates this round (relation 3). Relation 4 was derived by running `CLAUDE.md`'s context-budget one-liner over every scoped tracked path at the planning base: every `tools/` path, `references/full-measurements.md`, `references/codex-native-writer.md`, `references/implementation-report-authorship.md` and `references/review-cycle-phase-contract.py` print `[]`; `references/runtime-execution.md` (IMPL-7, IMPL-13) prints `[(21201, 'review'), (25076, 'delivery')]` and `references/review-lifecycle.md` (IMPL-11) prints `[(16433, 'experience'), (17533, 'memory'), (21201, 'review'), (25076, 'delivery')]`. Under the 1.10 floor the binding room is 1,076 B for `delivery` (264,000 / 1.10 − 238,924), 1,523 B for `experience`, 1,746 B for `review` and 6,351 B for `memory`; this round moves those files by at most +120 B (IMPL-7), −29 B (IMPL-13) and no growth (IMPL-11). That move is the integration writer's two-pass re-record (`impl-guide/SKILL.md` Step 4), so no card owns `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` or `CLAUDE.md`. No card touches `impl-guide/SKILL.md`. No card's subject exists only after a sibling's removal (relation 5): IMPL-8 rewrites the author brief IMPL-13 leaves, which is a dependency served by their order inside Agent 1. No pair of Definition-of-Done claims is mutually unsatisfiable: IMPL-3 and IMPL-14 both change `_close_agent`'s refusals and each keeps the other's refusal cases.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`; each card's own reading and tests are its measurement. Every card's test baseline is the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final` at `6d48a0125a1be7d6a7996a16fac1325f327fcd34`; every later commit up to the planning base touches lifecycle paths only.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated as decisions here:
- `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`: economy and standard implementation in this session's invocation runs on Codex `gpt-6-luna` at `max` through the Claude Workflow delegated pipeline; `high` stays native; protected roles stay under the delegated capability floor.
- `docs/audits/operator-decisions-20261027-1335-v23-lane-reversal-and-queue.md#G-116`: v23 `CR-04` as proposed. A non-final `close-round` runs no `clone` and no `integration-lane`; the full gate stays only in `close-round --final`; no opt-in flag. These are IMPL-4's approved criteria.
- `docs/audits/operator-decisions-20261027-1945-v24-v28-queue.md#G-117`: the effect of v23 `CR-03` is its card's re-measurement of `IMPL-16` at `5779aae6`, which prints `refusals: []` after the fix; the committed reading, which supplies no re-measurement, still refuses, and that unchanged value is the kept guard, not a missed effect. IMPL-3's Definition of Done carries both.
- `docs/audits/operator-decisions-20261027-1945-v24-v28-queue.md#G-118`: v28 `CR-01` as proposed. One standard/default author drafts, decides and signs every implementation report; it reverses B-05, OP-02 and v23's kept two-card cap; committed reports keep their drafter and signer records and keep validating; the protected verifier is unchanged. These are IMPL-13's approved criteria.
- `#Q-01`, `#Q-02`, `#Q-03`: the routes that admit v23 to v29 `CR-02` into this guide.

Choices the sources left to the planner, taken here and not operator decisions:
- IMPL-1: the integration owner's `minimal_edit` is one fixed sentence per path, `pass --integration-path {path} and --integration-repair {path}=<reason> to close or close-round; the guide stays unchanged`, so the reading has an exact after-value.
- IMPL-2: the inventory comparison is skipped when any argument list `command_argv` returns for the probe command is a PHPUnit invocation (`_is_phpunit_argv`), because PHPUnit's own failure parsing then judges the prediction after the run.
- IMPL-3: the re-measurement runs inside `close` before admission, in a fresh `git clone --shared` checkout at the card's executor-attributed commit under the run's records directory, and `close_receipts` receives only the records `close` produced itself. The flag value is `CARD=ARGV`, ARGV split with `shlex` and started without a shell.
- IMPL-5: the first-admission record lives at `writer_checks.ledger_path(brief, agent)` with the suffix `.start-native.jsonl` in place of `.jsonl`, under the already sandbox-writable `writer_checks.LEDGER_ROOT`; `tools/writer_checks.py` itself does not change.
- IMPL-6: the finding row asks for the split refusal and the `implement` cell only. `R24/RESULT.md` item 7's optional sentence for `references/execution-cost-controls.md` is not carded, because the refusal itself now names the route; that reference stays byte-identical.
- IMPL-7: the refusal message `admitted tree changed paths differ from terminal writer union` stays byte-identical, so the tests asserting it keep passing; the new class distinguishes its cases by fixture, not by a new message.
- IMPL-8: under `#G-118` the kit writes one author's brief (the `signer` role) and no drafter writes `facts-draft.json`; a draft still reaches the author through `report-kit --report <draft>` (the route's `basis.source: report`), and a draft written before 16.9.0 carries a drafter record that committed-report readers still validate. The finding's input line therefore names that `--report` draft, and its keep-`authorship` sentence applies to it; without `--report` the brief carries neither line.
- IMPL-9: the card-list sentence moves into the stage text both the integrator and the fix stage receive, so `tools/workflow_codex.py` holds it once; the reader keeps its one grammar.
- IMPL-10: the `next` string is exactly `A writer that stopped for an operator answer is relaunched with wave_driver.py prepare <guide> <wave> <base> --cards <card> --decisions <json> under a repair execution budget.`
- IMPL-11: the folded bullet reads exactly `- a committed lifecycle artifact is immutable — corrections create a new linked file. Legacy documents without the five-field Handoff remain readable but are outside automatic state.`, and the open-work paragraph keeps only `When needed, import a legacy document's actionable rows into a new \`OP-nn\` Findings report first.` after its command sentence.
- IMPL-12: the message is `identity path of {value!r} must be one exact Markdown path`, built by passing `kind=f"identity path of {value!r}"` from `_exact_ref`.
- IMPL-14: the judged card is the last card of the workstream that is not declared measure-only; with no measure-only card it is `cards[-1]` as today.
- IMPL-15: the launch-verify final capture owner becomes `orchestrator:integration-final-<head12>`, the 12-character prefix of the head it captures.
- IMPL-16: the pre-integration capture owner is `orchestrator:pre-integration-w{N}-<head12>`, the owner this cycle's hand-made capture used (`R30/05-resume-lines.txt`), written beside the integration capture as `capture-pre-integration.json`.

Source assumptions carried into cards:
- A-01: everything under `R23`..`R30` stays byte-identical until the closing outcome. `shasum -a 256 -c SHA256SUMS` read 50, 21, 21, 31 and 19 files `OK` at planning for v23, v24, v25, v27 and v28; v26, v29 and v30 carry no `SHA256SUMS` and hold 5, 6 and 6 files.
- A-02: IMPL-7's consumer reading runs in a `git clone --shared --no-checkout` of `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/litoralul-mobile-review/api`, which held `1e7b08998e0294ac659e4aeefd3c7a0f1266a947` at planning, over `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/litoralul-mobile-review/outputs/cycle-runs/wave1-20261027-112519/launch-verify/merged-collection.json` (SHA-256 `af98b82f89a77716abc5edb4fa217ea20a2086808798bec0c9901c125843099d`). The consumer tree is read only.
- A-03: IMPL-3's readings read `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt1-wave1/codex-D.launch.json` and the records and worktree it names, which the part-1 cycle retains (`tools/evidence_retention.py` keeps a run its cycle still needs).

## Open at planning

- v30 (`CR-01`, `CR-02`) has no admission row at the planning base: Q-01..Q-03 name v23 to v29 only, and v30's Handoff asks for `/add-to-cycle` "beside v23–v29". The coordinator commits a register admitting v30 beside Q-02 in the package commit itself; this guide plans v30 on that route and cites no row identity it cannot read yet.
- v25 `CR-02` is carded in the form `#G-118` leaves it (IMPL-8, `## Triage notes`). v28's Handoff says the finding "no longer applies to new reports" if `CR-01` is admitted; closing it `rejected` as superseded is the alternative, and only the operator can confirm that row. Without that row the card is the default, and it is cheap.
- Agent 1 carries fifteen cards against the requested cap of twelve. Relation 1 forces at least fourteen into it (`## Subject history and triage`): `tests/test_worker_terminal_record.py` (IMPL-7) imports `tests/test_runtime_execution_contract.py`, which IMPL-13 must edit, so no later wave may own that module. The fifteenth, IMPL-12, joins to keep one wave; moving it to a second wave would hold fourteen and cost one more per-wave integration lane run under the pre-IMPL-4 toolkit (3,119.9 s for a comparable change). The coordinator may take that shape instead; the cards are unchanged by it.

New shared mechanisms (Step 5) are listed in `## New Patterns This Guide Introduces`; each is created and used inside one card.

Outside this guide's scope, and named so their absence is not read as completion: every other ref `finding_guard.py open` lists at the package commit (56 at `cbd711f0`, none in this lineage). The roots' `## Priced and kept` rows and dropped items are not findings and get no card. `CLAUDE.md`'s current-state lines that this batch changes are updated at the release step, after `CLAUDE.md`'s readers run; among them are the two lines describing the per-wave integration lane (IMPL-4) and the effort-calibration line naming the multi-card report signer (IMPL-13).

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v23.md#CR-01` | `wave_driver.py close`/`close-round` → `round_evidence.collect` → the integration-owner branch's `OwnershipRefusal` → `ownership_diagnosis(agent=None)`; `references/full-measurements.md` `**Boundary.**`; IMPL-1, Agent 1 | v23 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v23.md#CR-02` | `impl-verify`'s managed probes → `probe_runner.py --validate-only` and the virtual preflight → `validate_probe_content`; IMPL-2, Agent 1 | v23 `CR-02` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v23.md#CR-03` | `wave_driver.py close`/`close-round --remeasured-failure` → `close` → `_admit_delegated_run` → `workflow_codex.close_receipts` → `_close_agent` → `close.json`; IMPL-3, Agent 1 | IMPL-3's re-measurement replay; v23 `CR-03` reading as the kept guard (`#G-117`) | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v23.md#CR-04` | `wave_driver.py close-round` (non-final) → `close_round_plan` and its step loop; the writer brief's `## Test scope`; IMPL-4, Agent 1 | v23 `CR-04` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v24.md#CR-01` | the native brief's startup fence → `round_evidence.py start-native [--continue]` → `start_native` → `codex_native.admit_workspace`; `round_evidence.py bind-native` → `codex_native.bind`; IMPL-5, Agent 1 | v24 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v24.md#CR-02` | `inner_redispatch.py --amend-request` → `amend` → `_pending_implementation` (shared with `admit` and `round_close.py`'s continuation-grant check); IMPL-6, Agent 1 | v24 `CR-02` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v25.md#CR-01` | `round_evidence.py collect`, `collection_reaches` (readiness, `report_preflight` before-verifier) and `protected_runtime_record`'s committed-report reader → `worker_terminal_record.validate_writer_provenance` → `_writer_provenance`; `references/runtime-execution.md`; IMPL-7, Agent 1 | v25 `CR-01` reading; the consumer collection reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v25.md#CR-02` | `round_close.py report-kit --report` → `report_kit.generate` → `_brief` (the single author) → `facts-signed.json` → `round_close.report_author`; IMPL-8, Agent 1 | v25 `CR-02` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v26.md#CR-01` | `wave_driver.py prepare` → `workflow_codex.stages` → the integrator and fix-stage briefs → the fix commit's subject → the delegated admission's `card_list` reader; IMPL-9, Agent 1 | v26 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v27.md#CR-01` | `wave_driver.py prepare` → `workflow_codex.render_workflow` → the generated Workflow's no-delivery return → the orchestrator reading it; IMPL-10, Agent 1 | v27 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v27.md#CR-02` | `references/review-lifecycle.md` guarantee list → the planner and writer reading it → `finding_guard.py` `_active_at_ref`; IMPL-11, Agent 2 | v27 `CR-02` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v27.md#CR-03` | `round_close.py observe --target-subset` → the phase contract's `_normalise_ref_set` → `_exact_ref` → `_exact_markdown_path`; IMPL-12, Agent 1 | v27 `CR-03` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v28.md#CR-01` | `round_close.py report-kit` → `report_kit.generate`; `report-route`/`report-author` → `implementation_authorship.resolve_route`, `record_author`, `errors` → `single_author_class`; `references/implementation-report-authorship.md`, `references/runtime-execution.md`; IMPL-13, Agent 1 | v28 `CR-01` reading; the c19 report's class reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v29.md#CR-02` | `wave_driver.py close` → `workflow_codex.close_receipts` → `_close_agent`'s corpus-sweep row check; the integrator brief's last-card sentence; IMPL-14, Agent 1 | v29 `CR-02` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v30.md#CR-01` | `wave_driver.py launch-verify` (final capture owner) and `launch-outcome` → `round_evidence.gap_collection` → `merge_collections`; IMPL-15, Agent 1 | v30 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v30.md#CR-02` | `wave_driver.py close-round`/`close` → the `integrate` step → `round_close.integrate` → `round_evidence.py capture` → the collect step; IMPL-16, Agent 1 | v30 `CR-02` reading | Orchestrator integrator |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A per-launch append-only first-admission record that a native writer's continuation is bound to | IMPL-5 | `tools/round_evidence.py` `start_native` (writer), `tools/codex_native.py` (`admit_workspace` continuation arm, `bind` window check) | IMPL-5 only |
| An orchestrator re-measurement record admitting one executor-FAILED delegated card | IMPL-3 | `tools/wave_driver.py` `close` (producer), `tools/workflow_codex.py` `close_receipts`/`_close_agent` (reader), `close.json` `remeasured_failures` | IMPL-3 only |
| A pre-integration capture of orchestrator commits made after the wave base | IMPL-16 | `tools/round_close.py` `integrate` (producer), `tools/wave_driver.py` `close` (collect input) | IMPL-16 only |

**Note:** Each pattern is created and used inside the one card that introduces it, so no ordering beyond the execution plan follows from it.

## Cards

### IMPL-1: The integration owner's ownership refusal names the existing `--integration-path`/`--integration-repair` route

**Source:** `docs/audits/pragmatic-review-report-v23.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

When the integration writer (`agent is None`) carries a path outside guide ownership, `round_evidence.collect` raises `OwnershipRefusal` with `ownership_diagnosis(guide, wave, owner, None, unrecorded)`. Its `minimal_edit` says to add the path to "an agent line's files cell in the execution plan and to the `#### Scope` of the card whose instruction requires it": an edit to a guide that is immutable by then. The route that already admits the path is `close`/`close-round --integration-path P --integration-repair P=REASON`, which the integration-owner branch of `collect` reads. Litoralul hit this committing `.plumbrule/full-gate-boundary.json` mid-wave, and without that boundary its protected verifier re-ran the whole gate every round (1,047 s). `R23/RESULT.md` item 1 shows a v2 `receipt_roles` boundary makes that consumer's receipted report commit reusable (`gate-reuse` exit 0 with it, exit 1 without).

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 R23/readings/item1_minimal_edit.py . docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`. The observable is the whole printed `minimal_edit:` line, an exact structural reading.

`docs/audits/pragmatic-review-report-v23.md#CR-01` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v23/readings/item1_minimal_edit.py . docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md` — the source cell with `R23` expanded; script SHA-256 `72e32e42a8cf617165d4821ceaf6d8b5ee11ada7495fc9b75ec8e95b8d636cfe`. It calls the measured tree's `tools/round_evidence.py` `ownership_diagnosis` for the integration writer with `.plumbrule/full-gate-boundary.json` and prints `repairs[0].minimal_edit`.

Value at emission: `minimal_edit: add `.plumbrule/full-gate-boundary.json` to an agent line's files cell in the execution plan and to the `#### Scope` of the card whose instruction requires it` (`R23/readings/item1.txt`)

Re-run at the planning base `cbd711f0`: the same line, byte for byte. The reading measures `tools/round_evidence.py`, which this card changes.

#### What to do

1. In `tools/round_evidence.py` `ownership_diagnosis`, when `agent is None` (the integration writer, which belongs to no agent line), make each path's `minimal_edit` exactly `pass --integration-path {path} and --integration-repair {path}=<reason> to close or close-round; the guide stays unchanged`. The `reading` field joins those sentences as it does now. A named agent's diagnosis, including every one `plan_admission` produces while the guide is still editable, keeps its text byte-identical. The diagnosis still widens nothing: the collection still refuses.
2. Update the docstring sentence that says the integration writer's repair is "the same edit against whichever line owns the work".
3. In `tests/test_round_evidence.py`, update the one pinned assertion in `test_an_integration_capture_carrying_an_ungranted_path_refuses_by_name` to the new sentence, and add a test that a named agent's diagnosis for the same path keeps the guide-edit sentence.
4. In `references/full-measurements.md`, add one sentence to the `**Boundary.**` paragraph: a consumer whose reports are committed by `lifecycle_gate_dispatch.py --execute --then-commit` declares a v2 `receipt_roles` boundary (`implementation`, `verification`) and commits it before its first `prepare`; a boundary committed during a wave enters through the integration owner's `--integration-path`/`--integration-repair`. Leave every byte before `**Boundary.**` unchanged: `tests/test_full_measurements_contract.py` slices the section there.
5. Do not make `ledger-init` write a boundary and do not admit the boundary path by default; both are the finding's rejected alternatives.

Follow the pattern in: `R23/RESULT.md` item 1 (`R23/out/item1-ownership-diagnosis.out`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/round_evidence.py`, `references/full-measurements.md`, `tests/test_round_evidence.py`, `tests/test_full_measurements_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_an_integration_capture_carrying_an_ungranted_path_refuses_by_name` asserts the integration writer's `minimal_edit` is exactly `pass --integration-path README.md and --integration-repair README.md=<reason> to close or close-round; the guide stays unchanged`; it fails against the guide's base.
- [ ] A test shows a named agent's diagnosis for an out-of-ownership path still names the agent line's files cell and the card's `#### Scope`, byte-identical to the base text.
- [ ] `references/full-measurements.md`'s `**Boundary.**` paragraph names v2 `receipt_roles` for a consumer committing reports by `--execute --then-commit`, and the integration owner's `--integration-path`/`--integration-repair` for a boundary committed during a wave; `tests.test_full_measurements_contract` passes.
- [ ] `tests.test_round_evidence` passes at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v23 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints exactly `minimal_edit: pass --integration-path .plumbrule/full-gate-boundary.json and --integration-repair .plumbrule/full-gate-boundary.json=<reason> to close or close-round; the guide stays unchanged`.

#### Edge cases
- `plan_admission`'s refusal for a named agent keeps naming the guide edit, because the guide is still editable when it runs.
- An integration capture with two unadmitted paths yields two `repairs` rows, each with its own path in both flags.
- The integration writer still refuses with the same `OwnershipRefusal` message; only the diagnosis text changes.

#### Test scenarios
- **Unit:** `ownership_diagnosis(guide, 1, "orchestrator:integration", None, ["README.md"])["repairs"][0]["minimal_edit"]` equals the new sentence; with `agent="Agent 1"` it equals the base sentence.
- **Integration:** `generate_round` over the two-commit fixture with an integration capture carrying `README.md` raises `OwnershipRefusal` whose diagnosis names `--integration-path README.md`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: A PHPUnit probe's predicted names skip the Python and Node inventory comparison

**Source:** `docs/audits/pragmatic-review-report-v23.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`validate_probe_content` (`tools/probe_runner.py`) refuses `predicted-test-unknown` for every predicted name that does not resolve in `test_inventory`, which holds Python `test_*` methods and `node:test` titles only. While the inventory is empty the check is off, so a PHP repository holding any vendored JavaScript test file gets a non-empty inventory with no PHP half, and every PHPUnit prediction is refused. Every managed probe of Litoralul's wave 1 was refused this way (4 specs). Part 1's `IMPL-14` (`f91baa27`) added `.ts` Node tests to the inventory, which widens the trigger. A misnamed PHPUnit prediction still becomes a mismatch after the run through PHPUnit failure parsing, so skipping the pre-run comparison for PHPUnit admits no false pass.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 tools/probe_runner.py --spec R23/out/item5-fixture/php-withjs/spec.json --root R23/out/item5-fixture/php-withjs --validate-only`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v23.md#CR-02` — From the toolkit repository root: `python3 -B tools/probe_runner.py --spec /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v23/out/item5-fixture/php-withjs/spec.json --root /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v23/out/item5-fixture/php-withjs --validate-only` — the source cell with `R23` expanded; spec SHA-256 `5211ca82015f04d25b121bc6e1a68818281317eb758d20214e7f1540d245342a`. The observable is the exit status. Negative control, re-executed at verification: the same command over `…/item5-fixture/php-nojs` exits 0 before and after.

Value at emission: Exit 1, `predicted-test-unknown` (`R23/readings/item5.txt`); the control `php-nojs` fixture exits 0 (`R23/out/item5-validate-nojs.out`)

Re-run at the planning base `cbd711f0`: exit 1 with `P1 | refused | — | predicted-test-unknown: ATest::testF names no test this repository declares …`; the control exits 0 with `P1 | valid`. The reading measures `tools/probe_runner.py`, which this card changes.

#### What to do

1. In `tools/probe_runner.py` `validate_probe_content`, skip the `unknown` comparison when any argument list `command_argv(probe.command)` returns is a PHPUnit invocation (`_is_phpunit_argv`). The `scenario_identity` arm, the Python and Node arms and every other reason in the function are unchanged. The virtual preflight (`_virtual_inventory` and `references/scratch_workspace.py`'s caller) goes through the same function, so it needs no separate change.
2. Update `test_inventory`'s docstring so it says the predicted-name check covers the runners the inventory can hold and that a PHPUnit prediction is judged by the run.
3. Add tests to `tests/test_probe_runner.py` `PhpUnitProbeTests`: a PHPUnit spec predicting `ATest::testF` validates in a fixture that also holds one vendored `node:test` file; a unittest or pytest spec predicting an unknown name in that same fixture still refuses `predicted-test-unknown`.
4. Do not add a PHP inventory parser, prune vendored directories or require `scenario_identity`; those are the finding's rejected alternatives.

Follow the pattern in: `R23/RESULT.md` item 5 (fixtures `R23/out/item5-fixture/`).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/probe_runner.py`, `tests/test_probe_runner.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `PhpUnitProbeTests` test shows a PHPUnit prediction validates in a repository holding one vendored `node:test` file; it fails against the guide's base with `predicted-test-unknown`.
- [ ] A test shows a Python or Node prediction naming no inventoried test in that same fixture still refuses `predicted-test-unknown`.
- [ ] The existing `predicted-test-unknown` assertions in `tests/test_probe_runner.py` and `tests/test_scratch_workspace_contract.py` pass unchanged; `tests.test_probe_runner` and `tests.test_scratch_workspace_contract` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v23 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0 with `P1 | valid`, and its `php-nojs` control still exits 0.

#### Edge cases
- A chained command whose second argument list is PHPUnit (`composer dump-autoload && vendor/bin/phpunit …`) skips the comparison like a bare PHPUnit command.
- A PHPUnit spec with a misnamed prediction, once run, reports a prediction mismatch rather than `confirmed` (the existing PHPUnit failure parsing; name the test that pins it in the implementation report).
- A spec declaring `scenario_identity` behaves exactly as at the base.

#### Test scenarios
- **Unit:** `validate_probe_content(probe, content, {"tests.test_x.T.test_y"})` for a PHPUnit probe predicting `ATest::testF` returns no `predicted-test-unknown` reason; for a `python3 -m unittest` probe predicting `tests.test_missing.T.test_z` it returns one.
- **Integration:** `probe_runner.py --validate-only` over the `php-withjs` fixture exits 0 and over a Python fixture with an unknown prediction exits 1.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: An orchestrator re-measurement at the card commit admits one executor-FAILED delegated card

**Source:** `docs/audits/pragmatic-review-report-v23.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`workflow_codex._close_agent` refuses a card the executor declared FAILED unless a fix-stage commit credits it (`fixed_by_cards`, `DELEGATED_CARD_COMMIT: … failed in the executor and has no Fixed-by commit`). That guard (`dab1a2cc`) catches L-A3, where an executor's declared failure was integrated as a pass, and it stays. A check that fails only inside the Codex writer sandbox still costs a whole re-delivery, because the integrator's and fix stage's PASS are claims and cannot admit. This was measured four times, about 19 minutes each. In the part-1 cycle the executor declared `IMPL-16` FAILED on `tests.test_protected_codex_flow`, which nests a native protected measurement the sandbox cannot host; the integrator re-ran it at the card commit with exit 0, the fix stage made no commit, and the card needed `attempt1-wave1b`. The admission this card adds is the orchestrator's own re-measurement, outside any delegated sandbox, never the integrator's.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 R23/readings/item7_close_agent.py . /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt1-wave1/codex-D.launch.json`. The observable is the whole printed `refusals:` line.

`docs/audits/pragmatic-review-report-v23.md#CR-03` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v23/readings/item7_close_agent.py . /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt1-wave1/codex-D.launch.json` — the source cell with `R23` expanded; script SHA-256 `efe7eca2b769b8ed938fbb184089aa48182ad9976e4e66dc9a2ad452c5b648cc`. It replays the measured tree's `tools/workflow_codex.py` `_close_agent` on the retained wave-1 workstream-D launch, with no re-measurement supplied.

Value at emission: `refusals: [{"cards": ["IMPL-16"], "reason": "DELEGATED_CARD_COMMIT: IMPL-16 failed in the executor and has no Fixed-by commit", "workstream": "unknown"}]` (`R23/readings/item7.txt`)

Re-run at the planning base `cbd711f0`: the same line, byte for byte. Under `#G-117` this replay, which supplies no re-measurement, is the kept guard and prints the same line at the result commit; the card's moving observable is the replay with a passing orchestrator re-measurement (Definition of Done).

#### What to do

1. In `tools/wave_driver.py`, add a repeatable `--remeasured-failure CARD=ARGV` to `_add_close_options`, so both `close` and `close-round` take it, and carry it on `CloseInputs`. Split ARGV with `shlex` and never start it through a shell. `close-round` hands it to its close step unchanged; with `--with-run`, a card is matched to the run that declares it.
2. In `close`, before delegated admission, for each named card that its workstream's executor declared FAILED: run ARGV in a fresh `git clone --shared` checkout at that card's executor-attributed commit, under the run's records directory and outside any delegated sandbox, and remove the checkout afterwards. Keep the combined output as a log beside the run and record `{card, argv, commit, exit, log_sha256}`.
3. In `tools/workflow_codex.py`, let `close_receipts` and `_close_agent` take the re-measurement records `close` produced. A record with exit 0 at the card's own commit credits that card exactly as `fixed_by_cards` credits a Fixed-by commit. Any other exit, a card the executor did not declare FAILED, a card of another workstream, or a commit that is not the card's keeps today's `DELEGATED_CARD_COMMIT` refusal and adds the re-measurement's exit to it. The integrator's and the fix stage's PASS still never admit.
4. `write_close_record` writes the records under `close.json` as `remeasured_failures`.
5. In `tests/test_workflow_codex_reports.py`, keep the three existing refusal assertions and add the admission tests below. In `tests/test_wave_driver.py`, add a CLI test that `close --remeasured-failure` runs the check and writes the `close.json` row.
6. Do not admit on the integrator's or fix stage's PASS and do not read the failure as a `writer_checks` sandbox refusal; both are the finding's rejected alternatives. IMPL-14 changes the corpus-sweep half of `_close_agent` in the same agent; keep its refusals intact.

Follow the pattern in: `R23/RESULT.md` item 7 (`R23/out/item7-close-agent-replay.out`). `R23/readings/item7_close_agent.py` is the replay shape for the card's own reading.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `tools/wave_driver.py`, `tests/test_workflow_codex_reports.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `DelegatedCardAdmissionTests` test shows a workstream whose executor declared one card FAILED, with no Fixed-by commit and an orchestrator re-measurement record of exit 0 at that card's commit, returns no refusal and admits that card; it fails against the guide's base.
- [ ] Tests show that the same workstream with a re-measurement of exit 1, with a re-measurement naming a card the executor did not declare FAILED, or with none, keeps the `DELEGATED_CARD_COMMIT: … failed in the executor and has no Fixed-by commit` refusal, and that the three existing refusal assertions pass unchanged.
- [ ] A `tests/test_wave_driver.py` test shows `close --remeasured-failure CARD=ARGV` runs ARGV in a checkout at the card's commit and writes one `close.json` `remeasured_failures` row with `card`, `argv`, `commit`, `exit` and `log_sha256`, the last equal to the SHA-256 of the retained log.
- [ ] `tests.test_workflow_codex_reports`, `tests.test_wave_driver.DelegatedAndSiblingCloseTests` and `tests.test_wave_driver.SelfClosingWaveTests` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect (`#G-117`): from the toolkit repository root at the round's result commit, the re-measurement `close` performs, run for `IMPL-16` with ARGV `python3 -m unittest tests.test_protected_codex_flow` at its executor-attributed commit `5779aae61a340d9cd3d19358ee27799943bc3045`, yields an exit-0 record, and `_close_agent` on the retained workstream-D launch given that record prints `refusals: []`; v23 `CR-03`'s reading as written (no re-measurement) still prints its value at emission byte for byte, the kept guard.

#### Edge cases
- A re-measurement that exits 0 at a commit other than the card's executor-attributed commit admits nothing.
- A re-measurement for one card never admits a later card of the same workstream that has its own refusal; the delegated admission prefix is unchanged.
- A failing re-measurement leaves no admission row and still writes its `close.json` record with the non-zero exit.
- `close` without `--remeasured-failure` writes the same `close.json` as at the base, with no `remeasured_failures` key or an empty one.

#### Test scenarios
- **Unit:** `_close_agent` over a fixture spec whose executor return declares `IMPL-9` FAILED returns `refusals == []` with an exit-0 re-measurement at `IMPL-9`'s commit, and the existing refusal with exit 1.
- **Integration:** `wave_driver.py close <wave> <run> --remeasured-failure IMPL-9='python3 -c "raise SystemExit(0)"'` over the delegated close fixture exits 0 and its `close.json` holds the row.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: A non-final `close-round` ends after `close`; the per-wave clone and integration lane are deleted

**Source:** `docs/audits/pragmatic-review-report-v23.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`close_round_plan` (`tools/wave_driver.py`) ends a non-final close with `clone` and `integration-lane`; `run_integration_lane` runs `concurrent_test_run.integration_modules`, the transitive importer closure of the wave's changed paths. After a wave touching a widely imported module that is almost the whole suite: the part-1 cycle's `attempt1-wave1b` close ran `Ran 4861 tests in 3119.9s across 89 modules (0 failed)` after one card changed `tools/concurrent_test_run.py`, and the final close then runs the whole gate again over the same integrated tree. Mateusz reversed 16.5.0's per-wave lane on 2026-10-27 (`#G-116`): no clone and no lane after a non-final wave, the full gate only in `close-round --final`, no opt-in flag.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 R23/readings/item8_lane_step.py .`. The observable is the whole printed line, an exact structural reading of `close_round_plan`'s step names.

`docs/audits/pragmatic-review-report-v23.md#CR-04` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v23/readings/item8_lane_step.py .` — the source cell with `R23` expanded; script SHA-256 `eedc27a9b13bc2b7dc134d95fc9632c4e3838dcde509b26507c732cdf23d93dc`. It calls the measured tree's `wave_driver.close_round_plan({"agents": []}, False)` and prints whether `integration-lane` is among the names.

Value at emission: `non-final lane planned: True` (`R23/readings/item8.txt`); the lane's last run took 3,119.9 s (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt1-wave1b/close-round/05-integration-lane.out`)

Re-run at the planning base `cbd711f0`: `non-final lane planned: True`. The reading measures `tools/wave_driver.py`, which this card changes.

#### What to do

1. In `tools/wave_driver.py` `close_round_plan`, a non-final plan returns the step rows only and ends at `close`; the final plan is unchanged (`clone`, then `full-gate`, `quality-gate`, `readings`, or `clone`, `target-gate`, `readings` with `--gate-command`). Keep `close_round_plan(declared, final)` callable with those two positional arguments.
2. Delete the `integration-lane` branch of `close_round`'s step loop, `run_integration_lane` and `lane_inventory`, and `tools/concurrent_test_run.py` `integration_modules` with every helper only it reaches (confirm with `git grep` before deleting each). A non-final close also creates no clone directory. The final close's `clone` step keeps applying `--gate-overlay`. The `WAVE_DRIVER_RERUN` detail that says "close-round --final's full gate supersedes the lane" names the full gate only.
3. In the writer brief's `## Test scope` text, replace "the wave close's integration lane runs every other module importing a changed file" with a sentence saying the final close's full gate runs every other module.
4. Tests: delete `tests/test_wave_driver.py` `IntegrationLaneTests`, `tests/test_concurrent_test_run.py` `IntegrationSelectionTests` and the `test_run_integration_lane_passes_two_hop_reader_from_fixture_commit` method beside it, and `tests/test_wave_driver_routes.py` `WaveDriverRouteTests.test_consumer_integration_lane_skips_without_a_runner_and_honours_a_gate`, whose only subject is the deleted code. Rewrite every `CloseRoundTests`, `DelegatedAndSiblingCloseTests`, `SelfClosingWaveTests`, `CloseRoundAutomaticSkipTests`, `NativeRecordRetentionTests` and `NativeWriterWithoutCommitTests` assertion and patch that names `integration-lane`, `run_integration_lane` or a non-final `clone`; keep the full-gate half of a test that pins anything the final close still does. In the implementation report, name every deleted test method with the surviving test that covers what it pinned, or state that its only subject was the deleted lane.
5. Do not add an opt-in `--lane` flag. Leave `CHANGELOG.md` and `CLAUDE.md` to the release step, and keep `tests/test_delivery_flow_e2e.py` passing without editing it (IMPL-13 owns its one edit).

Follow the pattern in: `#G-116` and v23 `CR-04`'s Proposed subtraction cell.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tools/concurrent_test_run.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_routes.py`, `tests/test_concurrent_test_run.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `CloseRoundTests` test shows a non-final `close-round` runs no `clone` and no `integration-lane` step, creates no clone directory and writes its handover with the close step last; it fails against the guide's base.
- [ ] A `CloseRoundTests` test shows `close-round --final` still runs `clone`, `full-gate`, `quality-gate` and `readings` in that order, and `test_close_round_final_gate_overlay_supplies_ignored_environment` passes unchanged.
- [ ] `git grep -n -e run_integration_lane -e lane_inventory -e integration_modules -- tools tests` prints nothing at the round's result commit, and the implementation report names each deleted test method with its surviving cover or its deleted subject.
- [ ] `tests.test_wave_driver.CloseRoundTests`, `tests.test_wave_driver.DelegatedAndSiblingCloseTests`, `tests.test_wave_driver.SelfClosingWaveTests`, `tests.test_wave_driver.CloseRoundAutomaticSkipTests`, `tests.test_wave_driver_routes`, `tests.test_concurrent_test_run` and `tests.test_delivery_flow_e2e` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v23 `CR-04`'s reading, run from the toolkit repository root at the round's result commit, prints exactly `non-final lane planned: False`.

#### Edge cases
- `close_round_plan(declared, False)` with sibling runs or collections lists their retain, capture and operator-acts rows and still ends at `close`.
- A non-final close-round whose close step fails stops at `close` with the same exit status and handover row as at the base.
- A writer brief rendered after the change contains no sentence naming an integration lane.

#### Test scenarios
- **Unit:** `close_round_plan({"agents": []}, False)` returns names whose last entry is `close` and that contain neither `clone` nor `integration-lane`; `close_round_plan({"agents": []}, True)` ends with `readings`.
- **Integration:** `close-round 1 <run>` without `--final` over the `CloseRoundTests` fixture exits 0 with no `clone` directory under its run, and `close-round 2 <run> --final` runs the full gate.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: `start-native --continue` admits a native writer's own edits only behind its retained first admission

**Source:** `docs/audits/pragmatic-review-report-v24.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

A native shared writer runs `round_evidence.py start-native` before writing; `start_native` calls `codex_native.admit_workspace(..., starting_agent=agent)`, which admits only dirty paths inside siblings' ownership, so the starter's own edits always refuse. After a context compaction replays the brief, whose only startup instruction is "Before writing, run …", a writer that re-runs the check against its own admitted edits is refused, and its completed work is stranded: Discweave's Agent 6 lost a 45-minute delivery this way (`c2564753`, 9 files, +1505/−74, exactly its owned set). `R24/out/6-repro.txt` reproduces it in a `NativeFlowTests` fixture (first start `decision: proceed`; after an own write, `CODEX_NATIVE_EVIDENCE: the shared checkout carries unrelated or altered paths: f1.py`), and `start-native --continue` does not exist (`R24/out/6-continue-flag-now.txt`, exit 2). First-write cleanliness (`b8af78c3`) targets a stale writer's leftovers before admission and stays; this card adds continuation only behind the retained first admission.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_codex_native_flow.NativeFlowTests.test_start_native_continuation_binds_the_first_admission`. The observable is the exit status; the test covers true continuation, a missing first admission, another declaration, dispatch or HEAD, foreign edits, and contradictory terminal prose.

`docs/audits/pragmatic-review-report-v24.md#CR-01` — From the toolkit repository root: `python3 -m unittest tests.test_codex_native_flow.NativeFlowTests.test_start_native_continuation_binds_the_first_admission`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `8857ae75` (`R24/readings/cr01.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist). The reading measures the test this card adds and the code it exercises in `tools/codex_native.py` and `tools/round_evidence.py`.

#### What to do

1. On a pass, `round_evidence.start_native` appends one canonical row to an append-only per-launch file, `writer_checks.ledger_path(brief, agent)` with the suffix `.start-native.jsonl` in place of `.jsonl` (the brief is the writer dispatch's own brief). The row holds `mode: first`, `decision: proceed`, the declaration's SHA-256, `agent`, `task_name`, `dispatch`, `base`, `head` and the time. A first start that finds an existing `first` row for the same declaration refuses and names `--continue`. Update `start_native`'s "Read-only startup admission" docstring.
2. Add `--continue` to the `start-native` parser. A continuation admits dirty paths inside the starter's own `owned_files`, besides siblings' as now, only when the file's first row is `first`/`proceed` for the same declaration digest, agent, `task_name` and dispatch, `HEAD` still equals the launch base, and no dirty path lies outside own ∪ siblings. Put that arm in `codex_native.admit_workspace` (or a sibling it calls) so `prepare` and `declare`, which call it without `starting_agent`, are unchanged. Append every continuation attempt, admitted or refused, to the same file. Never read assistant or final-message text.
3. In `codex_native.bind` (`round_evidence.py bind-native`), refuse a binding whose `first` row's time lies outside the native child's spawn-to-terminal window it already reads from the rollout.
4. In the native brief `tools/wave_driver.py` renders, add one sentence after the first-start fence: run it once before the first write; after writing (for example after a context summary), run the same command with `--continue`, never the first start again. The continuation command comes after the first fence, because `start_writer` in `tests/test_codex_native_flow.py` takes the first `bash` fence. Add the same rule to `references/codex-native-writer.md`'s start-native paragraph.
5. Keep the sentence "native shared writers need start-native PASS, others CLEAN" byte-identical: `references/worker-execution-protocol.md`, `tools/context_packet.py`, `tests/test_skill_behaviour.py`, `tests/test_review_cycle_phase_contract.py` and `tests/test_codex_native_flow.py` pin it. An admission row is launch evidence, never a card verdict: capture, collection and verdicts are unchanged.
6. Add `NativeFlowTests.test_start_native_continuation_binds_the_first_admission` covering the finding's cases: (a) first pass, own write, `--continue` exits 0 with `decision: continue`; (b) an own write with no first row refuses; (c) a first row from another declaration or dispatch, or with HEAD moved, refuses; (d) a foreign path or an edit inside a sibling's overlapping scope refuses; (e) a final message claiming a start-native PASS with no row refuses, and a "no edits" final message leaves `capture` recording the owned diff. Point `writer_checks.LEDGER_ROOT` at the test's temporary directory.
7. Do not admit own edits whenever HEAD matches, fix only the brief, or parse exec output from the rollout; those are the finding's rejected alternatives.

Follow the pattern in: `R24/RESULT.md` item 6 and its fixture `R24/out/fixtures/test_v24_item6.py` (a `NativeFlowTests` subclass).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/codex_native.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, `references/codex-native-writer.md`, `tests/test_codex_native_flow.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `NativeFlowTests.test_start_native_continuation_binds_the_first_admission` covers cases (a) to (e) above, each asserting the whole printed line or exit status, and fails against the guide's base.
- [ ] `test_shared_start_refuses_foreign_self_ledger_and_head_changes` passes unchanged: an own edit before any first start still refuses.
- [ ] A test shows `bind-native` refuses a first-admission row whose time lies outside the child's spawn-to-terminal window.
- [ ] A rendered native brief carries the continuation sentence after the first-start fence, and `start_writer` still reads the first-start command from the first fence.
- [ ] `tests.test_codex_native_flow`, `tests.test_inner_redispatch`, `tests.test_review_cycle_phase_contract` and `tests.test_wave_driver.NativeRecordRetentionTests` pass at the round's result commit; `tests.test_skill_behaviour` fails, if at all, only on the recorded context figures the integration owner re-records.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v24 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- A second `--continue` after further own writes is admitted again and appends a second continuation row.
- A continuation after HEAD moved past the launch base refuses even with a valid first row.
- Deleting the per-launch file makes the next `--continue` refuse as case (b).

#### Test scenarios
- **Unit:** `admit_workspace` with a valid first row and the starter's own dirty `f1.py` admits under continuation and refuses without it.
- **Integration:** in the `NativeFlowTests` fixture, `start-native` exits 0, the writer edits `f1.py`, `start-native --continue` exits 0 with `decision: continue`, and the per-launch file holds one `first` row and one continuation row.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: The amend refusal names its cause and the `observe` route, and `implement` reads as a pending implementation

**Source:** `docs/audits/pragmatic-review-report-v24.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`inner_redispatch.amend` raises one message, `INNER_REDISPATCH: amendment needs the existing pending implementation ledger`, for four causes: the record is not a ledger, its parent is wrong, it is not the cycle's single ledger, or its latest row is not this guide's pending implementation. Discweave read the source to diagnose it, and the nearest-looking recovery, re-running `replay`, would have spent delivery round 2 of 5. `_pending_implementation` also requires the exact cell `implementation`, while the phase oracle's word is `implement` (`Phase.IMPLEMENT`), which committed ledgers use more often. `R24/out/7-repro-vocabulary.txt`: a ledger whose latest row says `implement` exits 2; `implementation` exits 0 with `effective_limit=3`. The precondition itself stays (pragmatic v6 `CR-03`).

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests.test_amend_refusal_names_the_observe_route_and_accepts_implement`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v24.md#CR-02` — From the toolkit repository root: `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests.test_amend_refusal_names_the_observe_route_and_accepts_implement`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `8857ae75` (`R24/readings/cr02.txt`); the fixture reading prints `PHASE='implement': 2 INNER_REDISPATCH: amendment needs the existing pending implementation ledger` (`R24/out/7-repro-vocabulary.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist).

#### What to do

1. In `tools/inner_redispatch.py` `amend`, split the one refusal into four, each naming its own condition. The phase branch names the latest row's Iter, phase and guide, says it is not this guide's in-flight implementation, and names the route: persist the in-flight attempt with `round_close.py observe` (same delivery round, exact `O(n)` predecessor, costs unchanged), commit, then amend, never re-run `replay`.
2. Make `_pending_implementation` accept the exact cell `implement` beside the legacy `implementation`; no prefix matching. Its other callers, `admit`'s continuation check and `round_close.py`'s continuation-grant check, share it and need no change.
3. Add `InnerRedispatchTests.test_amend_refusal_names_the_observe_route_and_accepts_implement` to `tests/test_inner_redispatch.py`, after `R24/out/fixtures/test_v24_item7.py`: a ledger whose latest row is `implement` admits with `effective_limit` 3; a package-only ledger exits 2 with the phase line naming `round_close.py observe` and "never re-run replay"; the existing amend tests that write `implementation` pass unchanged.
4. Do not infer permission from a package or reservation row, reset costs, backdate admission, open a round or accept an unauthenticated increase; and leave `references/execution-cost-controls.md` unchanged (`## Triage notes`).

Follow the pattern in: `R24/RESULT.md` item 7 and its fixture `R24/out/fixtures/test_v24_item7.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `InnerRedispatchTests.test_amend_refusal_names_the_observe_route_and_accepts_implement` shows a latest row `implement` admits with `effective_limit` 3 and a package-only ledger exits 2 with the phase line naming `round_close.py observe` and "never re-run replay"; it fails against the guide's base.
- [ ] Tests show each of the other three causes (not a ledger, wrong parent, not the single cycle ledger) refuses with a message naming that cause.
- [ ] The existing amend tests pass unchanged; `tests.test_inner_redispatch` and `tests.test_codex_native_flow` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v24 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- A latest row reading `implementing` or `implement ` with trailing text still refuses: only the two exact cells are pending.
- A latest row `implement` naming another guide refuses with the phase message naming that guide.
- `round_close.py`'s continuation-grant check admits a ledger whose latest row is `implement` exactly as it admits `implementation`.

#### Test scenarios
- **Unit:** `_pending_implementation(ledger_text, guide)` is true for a latest row `implement` or `implementation` naming the guide and false for `package`.
- **Integration:** `inner_redispatch.main([... "--amend-request", request])` over a package-only ledger exits 2 with a stderr line naming `round_close.py observe`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: Writer provenance admits a union path outside the net diff only when an admitted, re-read writer restored its value

**Source:** `docs/audits/pragmatic-review-report-v25.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`worker_terminal_record._writer_provenance` refuses unless the admitted tree's changed paths equal the writer union: `_tree_paths(before, after) != set(produced)`. A repair writer that restores paths a planned writer changed leaves a union larger than the net diff, so the verifier cannot launch. Litoralul's round 1 has no verdict because of it: the planned dispatch moved 4 tests and its repair moved them back, the union holds 413 paths and the net diff `624883c..1e7b089` 408, and the five extra paths have the same value at the base and at the repair writer's head (`R25/out/01-union-vs-net.txt`, `R25/out/02-path-values.txt`). The recorded rule (`3bb6811b`, "no commit may land … unaccounted for") needs only changed ⊆ union. Every caller (collect, `collection_reaches`, the committed-report reader) reaches this one comparison. `references/runtime-execution.md` states the equality in a sentence `writer_provenance_defects` (`tests/test_runtime_execution_contract.py`) pins as "must equal the union of terminal writer paths".

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_worker_terminal_record.NetZeroWriterUnionTests`. The observable is the exit status; the class admits a restored union and refuses an unattributed commit, an unrestored dropped path and all-unread writers by their whole messages.

`docs/audits/pragmatic-review-report-v25.md#CR-01` — From the toolkit repository root: `python3 -m unittest tests.test_worker_terminal_record.NetZeroWriterUnionTests`. The observable is the exit status.

Value at emission: Exit 1, `has no attribute 'NetZeroWriterUnionTests'` at `8857ae75` (`R25/out/14-absent-tests.test_worker_terminal_record.NetZeroWriterUnionTests.txt`); on the consumer's merged collection the reading prints `REFUSED` (`R25/out/06-item1-consumer.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the class does not exist).

Consumer reading, the finding's production subject (A-02). With `A` a `git clone --shared --no-checkout` of `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/litoralul-mobile-review/api`, from the toolkit repository root run `python3 -B -c "import json,sys;from pathlib import Path;sys.path.insert(0,'.');import tools.worker_terminal_record as w;d=json.loads(Path(sys.argv[2]).read_text());w.validate_writer_provenance(Path(sys.argv[1]),d['receipts'],sys.argv[3],manifest=d.get('manifest'),required_cards=['IMPL-1','IMPL-2','IMPL-3']);print('ADMITTED')" "$A" /Users/botmateusz/workspaces/szallas-apps-master/worktrees/litoralul-mobile-review/outputs/cycle-runs/wave1-20261027-112519/launch-verify/merged-collection.json 1e7b08998e0294ac659e4aeefd3c7a0f1266a947`. The observable is the exit status and the last output line. At the planning base `cbd711f0` it exited 1 with last line `tools.worker_terminal_record.WorkerReceiptError: admitted tree changed paths differ from terminal writer union`.

#### What to do

1. In `tools/worker_terminal_record.py` `_writer_provenance`, replace the equality with: every changed path is in the union, and every union path outside the changed set carries an admitted value some re-read writer produced (`after.get(path) in produced[path]`). That writer listed the path and ends at the base value, so it restored it. Writers never re-read (recorded only) contribute no values and can never excuse a path. Keep the refusal message `admitted tree changed paths differ from terminal writer union` byte-identical. The prototype is `R25/out/07-item1-proposed.diff` (+4/−1).
2. Add `NetZeroWriterUnionTests` to `tests/test_worker_terminal_record.py`, ported from `R25/out/scripts/item1_fixture.py`: P1, a planned writer moves paths and a repair writer restores them, is admitted; N2, an unattributed commit; N3, a dropped path no writer restores; and N4, a `recorded_from` reading where every writer is unread, each refuse with their whole message.
3. In `references/runtime-execution.md`, replace "must equal the union of terminal writer paths" with a clause saying the diff must be contained in that union and every other union path must hold a value an admitted, re-read writer produced. Keep the rest of the paragraph byte-identical and grow the file by at most 120 B. IMPL-13 edits the same file's `standard` row later in this agent.
4. In `tests/test_runtime_execution_contract.py`, move `writer_provenance_defects`'s "complete union" clause and the matching fragment in `test_writer_provenance_barrier_and_each_guarantee_are_read` to the new clause, so deleting it still reddens.
5. Do not add a declared net-zero flag or an operator input; that is the finding's rejected alternative.

Follow the pattern in: `R25/RESULT.md` item 1, `R25/out/07-item1-proposed.diff`, `R25/out/scripts/item1_fixture.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/worker_terminal_record.py`, `references/runtime-execution.md`, `tests/test_worker_terminal_record.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `NetZeroWriterUnionTests` admits P1 and refuses N2, N3 and N4 by their whole messages; it fails against the guide's base.
- [ ] The tests asserting `admitted tree changed paths differ from terminal writer union` pass unchanged: in `tests/test_round_evidence.py`, `tests/test_protected_runtime_record.py`, `tests/test_terminal_abort_recovery.py`, `tests/test_runtime_execution_contract.py` and `tests/test_worker_terminal_record.py`; `tests.test_worker_terminal_record` passes in full.
- [ ] `references/runtime-execution.md` states the contained-in-union clause with the restored-value condition; `writer_provenance_defects` reads that clause, and `test_writer_provenance_barrier_and_each_guarantee_are_read` reddens when it is removed; the file grows by at most 120 B.
- [ ] `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_writer_provenance_barrier_and_each_guarantee_are_read` passes; `tests.test_round_evidence`, `tests.test_protected_runtime_record` and `tests.test_terminal_abort_recovery` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, the context figures re-recorded by the integration owner.
- [ ] Production effect: v25 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, exits 0, and the consumer reading above exits 0 printing exactly `ADMITTED`.

#### Edge cases
- A union path outside the net diff whose admitted value only an unread writer lists still refuses with the unchanged message.
- A changed path no writer lists still refuses with the unchanged message.
- A restoring writer whose final value differs from the admitted value (a third value) does not excuse the path: it refuses.

#### Test scenarios
- **Unit:** `_writer_provenance` over P1's two-writer history admits; the same history with the repair writer's receipt dropped refuses.
- **Integration:** `round_evidence.py collect` over a fixture whose repair writer restores a planned writer's path exits 0 and lists both writers in its union.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-13

### IMPL-8: The author brief names the `--report` draft and keeps its `authorship`

**Source:** `docs/audits/pragmatic-review-report-v25.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`report_kit._brief`'s signer branch cites the guide, run directories and collections, but never the draft it is told to check, and never says to keep the draft's `authorship` record, which signing reads (`implementation_authorship.errors` via `round_close.report_author`, `REPORT_DRAFTER_REQUIRED`). Litoralul's hand-written signer brief said to drop the key, so signing refused and the orchestrator merged the record back by hand. `content_digest` excludes the authorship record, so carrying it forward is safe (`R25/out/11-item2-fixture.txt`). After IMPL-13 (`#G-118`) the kit writes one author's brief, the `signer` role; a draft reaches that author only through `report-kit --report <draft>`, whose path the brief still does not name, and a draft written before 16.9.0 carries a drafter record that committed-report readers still validate (`## Triage notes`).

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_report_kit.ReportKitTests.test_the_signer_brief_keeps_the_drafter_record`. The observable is the exit status of an exact-line assertion.

`docs/audits/pragmatic-review-report-v25.md#CR-02` — From the toolkit repository root: `python3 -m unittest tests.test_report_kit.ReportKitTests.test_the_signer_brief_keeps_the_drafter_record`. The observable is the exit status.

Value at emission: Exit 1, the test is absent at `8857ae75` (`R25/out/14-absent-tests.test_report_kit.ReportKitTests.test_the_signer_brief_keeps_the_drafter_record.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist).

#### What to do

1. In `tools/report_kit.py`, after IMPL-13 has made `_brief` the single author's brief: when `generate` receives `report`, the brief's `## Inputs` gains one line `- Draft: \`<the displayed report path>\`` and one sentence, exactly: `Edit the draft's facts into facts-signed.json and keep their authorship value unchanged: round_close.py report-author --role signer reads it, and the signature excludes it.` Without `report`, the brief carries neither line.
2. Add `ReportKitTests.test_the_signer_brief_keeps_the_drafter_record` to `tests/test_report_kit.py`: a kit generated with `--report` over a draft carrying a drafter record yields a `signer-brief.md` whose input line and sentence equal the expected text, compared with `assertEqual` on the exact lines (a literal `assertIn` over read text is a prose-presence assertion the whole-tree gate refuses); a kit without `--report` contains neither line.
3. Do not have the reader carry the record forward and do not drop the drafter-record requirement for committed reports; both are the finding's rejected alternatives.

Follow the pattern in: `R25/RESULT.md` item 2.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `ReportKitTests.test_the_signer_brief_keeps_the_drafter_record` asserts with `assertEqual` that a kit generated with `--report` carries the draft input line and the keep-`authorship` sentence, and that a kit without `--report` carries neither; it fails against the guide's base.
- [ ] `test_report_kit_cli_writes_both_briefs_hashes_and_route_scripts`, as IMPL-13 leaves it, and `tests.test_implementation_authorship` pass unchanged by this card.
- [ ] `tests.test_report_kit` passes at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v25 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- The brief's digest and launch script change with its text; the kit still writes the brief, its hash, its script and its route in one run.
- A kit generated from collections alone (no `--report`) renders the same brief as IMPL-13 leaves it.

#### Test scenarios
- **Unit:** `_brief` given a report path contains exactly one line naming it and the keep-`authorship` sentence; given none it contains neither.
- **Integration:** `round_close.py report-kit --report <draft>` over the `ReportKitTests` fixture writes a `signer-brief.md` whose sentence line equals the expected text.

#### Dependencies
- Blocked by: IMPL-13
- Blocks: nothing

### IMPL-9: The fix stage's brief carries the commit-subject card-list grammar, stated once for both stages

**Source:** `docs/audits/pragmatic-review-report-v26.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

The delegated pipeline gives its integrator stage the commit-subject card-list grammar `[IMPL-8, IMPL-9]` and gives its fix stage none: in `workflow_codex.stages`, "End each commit subject with its card list `[IMPL-n]` (for example, `[IMPL-8]` or `[IMPL-8, IMPL-9]`); the Commit cell is for display." sits in the integrator branch only (`R26/04-grammar-sentence.txt`). In the part-1 cycle's wave 2 the fix stage wrote `[IMPL-4][IMPL-6][IMPL-8][IMPL-13]` (`e1d07269`, `R26/02-fix-commit.txt`); the admission reader matches only a trailing bracket, credited the commit to `IMPL-13` alone, refused `IMPL-6` with `DELEGATED_REMEASUREMENT_REQUIRED: IMPL-6 python3 -m unittest tests.test_lightweight_contract row was not measured at that card's commit` and then `IMPL-13` as following it (`R26/03-close-handover.txt`), which cost one re-delivery run. The reader and its single grammar stay.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_workflow_codex.DelegatedStageTests.test_the_fix_brief_names_the_card_list_grammar`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v26.md#CR-01` — From the toolkit repository root: `python3 -m unittest tests.test_workflow_codex.DelegatedStageTests.test_the_fix_brief_names_the_card_list_grammar`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `f9ca69db` (`R26/01-absent-test.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist).

#### What to do

1. In `tools/workflow_codex.py` `stages`, move the sentence "End each commit subject with its card list `[IMPL-n]` (for example, `[IMPL-8]` or `[IMPL-8, IMPL-9]`); the Commit cell is for display." out of the integrator branch into the stage text both the integrator and the fix stage receive (the common block that ends with "Escape a literal pipe inside a cell with a backslash."), so the module holds it once. The integrator branch keeps "Measured at is a full commit ID inside base..HEAD and may be shared." in place.
2. Add `DelegatedStageTests.test_the_fix_brief_names_the_card_list_grammar` to `tests/test_workflow_codex.py`: the rendered integrator and fix briefs each contain the sentence exactly once, compared by count with `assertEqual`, and `tools/workflow_codex.py`'s source contains it exactly once.
3. Do not teach the admission reader a second grammar for repeated brackets; that is the finding's rejected alternative. IMPL-14 edits the integrator branch's last-card sentence in the same agent.

Follow the pattern in: v26 `CR-01`'s Proposed subtraction cell and the existing `DelegatedStageTests` brief renders.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `DelegatedStageTests.test_the_fix_brief_names_the_card_list_grammar` shows the integrator and fix briefs each carry the card-list sentence exactly once and the module source holds it once; it fails against the guide's base.
- [ ] The delegated admission's commit-subject reader is byte-identical: the existing tests of the `[IMPL-a, IMPL-b]` grammar pass unchanged.
- [ ] `tests.test_workflow_codex.DelegatedStageTests` and `tests.test_delegated_pipeline_integrity` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v26 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- The launcher brief, which commits nothing, carries no card-list sentence.
- A fix brief rendered for a workstream with one card states the same sentence as one with several.

#### Test scenarios
- **Unit:** `stages(...)` over the `DelegatedStageTests` fixture returns an integrator and a fix brief in which the sentence count is 1 each; the launcher brief's count is 0.
- **Integration:** `validate_stages` over a call whose stage briefs were rendered before the move refuses on the brief digest, and over freshly rendered briefs admits.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: The generated Workflow's no-delivery return names the `--decisions` relaunch

**Source:** `docs/audits/pragmatic-review-report-v27.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

The generated Workflow returns `{status: 'DELEGATED_NO_DELIVERY', results}` when the executor delivered nothing and the cards are not all measure-only (`workflow_codex.render_workflow`). The szallasappsource cycle ended `BLOCKED` on it: wave `r1-w5`'s writer paused for an operator answer it could not receive, the orchestrator told the operator the answer could not reach Codex, executed IMPL-5 itself, and verification refused that card for a missing writer receipt (`R27/D-03-consumer-route-evidence.txt`). The route existed: at 16.8.3 `prepare … --cards IMPL-5 --decisions decisions.json` under a `repair` budget is admitted and renders the answer under `## Operator decisions and approved criteria` (`R27/D-01-…`, `R27/D-02-…`). It is named only in `references/execution-cost-controls.md`. Only the status string is read (`delegated_routing.py`, `workflow_codex.py`), so a `next` member changes no reader.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_workflow_codex.WorkflowCodexTests.test_an_executor_that_changed_nothing_names_the_decisions_relaunch`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v27.md#CR-01` — From the toolkit repository root: `python3 -m unittest tests.test_workflow_codex.WorkflowCodexTests.test_an_executor_that_changed_nothing_names_the_decisions_relaunch`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `6908aa85` (`R27/01-absent-test.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist).

#### What to do

1. In `tools/workflow_codex.py` `render_workflow`, the generated script's `DELEGATED_NO_DELIVERY` return gains one member, `next`, whose value is exactly `A writer that stopped for an operator answer is relaunched with wave_driver.py prepare <guide> <wave> <base> --cards <card> --decisions <json> under a repair execution budget.` The `status` value, the all-measure-only continuation and every thrown error are unchanged.
2. Add `WorkflowCodexTests.test_an_executor_that_changed_nothing_names_the_decisions_relaunch` to `tests/test_workflow_codex.py`, beside the existing no-delivery run: it runs the generated script on a no-delivery launcher return and asserts `returned[0]["status"]` is `DELEGATED_NO_DELIVERY` and `returned[0]["next"]` equals the exact text with `assertEqual`.
3. Leave `references/execution-cost-controls.md`, `references/untrusted-content.md` and the retain readers in `tools/delegated_routing.py` and `tools/wave_driver.py` unchanged. Do not add an orchestrator-executed receipt; that and a sentence in `untrusted-content.md` are the finding's rejected alternatives.

Follow the pattern in: v27 `CR-01`'s Proposed subtraction cell and the existing no-delivery run in `WorkflowCodexTests`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `WorkflowCodexTests.test_an_executor_that_changed_nothing_names_the_decisions_relaunch` asserts the no-delivery return's `status` and its exact `next` text; it fails against the guide's base.
- [ ] The existing no-delivery tests (`test_a_no_delivery_run_closes_with_its_named_result_and_no_saved_return` and the run asserting `status` and the length of `results`) pass unchanged; an all-measure-only empty delivery still continues to the integrator.
- [ ] `tests.test_workflow_codex.WorkflowCodexTests`, `tests.test_delegated_routing` and `tests.test_delegated_pipeline_integrity` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v27 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- A delivering run's return has no `next` member.
- An executor return with `CODEX-EXIT` non-zero still throws `DELEGATED_EXECUTOR_FAILED` and returns nothing.

#### Test scenarios
- **Unit:** the rendered script text contains the `next` string once, inside the no-delivery return.
- **Integration:** running the generated Workflow on a launcher return whose `CODEX-DELIVERY=[]` yields one result whose `next` equals the expected text, and `retain` over that run's records still reads it as `DELEGATED_NO_DELIVERY`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: The immutability rule states the Handoff scope the guard enforces

**Source:** `docs/audits/pragmatic-review-report-v27.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** B — Lifecycle rule wording
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`references/review-lifecycle.md`'s guarantee list says "a committed lifecycle artifact is immutable — corrections create a new linked file." Its scope, that legacy documents without the five-field Handoff are outside automatic state, sits about 580 lines later under the `open` command only, and the enforcing reader is `finding_guard.py` `_active_at_ref`. A consumer DoD bullet demanded staged immutability errors naming all 34 retired paths; the guard named only the 4 that had a Handoff at the base, the bullet was unsatisfiable, and the consumer raised a ⚠️ IV over it (`R27/E-01-staged-check-and-scope-text.txt`). The guard keeps its scope; the rule states it where it is stated. `references/review-lifecycle.md` is on the mandatory path of four families, so the integration owner re-records the context figures.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_finding_guard.FindingGuardTests.test_the_immutability_bullet_states_the_handoff_scope_the_guard_enforces`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v27.md#CR-02` — From the toolkit repository root: `python3 -m unittest tests.test_finding_guard.FindingGuardTests.test_the_immutability_bullet_states_the_handoff_scope_the_guard_enforces`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `6908aa85` (`R27/02-absent-test.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist).

#### What to do

1. In `references/review-lifecycle.md`, replace the guarantee-list bullet's first line with exactly `- a committed lifecycle artifact is immutable — corrections create a new linked file. Legacy documents without the five-field Handoff remain readable but are outside automatic state.` (wrapped at the file's width; its continuation line naming `references/committed-artifact-repair.md` stays). In the open-work paragraph after the `finding_guard.py open` command, replace "Legacy documents without the five-field Handoff remain readable but are outside automatic state; when needed, import their actionable rows into a new `OP-nn` Findings report first." with exactly `When needed, import a legacy document's actionable rows into a new \`OP-nn\` Findings report first.` The file must not grow.
2. Add `FindingGuardTests.test_the_immutability_bullet_states_the_handoff_scope_the_guard_enforces` to `tests/test_finding_guard.py`: it reads the guarantee list, compares the whitespace-normalised immutability bullet with `assertEqual` to the exact text above, and shows on a fixture that `finding_guard` treats a committed document without the five-field Handoff as outside automatic state while a Handoff-bearing one is guarded, so the sentence and the guard are read together. Declare `@assertion_subject(PROSE_CONTRACT_SUBJECT)` for the text half, as the module's other prose readers do.
3. Do not add retirement-card wording to `impl-guide/SKILL.md` (47,999 of 48,000 B); that is the finding's dropped item.

Follow the pattern in: v27 `CR-02`'s Proposed subtraction cell; the existing `FindingGuardTests` fixtures for Handoff-less documents.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `FindingGuardTests.test_the_immutability_bullet_states_the_handoff_scope_the_guard_enforces` compares the bullet with `assertEqual` and reads the guard's Handoff scope on a fixture; it fails against the guide's base.
- [ ] `references/review-lifecycle.md` holds the Handoff-scope sentence once, in the guarantee list, and its byte count does not grow (`wc -c` before and after, both in the implementation report).
- [ ] `tests.test_finding_guard` and `tests.test_finding_guard_2` pass at the round's result commit; `tests.test_skill_behaviour` fails, if at all, only on the recorded context figures the integration owner re-records.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, the context figures re-recorded by the integration owner.
- [ ] Production effect: v27 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- `finding_guard.py check` still refuses a rewrite of a committed Handoff-bearing artifact with `committed lifecycle artifact is immutable` and still reads a Handoff-less one as legacy.
- No other section of `references/review-lifecycle.md` changes.

#### Test scenarios
- **Unit:** the normalised bullet equals the expected text; removing its second sentence makes the test fail.
- **Integration:** a fixture repository with one Handoff-less and one Handoff-bearing committed report, both edited and staged, yields a staged immutability error naming only the Handoff-bearing path.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: A comma-joined identity's refusal names the offending value

**Source:** `docs/audits/pragmatic-review-report-v27.md#CR-03`
**Severity/Priority:** 💡 low
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`references/review-cycle-phase-contract.py` `_exact_ref` splits a value at its last `#` and checks the path half with `_exact_markdown_path(path, kind="identity path")`. A comma-joined `--target-subset` value (`a.md#CR-01,b.md#CR-02`) leaves a `#` in the path half and refuses `identity path must be one exact Markdown path`, naming neither the value nor the flag. The szallasappsource consumer spent about 2.5 minutes and six `observe` calls before finding that `--target-subset` repeats (`R27/MINOR-01-observe-errors-at-16.8.3.txt`). The check keeps refusing; only its text changes.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_review_cycle_phase_contract.ExactRefTests.test_a_comma_joined_identity_names_its_value`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v27.md#CR-03` — From the toolkit repository root: `python3 -m unittest tests.test_review_cycle_phase_contract.ExactRefTests.test_a_comma_joined_identity_names_its_value`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `6908aa85` (`R27/03-absent-test.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the class `ExactRefTests` does not exist).

#### What to do

1. In `references/review-cycle-phase-contract.py` `_exact_ref`, pass `kind=f"identity path of {value!r}"` to `_exact_markdown_path`, so every refusal of an identity's path half names the whole offending value. `_exact_markdown_path` and its other callers are unchanged.
2. Add a new `ExactRefTests` class to `tests/test_review_cycle_phase_contract.py` with `test_a_comma_joined_identity_names_its_value`: `_exact_ref("docs/audits/a.md#CR-01,docs/audits/b.md#CR-02")` raises `EvidenceViolation` whose message equals exactly `identity path of 'docs/audits/a.md#CR-01,docs/audits/b.md#CR-02' must be one exact Markdown path` (`assertEqual` on `str(error)`), and a single exact identity is returned unchanged.
3. Do not accept comma-joined values; the check keeps refusing.

Follow the pattern in: v27 `CR-03`'s Proposed subtraction cell.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `ExactRefTests.test_a_comma_joined_identity_names_its_value` asserts the exact message; it fails against the guide's base.
- [ ] Every existing assertion on `_exact_markdown_path` messages for other kinds passes unchanged; `tests.test_review_cycle_phase_contract` passes at the round's result commit.
- [ ] `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` still exits 0 in the integrated whole-tree run.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v27 `CR-03`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- An identity whose path half is absolute or not `.md` names the value in its refusal too.
- An exact single identity is admitted unchanged.

#### Test scenarios
- **Unit:** `_exact_ref` over the comma-joined value raises with the exact message; over `docs/audits/a.md#CR-01` it returns the value.
- **Integration:** `_normalise_ref_set` at a public boundary given the comma-joined value in its set raises an `EvidenceViolation` whose message contains the whole value.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: One standard/default author drafts, decides and signs every implementation report

**Source:** `docs/audits/pragmatic-review-report-v28.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

A multi-card implementation report costs two Claude launches: an evidence-only drafter, then an Opus-high signer. In c19 the drafter ran 1,241 s (~$5.40) and the signer 718 s (~$10.39), re-reading almost exactly the drafter's input (19.62 M against 19.34 M cache-read tokens). Across 9 signer passes the signer changed one outcome word, which the drafter had already measured; the protected verifier downgraded 44 of 255 signer-`implemented` cards and verified none of the 13 the signers withheld (`R28/RESULT.md`). `implementation_authorship.single_author_class` already admits one standard/default author for a one- or two-card all-`implemented` report through the signer-only route (`SINGLE_AUTHOR_CARDS = 2`). `#G-118` approves making that class total: it reverses B-05, OP-02 and v23's kept cap; committed reports keep their drafter and signer records and keep validating; the protected verifier is unchanged.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_implementation_authorship.SingleAuthorReportTests.test_a_report_of_any_size_or_outcome_admits_one_standard_author`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v28.md#CR-01` — From the toolkit repository root: `python3 -m unittest tests.test_implementation_authorship.SingleAuthorReportTests.test_a_report_of_any_size_or_outcome_admits_one_standard_author`. The observable is the exit status.

Value at emission: Exit 1, the test is absent at `6908aa85` (`R28/out/10-absent-test.tests.test_implementation_authorship.SingleAuthorReportTests.test_a_report_of_any_size_or_outcome_admits_one_standard_author.txt`). Supplementary exact reading: `single_author_class` returns `False` for c19's 19-card map with `IMPL-9` failed (`R28/out/12-single-author-class-c19.txt`).

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist). The supplementary reading as an exact command over c19's committed report, from the toolkit repository root: `python3 -B -c "import sys;from pathlib import Path;sys.path.insert(0,'.');from tools.implementation_authorship import card_outcomes,single_author_class;m=card_outcomes(Path(sys.argv[1]).read_text());print(len(m),sorted(set(m.values())),'single_author_class =',single_author_class(m))" docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-impl-report-20261027-2045.md` printed `19 ['failed', 'implemented'] single_author_class = False`, exit 0. The committed-report reading, from the toolkit repository root: `python3 -B -c "import sys,subprocess;from pathlib import Path;sys.path.insert(0,'.');from tools import implementation_authorship as a;p=[x for x in subprocess.check_output(['git','ls-files','docs/impl-guides'],text=True).split() if '-impl-report-' in x and '## Implementation report authorship' in Path(x).read_text()];print('refused:',len([x for x in p if a.errors(Path(x).read_text(),root=Path('.'),artifact_path=x)]))"` printed `refused: 0`, exit 0.

#### What to do

1. In `tools/implementation_authorship.py`, make `single_author_class` hold for every readable outcome map with at least one card: delete `SINGLE_AUTHOR_CARDS` and the all-`implemented` clause, and rewrite the class comment. Delete `_signer_arm` and the branch of `resolve_route` that applies the `report signer effort` note on the promoted rung. Keep `_validate_author` for `drafter`, `_drafter_arm`, the contract identity, `ROLES`, `REPORT_SIGNER_BELOW_FLOOR` at `standard/default`, and `REPORT_DRAFTER_REQUIRED` for an unreadable map, so committed reports keep validating.
2. In `tools/report_kit.py` `generate`, write only the author role (`signer`): its brief, hash, run script and route; the existing-artifact check covers only those; the returned `roles` holds `signer` alone. `_brief` keeps one branch, titled as the single implementation report author, whose assignment is to assemble the report from the cited inputs and decide outcomes, deviations, warnings and Handoff State, writing `facts-signed.json`. IMPL-8 then adds its draft input line to this brief.
3. In `references/runtime-execution.md`'s `## Advisory calibration` table, delete `; report signer effort \`high\`` from the `standard` row; the `economy` row's `report drafter effort` note and `**Report drafter reason:**` stay, because the drafter-record reader reads them.
4. In `references/implementation-report-authorship.md` `### Draft and sign`, replace the two-author procedure with the one-author procedure: one standard/default author on either runtime gathers the evidence, decides, and signs with `report-author --role signer`, and `round_close.py report` publishes the signer-only record; a committed report's drafter and signer records keep validating. Keep verbatim the sentences tests pin: the `For each attempted card, record its literal \`Read how\` command …` sentence, `round_close.py report-author --role signer`, `--decisions <decisions.json> --required-readings <readings.json>`, and the digest paragraph.
5. Tests. Add `SingleAuthorReportTests.test_a_report_of_any_size_or_outcome_admits_one_standard_author`: reports of 1, 2, 3 and 19 cards, with all-`implemented` maps and maps holding `failed`, `blocked` and `partial`, each resolve the signer route at `standard/default` and sign alone with no drafter record on both runtimes, and a signer below `standard/default` still refuses `REPORT_SIGNER_BELOW_FLOOR`. Rewrite or delete every test whose subject is the cap or the promoted signer: in `tests/test_implementation_authorship.py` `test_a_downgraded_or_three_card_report_keeps_the_promoted_signer`, `test_a_three_card_signer_at_opus_high_is_admitted_and_below_it_is_refused`, `test_the_live_signer_route_is_opus_high_on_the_promoted_rung`, `test_the_signer_note_is_read_from_the_standard_promoted_rung_only` and `test_a_signer_without_a_drafter_is_refused_outside_the_class` (its unreadable-map half stays); in `tests/test_runtime_execution_contract.py` `test_standard_claude_cell_scopes_the_signer_effort_to_the_promoted_rung` (the expected `standard` cell loses the note) and the clause list of `test_on_demand_reference_carries_authorship_and_workflow_details` (each clause the new text keeps stays, and each one removed is named in the implementation report); in `tests/test_report_kit.py` every test iterating `("drafter", "signer")`; in `tests/test_delivery_flow_e2e.py` `stub_implementation_report`, which signs without a drafter record. The implementation report names each deleted test method with its surviving cover or its deleted subject.
6. In `tools/round_close.py`, change only the `report-kit` parser's help to name the single author's brief and launch script, and its `--report` help to name the author's draft; `report-route` and `report-author` keep `--role drafter`. Do not add a drafter-only publication path, and do not keep a second launch at standard; those are the finding's rejected options 1 and 2.

Follow the pattern in: `R28/RESULT.md` Option 4 and the existing `SingleAuthorReportTests` one- and two-card tests.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/implementation_authorship.py`, `tools/report_kit.py`, `tools/round_close.py`, `references/implementation-report-authorship.md`, `references/runtime-execution.md`, `tests/test_implementation_authorship.py`, `tests/test_report_kit.py`, `tests/test_runtime_execution_contract.py`, `tests/test_delivery_flow_e2e.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `SingleAuthorReportTests.test_a_report_of_any_size_or_outcome_admits_one_standard_author` covers 1, 2, 3 and 19 cards with mixed outcomes on both runtimes and the below-floor refusal; it fails against the guide's base.
- [ ] `git grep -n -e SINGLE_AUTHOR_CARDS -e _signer_arm -e "report signer effort" -- tools references tests` prints nothing at the round's result commit, and the implementation report names each deleted or rewritten test with its surviving cover or its deleted subject.
- [ ] `round_close.py report-kit` over the `ReportKitTests` fixture writes only `signer-brief.md`, `signer-brief.sha256`, `signer-run/signer.workflow.js` and `signer-run/signer-route.json`.
- [ ] The committed-report reading above prints `refused: 0` at the round's result commit: every committed signed implementation report, drafter and promoted signer included, still validates.
- [ ] `tests.test_implementation_authorship`, `tests.test_report_kit`, `tests.test_round_close`, `tests.test_report_preflight` and `tests.test_delivery_flow_e2e` pass at the round's result commit; `tests.test_skill_behaviour` fails, if at all, only on the recorded context figures the integration owner re-records.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, the context figures re-recorded by the integration owner.
- [ ] Production effect: v28 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, exits 0, and the supplementary reading over c19's committed report prints exactly `19 ['failed', 'implemented'] single_author_class = True`.

#### Edge cases
- An empty or unreadable outcome map is outside the class: a route resolved without a map keeps the runtime floor, and a signed report whose map is unreadable keeps `REPORT_DRAFTER_REQUIRED`.
- A committed report whose signer resolved at the promoted rung (Opus `high`) still validates: it is above the `standard/default` floor.
- `report-route --role drafter` and `report-author --role drafter` still resolve and record, so a drafter record a pre-16.9.0 draft carries stays readable.

#### Test scenarios
- **Unit:** `single_author_class` is true for `{"a": "failed"}`, for three `implemented` cards and for c19's 19-card map, and false for `{}`; `resolve_route("signer", "claude-code", outcomes=…)` for a 19-card map returns the `standard/default` rung.
- **Integration:** `report-kit` then `report-author --role signer` over a three-card draft with one `failed` card signs with no drafter record, and `round_close.py report` publishes it with `errors` empty.

#### Dependencies
- Blocked by: IMPL-7
- Blocks: IMPL-8

### IMPL-14: A measure-only last card's corpus row binds to the last committing card

**Source:** `docs/audits/pragmatic-review-report-v29.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

The delegated admission (`workflow_codex._close_agent`) requires the corpus-sweep test row on the workstream's last card, `cards[-1]`, at a commit whose record names that card, and the integrator brief tells the integrator to put it there. A measure-only last card has no commit. In the part-1 cycle's `attempt2-wave2` the last card IMPL-13 was declared measure-only, the sweep row sat at IMPL-11's commit, and admission refused IMPL-13 with `DELEGATED_REMEASUREMENT_REQUIRED: IMPL-13 python3 -m unittest tests.test_lightweight_contract row was not measured at that card's commit` (`R29/04-a2w2-imp13-refusal.txt`); the close was rerun with `--cards` for the three committed cards and IMPL-13 reached the verifier without a receipt. A measure-only last card adds no bytes, so the last committing card's commit is already final; the sweep still runs once, and a missing or failing row still refuses.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_workflow_codex_reports.DelegatedCardAdmissionTests.test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v29.md#CR-02` — From the toolkit repository root: `python3 -m unittest tests.test_workflow_codex_reports.DelegatedCardAdmissionTests.test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `2f9e065d` (`R29/02-absent-cr02.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist).

#### What to do

1. In `tools/workflow_codex.py` `_close_agent`, judge the corpus-sweep row on the last card of the workstream that is not declared measure-only, in place of `cards[-1]`; when no card is measure-only that is `cards[-1]` as today. The row must still be the newest sweep row in Git order, exit 0 and sit at a commit whose record names the judged card; a missing, failing or misplaced row still refuses with today's message, naming the judged card.
2. In the integrator brief `stages` renders, the sentence that names the last card for the `{CORPUS_CHECK}` row says the row goes on the last card that has a commit: the named last card unless it is declared measure-only, then the last card before it that commits.
3. Add `DelegatedCardAdmissionTests.test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card` to `tests/test_workflow_codex_reports.py`: a workstream of two cards whose last is measure-only, with the sweep row on the first card at its commit, admits both; the same with the row absent refuses naming the first card; a workstream whose last card commits keeps today's rule.
4. Do not forbid a measure-only last card in the guide; that is the finding's rejected alternative. IMPL-3 changes the executor-FAILED half of `_close_agent` in the same agent; keep its refusals intact.

Follow the pattern in: v29 `CR-02`'s Proposed subtraction cell and the existing `DelegatedCardAdmissionTests` sweep-row fixtures.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `DelegatedCardAdmissionTests.test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card` admits the measure-only-last workstream and refuses it without the row, naming the judged card; it fails against the guide's base.
- [ ] The existing sweep-row tests in `tests/test_workflow_codex_reports.py` pass unchanged, and a workstream whose cards are all measure-only still closes as today.
- [ ] A rendered integrator brief's last-card sentence names the last committing card rule, and `tests.test_workflow_codex.DelegatedStageTests` passes.
- [ ] `tests.test_workflow_codex_reports` passes at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v29 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- Two trailing measure-only cards move the judged card back past both.
- A measure-only card in the middle of the workstream does not change the judged card.

#### Test scenarios
- **Unit:** `_close_agent` over a fixture whose cards are `IMPL-1` (committed, sweep row at its commit) and `IMPL-2` (measure-only) returns no refusal; with the row removed it returns `DELEGATED_REMEASUREMENT_REQUIRED` naming `IMPL-1`.
- **Integration:** `close_receipts` over that fixture admits both cards in order.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: `launch-outcome` derives the lifecycle gaps between rounds, and each launch-verify final capture owner carries its head

**Source:** `docs/audits/pragmatic-review-report-v30.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

In a cycle of several rounds `launch-outcome` cannot assemble the cycle's union. Every round's launch-verify writes its final capture under the same owner, `FINAL_INTEGRATION_OWNER = "orchestrator:integration-final"`, so with every round's final collection passed `merge_collections` refused `writer 'orchestrator:integration-final' is admitted by more than one collection` (`R30/03-outcome-dup-owner.txt`); with only the last, launch preconditions refused `admitted tree changed paths differ from terminal writer union` (`R30/04-outcome-union.txt`), because the lifecycle-only commits between waves are in no collection. The part-1 cycle's closing outcome launched only after eight hand-built `round_evidence.py gap` collections (`R30/05-resume-lines.txt`). `gap_collection` already captures and collects one integration-only range and refuses a non-lifecycle path; one owner per capture stays.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_wave_driver.LaunchOutcomeTests.test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v30.md#CR-01` — From the toolkit repository root: `python3 -m unittest tests.test_wave_driver.LaunchOutcomeTests.test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `039d17cd` (`R30/01-absent-cr01.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist).

#### What to do

1. In `tools/wave_driver.py` `launch_verify`, name the final integration capture's owner by the head it captures, `orchestrator:integration-final-<head12>`, as the wave integration owners already are (`orchestrator:integration-w{N}-<head12>`); keep one helper that builds it, and confirm with `git grep` that every reader of `integration-final` accepts the new form.
2. In `launch_outcome`, before `merge_collections`, order the given collections by commit ancestry and, for every range between one collection's head and the next collection's base, and between the last collection's head and `--head`, that no collection covers, create a gap collection with `round_evidence.gap_collection` under an `orchestrator:` owner named by the range's head, in the outcome's output directory. A gap carrying a non-lifecycle path refuses exactly as `gap_collection` refuses today. No new flag.
3. Add `LaunchOutcomeTests.test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners` to `tests/test_wave_driver.py`: two rounds' wave and launch-verify final collections with lifecycle-only commits between them assemble without any hand-built gap, the two final owners differ, and a code commit inside a gap refuses by name. Update the assertions in `tests/test_wave_driver.py` and `tests/test_launch_outcome_routes.py` that pin `orchestrator:integration-final` to the head-named form.
4. Keep `tests/test_delivery_flow_e2e.py` passing without editing it; IMPL-13 owns its one edit. Do not add a `--gap` flag; that is the finding's rejected alternative.

Follow the pattern in: v30 `CR-01`'s Proposed subtraction cell; `round_evidence.gap_collection` and `round_close.integration_capture_owner_for_commit`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tools/round_evidence.py`, `tests/test_wave_driver.py`, `tests/test_launch_outcome_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `LaunchOutcomeTests.test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners` shows a two-round union assembled with derived gaps and distinct final owners, and a refusal for a code commit in a gap; it fails against the guide's base.
- [ ] A one-round `launch-outcome` whose collections leave no gap produces the same merged collection as at the base.
- [ ] `tests.test_wave_driver.LaunchOutcomeTests`, `tests.test_launch_outcome_routes`, `tests.test_round_evidence` and `tests.test_delivery_flow_e2e` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v30 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- Two given collections that overlap or are not in one ancestry line refuse by name rather than being merged.
- A gap range that is empty creates no gap collection.
- Ownership still applies: a code path in a gap still needs `--integration-path`/`--integration-repair` on the round that landed it.

#### Test scenarios
- **Unit:** the gap derivation over collections with heads `H1` and base `B2` (`H1` an ancestor of `B2`) and `--head` `H3` returns the ranges `H1..B2` and `H2..H3` and no others.
- **Integration:** `wave_driver.py launch-outcome` over the two-round fixture with only the close-round and launch-verify collections exits 0 and writes one gap collection per derived range.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-16: `close-round` captures orchestrator commits made between the wave base and integration

**Source:** `docs/audits/pragmatic-review-report-v30.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Close, admission and provenance routes
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5813 tests in 2285.6s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `6d48a0125a1be7d6a7996a16fac1325f327fcd34` (the part-1 cycle's last whole-tree run, `close-round 1 attempt3-wave1 --final`; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/attempt3-wave1/close-round/full-gate.log`, SHA-256 `0154fe288be2e0cef72aefcd076635d01d739b1518010c6e783c95214da60853`); every later commit up to the planning base touches lifecycle paths only. Modules: unmeasured.

#### Context

`round_close.integrate` takes the integration capture from the integrated head with expected base `capture_base or integration_base`, so a commit the orchestrator made between the wave base and integration is in no capture, and `close-round`'s collect step refuses the whole wave with `admitted tree changed paths differ from terminal writer union`. The part-1 cycle hit it when the blocking v29 `CR-01` fix had to land between `attempt3-wave1`'s reservation and its close: the rerun passed only with `--capture` of a capture made by hand in a clone at `efafdb37` from base `2f9e065d`, owner `orchestrator:pre-integration-w1-efafdb37` (`R30/05-resume-lines.txt`). The no-commits-between-cut-and-close rule stays the default; this supplies the capture a landed repair needs. Ownership is unchanged: a code path in that range still needs `--integration-path`/`--integration-repair`.

#### Reading at guide time

Source `Read how`, verbatim: From the repository root: `python3 -m unittest tests.test_wave_driver.CloseRoundTests.test_close_round_captures_orchestrator_commits_made_before_integration`. The observable is the exit status.

`docs/audits/pragmatic-review-report-v30.md#CR-02` — From the toolkit repository root: `python3 -m unittest tests.test_wave_driver.CloseRoundTests.test_close_round_captures_orchestrator_commits_made_before_integration`. The observable is the exit status.

Value at emission: Exit 1, `FAILED (errors=1)`: the test is absent at `039d17cd` (`R30/02-absent-cr02.txt`)

Re-run at the planning base `cbd711f0`: exit 1, `FAILED (errors=1)` (the test does not exist).

#### What to do

1. In `tools/round_close.py` `integrate`, when HEAD at entry is not the wave base and a capture is requested with the default owner, first write a pre-integration capture over `base..HEAD` (HEAD before the first pick) through `round_evidence.py capture`, owner `orchestrator:pre-integration-w{N}-<head12>`, to `capture-pre-integration.json` beside `--capture-output`; then pick and capture as today. Record it as one more step in the result. When HEAD equals the base nothing changes, and a rerun that finds the file reports it `done`.
2. In `tools/wave_driver.py` `close`, hand that capture to the collect step beside the run's other captures, so `close` and `close-round` admit the range without a hand-made `--capture`.
3. Add `CloseRoundTests.test_close_round_captures_orchestrator_commits_made_before_integration` to `tests/test_wave_driver.py`: a lifecycle-only orchestrator commit landed after the wave base closes through `close-round` with no `--capture`, its collection admitting the pre-integration owner; a code commit in that range still refuses by ownership unless `--integration-path`/`--integration-repair` name it. Add a `tests/test_round_close.py` test that `integrate` writes no pre-integration capture when HEAD equals the base.
4. Keep `tests/test_delivery_flow_e2e.py` passing without editing it; IMPL-13 owns its one edit. Do not lift the no-commits rule and do not treat those paths as lifecycle; those are the finding's rejected alternatives.

Follow the pattern in: v30 `CR-02`'s Proposed subtraction cell; `R30/05-resume-lines.txt` for the hand-made capture this automates.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures once, at the round's final integration, and updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/round_close.py`, `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `CloseRoundTests.test_close_round_captures_orchestrator_commits_made_before_integration` closes a wave with a landed orchestrator commit and no hand-made capture, and keeps the ownership refusal for a code path; it fails against the guide's base.
- [ ] A `tests/test_round_close.py` test shows `integrate` writes no pre-integration capture when HEAD equals the base, and the existing `integrate` tests pass unchanged.
- [ ] `tests.test_wave_driver.CloseRoundTests`, `tests.test_round_close` and `tests.test_delivery_flow_e2e` pass at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the planning base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v30 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0.

#### Edge cases
- A close-round rerun after a refused collect reuses the existing pre-integration capture instead of writing a second one.
- An explicit `--capture` covering the same range and a derived one never both reach the collection: one owner per range.

#### Test scenarios
- **Unit:** `integrate` with HEAD one lifecycle commit past `--base` writes `capture-pre-integration.json` whose owner is `orchestrator:pre-integration-w1-<head12>` and whose expected base is `--base`.
- **Integration:** `wave_driver.py close-round 1 <run>` over that fixture exits 0 and its `collect.json` admits the pre-integration owner beside the writers.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Every agent is `standard` and runs through the Claude Workflow delegated pipeline on Codex `gpt-6-luna` at `max`, under the executor act `docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06`. No card is `high`, so no wave mixes native and delegated writers. Within an agent, cards run in the listed order: the delegated admission prefix admits only the cards before a refused one, so each agent puts its smallest and surest cards first. Agent 1 starts with IMPL-7 by the coordinator's scheduling constraint: the Litoralul API consumer (draft PR #5) is blocked on v25 `CR-01`, so its fix lands in wave 1 at the front of the admission prefix. IMPL-7 is a +4/−1 measured prototype, so it is also among the surest. IMPL-13 and IMPL-8 come late because IMPL-8 follows IMPL-13, and IMPL-5, the largest guard extension, comes last. No commit lands between a wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — Agent 1 is one agent because `tools/wave_driver.py` (IMPL-3, IMPL-4, IMPL-5, IMPL-15, IMPL-16), `tools/workflow_codex.py` (IMPL-3, IMPL-9, IMPL-10, IMPL-14), `tools/round_evidence.py` (IMPL-1, IMPL-5, IMPL-15), `references/runtime-execution.md` and `tests/test_runtime_execution_contract.py` (IMPL-7, IMPL-13), `tools/report_kit.py` and `tests/test_report_kit.py` (IMPL-13, IMPL-8) and `tests/test_wave_driver.py` (IMPL-3, IMPL-4, IMPL-15, IMPL-16) are each changed by several of its cards
- Relation forced by: a card's test reads a file it does not own — `tests/test_round_evidence.py` (IMPL-1) imports `tools/worker_terminal_record.py` (IMPL-7); `tests/test_worker_terminal_record.py` (IMPL-7) imports `tests/test_runtime_execution_contract.py` (IMPL-13); `tests/test_runtime_execution_contract.py` imports `tools/round_evidence.py` and `tools/probe_runner.py` (IMPL-1, IMPL-5, IMPL-15, IMPL-2); `tests/test_codex_native_flow.py` (IMPL-5) imports `tools/inner_redispatch.py` (IMPL-6); `tests/test_inner_redispatch.py` (IMPL-6) imports `tools/round_evidence.py` and `tools/wave_driver.py`; `tests/test_review_cycle_phase_contract.py` (IMPL-12) imports `tools/round_evidence.py` and `tools/worker_terminal_record.py`; `tests/test_implementation_authorship.py`, `tests/test_report_kit.py` and `tests/test_delivery_flow_e2e.py` (IMPL-13) import `tools/round_close.py` (IMPL-16); each pair is mutual or reaches a co-owned file, so the cards share Agent 1 (`## Subject history and triage`)
- Relation forced by: dependency — IMPL-8 rewrites the author brief IMPL-13 leaves, so IMPL-13 precedes it in Agent 1
- **Agent 1 — Workstream A: Close, admission and provenance routes** — IMPL-7, IMPL-2, IMPL-6, IMPL-12, IMPL-1, IMPL-9, IMPL-10, IMPL-14, IMPL-4, IMPL-3, IMPL-16, IMPL-15, IMPL-13, IMPL-8, IMPL-5 — files: `tools/worker_terminal_record.py`, `references/runtime-execution.md`, `tools/probe_runner.py`, `tools/inner_redispatch.py`, `references/review-cycle-phase-contract.py`, `tools/round_evidence.py`, `references/full-measurements.md`, `tools/workflow_codex.py`, `tools/wave_driver.py`, `tools/concurrent_test_run.py`, `tools/round_close.py`, `tools/implementation_authorship.py`, `tools/report_kit.py`, `references/implementation-report-authorship.md`, `tools/codex_native.py`, `references/codex-native-writer.md`, `tests/test_worker_terminal_record.py`, `tests/test_runtime_execution_contract.py`, `tests/test_probe_runner.py`, `tests/test_inner_redispatch.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_round_evidence.py`, `tests/test_full_measurements_contract.py`, `tests/test_workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_routes.py`, `tests/test_concurrent_test_run.py`, `tests/test_round_close.py`, `tests/test_launch_outcome_routes.py`, `tests/test_implementation_authorship.py`, `tests/test_report_kit.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_codex_native_flow.py` — complexity: XL — reasoning: standard
- **Agent 2 — Workstream B: Lifecycle rule wording** — IMPL-11 — files: `references/review-lifecycle.md`, `tests/test_finding_guard.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 16 | XL | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method, never a whole slow module. Concretely:
- IMPL-2: `python3 -m unittest tests.test_probe_runner` and `python3 -m unittest tests.test_scratch_workspace_contract`.
- IMPL-6: `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests`.
- IMPL-1: `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests tests.test_full_measurements_contract`.
- IMPL-9: `python3 -m unittest tests.test_workflow_codex.DelegatedStageTests`.
- IMPL-10: `python3 -m unittest tests.test_workflow_codex.WorkflowCodexTests`.
- IMPL-14: `python3 -m unittest tests.test_workflow_codex_reports`.
- IMPL-7: `python3 -m unittest tests.test_worker_terminal_record` plus the `test_runtime_execution_contract` method `test_writer_provenance_barrier_and_each_guarantee_are_read`.
- IMPL-4: the classes `CloseRoundTests`, `DelegatedAndSiblingCloseTests`, `SelfClosingWaveTests` and `CloseRoundAutomaticSkipTests` of `tests.test_wave_driver`, plus `tests.test_wave_driver_routes` and `tests.test_concurrent_test_run`.
- IMPL-3: `python3 -m unittest tests.test_workflow_codex_reports` plus the new `tests.test_wave_driver` test and `DelegatedAndSiblingCloseTests`.
- IMPL-16: `tests.test_wave_driver.CloseRoundTests` and the `integrate` tests of `tests.test_round_close`.
- IMPL-15: `tests.test_wave_driver.LaunchOutcomeTests` and `tests.test_launch_outcome_routes`.
- IMPL-5: `python3 -m unittest tests.test_codex_native_flow`.
- IMPL-12: `python3 -m unittest tests.test_review_cycle_phase_contract.ExactRefTests`.
- IMPL-11: `python3 -m unittest tests.test_finding_guard.FindingGuardTests`.
- IMPL-13: `python3 -m unittest tests.test_implementation_authorship tests.test_report_kit` plus the two named `test_runtime_execution_contract` methods; `tests.test_delivery_flow_e2e` once, after the card's last edit.
- IMPL-8: `python3 -m unittest tests.test_report_kit`.

IMPL-7's consumer reading needs a consumer clone (A-02): it runs once, serially, from a `git clone --shared --no-checkout` of the consumer's `api`, never in the consumer's checkout and never in the toolkit's primary checkout.

Runs and integration:
- The run is named `c19p2b-w1`. It is prepared with `--executor-choice docs/audits/operator-decisions-20261025-2155-c18-cycle-delegation.md#X-06 --cycle-invocation claude-code:1258f657-43fe-4670-8028-1e2563a71196 --orchestrator-runtime claude-code`. The final integration owner is `orchestrator:integration-final`.
- This guide has one wave, so its only close is `close-round --final`; no non-final close runs, and no per-wave integration lane runs under the toolkit that still has one.
- After the wave's writers are integrated, and before the official gates run, the integration owner re-records the context figures IMPL-7, IMPL-11 and IMPL-13 move in `references/runtime-execution.md` and `references/review-lifecycle.md`. It runs `python3 tools/context_budget_rerecord.py apply --advance-provenance` in two passes, as separate commits, per `CLAUDE.md`'s gotcha. Until then, a `tests.test_skill_behaviour` failure that names only recorded context figures is expected.
- The orchestrator then runs the integrated whole-tree gate once, at the round's final integration commit, through `round_evidence.py gate-run`, under the host lock, with `ASYSTENT_REPRO_ROOT` set to the frozen clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`.
- This round's implementation report is the first written under IMPL-13's single author, because IMPL-13 lands before the report: the orchestrator generates it with the integrated toolkit's `report-kit`.
- `CLAUDE.md`'s current-state lines that this batch changes are updated at the release step, after `CLAUDE.md`'s readers run.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v23.md`, `docs/audits/pragmatic-review-report-v24.md`, `docs/audits/pragmatic-review-report-v25.md`, `docs/audits/pragmatic-review-report-v26.md`, `docs/audits/pragmatic-review-report-v27.md`, `docs/audits/pragmatic-review-report-v28.md`, `docs/audits/pragmatic-review-report-v29.md`, `docs/audits/pragmatic-review-report-v30.md`
- Scope: `docs/audits/pragmatic-review-report-v23.md#CR-01`, `docs/audits/pragmatic-review-report-v23.md#CR-02`, `docs/audits/pragmatic-review-report-v23.md#CR-03`, `docs/audits/pragmatic-review-report-v23.md#CR-04`, `docs/audits/pragmatic-review-report-v24.md#CR-01`, `docs/audits/pragmatic-review-report-v24.md#CR-02`, `docs/audits/pragmatic-review-report-v25.md#CR-01`, `docs/audits/pragmatic-review-report-v25.md#CR-02`, `docs/audits/pragmatic-review-report-v26.md#CR-01`, `docs/audits/pragmatic-review-report-v27.md#CR-01`, `docs/audits/pragmatic-review-report-v27.md#CR-02`, `docs/audits/pragmatic-review-report-v27.md#CR-03`, `docs/audits/pragmatic-review-report-v28.md#CR-01`, `docs/audits/pragmatic-review-report-v29.md#CR-02`, `docs/audits/pragmatic-review-report-v30.md#CR-01`, `docs/audits/pragmatic-review-report-v30.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `cbd711f07502e8e2af6e225719ad33cefff755b6`, the part-1 cycle's final head
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md`
