# Implementation guide — 16.11.0, second delivery: a wrap-up sweep that classifies twice at a fraction of the cost and keeps borrowed sources, and two consumer resume repairs

**Toolkit version:** 16.10.0
**Source:** `docs/audits/pragmatic-review-report-v40.md`, `docs/audits/pragmatic-review-report-v41.md`
**Generated:** 2026-11-02 09:55 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v40-impl-guide-20261102-0915-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v40-impl-guide-20261102-0915.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261102-0915.md`
**Acceptance sweep:** none

## Subject history and triage

This is the second 16.11.0 delivery. `docs/audits/operator-decisions-20261101-2349-c21-v39-v40-admission-and-budget.md#G-148` admits pragmatic review v40 into the release as its own delivery. `docs/audits/operator-decisions-20261102-0915-v41-admission.md#G-151` admits v41 beside it, planned in one guide in parallel with the first cycle's closing outcomes ("planuj rownolegle"). The two ordered roots are:
- `docs/audits/pragmatic-review-report-v40.md` (`CR-01`..`CR-05`), the first source. It answers Mateusz's complaint of 2026-11-01 about the first wrap-up sweep: "Ty w ogole skad to 16.8 gb, nie dosc ze zapchales dysk to jeszcze to trwa dwie godzin".
- `docs/audits/pragmatic-review-report-v41.md` (`CR-01`, `CR-02`), a consumer defect pair from litoralul-flutter.

The package stamp `0915` is the coordinator's run identity, shared with the parent cycle plan. This planner wrote both files on 2026-11-02, starting at 09:25.

The severity filter is `low`, so all seven findings clear it, and each becomes one card, numbered in root order: IMPL-1..IMPL-5 plan v40 `CR-01`..`CR-05`, and IMPL-6 and IMPL-7 plan v41 `CR-01` and `CR-02`. Both reports' Handoffs suggest fewer cards, one for v40 `CR-01`/`CR-02`/`CR-03`/`CR-05` and one for each other group. One card per finding keeps each finding's own reading, Definition of Done and verification row, and the cards that share files share one agent anyway.

`python3 references/finding_guard.py open --root .` at the planning base lists 63 refs of 1,674 findings: these seven and 56 others. None of the 56 is a persisting recurrence of these subjects. The nearest neighbours are `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` (the terminal owner's stall admission) and `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01` (a probe child's temporary root), which concern other mechanisms. This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are already committed (`## Triage notes`).

Mateusz's standing directions are "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany". Every card's Definition of Done therefore ends in the production effect its finding's `Read how` measures at the round's result commit, and each card's new test fails against the planning base, so reverting the fix turns a named test red. The delivery has two further production readings, both taken by the integration owner after the final close:
- the measured wall clock of one real `/session-wrap-up` sweep on this host (IMPL-4's Definition of Done);
- the consumer's forward-only recovery over its real history (IMPL-7's Definition of Done).

`impl-guide` forbids a host-timing threshold in a Definition of Done bullet, because the same work has measured 189.7 s, 307.2 s and 317.2 s on this host. So the wall clock is a recorded production observation, reported beside the 2026-11-01 baseline. The cards' verdicts rest on count readings (table iterations, containment subprocesses, byte walks).

Planning base and evidence. The planning base is `55606b52fba0599680e8937e63b8cb5e59aaad8d`, which commits v41 and G-151. It differs from `37d9d4e2a9dff6a51d9a2048c0ac6ff8db13d1cc`, where planning started, only in three files under `docs/audits/` (`git diff --name-only 37d9d4e2 55606b52`). Every planning reading below ran in a disposable `git clone --shared` of the planning base at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/v40-plan/clone`, under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset). That clone is deleted after the guide's gate. The planning probes that need a mutated tree (IMPL-4's relation-3 derivation and IMPL-5's borrowed-source probe) ran at `37d9d4e2`, whose `tools/`, `references/`, `tests/` and `*/SKILL.md` trees equal the planning base's. The cards quote every reading's exact output. The source evidence they cite is pinned:
- the v40 prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/v40/fix.patch`, SHA-256 `8164367402496d3b6322005feb6d73227fbaaf18829c961676a9c2c7fcd27141`;
- the v41 prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/v41/fix.patch`, SHA-256 `99a26c2ea1ecc0b996365b59f3732db1570219b0c6bcb218c1dc94438568cf8b`.

`git apply --check` exits 0 for both at the planning base, and neither patch's files changed since its review commit (`git diff --stat 127c6a36 55606b52 -- tools/evidence_retention.py tests/test_evidence_retention.py session-wrap-up/SKILL.md tests/test_lightweight_contract.py tools/codex_wave.py` and `git diff --stat b9f8aad4 55606b52 -- tools/round_close.py tests/test_delivery_flow_e2e.py tests/test_round_close_2.py` print nothing). The prototypes are evidence for planning, not deliverables. A card may reuse a prototype's approach, and its Definition of Done says where the prototype falls short.

Attempted cycles, derived per subject from the lineage. An attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close.

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| v40 `CR-01`, the per-pair `_under` scan | `8bc7727b` (2026-10-23, IMPL-8 of `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`) wrote `_under` for `classify`; `d4a604c7` (2026-11-01, the 16.11.0 first guide's IMPL-5) added the `sweep` call site | both cards verified, so both cycles converged; no card ever planned the scan's cost; fresh | 0 |
| v40 `CR-02`, one containment query per clone ref | `8bc7727b` (the same 16.7.0 IMPL-8) | verified, so converged; fresh | 0 |
| v40 `CR-03`, sizes walked and then discarded by `sweep` | `8bc7727b` (sizes in `classify`); `d4a604c7` (`sweep`) | both verified, so converged; fresh | 0 |
| v40 `CR-04`, the wrap-up's `list` line | `d4a604c7`: `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md#IMPL-5` "What to do" 2 prescribed it | IMPL-5 `verified` in `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950-verify-report-20261101-2325.md`, so converged; the removal is fresh | 0 |
| v40 `CR-05`, a source a kept clone borrows objects from | none | never carded; fresh | 0 |
| v41 `CR-01`, the Phase-label replay test | `8b79dc21` (2026-10-28), a direct commit with no card or finding. `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md` mentions its resume half in prose | not attempted: never carded | 0 |
| v41 `CR-02`, the replaced-head refusal on the observation path | `98bad7eb` (2026-09-24), a direct commit after an adversarial review, with no card | not attempted: never carded | 0 |

No subject reaches three attempted cycles, or two attempted cycles that each ended with a fresh finding, so the non-converging gate does not fire. Every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. No card is `high`, and none repeats a card that recorded `failed` or `partial`.
- IMPL-4 is `economy`. It deletes one line, rewords one sentence and changes one reader, in two files. It is revert-checkable and leaves no design choice.
- IMPL-3 and IMPL-7 are economy-sized, but each shares an agent with `standard` cards, and an agent carries one tier. Under `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08`, economy and standard run on the same Codex Luna pair at `max`, so the uplift costs nothing.
- IMPL-1, IMPL-2, IMPL-5 and IMPL-6 are `standard`.
- No triage line names an architectural reason. IMPL-5 changes one keep rule inside one module. IMPL-6 changes how one function, `resume_machine`, orders its replay. Neither creates a shared mechanism another card consumes or rewrites a contract across modules.

All seven cards therefore run on Codex Luna (the newest release the live catalogue offers) at `max`, through the Claude Workflow delegated pipeline under `#X-08`. No card runs natively.

Wave derivation. Agents are packed by component (union-find over card → file), then checked against the four relations Step 4 names.
- File ownership gives three disjoint components, one agent each:
  - IMPL-1, IMPL-2, IMPL-3 and IMPL-5 change `tools/evidence_retention.py` and `tests/test_evidence_retention.py` (Agent 1);
  - IMPL-4 changes `session-wrap-up/SKILL.md` and `tests/test_lightweight_contract.py` (Agent 2);
  - IMPL-6 and IMPL-7 change `tools/round_close.py` and `tests/test_round_close_2.py`, and IMPL-6 also changes `tests/test_delivery_flow_e2e.py` (Agent 3).
