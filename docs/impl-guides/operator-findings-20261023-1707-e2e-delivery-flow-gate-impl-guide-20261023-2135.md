# Implementation guide — end-to-end delivery-flow gate, outcome blockers, evidence retention and consumer delivery blocks

**Toolkit version:** 16.6.0
**Source:** `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md`, `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md`, `docs/audits/pragmatic-review-report-v10.md`, `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md`
**Generated:** 2026-10-23 21:35 CEST
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261023-2110.md`
**Acceptance sweep:** none

## Subject history and triage

Mateusz's request of 2026-10-23, "daj test end to end dla kolejnej wersji od razu po wydaniu", opens 16.7.0 (root 1's `**Source:**`), and his later request, "Dodaj jeszcze do tego cyklu dodanie obsługi czyszczenia dowodow katalog: ~/.local/share/plumbrule/delivery-evidence miało już 36gb", added the evidence cleanup (root 2's `**Source:**`). The roots, in order, are `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md` (`OP-01`..`OP-04`: the end-to-end delivery-flow gate and the three 16.6.0 closing-outcome blockers G-67 names), `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md` (`OP-01`..`OP-03`: a safe evidence-root cleanup command), `docs/audits/pragmatic-review-report-v10.md` (`CR-01`..`CR-04`: two consumer delivery blocks, DIX's dropped global-gate act and asystent-2's unclosable mixed wave, admitted by `/add-to-cycle`) and `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md` (`OP-01`, `OP-02`: the automatic closed marker and the waves root, the two proposals of root 2 that `docs/audits/operator-decisions-20261023-2115-proposals-at-planning.md#G-73` admitted, extending root 2's tool). The severity filter is `low`, so every finding clears it and each becomes one card. No finding is a persisting recurrence of an open ref (`finding_guard.py open` at the guide base lists no earlier ref on any of these subjects). This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row; the decisions it relies on are already committed (`## Triage notes`).

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany": every card's Definition of Done ends in the production effect its root row's `Read how` measures at the round's result commit, never in a unit test alone. Root 1's `OP-03` is the one exception the operator already decided: its published reading lost its inputs with the evidence root (G-68), so its card carries a self-contained fixture regression of both arms, and the closing outcome closes the unreadable reading by the decision row G-68 approved.

Attempted cycles, derived per subject from the lineage (an attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close):

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| Root 1 `OP-01`, a test of the whole delivery flow | none: 113 component modules, none drives one repository through `prepare`, `close-round`, `report-kit`, `launch-verify` and `launch-outcome` (E-04) | not attempted | 0 |
| Root 1 `OP-02`, a discharged card in the dirty set | `8d48353a` (2026-09-29) admitted a committed decision closing a held target IV (`TargetIVDecisionClosure`); no card named a planning card whose own Sources are discharged | not attempted | 0 |
| Root 1 `OP-03`, `launch-outcome` captures | 16.3.0 `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431.md` built `launch-outcome`; 16.6.0 `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md#IMPL-1` (a reservation committed after the writer base) | `IMPL-1` `verified` at `…-0956-verify-report-20261023-0311.md` and `…-1528.md` (converged); a non-last wave without captures and writer commits integrated as cherry-picks across several close runs are fresh (E-06) | 0 (converged) |
| Root 1 `OP-04`, scoped admission of a `not checked` card | `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md` (scoped outcomes beside dirty repair, `70d0c390`) | its findings closed (`docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`, `…-reader-repair-verify-report-20260917-1720.md`; none is open); the abstaining `not checked` row after a repair round is fresh (E-07) | 0 (converged) |
| Root 2 `OP-01`..`OP-03`, evidence-root cleanup | none: `codex_wave.py close --prune` removes writer worktrees from a repository's side and reads no evidence root (E-02); it is unchanged here | not attempted | 0 |
| Root 3 `CR-01`, the global-gate act on dispatch routes | 16.5.0 `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md#IMPL-12`; 16.6.0 `…-0956.md#IMPL-19`..`#IMPL-24` | all `verified` (converged); five dispatch routes that never pass the context's act are fresh (DIX relay) | 0 (converged) |
| Root 3 `CR-02`, a terminal copy read as a live ledger | 16.4.0 `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-17` | `verified` at `…-0455-verify-report-20261020-0310.md` (converged); a pre-16.5.0 `# Terminal` title without `**Live register:**` is fresh | 0 (converged) |
| Root 3 `CR-03`, sibling runs with different bases | 16.2.0 `docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831.md#IMPL-2` (`c50f4d00`); 16.6.0 `…-0956.md#IMPL-25` (committed reservation) | `IMPL-2` `verified` at `…-1831-verify-report-20261014-2305.md`; `IMPL-25` `verified` at `…-1528.md` (converged); two committed reservations of one mixed wave are a consequence shape no card named | 0 (converged) |
| Root 3 `CR-04`, captures outside a close's card subset | `047dc954` (2026-09-06, `collect` takes a card subset), `4a80224b`/`92b1e57b` (close-round capture rows) | converged; filtering `collect`'s captures by the subset was never carded | 0 |
| Root 4 `OP-01`, `OP-02`, the automatic closed marker and the waves root | none: root 2's proposals P1 and P3, accepted by G-73 | not attempted | 0 |

No subject reaches three attempted cycles or two attempted cycles each ending in a fresh finding, so the non-converging gate does not fire; every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. IMPL-1 (`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-02`) is `high` because its triage line names an architectural change: a new typed decision input to the phase contract's dirty set and clean-phase rule, produced by `round_close`'s replay, across `references/review-cycle-phase-contract.py` and `tools/round_close.py`; IMPL-2 builds on the same replay and IMPL-11's `discharged_partial` path reads it. IMPL-2 (`#OP-04`) is `high` for the same class of reason: its triage line names a contract change across the same two modules (the phase contract's scoped-admission rule and `round_close`'s replay of committed scoped outcomes move together through one shared predicate), and it extends IMPL-1's replay and test module in IMPL-1's agent, which resolves one tier. Every other card is `standard` by subject: none repeats a card that recorded `failed` or `partial`, and none names an architectural change. Standard cards run on Codex `gpt-6-luna` at `max` through the delegated pipeline under the executor act `docs/audits/operator-decisions-20261023-1905-c17-cycle-delegation-and-lost-readings.md#X-05` (economy and standard); the `high` agent runs natively on Claude.

Wave derivation. Relation 1 is read as `cross_owner_import_relation_defects` reads it, over the module-scope imports of every owned test module, and with the executor act it fixes the structure:
- `tests/test_wave_driver.py`, `tests/test_launch_outcome_routes.py` and `tests/test_global_gate_resumption.py` import `tools/round_close.py` at module scope, so the agent that owns them (Agent 2) runs after the owner of `tools/round_close.py` (Agent 1).
- `tests/test_review_cycle_phase_contract.py` imports `tools/round_evidence.py` and `tools/worker_terminal_record.py`, which Agent 2 changes, so Agent 1 does not own it: IMPL-1 and IMPL-2 write their tests into a new module, `tests/test_resume_closures.py`, which imports `tools.round_close` alone at module scope, and leave the existing phase-contract tests' assertions true (IMPL-2's edge case names the one that pins today's refusal).
- Agent 1 is `high` and native; Agents 2 and 3 are `standard` and delegated. One wave holding both is a mixed wave: two `prepare --cards` runs, each committing its own reservation, whose sibling close is exactly what `docs/audits/pragmatic-review-report-v10.md#CR-03` and `#CR-04` repair (v10's admission note: they land before the cycle's first mixed wave closes, or its waves are prepared unmixed). Every wave of this guide is therefore unmixed: wave 1 is one native run, waves 2 and 3 are one delegated run each, so no wave of this cycle depends on the unrepaired sibling close.
- Agent 3 (the evidence-retention tool of roots 2 and 4, plus the `floor met` row of `review-cycle/SKILL.md`) touches nothing the other agents own and joins the delegated wave 2.
- IMPL-11 (root 1 `OP-01`) drives `tools/round_close.py` and `tools/wave_driver.py` as subprocesses and its `discharged_partial` path and full flow reach `resume` and `launch-outcome` (root 1 A-04), so it runs in wave 3, after IMPL-1 and IMPL-7; its sibling-run path also needs IMPL-5 and IMPL-6.

Relations 2 to 5. No card states a byte count, payload size or headroom over a sibling's path (relation 2). IMPL-2 extends IMPL-1's new test module, IMPL-7 uses the lifecycle-record predicate IMPL-5 creates, and IMPL-9 and IMPL-10 extend the tool IMPL-8 creates, and IMPL-12 and IMPL-13 extend it too, so each pair shares its agent (relation 3). Relation 4 was derived by running CLAUDE.md's context-budget one-liner over every scoped tracked path (`tools/wave_driver.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tools/inner_redispatch.py`, `references/review-cycle-phase-contract.py`, `tools/gate_depth.py`): each prints `[]`, so no card reaches a mandatory path and no context figure moves; no fixture under `tests/fixtures/` binds a byte count to these files. The exception is `review-cycle/SKILL.md`, which IMPL-12 changes: the one-liner prints `[(75462, 'delivery')]` for it, so its bytes move the delivery family's recorded context figures (`tests/fixtures/skill-behaviour/context-budget.json`, read by `tests.test_skill_behaviour`). That re-record is the integration writer's step after wave 2 integrates, two passes of `tools/context_budget_rerecord.py apply --advance-provenance` as separate commits, and no other card grows a mandatory-path file, so it orders no pair; `python3 tools/skill_payload_budget.py` puts the file at 47,878 B of its 48,000 B target, so IMPL-12 offsets its words inside it. No card's subject exists only after a sibling's removal (relation 5): IMPL-3 removes an option no other card uses.

The one shared-file pair inside a wave is `tools/wave_driver.py` (IMPL-5, IMPL-6, IMPL-7) and `tools/round_evidence.py` (IMPL-3, IMPL-5): one agent, so no concurrent owners. Within each agent cards run in the listed order.

Root 1 `OP-01`'s release gate is the published block itself: an undeclared module under `tests/` belongs to the `full` depth `tools/concurrent_test_run.py` runs by default (E-10), so IMPL-11 adds no gate declaration. Its reading's own limit is that it trusts the module's step log (a stand-in that only writes log lines reads `pass/ok`, verified at emission), so IMPL-11's Definition of Done makes the module falsifiable from outside: every logged step is a real subprocess of `tools/wave_driver.py` or `tools/round_close.py` whose exit the test asserts, and revert probes of IMPL-1, IMPL-5 and IMPL-7 turn the named path red with the step name.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`; each card's own reading and tests are its measurement. Every card's test baseline is the last whole-tree reading: the 16.6.0 protected verifier's run at `c60994ce`, whose `tools/`, `references/` and `tests/` trees equal the guide base.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated as decisions here: `docs/audits/operator-decisions-20261023-1905-c17-cycle-delegation-and-lost-readings.md#X-05` (economy and standard implementation in this session's invocation `claude-code:7bc9d4b7-c8e0-487e-95a8-e850291067ab` runs on Codex `gpt-6-luna` at `max`; `high` stays native) and `#G-68` (root 1 `OP-03`'s published reading lost its inputs; IMPL-7 carries a fixture regression of both arms, the closing outcome still runs the published reading, and an unreadable result closes by the decision row G-68 approved, citing IMPL-7's fixture reading at the delivery commit; no 16.6.0 record is restored or fabricated); `docs/audits/operator-decisions-20261023-1935-evidence-retention-rules.md#G-69`, `#G-70` and `#G-71` (root 2's checkout-pruning, closed-run and citation-source rules, root 2's conflicts C-01..C-03, approved criteria for IMPL-8 to IMPL-10, IMPL-12 and IMPL-13); `docs/audits/operator-decisions-20261023-2145-evidence-marker-rules.md#G-74` and `#G-75` (root 4's conflicts C-01 and C-02: only a `round-close-resume-v1` record with `cycle_complete: true` closes a run automatically, and a wave run is the cycle's by its own `launch-input.json` `root` and `guide`; approved criteria for IMPL-12 and IMPL-13); `docs/audits/operator-decisions-20261023-2115-proposals-at-planning.md#G-72` (root 1's frozen-pipeline proposal P1 is rejected and is no card) and `#G-73` (root 2's automatic closed marker and waves-root proposals join this cycle through the fourth root, `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md`; the pointer-file proposal P2 is not taken); root 1's G-64 (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md`: defects found from 16.6.0's verification launch onward open this batch), G-66 (`docs/audits/operator-decisions-20261023-1550-op-17-discharge.md`: the discharge IMPL-1's reading replays) and G-67 (`docs/audits/operator-decisions-20261023-1608-release-16-6-0.md`: the three closing-outcome blockers).