- Dependency.
  - IMPL-5 follows IMPL-3 inside Agent 1. IMPL-5 adds a keep pass to `sweep` before the removal plan whose items IMPL-3 measures, and IMPL-3's test must stay green after it.
  - IMPL-7 follows IMPL-6 inside Agent 3, because the consumer reading on IMPL-7's Definition of Done needs both repairs.
  - Every blocker sits earlier in the same agent.
- Relation 1 (a card records a measurement over another card's bytes): none. IMPL-4's reading counts a substring in its own file, which no other card changes. No other card's Definition of Done states a byte count over a repository path.
- Relation 2 (a card extends an artifact a sibling creates this round): none. No card creates a file.
- Relation 3 (a card's edit moves a value recorded elsewhere) was derived by running the readers that write and pin the values, at `37d9d4e2`:
  - `CLAUDE.md`'s context-budget one-liner prints `(63270, 'memory')` for `session-wrap-up/SKILL.md`. The full list form prints `[]` for `tools/evidence_retention.py` and `tools/round_close.py`, which lie on no invocation path.
  - The memory family's recorded maximum is `vault-review` at 105,638 B. `session-wrap-up`'s invocation is 59,730 B.
  - With IMPL-4's edit simulated in the clone, `python3 tools/context_budget_rerecord.py check --root .` printed `context budget: check OK; 0 files changed`, the same as at the base. `python3 -m unittest tests.test_skill_behaviour` ran 294 tests `OK`, and `python3 tools/skill_payload_budget.py` exited 0.

  No card moves a recorded value, so no context re-record is owed.
- Relation 4 (a card whose subject exists only after a sibling's removal): none.
- No pair of Definition-of-Done claims is mutually unsatisfiable. IMPL-4's reading must print `0`, and no other card writes `evidence_retention.py list` into `session-wrap-up/SKILL.md`.

One wave therefore holds all seven cards in three parallel agents.

Step 5: no card introduces a shared mechanism, convention or architectural precedent that another card uses, so `## New Patterns This Guide Introduces` is omitted. IMPL-5's new keep reason, `borrowed-checkout`, is one more value in the existing reasons list.

Wall clock, for sizing only (no card is measured against it):
- The baseline run spent 1,304.0 s in `tests.test_delivery_flow_e2e` (16 tests; IMPL-6), 556.2 s in `tests.test_round_close_2` (IMPL-6, IMPL-7), 79.1 s in `tests.test_evidence_retention` (Agent 1) and 74.6 s in `tests.test_lightweight_contract` (IMPL-4).
- With the v40 prototype applied at `37d9d4e2`, `python3 -m unittest tests.test_evidence_retention` ran 49 tests `OK` in 35.3 s: the 43 existing tests and the prototype's 6.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`. Each card's own reading and tests are its measurement.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated here as decisions:
- `docs/audits/operator-decisions-20261101-2349-c21-v39-v40-admission-and-budget.md#G-148`: v40 is planned by its own `/impl-guide … low --goal` and delivered and verified before the 16.11.0 release step.
- `docs/audits/operator-decisions-20261102-0915-v41-admission.md#G-151`: v41 is admitted beside v40 in one guide. Its context records that the first 16.11.0 cycle reached `cycle_complete`. It also records that the consumer recovered by a history rewrite the operator chose (route A, a force-push with lease of its draft branch).
- `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08`: economy and standard implementation under this session's invocation `claude-code:a4000c1a-be52-4b1c-ac49-f1bc1d215928` runs on Codex Luna at `max` through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

Choices the sources left to the planner, taken here and not operator decisions:
- IMPL-1: `sweep` may build the held set once and hand it to `classify`, or build it twice as the prototype does. v40's `## Priced and kept` prices the second build (3.6 to 4.1 s over 61,711 rows) as kept, so either is admissible. What the card fixes is that the scan no longer grows with the number of runs or worktrees.
- IMPL-3: `classify` keeps `sizes=True` by default, so `list` (its display) and `prune` (its removal record) keep their bytes unchanged.
- IMPL-4: the step's lead-in sentence "Run the list, then inspect a dry sweep, then apply it:" is reworded with the deleted line. No test pins it (`grep -rn "Run the list" tests/` prints nothing).
- IMPL-5 applies the borrowed-source condition after every keep decision, not only at the end of `classify`. That reads v40 `CR-05`'s rule, "a checkout that a surviving checkout names as its `source` is neither free nor part of a whole-run removal", over `sweep`'s survivors too. The planning probe in IMPL-5's Reading shows the prototype, which applies it only inside `classify`, still removes the source of a borrower that only `sweep` keeps.
- IMPL-6: the commit-order test is one helper with its own unit test, so its strict-ancestor boundary is pinned without another end-to-end run.
- IMPL-6 and IMPL-7 add no writer-side refusal. v41's `## Priced and kept` prices it and shows it cannot recover committed history.

Source assumptions carried into cards:
- A-01: the two prototype patches, the first sweep's records under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/integration/impl8/`, and v41's consumer readings `…/v41/f1.json` and `…/v41/f2.json` stay byte-identical until the closing outcome.
- A-02: the consumer's pre-rewrite commit `9ae7dee3314052b17024adc0b0a396cb612b1ae0` stays readable in `szallasappsource`'s object store until the integration owner's consumer reading. At planning, `git cat-file -t` prints `commit`, but no branch contains it after the route-A rewrite, so only reflogs keep it from garbage collection. If it is gone, IMPL-7's consumer reading is recorded as `unavailable — 9ae7dee unreadable`, and v41 `CR-01`'s and `CR-02`'s readings remain the cards' verdict.

## Open at planning

- Until 16.11.0 is installed, the installed toolkit is the primary checkout's `main` at `7f3ce9fb`, 16.10.0. This package's runs therefore pass an explicit `--records-root`, and a context continuation of the coordinator commits a new executor-act row before its next `prepare` whenever the toolkit running `prepare` predates the first guide's IMPL-6 (`#X-08`'s context).
- The first 16.11.0 cycle (`docs/impl-guides/review-cycle-delivery-20261101-0950.md`) is `cycle_complete`. At planning, its evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101` carries `RESUME-16.11.0.md` without the closed marker, and the coordinator's `evidence_retention.py close` marks it closed. This package's runs use their own evidence root (Execution plan), so that close and a later wrap-up sweep cannot reach them.
- The consumer has already recovered (G-151). The note to the litoralul-flutter session, that the forward-only route works from 16.11.0, is a release-step message.
- v40's largest further cut, closing the released `c17` and `c19` cycles with `evidence_retention.py close` and pruning them (3.31 GB), is an operator act, not a card.
- `tools/skill_payload_budget.py` prints a headroom warning for `impl-guide/SKILL.md` (47,675 B, 325 B under the 48,000 B target) and exits 0. That is pre-existing, and no card grows it.
- `CLAUDE.md`'s current-state lines are updated at the release step, after `CLAUDE.md`'s readers run.

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base;
- v40's `## Priced and kept` rows: the root-citation rule, `unregenerable-checkout` as measured, `active-state` on released cycles, `git status` per checkout, and `_held` built twice;
- v40's dropped recommendations: closing `c17`/`c19`, and measuring `codex_wave.prune_writers`' share;
- v41's `## Priced and kept` rows;
- v41's dropped recommendations: documenting the observe-before-replan order, naming the failing observation in `validate_observation_targets`' refusal, and `_refuse_successor_guide`'s EFF-replan twin.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v40.md#CR-01` | `/session-wrap-up` → `evidence_retention.py sweep` (and `list`/`prune`) → `classify`'s open-handle test per run and `sweep`'s open-handle hold per registered worktree → one parsed set of held directories; IMPL-1, Agent 1 | v40 `CR-01` reading; the dry-sweep timing on IMPL-4's Definition of Done (production observation) | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v40.md#CR-02` | `classify` → `_checkout_info`'s clone branch → `for-each-ref --contains` in the source only for objects that are no source tip, each once; IMPL-2, Agent 1 | v40 `CR-02` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v40.md#CR-03` | `sweep` → `classify(…, sizes=False)` → `_removal_plan` → `regular_bytes` of the removal items only; `list` and `prune` unchanged; IMPL-3, Agent 1 | v40 `CR-03` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v40.md#CR-04` | `/session-wrap-up` Phase 4 `### Work root sweep` → dry `sweep`, then `sweep --apply`; IMPL-4, Agent 2 | v40 `CR-04` reading; the dry-sweep timing (IMPL-4's Definition of Done) | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v40.md#CR-05` | `classify` (so `list` and `prune`) and `sweep` after its own keep reasons → the borrowed-source keep → `_removal_plan`; IMPL-5, Agent 1 | v40 `CR-05` reading; IMPL-5's sweep-kept borrower test | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v41.md#CR-01` | `round_close.py observe` → `_validate_observation_targets` → `resume_machine` (prospective), and `round_close.py resume` → `resume_machine` → `replay_observations` with the commit-order inside-round set; IMPL-6, Agent 3 | v41 `CR-01` reading; the consumer reading (IMPL-7's Definition of Done) | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v41.md#CR-02` | `round_close.py observe` → `resume_machine(_prospective_observation=…)` → `_refuse_successor_guide(…, ledger_text=…)`; IMPL-7, Agent 3 | v41 `CR-02` reading; the consumer reading at the round's result commit | Orchestrator integration owner |

## Cards

### IMPL-1: One classification parses the process table once into a set of held directories

**Source:** `docs/audits/pragmatic-review-report-v40.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — Retention classification cost and borrowed sources
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5869 tests in 3848.8s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `372ffdf1beb1ffc4d487d9709a86728814e591d2` (the 16.11.0 first guide's repair attempt 2, final close of run `c21-a2-w1`; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex/c21-a2-w1/close-round/full-gate.log`, SHA-256 `ef4e99b95b292c0084eb31ec378cc27f312d51becab10c539d6ea2398face1f2`); the planning base `55606b52fba0599680e8937e63b8cb5e59aaad8d` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 372ffdf1 55606b52 -- tools references tests` prints nothing). Modules: `tests.test_evidence_retention` 79.1 s; the seconds figure is retained only to size the run.

#### Context

`tools/evidence_retention.py` `_under(path, parent)` (lines 163–171 at the planning base) builds two `Path`s per pair and calls `relative_to`. It has two callers:
- `classify` runs `any(_under(path, run) for path in handles)` once per run (line 464);
- `sweep` runs `any(_under(handle, checkout_path) for handle in handles)` once per registered worktree of `--repo` (line 854).

v40 measured the cost. One unheld run against the live 61,711-row table took 11.35 s, about 8.3 min per classification over 44 runs. On its fixture classification, 493,688 `_under` calls took 515.7 s of 1,089.0 s. `sweep` repeats the scan for 73 registered worktrees, which is most of the 29 extra minutes the dry sweep took over `list`. The rule is unchanged: a run or worktree is held when an absolute handle path lies at or under it, compared lexically on path components. Only how often the table is walked changes.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v40.md#CR-01` — Read how: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_the_process_table_is_read_once_not_once_per_run` — run from the repository root. The observable is unittest's own result line, an exact structural reading. In the v40 prototype the unpatched tool fails it with `AssertionError: 5 != 1`.

Value at emission: At `127c6a36`: `FAILED (errors=1)`, because the test is absent.

Re-run at the planning base `55606b52` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'EvidenceRetentionTests' has no attribute 'test_the_process_table_is_read_once_not_once_per_run'`.

Source measurements this Context cites, not re-run at planning because no real-root classification may run while the coordinator's gate runs: v40's `## Summary` and `CR-01` Price, from the fixture profile `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/v40/probe/before-classify.prof`. The line numbers come from `grep -n "_under(" tools/evidence_retention.py` at the planning base, which prints lines 163, 464 and 854.

#### What to do

1. Delete `_under`. Parse the table once per classification into the set of every directory-prefix tuple of every absolute handle path, and test `run.absolute().parts in held` in `classify` and `checkout_path.parts in held` in `sweep`'s worktree loop. The v40 prototype's `_held` is that approach. A relative handle path holds nothing, as before. An unreadable table (`None`) still keeps every run (`open-handle`) and every registered worktree (`process-table-unreadable`).
2. `sweep` may hand its set to `classify` or let `classify` build its own (`## Triage notes`). Keep `process_table_reader`'s callable signature, which existing tests use.
3. Add the tests below to `tests/test_evidence_retention.py`, the prototype's `test_the_process_table_is_read_once_not_once_per_run` among them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tools/evidence_retention.py` defines no `_under`.
- [ ] `test_the_process_table_is_read_once_not_once_per_run` exists and passes: `classify` over five runs iterates a counting 100-row table exactly once. It fails against the planning base (the prototype measured `5 != 1`).
- [ ] A `sweep` test with a counting table iterates it the same number of times, at most two, over a fixture with one run and one registered worktree and over one with four runs and four registered worktrees. At the planning base the count grows with both.
- [ ] Held-set tests:
  - a handle at `<run>/x` keeps the run with `open-handle`;
  - a handle at `<root>/<run>-other/x`, which shares a string prefix but not a path component, does not;
  - a handle equal to the run's own path keeps it;
  - a handle naming a missing file under the run keeps it, because the test touches no file system;
  - a relative handle keeps nothing;
  - a table listing one handle twice gives the same verdicts as listing it once;
  - in `sweep`, a registered worktree named by a handle is kept with `open-handle`, and an unreadable table keeps it with `process-table-unreadable`.
- [ ] `test_open_handle_reason_keeps_run_named_by_process_table`, `test_unreadable_process_table_keeps_every_run`, `test_real_process_working_directory_is_detected`, `test_sweep_keeps_registered_worktrees_when_process_table_is_unreadable` and `test_sweep_keeps_worktree_named_by_open_handle` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v40 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`. The integration owner's dry-sweep timing over the real roots (IMPL-4's Definition of Done) is this card's production observation, not this bullet's verdict.

#### Edge cases
- A table with no absolute path keeps no run with `open-handle`, and its runs are classified by their other reasons alone.
- A handle under a symlinked directory is matched lexically, as `_under` matched it; no `resolve()` is introduced, so a handle at a symlink's own path does not hold the symlink's target run.
- An empty table (`[]`) holds nothing, and an unreadable one (`None`) holds everything. The two stay distinct.

#### Test scenarios
- **Unit:** a counting table of 100 absolute paths outside the roots, read by `classify` over five runs, is iterated once. At the planning base it is iterated five times.
- **Integration:** `sweep --repo <fixture>` over four runs and four registered worktrees with a counting table iterates it a constant number of times (at most two). A worktree whose path a handle names appears in the writer-residue step's kept rows with `open-handle`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: A clone's refs that are tips of a source ref, and repeats of one object, cost no containment query

**Source:** `docs/audits/pragmatic-review-report-v40.md#CR-02`
**Severity/Priority:** ❌ crit.
**Workstream:** A — Retention classification cost and borrowed sources
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5869 tests in 3848.8s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `372ffdf1beb1ffc4d487d9709a86728814e591d2` (the 16.11.0 first guide's repair attempt 2, final close of run `c21-a2-w1`; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex/c21-a2-w1/close-round/full-gate.log`, SHA-256 `ef4e99b95b292c0084eb31ec378cc27f312d51becab10c539d6ea2398face1f2`); the planning base `55606b52fba0599680e8937e63b8cb5e59aaad8d` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_evidence_retention` 79.1 s; the seconds figure is retained only to size the run.

#### Context

`_checkout_info`'s clone branch (lines 390–410 at the planning base) collects `HEAD` and every local ref outside `refs/remotes/`. It runs one `git for-each-ref --count=1 --contains <oid>` in the source per entry. A `git clone --shared` of this repository copies 126 tags, so every clean toolkit clone costs 128 subprocesses. v40 counts about 15,354 such subprocesses per classification over 182 clean clones. Of the 15,172 local refs it probed read-only, only 83 differ from a source ref tip. On its fixture, 3,080 such calls took 524.5 s (48.2%). An object that is the tip of a source ref is contained by that ref by definition, so asking about it decides nothing.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v40.md#CR-02` — Read how: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_clone_tag_the_source_holds_costs_no_containment_query` — run from the repository root. The observable is unittest's own result line, an exact structural reading. In the v40 prototype the unpatched tool fails it with `AssertionError: 22 != 0`.

Value at emission: At `127c6a36`: `FAILED (errors=1)`, because the test is absent.

Re-run at the planning base `55606b52` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'EvidenceRetentionTests' has no attribute 'test_a_clone_tag_the_source_holds_costs_no_containment_query'`.

Source measurements this Context cites: v40 `CR-02` Price (the read-only probe of 15,172 refs and the fixture profile under `…/c21-20261101/v40/probe/`).

#### What to do

1. In the clone branch, read the source's ref tips once with `for-each-ref --format=%(objectname)`. If that read fails, the checkout stays unregenerable, as every other failed read leaves it.
2. Drop every collected object that is a source tip, and deduplicate the rest in order, so `HEAD` equal to a local branch costs one query. The v40 prototype does both in a few lines.
3. Keep `HEAD`, the exclusion of `refs/remotes/`, and the local-only commit, local-only tag and patch-equivalent outcomes exactly as they are.
4. Add the tests below, the prototype's `test_a_clone_tag_the_source_holds_costs_no_containment_query` and `test_a_local_tag_on_a_local_commit_is_unregenerable_though_head_is_a_tip` among them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_a_clone_tag_the_source_holds_costs_no_containment_query` exists and passes. A clean clone whose source holds `main` and 20 tags costs zero `--contains` calls and is `prunable` with no reasons. It fails against the planning base (the prototype measured `22 != 0`).
- [ ] Count tests over one source of three commits on `main`, with one test per shape:
  - a clean clone whose detached `HEAD` and one local branch name two different commits, neither of them a source tip, costs exactly two `--contains` calls and stays regenerable;
  - a clean clone whose detached `HEAD` and one local branch name the same such commit costs exactly one;
  - an annotated tag the clone copied from the source costs none.
- [ ] `test_a_local_tag_on_a_local_commit_is_unregenerable_though_head_is_a_tip` exists and passes: a local-only tag keeps `unregenerable-checkout` even when `HEAD` is a source tip.
- [ ] `test_clone_with_local_only_commit_is_unregenerable`, `test_patch_equivalent_clone_commit_is_unregenerable`, `test_checkout_without_resolvable_source_is_unregenerable` and `test_dirty_clone_adds_unregenerable_checkout_reason` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v40 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`. The integration owner's dry-sweep timing (IMPL-4's Definition of Done) is this card's production observation, not this bullet's verdict.

#### Edge cases
- A source whose tip read exits non-zero leaves the clone unregenerable, never regenerable.
- A worktree checkout still costs one query for its `HEAD`; the tip read changes only the clone branch.
- A clone ref under `refs/remotes/` is never queried, whatever its object, exactly as at the planning base.

#### Test scenarios
- **Unit:** a patched `_git` that counts calls carrying `--contains` returns 0 for the 20-tag clone, 2 for two distinct non-tip objects, and 1 for one non-tip object under two names.
- **Integration:** `classify` over a closed run holding the 20-tag clone lists the run as `prunable` with no reasons, as at the planning base, while issuing no containment subprocess.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: `sweep` measures bytes only for what it removes

**Source:** `docs/audits/pragmatic-review-report-v40.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Retention classification cost and borrowed sources
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5869 tests in 3848.8s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `372ffdf1beb1ffc4d487d9709a86728814e591d2` (the 16.11.0 first guide's repair attempt 2, final close of run `c21-a2-w1`; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex/c21-a2-w1/close-round/full-gate.log`, SHA-256 `ef4e99b95b292c0084eb31ec378cc27f312d51becab10c539d6ea2398face1f2`); the planning base `55606b52fba0599680e8937e63b8cb5e59aaad8d` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_evidence_retention` 79.1 s; the seconds figure is retained only to size the run.

#### Context

`_checkout_info` walks every checkout byte by byte (`regular_bytes(checkout)`, line 342 at the planning base). `classify` then walks every run (`regular_bytes(run)`, line 503), which walks each checkout a second time. `sweep`'s kept rows carry no bytes, and only removed items print a size. On 2026-11-01 the sweep removed 29 of 265 checkouts, so it walked the other 236 checkouts and all 44 runs for nothing. On v40's fixture, after `CR-01` and `CR-02`, the walks are 6.19 s of 36.63 s (16.9%) of `classify`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v40.md#CR-03` — Read how: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_sweep_measures_bytes_only_for_what_it_removes` — run from the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: At `127c6a36`: `FAILED (errors=1)`, because the test is absent.

Re-run at the planning base `55606b52` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'EvidenceRetentionTests' has no attribute 'test_sweep_measures_bytes_only_for_what_it_removes'`.

Source measurements this Context cites: v40 `CR-03` Price (the 29-of-265 count from the first sweep's `dry.json`, and the `after2` fixture profiles under `…/c21-20261101/v40/probe/`).

#### What to do

1. Give `classify` a keyword `sizes` that defaults to `True`. With `sizes=False`, no checkout or run is walked, and their `bytes` fields hold `None`. `_checkout_info` stops walking; its caller measures when `sizes` holds.
2. `sweep` calls `classify(…, sizes=False)`, builds the removal plan, and then measures `regular_bytes` for each plan item (`<root>/<item path>`) before anything is removed. Every removed row therefore still carries its pre-removal bytes.
3. `list` and `prune` keep `sizes=True`. `list` keeps its sizes, which are its display, and `prune` keeps the bytes in its removal record.
4. Add the tests below, the prototype's `test_sweep_measures_bytes_only_for_what_it_removes` among them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_sweep_measures_bytes_only_for_what_it_removes` exists and passes. Over one kept run holding a clone and one closed, uncited run `gone`, `sweep` calls `regular_bytes` exactly once, on `<root>/gone`, and its removed row is `("gone", <that walk's value>)`. It fails against the planning base.
- [ ] A test over two removal items walks exactly those two paths, each once, and walks no kept item. The two items are a closed, uncited run with no checkout, and a free clone inside a cited, closed run. Each run declares `--repo` in `launch-input.json`, as `sweep` requires of a run outside the work root. A kept run holding two checkouts is never walked.
- [ ] With `--apply`, the removed run's row carries the integer bytes measured before removal, and the run's directory no longer exists afterwards.
- [ ] `list` still reports integer `bytes` for every run and checkout row, and `prune`'s removed rows still carry integer `bytes`. `test_list_reports_bytes_and_keeps_root_and_worktree_registration_unchanged` and every existing `prune` test pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v40 `CR-03`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`. The integration owner's dry-sweep timing (IMPL-4's Definition of Done) is this card's production observation, not this bullet's verdict.

#### Edge cases
- If a plan item's path vanishes between classification and measurement, the sweep exits 1 with `EVIDENCE_RETENTION:` before any removal. It never applies part of the plan with an unmeasured row.
- A removal row for a whole run reports the run's bytes, checkouts included, as at the planning base. A checkout listed inside that run reports its own bytes.
- `sizes=False` changes no reason, status or `prunable` list: one fixture classified both ways yields the same document apart from `bytes`.

#### Test scenarios
- **Unit:** `classify(…, sizes=False)` over a fixture makes no `regular_bytes` call. The same fixture with the default makes one call per checkout and one per run.
- **Integration:** `sweep --repo <fixture>` (dry) prints removed rows whose `bytes` equal `regular_bytes` of each removed path, and kept rows that carry no bytes.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-5

### IMPL-4: `/session-wrap-up` classifies twice — the dry sweep and the applied sweep — without a separate `list`

**Source:** `docs/audits/pragmatic-review-report-v40.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — Wrap-up classifies twice
**Wave:** 1
**Reasoning tier:** economy
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 5869 tests in 3848.8s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `372ffdf1beb1ffc4d487d9709a86728814e591d2` (the 16.11.0 first guide's repair attempt 2, final close of run `c21-a2-w1`; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex/c21-a2-w1/close-round/full-gate.log`, SHA-256 `ef4e99b95b292c0084eb31ec378cc27f312d51becab10c539d6ea2398face1f2`); the planning base `55606b52fba0599680e8937e63b8cb5e59aaad8d` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_lightweight_contract` 74.6 s; the seconds figure is retained only to size the run.

#### Context

`session-wrap-up/SKILL.md` `### Work root sweep` (lines 377–391 at the planning base) runs `evidence_retention.py list --repo <primary checkout>`, then the dry sweep, then the applied sweep. One wrap-up therefore classifies the roots three times. The first wrap-up sweep's records under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/integration/impl8/` time all three on this host, on 2026-11-01:
- `list`: 22 min 32 s, from `list.err` at 20:08:39 to `list.json` at 20:31:11 CET;
- dry `sweep`: 52 min 29 s, to `dry.json` at 21:23:40;
- `--apply`: 44 min 12 s, from `apply-start.txt` `2026-11-01T20:24:46Z` to `apply-end.txt` `2026-11-01T21:08:58Z`.

The wrap-up's summary reports only `Work root sweep: [N removed, N kept]`, and the dry sweep already prints every removal with its reason and every kept run with its reasons. The only reader of the line is `tests/test_lightweight_contract.py` `LightweightContractTests.test_session_wrap_up_sweeps_project_and_legacy_work_roots`, which indexes it at line 1360.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v40.md#CR-04` — Read how: `python3 -c "import pathlib,sys;print(pathlib.Path(sys.argv[1]).read_text().count('evidence_retention.py list'))" session-wrap-up/SKILL.md` — run from the repository root. proxy: the literal substring `evidence_retention.py list` anywhere in the file; negative control: `impl-guide/SKILL.md` → 0 (executed)

Value at emission: At `127c6a36`: `1`

Re-run at the planning base `55606b52` in the planning clone: exit 0, `1`; the negative control on `impl-guide/SKILL.md` prints `0`.

Planning readings this Context cites:
- the file times above, read with `stat -f '%Sm %N'` over that directory, and the two apply stamps read with `cat`;
- relation 3, at `37d9d4e2`, with this card's edit simulated in the planning clone:
  - `python3 tools/context_budget_rerecord.py check --root .` printed `context budget: check OK; 0 files changed`, as it does at the base;
  - `python3 -m unittest tests.test_skill_behaviour` ran 294 tests `OK`;
  - `python3 tools/skill_payload_budget.py` exited 0;
  - `CLAUDE.md`'s context-budget one-liner printed `(63270, 'memory')` for `session-wrap-up/SKILL.md`.

#### What to do

1. Delete the `list` line from the step's bash block. Reword the lead-in sentence "Run the list, then inspect a dry sweep, then apply it:" so it names only the dry sweep and the apply. Keep every other sentence of the step byte-identical, because the reader pins them.
2. Write the substring `evidence_retention.py list` nowhere in `session-wrap-up/SKILL.md`; the reading counts it anywhere in the file.
3. In `test_session_wrap_up_sweeps_project_and_legacy_work_roots`, drop the `list` index and its ordering assertion, and keep dry-before-apply and every other assertion. Add an assertion that the step does not contain `evidence_retention.py list`, so restoring the line reddens the test. The test already declares `@assertion_subject(PROSE_CONTRACT_SUBJECT)`.
4. The orchestrator's integration owner, not the writer, takes the production observation below, after the final close.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `session-wrap-up/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_session_wrap_up_sweeps_project_and_legacy_work_roots` passes, asserts dry-before-apply and the absence of `evidence_retention.py list` in the step, and fails against the planning base. A copy with the `list` line restored before the dry sweep fails it.
- [ ] At the round's result commit, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `python3 tools/skill_payload_budget.py` exits 0. Relation 3 was derived at planning: this edit moves no recorded value.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v40 `CR-04`'s reading, run from the toolkit repository root at the round's result commit, prints `0`, and its negative control still prints `0`.
- [ ] Production observation, which the integration owner records in the implementation report: one dry `sweep` over the real default roots, at the round's result commit, after the final close and before the verifier launches, with no wave, gate or protected owner in flight. The recorded block has these parts:
  - the exact command, run from `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` with `GIT_OPTIONAL_LOCKS=0` exported: `/usr/bin/time -p python3 tools/evidence_retention.py sweep --repo /Users/botmateusz/workspaces/claude/claude-skills`;
  - its exit status, which must be `0`;
  - `/usr/bin/time -p`'s `real`, `user` and `sys`;
  - the UTC start and end stamps;
  - `uptime`'s load averages before and after;
  - the roots and the removed and kept counts of each step, read from the JSON.

  The figure `real` is the measured cost of one of the two classifications a wrap-up now runs. It is reported to the operator beside the 2026-11-01 dry sweep's 52 min 29 s, and it is never a pass or fail threshold.

#### Edge cases
- The summary line `Work root sweep: [N removed, N kept]` stays, and its counts come from the applied sweep's JSON.
- The in-flight window and the never-touch sentences stay byte-identical. The reader pins `between \`prepare\` and its close`, `while a protected owner runs`, `codex/spa-signer-override-20261015`, `untracked user files`, `other repositories` and `adds no state`.
- `CLAUDE.md`'s `tools/evidence_retention.py list|prune|close` sentence (line 645) describes the tool, not the wrap-up step, and stays. The orchestrator owns `CLAUDE.md` at the release step.
- A dry sweep writes nothing: no removal record, no `git worktree prune` (it runs `--dry-run`), and no `worktree remove` or `branch -D` (`prune_writers` runs with `dry_run`). `GIT_OPTIONAL_LOCKS=0` keeps `git status` from refreshing any index.

#### Test scenarios
- **Unit:** the prose test over `session-wrap-up/SKILL.md` passes. Over a copy with the `list` line restored, it fails on the absence assertion.
- **Integration:** not testable beyond the prose test, because the step is an instruction to the wrap-up session. The integration owner's dry-sweep record and the next real wrap-up are its production observations.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: No sweep or prune removes a checkout that a surviving checkout borrows its objects from

**Source:** `docs/audits/pragmatic-review-report-v40.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Retention classification cost and borrowed sources
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5869 tests in 3848.8s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `372ffdf1beb1ffc4d487d9709a86728814e591d2` (the 16.11.0 first guide's repair attempt 2, final close of run `c21-a2-w1`; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex/c21-a2-w1/close-round/full-gate.log`, SHA-256 `ef4e99b95b292c0084eb31ec378cc27f312d51becab10c539d6ea2398face1f2`); the planning base `55606b52fba0599680e8937e63b8cb5e59aaad8d` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_evidence_retention` 79.1 s; the seconds figure is retained only to size the run.

#### Context

`classify` lists a regenerable, uncited checkout of a closed run under `prunable`, or a closed, uncited run as prunable whole, even when another checkout names it as its `source`. A `git clone --shared` borrows objects through `.git/objects/info/alternates`, and a worktree's `source` is the repository whose `.git` it shares. Removing the source therefore leaves the borrower unable to read its own `HEAD`. v40 measured this on the first sweep's `list.json`. `booking-record-20261027/verify-r1/target` and `verify-r2/target` (41 MB each) are prunable. Four dirty clones borrow from them and are kept by the dirty rule, each holding only 1 to 4 object files of its own.

The planning probe below shows the prototype's limit. The v40 prototype applies its condition (`_keep_borrowed`) at the end of `classify`. That covers a borrower that `classify` keeps. A borrower that only `sweep` keeps, through its later `foreign-run`, `unattributed` or `foreign-worktree` reasons, still loses its source.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v40.md#CR-05` — Read how: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_a_clone_another_kept_clone_borrows_from_is_never_free` — run from the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: At `127c6a36`: `FAILED (errors=1)`, because the test is absent.

Re-run at the planning base `55606b52` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'EvidenceRetentionTests' has no attribute 'test_a_clone_another_kept_clone_borrows_from_is_never_free'`.

Planning probe (a named manual observation: the planner ran it in the planning clone at `37d9d4e2` and read the printed removal lists). Run from the toolkit root of a disposable clone, it builds two shapes over one fixture source. Run `attributed` is closed and declares the source in `launch-input.json`; it holds `target`, a `--shared` clone of the source. Run `borrower` holds `rehearsal`, a `--shared` clone of `attributed/target`. In the first shape `borrower` is active, so `classify` keeps it. In the second it is closed and declares nothing, so only `sweep`'s `unattributed` reason keeps it. The probe prints `sweep`'s dry removal list for each:

```
python3 - "$(python3 tools/evidence_retention.py root scratch)" <<'EOF'
import json,os,sys,tempfile;from pathlib import Path;sys.path.insert(0,'.')
from tests.test_evidence_retention import clone,make_run,repository
from tools import evidence_retention as e
for state in ('active','closed'):
    b=Path(tempfile.mkdtemp(dir=sys.argv[1])).resolve();(b/'home').mkdir();os.environ['HOME']=str(b/'home')
    s=repository(b/'source');r=b/'root';r.mkdir();a=make_run(r,'attributed')
    (a/'launch-input.json').write_text(json.dumps({'root':str(s)}))
    t=clone(s,a/'target');clone(t,make_run(r,'borrower',state=state)/'rehearsal')
    print(state,sorted(x['path'] for x in e.sweep(s,[r],process_table_reader=list)['steps'][0]['removed']))
EOF
```

- At the planning base it printed `active ['attributed', 'attributed/target']` and `closed ['attributed', 'attributed/target']`: the defect `CR-05` names.
- With the v40 prototype applied, it printed `active []` and `closed ['attributed', 'attributed/target']`. A borrower kept only by `sweep` still loses its source.
- After this card it prints `active []` and `closed []`.
- With the prototype applied, `python3 -m unittest tests.test_evidence_retention` ran 49 tests `OK`, so the prototype's approach leaves every existing test green.

#### What to do

1. Add one condition. A checkout that a surviving checkout names as its `source` is neither free (listed in `prunable` inside a kept run) nor part of a whole-run removal. A run that would be removed whole for holding such a source is kept with the reason `borrowed-checkout`. Iterate until nothing changes, so a source whose borrowers are all removed still goes. The v40 prototype's `_keep_borrowed` is that approach.
2. Apply it at the end of `classify`, so `list` and `prune` honour it. Apply it again in `sweep`, after the `foreign-run`, `unattributed` and `foreign-worktree` keeps and before the removal plan. A borrower that `sweep` keeps then protects its source too. The condition only turns removals into keeps, so applying it twice never removes more.
3. Add the tests below, the prototype's `test_a_clone_another_kept_clone_borrows_from_is_never_free` and `test_a_run_whose_borrowers_all_go_stays_prunable_whole` among them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_a_clone_another_kept_clone_borrows_from_is_never_free` exists and passes. In a closed run, a dirty clone borrowing from `target` keeps `target` out of `prunable`, only the free clone is listed, and `target` still exists. It fails against the planning base.
- [ ] `test_a_run_whose_borrowers_all_go_stays_prunable_whole` exists and passes. A closed run whose only borrower is inside the same prunable run stays `prunable` with no reasons.
- [ ] A `sweep` test reproduces the probe's second shape. It fails against the planning base, and against the v40 prototype as written. The shape: a closed, uncited run declaring `--repo` holds `target`, and a closed run declaring no repository holds a `--shared` clone of it. Then:
  - `sweep`, dry and with `--apply`, removes neither `target` nor its run, and keeps that run with `borrowed-checkout`;
  - after `--apply`, `git rev-parse HEAD` in the borrower exits 0.
- [ ] A cross-run test: a kept, dirty clone in one run that borrows from a regenerable clone in another closed, uncited run keeps that other run whole with `borrowed-checkout`, in `classify` and therefore in `list` and `prune`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass, `test_sweep_measures_bytes_only_for_what_it_removes` (IMPL-3) among them; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v40 `CR-05`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`. The probe above prints `active []` and `closed []` there.

#### Edge cases
- In a chain where C borrows from B and B borrows from A, a kept C keeps B and A.
- A worktree whose `source` is a checkout inside a run keeps that checkout, because the worktree shares the checkout's `.git`.
- The condition never turns a keep into a removal. Every run and checkout the planning base keeps is kept after it.
- A borrower whose source lies outside every swept root changes nothing.

#### Test scenarios
- **Unit:** `classify` over a closed run holding `target`, a dirty `--shared` clone of it and a free clone lists only the free clone under `prunable`.
- **Integration:** `sweep --repo <fixture> --apply` over the probe's second shape exits 0. `target` and its run exist afterwards, the borrower's `HEAD` resolves, and the evidence-runs step's kept rows name the run with `borrowed-checkout`.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: nothing

### IMPL-6: `resume` replays an observation taken before its round's verification before that verification, whatever its Phase label

**Source:** `docs/audits/pragmatic-review-report-v41.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** C — Resume order and the replaced head's guide
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5869 tests in 3848.8s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `372ffdf1beb1ffc4d487d9709a86728814e591d2` (the 16.11.0 first guide's repair attempt 2, final close of run `c21-a2-w1`; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex/c21-a2-w1/close-round/full-gate.log`, SHA-256 `ef4e99b95b292c0084eb31ec378cc27f312d51becab10c539d6ea2398face1f2`); the planning base `55606b52fba0599680e8937e63b8cb5e59aaad8d` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_delivery_flow_e2e` 1304.0 s, `tests.test_round_close_2` 556.2 s; the seconds figures are retained only to size the run.

#### Context

`resume_machine`'s `replay_observations` moves a ledger row before its round's verification only when the row's Phase cell is exactly `implement` (`tools/round_close.py` line 6418 at the planning base, since `8b79dc21`). `observe --phase` accepts any text. This repository's committed ledgers carry `implementation`, `verify`, `package`, `continuation planning` and prose.

litoralul-flutter's `review-cycle-direct-change-20261101-1100` hit it. Its O(1) was committed as `verify` (`8c25b61`) after round 1's implementation report and before round 1's verification (`71eb39d`), whose target `IV-01` O(1) could not carry. From then on no `observe` and no `resume` exits 0. The consumer readings are in v41's Price and in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/flutter-diag/findings.md`, rows 2a to 6.

The writer side, `_validate_observation_targets`' no-verification branch, never checks the phase. A forward relabel is refused at the closing outcome by `_historical_outcome_snapshots`' first-write equality. The recorded failure behind the label test is the replay order, not the label.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v41.md#CR-01` — Read how: `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_mid_round_observation_under_another_phase_label` — run from the repository root under the published gate's interpreter. The observable is unittest's own result line, an exact structural reading.

Value at emission: At `b9f8aad4`: `FAILED (errors=1)`, because the test is absent. With only the `tests/` half of `R41/fix.patch` applied: `FAILED (failures=1)`, `mid_round_observation/observe: expected exit 0, got 1; round close blocked: ledger target subset must retain every still-open target ref; …`. With the whole patch: `OK`.

Re-run at the planning base `55606b52` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'DeliveryFlowE2ETests' has no attribute 'test_mid_round_observation_under_another_phase_label'`.

Source readings this Context cites:
- v41's consumer readings, which ran in `…/c21-20261101/v41/consumer-clone`;
- the reviewer's run of nine round-close modules with the prototype at `b9f8aad4`, all `rc=0` (`…/c21-20261101/v41/logs/summary.txt`), among them `tests.test_delivery_flow_e2e`, which ran 17 tests `OK`.

#### What to do

1. Add one helper that decides whether a committed observation of a verified round was taken inside that round. The rule: the row's first write (`_row_commit`) is a strict ancestor of the round's verification adding commit (`_adding_commit`). A row with no committed first write keeps its label's meaning, and so does a row of a round with no linked verification.
2. In `resume_machine`, before `replay_observations`, compute that set once per resume, only for non-`implement` rows. Replay each member exactly as an `implement` row is replayed, before its round's attempt. Never include the prospective row of an `observe`. The v41 prototype does this in about 25 lines inside `resume_machine`. Factoring it into the helper is this guide's addition, so its boundary gets a unit test.
3. Leave `inner_redispatch`'s own `phase 'implement'` reading of the latest row untouched, and add no writer-side refusal (v41 `## Priced and kept`).
4. In `tests/test_delivery_flow_e2e.py`, make `test_mid_round_observation` a one-line caller of a shared body. Add `test_mid_round_observation_under_another_phase_label`, which runs the same flow with O(1) labelled `verify`.
5. Unit-test the helper in `tests/test_round_close_2.py` over a small Git fixture.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_close.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_round_close_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_mid_round_observation_under_another_phase_label` exists and passes, and it fails against the planning base. With only the test half applied, it fails with `mid_round_observation/observe: expected exit 0, got 1; round close blocked: ledger target subset must retain every still-open target ref; …`, v41's recorded value.
- [ ] `test_mid_round_observation` passes, now as a one-line caller of the shared body with the label `implement`.
- [ ] The helper's unit test pins each case:
  - a row whose first write strictly precedes its round's verification is inside the round;
  - a row first written in the same commit as the verification is not;
  - a row first written after it is not;
  - a row that is not committed falls back to its label.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v41 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. The consumer reading on IMPL-7's Definition of Done replays the consumer's committed O(1) through this card.

#### Edge cases
- A row labelled `implement` replays before its round's verification, as at the planning base.
- A row first written together with, or after, its round's verification replays after it. The ancestry is strict.
- The prospective row an `observe` validates is never in the set, because it has no committed first write.
- A corrected observation (`observation_correction`) is read by its `original_iteration`, as `_row_commit` already reads it.

#### Test scenarios
- **Unit:** the helper over a three-commit fixture returns inside for the strictly earlier row and not inside for the same-commit and later rows. For an uncommitted row it returns the label's meaning.
- **Integration:** the mid-round end-to-end flow with O(1) labelled `verify` exits 0 at `observe` O(2), and resume reaches `verify dirty`. At the planning base the same flow's `observe` exits 1 with the target-retention refusal.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-7

### IMPL-7: An observation on the replaced head's own guide is admitted until the ledger names the replan guide

**Source:** `docs/audits/pragmatic-review-report-v41.md#CR-02`
**Severity/Priority:** ❌ crit.
**Workstream:** C — Resume order and the replaced head's guide
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5869 tests in 3848.8s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `372ffdf1beb1ffc4d487d9709a86728814e591d2` (the 16.11.0 first guide's repair attempt 2, final close of run `c21-a2-w1`; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex/c21-a2-w1/close-round/full-gate.log`, SHA-256 `ef4e99b95b292c0084eb31ec378cc27f312d51becab10c539d6ea2398face1f2`); the planning base `55606b52fba0599680e8937e63b8cb5e59aaad8d` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_round_close_2` 556.2 s; the seconds figure is retained only to size the run.

#### Context

`_refuse_successor_guide` (`tools/round_close.py` line 5700 at the planning base) refuses whenever a committed guide's `Source` is exactly the head. `resume_machine` calls it at line 6146 on every resume, including the prospective resume that `observe` runs (`_validate_observation_targets`, line 1583).

In the consumer clone at `9ae7dee` this left no legal step:
- `observe` O(2) on the first guide is refused with `already starts the replan guide`;
- `resume --guide <IV guide>` asks for that very O(2) (`write O(2) with round_close.py observe first`);
- `observe` on the IV guide fails on `CR-01`, and then on the direct-only predicate.

`resume --guide <IV guide>` already admits a latest ledger row on the predecessor guide through its `admission_only` branch, so narrowing the refusal adds no admission route. The function's docstring states a rule for `resume`, and no commit records a failure caused by an observation on the predecessor guide.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v41.md#CR-02` — Read how: `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests.test_the_replaced_head_s_guide_observes_until_the_ledger_names_the_replan` — run from the repository root under the published gate's interpreter. The observable is unittest's own result line, an exact structural reading.

Value at emission: At `b9f8aad4`: `FAILED (errors=1)`, because the test is absent. With only the `tests/` half of `R41/fix.patch` applied: `FAILED (errors=1)`, `RoundCloseError: resume: docs/impl-guides/first-guide-verify-report-20260101-1300.md already starts the replan guide docs/impl-guides/replan-impl-guide-20260101-1400.md; resume from that guide`. With the whole patch: `OK`.

Re-run at the planning base `55606b52` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'RoundCloseReplanResumeTests' has no attribute 'test_the_replaced_head_s_guide_observes_until_the_ledger_names_the_replan'`.

Source readings this Context cites:
- v41 `CR-02` Price, and `…/flutter-diag/findings.md` rows 1, 4 and 5;
- the reviewer's forward-only readings over the unchanged consumer history with the prototype. `…/c21-20261101/v41/f1.json` records `observe` O(2): digest `b463c68a5c1c3e0bd3ebd9d4f21d5a7880145bbf48e82fb392c259e678ad64b9`, cardinality 82, previous cardinality 90, nine refs left, and `IV-01` entered. `…/v41/f2.json` records `resume`: `"next_action": "admitted target-IV replan: first attempt of the new guide"`, `"next_attempt": 2`, `"ledger_iteration": 2`.

#### What to do

1. Give `_refuse_successor_guide` a keyword `ledger_text`. `resume_machine` passes the on-disk ledger's text only on the prospective-observation path. While that text does not name the replan guide's file, the function returns without raising. Once any row names it, a planned-dispatch reservation included, it raises exactly as today. A `resume` with no prospective row passes nothing and refuses exactly as today. The v41 prototype does this in about 15 lines.
2. Add `test_the_replaced_head_s_guide_observes_until_the_ledger_names_the_replan` to `RoundCloseReplanResumeTests`.
3. Leave `_refuse_replan_forks` and the EFF-replan twin at `machine.outcomes.effect_pending[0].source_report` untouched (v41 dropped the twin).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_the_replaced_head_s_guide_observes_until_the_ledger_names_the_replan` exists and passes. A prospective O(5) on `g0` after `v5` is admitted with `g1` committed. The same observation is refused with `already starts the replan guide <g1>; resume from that guide` once the ledger names `g1` in a dispatch row. The test fails against the planning base. With only the test half applied, it fails with v41's recorded `RoundCloseError`.
- [ ] `test_the_replaced_head_is_refused_and_names_its_replan_guide` and `test_the_predecessor_head_alone_is_stale_once_the_ledger_moved_on` pass unchanged, so a resume without a prospective row still refuses the replaced head.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v41 `CR-02`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`.
- [ ] Production effect on the consumer's real history, read by the integration owner at the round's result commit, after the final close and before the verifier launches. The consumer worktree is only read, every write lands in a disposable clone under this project's work root, and the published gate's interpreter is used. The commands:
  - `K=$(python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/evidence_retention.py root clones v41-consumer --repo /Users/botmateusz/workspaces/claude/claude-skills)`;
  - `git clone --quiet --shared --no-checkout /Users/botmateusz/workspaces/szallas-apps-master/worktrees/flutter-promo-contract-20261030 "$K/flutter"`;
  - `git -C "$K/flutter" checkout --quiet --detach 9ae7dee3314052b17024adc0b0a396cb612b1ae0`.

  Then, from `$K/flutter`, with `T=/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, `G1=docs/impl-guides/operator-findings-20261101-1100-pr20-prod-readiness-followups-impl-guide-20261101-1105.md`, `V=docs/impl-guides/operator-findings-20261101-1100-pr20-prod-readiness-followups-impl-guide-20261101-1105-verify-report-20261101-2125.md`, `G2=docs/impl-guides/operator-findings-20261101-1100-pr20-prod-readiness-followups-impl-guide-20261101-1105-verify-report-20261101-2125-impl-guide-20261101-2316.md`, `L=$PWD/docs/cycle-state/review-cycle-direct-change-20261101-1100-ledger-20261101-1155.md` and `P=docs/cycle-state/evidence/round-1/review-cycle-direct-change-20261101-1100-ledger-20261101-1155-open-refs-1.json`:
  - `python3 $T/tools/round_close.py observe --root . --ledger $L --iter 2 --delivery-round 1 --phase "verify dirty" --guide $G1 --target-subset "$V#IV-01" --round-cost 8 --progress-render --gate none --terminator none --previous $P` exits 0 with digest `b463c68a5c1c3e0bd3ebd9d4f21d5a7880145bbf48e82fb392c259e678ad64b9` · 82;
  - after `git add docs/cycle-state && git commit -qm "observe O(2)"` inside the clone, `python3 $T/tools/round_close.py resume --root . --guide $G2 --verification $V --ledger $L` exits 0 and prints `"next_attempt": 2` and `"ledger_iteration": 2`.

  At the planning base both commands refuse (v41 `CR-01` and `CR-02` Price). If `9ae7dee` is no longer readable (assumption A-02), the reading is recorded as `unavailable — 9ae7dee unreadable`.

#### Edge cases
- An observation on the replan guide itself never reaches this call, because a replan guide with no implemented round has no links. It is unaffected.
- A ledger that names the replan guide only in a planned-dispatch reservation row still refuses the observation on the predecessor guide.
- `resume --guide <replan guide>` after the admitted predecessor-guide row is accepted through the existing `admission_only` branch, so this card adds no admission route.

#### Test scenarios
- **Unit:** `_refuse_successor_guide(root, head, ledger_text=<text without the replan guide's file name>)` returns. With a text naming it, or with no `ledger_text`, it raises the exact `already starts the replan guide` message.
- **Integration:** the consumer reading above: `observe` O(2) on the predecessor guide and then `resume` on the IV guide both exit 0 over the unchanged pre-rewrite history, while at the planning base each refuses.

#### Dependencies
- Blocked by: IMPL-6
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and every agent in it is delegated. Agents 1 to 3 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at `max`, under `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08`. Within Agent 1 the cards run IMPL-1, IMPL-2, IMPL-3, IMPL-5. Within Agent 3 they run IMPL-6, IMPL-7. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — Agent 1 is one agent because IMPL-1, IMPL-2, IMPL-3 and IMPL-5 all change `tools/evidence_retention.py` and `tests/test_evidence_retention.py`
- Relation forced by: file ownership — Agent 3 is one agent because IMPL-6 and IMPL-7 both change `tools/round_close.py` and `tests/test_round_close_2.py`
- Relation forced by: dependency — IMPL-5 follows IMPL-3 inside Agent 1, because its `sweep` keep pass precedes the removal plan whose items IMPL-3 measures. IMPL-7 follows IMPL-6 inside Agent 3, because IMPL-7's consumer reading needs both repairs
- **Agent 1 — Workstream A: Retention classification cost and borrowed sources** — IMPL-1, IMPL-2, IMPL-3, IMPL-5 — files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: Wrap-up classifies twice** — IMPL-4 — files: `session-wrap-up/SKILL.md`, `tests/test_lightweight_contract.py` — complexity: S — reasoning: economy
- **Agent 3 — Workstream C: Resume order and the replaced head's guide** — IMPL-6, IMPL-7 — files: `tools/round_close.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_round_close_2.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 7 | M | standard, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method, or a fast module whole; never the whole suite. Concretely:
- IMPL-1, IMPL-2, IMPL-3, IMPL-5: `python3 -m unittest tests.test_evidence_retention`, then each card's reading. IMPL-5 also runs its planning probe.
- IMPL-4: `python3 -m unittest tests.test_lightweight_contract.LightweightContractTests.test_session_wrap_up_sweeps_project_and_legacy_work_roots`, then v40 `CR-04`'s reading with its negative control, `python3 tools/skill_payload_budget.py` and `python3 tools/context_budget_rerecord.py check --root .`.
- IMPL-6: `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_mid_round_observation tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_mid_round_observation_under_another_phase_label`, then the helper's unit-test class in `tests.test_round_close_2`, then v41 `CR-01`'s reading.
- IMPL-7: `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests`, then v41 `CR-02`'s reading.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset).

Runs and integration:
- Records root. This package keeps its runs under its own evidence root, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-v40-20261102`. Provision it with `python3 tools/evidence_retention.py root evidence c21-v40-20261102 --repo /Users/botmateusz/workspaces/claude/claude-skills`. The reason is that the first 16.11.0 cycle's `evidence_retention.py close` marks `c21-20261101` closed, and a run of this package inside it would become prunable with it.
  - Until 16.11.0 is installed, every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-v40-20261102/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08 --cycle-invocation claude-code:a4000c1a-be52-4b1c-ac49-f1bc1d215928 --orchestrator-runtime claude-code`.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - At this package's `cycle_complete`, its own `evidence_retention.py close` marks that root.
- Wave 1. The delegated run `c21-v40-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7` and closed by `close-round 1 c21-v40-w1 --final`. The final integration owner is `orchestrator:integration-final`.
- Context re-record. None is owed, because relation 3 derived no moved value. After the writers are integrated, the integration owner runs `python3 tools/context_budget_rerecord.py check --root .` once. If it prints anything other than `0 files changed`, that is a deviation, recorded and applied as its own commit with `apply --advance-provenance`.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock, with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`.
- Before the verifier. After that gate, with no wave, gate or protected owner in flight, the integration owner takes the two production readings and records both in the implementation report:
  - the dry-sweep timing on IMPL-4's Definition of Done;
  - the consumer reading on IMPL-7's Definition of Done.

  Then the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. `CLAUDE.md`'s current-state lines are updated at the release step, after `CLAUDE.md`'s readers run. The litoralul-flutter session is told that the forward-only route works from 16.11.0.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v40.md`, `docs/audits/pragmatic-review-report-v41.md`
- Scope: `docs/audits/pragmatic-review-report-v40.md#CR-01`, `docs/audits/pragmatic-review-report-v40.md#CR-02`, `docs/audits/pragmatic-review-report-v40.md#CR-03`, `docs/audits/pragmatic-review-report-v40.md#CR-04`, `docs/audits/pragmatic-review-report-v40.md#CR-05`, `docs/audits/pragmatic-review-report-v41.md#CR-01`, `docs/audits/pragmatic-review-report-v41.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `55606b52fba0599680e8937e63b8cb5e59aaad8d` (its `tools/`, `references/` and `tests/` trees equal the baseline `372ffdf1beb1ffc4d487d9709a86728814e591d2`)
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v40-impl-guide-20261102-0915.md`