Source conflicts and assumptions carried into cards: root 1 A-01 (the reading scripts under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c17/readings/` stay unchanged until the closing outcome; their SHA-256 at planning: `e2e_flow.py` `aaaabc4b4ed8c3187946eb98ab8b7964e892b8acb32638ac9a65d38830a36da3`, `resume_discharged.py` `61e3705181cb176195ddbc551c3a8051dd5751025886c10df4ace09403cf826e`, `launch_outcome_multiwave.py` `2aee42cd95e343732a0b6e0137cfa864695ae0a9b081184c44c9f2aac081f1e5`, `scoped_not_checked.py` `f52d7c42067ed475619d568deb5dbff856b7853efa656df6f022e79eb320c0a8`, `controls/e2e_standin.py` `d93ffe0095550f6b145e2becf68e9c87ac8685147e19cc440ea68d988c2db75f`; the directory holds no `SHA256SUMS`), A-02 (a reading that resolves a Claude route runs after `python3 tools/claude_models.py refresh`; a `CLAUDE_MODEL_EVIDENCE_*` refusal is an environment refusal, never a value), A-03 (IMPL-11's step record is the acceptance interface), A-04 (IMPL-11 after IMPL-1 and IMPL-7); root 2 C-01..C-03 (decided as G-69..G-71), A-02 (the readings read the exact spellings: the tool path, `list`, `prune`, `--root`, `--repo`, `--apply`, the JSON field names, the five reason words, the marker line `Evidence status: closed` and the record name `removal-*.json`), A-03 (root 2's reading scripts stay unchanged; `shasum -a 256 -c SHA256SUMS` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root2/`), A-04 (open handles from the host's process table; unreadable means every run is kept), A-05 (a patch-equivalent commit is not regenerable), A-06 (`--root` defaults to the delivery-evidence root; root 4 `OP-02` widens that default to both roots); root 4 A-01 (the readings read the exact spellings `close RUN --resume RECORD --repo REPO`, `--waves-root`, both default roots, each run entry's `root`, the heading `### The four terminators, each ending in a report` with its first cells, and the token `evidence_retention.py close`), A-02 (wave runs written under an evidence run are covered by that run's marker), A-03 (root 4's reading scripts stay unchanged; `shasum -a 256 -c SHA256SUMS` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root4/`), A-04 (a wave run without `launch-input.json`, and the wave runs of cycles that ended before this delivery, stay `not-closed` until marked by hand); root 3's readings and stand-ins are pinned by `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/SHA256SUMS`.

G-66's `Revisit when` ("a wave of the next delivery cycle, closed with 16.6.0 or later and hitting no newly found pipeline defect, reads more than one close-round run or a `--skip` flag") is observed on this cycle's own waves; the orchestrator keeps each wave's per-run close-round record for it. It is no card of this guide.

Root 3's proposal for root 1 `OP-01` (`docs/audits/pragmatic-review-report-v10.md` `## Summary`, "Proposal, not a finding") is taken in its cheap half only: IMPL-11 adds a `test_sibling_runs_close` path (two real native `prepare --cards` runs of one wave, each committing its own reservation, closed by one `close-round --with-run`), which crosses IMPL-5's and IMPL-6's seam at the flow level. Its other half, `test_global_gate_resumption` (a `GLOBAL_GATE`-stopped verification, a committed act, `resume`, `repair-preflight`, `prepare --attempt-context`, `start-native`, a declared-loss `capture` and `collect`), is not taken: it needs a failing-global-gate verification and an act fixture the flow test otherwise never builds, and root 3 `CR-01`/`CR-02`'s own reading already drives DIX's real chain through those steps. Neither half is a finding; both stay outside every target value.

Outside this guide's scope, and named so their absence is not read as completion: every other ref `finding_guard.py open` lists at the guide base (56 at `50686448`, among them `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-02` to `#EFF-05` and the legacy `IV-nn` refs of 2026-08); the scope gate admits none of them without an operator answer.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-01` | the published gate block → `tools/concurrent_test_run.py` at depth `full` → `tests/test_delivery_flow_e2e.py`, which runs `tools/wave_driver.py` and `tools/round_close.py` as subprocesses; IMPL-11, Agent 4 | OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-02` | `round_close.py resume` → `resume_machine` → the phase contract's dirty set and clean phase; IMPL-1, Agent 1 | OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-03` | `wave_driver.py launch-outcome` → `_outcome_wave_captures` and the per-wave `round_evidence.py collect`; IMPL-7, Agent 2 | IMPL-7's fixture reading of both arms (G-68); OP-03 reading recorded | Orchestrator integrator |
| `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-04` | `/outcome-review --scoped` admission → `begin_scoped_outcome`; `round_close.py resume` replay of a committed scoped outcome; IMPL-2, Agent 1 | OP-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-01` | `python3 tools/evidence_retention.py list` → the shared run classification; IMPL-8, Agent 3 | root 2 OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02` | `list` and `prune` → one classification function; IMPL-9, Agent 3 | root 2 OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-03` | `python3 tools/evidence_retention.py prune --apply` → `git worktree remove` in the owning repository and the `removal-*.json` record; IMPL-10, Agent 3 | root 2 OP-03 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v10.md#CR-01` | `wave_driver.py prepare`, its `declare` subprocess, `close`, `launch-verify` and `codex_wave.py` → `round_evidence.repair_dispatch_context`; IMPL-3, Agent 2 | CR-01 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v10.md#CR-02` | `wave_driver.py prepare` → `inner_redispatch.admit` → `cycle_ledgers`, `ledger_parent`; IMPL-4, Agent 2 | CR-02 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v10.md#CR-03` | `wave_driver.py close-round --with-run` → `_validate_sibling_runs`, `close_round`'s capture steps, `close` → `round_evidence.py collect` → `worker_terminal_record.validate_writer_provenance`; IMPL-5, Agent 2 | CR-03 reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v10.md#CR-04` | `wave_driver.py close-round --cards` → `close`'s `collect_and_write`; IMPL-6, Agent 2 | CR-04 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-01` | `python3 tools/evidence_retention.py close` → the record gate and the state-file marker; `review-cycle/SKILL.md`'s `floor met` terminator row names it; IMPL-12, Agent 3 | root 4 OP-01 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-02` | `list`/`prune` with no `--root` → both default roots; `close` → the cycle's wave runs by `launch-input.json`; IMPL-13, Agent 3 | root 4 OP-02 reading | Orchestrator integrator |

## Cards

### IMPL-1: `resume` takes a card out of the dirty set once every Source finding it plans is discharged on it

**Source:** `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — Lifecycle closure: discharged cards and scoped admission
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`round_close.resume` (`tools/round_close.py` near 6699) prints `phase` and `dirty` from the machine `resume_machine` (near 5759) replays. In `references/review-cycle-phase-contract.py`, `_accept_verification` (near 6340 to 6400) sets `Phase.VERIFY_CLEAN` only when every target card is cumulatively `verified`, and `_dirty_target_cards` (used near 5574 and 4918) has no input for a decision. The one decision input the oracle takes today is `TargetIVDecisionClosure` (near 1215), which `round_close._decision_closures` (near 4404) builds from `_decisions_by_identity` (near 4222) for a held target IV only. G-66 (`docs/audits/operator-decisions-20261023-1550-op-17-discharge.md`) discharged 16.6.0's `OP-17` on its sole planning card `IMPL-8`, yet `resume` reads `phase=verify dirty` with `IMPL-8` dirty exactly as before the discharge (E-05), so the cycle could only end by a release decision (G-67). This card's triage line names the architectural change: a new typed decision input to the phase contract's dirty set and clean-phase rule, produced by `round_close`'s replay, across `references/review-cycle-phase-contract.py` and `tools/round_close.py`; IMPL-2 builds on the same replay and IMPL-11's `discharged_partial` path reads it.

#### Reading at guide time

`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-02` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c17/readings/resume_discharged.py tools/round_close.py` — from the toolkit repository root; the measured tree's `tools/round_close.py` runs against data clones pinned at `1533616a` (discharged) and `fbe65937` (control); exact structural reading: resume's JSON `phase` and `dirty` fields

Value at emission: At `3872290e`: `discharged: phase=verify dirty dirty=[IMPL-8]; control: phase=verify dirty dirty=[IMPL-8]`; after this finding: `discharged: phase=verify clean dirty=[]; control: phase=verify dirty dirty=[IMPL-8]`

Guide-time re-reading by the coordinator at `b23eb3e0` (whose `tools/round_close.py` and `references/review-cycle-phase-contract.py` equal the guide base), output `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/r1-out/op02.txt`: `discharged: phase=verify dirty dirty=['docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md#IMPL-8']; control: phase=verify dirty dirty=['docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md#IMPL-8']`. The reading prints the full card ref where the report's value abbreviates it to `IMPL-8`.

#### What to do

1. In `tools/round_close.py`'s replay (`resume_machine`), derive a typed closure for each target card when every one of its `**Source:**` refs carries a `discharged` row the canonical reader admitted (`_decisions_by_identity`) and that row's `Convergence evidence` names this card as the sole planning card. Read it under the rules `_decision_closures` already applies to a held IV: a lifecycle corpus identical to HEAD and the decision report's committed bytes.
2. In `references/review-cycle-phase-contract.py`, admit that closure as exact typed evidence (a frozen dataclass validated at its boundary, like `TargetIVDecisionClosure`) and leave a closed card out of the dirty target set and out of the clean-phase test. A verification whose only non-`verified` target cards are closed this way then reaches `Phase.VERIFY_CLEAN`. The card's `cumulative_outcomes` entry keeps its recorded outcome (no card becomes `verified`), no round is refunded, and no repair selection names it.
3. `resume`'s printed `phase`, `dirty`, `repair_selection` and `next_attempt` read through it; its `verified` list does not name the card.
4. Create `tests/test_resume_closures.py`, importing `tools.round_close` and no other tool at module scope (`## Subject history and triage` says why), and load the phase contract through `round_close`'s own loader.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `references/review-cycle-phase-contract.py`
- New files: `tests/test_resume_closures.py`
- Dependencies: none

#### Definition of Done
- [ ] The new tests in `tests/test_resume_closures.py` pass at the round's result commit, and the discharged-sole-source case fails against the guide's base.
- [ ] A test shows that a partial card with one discharged and one open Source ref stays in `dirty`, and that a discharged card stays out of `verified` with `spent_rounds` unchanged by the discharge.
- [ ] `tests.test_review_cycle_phase_contract`, `tests.test_round_close`, `tests.test_round_close_outcome_resume` and `tests.test_global_gate_resumption` pass unchanged at this wave's integration commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: root 1 OP-02's reading, run from the toolkit repository root at the round's result commit, prints the after-value `discharged: phase=verify clean dirty=[]; control: phase=verify dirty dirty=[IMPL-8]`, with the control arm naming `IMPL-8` by the full card ref `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md#IMPL-8` the reading prints.

#### Edge cases
- A `discharged` row whose `Convergence evidence` names a different card leaves this card in `dirty`.
- A discharge present only in an uncommitted report closes nothing: the replay refuses it under the lifecycle-corpus-identical-to-HEAD rule instead of admitting it.
- The control arm (the same cycle before the discharge, `fbe65937`) prints exactly what it printed at the guide base.
- A closure naming a card outside the target cards is refused at the phase-contract boundary.

#### Test scenarios
- **Unit:** the phase contract, given a verification whose only non-verified card is `partial` plus a closure for that card, reaches `verify clean` with the card's cumulative outcome still `partial`; without the closure it stays `verify dirty`; a closure for a non-target card raises `EvidenceViolation`.
- **Integration:** `round_close.py resume` over a fixture cycle whose sole partial card's only Source has a committed `discharged` row naming it prints `phase` `verify clean` and an empty `dirty`; the same fixture checked out at the commit before the decision prints the card in `dirty`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-11

### IMPL-2: Scoped admission and resume's replay admit a `not checked` card that is cumulatively verified over an unchanged scope

**Source:** `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — Lifecycle closure: discharged cards and scoped admission
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`ScopedOutcomeAdmission.__post_init__` (`references/review-cycle-phase-contract.py` near 3460) refuses a mapped card whose current verification row is not `VERIFIED` (`scoped finding blocked by {card}: {outcome}`). `begin_scoped_outcome` (near 6424) hands it `_current_verification_rows` (set near 6383), the current report's rows, where an abstaining verifier records `not checked` because no declared scope file changed. `tools/round_close.py`'s scoped route (near 3751) and resume's replay of a committed scoped outcome reach the same check. After 16.6.0's repair round, five findings whose cards the 0311 report verified and the 1528 report recorded `not checked` could be measured by no route (E-07, G-67). `tests.test_review_cycle_phase_contract`'s `test_new_scoped_begin_cannot_use_historical_union_or_stale_report` pins today's refusal for a machine that holds no scope evidence. This card's triage line names a contract change across modules: the phase contract's scoped-admission rule and `round_close`'s replay of committed scoped outcomes move together through one shared predicate, and it extends IMPL-1's replay and test module in the same agent.

#### Reading at guide time

`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-04` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c17/readings/scoped_not_checked.py tools/round_close.py` — from the toolkit repository root; the measured tree's `tools/round_close.py` is imported and `begin_scoped_outcome` called once per arm on a fresh copy of the resumed machine; exact structural reading: `admitted` when it returns, `refused` when it raises, with the refusal's blocking card and status for display

Value at emission: At `3872290e`: `OP-04: refused (IMPL-23: not checked); OP-20: refused (IMPL-17: not checked); OP-23: refused (IMPL-18: not checked); v4-CR-03: refused (IMPL-21: not checked); v5-CR-03: refused (IMPL-31: not checked); control-OP-01: admitted; control-OP-17: refused (IMPL-8: partial)`; after this finding: `OP-04: admitted; OP-20: admitted; OP-23: admitted; v4-CR-03: admitted; v5-CR-03: admitted; control-OP-01: admitted; control-OP-17: refused (IMPL-8: partial)`

Guide-time re-reading by the coordinator at `b23eb3e0`, output `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/r1-out/op04.txt`: the emission value, unchanged.

#### What to do

1. Give `tools/round_close.py` one predicate. A card is admissible for a scoped outcome when its current verification row is `verified`. It is also admissible when that row is `not checked`, its cumulative chain outcome is `verified`, and none of its declared scope files (the card's `- Files:` and `- New files:` entries) changed between the commit the verification that last measured it `verified` read and the current verification's measured commit. This is the card re-measurement rule CLAUDE.md already names for closing reuse.
2. `resume_machine` evaluates the predicate during replay and hands the phase contract the admissible `not checked` cards as exact typed evidence; `begin_scoped_outcome` and `ScopedOutcomeAdmission` admit a mapped card that evidence names. The phase contract stays Git-free, and a machine given no such evidence keeps today's refusal.
3. Resume's replay of a committed scoped outcome admits through the same evidence: one predicate, two callers.
4. A card whose cumulative outcome is `partial`, `failed` or `blocked` refuses exactly as today, with today's `scoped finding blocked by <card>: <outcome>` text.
5. Add the tests below to `tests/test_resume_closures.py` (created by IMPL-1).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_close.py`, `references/review-cycle-phase-contract.py`, `tests/test_resume_closures.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new tests pass at the round's result commit, and the not-checked-but-cumulatively-verified case fails against the guide's base.
- [ ] `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_new_scoped_begin_cannot_use_historical_union_or_stale_report` passes unchanged: a machine holding no scope evidence still refuses a `not checked` card.
- [ ] A test shows that a `not checked` card, one of whose declared scope files changed after its verified measurement, is refused with a message naming the card.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: root 1 OP-04's reading, run from the toolkit repository root at the round's result commit, prints `OP-04: admitted; OP-20: admitted; OP-23: admitted; v4-CR-03: admitted; v5-CR-03: admitted; control-OP-01: admitted; control-OP-17: refused (IMPL-8: partial)`.

#### Edge cases
- `control-OP-01` (`IMPL-1`, `verified` in the current report) is admitted exactly as at the guide's base.
- `control-OP-17` (`IMPL-8`, `partial`) is refused, and the refusal text still ends in `IMPL-8: partial`, which the reading displays.
- A card `not checked` in the current report whose cumulative outcome is `partial` is refused.
- Replaying a committed scoped outcome whose admission named a `not checked` card resumes without a refusal.

#### Test scenarios
- **Unit:** the predicate over a two-verification fixture: a card `verified` in the first and `not checked` in the second with its scope unchanged is admissible; the same card after one of its declared scope files changed between the two measured commits is not; a card cumulatively `partial` is not.
- **Integration:** `resume_machine` over a fixture cycle, then `begin_scoped_outcome` on the `not checked` card's finding returns an admission; a fresh `resume` over the committed scoped outcome that admission produced replays it.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: `repair_dispatch_context` binds the act its own attempt context names

**Source:** `docs/audits/pragmatic-review-report-v10.md#CR-01`
**Severity/Priority:** medium
**Workstream:** B — Close, collect and launch seams
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`repair_dispatch_context` (`tools/round_evidence.py` near 2757) already re-derives the attempt context in full through `repair_preflight` under the context's own act and refuses `attempt context is stale or altered` on any difference, yet it also demands that the caller pass the act a second time (`resumption_inputs != {"global_gate_resumption": …}` near 2812, refusing `attempt context differs from dispatch`). Five routes never pass it: `wave_driver.py` `prepare` (six positional arguments), `prepare`'s `round_evidence.py declare` subprocess, `close` and `launch_verify` (both build `collect` through `collect_flags`, near 3154), and `tools/codex_wave.py`'s repair check. DIX's writer therefore cannot be dispatched. No commit records a failure that needed the restatement (v10 `CR-01`, `Recorded justification`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v10.md#CR-01` — From the toolkit repository root: From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/dix_resume_chain.py tools/wave_driver.py` (SHA-256 `6111900e9cae1fdae6fad36d1d087ecc5758ffa9f083b3f21c1c65a0ca5ab53d`). It runs the measured tree against a disposable `git clone --shared` of DIX at `63c1289c`, removed at exit. DIX is read with `GIT_OPTIONAL_LOCKS=0`, and no model is launched. The native parent session record is a one-row stub (`session_meta.cwd` = the clone), because DIX's real one binds DIX's own checkout. stdout is the reading: exit codes, JSON fields, counts and byte equality, an exact structural reading; stderr is display. The `dispatch`, `chain` and `control-no-act` lines belong to this row; `ledgers` and `control-second-ledger` belong to `CR-02`. Positive control: the same command in the scratch clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/scratch/root3-toolkit-all` (`cb518f6c` with `readings/root3/root3-standin.diff` applied, SHA-256 `b8d4fdd823d58cf8698a445fe26dcadb241c73453963e4981eeec78b0489db8b`) → `chain: resume=verify_dirty/next=2 preflight=admitted context=identical prepare=ok reservation=1 start-native=proceed capture=blocked collect=bounded-shutdown / dispatch: returned / ledgers: found=1 admit=required / control-no-act: prepare=refused reservation=0 / control-second-ledger: found=2 admit=refused`

Value at emission: At `cb518f6c`: `chain: resume=verify_dirty/next=2 preflight=admitted context=identical prepare=refused reservation=0 start-native=not-reached capture=not-reached collect=not-reached / dispatch: raised / ledgers: found=2 admit=refused / control-no-act: prepare=refused reservation=0 / control-second-ledger: found=3 admit=refused`. After this finding and `CR-02` (one writer): `chain: resume=verify_dirty/next=2 preflight=admitted context=identical prepare=ok reservation=1 start-native=proceed capture=blocked collect=bounded-shutdown / dispatch: returned / ledgers: found=1 admit=required / control-no-act: prepare=refused reservation=0 / control-second-ledger: found=2 admit=refused`

The reading's `dispatch` key calls `tools/round_evidence.py` `repair_dispatch_context` exactly as `tools.wave_driver.prepare` does. Recorded at `cb518f6c` (whose `tools/round_evidence.py`, `tools/inner_redispatch.py` and `tools/wave_driver.py` equal the guide base): `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/out/dix-baseline.txt`, the emission value; the reading script and the stand-ins are pinned in that directory's `SHA256SUMS`.

#### What to do

1. In `repair_dispatch_context`, read `global_gate_resumption = resumption_inputs.get("global_gate_resumption")` after its existing validation, delete the keyword and the equality clause, and pass the read value to the existing `repair_preflight` re-derivation.
2. Delete `declare`'s `global_gate_resumption` keyword and its forwarding (near 3434 to 3470).
3. Register `--global-gate-resumption` on `repair-preflight` only, and delete the three forwardings in `main` (near 5029, 5191, 5213, 5245).
4. Step 1 alone fixes all five routes; this card changes no other tool.
5. Follow the pattern in: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/cr01-standin.diff`, the measured stand-in (`round_evidence.py` +6/−17); it is a direction, not a patch to apply blindly.
6. Add the tests below to `tests/test_round_evidence.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `repair_dispatch_context`, called with six positional arguments as `wave_driver.prepare` calls it on a context that names its act, returns; the same test fails against the guide's base.
- [ ] Tests show that a context with its act removed still refuses, and that a context naming another act refuses inside the re-derivation.
- [ ] A test shows `round_evidence.py declare`, `collect` and `plan-admission` given `--global-gate-resumption` exit 2 at argparse, while `repair-preflight` still accepts the option.
- [ ] The test modules `git grep -lE 'repair_dispatch_context|attempt.context|global.gate.resumption|plan-admission|ledger_parent|cycle_ledgers|_mutable_standalone_record|"declare"' -- tests` returns pass at this wave's integration commit with no re-pinned expectation (v10 measured them green on the stand-in).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, measured together with IMPL-4 (one writer): `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `chain: resume=verify_dirty/next=2 preflight=admitted context=identical prepare=ok reservation=1 start-native=proceed capture=blocked collect=bounded-shutdown / dispatch: returned / ledgers: found=1 admit=required / control-no-act: prepare=refused reservation=0 / control-second-ledger: found=2 admit=refused` (its stdout lines joined by ` / `, as the source's value writes them).

#### Edge cases
- `control-no-act` still prints `prepare=refused reservation=0`: a context without its act stops at the global gate in its own re-derivation.
- A hand-typed `--global-gate-resumption` on `declare` is refused at argparse, not ignored.
- `repair-preflight --global-gate-resumption` produces the same attempt context bytes as at the guide's base.

#### Test scenarios
- **Unit:** `repair_dispatch_context` over a context whose `inputs.global_gate_resumption` names a committed act returns the preflight rows; over the same context with that input deleted it raises.
- **Integration:** `round_evidence.py declare --global-gate-resumption X …` exits 2 with argparse's `unrecognized arguments` text.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: One terminal-copy marker serves both ledger readers

**Source:** `docs/audits/pragmatic-review-report-v10.md#CR-02`
**Severity/Priority:** medium
**Workstream:** B — Close, collect and launch seams
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`tools/inner_redispatch.py` has two readers of "this file is a terminal copy": `_mutable_standalone_record` (near 965) accepts a `# Terminal` title or a `**Live register:**` line, while `ledger_parent` (near 867) accepts only a backticked `**Live register:**`. DIX's immutable `docs/cycle-state/review-cycle-capability-20261020-1427-blocked-20261020-1938.md`, written under 16.4.0 as `# Terminal ledger — APFS stream allocation — BLOCKED` with `**Cycle plan:**` and no `**Live register:**`, is therefore counted as a second live ledger, and DIX's reservation refuses `INNER_REDISPATCH: cycle has another execution ledger` (v10 `CR-02`). `f62424e9` (16.4.0 `IMPL-17`) records the intent that a closing copy is never a ledger.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v10.md#CR-02` — From the toolkit repository root: The same command and script as `CR-01`'s row (SHA-256 `6111900e9cae1fdae6fad36d1d087ecc5758ffa9f083b3f21c1c65a0ca5ab53d`), an exact structural reading. The `ledgers` and `control-second-ledger` lines belong to this row. Positive control: the same command in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/scratch/root3-toolkit-all` (`cb518f6c` + `readings/root3/root3-standin.diff`) → `chain: resume=verify_dirty/next=2 preflight=admitted context=identical prepare=ok reservation=1 start-native=proceed capture=blocked collect=bounded-shutdown / dispatch: returned / ledgers: found=1 admit=required / control-no-act: prepare=refused reservation=0 / control-second-ledger: found=2 admit=refused`

Value at emission: At `cb518f6c`: `chain: resume=verify_dirty/next=2 preflight=admitted context=identical prepare=refused reservation=0 start-native=not-reached capture=not-reached collect=not-reached / dispatch: raised / ledgers: found=2 admit=refused / control-no-act: prepare=refused reservation=0 / control-second-ledger: found=3 admit=refused`. After this finding and `CR-01` (one writer): `chain: resume=verify_dirty/next=2 preflight=admitted context=identical prepare=ok reservation=1 start-native=proceed capture=blocked collect=bounded-shutdown / dispatch: returned / ledgers: found=1 admit=required / control-no-act: prepare=refused reservation=0 / control-second-ledger: found=2 admit=refused`

The reading's `ledgers` and `control-second-ledger` keys measure `tools/inner_redispatch.py` `cycle_ledgers` and `admit`. Recorded at `cb518f6c`: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/out/dix-baseline.txt`, the emission value.

#### What to do

1. Define `TERMINAL_MARKER = re.compile(r"^(?:# Terminal\b|\*\*Live register:\*\*)", re.M | re.I)` once beside `LEDGER_TREES` in `tools/inner_redispatch.py`.
2. Use it in `ledger_parent` in place of the backticked `Live register` search, and in `_mutable_standalone_record` in place of its inline copy; both readers keep their header-only and whole-text scopes.
3. Leave `review-cycle/SKILL.md`'s writer rule unchanged: new terminals keep writing `**Live register:**`.
4. Follow the pattern in: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/cr02-standin.diff` (`inner_redispatch.py` +4/−10).
5. Add the tests below to `tests/test_inner_redispatch.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `cycle_ledgers` finds one ledger for a cycle plan that also has a committed `# Terminal ledger — …` file carrying `**Cycle plan:**` and no `**Live register:**`; the same test fails against the guide's base.
- [ ] A test shows a genuinely second live ledger (an `# Iteration ledger — …` file naming the same plan) still refuses.
- [ ] `tests.test_inner_redispatch.InnerRedispatchTests.test_ledger_parent_uses_only_one_reader_visible_header_plan` passes with every case at its existing expected value.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, measured together with IMPL-3 (one writer): `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `chain: resume=verify_dirty/next=2 preflight=admitted context=identical prepare=ok reservation=1 start-native=proceed capture=blocked collect=bounded-shutdown / dispatch: returned / ledgers: found=1 admit=required / control-no-act: prepare=refused reservation=0 / control-second-ledger: found=2 admit=refused` (its stdout lines joined by ` / `, as the source's value writes them).

#### Edge cases
- `control-second-ledger` prints `found=2 admit=refused`: a second live ledger committed in a clone still refuses.
- A file whose `# Terminal` title appears only after its header block is not taken for a terminal copy by `ledger_parent`'s header-only scope.

#### Test scenarios
- **Unit:** `ledger_parent` over a header `# Terminal ledger — x — BLOCKED` with `**Cycle plan:**` returns `None`, and over `# Iteration ledger — x` with the same plan returns the plan.
- **Integration:** `inner_redispatch.admit(reserve=False)` over a fixture repository holding one live ledger and one old-header terminal copy admits; with a second live ledger it refuses `cycle has another execution ledger`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: Sibling runs whose bases differ only by the round's own record close together

**Source:** `docs/audits/pragmatic-review-report-v10.md#CR-03`
**Severity/Priority:** medium
**Workstream:** B — Close, collect and launch seams
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

16.6.0's committed reservation (`pragmatic-review-report-v5.md#CR-04`, `58ae2997`) gives each `prepare --cards` its own reservation commit, so two sibling runs of one mixed wave never share a base, and the later reservation lies inside the earlier run's `base..head`, where no capture owns it. `_validate_sibling_runs` (`tools/wave_driver.py` near 4623) still requires equal bases (`c50f4d00`, written while reservations were staged); `close` (near 3233) takes one `base` for its gate and changed inventory; `close_round` (near 5115) captures every writer against the primary run's base; `worker_terminal_record.validate_writer_provenance` (near 703) starts the union at the oldest receipt base; and `_outcome_wave_captures` (near 6922) carries the inline `startswith(round_evidence.INTEGRATION_BOUNDARY)` that `b4614dee` added for `launch-outcome` only. asystent-2's I0b-1 mixed wave is stopped by three refusals (v10 `CR-03`). The blanket form (exempt every unproduced lifecycle path in `collect` and the gate) reddened four recorded integration-writer tests and is rejected on measurement.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v10.md#CR-03` — From the toolkit repository root: From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/asystent_mixed_wave.py tools/wave_driver.py` (SHA-256 `2f4c34c3812fe3fb700d2e8783dc05132803f421d6ea9bff4355b97895b45331`). It replays with the measured tree on disposable `git clone --shared` copies of asystent-2, removed at exit. Inputs are copied run directories (paths redirected into the disposable directory, keeping only the consumer's retained `capture-agent-*.json` from its earlier closes), A's worktree at `d16749d`, B's retained capture, and C's worktree at `77a12fa` holding its three uncommitted files plus its Workflow transcript. asystent-2 and its evidence are only read, and no model is launched. stdout carries exit codes, JSON fields, step names and file existence, an exact structural reading; stderr is display. The `mixed-close` validation, `collect` and `gate` keys and the three controls belong to this row; `collected=` (the writers whose captures `close` hands to `collect`, read from each `--capture` file's `agent` field) belongs to `CR-04`. `subset-close` stays refused at `collect` after both findings, because its sibling is not declared. Positive control: the same command in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/scratch/root3-toolkit-all` (`cb518f6c` with `readings/root3/root3-standin.diff` applied, SHA-256 `b8d4fdd823d58cf8698a445fe26dcadb241c73453963e4981eeec78b0489db8b`) → `mixed-close: validation=admitted collected=[agent-3,agent-2,integration] collect=ok gate=ok status=partial / subset-close: validation=admitted collected=[agent-2,integration] collect=failed gate=not-reached status=failed / control-undeclared-sibling: collect=refused gate=not-reached / control-stray: collect=refused gate=not-reached / control-sibling-source: validation=refused exit=2`

Value at emission: At `cb518f6c`: `mixed-close: validation=refused exit=2 / subset-close: validation=admitted collected=[agent-1,agent-2,integration] collect=failed gate=not-reached status=failed / control-undeclared-sibling: collect=refused gate=not-reached / control-stray: collect=refused gate=not-reached / control-sibling-source: validation=refused exit=2`. After this finding and `CR-04` (one writer): `mixed-close: validation=admitted collected=[agent-3,agent-2,integration] collect=ok gate=ok status=partial / subset-close: validation=admitted collected=[agent-2,integration] collect=failed gate=not-reached status=failed / control-undeclared-sibling: collect=refused gate=not-reached / control-stray: collect=refused gate=not-reached / control-sibling-source: validation=refused exit=2`

Recorded at `cb518f6c` (whose `tools/wave_driver.py`, `tools/worker_terminal_record.py` and `tools/round_evidence.py` equal the guide base): `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/out/asys-baseline.txt`, the emission value.

#### What to do

1. Move `INTEGRATION_BOUNDARY` from `tools/round_evidence.py` (near 1562) into `tools/worker_terminal_record.py`; `round_evidence` imports it, so `round_evidence.INTEGRATION_BOUNDARY` still resolves. Beside it add `lifecycle_record(path)` and `lifecycle_apart(root, older, newer)`, true when `newer` descends from `older` and every path changed between them is a lifecycle record.
2. `_outcome_wave_captures` uses `lifecycle_record` in place of its inline `startswith`.
3. `_validate_sibling_runs` takes the repository root and accepts sibling bases that are lifecycle-apart in either order in place of equal ones; guide and wave must still be equal.
4. `close`: the gate base is the oldest run base and the changed inventory starts at the newest.
5. `validate_writer_provenance`: the union starts at the newest writer-receipt base (receipts that carry cards) when it is lifecycle-apart from the oldest, and as today otherwise.
6. `close_round`: each writer and delegated capture step uses its own run's declared base.
7. A single-run wave is unchanged on every path.
8. Follow the pattern in: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/cr03-standin.diff` (+71/−19 across three files).
9. Tests: `lifecycle_apart` in `tests/test_worker_terminal_record.py`; the union base in `tests/test_round_evidence.py`; in `tests/test_wave_driver.py`, give `add_sibling_run` (near 9902) a real second reservation commit as the sibling's base in place of the main run's base written by hand, which is the shape two real `prepare --cards` runs can no longer produce and the reason this defect shipped green.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tools/worker_terminal_record.py`, `tools/round_evidence.py`, `tests/test_wave_driver.py`, `tests/test_worker_terminal_record.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A sibling-run close test whose second run's base is its own committed reservation, lifecycle-apart from the first run's base, admits the close; it fails against the guide's base.
- [ ] Tests show that a sibling base differing by a source byte still refuses `WAVE_DRIVER_SIBLING_RUN`, that an unowned non-lifecycle commit between the bases still refuses at `collect`, and that a codex run collected without declaring its sibling still refuses on the reservation row.
- [ ] The four integration-writer tests the blanket form reddened pass unchanged: `tests.test_round_evidence.RoundEvidenceTests.test_real_round_two_requires_its_integration_writer`, `…test_omitting_the_integration_capture_refuses_the_admitted_union`, `…test_integration_only_collection_and_inter_wave_union_need_every_collection` and `tests.test_runtime_execution_contract.IntegrationCaptureFreshnessContractTests.test_two_late_commits_refuse_then_fresh_capture_admits`.
- [ ] The test modules the union of IMPL-3's `git grep -lE` set and `git grep -lE '_validate_sibling_runs|INTEGRATION_BOUNDARY|validate_writer_provenance|collect_receipts|close_round|close-round|_outcome_wave_captures|launch_outcome|worker_terminal_record|with-run|sibling_runs' -- tests` returns pass at this wave's integration commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, measured together with IMPL-6 (one writer): `CR-03`'s reading, run from the toolkit repository root at the round's result commit, prints `mixed-close: validation=admitted collected=[agent-3,agent-2,integration] collect=ok gate=ok status=partial / subset-close: validation=admitted collected=[agent-2,integration] collect=failed gate=not-reached status=failed / control-undeclared-sibling: collect=refused gate=not-reached / control-stray: collect=refused gate=not-reached / control-sibling-source: validation=refused exit=2` (its stdout lines joined by ` / `, as the source's value writes them).

#### Edge cases
- `control-sibling-source` still prints `validation=refused exit=2`.
- `control-stray` and `control-undeclared-sibling` still print `collect=refused`.
- A single-run close captures, collects and gates against exactly the base it uses at the guide's base.
- The integration writer still captures its own record bytes: a missing integration capture still refuses the admitted union.

#### Test scenarios
- **Unit:** `lifecycle_apart(root, a, b)` is true when `b` adds only `docs/cycle-state/x.md` on top of `a`, false when `b` also changes `src/x.py`, and false when `b` does not descend from `a`.
- **Integration:** two runs of one wave, each prepared with `--cards` and each committing its reservation, closed by `close-round … --with-run` reach `collect=ok`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-7, IMPL-11

### IMPL-6: `close` hands `collect` only the captures of an explicit card subset's writers

**Source:** `docs/audits/pragmatic-review-report-v10.md#CR-04`
**Severity/Priority:** medium
**Workstream:** B — Close, collect and launch seams
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`close`'s `collect_and_write` (`tools/wave_driver.py` near 3376) hands `collect` every writer capture `close-round` took (`for capture in (*inputs.captures, integration_capture)`), whatever card subset `collect` is asked to admit. `collect` admits only the subset's writers and refuses an extra capture (`captures do not cover the card subset exactly once`); without `--cards`, a refused agent's never-integrated paths enter the union. Once one agent's cards are refused at admission, no close of the admitted cards exists (v10 `CR-04`). Two earlier forms that filtered `close-round`'s capture steps reddened `CloseRoundTests.test_the_final_readings_follow_the_round_s_declared_card_subset`, and a third that read every capture file errored 22 `tests.test_wave_driver` tests that hand `close` placeholder capture paths.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v10.md#CR-04` — From the toolkit repository root: The same command and script as `CR-03`'s row (SHA-256 `2f4c34c3812fe3fb700d2e8783dc05132803f421d6ea9bff4355b97895b45331`), an exact structural reading. The `collected=[…]` keys of `mixed-close` and `subset-close` belong to this row. Positive control: the same command in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/scratch/root3-toolkit-all` (`cb518f6c` + `readings/root3/root3-standin.diff`) → `mixed-close: validation=admitted collected=[agent-3,agent-2,integration] collect=ok gate=ok status=partial / subset-close: validation=admitted collected=[agent-2,integration] collect=failed gate=not-reached status=failed / control-undeclared-sibling: collect=refused gate=not-reached / control-stray: collect=refused gate=not-reached / control-sibling-source: validation=refused exit=2`

Value at emission: At `cb518f6c`: `mixed-close: validation=refused exit=2 / subset-close: validation=admitted collected=[agent-1,agent-2,integration] collect=failed gate=not-reached status=failed / control-undeclared-sibling: collect=refused gate=not-reached / control-stray: collect=refused gate=not-reached / control-sibling-source: validation=refused exit=2`. After this finding and `CR-03` (one writer): `mixed-close: validation=admitted collected=[agent-3,agent-2,integration] collect=ok gate=ok status=partial / subset-close: validation=admitted collected=[agent-2,integration] collect=failed gate=not-reached status=failed / control-undeclared-sibling: collect=refused gate=not-reached / control-stray: collect=refused gate=not-reached / control-sibling-source: validation=refused exit=2`

The reading's `collected=[…]` keys measure `tools/wave_driver.py` `close`'s `collect_and_write` through `close-round`. Recorded at `cb518f6c`: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/out/asys-baseline.txt`, the emission value.

#### What to do

1. In `close`'s `collect_and_write`, when the operator passes `--cards`, pass `--capture` only for writer captures whose `agent` is among `read_wave_agents(guide_text, wave, cards)`, the wave reader `collect`'s subset follows.
2. Always pass an unreadable capture through (`collect` judges it) and always pass the integration capture.
3. Without `--cards`, pass every capture exactly as today.
4. Follow the pattern in: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root3/cr04-standin.diff` (`wave_driver.py` +15/−2).
5. Add the tests below to `tests/test_wave_driver.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `close` with `--cards` naming one agent's cards hands `collect` that agent's capture and the integration capture and not the other agent's; it fails against the guide's base.
- [ ] `tests.test_wave_driver.CloseRoundTests.test_the_final_readings_follow_the_round_s_declared_card_subset` passes unchanged, and every `tests.test_wave_driver` test whose `close` receives placeholder capture paths passes unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect, measured together with IMPL-5 (one writer): `CR-04`'s reading, run from the toolkit repository root at the round's result commit, prints `mixed-close: validation=admitted collected=[agent-3,agent-2,integration] collect=ok gate=ok status=partial / subset-close: validation=admitted collected=[agent-2,integration] collect=failed gate=not-reached status=failed / control-undeclared-sibling: collect=refused gate=not-reached / control-stray: collect=refused gate=not-reached / control-sibling-source: validation=refused exit=2` (its stdout lines joined by ` / `, as the source's value writes them).

#### Edge cases
- `subset-close` still prints `collect=failed`: its sibling is not declared, so the reservation row still has no capture.
- A writer outside the subset is still committed, captured and integrated by `close-round`; only its capture stays out of `collect`.
- If an outside writer's bytes were integrated, `collect`'s union check still refuses them.

#### Test scenarios
- **Unit:** `collect_and_write`'s argv for a two-agent wave closed with `--cards` naming agent 2's cards carries agent 2's capture and the integration capture, and an unreadable capture path passes through.
- **Integration:** `close-round 1 run-1 --cards <agent 2's cards>` over a fixture whose agent 1 was refused at admission reaches `collect` with no `captures do not cover the card subset exactly once` refusal.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-11

### IMPL-7: `launch-outcome` assembles the closing outcome of a multi-wave, multi-run round

**Source:** `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — Close, collect and launch seams
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`launch_outcome` (`tools/wave_driver.py` near 7009) collects every wave of the verified cards. A wave the supplied captures do not cover is collected `--integration-only` with no `--capture`, and only the last wave gets the outcome's own capture, so a non-last wave's `round_evidence.py collect` exits 2 at argparse (`the following arguments are required: --capture`). With one capture per writer, `_outcome_wave_captures` (near 6922) walks the first-parent `base..head` for a commit whose changed-path map equals the captures' produced entries exactly, and 16.6.0's writer commits reached the branch as cherry-picks across several close runs, so it refuses `wave 4 has no producing head matching its captures` (E-06). The evidence-root deletion destroyed the 16.6.0 close-round captures the published reading reads, so that reading can no longer reach its target value under any implementation (G-68, E-08 of root 2).

#### Reading at guide time

`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-03` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c17/readings/launch_outcome_multiwave.py tools/wave_driver.py` — from the toolkit repository root, with fresh Claude model evidence (A-02); exact structural reading: launch-outcome's JSON `status`, `failed_step` and per-step statuses, or its exit status when it refuses before any step, with the failing step's last stderr line for display

Value at emission: At `3872290e`: `no-capture: status=failed failed_step=collect ok_steps=2 (round_evidence.py collect: error: the following arguments are required: --capture); agent-captures: exit=2 wave driver: WAVE_DRIVER_OUTCOME: wave 4 has no producing head matching its captures`; after this finding: both arms print `status=ok failed_step=None`

Guide-time re-reading by the coordinator at `b23eb3e0` (whose `tools/wave_driver.py` equals the guide base), output `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/r1-out/op03.txt`: `no-capture: status=failed failed_step=collect ok_steps=2 (round_evidence.py collect: error: the following arguments are required: --capture); agent-captures: exit=2 wave driver: WAVE_DRIVER_OUTCOME: --capture /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noinde` (the reading truncates the refusal at 140 characters): the `agent-captures` arm now refuses on a deleted capture file, which is G-68's reason.

#### What to do

1. When no `--capture` is passed for a wave, derive that wave's writer captures from its own close-round records: the run directories under the records root (a `--records-root` option defaulting to `wave_driver.py`'s own default records root) whose `launch-input.json` declares this guide and wave, their `close-round/capture-*.json`, and their per-run `close-round-<wave>-run-<n>.json` records; when a wave was closed by more than one run, take the run whose integrated commits lie in `--head`'s first-parent history.
2. Match a wave's producing head by the integrated commits' content rather than SHA equality: a candidate is the wave's producing head when its tree holds every captured produced entry's blob and every other path it changed since the wave's base is a lifecycle record (IMPL-5's `lifecycle_record`) or another of the round's integrated captures, so a writer commit cherry-picked under a new SHA after other waves' integration is still found.
3. A wave with no supplied captures and no close-round records refuses before any step with a `WAVE_DRIVER_OUTCOME` message naming the wave, never at `collect`'s argparse.
4. Keep every other refusal of the selection byte-identical: duplicate captures, overlapping produced entries, captures with different or non-full expected bases, and a base outside the head's history.
5. Do not recreate or edit any 16.6.0 record (G-68).
6. Add the tests below to `tests/test_launch_outcome_routes.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_launch_outcome_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A self-contained fixture regression of both arms (G-68) in `tests/test_launch_outcome_routes.py`: a two-wave round whose wave 1 was closed by two close runs and whose writer commits were integrated as cherry-picks under new SHAs; `launch_outcome` with no `--capture` derives each wave's captures from its close-round records and returns `status` `ok` with `failed_step` `None`; with one capture per writer it matches each wave's producing head by content and returns the same. Both arms fail against the guide's base.
- [ ] The existing launch-outcome tests pass unchanged, among them `tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_writer_head_survives_a_reservation_committed_after_its_base`, `…test_unproduced_source_change_still_refuses_the_capture` and `…test_capture_selection_keeps_existing_refusal_messages`, and `tests.test_wave_driver.LaunchOutcomeTests`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect (G-68): root 1 OP-03's own reading is run from the toolkit repository root at the round's result commit, with fresh Claude model evidence (A-02), and its output is recorded verbatim in the implementation report beside the fixture regression's reading; its after-value `status=ok failed_step=None` for both arms is not reachable because its 16.6.0 inputs were destroyed, and the closing outcome closes that effect by the decision row G-68 approved, citing this card's fixture reading at the delivery commit.

#### Edge cases
- A candidate commit that changes `src/x.py`, which no capture produced and no integrated capture owns, is still refused `no producing head matching its captures`.
- A wave with no captures and no close-round records refuses before any step, naming the wave, and never exits 2 at `collect`'s argparse.
- A single-wave round with exact writer captures selects the same producing head it selects at the guide's base.

#### Test scenarios
- **Unit:** `_outcome_wave_captures` over a fixture whose writer commit was cherry-picked after a later wave's integration commit returns the cherry-picked commit; the same fixture with an extra unowned `src/x.py` change in that commit raises.
- **Integration:** `launch_outcome` over the two-wave, two-run fixture returns `status` `ok` with and without captures.

#### Dependencies
- Blocked by: IMPL-5
- Blocks: IMPL-11

### IMPL-8: `tools/evidence_retention.py list` shows each evidence run's size and status and writes nothing

**Source:** `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-01`
**Severity/Priority:** medium
**Workstream:** C — Evidence retention
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

No toolkit file names the evidence root (E-02 of root 2): `wave_driver.py`'s records root defaults to `~/.local/share/plumbrule/waves`, none of its subcommands lists, sizes or prunes a run, and `codex_wave.py close --prune` (`prune_writers`) works from a repository's side. On 2026-10-23 the only cleanup available was deleting all 78 run directories (35.7 GB logical) at 98% disk use, which destroyed active evidence (E-03..E-08). A run directory holds plain files plus writer worktrees made with `git worktree add --detach` and `git clone --shared` checkouts (E-11); Git checkouts were 83.6% of the `waves` root's bytes (E-10).

#### Reading at guide time

`docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-01` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root2/evidence_retention_reading.py tools/evidence_retention.py list` — run from the toolkit repository root. The reading script (SHA-256 `31b47df04502db01f465ca4d0f8cc372d4137bffee670c36b494f69b639ddd2f`) builds its own fixture in a fresh temporary directory, never a real root: an evidence root of 13 runs, a source repository, a citing repository and a sentinel directory outside the root. It runs the measured tree's `list` against that root as a subprocess and removes the fixture afterwards. Exact structural reading: the JSON document's run names; each run's `bytes` against the reading's own walk of regular files, symlinks not followed; agreement between `status` and `reasons`; and a digest of every file and symlink below the fixture root plus the source repository's `git worktree list --porcelain`, taken before and after. Positive control: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root2/controls/evidence_retention_standin.py` copied to `tools/evidence_retention.py` in a disposable clone → `command=present exit=0 runs=13/13 sizes=13/13 statuses=13/13 read-only=True`

Value at emission: At `9a6175df`: `command=absent`; after this finding: `command=present exit=0 runs=13/13 sizes=13/13 statuses=13/13 read-only=True`

At the guide base `tools/evidence_retention.py` does not exist, so the reading's emission output (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root2/out/emission.txt`, `list: command=absent`) still holds.

#### What to do

1. Create `tools/evidence_retention.py`, a small stdlib CLI with a `list` subcommand: `python3 tools/evidence_retention.py list [--root DIR] [--repo REPO]...`; `--root` defaults to `~/.local/share/plumbrule/delivery-evidence` (root 2 A-06) and `--repo` is repeatable.
2. `list` prints one JSON document on stdout, `{"root": …, "runs": [...]}`, with one entry per direct child directory of the root; a loose file or a symlink at the root is not a run. Each entry carries `name`; `bytes`, the logical size of the regular files below the run, symlinks never followed; `status` (`keep` or `prunable`); `reasons`, empty exactly when `prunable`; and `prunable`, the checkouts `prune` may remove inside a kept run, each with at least `path` relative to the root, `kind` (`clone` or `worktree`) and `bytes`. `status`, `reasons` and `prunable` come from the classification IMPL-9 defines.
3. `list` writes nothing below the root: no file is created, and every Git read under it runs with `GIT_OPTIONAL_LOCKS=0`, because a listing that refreshes a checkout's index changes bytes below the root (E-13 of root 2).
4. Carry the module-level script-mode `sys.path` line if the module imports `tools.` or `references.` anywhere (CLAUDE.md's `tools/*.py` CLI convention).
5. Follow the pattern in: `tools/codex_wave.py` `prune_writers` and `tools/wave_driver.py` `_discard_refused_run` for reading worktree registrations through Git rather than the filesystem; keep no registry, index or state store.
6. Create `tests/test_evidence_retention.py`, building every fixture root in a fresh temporary directory, never a real root.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: none
- New files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- Dependencies: none

#### Definition of Done
- [ ] `tests/test_evidence_retention.py` passes at the round's result commit, including a test that runs `python3 tools/evidence_retention.py list` as a real subprocess from a directory outside the repository with the repository root filtered out of `PYTHONPATH`.
- [ ] A test shows that `list` leaves the digest of every file and symlink below a fixture root, and the source repository's `git worktree list --porcelain`, unchanged.
- [ ] `python3 -m coverage report --include='tools/*' --fail-under=83` passes on the integrated whole-tree run's combined data at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: root 2 OP-01's reading, run from the toolkit repository root at the round's result commit, prints `command=present exit=0 runs=13/13 sizes=13/13 statuses=13/13 read-only=True` on its `list:` line.

#### Edge cases
- A symlink at the root names no run, and a symlink inside a run adds nothing to the run's `bytes`, even when it points at a large file outside the root.
- A loose file at the root names no run.
- A run whose `status` is `prunable` has an empty `reasons` list, and a run with any reason is `keep`.

#### Test scenarios
- **Unit:** the byte walk over a run holding a 10-byte file and a symlink to a 1,000-byte file outside the root returns 10.
- **Integration:** `list --root <fixture>` over three runs, one loose file and one symlink at the root prints exactly three entries whose names equal the three directories.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-9

### IMPL-9: One classification keeps every run a cycle still needs and frees regenerable checkouts in closed, idle runs

**Source:** `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02`
**Severity/Priority:** high
**Workstream:** C — Evidence retention
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The wholesale delete removed a live cycle's `STATE.md`-tracked run while its writers held files open in it (E-05, E-06 of root 2), reading scripts and protected evidence committed reports cite (E-07, E-08), a frozen repro clone and a consumer's coordination file (E-04). Cited runs held 96.2% of the deleted bytes and Git checkouts most of a run's bytes, so a rule that keeps everything below a citation frees almost nothing (C-01). The approved criteria are `docs/audits/operator-decisions-20261023-1935-evidence-retention-rules.md#G-69` (a clean, reachable, unlocked checkout in a closed, idle run is pruned unless a citation names it), `#G-70` (a run is closed only when every top-level `STATE.md`/`RESUME*.md` carries the exact line `Evidence status: closed`; no age threshold) and `#G-71` (citations come from each `--repo` repository's HEAD tree and working tree, ignored files excluded, plus the top-level files of every run that is not closed; a citation of the root names no run).

#### Reading at guide time

`docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root2/evidence_retention_reading.py tools/evidence_retention.py retain` — run from the toolkit repository root, with the same script and fixture as OP-01. There is one run per arm: active `STATE.md`; active `RESUME-1.0.md` that names the frozen clone; no state file; closed and uncited; cited by a committed file; cited by an untracked file; a live process with its working directory and an open file inside; a dirty clone; a clone holding a local-only commit; a locked worktree; a closed run whose clone an active run names; a closed run cited whole, holding a clean clone, a clean clone cited by path and a clean worktree; and a closed, uncited run holding a clean clone, a clean worktree and a symlink out of the root. Exact structural reading: each run's JSON `status`, its sorted `reasons`, and the `path` (relative to the run) and `kind` of its `prunable` entries. Positive control: the same stand-in → `state-active=keep[active-state]; resume-active=keep[active-state]; no-state=keep[not-closed]; closed-plain=prunable; cited-committed=keep[cited]; cited-untracked=keep[cited]; open-handle=keep[open-handle]; dirty-clone=keep[unregenerable-checkout]; unreachable-clone=keep[unregenerable-checkout]; locked-worktree=keep[unregenerable-checkout]; frozen=keep[cited]; closed-cited-clones=keep[cited]+prune{clones/verify-target-1:clone,worktrees/A:worktree}; regenerable=prunable`

Value at emission: At `9a6175df`: `command=absent`; after this finding: `state-active=keep[active-state]; resume-active=keep[active-state]; no-state=keep[not-closed]; closed-plain=prunable; cited-committed=keep[cited]; cited-untracked=keep[cited]; open-handle=keep[open-handle]; dirty-clone=keep[unregenerable-checkout]; unreachable-clone=keep[unregenerable-checkout]; locked-worktree=keep[unregenerable-checkout]; frozen=keep[cited]; closed-cited-clones=keep[cited]+prune{clones/verify-target-1:clone,worktrees/A:worktree}; regenerable=prunable`

At the guide base `tools/evidence_retention.py` does not exist (`retain: command=absent` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root2/out/emission.txt`).

#### What to do

1. In `tools/evidence_retention.py`, write one classification function that `list` and `prune` both call. It lists every reason that holds for a run, "keep unless proven prunable", with exactly these five words:
   - `active-state`: a top-level `STATE.md` or `RESUME*.md` of the run lacks a line reading exactly `Evidence status: closed` (G-70).
   - `not-closed`: the run has no top-level `STATE.md` or `RESUME*.md`.
   - `open-handle`: a live process has a file, or its working directory, below the run, read from the host's process table (`lsof` on macOS); when that table cannot be read, every run carries this reason (root 2 A-04).
   - `cited`: an absolute or `~/`-relative path naming the run or a path inside it occurs in a citation source of G-71.
   - `unregenerable-checkout`: a Git checkout below the run (a directory holding `.git`) has a tracked change or an untracked, non-ignored file; is a locked or unregistered worktree; has no resolvable source repository (the worktree's owning repository, or the local repository a clone was made from); or holds a commit no ref of that source contains (its HEAD and, for a clone, its local refs outside `refs/remotes/`). A patch-equivalent commit is not regenerable (root 2 A-05).
2. A run with no reason is `prunable`. A run whose only reasons are `cited` or `unregenerable-checkout` (closed and idle) lists under `prunable` every regenerable checkout no citation names, where a citation names a checkout when it names the checkout's own path or a path inside it (G-69). An `active-state`, `not-closed` or `open-handle` run lists none.
3. Make the process-table reader injectable so tests do not depend on the host's `lsof`, and keep one real-process test.
4. Add the tests below to `tests/test_evidence_retention.py` (created by IMPL-8).

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tests/test_evidence_retention.py` holds one test per reason word and one for the closed run that is cited whole yet gives back its clean, uncited checkouts; each passes at the round's result commit.
- [ ] A test shows that a run whose `STATE.md` carries `Evidence status: closed` but whose `RESUME-1.0.md` does not is `active-state`.
- [ ] A test shows that with an unreadable process table every run carries `open-handle`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: root 2 OP-02's reading, run from the toolkit repository root at the round's result commit, prints on its `retain:` line `state-active=keep[active-state]; resume-active=keep[active-state]; no-state=keep[not-closed]; closed-plain=prunable; cited-committed=keep[cited]; cited-untracked=keep[cited]; open-handle=keep[open-handle]; dirty-clone=keep[unregenerable-checkout]; unreachable-clone=keep[unregenerable-checkout]; locked-worktree=keep[unregenerable-checkout]; frozen=keep[cited]; closed-cited-clones=keep[cited]+prune{clones/verify-target-1:clone,worktrees/A:worktree}; regenerable=prunable`.

#### Edge cases
- A citation of the evidence root itself (`~/.local/share/plumbrule/delivery-evidence` with no run name after it) makes no run `cited`.
- An ignored file inside a citing repository's working tree cites nothing.
- A clone whose only extra commit is a cherry-pick of a commit on its source's branch is `unregenerable-checkout`.
- A cited closed run whose clone is cited by its own path keeps that clone out of `prunable`.

#### Test scenarios
- **Unit:** the closed-marker reader returns closed for a run whose every top-level state file carries the exact line, and not closed when one file carries ` Evidence status: closed` with a leading space.
- **Integration:** `list` over a fixture holding a closed run cited whole, with a clean clone, a clean clone cited by path and a clean worktree, prints `keep` with reason `cited` and `prunable` naming exactly the uncited clone and the worktree.

#### Dependencies
- Blocked by: IMPL-8
- Blocks: IMPL-10

### IMPL-10: `prune --apply` removes only what the classification frees, through Git for worktrees, and records it

**Source:** `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-03`
**Severity/Priority:** high
**Workstream:** C — Evidence retention
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

No toolkit route removes evidence selectively, removes a worktree through its repository, or records what it removed (E-02 of root 2). The wholesale delete's only record lies in another repository's artifacts directory (E-03), and removing worktree directories left 86 registrations of this repository `prunable` (E-09). The toolkit already removes its own refused worktrees through `git worktree remove`, never `rm` (E-11).

#### Reading at guide time

`docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-03` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root2/evidence_retention_reading.py tools/evidence_retention.py apply` — run from the toolkit repository root, with the same script and fixture as OP-01. The reading runs `prune` without `--apply`, then with it. Exact structural reading: file digests of the root before and after the dry run; whether the four expected units (`closed-plain`, `regenerable`, `closed-cited-clones/clones/verify-target-1` and `closed-cited-clones/worktrees/A`) are absent; file digests of everything else below the root and of the outside sentinel; the parsed `git worktree list --porcelain` (no registration under the root that is `prunable` or missing, and the locked one still present); and the single new `removal-*.json`, whose `removed` entries must equal the six expected path and kind pairs, with pre-apply `bytes` and, for checkouts, pre-apply `head` and `source`. Positive control: the same stand-in → `dry-run=unchanged; apply: exit=0 removed=4/4 kept-unchanged=True locked-kept=True registrations-left=0 record=ok`

Value at emission: At `9a6175df`: `command=absent`; after this finding: `dry-run=unchanged; apply: exit=0 removed=4/4 kept-unchanged=True locked-kept=True registrations-left=0 record=ok`

At the guide base `tools/evidence_retention.py` does not exist (`apply: command=absent` in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root2/out/emission.txt`).

#### What to do

1. Add `prune [--root DIR] [--repo REPO]... [--apply]` to `tools/evidence_retention.py`, classifying the root exactly as `list` does (IMPL-9's function).
2. Without `--apply` it exits 0 and changes nothing.
3. With `--apply` it removes every `prunable` run and every checkout listed under a kept run's `prunable`; it removes each worktree, including one inside a removed run, through its owning repository (`git worktree remove`), so no registration is left behind; and it leaves every other file and symlink below the root, and every path outside it, unchanged, never following a symlink.
4. It writes one new top-level file `removal-<UTC stamp>.json` in the root holding `{"removed": [...]}`: one entry per removed run and per removed checkout, including the checkouts inside a removed run, with `path` relative to the root, `kind` (`run`, `clone` or `worktree`), `bytes` before removal, and for a checkout its `head` commit and `source` repository.
5. Add the tests below to `tests/test_evidence_retention.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `prune` without `--apply` exits 0 and leaves the digest of every file and symlink below the fixture root unchanged.
- [ ] A test shows `prune --apply` removes a clean worktree inside a removed run through its owning repository, so the source repository's `git worktree list --porcelain` names no registration under the root that is `prunable` or missing, while a locked worktree stays registered.
- [ ] A test shows the removal record's `removed` entries carry `path`, `kind` and pre-apply `bytes`, plus pre-apply `head` and `source` for each checkout.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: root 2 OP-03's reading, run from the toolkit repository root at the round's result commit, prints on its `apply:` line `dry-run=unchanged; apply: exit=0 removed=4/4 kept-unchanged=True locked-kept=True registrations-left=0 record=ok`.

#### Edge cases
- A symlink inside a removed run that points outside the root is removed as a link and its target is left unchanged.
- An outside sentinel directory keeps every digest after `--apply`.
- A second `prune --apply` over the same root removes nothing more and leaves every kept file and symlink byte-identical.

#### Test scenarios
- **Unit:** the removal-record writer over two removed units writes one `removal-*.json` at the root's top level holding both entries.
- **Integration:** `prune --apply` over the 13-run shape removes `closed-plain`, `regenerable`, `closed-cited-clones/clones/verify-target-1` and `closed-cited-clones/worktrees/A`, and leaves the other eleven runs byte-identical.

#### Dependencies
- Blocked by: IMPL-9
- Blocks: IMPL-12

### IMPL-11: A release-gate test drives one fixture repository through the whole delivery flow

**Source:** `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-01`
**Severity/Priority:** high
**Workstream:** D — End-to-end delivery-flow gate
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

The toolkit tests components (113 modules, 5,674 tests at the 16.6.0 release gate), but no module drives one repository through `prepare`, `close-round`, `report-kit`, `launch-verify` and `launch-outcome` (E-04 of root 1), and every 16.6.0 round failed at a seam on a path no earlier round had taken (E-03). The published gate block starts `tools/concurrent_test_run.py`, whose default depth is `full`, and `tools/gate_depth.py` `members_for_depth` puts an undeclared `tests/test_*.py` module in `full` (E-10), so the new module is in the release gate without a declaration. The runner runs each module in its own process under a 1,800-second per-module bound. The root's reading trusts the module's step log: a stand-in that only writes log lines reads `pass/ok` (verified at emission, E-09), so this card's Definition of Done makes the test falsifiable from outside.

#### Reading at guide time

`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-01` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c17/readings/e2e_flow.py tests/test_delivery_flow_e2e.py` — from the toolkit repository root; exact structural reading: the module file's existence, `gate_depth.members_for_depth("full", root)` membership, each exact `test_<path>` method's unittest outcome and the step records' JSON fields; the first printed line is the reading, the second (wall-clock time) is display; positive control: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c17/readings/controls/e2e_standin.py` copied to `tests/test_delivery_flow_e2e.py` in a disposable clone → `module=present gate-full=True non-toolkit-steps=0 seam-steps=0 steps-ok=10/10; full_flow=pass/ok; repair_round=pass/ok; native_uncommitted=pass/ok; native_stacked=pass/ok; launcher_relaunch=pass/ok; skipped_card=pass/ok; failed_card_no_bytes=pass/ok; multi_collection_verify=pass/ok; collect_adoption=pass/ok; measure_only=pass/ok; discharged_partial=pass/ok`

Value at emission: At `3872290e`: `module=absent gate-full=False`; after this finding: `module=present gate-full=True non-toolkit-steps=0 seam-steps=0 steps-ok=10/10; full_flow=pass/ok; repair_round=pass/ok; native_uncommitted=pass/ok; native_stacked=pass/ok; launcher_relaunch=pass/ok; skipped_card=pass/ok; failed_card_no_bytes=pass/ok; multi_collection_verify=pass/ok; collect_adoption=pass/ok; measure_only=pass/ok; discharged_partial=pass/ok`

Guide-time re-reading by the coordinator at `b23eb3e0`, outputs in `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/r1-out/`: `op01-head.txt` reads `module=absent gate-full=False`; the positive control (`op01-positive-control.txt`) reads `pass/ok` on every path; the discrimination control (`op01-discrimination.txt`) reads `measure_only=fail/missing:close-round/close-round-final; discharged_partial=pass/missing:launch-outcome`.

#### What to do

1. Create `tests/test_delivery_flow_e2e.py`. Build, once per test class, a small fixture repository in a temporary directory: a Git repository with a tiny product under `src/`, a source report with `OP-nn` rows and expected effects, a two-wave guide in this toolkit's card and execution-plan grammar with its Goal doc and parent cycle plan, a live ledger from `round_close.py ledger-init`, and the fixture's own gate command. Give each path its own `git clone --shared` (or copy) of that base so paths stay independent, and keep the module far below the runner's per-module bound.
2. Stub the writers: the test itself commits each writer's bytes in the worktree `prepare` provisioned, or leaves them uncommitted, or stacks several commits, as the path needs; a delegated-shaped writer is the files its wrapper and Workflow transcripts would leave, never a real Codex or Claude call. Claude model evidence comes only from fixture `--claude-catalogue`/`--claude-probes` files, as `tests/test_wave_driver.py` builds them.
3. Drive the real toolkit as subprocesses of `sys.executable` with this checkout's `tools/wave_driver.py` and `tools/round_close.py`, in this order for `test_full_flow`: `prepare` → stub writer commits → `close-round` (non-final, step `close-round`) and `close-round --final` with the fixture's `--gate-command` and `--no-context-budget` (step `close-round-final`) → `report-kit` → `report-author` → `report` (step `report-publish`) → `launch-verify` up to its dispatch calls → `observe` → `resume` → `launch-outcome`. A verification report the flow needs is a stub verifier's report, published through the same `round_close.py report` route.
4. One test method per path, named exactly: `test_full_flow` (all ten steps), `test_repair_round` (a repair round on the same guide: `prepare`, `launch-verify`), `test_native_uncommitted` and `test_native_stacked` (a close step), `test_launcher_relaunch` (launcher `.attempt-N` history kept by `retain`: a close step), `test_skipped_card` and `test_failed_card_no_bytes` (`launch-verify`), `test_multi_collection_verify` (`launch-verify` over several collections), `test_collect_adoption` (an approved path outside the writer's ownership adopted at collect: a close step), `test_measure_only` (a close step) and `test_discharged_partial` (a discharged finding whose sole card stays partial: `resume`, `launch-outcome`). Keep all eleven in this one module: the reading loads it by name.
5. Add `test_sibling_runs_close` (root 3's proposal, its cheap half, taken by this guide's triage notes): two real native `prepare --cards` runs of one wave, each committing its own reservation, stub writer commits, then one `close-round … --with-run`; it crosses IMPL-5's and IMPL-6's seam. Do not add root 3's `test_global_gate_resumption` path.
6. One helper runs every toolkit step: it calls `subprocess.run`, asserts the step's exit status and its JSON result (or, for a documented refusal, its documented exit and refusal text), and only then, when `PLUMBRULE_E2E_STEP_LOG` is set, appends one JSON line `{"path", "step", "argv", "exit", "outcome"}` built from that completed process (`outcome` `ok` or `documented-refusal`, root 1 A-03). A failing step fails the test with a message naming `<path>/<step>` and the step's last stderr line. Log only `tools/wave_driver.py` and `tools/round_close.py` steps.
7. Leave `tools/gate_depth.py` unchanged: the module needs no declaration to be in `full`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/gate_depth.py`
- New files: `tests/test_delivery_flow_e2e.py`
- Dependencies: none

#### Definition of Done
- [ ] `tests/test_delivery_flow_e2e.py` holds `test_full_flow`, `test_repair_round`, `test_native_uncommitted`, `test_native_stacked`, `test_launcher_relaunch`, `test_skipped_card`, `test_failed_card_no_bytes`, `test_multi_collection_verify`, `test_collect_adoption`, `test_measure_only`, `test_discharged_partial` and `test_sibling_runs_close`, each passing at the round's result commit.
- [ ] Every step record is written by the one helper of step 6 from a completed subprocess of this checkout's `tools/wave_driver.py` or `tools/round_close.py` whose exit the test asserted; the module imports no `unittest.mock` and launches no `claude` or `codex` executable (an AST reading of the module's imports and string constants, recorded in the implementation report).
- [ ] Probe: reverting IMPL-1's discharge closure in a scratch worktree turns `test_discharged_partial` red with a failure message naming `discharged_partial/resume`; one Probe results row.
- [ ] Probe: reverting IMPL-7's capture derivation in a scratch worktree turns a path that reaches `launch-outcome` red with a failure message naming `launch-outcome`; one Probe results row.
- [ ] Probe: reverting IMPL-5's lifecycle-apart sibling bases in a scratch worktree turns `test_sibling_runs_close` red with a failure message naming `sibling_runs_close/close-round`; one Probe results row.
- [ ] Probe: making `close-round`'s `close` hand `collect` no writer capture in a scratch worktree turns a close path red with a failure message naming its close step; one Probe results row.
- [ ] `git status --porcelain` of the toolkit checkout reads the same before and after a run of the module, and every fixture, run and records directory lives under one temporary directory the module removes.
- [ ] `tools.gate_depth.members_for_depth("full", root)` lists `tests.test_delivery_flow_e2e` at the round's result commit, and the integrated whole-tree run executes it; the implementation report records the module's own seconds from that run (sizing only).
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: root 1 OP-01's reading, run from the toolkit repository root at the round's result commit, prints on its first line `module=present gate-full=True non-toolkit-steps=0 seam-steps=0 steps-ok=10/10; full_flow=pass/ok; repair_round=pass/ok; native_uncommitted=pass/ok; native_stacked=pass/ok; launcher_relaunch=pass/ok; skipped_card=pass/ok; failed_card_no_bytes=pass/ok; multi_collection_verify=pass/ok; collect_adoption=pass/ok; measure_only=pass/ok; discharged_partial=pass/ok`.

#### Edge cases
- With `PLUMBRULE_E2E_STEP_LOG` unset, every path still runs every step and asserts every exit; only the log is skipped.
- A step whose subprocess exits non-zero where `ok` was expected fails its test with `<path>/<step>` in the message, and no `ok` record is written for it.
- `test_discharged_partial`'s `resume` reports the partial card absent from `dirty` with phase `verify clean`, and its `launch-outcome` reaches `status` `ok`.
- The sibling path's records carry steps `prepare` and `close-round` only, so `non-toolkit-steps` stays 0.

#### Test scenarios
- **Unit:** the step helper, handed a toolkit step that exits 2 where `ok` was expected, raises an assertion naming the path and step and leaves the step log unchanged.
- **Integration:** `test_full_flow` with `PLUMBRULE_E2E_STEP_LOG` set writes ten records under path `full_flow`, one per named step, each `ok`, each `argv` naming `tools/wave_driver.py` or `tools/round_close.py`.

#### Dependencies
- Blocked by: IMPL-1, IMPL-5, IMPL-6, IMPL-7
- Blocks: nothing

### IMPL-12: A cycle that reaches `cycle_complete` marks its own evidence run closed

**Source:** `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-01`
**Severity/Priority:** medium
**Workstream:** C — Evidence retention
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

Under root 2's rules (G-70) a run is reclaimed only when every top-level `STATE.md`/`RESUME*.md` carries the exact line `Evidence status: closed`, and no toolkit step writes it, so every finished cycle's evidence stays unprunable until a hand edit (root 4 E-01, E-02). The toolkit's own end predicate is `round_close.py resume` printing `"cycle_complete": true` in its `round-close-resume-v1` record, which the `floor met` terminator of `review-cycle/SKILL.md`'s `### The four terminators, each ending in a report` table names; `stall`, `bound` and `gate` end `BLOCKED` and can be resumed, so their evidence is still needed, and a cycle can also end by a release decision (root 4 E-06). Root 4's C-01, resolved on its recommended option, writes the marker only from a complete record. `review-cycle/SKILL.md` is 47,878 B against the 48,000 B skill target (root 4 E-03) and lies on the delivery family's mandatory path, so any byte change moves recorded context figures.

#### Reading at guide time

`docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-01` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root4/marker_and_waves_reading.py tools/evidence_retention.py marker` — run from the toolkit repository root. The script (SHA-256 `91c2c495c7f96a9757f99ba3dac94d2affab907fbc0b4c5d994975b8a331f76d`) builds its own fixture home, evidence root, repository and resume records in a fresh temporary directory, and runs every command with `HOME` set to that fixture home. The `close` arms are an exact structural reading: exit status, the count of exact marker lines per state file, `list`'s JSON `status` and `reasons`, and a file digest of the refused run before and after. The `route=` key is a proxy: the substring `evidence_retention.py close` inside each row of the table under `### The four terminators, each ending in a report`, with rows identified by their exact first cell; negative control: `review-cycle/SKILL.md` with the command placed in the `stall` row → `route=stall`, and placed in prose below the table → `route=absent`; unreached: command (each control edits only the skill, with the tool absent). Positive control: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root4/controls/evidence_retention_standin.py` copied to `tools/evidence_retention.py`, plus `controls/route_edit.py floor-met`, in a disposable clone → `complete=closed/prunable repeat=once no-state=created/prunable blocked=refused/unchanged wrong-schema=refused/unchanged malformed=refused/unchanged route=floor-met-only`

Value at emission: At `97da76b9`: `command=absent route=absent`; after this finding: `complete=closed/prunable repeat=once no-state=created/prunable blocked=refused/unchanged wrong-schema=refused/unchanged malformed=refused/unchanged route=floor-met-only`

At the guide base `tools/evidence_retention.py` does not exist and `review-cycle/SKILL.md`'s terminators table names no `evidence_retention.py close` (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root4/out/emission.txt`).

#### What to do

1. Add `close RUN --resume RECORD --repo REPO` to `tools/evidence_retention.py`. `RECORD` is a file holding `round_close.py resume`'s JSON output; `close` writes only when the record's `schema` is `round-close-resume-v1` and its `cycle_complete` is `true`.
2. It then appends the line `Evidence status: closed` to every top-level `STATE.md` or `RESUME*.md` of `RUN` that lacks it, or creates `STATE.md` holding the line when `RUN` has neither; repeating the act writes nothing more.
3. Any other record, including an unreadable one, makes it exit non-zero and change nothing.
4. In `review-cycle/SKILL.md`, the `floor met` row of `### The four terminators, each ending in a report` names `evidence_retention.py close` for the cycle's evidence run; the `stall`, `bound` and `gate` rows do not. Offset the added words inside the same file so it stays under the 48,000 B skill target (`python3 tools/skill_payload_budget.py` exit 0), and keep the row free of the word `BLOCKED`, which `tests.test_skill_behaviour` reads to tell the terminators apart.
5. Follow the pattern in: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root4/controls/evidence_retention_standin.py` and `controls/route_edit.py`, the measured stand-ins; they are directions, not patches to apply blindly.
6. Add the tests below to `tests/test_evidence_retention.py`.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`, `review-cycle/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Tests show `close` over a complete record marks every top-level state file once, creates `STATE.md` when the run has none, writes nothing on a repeat, and refuses a `cycle_complete: false`, a wrong-schema and a malformed record with a non-zero exit and no byte changed below the run.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 at the round's result commit, with `review-cycle/SKILL.md` under its 48,000 B target.
- [ ] `tests.test_continuous_mode_contract` and `tests.test_skill_behaviour`'s terminator-table tests pass at the round's result commit, the latter once the orchestrator has re-recorded the moved context figures.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: root 4 OP-01's reading, run from the toolkit repository root at the round's result commit, prints `complete=closed/prunable repeat=once no-state=created/prunable blocked=refused/unchanged wrong-schema=refused/unchanged malformed=refused/unchanged route=floor-met-only`, and root 2's three readings keep the after-values IMPL-8 to IMPL-10 state.

#### Edge cases
- A record with `cycle_complete: false` (a `BLOCKED` stop) is refused and the run's bytes are unchanged.
- A state file that already carries the exact line gains no second copy.
- A line ` Evidence status: closed` with a leading space does not count as the marker, so `close` still appends the exact line.

#### Test scenarios
- **Unit:** the record gate admits `{"schema": "round-close-resume-v1", "cycle_complete": true}` and refuses the same record with `cycle_complete` `false` or `schema` `round-close-resume-v0`.
- **Integration:** `close RUN --resume <complete record> --repo <repo>` followed by `list` reports `RUN` `prunable`; the same run closed from a `BLOCKED` record stays `keep` with `active-state`.

#### Dependencies
- Blocked by: IMPL-10
- Blocks: IMPL-13

### IMPL-13: `list`, `prune` and `close` cover `wave_driver.py`'s default records root

**Source:** `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-02`
**Severity/Priority:** medium
**Workstream:** C — Evidence retention
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5674 tests in 2171.2s across 113 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c60994ced40e939ad4d93c5a96ba1b89d9896476` (log SHA-256 `2d0a0b89509ecdc5b2f9bc982ec31c24e3d82f14be6b2ec81721e64d16d56dcc`), the 16.6.0 protected verifier's whole-tree run in the `full regression` Global checks row of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`; the guide's base `50686448b5b2885793a5612d91fe5e29d586bb63` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat c60994ce 50686448 -- tools references tests` prints nothing). Modules: unmeasured; the seconds figure is retained only to size the run.

#### Context

`wave_driver.py`'s default records root, `~/.local/share/plumbrule/waves` (4.3 GB, 10 runs), lies outside root 2's default root, and none of its runs carries a state file, so even listed they stay `not-closed` and nothing there is ever reclaimed (root 4 E-04, E-05). `prepare` writes `<records-root>/<run-id>/launch-input.json` naming the run's repository `root` and its repository-relative `guide`, and the close records are read until the cycle's closing outcome, so a wave run is finished exactly when its cycle is (E-04). Root 4's C-02, resolved on its recommended option, has the same `close` act mark the cycle's own wave runs.

#### Reading at guide time

`docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-02` — From the toolkit repository root: `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root4/marker_and_waves_reading.py tools/evidence_retention.py waves` — run from the toolkit repository root, with the same script. The fixture home holds both default roots: one active evidence run, and five wave runs (the cycle's `g1` and `g2` runs, the first with a clean worktree; another cycle's run; a same-named guide from another repository; one run without `launch-input.json`). The record names `g2` with `guide_chain` `g1`, `g2`. Exact structural reading: the set of `root` values and of `(name, root)` pairs in `list`'s JSON with no `--root`; each wave run's exact marker lines after `close`; file digests of the untouched runs; `list` status and reasons; and after `prune --apply` with no `--root`, the absent runs, the waves root's single new `removal-*.json` (`path` and `kind` set) and the repository's parsed `git worktree list --porcelain`. Positive control: the same stand-in → `defaults=2 listed=6/6 before=not-closed:5/5; close: exit=0 closed=wave1-cycle,wave2-cycle others-unchanged=True; after: wave1-cycle=prunable wave2-cycle=prunable wave1-other-cycle=keep[not-closed] wave1-foreign=keep[not-closed] legacy-no-input=keep[not-closed]; apply: exit=0 waves-removed=2/2 waves-record=ok registrations-left=0`

Value at emission: At `97da76b9`: `command=absent`; after this finding: `defaults=2 listed=6/6 before=not-closed:5/5; close: exit=0 closed=wave1-cycle,wave2-cycle others-unchanged=True; after: wave1-cycle=prunable wave2-cycle=prunable wave1-other-cycle=keep[not-closed] wave1-foreign=keep[not-closed] legacy-no-input=keep[not-closed]; apply: exit=0 waves-removed=2/2 waves-record=ok registrations-left=0`

At the guide base `tools/evidence_retention.py` does not exist (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/readings/root4/out/emission.txt`).

#### What to do

1. With no `--root`, `list` and `prune` read both `~/.local/share/plumbrule/delivery-evidence` and `~/.local/share/plumbrule/waves`; a given `--root` is repeatable and replaces the defaults. Root 2's document keeps its shape, and each run entry also carries its `root`.
2. `prune --apply` writes each root's `removal-*.json` in that root.
3. The `close` act of IMPL-12 also marks every run directory under `--waves-root` (default `~/.local/share/plumbrule/waves`) whose `launch-input.json` names `REPO` as its `root` and, as its `guide`, the record's `guide` or one of its `guide_chain` guides. Wave runs of another cycle or another repository, and runs without `launch-input.json`, stay untouched and `not-closed`.
4. Add the tests below to `tests/test_evidence_retention.py`; every test sets `HOME` to a fixture home, never the real one.

A check your sandbox refuses is a pending check through tools/writer_checks.py, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records any context figure once, at the round's integration, and updates `CLAUDE.md` at the release step, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Tests show `list` with no `--root` reads both default roots of a fixture home and tags each run with its `root`, and that one `--root` replaces both defaults.
- [ ] Tests show `close` marks exactly the cycle's own wave runs and leaves another cycle's run, a same-named guide of another repository and a run without `launch-input.json` byte-identical and `not-closed`.
- [ ] A test shows `prune --apply` with no `--root` writes the waves root's own `removal-*.json` and leaves no worktree registration of a removed wave run behind.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests at the guide base).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: root 4 OP-02's reading, run from the toolkit repository root at the round's result commit, prints `defaults=2 listed=6/6 before=not-closed:5/5; close: exit=0 closed=wave1-cycle,wave2-cycle others-unchanged=True; after: wave1-cycle=prunable wave2-cycle=prunable wave1-other-cycle=keep[not-closed] wave1-foreign=keep[not-closed] legacy-no-input=keep[not-closed]; apply: exit=0 waves-removed=2/2 waves-record=ok registrations-left=0`, and root 2's three readings keep their after-values.

#### Edge cases
- A wave run whose `launch-input.json` names the record's guide but another repository `root` stays `not-closed`.
- A wave run named by a `guide_chain` guide of the record (an earlier guide of the same cycle) is marked.
- With both default roots absent from the fixture home, `list` prints a document with no runs and exits 0.

#### Test scenarios
- **Unit:** the wave-run matcher over `launch-input.json` files naming (`REPO`, `g1`), (`REPO`, `g3`) and (`OTHER`, `g1`) with a record whose `guide_chain` is `g1`, `g2` selects only the first.
- **Integration:** `close` then `prune --apply` over a fixture home removes the cycle's two wave runs and writes one `removal-*.json` in the waves root.

#### Dependencies
- Blocked by: IMPL-12
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A typed decision closure for a planning card, read by resume's replay and admitted by the phase contract's dirty set | IMPL-1 | `references/review-cycle-phase-contract.py`, `tools/round_close.py` | IMPL-1, IMPL-2, IMPL-11 |
| A lifecycle-record predicate and lifecycle-apart bases, beside the integration boundary in `tools/worker_terminal_record.py` | IMPL-5 | `tools/worker_terminal_record.py` | IMPL-5, IMPL-7 |
| One evidence-run classification shared by `list` and `prune` | IMPL-9 | `tools/evidence_retention.py` | IMPL-8, IMPL-9, IMPL-10, IMPL-12, IMPL-13 |
| A release-gate flow test whose every logged step is an asserted toolkit subprocess | IMPL-11 | `tests/test_delivery_flow_e2e.py` | later releases' flow paths |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Every `standard` agent runs through the delegated Codex pipeline on `gpt-6-luna` at `max` under the executor act `docs/audits/operator-decisions-20261023-1905-c17-cycle-delegation-and-lost-readings.md#X-05` (economy and standard); Agent 1 is `high` and runs natively on Claude. Every wave is unmixed — wave 1 one native run, waves 2 and 3 one delegated run each — so no wave depends on the sibling-run close IMPL-5 and IMPL-6 repair (`## Subject history and triage`). Within an agent, cards run in the listed order. No commit lands between a wave cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Lifecycle closure: discharged cards and scoped admission** — IMPL-1, IMPL-2 — files: `tools/round_close.py`, `references/review-cycle-phase-contract.py`, `tests/test_resume_closures.py` — complexity: L — reasoning: high

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: a card's test reads a file it does not own — Agent 2's `tests/test_wave_driver.py` and `tests/test_launch_outcome_routes.py` import `tools/round_close.py`, which Agent 1 changes in wave 1; dependency — Agent 3 runs on the delegated executor and Agent 1 natively, and one wave holding both would be a mixed wave of two sibling runs whose close IMPL-5 and IMPL-6 repair in this same wave (`docs/audits/pragmatic-review-report-v10.md` `## Summary`, "Cycle admission")
- **Agent 2 — Workstream B: Close, collect and launch seams** — IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`, `tools/wave_driver.py`, `tools/worker_terminal_record.py`, `tests/test_wave_driver.py`, `tests/test_worker_terminal_record.py`, `tests/test_launch_outcome_routes.py` — complexity: XL — reasoning: standard
- **Agent 3 — Workstream C: Evidence retention** — IMPL-8, IMPL-9, IMPL-10, IMPL-12, IMPL-13 — files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`, `review-cycle/SKILL.md` — complexity: XL — reasoning: standard

### Guide execution wave 3 (after wave 2)
- Relation forced by: a card's test reads a file it does not own — IMPL-11's module runs `tools/round_close.py` and `tools/wave_driver.py`, which waves 1 and 2 change; dependency — IMPL-11 is blocked by IMPL-1, IMPL-5, IMPL-6 and IMPL-7 (root 1 A-04)
- **Agent 4 — Workstream D: End-to-end delivery-flow gate** — IMPL-11 — files: `tools/gate_depth.py`, `tests/test_delivery_flow_e2e.py` — complexity: XL — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 2 | 10 | XL | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | XL | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. Readings that resolve a Claude route run after `python3 tools/claude_models.py refresh` (A-02 of root 1); consumer readings (root 3) run on fresh `git clone --shared` copies their own scripts make, never inside a consumer checkout; root 2's readings build their own fixture in a temporary directory and never touch a real evidence root. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with `ASYSTENT_REPRO_ROOT` set to the frozen clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`; each wave's `close-round` runs its own integration lane. Runs are named `c17-w1`..`c17-w3` and prepared with `--executor-choice docs/audits/operator-decisions-20261023-1905-c17-cycle-delegation-and-lost-readings.md#X-05 --cycle-invocation claude-code:7bc9d4b7-c8e0-487e-95a8-e850291067ab --orchestrator-runtime claude-code` for the delegated waves; each wave's integration owner is `orchestrator:integration-w{N}`, and the round's final one `orchestrator:integration-final`. A single-run wave closes on every path exactly as before IMPL-5 and IMPL-6, so wave 2's own close is unaffected by the code it delivers. No card reaches a mandatory-path file except IMPL-12's `review-cycle/SKILL.md`: after wave 2 integrates and before wave 3 is prepared, the integration writer re-records the delivery family's context figures in two passes of `tools/context_budget_rerecord.py apply --advance-provenance`, as separate commits, and a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then. `CLAUDE.md`'s current-state lines are updated at the release step, after running `CLAUDE.md`'s readers.

## Handoff
- Source: `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md`, `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md`, `docs/audits/pragmatic-review-report-v10.md`, `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md`
- Scope: `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-02`, `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-04`, `docs/audits/pragmatic-review-report-v10.md#CR-01`, `docs/audits/pragmatic-review-report-v10.md#CR-02`, `docs/audits/pragmatic-review-report-v10.md#CR-03`, `docs/audits/pragmatic-review-report-v10.md#CR-04`, `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-03`, `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-01`, `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-02`, `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md#OP-03`, `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-01`, `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-01`, `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `50686448b5b2885793a5612d91fe5e29d586bb63` (its `tools/`, `references/` and `tests/` trees equal the baseline `c60994ced40e939ad4d93c5a96ba1b89d9896476`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`
