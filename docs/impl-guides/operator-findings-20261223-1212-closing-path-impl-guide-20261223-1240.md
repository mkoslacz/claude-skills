# Implementation guide — source-repair P2, wave W1: one state of a cycle on the closing path

**Toolkit version:** 16.13.11
**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md`
**Generated:** 2026-12-23 14:10:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261223-1240.md`
**Acceptance sweep:** none

## Triage notes

The source mints seven findings. The number OP-07 is not used. The `medium` filter selects all seven, and each has at least one card. No row warrants a rejection, a `landed` claim or an operator decision, and no card waits for an answer. The planner read the code at 16.13.10. Every `tools/*.py` and `references/*.py` file that a card changes is byte-identical at the base, 16.13.11 (`8d5489a1e8801adef3f1f8e690ff8483edad7193`), except `tools/wave_driver.py`, where the wrapper that IMPL-11 deletes is unchanged. `docs/plumbrule/repo-conventions.md` does not exist.

| Finding | Cards | What moves | Tier |
|---|---|---|---|
| OP-03 | IMPL-1, IMPL-4, IMPL-9 | `resume`, `progress` and `observe` read one state; a missing writer head is printed | high for IMPL-1: it creates the shared state reader that every other card uses, and the shape of its records is left to the writer |
| OP-04 | IMPL-2 | "complete" is computed by the rules and what is missing has a name | high: the state rules are a state-machine choice without a loud failure |
| OP-05 | IMPL-3 | deleted and rewritten content is found on every reading | high, with IMPL-2 in one agent |
| OP-01 | IMPL-6 | the draft is asked for what the cycle owes; closes v182 `CR-01` and `CR-03` too | standard: rule, call sites and tests are fixed here |
| OP-06 | IMPL-7 | `observe` computes its row | standard: each cell has its source here |
| OP-02 | IMPL-8 | a verification draft is asked for cards, IVs and downgrades | standard: three rules that exist already |
| OP-08 | IMPL-5, IMPL-10, IMPL-11 | one chain reader, no correction commands, fewer statements | standard: the deletions are named |

### Source claims checked against the code

1. **R2 counts findings of root sources only:** a measurement is owed "for every finding of a root source that a card of this cycle's guides cites". The words "of a root source" carry weight. A card may also cite an IV or a finding of a report that is no root, and nothing is owed for those. This cycle is a case: IMPL-6 cites review v182, which is no root.
2. **R13 starts from the first ledger row.** Spent rounds are the larger of the ledger's newest figure and the first row's figure plus the attempts and the named acts. A cycle that carries cost from a predecessor has a first row above zero.
3. **The cover comparison cannot simply go.** `terminal_owner._subject` declares success on the old machine until W2. Without the comparison it could attest a finding that nobody measured. IMPL-6 replaces it by the shared rule.
4. **`read` needs the ledger's path.** The ledger of a standalone Goal is linked from nowhere, so `read(root, draft=None, ledger=None)` takes the one that `--ledger` names. Without it, it finds the live ledger through its `Cycle plan`.
5. **The old machine refuses a wrong previous head too,** in `_attempt_report`, at the first launch after that report was verified. Freeing only the two checks of C-05 would move the dead end by one step. IMPL-10 therefore changes the machine's chain first.
6. **The guard reads the working tree.** A state for a draft check needs HEAD, or the draft would count as committed. IMPL-1 exchanges the uncommitted records; the guard is not edited.
7. **`ledger-init` calls `observe` before the package is committed.** O(0) keeps today's checks (IMPL-7).
8. **"Ledger rows as facts" waits for W2.** Five callers keep `resume_machine`, and it needs `_resume_observations`, `_historical_snapshot`, `_historical_outcome_snapshots` and `_closed_after_stop` (129 statements) to place rows for them. Rewriting that code now for a machine that W2 deletes would cost more than it saves.
9. **`tests/` calls the machine directly in many places.** Those tests keep their expectations until W2. Only what goes through the command line changes.

### Two readers until W2

| Step | Reads after W1 | Asks the old machine |
|---|---|---|
| `resume`, `progress`, `cycle_complete` | `cycle_fold` | only for a next command (below) |
| `observe` from O(1) on | `cycle_fold` | no |
| `observe` for O(0) inside `ledger-init` | today's first-row checks | no |
| `preflight`, `report`, the staged report reader | `cycle_fold.refusals` | no |
| the staged gate of a target-IV replan guide (`prospective_replan_errors`) | the shared chain | yes |
| `repair-preflight`, `prepare`, `plan-admission`, the attempt check of a final close (`repair_preflight`, `_oracle_dispatch_reading`, `oracle_attempt_errors`) | the shared chain | yes |
| the first dispatch of a replan (`inner_redispatch.admit`) | the shared chain | yes |
| `launch-outcome` with an accounting file (`_validate_outcome_observation`) | the shared chain | yes |
| the terminal owner (`terminal_owner._subject`) | the shared chain | yes |

How the two are kept from giving different answers:

1. **Same inputs.** One chain reader (IMPL-10), one guard analysis, one admission call (`validate_record_bytes`), one budget reader (`_resume_budget`), one measurement rule (IMPL-6).
2. **One direction.** The old machine may refuse a history that the fold reads. It may never return another state for a history that both read. `SameStateTests` in `tests/test_cycle_fold.py` runs both over the histories of the OP-03 and OP-04 readings, a target-IV replan, an EFF replan, a repair, a re-measurement, a resumption act, a raised budget, a reader adjudication and the waiting card of IMPL-2. It compares `verified`, `dirty`, `open_target_ivs`, `open_historical_ivs`, `open_below_floor_ivs`, `spent_rounds`, `round_bound`, `verification_head` and, from IMPL-10 on, `guide_chain`. A difference is a defect of the fold, never a reason to change the machine.
3. **One named exception:** a stop. The machine counts two quiet rows as a stall even when nothing is open (R14), so `stop_reason`, `phase` and `next_attempt` are not compared.
4. **One voice for "complete".** `resume_machine` no longer returns `cycle_complete` (IMPL-2).
5. **Rows stay placeable.** `observe` writes only rows that the machine can place (IMPL-7).

### Next steps while two readers exist

`resume` may read a cycle whose next launch the old machine refuses. It must then not name that launch. One function in `tools/round_close.py`, `_launch_refusal`, asks the check that guards the step, with the inputs `resume` was given, and returns its refusal or nothing:

| Next step | The check it asks | Old replay |
|---|---|---|
| repair on the same guide, or the first attempt of a committed replan guide | `round_evidence.repair_preflight`, with the cards of the step and `recheck_readers=False` | one |
| a target-IV or EFF replan (`/impl-guide …`) | `round_close.replay_chain` at the head, which must return without a stop | one |
| the launch of a closing outcome | `wave_driver._validate_outcome_observation` | none, or one when `--outcome-accounting` is passed |
| a new ledger row (`observe`) | nothing: `observe` reads the fold | none |
| complete, settled, stopped, bound spent, contradictions | nothing is due | none |

**Cost of one `resume`.** At most one old replay, and only when a launch is due and the newest row already describes the state. Over 67 recorded `resume` runs on copies the old replay took 10 s in the middle and 98 s at worst. Today every `resume` pays it. `progress` and `observe` never ask, and print no launch command. A refusal of any kind, a crash of the old check included, means: no command. The function is about 16 statements and goes with the machine in W2.

**A card that waits for the operator** stays as it is: W2 owns that repair (review v180). W1 neither reads the `**Decision needed:**` line nor admits its attempt. It only makes the state readable: `resume` prints it, `observe` writes its row, and no command is printed that the launch refuses.

### Commands and keys that must not move

**Keys of `resume`.** All present keys stay, with name and type: `schema`, `guide`, `phase`, `stop_reason`, `verification_head`, `guide_chain`, `verified`, `dirty`, `repair_selection`, `repair_invocation`, `open_target_ivs`, `open_below_floor_ivs`, `open_historical_ivs`, `historical_iv_copies`, `closed_after_stop`, `outcome_pending`, `effect_pending`, `replayed_outcomes`, `outcome_evidence_paths`, `outcome_accounting`, `unadmitted_writer`, `global_gate_resumptions`, `recovery_feedback_is_semantic_verification`, `ledger_iteration`, `raw_ledger_iteration`, `next_observation_iteration`, `open_set_digest`, `open_set_cardinality`, `historical_rounds`, `completed_current_rounds`, `ledger_observed_spent_rounds`, `spent_rounds`, `round_bound`, `stall_window`, `budget_amendments`, `budget_state`, `next_attempt`, `open_counts`, `open_outside_cycle`, `cycle_complete`, `next_action`, `launch_admitted`. New: `owed`, `contradictions`, `gaps`.

| Reader outside the module | What it reads |
|---|---|
| `tools/evidence_retention.py` `close` | `schema`, `cycle_complete`, `guide`, `guide_chain[].guide` |
| the Goal evaluator (`references/goal-loop.md`) | the exact text `"cycle_complete":true` |
| `review-cycle/SKILL.md`, `references/review-cycle-scheduling.md`, `references/measurement-corrections.md` | `budget_amendments`, `round_bound`, `stall_window`, `next_attempt`, `stop_reason`, `repair_selection` |
| `tools/terminal_owner.py`, `tools/terminal_recovery.py`, `tools/round_evidence.py` | the summary of `resume_machine`, which keeps its keys except `cycle_complete` |
| delivery and chain tests under `tests/` | `phase`, `dirty`, `open_target_ivs`, `spent_rounds`, `next_action` and others; 38 of the 42 names stand in a test |

**Command forms of running cycles.** Each is accepted after W1, and one test runs each through `main`:

| Command | Forms |
|---|---|
| `resume` | `--root --guide --verification --ledger`; with `--outcome` once per root; with `--outcome-accounting`; with `--budget-amendment`, repeated; with `--global-gate-resumption`, also after `--verification none` |
| `observe` | `--root --ledger --iter --delivery-round --phase --guide --round-cost --gate --terminator --previous` with `--progress` or `--progress-render` (and `--guide-path`), each with and without `--target-subset`, `--outcome`, `--outcome-accounting`, `--budget-amendment`, `--global-gate-resumption` |
| `progress` | `--root --guide`, with and without `--json` |

What happens to a typed value: a value that differs from the state is reported on stderr and not used. A path that HEAD does not hold is an input error. `--outcome-accounting` is returned under its key and judged where it is used, by `launch-outcome` and `repair-preflight`. A budget approval and a resumption act still act only when they are named.

**The one exception** is `correct-head` and `correct-source` (IMPL-10). A running cycle that was told to use one of them runs its `resume` or `/impl-verify` again instead; the report it wanted to correct is accepted. The release notes say so.

### The one Git read

R11, R12 and R2's order share one reading inside `read`:

- **One `git log`** from HEAD with `--full-history --topo-order --reverse --raw --no-abbrev -z` and the commit and its parents, over the two artifact roots, `docs/cycle-state/`, `docs/plumbrule/cycle-state/` and the ledger's own path. `--full-history` is needed: without it Git leaves out a branch whose change a merge dropped. Rename detection stays off.
- It gives for every path its versions as blob names, the commit that first added it and the last one that removed it.
- **Lost content:** a path identity (`lifecycle_paths` folds the two roots) that an earlier commit held as an active document, that HEAD does not hold, and whose last blob HEAD does not hold under another name. The blob comparison follows an exact move without rename detection.
- **One `git cat-file --batch`** then reads the blobs of documents with more than one version, of lost documents, and all versions of the ledger and the stage table. A document with one version needs nothing.
- **First active version:** the first blob, in that order, that the guard parses as active. Its record is compared with HEAD's record, field by field, with IMPL-1's record function.
- **First commits** for R2 come from the same log. Only a rejected finding without a measurement costs one `merge-base`.
- A shallow clone is refused before the reading, by name.

### Statements and bytes

AST statements in `tools/*.py` and `references/*.py`, estimated by the planner. At the base they are 47,355 in all and 7,282 in the replay files. Deletions are counted; new code is a guess from the design's probe and its census. New code usually comes out larger than planned.

| Card | Estimate | Range | What it is |
|---|---:|---|---|
| IMPL-1 | +330 | +280 to +430 | the reading half of the fold with the chain reader |
| IMPL-2 | +66 | +50 to +100 | the rules of "complete", and 16 for `_launch_refusal` |
| IMPL-3 | +60 | +45 to +90 | the history reading |
| IMPL-4 | −205 | −225 to −170 | `_progress_chain` (158) and arithmetic go |
| IMPL-5 | −485 | −492 to −470 | gross 492 in the phase contract |
| IMPL-6 | +15 | +0 to +35 | `refusals` for an outcome; the cover code goes |
| IMPL-7 | −65 | −85 to −40 | the prospective mode and three helpers go |
| IMPL-8 | +20 | +10 to +35 | `refusals` for a verification; `verification_fork_errors` (16) goes |
| IMPL-9 | +8 | +6 to +14 | one question and one line |
| IMPL-10 | −280 | −310 to −230 | eight chain builders (237), two commands (66) and their parsers go |
| IMPL-11 | −145 | −160 to −115 | gross 190, with replacements |
| **Wave 1** | **−234** | −342 to −20 | |
| **Wave 2** | **−30** | −75 to +30 | |
| **Wave 3** | **−417** | −464 to −331 | |
| **W1** | **−681** | plan with −450 to −700 | the lower half of the source's 420 to 700 is what "ledger rows as facts" leaves |

**The code cap** is 4,420,000 B (`tools/skill_payload_budget.py`, `ORCHESTRATION_CODE_CAP_BYTES`). The base holds 4,399,344 B, so 20,656 B are free.

Deletions that make room: IMPL-5 takes about 57,000 B out in wave 1, IMPL-4 about 15,000 B. The fold needs about 42,000 B. So wave 1 ends about 30,000 B below its start, wave 2 stays level, and wave 3 takes out about 40,000 B more. **IMPL-5 must close in the same wave as IMPL-1**; this holds too if P1 (+6,300 B) or the held-card repair lands first. Agent 1's own worktree can read about 6,000 B over the cap before the integration joins it with Agent 2's deletion. That is expected: the reading of record is the integrated head, and Agent 1 does not run `tools/skill_payload_budget.py`.

### Tests that change

Counted by a static trace of the test sources and by reading, not by a run. The writer's report holds the final list. A test whose subject is a refusal of committed history changes to "owed" (exit 0) or "contradiction" (exit 1, state printed). None is deleted without the rule that replaces it.

**Deleted tests** are the riskiest part of this wave. For every test that a card deletes, its writer answers one question: which named rule or remaining test would fail now if this behaviour broke? The implementation report holds the list under `## Deviations from plan`, in `### Deleted tests`: test, card, answer. A test for which nobody can name one stands by name in `### Deleted tests without an answer`; it is never dropped in silence. The verifier samples the answers of each card with the existing rule of `impl-verify/SKILL.md` for the falsifiability sample: of `A` answers it takes `S = ceil(sqrt(A))`, never fewer than 1 while `A > 0` (7 of about 43 for IMPL-5, 4 of about 14 for IMPL-10). For each one it breaks the behaviour in a managed probe and sees whether the named test fails, or for a named rule the test of that rule. An answer whose test stays green is a finding.

| Card | Tests | Where | New expectation |
|---|---:|---|---|
| IMPL-1 | 70 | `test_round_close_2` 23 (`LandedTargetIVResumeTests` 11, `ChainHeadCorrectionTests` 7, `RoundCloseReplanResumeTests` 3, `LegacySupersessionTests` 2), `test_round_close_effect_branch` 18, `test_round_close_outcome_resume` 19, `test_resume_closures` 5, `test_source_reports_correction` 2, `test_global_gate_resumption` 2, `test_observation_targets` 1 | An omitted, late or unnamed input: owed or accepted (R2, R7). A fork, a foreign package, a reused run id: contradiction (R7, R8, R10). An uncommitted decision: not read |
| IMPL-2 | 8 | `test_round_close_2` 6 (`ReplanSourceDecisionAfterStallTests` 3, `RoundCloseReplanResumeTests` 3), `test_resume_closures` 2 | A stop is a state (R14); what follows it is read |
| IMPL-3 | 10 | `test_round_close_2` 6, `test_round_close_outcome_resume` 3, `test_resume_closures` 1 | Rewritten row, snapshot or decision: contradiction (R11, R12). A shallow clone stays refused |
| IMPL-4 | 14 | `test_round_close` `RoundCloseProgressTests` 11, `test_round_close_2` 3 | Fork, cycle and foreign report: contradiction and exit 1. The order by file-name stamp goes (R8, R10) |
| IMPL-5 | 59 | `test_review_cycle_phase_contract` | About 43 go with the dead form they test; the card names the route that replaces each form. About 16 keep their subject with another builder |
| IMPL-6 | 3 + 2 new | `test_round_close_outcome_resume` 1 text test, `test_terminal_effect_branch` 1, `test_launch_outcome_routes` 1; `DecidedInCycleClosingTests` 2 new | The machine refuses with the rule's words; each refusal gets a draft half |
| IMPL-7 | 32 | `test_observation_targets` 12, `test_round_close_2` 8, `test_global_gate_resumption` 5, `test_round_close` 3, `test_resume_closures` 1, `test_round_close_outcome_resume` 1, `test_consumer_chain_e2e` 1, `test_global_gate_floor_chain_e2e` 1 | A mistyped value is reported and not used; the computed cell is asserted |
| IMPL-8 | 5 | `test_round_close_2` 3 (forks), `test_report_preflight` 2 | The same refusal from `refusals` (R10) |
| IMPL-9 | 0 | new tests only | |
| IMPL-10 | 39 | `test_round_close_2` 24 (`ChainHeadCorrectionTests` 19, `RetriedPreAdmissionBlockTests` 3, `AttemptIdentityRoutingTests` 2), `test_source_reports_correction` 3 and its end-to-end module 2, `test_round_close_effect_branch` 2, `test_context_packet` 2, `test_implementation_authorship` 2, `test_report_preflight` 2, `test_measurement_corrections` 1, `test_terminal_owner_2` 1 fixture | A committed wrong head or `Source reports` is accepted and followed. About 14 go with the two commands |
| IMPL-11 | 14 | `test_observation_zero` 4, `test_review_cycle_phase_contract` 4, `test_launch_preconditions` 3, `test_round_close` 1, `test_round_close_2` 1, `test_round_evidence` 1 | The analysis is asked instead of printed text; the role comes from content |

### Functions W1 changes in the four files P1 also changes

None of them is a function that P1 changes (`fc7a2654`).

| File | Functions | Card |
|---|---|---|
| `tools/lifecycle_gate_dispatch.py` | none | — |
| `tools/report_preflight.py` | `draft_errors`; `verification_fork_errors` (deleted); `implementation_readiness_errors`, `chain_head_errors`, `source_reports_errors`; the call of `committed_supersession` in `draft_errors` | IMPL-6, IMPL-8; IMPL-10; IMPL-11 |
| `tools/round_evidence.py` | `_capture_unadmitted`, its one call of the chain reader | IMPL-4 |
| `tools/wave_driver.py` | `_gap_commits_admitted`, deleted; it has no caller | IMPL-11 |

`_launch_refusal` calls `round_evidence.repair_preflight` and `wave_driver._validate_outcome_observation` and changes neither.

### Prior cycles and scope

- Closing cover (OP-01): reviews v53, v103, v124, v178 and v182. Each named finding closed, by a verified card or a `landed` row. Converged; the subject came back as a new shape each time, which is why the source asks for one rule.
- Replay, rows and targets (OP-03, OP-04, OP-06): reviews v117, v118, v122, v123, v126, v154, v155, v162, v165, v170 and v181. Closed. Converged.
- Previous head and `Source reports` (OP-02, OP-08): `c2d4cb01`, v150, v158, v159. Closed. Converged.
- Rewritten and lost data (OP-05): no earlier cycle.

The attempted count is zero for every subject, so the convergence gate does not fire. Every earlier cycle changed `tools/` or `tests/`, so there is no paperwork run.

**Open findings W1 leaves alone** (`finding_guard.py open` at the base: 82 open, 80 of them not carded here):

- `docs/audits/pragmatic-review-report-v181.md#CR-05`, the eight private table readers: wave W3. W1 adds no ninth.
- `docs/audits/pragmatic-review-report-v167.md#CR-01` to `#CR-12`: repairs of the first four are in the tree (`5c7bd5fd`, `5c8b15e6`) but no row closes them. IMPL-11 deletes the reader that the repair of `CR-01` added. Closing the rows is bookkeeping for the coordinator, not for this guide.
- `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md` (6), the guardian and outcome findings of older cycles, and the low rows: legacy integrity.
- Review v180 (a card that waits for the operator) is not on `main`: wave W2.
- `finding_guard.py` `open`, `check`, `cards` and `closed` over one malformed document: wave W3.

### Shared controls

Work only on `claude/p2-w1-closing-path-20261223` in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p2-w1-closing-path`; writers work in the worktree their brief names. Run every toolkit command and gate as `tools/plumbrule-env <command>`. Guardian is off. Writers launch only through `tools/wave_driver.py prepare` and the Workflow tool, as native Claude writers.

Writers run targeted tests only, one module or class at a time, through `tools/writer_checks.py`. The host is loaded. The full gate runs at the final close.

No card edits `version.txt`, `CHANGELOG.md` or the `- Version:` line of `CLAUDE.md`. None merges, tags, pushes, releases or runs `./install.sh`. No consumer content enters the repository; fixtures are synthetic.

**W1 does not touch** where or when a final close writes ledger rows (reviews v187 and v188), the full re-audit, the plan dry run, the terminal attestation, a budget approval that acts without being named, or a missing writer base commit.

**No new exemption list, date gate, version comparison or tolerance branch.** An old spelling that is grammar stays an alternative in the one reader. If a rule turns a lawful history bad, stop and report it; do not add a condition.

### Hazards for the writers

1. **The readings are part of the contract.** They use `OutcomeResumeFixture` with `cli`, `observation`, `draft_text`, `closing_outcome_text`, `drive`, `git`, `REPORT` and `decision_report`. Keep the names and what they return.
2. **`validate_record_bytes` is patched on `tools.round_close`** by the replan, gate and effect fixtures. `cycle_fold` must look it up there at call time, or those fixtures, which carry no real admission, turn into contradictions.
3. **Two copies of one module.** `python3 tools/round_close.py` runs it as `__main__`, and `tools.round_close` is a second import with its own module state. Pass facts as arguments; keep no result in a module variable that the other copy must see.
4. **Censuses read names.** A function in `tools/cycle_fold.py` whose name contains `attempt`, `dispatch`, `successor`, `superseded` or `reservation` needs an entry in `tests/test_attempt_identity_census.py`, which Agent 2 owns in wave 1. Choose other names. Read files and history through `lifecycle_paths`, or `tests/test_lifecycle_path_census.py` lists the site.
5. **Wave 1 has two agents.** `tests/test_attempt_identity_census.py`, `CLAUDE.md` and the phase documents belong to Agent 2; `review-cycle/SKILL.md`, `references/continuous-mode.md` and everything in `tools/` to Agent 1.
6. **A new test that lists reports through Git** is read by `ReceiptRoleCensusTests` in `tests/test_round_evidence.py`. Build its history in a temporary repository through the shared fixture; do not add an exemption entry.
7. **No prose pins.** Compare exit statuses, keys and refs. A test that calls `read_text` and then looks for a literal is refused by the prose census.
8. **Speed.** `test_round_close*.py`, `test_resume_closures.py` and the effect module took about 652 s of module time in the gate of 16.13.11. Prefer one prepared history for several assertions over one history each.
9. **Bytes of the skills.** At the base `review-cycle/SKILL.md` has 551 B and `impl-verify/SKILL.md` 516 B left under the target. Replace sentences.

## Cards

### IMPL-1: one module reads the documents and folds one state, and `resume` prints it

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03`
**Severity/Priority:** critical
**Workstream:** A — one state of a cycle
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_round_close 116.4 s, tests.test_round_close_2 230.5 s, tests.test_round_close_effect_branch 148.8 s, tests.test_round_close_outcome_resume 79.8 s, tests.test_resume_closures 76.5 s, tests.test_global_gate_resumption 80.8 s

#### Context

The path is `round_close.py resume` → `resume` → `resume_machine` → `DeliveryPhaseMachine`. **Cause:** history is replayed through a machine built to admit new events, and the set of open findings is derived twice, once by the guard from the documents and once from those events. The first difference stops the command.

**Owner after the repair:** `tools/cycle_fold.py`. `resume_machine` stays for the launches named in `### Two readers until W2` and nothing else. No existing module can hold this: `tools/round_close.py` is the caller of the reader, and the phase contract admits events and may not read files.

#### Reading at guide time

The reading runs the shipped `resume` on small histories. This card and IMPL-2 bring its `histories` half to the target. Its `writer commits` half is IMPL-9's.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03` — Read how: `python3 -c "import json,tempfile;from tests.test_round_close_outcome_resume import *;O=OutcomeResumeFixture;q,b,l=chr(96),chr(124),chr(10);N=lambda s=lambda f,p,t:t,**k:type('X',(O,),{'write':lambda f,p,t:O.write(f,p,s(f,p,t)),**k})(Path(tempfile.mkdtemp()).resolve(),with_closing=False);W=lambda f,p,t:(f.write(p,t),f.commit(),f)[2];C=lambda f,t=0:W(W(f,f.outcome,f.closing_outcome_text(achieved=True)),f.second_outcome,t or f.closing_outcome_text(second=True));S=lambda f,o=1:(lambda r:(r[0],json.loads(r[1] or '{}')))(f.cli(accounting=False,outcomes=[f.outcome,f.second_outcome][:2*o]));V=lambda f:(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(f));sq=lambda f:(git(f.root,'reset','-q','--soft',f.base),f.commit(),f)[2];bad=lambda f,p,t:t.replace(q+'none'+q,q+f.sources[0]+q,1) if p==f.impl else t;dirty=N(lambda f,p,t:t.replace('#IMPL-2'+q+' '+b+' verified','#IMPL-2'+q+' '+b+' partial') if p==f.verification else t,observation=lambda f,n,d,o,x:O.observation(f,n,d,*((o,x) if n==0 else ({f.refs[1]},{f.refs[0]}))));ren=lambda f,t:t.replace('first-guide','other-guide').replace(b+' partial '+b,b+' verified '+b).replace(json.dumps('verification'),json.dumps('other'));first=(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(dirty,0));[O.write(dirty,ren(dirty,p),ren(dirty,(dirty.root/p).read_text())) for p in (dirty.goal,dirty.guide,dirty.impl,dirty.verification)];dirty.commit();tree=lambda f,c,*p:git(f.root,'commit-tree',c+'^{tree}',*p,'-m','w');put=lambda f,t,base,head,top,lose:(lambda old,_:(lambda r:([(f.root/'.git/objects'/x[:2]/x[2:]).unlink() for x in lose],t.replace(old,canonical_json({**r,'direct_launch_receipt':{**r['direct_launch_receipt'],'expected_base':top},'admitted_writer_rows':[{**r['admitted_writer_rows'][0],'final_head':head,'terminal_receipt':{'actual_changed_paths':['src/product.py'],'cards':[],'collector_status':'normal','expected_base':base,'final_head':head,'owner':'fixture-writer','schema':'worker-terminal-receipt-v1','terminal_state':'complete','workspace_closeout':'clean'}}]})+l))[1])(json.loads(old)))(*report_preflight.admission_payload(t));land=lambda f:(O.write(f,'src/product.py','x = 1'),git(f.root,'add','src/product.py'),git(f.root,'commit','-qm','product'),git(f.root,'rev-parse','HEAD'))[3];case={'present':lambda f,t,top,h:put(f,t,f.base,h,top,[]),'head':lambda f,t,top,h:put(f,t,f.base,h,top,[h]),'base':lambda f,t,top,h:(lambda b0:put(f,t,b0,tree(f,top,'-p',b0),top,[b0]))(tree(f,f.base)),'other':lambda f,t,top,h:put(f,t,f.base,tree(f,f.base,'-p',f.base),top,[])};G=lambda k:(lambda s,j:[s,j.get('cycle_complete') is True,len(j.get('gaps',[]))])(*S(C(N(lambda f,p,t:t if p!=f.verification else (lambda top:case[k](f,t,top,tree(f,top,'-p',f.base)))(land(f))))));print({'histories':{'plain history':V(C(N())),'one squash commit':V(sq(C(N()))),'attempt names a wrong feedback report':V(C(N(bad))),'an unrelated old report is malformed':V(W(C(N()),'docs/audits/old.md',REPORT.format(name='old.md').replace('- Scope: '+q+'OP-01','- Scope: '+q+'OP-02'))),'outcome read nothing':V((lambda f:C(f,f.closing_outcome_text(second=True).replace(b+' achieved '+b,b+' not read '+b)))(N())),'outcomes not named':(lambda s,j:[s,j['cycle_complete'],0])(*S(C(N()),0)),'dirty card':first,'dirty card, another cycle closed its finding':(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(dirty,0))},'writer commits':{'all present':G('present'),'head does not exist':G('head'),'base does not exist':G('base'),'head exists and does not match':G('other')}})"` — from the toolkit root

Value at emission: `{'histories': {'plain history': [0, True, 0], 'one squash commit': [1, None, 0], 'attempt names a wrong feedback report': [1, None, 0], 'an unrelated old report is malformed': [1, None, 0], 'outcome read nothing': [1, None, 0], 'outcomes not named': [0, False, 0], 'dirty card': [0, False, 1], 'dirty card, another cycle closed its finding': [1, None, 0]}, 'writer commits': {'all present': [0, True, 0], 'head does not exist': [0, True, 0], 'base does not exist': [1, False, 0], 'head exists and does not match': [1, False, 0]}}` at `8d5489a1`; target: `{'histories': {'plain history': [0, True, 0], 'one squash commit': [0, True, 0], 'attempt names a wrong feedback report': [0, True, 0], 'an unrelated old report is malformed': [0, True, 0], 'outcome read nothing': [0, False, 0], 'outcomes not named': [0, True, 0], 'dirty card': [0, False, 1], 'dirty card, another cycle closed its finding': [0, False, 1]}, 'writer commits': {'all present': [0, True, 0], 'head does not exist': [0, True, 1], 'base does not exist': [1, False, 0], 'head exists and does not match': [1, False, 0]}}`

#### What to do

1. Create `tools/cycle_fold.py` with `read(root, draft=None, ledger=None)` and `fold(facts, goal)`. Both are pure over Git and files, store nothing and never raise because of what a document says. `refusals` follows in IMPL-6. The module imports `tools.round_close`; `round_close` imports it inside the functions that need it, never at module level.
2. **`read` returns HEAD, not the working tree.** `finding_guard.analyze(root)` parses the working tree. Take its result and exchange every artifact whose bytes are not HEAD's for HEAD's parse, or drop it when HEAD does not hold it. `references/finding_guard.py` is not edited. An uncommitted report then changes no state, and `resume` works beside one, as today.
3. **One typed record per document:** role from its content (cards, `## Card results`, `## Card verification`, `Mode: closing`), never from its name; package fields; Source links; previous head; the commit it measured; the superseded report; findings with severity; card outcomes; carried and resolved IVs; decisions; global checks; measurements; the admission. Read tables with the guard's row reader and links with `source_field`, `_report_guide_links`, `_previous_head`, `_named_attempts`. An inactive document, or one with `errors`, is a record with its reason and the paths and rows that can still be seen.
4. **The chain has one reader, and it is here.** For one package: its guides in replan order, each guide's verifications by their previous heads, each implementation report as one attempt per guide and feedback (through `tools/attempt_identity.py`), and every report that is unplaced, forked or linked elsewhere as a named fact. The feedback of an attempt is the previous head of the verification that names it; the report's own cell counts only while no verification names it. Committed `## Superseded report` successors, `Source reports` restatements and `pre-admission-blocked-v1` reports are read as chain facts: the original stays the link, and a blocked report is a verification without outcomes. A reader adjudication (a `## Verification moment` and findings, but no card rows) has no place in the chain; only its findings count. IMPL-4 and IMPL-10 give this reader to `progress`, the draft checks and the old machine.
5. **The state** (`fold`): guide chain, head, verified and dirty cards, open target refs, refs below the floor, spent rounds (R13, with the first ledger row's figure as the base), bound and stall window through `_resume_budget`, outcomes, and `contradictions` (R7 to R10). Open and closed come from the guard's `open_findings` and `decided`. Ask the admission through `round_close.validate_record_bytes` in the committed-report context, looked up at call time.
6. `resume` calls `read` and `fold`. Exit 0 when work is owed; exit 1 for contradictions and for the changed or lost content of IMPL-3, all of them listed in one run, with the state on stdout in both cases. `### Commands and keys that must not move` fixes the JSON keys, the accepted options and what happens to a typed value that differs. What must be named today still must be: a budget approval, and a resumption act that no report names. A committed one that nobody named is listed and does not act.
7. A shallow clone, a path that HEAD does not hold and an unreadable input file are input errors, as today: exit 1, no state.
8. Add `SameStateTests` (`### Two readers until W2`, point 2) and give `resume` its new class in `tests/test_admission_parity_census.py`.

Reuse: `_head_texts`, `source_field`, `_package_identity`, `_resume_package_tuple`, `_resume_budget`, `validate_record_bytes`, `attempt_identity.report_identity`, `inner_redispatch.cycle_ledgers`; `search` for a module that folds documents without refusing → none

#### Scope

- Files: `tools/round_close.py`, `review-cycle/SKILL.md`, `references/continuous-mode.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_resume_closures.py`, `tests/test_global_gate_resumption.py`, `tests/test_observation_targets.py`, `tests/test_observation_zero.py`, `tests/test_source_reports_correction.py`, `tests/test_source_field_census.py`, `tests/test_admission_parity_census.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/test_continuous_mode_contract.py`
- New files: `tools/cycle_fold.py`, `tests/test_cycle_fold.py`
- Omitted on purpose: `tools/worker_terminal_record.py`, which the finding's Area names too; IMPL-9 owns the printed gap
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The eight `histories` of the OP-03 reading print their target at the end of this agent's sequence (IMPL-2 supplies `cycle_complete`). The four `writer commits` still print the value at emission.
- [ ] judgment: **Invariant test:** no committed synthetic history makes `read` or `fold` raise. The test feeds every shape of the OP-03 and OP-04 readings, one malformed report, one inactive report and one unreadable file name.
- [ ] judgment: One `resume` run over a history with two contradictions lists both, prints the state and exits 1.
- [ ] judgment: **The reader adjudication.** Two synthetic histories hold a report with a `## Verification moment` and a finding but no card rows. Its Source starts with the current guide, and its `Impl guide` is an earlier one: a guide of the same package in one history, of another package in the other (`build_replan_history` in `tests/test_round_close.py` already builds the second). In both, the chain end stays the same (R10), the report is not unread (R9) and `contradictions` is empty: R8 judges card rows, and there are none. Its finding is open or closed as `finding_guard.open_findings` says, and an open one stands in `open_historical_ivs`.
- [ ] judgment: `SameStateTests` passes over the histories named in `### Two readers until W2`.
- [ ] judgment: `resume` prints every key of the key table with its present type, plus `owed`, `contradictions` and `gaps`. The test compares the key set, not a text.
- [ ] judgment: Every command form of the form table is accepted. The test runs each one through `main`.
- [ ] judgment: With an uncommitted verification at its final path the state equals the state without it.
- [ ] judgment: The 70 tests of the row IMPL-1 in `### Tests that change` have a new expectation or are named in the report with the rule that replaces them. Tests that call `resume_machine` directly are unchanged.
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).
- [ ] judgment: In one pass, the modules of the Scope and `tests.test_attempt_identity_census`, `tests.test_lifecycle_path_census` and `tests.test_evidence_retention` pass.

#### Edge cases

- A `--verification` that is not the chain's end prints the state of the real end and one line on stderr that names both.
- An unrelated malformed report changes no state; the same report with a row that names a card of this package is a contradiction (R9).
- Two verifications of one implementation report are one attempt.
- A cycle whose ledger retains no snapshot reads like any other.

#### Test scenarios

- **Unit:** `fold` returns the same state for a history and for its squash into one commit.
- **Integration:** `resume` through the real command line prints `dirty` with one card for a verification with a partial card, and the same after another cycle closed that card's finding.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-10

### IMPL-2: "complete" means that nothing is missing, and what is missing has a name

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-04`
**Severity/Priority:** critical
**Workstream:** A — one state of a cycle
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_round_close_2 230.5 s, tests.test_resume_closures 76.5 s, tests.test_continuous_mode_contract 1.6 s, tests.test_skill_behaviour 20.9 s

#### Context

`resume_machine` computes `cycle_complete` from what the machine happened to track. The written success rule, no open finding of the source reports at or above the floor, stands in `review-cycle/SKILL.md` and `references/continuous-mode.md` R10 and in no tool. Two histories therefore read complete and are not, one finished history reads as a stall, and seven more are kept back only by refusals that IMPL-1 removes.

**Owner after the repair:** `fold`, by the definition of "complete" in the source's `## Binding rules`. **Deleted:** `cycle_complete` in `resume_machine`, its condition and its key, so that only one place can say it.

#### Reading at guide time

The reading prints `cycle_complete` for thirteen histories.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-04` — Read how: `python3 -c "import json,tempfile;from tests.test_round_close_outcome_resume import *;O=OutcomeResumeFixture;q,b,l=chr(96),chr(124),chr(10);N=lambda s=lambda f,p,t:t,**k:type('X',(O,),{'write':lambda f,p,t:O.write(f,p,s(f,p,t)),**k})(Path(tempfile.mkdtemp()).resolve(),with_closing=False);U=lambda t,a,c:l.join(x+(l+x.replace(a,c))*(x[:1]==b and x!=x.replace(a,c)) for x in t.split(l));W=lambda f,p,t:(f.write(p,t),f.commit(),f)[2];C=lambda f,t=0:W(W(f,f.outcome,f.closing_outcome_text(achieved=True)),f.second_outcome,t or f.closing_outcome_text(second=True));S=lambda f,o=1:(lambda r:(r[0],json.loads(r[1] or '{}')))(f.cli(accounting=False,outcomes=[f.outcome,f.second_outcome][:2*o]));K=lambda f,n:f.guide+'#IMPL-'+n+q+' '+b+' verified';m=l+'## Card verification'+l;t3=lambda *c:b+b.join(' '+x+' ' for x in c)+b+l;V=lambda f:(lambda s,j:j.get('cycle_complete'))(*S(f));fail=lambda f,t:t.replace(K(f,'1'),K(f,'1').replace('verified','failed'));iv=lambda f,t:t.replace(m,l+'## Findings'+l+t3('ID','Type','Severity','Source','Location','Problem','Recommendation')+t3(*['---']*7)+t3('IV-01','Gap','low',q+f.guide+'#IMPL-1'+q,'src/a.py','broken again. Reach: all; trigger: any; evidence: fixture','repair')+m).replace('- Scope: ','- Scope: IV-01, ');X=lambda f,e,p='none':W(f,'docs/impl-guides/first-guide-verify-report-20260101-1400.md',e(f,(f.root/f.verification).read_text().replace(f.admission('verification'),f.admission('second')).replace('head:** '+q+p,'head:** '+q+f.verification).replace(f.impl+q+', '+q+p,f.impl+q+', '+q+f.verification)));two=lambda w:(lambda f,p,t:U(t,'OP-01','OP-02').replace('OP-02 '+b+' medium','OP-02 '+b+' '+w).replace('- Scope: '+q+'OP-01'+q,'- Scope: '+q+'OP-01'+q+', '+q+'OP-02'+q) if p==f.sources[0] else t);seen={'backlog':property(lambda f:(f.sources[0]+'#OP-02',))};dirty=N(lambda f,p,t:t.replace(K(f,'2'),K(f,'2').replace('verified','partial')) if p==f.verification else t,observation=lambda f,n,d,o,x:O.observation(f,n,d,*((o,x) if n==0 else ({f.refs[1]},{f.refs[0]}))));other=lambda f,t:t.replace('**Source:** '+q+f.guide,'**Source:** '+q+'docs/impl-guides/x.md').replace('doc:** '+q+f.goal,'doc:** '+q+'docs/impl-guides/x-goal.md').replace(K(f,'2').replace('verified','partial'),K(f,'2'));nolinks=lambda f,t:l.join(x for x in iv(f,fail(f,t)).split(l) if not {x[:9],x[:11],x[:11]}.intersection({'**Source:','**Goal doc:','**Previous '}));gate=lambda f,n,d,o,x:(O.observation(f,n,d,o,x),n==1 and (f.ledger.write_text(f.ledger.read_text().replace(f.rows[1],f.rows[1].replace('none '+b+' none','none '+b+' operator gate'))),f.rows.__setitem__(1,f.rows[1].replace('none '+b+' none','none '+b+' operator gate'))));more=lambda f,*n:([(f.observation(i,1,set(),set()),f.commit()) for i in n],f)[1];print({'nothing missing':V(C(N())),'two more rows after everything closed':V(more(C(N()),2,3)),'stop answered by a later row':V(more(C(N(observation=gate)),2)),'stop in the newest row':V(C(N(observation=gate))),'finding below the floor, no card':V(C(N(two('low'),**seen))),'finding at the floor, no card':V(C(N(two('medium'),**seen))),'head has a failed global check':V(C(N(lambda f,p,t:t.replace('full regression '+b+' PASS','full regression '+b+' FAIL').replace('exit 0; tests 2/2','exit 1; tests 1/2') if p==f.verification else t))),'verified card fails again, low IV':V(X(C(N()),lambda f,t:iv(f,fail(f,t)))),'verified card fails again, no IV':V(X(C(N()),fail)),'report with foreign links verifies a dirty card':V(X(C(dirty),other,'elsewhere')),'failing report without link fields':V(X(C(N()),nolinks)),'failing report nobody can read':V(X(C(N()),lambda f,t:iv(f,fail(f,t)).replace('- State: '+q+'verified'+q+l,''))),'two chain ends':V(X(C(N()),lambda f,t:t,'elsewhere'))})"` — from the toolkit root

Value at emission: `{'nothing missing': True, 'two more rows after everything closed': False, 'stop answered by a later row': True, 'stop in the newest row': True, 'finding below the floor, no card': True, 'finding at the floor, no card': True, 'head has a failed global check': None, 'verified card fails again, low IV': None, 'verified card fails again, no IV': None, 'report with foreign links verifies a dirty card': None, 'failing report without link fields': None, 'failing report nobody can read': None, 'two chain ends': None}` at `8d5489a1`; target: `nothing missing`, `stop answered by a later row` and `finding below the floor, no card` stay True; `two more rows after everything closed` becomes True; the other nine are False

#### What to do

1. Compute `owed` and `cycle_complete` in `fold` by R1 to R6, R8 to R10, R14 and R15. One function per rule, named after what it decides, so that IMPL-6 and IMPL-8 can ask the same function about a draft.
2. R2 counts a finding **of a root source** that a card of this cycle's guides cites. A card may cite a finding of another report as well (this guide does), and no outcome may measure that one (R1a). The other half of R2 owes a card or a decision for each open finding of the root sources at or above the floor. Findings below the floor are printed and block nothing.
3. Every entry of `owed` names the ref or the check and, in plain words, the fact that is missing. It never contains a command. A card that no verification has measured is owed under that name and is not in `dirty`, which keeps its present meaning. A state that is not complete never has empty `owed`, `contradictions`, `dirty` and open targets together with no stop: that would be a rule that says nothing, and a test asks for it.
4. The stop is R14. Read it from the live ledger only. With a stop in force and nothing owed, `next_action` starts with `settled after a stop` and `cycle_complete` is false.
5. `phase`, `next_action`, `repair_selection`, `repair_invocation` and `next_attempt` follow from the state and keep today's words, because delivery tests and the handovers read them.
6. **No command that the launch check refuses** (`### Next steps while two readers exist`). Add `_launch_refusal` to `tools/round_close.py`. `resume` asks it only when a repair, a replan or an outcome launch is the next step and the newest ledger row already describes the state. On a refusal `repair_invocation` and `next_attempt` are null, and `next_action` holds the refusal without its `Next:` tail and without any command. The function goes with the machine in W2.
7. In `review-cycle/SKILL.md` section 4 and in R10 of `references/continuous-mode.md`, say that `resume` decides this rule and names what is missing. Replace text, do not add: `review-cycle/SKILL.md` has 551 B left under its target.

Reuse: `finding_guard.finding_severity`, `open_findings`, `card_states`; the severity words of `tools/durable_projection.py`; `_repair_invocation`

#### Scope

- Files: `tools/round_close.py`, `review-cycle/SKILL.md`, `references/continuous-mode.md`, `tests/test_round_close_2.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_resume_closures.py`, `tests/test_continuous_mode_contract.py`
- New files: `tools/cycle_fold.py`, `tests/test_cycle_fold.py`
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-04 reading prints its target: three keys stay True, `two more rows after everything closed` becomes True, the other nine are False.
- [ ] judgment: The `histories` of the OP-03 reading print their target together with IMPL-1.
- [ ] judgment: Tests cover the three stop shapes (an answered gate, a raised bound, a lifted stall), each followed by a later row that reads complete; and a real stall whose rows still have targets, which does not.
- [ ] judgment: Tests cover an outcome read at a head that an EFF replan has moved (R3), a carded effect that nobody measured again (owed), and an effect of a retired outcome kind (open, R15).
- [ ] judgment: A cycle whose card cites a finding of a report that is no root is complete without a measurement of it.
- [ ] judgment: A `NOT RUN` in a global check of the head is owed like a `FAIL`.
- [ ] judgment: **The waiting card.** One synthetic history: a guide of three cards, the last with a `**Decision needed:**` line; a first implementation report over the other two; a verification with one `verified`, one `partial` and `not checked` for the last. Before its O(1) row `resume` exits 0, prints the state and names `observe`. After the row it exits 0, prints the partial card as dirty and the waiting card as owed, holds the refusal of `repair_preflight`, and no key of its output holds a command.
- [ ] judgment: For the same history without the waiting card `resume` prints today's repair command, and `repair_preflight` admits it.
- [ ] judgment: A test counts the calls: a complete, a settled, a stopped, a contradictory and a not yet observed state ask no launch check; a due repair asks exactly one.
- [ ] judgment: `resume_machine` neither computes nor returns `cycle_complete`; `git grep -n 'cycle_complete' -- tools/round_close.py` shows no condition on the machine.
- [ ] judgment: The 8 tests of the row IMPL-2 in `### Tests that change` have a new expectation or are named in the report with the rule that replaces them.
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).

#### Edge cases

- A rejected finding that was never carded owes nothing.
- A below-floor IV that names a downgraded card keeps the card open (R6).
- A cycle without a ledger row after O(0) has no stop.
- A refusal whose own text names a command is printed without it.

#### Test scenarios

- **Unit:** For each rule R1 to R6, R14 and R15 one smallest history that is complete, and the same history with that one fact turned, which is not.
- **Integration:** `resume` on a finished two-root cycle prints `"cycle_complete":true`, the exact text the Goal evaluator matches.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-4, IMPL-6, IMPL-7

### IMPL-3: lost or rewritten review data is always named

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-05`
**Severity/Priority:** critical
**Workstream:** A — one state of a cycle
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_round_close_2 230.5 s, tests.test_round_close_outcome_resume 79.8 s, tests.test_resume_closures 76.5 s

#### Context

The comparison with the first write (`_historical_outcome_snapshots` → `_row_commit` → `_first_write`) runs only when somebody names an outcome, and it compares ledger rows, not reports. A failing verification that a later commit deletes has no reader at all.

**Owner after the repair:** one history reading inside `read`, asked at every reading of a state. **Deleted on this route:** the condition that ties the row check to a named outcome. `resume_machine` keeps its own row check for launches until W2.

#### Reading at guide time

The reading prints exit status and `cycle_complete` for six histories.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-05` — Read how: `python3 -c "import json,tempfile;from tests.test_round_close_outcome_resume import *;O=OutcomeResumeFixture;q,b,l=chr(96),chr(124),chr(10);N=lambda s=lambda f,p,t:t,**k:type('X',(O,),{'write':lambda f,p,t:O.write(f,p,s(f,p,t)),**k})(Path(tempfile.mkdtemp()).resolve(),with_closing=False);W=lambda f,p,t:(f.write(p,t),f.commit(),f)[2];C=lambda f,t=0:W(W(f,f.outcome,f.closing_outcome_text(achieved=True)),f.second_outcome,t or f.closing_outcome_text(second=True));S=lambda f,o=1:(lambda r:(r[0],json.loads(r[1] or '{}')))(f.cli(accounting=False,outcomes=[f.outcome,f.second_outcome][:2*o]));V=lambda f,o=1:(lambda s,j:[s,j.get('cycle_complete')])(*S(f,o));A=b+' achieved '+b;X=lambda f:W(f,'docs/impl-guides/first-guide-verify-report-20260101-1400.md',(f.root/f.verification).read_text().replace(f.admission('verification'),f.admission('second')).replace('head:** '+q+'none','head:** '+q+f.verification).replace('#IMPL-1'+q+' '+b+' verified','#IMPL-1'+q+' '+b+' failed'));gone=lambda f:((f.root/'docs/impl-guides/first-guide-verify-report-20260101-1400.md').unlink(),f.commit(),f)[2];ed=lambda f,p,a,c:W(f,p,(f.root/p).read_text().replace(a,c));print({'nothing changed':V(C(N())),'failing report deleted':V(gone(X(C(N())))),'measurement rewritten to achieved':V((lambda f:C(W(f,f.outcome,f.closing_outcome_text())))(N())),'ledger row rewritten':V(ed(C(N()),'ledger.md','measured '+b+' none','moved '+b+' none'),0),'ledger row changed and put back':V(ed(ed(C(N()),'ledger.md','measured '+b+' none','moved '+b+' none'),'ledger.md','moved '+b+' none','measured '+b+' none')),'another cell reworded':V(ed(C(N()),O.second_outcome,'product marker','marker'))})"` — from the toolkit root

Value at emission: `{'nothing changed': [0, True], 'failing report deleted': [0, True], 'measurement rewritten to achieved': [0, True], 'ledger row rewritten': [0, False], 'ledger row changed and put back': [0, True], 'another cell reworded': [0, True]}` at `8d5489a1`; target: `failing report deleted`, `measurement rewritten to achieved` and `ledger row rewritten` read `[1, False]`; the other three stay `[0, True]`

#### What to do

1. Build the reading described in `### The one Git read`: one `git log` over the lifecycle paths and one `git cat-file --batch` for the blobs it needs. Nothing else in `cycle_fold` starts a history command, except one `merge-base` for R2's order.
2. **R11, documents.** Compare the record of IMPL-1 at HEAD with the record of the first active version. A changed field that a rule reads is a contradiction that names the document, the field and the commit of the first version, and the changed fact closes nothing. Cells that no rule reads are not compared. An active document of an earlier commit that is absent at HEAD and was not moved is lost content.
3. **R11, the budget line.** `Round bound` and `Stall window` of a Goal or plan are not compared with their first version. A changed line needs a committed approval that names the package and the value, or the same change in Goal and plan in one commit. Otherwise it is a contradiction. `references/package-intake.md` holds this contract; the card does not touch it.
4. **R12, rows** of the live ledger and its stage table. A row is first written where it appears under a number (in the stage table: a position) that the version before did not have. Its cells, without the number, must stand at HEAD. So a rewritten row is found, a row changed and put back is lawful, and a row that a merge renumbered is lawful. Decision registers are not in this rule.
5. **R2's order.** A rejection came too late only when its first commit is a strict descendant of the outcome's first commit. The first commits come from the same `git log`; the ancestry question is one `merge-base` and is asked only for a rejected finding that has no measurement.
6. Every entry goes to `contradictions`, whatever arguments were passed, and makes the exit status 1.

Reuse: `lifecycle_paths` for the two roots; `_register_rows` for table rows; `scoped_read` for one read per command; `_first_write` stays for its other callers

#### Scope

- Files: `tools/round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_resume_closures.py`, `tests/test_lifecycle_path_census.py`
- New files: `tools/cycle_fold.py`, `tests/test_cycle_fold.py`
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-05 reading prints its target: the three damaged histories read `[1, False]`, the other three stay `[0, True]`.
- [ ] judgment: Tests cover each lawful case the finding names: an edit of a cell no rule reads, a row changed and restored, a row a merge renumbered, a register row answered in place, a move between the two roots, a stub completed later, and a `Round bound` line raised by either lawful form.
- [ ] judgment: A test merges with `-s ours`, so that the merge drops the other branch's failing report; `resume` names the report and exits 1.
- [ ] judgment: A bound raised in the Goal alone is a contradiction.
- [ ] judgment: A test counts the Git processes of one `read`: the number of `log` and of history `cat-file` calls is one each, whatever the number of documents.
- [ ] judgment: A shallow clone is refused by name, and `finding_guard.py open` still works in one.
- [ ] judgment: The 10 tests of the row IMPL-3 in `### Tests that change` have a new expectation or are named in the report with the rule that replaces them.
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).

#### Edge cases

- A report deleted and added again with the same facts is not lost.
- A ledger that was renamed without an edit keeps its rows' first writes; one renamed with an edit is a contradiction, not an error.
- Two branches that add the same path with different facts are a contradiction.

#### Test scenarios

- **Unit:** The row rule over a list of versions returns the first-written rows for an append, a rewrite, a restore and a renumbering.
- **Integration:** `resume` without `--outcome` on a history with a rewritten row exits 1, names the row and still prints the state.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-6

### IMPL-4: `progress` prints the same state

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03`
**Severity/Priority:** critical
**Workstream:** A — one state of a cycle
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_round_close 116.4 s, tests.test_round_close_2 230.5 s, tests.test_continuous_mode_contract 1.6 s, tests.test_round_evidence 165.6 s

#### Context

`render_progress` → `_render_progress_body` → `_progress_chain` builds the chain of a guide a fourth time (158 statements), counts rounds from a hand-written label and knows neither what is owed nor a stop.

**Owner after the repair:** the chain and the state of IMPL-1. **Deleted:** `_progress_chain`, `_ProgressChain`, `_attempt_feed`, `_pre_verify_stopped` where the state already says it, and the round and outcome arithmetic of `_render_progress_body`.

#### Reading at guide time

The same reading as IMPL-1, through `tools/round_close.py`. No key of it shows `progress` alone, so the tests below carry this card.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03` — Read how: `python3 -c "import json,tempfile;from tests.test_round_close_outcome_resume import *;O=OutcomeResumeFixture;q,b,l=chr(96),chr(124),chr(10);N=lambda s=lambda f,p,t:t,**k:type('X',(O,),{'write':lambda f,p,t:O.write(f,p,s(f,p,t)),**k})(Path(tempfile.mkdtemp()).resolve(),with_closing=False);W=lambda f,p,t:(f.write(p,t),f.commit(),f)[2];C=lambda f,t=0:W(W(f,f.outcome,f.closing_outcome_text(achieved=True)),f.second_outcome,t or f.closing_outcome_text(second=True));S=lambda f,o=1:(lambda r:(r[0],json.loads(r[1] or '{}')))(f.cli(accounting=False,outcomes=[f.outcome,f.second_outcome][:2*o]));V=lambda f:(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(f));sq=lambda f:(git(f.root,'reset','-q','--soft',f.base),f.commit(),f)[2];bad=lambda f,p,t:t.replace(q+'none'+q,q+f.sources[0]+q,1) if p==f.impl else t;dirty=N(lambda f,p,t:t.replace('#IMPL-2'+q+' '+b+' verified','#IMPL-2'+q+' '+b+' partial') if p==f.verification else t,observation=lambda f,n,d,o,x:O.observation(f,n,d,*((o,x) if n==0 else ({f.refs[1]},{f.refs[0]}))));ren=lambda f,t:t.replace('first-guide','other-guide').replace(b+' partial '+b,b+' verified '+b).replace(json.dumps('verification'),json.dumps('other'));first=(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(dirty,0));[O.write(dirty,ren(dirty,p),ren(dirty,(dirty.root/p).read_text())) for p in (dirty.goal,dirty.guide,dirty.impl,dirty.verification)];dirty.commit();tree=lambda f,c,*p:git(f.root,'commit-tree',c+'^{tree}',*p,'-m','w');put=lambda f,t,base,head,top,lose:(lambda old,_:(lambda r:([(f.root/'.git/objects'/x[:2]/x[2:]).unlink() for x in lose],t.replace(old,canonical_json({**r,'direct_launch_receipt':{**r['direct_launch_receipt'],'expected_base':top},'admitted_writer_rows':[{**r['admitted_writer_rows'][0],'final_head':head,'terminal_receipt':{'actual_changed_paths':['src/product.py'],'cards':[],'collector_status':'normal','expected_base':base,'final_head':head,'owner':'fixture-writer','schema':'worker-terminal-receipt-v1','terminal_state':'complete','workspace_closeout':'clean'}}]})+l))[1])(json.loads(old)))(*report_preflight.admission_payload(t));land=lambda f:(O.write(f,'src/product.py','x = 1'),git(f.root,'add','src/product.py'),git(f.root,'commit','-qm','product'),git(f.root,'rev-parse','HEAD'))[3];case={'present':lambda f,t,top,h:put(f,t,f.base,h,top,[]),'head':lambda f,t,top,h:put(f,t,f.base,h,top,[h]),'base':lambda f,t,top,h:(lambda b0:put(f,t,b0,tree(f,top,'-p',b0),top,[b0]))(tree(f,f.base)),'other':lambda f,t,top,h:put(f,t,f.base,tree(f,f.base,'-p',f.base),top,[])};G=lambda k:(lambda s,j:[s,j.get('cycle_complete') is True,len(j.get('gaps',[]))])(*S(C(N(lambda f,p,t:t if p!=f.verification else (lambda top:case[k](f,t,top,tree(f,top,'-p',f.base)))(land(f))))));print({'histories':{'plain history':V(C(N())),'one squash commit':V(sq(C(N()))),'attempt names a wrong feedback report':V(C(N(bad))),'an unrelated old report is malformed':V(W(C(N()),'docs/audits/old.md',REPORT.format(name='old.md').replace('- Scope: '+q+'OP-01','- Scope: '+q+'OP-02'))),'outcome read nothing':V((lambda f:C(f,f.closing_outcome_text(second=True).replace(b+' achieved '+b,b+' not read '+b)))(N())),'outcomes not named':(lambda s,j:[s,j['cycle_complete'],0])(*S(C(N()),0)),'dirty card':first,'dirty card, another cycle closed its finding':(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(dirty,0))},'writer commits':{'all present':G('present'),'head does not exist':G('head'),'base does not exist':G('base'),'head exists and does not match':G('other')}})"` — from the toolkit root

Value at emission: `{'histories': {'plain history': [0, True, 0], 'one squash commit': [1, None, 0], 'attempt names a wrong feedback report': [1, None, 0], 'an unrelated old report is malformed': [1, None, 0], 'outcome read nothing': [1, None, 0], 'outcomes not named': [0, False, 0], 'dirty card': [0, False, 1], 'dirty card, another cycle closed its finding': [1, None, 0]}, 'writer commits': {'all present': [0, True, 0], 'head does not exist': [0, True, 0], 'base does not exist': [1, False, 0], 'head exists and does not match': [1, False, 0]}}` at `8d5489a1`; target: `{'histories': {'plain history': [0, True, 0], 'one squash commit': [0, True, 0], 'attempt names a wrong feedback report': [0, True, 0], 'an unrelated old report is malformed': [0, True, 0], 'outcome read nothing': [0, False, 0], 'outcomes not named': [0, True, 0], 'dirty card': [0, False, 1], 'dirty card, another cycle closed its finding': [0, False, 1]}, 'writer commits': {'all present': [0, True, 0], 'head does not exist': [0, True, 1], 'base does not exist': [1, False, 0], 'head exists and does not match': [1, False, 0]}}`

#### What to do

1. `render_progress` takes chain, cards, rounds, bound, outcomes and open refs from `read` and `fold`. The eleven rows, their order, the header, the ELI5 line and the JSON keys stay (`progress-status/SKILL.md`).
2. Add one `**State:**` line to the header block: `complete`, `settled after a stop: …`, or the number of owed entries with the first of them; contradictions follow it. IMPL-9 adds the gaps to the same line.
3. Exit status as for `resume`. A row that cannot be derived because of a contradiction prints `unavailable` with that reason, as today.
4. A guide outside a Goal package has no package state. It keeps its rows from the chain alone, and its State line says that it is outside a Goal package.
5. `tools/round_evidence.py` `_capture_unadmitted` asks `_progress_chain` for the round base. Change that one call, and the use of its result, to the chain reader; nothing else in that file.
6. In `progress-status/SKILL.md`, name the State line in the display block and replace the sentence on how rounds are counted.

Reuse: the chain reader and `fold`; `ProgressRow`; `_unadmitted_writer_deviation_records`

#### Scope

- Files: `tools/round_close.py`, `tools/round_evidence.py`, `progress-status/SKILL.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_continuous_mode_contract.py`, `tests/test_round_evidence.py`
- New files: `tools/cycle_fold.py`, `tests/test_cycle_fold.py`
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-03 reading prints what IMPL-1's Definition of Done says.
- [ ] judgment: **Invariant test:** over the histories of `SameStateTests`, `progress --json` and `resume` agree on verified cards, spent rounds, round bound, head and exit status.
- [ ] judgment: `git grep -nE '_progress_chain|_attempt_feed' -- tools tests` prints nothing.
- [ ] judgment: A guide without `Goal doc` still renders all eleven rows.
- [ ] judgment: The 14 tests of the row IMPL-4 in `### Tests that change` have a new expectation or are named in the report with the rule that replaces them. The two that keep the file-name stamp as an order go: a report that no link places is `unavailable`, by R8 and R10.
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).
- [ ] judgment: In one pass, `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_round_evidence` and `tests.test_continuous_mode_contract` pass.

#### Edge cases

- Two reports of one attempt are one round in the display.
- A round stopped by a pre-verify act reads `stopped`, never `running`.

#### Test scenarios

- **Unit:** The State line for a complete, an owed, a settled and a contradictory state.
- **Integration:** `observe --progress-render` still writes a line that `read_progress_cell` accepts.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-9

### IMPL-5: the phase machine loses the forms no tool calls

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08`
**Severity/Priority:** medium
**Workstream:** B — dead oracle forms
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_goal_loop_contract.py, tests/test_review_cycle_change_brief_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_review_cycle_phase_contract 10.9 s, tests.test_review_cycle_change_brief_contract 1.3 s, tests.test_attempt_identity_census 43.9 s, tests.test_goal_loop_contract 2.2 s, tests.test_skill_behaviour 20.9 s

#### Context

`references/review-cycle-phase-contract.py` carries entry points that only documents and tests name: three typed target-IV replan forms, the divergent rehydration, the pre-admission recovery, the scheduling helpers and small aliases. No `tools/` module calls them. **Cause:** each was a route for an agent that drives the machine by hand; the tools took other routes.

**Owner afterwards:** `accept_target_iv_guide` for a direct-only replan, `ledger-init --cost-predecessor` with `rehydrate_committed_ledger_cost` for carried cost, the chain reader of IMPL-1 for a blocked report, and `resume` with `repair-preflight` for what may run next. This card runs beside IMPL-1 because it gives the wave its room under the code cap (`### Statements and bytes`).

#### Reading at guide time

This card moves the first two figures of the reading; the command count is IMPL-10's.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08` — Read how: `python3 -c "import ast,subprocess as s,sys;from pathlib import Path;n=lambda *g:sum(isinstance(x,ast.stmt) for p in g for f in Path().glob(p) for x in ast.walk(ast.parse(f.read_text())));print({'statements, tools and references':n('tools/*.py','references/*.py'),'statements, the replay files':n('tools/round_close.py','references/review-cycle-phase-contract.py','tools/cycle_fold.py'),'correction commands':sum(s.run([sys.executable,'tools/round_close.py',c,'--help'],capture_output=True).returncode==0 for c in ('correct-head','correct-source'))})"` — from the toolkit root

Value at emission: `{'statements, tools and references': 47355, 'statements, the replay files': 7282, 'correction commands': 2}` at `8d5489a1`; target: the first figure is below the figure at the base commit, the second is below 7282, the third is 0

#### What to do

1. Delete, each with its helpers, exports and normalisers: `DirectTargetIVOriginProvenance`, `CarriedTargetIVProvenance`, `RecarriedTargetIVProvenance` and their arms in `_accept_target_iv_guide`; `rehydrate_continuation`, `ContinuationRehydrationEvidence`, `FrozenPredecessorAttempt`; `recover_pre_admission_block`, `PreAdmissionBlockedEvidence`; `classify_open_lineage`, `plan_verification_invocation` with their result types; the self-check of a snapshot against its own derivation; the alias `MAX_DELIVERY_ROUNDS`.
2. Of the always-empty parameters only `recurrence_refs` of `record_iteration` goes. The full re-audit has its own, and the re-audit and the plan dry run use the others.
3. Keep `HistoricalTargetIVProvenance`, `ContinuationResumeScope`, `CommittedLedgerCostEvidence`, `accept_full_reaudit`, `dry_run_planned_sequence`, everything of the terminal attestation, and `plan_implementation_invocation`, which `tools/round_close.py` calls (IMPL-11).
4. Change the texts that describe these Python calls: `## Divergent continuation rehydration`, the pre-admission paragraph and the two passages on typed replans in `references/prototype-delivery-phase-machine.md`; `## Divergent blocked-ledger continuation` in `references/goal-loop.md`; the first section of `references/divergent-ledger-dispatch.md` (the file stays, `review-cycle/SKILL.md` names it); Step 2 of `references/review-cycle-scheduling.md`; the last paragraph of `## Evidence-only repair` in `references/report-draft-preflight.md`; `### Restore before admission` in `start-impl/SKILL.md`; the paragraph on typed provenance in `CLAUDE.md`. Each names the tool route instead.
5. Remove the tests whose only subject is a deleted form and the stale key of `tests/test_attempt_identity_census.py`. Tests that only used a deleted builder keep their subject with a direct-only builder.

Reuse: nothing new is written

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`, `references/divergent-ledger-dispatch.md`, `references/review-cycle-scheduling.md`, `references/report-draft-preflight.md`, `start-impl/SKILL.md`, `CLAUDE.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_attempt_identity_census.py`, `tests/test_goal_loop_contract.py`, `tests/test_prototype_delivery_handoff_contract.py`
- New files: none
- Omitted on purpose: `tools/round_close.py`, `tools/context_packet.py`, `tools/reader_adjudications.py`, `tools/report_preflight.py`, `tools/round_evidence.py`, `tools/wave_driver.py`, which the finding's Area names too; IMPL-10 and IMPL-11 finish them
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The first two figures of the OP-08 reading fall by about 485; the report gives the exact count per deleted item.
- [ ] judgment: `git grep -nE 'DirectTargetIVOrigin|RecarriedTargetIV|CarriedTargetIVProvenance|rehydrate_continuation|recover_pre_admission_block|classify_open_lineage|plan_verification_invocation|MAX_DELIVERY_ROUNDS' -- tools references tests '*.md' ':!docs' ':!CHANGELOG.md'` prints nothing.
- [ ] judgment: The phase machine admits, refuses and reports as before for every route a tool uses. No remaining test changes its expectation.
- [ ] judgment: The report names each deleted test with the route that replaces its subject (`### Tests that change`: 59 tests touch these forms, about 43 go).
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).
- [ ] judgment: The coverage floor of the contract (85) holds, and no `SKILL.md` grows.
- [ ] judgment: In one pass, `tests.test_review_cycle_phase_contract`, `tests.test_review_cycle_change_brief_contract`, `tests.test_goal_loop_contract`, `tests.test_attempt_identity_census`, `tests.test_prototype_delivery_handoff_contract`, `tests.test_refusal_route_census` and `tests.test_lightweight_contract` pass.

#### Edge cases

- A replan guide that cites an IV together with another finding is refused by the direct-only rule, as `resume` refuses it today.
- The full re-audit still counts a recurrence.

#### Test scenarios

- **Unit:** `accept_target_iv_guide` keeps its whole refusal table for the direct-only and the historical form.
- **Integration:** not testable, and why: the card removes code without a caller; the unchanged end-to-end chains in the final gate are the evidence.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-11

### IMPL-6: a closing outcome is asked before its commit what the cycle owes

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-01`, `docs/audits/pragmatic-review-report-v182.md#CR-01`, `docs/audits/pragmatic-review-report-v182.md#CR-03`
**Severity/Priority:** critical
**Workstream:** C — asked on the draft
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** tests/test_report_content_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_round_close_outcome_resume 79.8 s, tests.test_report_preflight 59.8 s, tests.test_report_content_contract 51.5 s, tests.test_terminal_effect_branch 125.2 s, tests.test_launch_outcome_routes 36.8 s, tests.test_outcome_review_achieved_contract 2.5 s

#### Context

The path is a draft → `round_close.py preflight` → `draft_errors` → commit → `resume`. **Cause:** the rule "what must this outcome measure" runs for the first time after the commit, inside `_replay_outcome_group`, with one exception for inline repairs (v53) and one for the cycle's own IVs (v178), both read from Git trailers instead of from the decision reader. A sound report is then refused for ever, and it cannot be edited.

**Owner after the repair:** IMPL-2's rule functions. `refusals(state, event)` asks them about a draft, `fold` asks them about history. **Deleted:** the cover comparison with both trailer conditions, and the refusal of a committed outcome that nobody named (v36, v96), in `_replay_outcome_group` and `_ClosingOutcomeReplay`.

#### Reading at guide time

Three readings: the source's, and the two that review v182 recorded. Run again at the base, the last two print what v182 recorded: one error, because the test does not exist yet, and two instances.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-01` — Read how: `python3 -c "import json,tempfile;from tests.test_round_close_outcome_resume import *;O=OutcomeResumeFixture;q,b,l=chr(96),chr(124),chr(10);N=lambda s=lambda f,p,t:t,**k:type('X',(O,),{'write':lambda f,p,t:O.write(f,p,s(f,p,t)),**k})(Path(tempfile.mkdtemp()).resolve(),with_closing=False);U=lambda t,a,c:l.join(x+(l+x.replace(a,c))*(x[:1]==b and x!=x.replace(a,c)) for x in t.split(l));D=lambda f,r,p,t:((f.root/'.git'/'d').write_text(t),drive('preflight','--root',str(f.root),'--role',r,'--artifact-path',p,'--draft',str(f.root/'.git'/'d')))[1];W=lambda f,p,t:(f.write(p,t),f.commit(),f)[2];C=lambda f,t=0:W(W(f,f.outcome,f.closing_outcome_text(achieved=True)),f.second_outcome,t or f.closing_outcome_text(second=True));S=lambda f,o=1:(lambda r:(r[0],json.loads(r[1] or '{}')))(f.cli(accounting=False,outcomes=[f.outcome,f.second_outcome][:2*o]));K=lambda f:f.guide+'#IMPL-';card=lambda f,t:(lambda x,y:(lambda u,v:x+'### IMPL-2'+u+l+'### IMPL-3'+u.replace('OP-01','OP-02')+l+'## Handoff'+v)(*y.split(l+'## Handoff')))(*t.split('### IMPL-2'));rows=lambda f,t,w:U(t,K(f)+'2',K(f)+'3').replace(K(f)+'3'+q+' '+b+' verified',K(f)+'3'+q+' '+b+' '+w).replace(K(f)+'2'+q+l+'- State',K(f)+'2'+q+', '+q+K(f)+'3'+q+l+'- State');two=lambda f,p,t:U(t,'OP-01','OP-02').replace('- Scope: '+q+'OP-01'+q,'- Scope: '+q+'OP-01'+q+', '+q+'OP-02'+q) if p==f.sources[1] else card(f,t) if p==f.guide else rows(f,t,f.word) if p==f.impl or p==f.verification and f.word=='verified' else (O.write(f,'docs/audits/operator-decisions-20260101-1130.md',decision_report(f.refs[2],git(f.root,'rev-parse','HEAD'),word='rejected')),rows(f,t,f.word))[1] if p==f.verification else t;T=lambda w:N(two,word=w,refs=property(lambda f:(f.sources[0]+'#OP-01',f.sources[1]+'#OP-01',f.sources[1]+'#OP-02')));M=lambda f,e=lambda t:t:(lambda t:[D(f,'outcome',f.second_outcome,t)[0],*(lambda s,j:(s,j.get('cycle_complete')))(*S(C(f,t)))])(e(f.draft_text(owner='fresh')));print({'every finding measured':M(N()),'nothing read, no effect finding':M(N(),lambda t:t.replace(b+' achieved '+b,b+' not read '+b)),'one finding left out':M(T('verified')),'rejected finding left out':M(T('partial')),'rejected finding measured too':M(T('partial'),lambda t:U(t,'OP-01','OP-02')),'foreign finding measured too':M(W(N(),'docs/audits/foreign.md',REPORT.format(name='foreign.md')),lambda t:U(t,'second.md','foreign.md'))})"` — from the toolkit root

Value at emission: `{'every finding measured': [0, 0, True], 'nothing read, no effect finding': [0, 1, None], 'one finding left out': [0, 1, None], 'rejected finding left out': [0, 1, None], 'rejected finding measured too': [0, 0, True], 'foreign finding measured too': [0, 1, None]}` at `8d5489a1`; target: `{'every finding measured': [0, 0, True], 'nothing read, no effect finding': [1, 0, False], 'one finding left out': [1, 0, False], 'rejected finding left out': [0, 0, True], 'rejected finding measured too': [0, 0, True], 'foreign finding measured too': [1, 0, True]}`

`docs/audits/pragmatic-review-report-v182.md#CR-01` — Read how: `python3 -m unittest tests.test_round_close_outcome_resume.DecidedInCycleClosingTests.test_only_a_rejected_finding_may_stay_unmeasured` from the toolkit root; the observable is unittest's own result line, an exact structural reading

Value at emission: `FAILED (errors=1)`, the test is absent; target: `OK`

`docs/audits/pragmatic-review-report-v182.md#CR-03` — Read how: `git grep -n '_inline_repair_trailers(' -- 'tools/*.py'` — proxy: a call of that reader; negative control: `tools/refusal_route.py` as the only input → nothing printed

Value at emission: 2 instances: `tools/round_close.py:4216`, `tools/round_evidence.py:6695`; target: 1 exceptions: `tools/round_evidence.py:6695` (it validates the repair commits of a round, not a closing outcome)

#### What to do

1. Add `refusals(state, event)` to `tools/cycle_fold.py`. `read(root, draft=…)` returns the draft's record beside the facts, and `fold` leaves it out, so the state is the one **before** the event.
2. For a closing outcome return one reason for each: a finding this outcome's root still owes, a finding of a foreign report, a repeated measurement, a row that is not `achieved` without an EFF, an EFF that names a finding outside the cycle, and a head that R3 does not allow. Each reason names the finding and the lawful next step. An extra finding of a root or of this chain passes (R1a).
3. `draft_errors` asks it for an outcome that is not active at HEAD, when a root is given. Leave `closing_outcome_owner_errors` as it is: the three owner names stay a question for the draft (R7).
4. **The old machine asks the same rule.** The terminal owner takes its success from `resume_machine` until W2, so the comparison in `_replay_outcome_group` may not simply vanish. Replace it, the trailer reading and the check for an omitted report by one call of the rule function. The launch then refuses with the rule's own words.
5. One test in `tests/test_report_content_contract.py` asks `refusals` about a staged outcome or verification, with `staged_subject_paths()` and the target root the dispatcher binds. `tools/lifecycle_gate_dispatch.py` is not edited.
6. `Confirmed by`: a decision draft is refused when the cell, without quotes and case, is one of the four spellings of the source's C-11. Change the sentence in `references/review-lifecycle.md` that says no checker reads the cell, and say there that no check proves who confirmed.
7. In `outcome-review/SKILL.md` `## Out of scope, and said out loud`, state R1a in the place of the sentence on a root's own inline repair, and say that a closing outcome measures a finding only by `achieved` or by an EFF that names it. The draft check says the same.
8. Take the fixture and the test class from the ready patch of the v182 session, `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/guardian-rejected-in-lineage-20261223-7e0fde511266bcc2/drafts/cr01.patch`. Read it, do not apply it: its change to `tools/round_close.py` is not this repair. `DecidedInCycleFixture` and `DecidedInCycleClosingTests` keep their names. Each refusal case becomes a pair: the draft is refused, and the committed copy leaves the finding owed with exit 0 and `cycle_complete` false.

Reuse: IMPL-2's rule functions; `measured_classes`; `next_step`; the guard's table reader

#### Scope

- Files: `tools/cycle_fold.py`, `tools/round_close.py`, `tools/report_preflight.py`, `outcome-review/SKILL.md`, `references/review-lifecycle.md`, `tests/test_cycle_fold.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_report_preflight.py`, `tests/test_report_content_contract.py`, `tests/test_terminal_effect_branch.py`, `tests/test_launch_outcome_routes.py`, `tests/test_outcome_review_achieved_contract.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/refusal_routes_report_preflight.py`
- New files: none
- Pinned text: `measurements must cover exactly the source findings`, `committed closing report omitted from explicit replay`
- Class instances of `CR-03`: `tools/round_close.py`, repaired here; `tools/round_evidence.py`, the stated exception, not edited (it validates the repair commits of a round, not a closing outcome)
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-01 reading prints its target.
- [ ] reading: `python3 -m unittest tests.test_round_close_outcome_resume.DecidedInCycleClosingTests.test_only_a_rejected_finding_may_stay_unmeasured` — unittest's own result line is `OK`
- [ ] reading: `git grep -n '_inline_repair_trailers(' -- 'tools/*.py'` — prints 1 instance, in `tools/round_evidence.py`
- [ ] judgment: **Invariant test:** for every shape of the OP-01 reading and of `DecidedInCycleClosingTests`, the draft is refused for a missing measurement exactly when the committed copy leaves something owed.
- [ ] judgment: A rejection committed after its outcome excuses nothing; a rejection in the same commit excuses.
- [ ] judgment: Several observables of one finding (v124), a controls table beside the measurements (v181 `CR-04`), and a `landed` or `discharged` finding that must be measured keep their tests.
- [ ] judgment: Finite shapes for `Confirmed by`. **Supported shapes:** a dash (`-`, `–`, `—`), `TBD`, `pending`, `n/a`. **Out-of-scope shapes:** every other text, a name that contains one of the words included, and every report active at HEAD. Each shape has a positive and a negative case.
- [ ] judgment: The terminal owner still refuses success over a finding without a measurement; `tests.test_terminal_effect_branch` shows it.
- [ ] judgment: The staged-gate test fails on a defective staged outcome and passes on a sound one, in a target repository that is not the toolkit.
- [ ] judgment: In one pass, the test modules of the Scope pass.

#### Edge cases

- Two roots, one outcome each: the first draft owes only its own root's findings.
- An outcome that reads everything as `not read` and names every finding in one EFF passes the draft check.

#### Test scenarios

- **Unit:** `refusals` returns an empty list for a complete outcome and one reason per missing finding for an incomplete one.
- **Integration:** `preflight --role outcome` exits 1 with the finding's ref; the same bytes committed give `resume` exit 0 and the same ref under `owed`.

#### Dependencies

- Blocked by: IMPL-2, IMPL-3
- Blocks: IMPL-8

### IMPL-7: `observe` computes its row

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-06`
**Severity/Priority:** medium
**Workstream:** C — asked on the draft
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_observation_targets 15.2 s, tests.test_round_close 116.4 s, tests.test_round_close_2 230.5 s, tests.test_global_gate_resumption 80.8 s, tests.test_resume_closures 76.5 s, tests.test_consumer_chain_e2e 480.8 s

#### Context

The caller types round, phase, targets and terminator, and `_validate_observation_targets` → `resume_machine(_prospective_observation=…)` judges them by a full replay, but only for the inputs the caller remembered to pass. A committed row can never be edited, so a mistyped one stays.

**Owner after the repair:** the state. **Deleted:** `_validate_observation_targets` for every row after O(0), `target_subset_route`, `_prospective_ledger_text`, and the prospective mode of `resume_machine`, which no other caller uses. With them go the placing of a new row by its round label (v41, v118, v181 `CR-01`), the separate judge before the first verification (v181 `CR-02`) and the route for a typed subset (v117, v165 `CR-02`).

#### Reading at guide time

The reading prints exit status, round and terminator of the row it wrote.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-06` — Read how: `python3 -c "import json,tempfile;from tests.test_round_close_outcome_resume import *;O=OutcomeResumeFixture;q,b,l=chr(96),chr(124),chr(10);N=lambda s=lambda f,p,t:t,**k:type('X',(O,),{'write':lambda f,p,t:O.write(f,p,s(f,p,t)),**k})(Path(tempfile.mkdtemp()).resolve(),with_closing=False);W=lambda f,p,t:(f.write(p,t),f.commit(),f)[2];C=lambda f,t=0:W(W(f,f.outcome,f.closing_outcome_text(achieved=True)),f.second_outcome,t or f.closing_outcome_text(second=True));B=lambda f,r='1',*x:(lambda s:(lambda w:[s,*((lambda _,i,r,*m:(r.strip(),m[-2].strip()))(*w[2].split(b)) if len(w)>2 else (None,None))])([y for y in f.ledger.read_text().split(l) if y[2:3].isdigit()]))(drive('observe','--root',str(f.root),'--ledger',str(f.ledger),'--iter','2','--delivery-round',r,'--phase','outcome','--guide',f.guide,'--round-cost','1','--progress','x','--gate','PASS','--terminator','success','--previous',str(f.root/subject.EVIDENCE_ROOT/'round-1'/'ledger-open-refs-1.json'),*x)[0]);print({'both roots measured':B(C(N())),'no outcome exists':B(N()),'outcome read nothing':B((lambda f:C(f,f.closing_outcome_text(second=True).replace(b+' achieved '+b,b+' not read '+b)))(N())),'round 2 typed after one round':B(C(N()),'2'),'unknown target typed':B(C(N()),'1','--target-subset','docs/audits/none.md#OP-09')})"` — from the toolkit root

Value at emission: `{'both roots measured': [0, '1', 'success'], 'no outcome exists': [0, '1', 'success'], 'outcome read nothing': [0, '1', 'success'], 'round 2 typed after one round': [0, '2', 'success'], 'unknown target typed': [1, None, None]}` at `8d5489a1`; target: `{'both roots measured': [0, '1', 'success'], 'no outcome exists': [0, '1', 'none'], 'outcome read nothing': [0, '1', 'none'], 'round 2 typed after one round': [0, '1', 'success'], 'unknown target typed': [0, '1', 'success']}`

#### What to do

1. From O(1) on, `observe` takes round, phase, target subset, `left` and `entered` from the state and the retained snapshot of the preceding row. The target subset is the state's open targets.
2. **The row must also be one the old machine can place**, because launches replay the ledger until W2. The phase is `implement` when the newest attempt has no verification yet, with that attempt's round; otherwise it is the state's phase with the completed round.
3. `success` is written only when the state is complete. A typed `success` over a state that is not complete becomes `none`, and the owed entries are printed. When the run of quiet rows reaches the stall window (R14), the row says `stall`. A stop typed by hand, an operator gate for example, is written as typed; the closed vocabulary check stays.
4. Every option stays accepted. A typed round, phase, target or iteration that differs is reported on stderr and not used. Round cost, gate and progress text stay typed. `--previous` keeps its present check.
5. A contradiction stops the command with exit 1, and no file is written.
6. **O(0) is different.** `ledger-init` writes it before the package is committed, so there is no state at HEAD yet. Iteration 0 keeps today's first-row checks.
7. Texts: the paragraph on the `observe` writer and the reconstruction paragraph in `references/prototype-delivery-phase-machine.md`; the paragraphs after the `resume` command in `references/continuous-mode.md`, which describe replay by deltas and digests; the `observe` sentence of `review-cycle/SKILL.md`.
8. Do not change where or when a close writes rows: `tools/wave_driver.py` is not in this card.

Reuse: `fold`; `append_row`; `_closing_stage_row`; `open_set_digest`; `_recorded_observation`

#### Scope

- Files: `tools/cycle_fold.py`, `tools/round_close.py`, `review-cycle/SKILL.md`, `references/continuous-mode.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_cycle_fold.py`, `tests/test_observation_targets.py`, `tests/test_observation_zero.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_resume_closures.py`, `tests/test_global_gate_resumption.py`, `tests/test_global_gate_floor_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_terminal_owner_3.py`, `tests/test_continuous_mode_contract.py`, `tests/test_admission_parity_census.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`
- New files: none
- Pinned text: `observe: use round`, `ledger target subset must retain every still-open`, `a target subset cannot name`
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-06 reading prints its target.
- [ ] judgment: **Invariant test:** no typed argument changes round, phase, targets, `left`, `entered` or `success` of the written row. The test types a wrong value for each.
- [ ] judgment: **Launches still work:** after rows that `observe` computed in each phase (first attempt running, verified dirty, repair running, verified clean, after an outcome, after an EFF replan), `repair_preflight` or `launch-outcome`'s ledger check reads the committed ledger without a refusal about a row.
- [ ] judgment: Two uncommitted rows in a row are written, and a row after a stop is written.
- [ ] judgment: **The waiting card** (IMPL-2's history): `observe` writes O(1) with round 1, exit 0, where the base refuses it. The test then commits the row and runs `resume`, which gives the state and no command.
- [ ] judgment: The `observe` command form of the waiting hand-back (`### Commands and keys that must not move`) exits 0 on a synthetic cycle with a rejected finding and writes `success`.
- [ ] judgment: `git grep -nE '_prospective_observation|_prospective_open_set|target_subset_route|_prospective_ledger_text' -- tools tests` prints nothing.
- [ ] judgment: The 32 tests of the row IMPL-7 in `### Tests that change` have a new expectation or are named in the report with the rule that replaces them.
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).
- [ ] judgment: In one pass, the test modules of the Scope pass, the two end-to-end modules included.

#### Edge cases

- An observation repeated with the same content reports `done` and writes nothing.
- A finding of another cycle that opened since the last row stands in `entered` and in no target cell.
- A ledger with twelve columns keeps twelve cells.

#### Test scenarios

- **Unit:** The computed row for each phase, compared cell by cell.
- **Integration:** `observe --terminator success` on a complete cycle writes `success` in the ledger and in the paired stage table.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: IMPL-9

### IMPL-8: a verification draft answers for its cards, open IVs and downgrades

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-02`
**Severity/Priority:** medium
**Workstream:** C — asked on the draft
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** tests/test_report_content_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_report_preflight 59.8 s, tests.test_round_close_2 230.5 s, tests.test_report_content_contract 51.5 s

#### Context

Coverage, carried IVs and downgrades are rules of `_accept_verification` in the phase machine, and only the replay of committed text calls it. A verification draft with one of these three gaps passes, is committed, and is refused after a paid verifier.

**Owner after the repair:** `refusals` for the draft; `fold` already reads the same three gaps in history as open work (R5, R6 and the source's OP-02). **Deleted:** `verification_fork_errors`, whose question R10 answers. The machine's own copies stay until W2; after this card a draft meets the rule first.

#### Reading at guide time

The reading counts the errors that `draft_errors` of `tools/report_preflight.py` adds for one planted defect.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-02` — Read how: `python3 -c "import json,tempfile;from tests.test_round_close_outcome_resume import *;O=OutcomeResumeFixture;q,b,l=chr(96),chr(124),chr(10);N=lambda s=lambda f,p,t:t,**k:type('X',(O,),{'write':lambda f,p,t:O.write(f,p,s(f,p,t)),**k})(Path(tempfile.mkdtemp()).resolve(),with_closing=False);D=lambda f,r,p,t:((f.root/'.git'/'d').write_text(t),drive('preflight','--root',str(f.root),'--role',r,'--artifact-path',p,'--draft',str(f.root/'.git'/'d')))[1];W=lambda f,p,t:(f.write(p,t),f.commit(),f)[2];I='IV-01';H=lambda f:f.verification+'#'+I;K=lambda f,n:q+f.guide+'#IMPL-'+n+q;m=l+'## Card verification'+l;t3=lambda *c:b+b.join(' '+x+' ' for x in c)+b+l;iv=lambda f,p,t:t if p!=f.verification else t.replace(m,l+'## Findings'+l+t3('ID','Type','Severity','Source','Location','Problem','Recommendation')+t3(*['---']*7)+t3(I,'Gap','medium',K(f,'1'),'src/a.py','open defect. Reach: all; trigger: any; evidence: fixture','repair')+m).replace('- Scope: ','- Scope: '+I+', ');f=N(iv);own=(f.root/f.verification).read_text();x,y=own.split(l+'## Findings'+l);z,w=y.split(m);old='**Previous verification-chain head:** '+q;good=(x+l+'## Carried target IVs'+l+t3('Finding','Card')+t3('---','---')+t3(q+H(f)+q,K(f,'1'))+m+w).replace(old+'none',old+f.verification).replace(f.impl+q+', '+q+'none',f.impl+q+', '+q+f.verification).replace('- Scope: '+I,'- Scope: '+q+H(f)+q).replace(f.admission('verification'),f.admission('second'));E=lambda t:set(json.loads(D(f,'verification','docs/impl-guides/first-guide-verify-report-20260101-1400.md',t)[1])['errors']);g=E(good);v=K(f,'2')+' '+b+' verified';print({k:len(E(t)-g) for k,t in {'nothing changed':good,'a card has no row':good.replace(t3(K(f,'2'),'verified','independently read'),'').replace(', '+K(f,'2')+l,l),'an open IV is dropped':good.replace(t3(q+H(f)+q,K(f,'1')),'').replace(q+H(f)+q+', ',''),'a verified card fails without an IV':good.replace(v,v.replace('verified','failed'))}.items()})"` — from the toolkit root

Value at emission: `{'nothing changed': 0, 'a card has no row': 0, 'an open IV is dropped': 0, 'a verified card fails without an IV': 0}` at `8d5489a1`; target: the first stays 0, the other three are at least 1

#### What to do

1. `refusals` for a verification returns a reason when a card of the guide has no row, when an open IV of the chain is neither carried, resolved nor decided, when a card that was verified is not verified now and no IV of this report names it, and when the previous head is not the one chain end.
2. A failing verification is a lawful report. A `FAIL` or `NOT RUN` in a global check is a state (R4) and never a draft error. A second verification of the same implementation report is lawful.
3. `draft_errors` asks it for a verification that is not active at HEAD. The `pre-admission-blocked-v1` form keeps its own grammar and is not asked.
4. `impl-verify/SKILL.md` already orders all three. Name the check there in place of a sentence; the file has 516 B left under its target.

Reuse: IMPL-2's rule functions; `finding_guard.finding_target_cards`; the draft overlay of IMPL-6

#### Scope

- Files: `tools/cycle_fold.py`, `tools/report_preflight.py`, `impl-verify/SKILL.md`, `tests/test_cycle_fold.py`, `tests/test_report_preflight.py`, `tests/test_report_content_contract.py`, `tests/test_round_close_2.py`, `tests/refusal_routes_report_preflight.py`
- New files: none
- Omitted on purpose: `references/review-cycle-phase-contract.py`, which the finding's Area names too; its rule goes with the machine in W2
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-02 reading prints 0 for `nothing changed` and at least 1 for the other three.
- [ ] judgment: For each of the three defects a test commits the draft anyway: `resume` exits 0, the card reads not checked, the IV stays open, the card stays dirty.
- [ ] judgment: A verification that passes the draft check is accepted by `_accept_verification`. The test drives both over the shapes of the OP-02 reading.
- [ ] judgment: Every refusal of today's draft check remains.
- [ ] judgment: The 5 tests of the row IMPL-8 in `### Tests that change` have a new expectation or are named in the report with the rule that replaces them.
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).
- [ ] judgment: In one pass, `tests.test_report_preflight`, `tests.test_report_content_contract`, `tests.test_cycle_fold` and `tests.test_round_close_2` pass.

#### Edge cases

- A card outside the attempted set with the row `not checked` counts as covered.
- An IV that a committed decision closed needs no carry.
- A first verification of a guide names `none` as its previous head.

#### Test scenarios

- **Unit:** `refusals` names the card, the IV or the head in its reason, one reason for each defect.
- **Integration:** `preflight --role verification` on a draft without a row for one card exits 1 and names that card.

#### Dependencies

- Blocked by: IMPL-6
- Blocks: IMPL-10

### IMPL-9: a missing writer head is printed, and the three commands agree

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03`
**Severity/Priority:** critical
**Workstream:** D — one chain, and what becomes redundant
**Wave:** 3
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_worker_terminal_record 20.7 s, tests.test_round_close 116.4 s

#### Context

`validate_record` → `_writer_provenance` passes over a writer head commit that does not exist any more, when the report is committed and its admission carries writer receipts. Nobody is told. **Owner after the repair:** the state, which lists it. Nothing is accepted that is refused today, and a missing **base** commit stays refused (C-12 of the source).

#### Reading at guide time

The same reading as IMPL-1. Its `writer commits` half asks the admission check of `tools/worker_terminal_record.py`. This card brings that half to the target, so the whole reading holds from here on.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03` — Read how: `python3 -c "import json,tempfile;from tests.test_round_close_outcome_resume import *;O=OutcomeResumeFixture;q,b,l=chr(96),chr(124),chr(10);N=lambda s=lambda f,p,t:t,**k:type('X',(O,),{'write':lambda f,p,t:O.write(f,p,s(f,p,t)),**k})(Path(tempfile.mkdtemp()).resolve(),with_closing=False);W=lambda f,p,t:(f.write(p,t),f.commit(),f)[2];C=lambda f,t=0:W(W(f,f.outcome,f.closing_outcome_text(achieved=True)),f.second_outcome,t or f.closing_outcome_text(second=True));S=lambda f,o=1:(lambda r:(r[0],json.loads(r[1] or '{}')))(f.cli(accounting=False,outcomes=[f.outcome,f.second_outcome][:2*o]));V=lambda f:(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(f));sq=lambda f:(git(f.root,'reset','-q','--soft',f.base),f.commit(),f)[2];bad=lambda f,p,t:t.replace(q+'none'+q,q+f.sources[0]+q,1) if p==f.impl else t;dirty=N(lambda f,p,t:t.replace('#IMPL-2'+q+' '+b+' verified','#IMPL-2'+q+' '+b+' partial') if p==f.verification else t,observation=lambda f,n,d,o,x:O.observation(f,n,d,*((o,x) if n==0 else ({f.refs[1]},{f.refs[0]}))));ren=lambda f,t:t.replace('first-guide','other-guide').replace(b+' partial '+b,b+' verified '+b).replace(json.dumps('verification'),json.dumps('other'));first=(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(dirty,0));[O.write(dirty,ren(dirty,p),ren(dirty,(dirty.root/p).read_text())) for p in (dirty.goal,dirty.guide,dirty.impl,dirty.verification)];dirty.commit();tree=lambda f,c,*p:git(f.root,'commit-tree',c+'^{tree}',*p,'-m','w');put=lambda f,t,base,head,top,lose:(lambda old,_:(lambda r:([(f.root/'.git/objects'/x[:2]/x[2:]).unlink() for x in lose],t.replace(old,canonical_json({**r,'direct_launch_receipt':{**r['direct_launch_receipt'],'expected_base':top},'admitted_writer_rows':[{**r['admitted_writer_rows'][0],'final_head':head,'terminal_receipt':{'actual_changed_paths':['src/product.py'],'cards':[],'collector_status':'normal','expected_base':base,'final_head':head,'owner':'fixture-writer','schema':'worker-terminal-receipt-v1','terminal_state':'complete','workspace_closeout':'clean'}}]})+l))[1])(json.loads(old)))(*report_preflight.admission_payload(t));land=lambda f:(O.write(f,'src/product.py','x = 1'),git(f.root,'add','src/product.py'),git(f.root,'commit','-qm','product'),git(f.root,'rev-parse','HEAD'))[3];case={'present':lambda f,t,top,h:put(f,t,f.base,h,top,[]),'head':lambda f,t,top,h:put(f,t,f.base,h,top,[h]),'base':lambda f,t,top,h:(lambda b0:put(f,t,b0,tree(f,top,'-p',b0),top,[b0]))(tree(f,f.base)),'other':lambda f,t,top,h:put(f,t,f.base,tree(f,f.base,'-p',f.base),top,[])};G=lambda k:(lambda s,j:[s,j.get('cycle_complete') is True,len(j.get('gaps',[]))])(*S(C(N(lambda f,p,t:t if p!=f.verification else (lambda top:case[k](f,t,top,tree(f,top,'-p',f.base)))(land(f))))));print({'histories':{'plain history':V(C(N())),'one squash commit':V(sq(C(N()))),'attempt names a wrong feedback report':V(C(N(bad))),'an unrelated old report is malformed':V(W(C(N()),'docs/audits/old.md',REPORT.format(name='old.md').replace('- Scope: '+q+'OP-01','- Scope: '+q+'OP-02'))),'outcome read nothing':V((lambda f:C(f,f.closing_outcome_text(second=True).replace(b+' achieved '+b,b+' not read '+b)))(N())),'outcomes not named':(lambda s,j:[s,j['cycle_complete'],0])(*S(C(N()),0)),'dirty card':first,'dirty card, another cycle closed its finding':(lambda s,j:[s,j.get('cycle_complete'),len(j.get('dirty',[]))])(*S(dirty,0))},'writer commits':{'all present':G('present'),'head does not exist':G('head'),'base does not exist':G('base'),'head exists and does not match':G('other')}})"` — from the toolkit root

Value at emission: `{'histories': {'plain history': [0, True, 0], 'one squash commit': [1, None, 0], 'attempt names a wrong feedback report': [1, None, 0], 'an unrelated old report is malformed': [1, None, 0], 'outcome read nothing': [1, None, 0], 'outcomes not named': [0, False, 0], 'dirty card': [0, False, 1], 'dirty card, another cycle closed its finding': [1, None, 0]}, 'writer commits': {'all present': [0, True, 0], 'head does not exist': [0, True, 0], 'base does not exist': [1, False, 0], 'head exists and does not match': [1, False, 0]}}` at `8d5489a1`; target: `{'histories': {'plain history': [0, True, 0], 'one squash commit': [0, True, 0], 'attempt names a wrong feedback report': [0, True, 0], 'an unrelated old report is malformed': [0, True, 0], 'outcome read nothing': [0, False, 0], 'outcomes not named': [0, True, 0], 'dirty card': [0, False, 1], 'dirty card, another cycle closed its finding': [0, False, 1]}, 'writer commits': {'all present': [0, True, 0], 'head does not exist': [0, True, 1], 'base does not exist': [1, False, 0], 'head exists and does not match': [1, False, 0]}}`

#### What to do

1. Add one small question to `tools/worker_terminal_record.py`: which writer heads of a committed report's admission have no commit object. `read` asks it only after the admission has passed. Do not thread the answer through `_writer_provenance`: its result is cached, and a cached pass would lose it.
2. `fold` puts one entry for each report under `gaps`, with the report, the writers and the commits. A gap changes neither `cycle_complete` nor the exit status.
3. `progress` prints the gaps in its State line, beside `complete` too. Name it in `progress-status/SKILL.md`.
4. A draft that names a missing commit stays refused by today's strict check.
5. Close OP-03 with one test over the three commands: for the same tree `resume`, `progress` and `observe` report the same verified and dirty cards, targets, rounds, stop and completeness.

Reuse: `_git_bytes`; `CommittedReport`; IMPL-4's State line

#### Scope

- Files: `tools/cycle_fold.py`, `tools/worker_terminal_record.py`, `tools/round_close.py`, `progress-status/SKILL.md`, `tests/test_cycle_fold.py`, `tests/test_worker_terminal_record.py`, `tests/test_round_close.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-03 reading prints its whole target.
- [ ] judgment: A record without writer receipts that names an absent head is refused as before.
- [ ] judgment: The three-command test passes over the histories of `SameStateTests`.
- [ ] judgment: One Git process answers for all heads of one `read`.
- [ ] judgment: In one pass, `tests.test_worker_terminal_record`, `tests.test_cycle_fold` and `tests.test_round_close` pass.

#### Edge cases

- Two reports with a missing head are two entries; one report with two missing heads is one.
- A head that exists and does not match stays a contradiction.

#### Test scenarios

- **Unit:** The question returns the absent heads, and nothing for a report whose heads all exist.
- **Integration:** `progress` on a finished cycle with one missing head prints `complete` and the gap in one line.

#### Dependencies

- Blocked by: IMPL-4, IMPL-7
- Blocks: IMPL-10, IMPL-11

### IMPL-10: the old machine and the draft checks read the one chain, and the correction commands go

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08`
**Severity/Priority:** medium
**Workstream:** D — one chain, and what becomes redundant
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** tests/test_report_content_contract_2.py, tests/test_falsifiable_card_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_round_close_2 230.5 s, tests.test_round_close_effect_branch 148.8 s, tests.test_context_packet 23.9 s, tests.test_source_reports_correction 7.0 s, tests.test_source_reports_correction_e2e 202.4 s, tests.test_implementation_authorship 23.7 s, tests.test_terminal_owner_2 102.9 s, tests.test_inner_redispatch 58.1 s, tests.test_replan_admission_e2e 190.1 s

#### Context

After wave 1 `resume` and `progress` read the chain in `tools/cycle_fold.py`. `resume_machine`, the draft checks and `inner_redispatch` still build it from `_guide_links`, `_guide_segments`, `_replan_predecessor`, `_observation_verification_head`, `expected_previous_head` and four fork checks. `correct-head` (`c2d4cb01`) and `correct-source` (v159) exist only to get a committed report past two of them.

**Owner after the repair:** the chain reader of IMPL-1, for every caller. **The order inside this card is binding**, because each step removes the last user of the next one: chain, then checks, then commands.

#### Reading at guide time

After this card the third figure is 0; the first two fall further.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08` — Read how: `python3 -c "import ast,subprocess as s,sys;from pathlib import Path;n=lambda *g:sum(isinstance(x,ast.stmt) for p in g for f in Path().glob(p) for x in ast.walk(ast.parse(f.read_text())));print({'statements, tools and references':n('tools/*.py','references/*.py'),'statements, the replay files':n('tools/round_close.py','references/review-cycle-phase-contract.py','tools/cycle_fold.py'),'correction commands':sum(s.run([sys.executable,'tools/round_close.py',c,'--help'],capture_output=True).returncode==0 for c in ('correct-head','correct-source'))})"` — from the toolkit root

Value at emission: `{'statements, tools and references': 47355, 'statements, the replay files': 7282, 'correction commands': 2}` at `8d5489a1`; target: the first figure is below the figure at the base commit, the second is below 7282, the third is 0

#### What to do

1. **Chain.** `_guide_segments` becomes a thin adapter: it takes the chain reader's guides, links and heads and raises `RoundCloseError` when the chain carries a contradiction, a foreign package or a head other than the one the caller names. `replay_chain`, `chain_closing_evidence`, `prospective_replan_errors` and `resume_machine` keep their signatures. `_refuse_verification_successor` stays as a name for `inner_redispatch.py` and asks the reader. Delete the other builders named above. `_refuse_effect_report_forks` and `_attempt_report` stay unless the adapter covers every one of their tests.
2. **So a wrong previous head no longer stops the machine either.** Today it refuses such a report at the next launch, after its verification. With the chain reader it follows the verification's own previous head.
3. **Checks (C-05).** `implementation_readiness_errors` asks `chain_head_errors` and `source_reports_errors` only for a report that is not active at HEAD. `chain_head_errors` compares with the chain reader. In `tools/context_packet.py` `protected_payload` the branch `PROTECTED_CHAIN_HEAD_INVALID` has no subject any more and goes.
4. **`Source reports`** of a committed report is not judged. `tools/reader_adjudications.py` binds its sources through the Goal's roots, for the report's own Goal doc, in place of the report's field.
5. **Commands.** Delete `correct_head`, `correct_source`, `_source_correction`, their parsers, dispatch and routes. `head_correction` and `source_reports_restatement` stay: they prove corrections that are already committed. The section in `references/report-draft-preflight.md` keeps how a committed correction is read and loses the two commands; `CLAUDE.md` follows.
6. Tests that used `correct_head` to build a fixture write the successor by hand, in one helper. A test whose only subject is one of the two commands goes, with the sentence that replaces it: the chain reader accepts the committed report without a correction.
7. Update `CONSUMER_HITS` and `LISTED_REPORTS` in `tests/test_refusal_route_census.py` for the refusals of v144 and v159 that no longer exist, `READING_NAMES` in `tests/test_attempt_identity_census.py`, and the entries of the two commands in `tests/test_admission_parity_census.py`.

Reuse: the chain reader; `_GuideSegment`; `attempt_identity.compare`

#### Scope

- Files: `tools/cycle_fold.py`, `tools/round_close.py`, `tools/report_preflight.py`, `tools/context_packet.py`, `tools/reader_adjudications.py`, `references/report-draft-preflight.md`, `references/continuous-mode.md`, `CLAUDE.md`, `tests/test_cycle_fold.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_close_effect_branch.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_measurement_corrections.py`, `tests/test_source_reports_correction.py`, `tests/test_source_reports_correction_e2e.py`, `tests/test_source_reports_admission_e2e.py`, `tests/test_implementation_authorship.py`, `tests/test_terminal_owner_2.py`, `tests/test_source_field_census.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/refusal_routes_report_preflight.py`, `tests/test_attempt_identity_census.py`, `tests/test_admission_parity_census.py`, `tests/test_report_content_contract_2.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_historical_reader_corrections.py`
- New files: none
- Pinned text: `PROTECTED_CHAIN_HEAD_INVALID`, `resume: report Source reports differ from Goal roots`, `has no unique committed verification-chain head`
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The third figure of the OP-08 reading is 0.
- [ ] judgment: **The next lawful input passes the whole way:** a committed implementation report with a wrong previous head and no verification yet builds its `/impl-verify` payload; with a failing verification committed on top, `repair_preflight` admits the repair round; with a clean one, `resume` reads on. One test drives all three.
- [ ] judgment: `SameStateTests` now compares `guide_chain` for every history both readers accept.
- [ ] judgment: The committed forms stay readable: a head correction, a `Source reports` restatement, a legacy supersession wording and a retried blocked report each keep their test.
- [ ] judgment: A draft with a wrong previous head or a wrong `Source reports` is still refused.
- [ ] judgment: `git grep -nE '_guide_links|_replan_predecessor|expected_previous_head|_observation_verification_head|_refuse_successor_guide|_refuse_replan_forks|correct_head|correct_source|_source_correction\b' -- tools` prints nothing.
- [ ] judgment: The 39 tests of the row IMPL-10 in `### Tests that change` have a new expectation or are named in the report with the rule that replaces them.
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).
- [ ] judgment: In one pass, the test modules of the Scope and `tests.test_inner_redispatch`, `tests.test_replan_admission_e2e`, `tests.test_terminal_owner_3` and `tests.test_round_evidence` pass.

#### Edge cases

- Two guides from one head are a contradiction in the state and a refusal at a launch, with the same two paths named.
- A staged replan guide is still judged at the staged gate as it will read once committed.

#### Test scenarios

- **Unit:** The adapter returns the machine's segments for a first guide, an IV replan, an EFF replan and a chain with a blocked report.
- **Integration:** `repair-preflight` prints the same admission as before for the replan and effect fixtures of `tests/test_round_close_2.py` and `tests/test_round_close_effect_branch.py`.

#### Dependencies

- Blocked by: IMPL-1, IMPL-8, IMPL-9
- Blocks: IMPL-11

### IMPL-11: the leftovers of the closing path go

**Source:** `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08`
**Severity/Priority:** medium
**Workstream:** D — one chain, and what becomes redundant
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** tests/test_review_cycle_change_brief_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,640 tests across 197 modules, `python3 tools/concurrent_test_run.py` at `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11), every module exit 0, 12,292 s of module time (the release's own full gate, this host's gate-timing log, 2026-12-23 12:57 UTC). Historical; the seconds size the run and are no threshold. modules: tests.test_observation_zero 3.9 s, tests.test_launch_preconditions 25.6 s, tests.test_review_cycle_phase_contract 10.9 s, tests.test_round_evidence 165.6 s, tests.test_attempt_identity_census 43.9 s

#### Context

What earlier repairs left beside the readers they replaced: the guard's output is printed and parsed back (`open_refs`, `_scoped_guard_outputs`, `_guard_output`, `guard_card_states`, `_closed_refs`); four functions read one supersession sentence with four strictness levels; a report's role is taken from its file name when its content is silent (v121, v167 `CR-01`); `tools/wave_driver.py` keeps a wrapper without a caller (v157); a command renderer has routes no tool uses; a module asks its own checkout whether it has an option it has.

**Owner after the repair:** the guard's analysis in the same process, one lenient supersession reader with one strict question for a new report, and the content of a report.

#### Reading at guide time

The first figure must now stand below the one at the base commit.

`docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08` — Read how: `python3 -c "import ast,subprocess as s,sys;from pathlib import Path;n=lambda *g:sum(isinstance(x,ast.stmt) for p in g for f in Path().glob(p) for x in ast.walk(ast.parse(f.read_text())));print({'statements, tools and references':n('tools/*.py','references/*.py'),'statements, the replay files':n('tools/round_close.py','references/review-cycle-phase-contract.py','tools/cycle_fold.py'),'correction commands':sum(s.run([sys.executable,'tools/round_close.py',c,'--help'],capture_output=True).returncode==0 for c in ('correct-head','correct-source'))})"` — from the toolkit root

Value at emission: `{'statements, tools and references': 47355, 'statements, the replay files': 7282, 'correction commands': 2}` at `8d5489a1`; target: the first figure is below the figure at the base commit, the second is below 7282, the third is 0

#### What to do

1. **Guard output.** `observe`, `resume_machine` and `render_progress` take open, closed and card rows from the analysis. An analysis that cannot be made is an error, never an empty set. A set that has no source finding at all is still refused.
2. **Supersession.** One reader returns the declared predecessor of a report. The strict question, exactly one sentence of the canonical form, is asked of a new report only. `_legacy_superseded_report`, `_committed_supersession`, `committed_supersession` and `_scan_supersession` go; the committed legacy wording stays readable.
3. **Role.** `_is_implementation_report` answers from content. `_glob_role_admits`, `ROLE_GLOB` and `report_role` in the phase contract go. A report without Card results is no implementation report, whatever its name.
4. **Renderer.** Reduce `plan_implementation_invocation` to the one repair command `_repair_invocation` needs, and drop `ImplementationRoute` and `ImplementationInvocation`. `references/review-cycle-scheduling.md` then names `repair_invocation` in the output of `resume`.
5. **Small ones.** `_entries`, `_open_refs_or_empty`, `attempt_rounds`, `goal_source_roots`; `dispatcher_forwards_capture_owner` with its probe; `_gap_commits_admitted` in `tools/wave_driver.py` with its key in `tests/refusal_routes_wave_driver.py`.
6. **The list.** Give the report one table: every item W1 deleted, the review or commit it came from, its statement count before, and what replaced it. Say in the same table what stays for W2: the ledger-row replay, `_refuse_scoped_outcomes`, `_needs_replay_inputs` and the machine.
7. `CLAUDE.md`: the structure list gains `tools/cycle_fold.py`; the paragraphs on `resume`, on the chain head and on the post-stop readings describe the state after W1. No version line changes.

Reuse: `finding_guard.open_findings`, `closed_findings`, `card_states`; `superseded_report`

#### Scope

- Files: `tools/cycle_fold.py`, `tools/round_close.py`, `tools/report_preflight.py`, `tools/wave_driver.py`, `references/review-cycle-phase-contract.py`, `references/review-cycle-scheduling.md`, `CLAUDE.md`, `tests/test_cycle_fold.py`, `tests/test_observation_zero.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_launch_preconditions.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_round_evidence.py`, `tests/test_attempt_identity.py`, `tests/test_attempt_identity_census.py`, `tests/test_source_field_census.py`, `tests/test_launch_outcome_routes.py`, `tests/test_terminal_effect_branch.py`, `tests/test_terminal_owner_3.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/refusal_routes_wave_driver.py`
- New files: none
- Omitted on purpose: `tools/round_evidence.py`; its `_needs_replay_inputs` serves two launch checks that stay on the old machine until W2
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-08 reading prints a first figure below 47355, the one at the base, and a second one below 7282; the third stays 0. After a merge of `main` the first is compared with the merged release instead.
- [ ] judgment: The implementation report carries the deletion table, and its sum equals the difference of the first figure plus the statements W1 added.
- [ ] judgment: The cumulative diff adds no exemption list, no date gate, no version comparison and no tolerance branch.
- [ ] judgment: A guard analysis that fails makes `observe` exit 1 without writing a row.
- [ ] judgment: A committed report in the legacy supersession wording still counts as one attempt with its predecessor.
- [ ] judgment: `python3 tools/skill_payload_budget.py` exits 0.
- [ ] judgment: The 14 tests of the row IMPL-11 in `### Tests that change` have a new expectation or are named in the report with the rule that replaces them.
- [ ] judgment: Every deleted test has its answer in the report, or stands there by name without one (`### Tests that change`, **Deleted tests**).
- [ ] judgment: In one pass, the test modules of the Scope pass.

#### Edge cases

- A tokenless report with Card results is an implementation report.
- A repository without one source finding is refused by `observe`, as today.

#### Test scenarios

- **Unit:** The supersession reader returns the predecessor for the canonical and the legacy sentence, and nothing for a quoted example.
- **Integration:** not testable beyond the unchanged chains, and why: every step removes a second reader of a fact the first reader already returns.

#### Dependencies

- Blocked by: IMPL-5, IMPL-9, IMPL-10
- Blocks: nothing

## The base

W1 starts on 16.13.11 (`8d5489a1e8801adef3f1f8e690ff8483edad7193`). The values of that commit stand where they are used: test baseline, code bytes, statements, readings, open findings.

- **IMPL-7 stands as planned.** At the base `observe` is called by its own command and by `ledger_init`, nowhere else, and no file outside `tools/round_close.py` appends an observation row.
- **The repairs of reviews v187, v188 and v189 are not in the base.** v187 keeps a final close from writing its `collected` stage row, v188 puts a verifier's two gates under one hold, v189 makes a wide test pool take the host. The next release brings them (`## Merges of main`). Without them this cycle only pays more host time.

## Merges of main

**When.** A merge enters at a wave boundary only: the last close has ended, its rows are committed, the tree is clean and no writer is out. The next release goes in after the close of wave 2 and before wave 3 is prepared. That is before the final close and before the first ledger observation O(1), after which a foreign finding could force an empty row, and empty rows count towards a stall. It cannot wait for the writer of wave 3, because the release and IMPL-11 both change `tools/wave_driver.py`. If the release is not out by then, wave 3 starts without it, and `main` is merged at the release of W1.

**Rehearsal.** Do the merge in a scratch clone first and read there:

1. `python3 -m unittest tests.test_cycle_fold` passes. Its `SameStateTests` and the waiting card of IMPL-2 ask `resume` and `repair_preflight` with the merged code.
2. `resume` gives the same answer before and after the merge for one finished cycle of this repository: `python3 tools/round_close.py resume --root . --guide docs/impl-guides/observer-json-removal-impl-guide-20261223-1000.md --verification docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-verify-report-20261223-1255.md --ledger docs/cycle-state/review-cycle-delivery-20261223-1000-ledger-20261223-0950.md --outcome docs/audits/outcome-review-pragmatic-review-report-v183-20261223-1336.md`. It reads complete at the base.
3. `python3 tools/skill_payload_budget.py` exits 0, and the free bytes are enough for wave 3, which takes code out.
4. **Foreign findings.** List the refs that `finding_guard.py open` gains by the merge. With the ledger still at O(0), run `plan-admission` and `prepare` of wave 3 in the clone. If one of them asks for a ledger row first, do not merge; take the question to the coordinator.
5. **Callers.** `git grep -nE 'observe\(|append_row\(|stage_row' -- 'tools/*.py'` on both trees. A call of `observe` or of a stage-row writer that moved or is new goes to a judgment owner before wave 3, because IMPL-7 was built on the old set.
6. **A hold inside a hold** still passes through: with `PLUMBRULE_HOST_GATE_LOCK` set to a scratch path, `python3 tools/host_gate_lock.py run --lock-class heavy -- python3 tools/host_gate_lock.py run --lock-class heavy -- true` exits 0.

**The merge.** `git merge --no-ff --no-commit <tag>`, then commit with `tools/plumbrule-env python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --message-file <file>`, so that both parents stay. Call the result `M`. On `M`, `finding_guard.py check --root . --base HEAD^1` passes. A figure that `tools/context_budget_rerecord.py check --root .` reports is left to the `context` step of the final close.

**Conflicts to expect.** From the next release: `tools/wave_driver.py`, `references/continuous-mode.md`, `impl-verify/SKILL.md`. From P1: `CLAUDE.md`, `tests/test_wave_driver_2.py`, `tests/test_round_evidence.py`, `tests/test_lifecycle_path_census.py`. From the held-card repair: `resume_machine`, `_admitted_repair_selection`, `DeliveryPhaseMachine`. Where both sides decide the same behaviour, stop and give the question to a judgment owner.

**The final close after a merge** gets no `--collection`: with it, `operator_act_commits` refuses a merge commit between collections. The close finds the earlier waves' collections itself. It gets one pair for every path of `git diff --name-only --no-renames M^1 M`: `--integration-path P --integration-repair "P=merge of <tag> in <full M>"`. A path that an integration repair or a second merge also touches names each commit in its one reason. P1's final close ran this way. `launch-verify` and `launch-outcome` still take every wave's `collect.json`.

**Afterwards.** Repeat the first figure of OP-08 in a checkout of the merged release and compare against that. Refs that only the merge brings are legacy integrity. A later merge of `main`, for P1 or a hotfix, follows the same steps.

## Closing a wave

Run the `close-round` of waves 1 and 2 under one outer hold of the host:

```text
python3 tools/host_gate_lock.py run --lock-class heavy --purpose "W1 close" -- python3 tools/wave_driver.py close-round <N> <run-id> <its other arguments>
```

What a close starts then passes through instead of queueing again. A `HOST_GATE_BUSY`, `HOST_GATE_UNAVAILABLE` or `HOST_GATE_INTERRUPTED` line means that the close did not run.

Only the closes of **waves 1 and 2** need it. Their reached tests run through `concurrent_test_run.run_modules` inside the close, and at the base nothing takes the host for them. The **final** close needs none: since 16.13.11 `close_round` holds the host once for both of its gates (review v186).

## Orchestrator steps outside the repository

No writer runs them, no card depends on them, and no consumer content enters a report: it records counts, verdicts and the names of the copies.

1. **When.** After the final close has integrated wave 3 and before the implementation report is signed; repeat it only if `tools/` or `references/*.py` changed afterwards. An early run over three copies after wave 1 is worth its time, because every later card stands on the fold.
2. **The copies before and after.** In the evidence folder of package P2: `python3 before/before.py run <name> --toolkit /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p2-w1-closing-path --label after`, then `python3 before/before.py diff <name> before after`, one at a time. Take the "before" readings again with 16.13.11 first; the kept ones used `4426b47b`.
3. **The frozen expectations.** All 22 cycles of `expected/expected.json` match on every field (guide, verified, dirty, open targets, spent, complete). 18 of them test the fold independently, 17 different histories; cycles 1, 3, 17 and 20 are reported apart (`expected/INDEPENDENCE.md`). **`dirty` needs one join first:** the expectations list a card that no verification measured under `dirty`, while `resume` keeps the present meaning of `dirty` and lists that card under `owed`. Join `dirty` with the unmeasured cards of `owed`, then compare. Any other difference is a real one.
4. **The 17 stopped cycles** of `probe/stops.txt` still read complete (R14).
5. **`asystent-2` and `ab-test-diagnosis`,** whose `resume` readings are missing so far. A finished cycle that turns to owed goes to the coordinator before the release.
6. **The waiting card:** the copy of `morning-brief-skill` at `b19a35e`. `resume` prints its state and no launch command; `observe` writes the row.
7. **The waiting outcome:** the `observe` and `resume` of the v182 hand-back on the copy at `e6d9a34` end with `"cycle_complete":true`.

It passes when every changed verdict has a rule of the source that explains it and no lawful history is newly refused. Anything else is a defect of the card that owns the rule and goes into a repair round.

## Release steps, outside every card

They follow the cycle and spend no round. The delivery session owns them.

- The release notes carry the sentence "The design prevents 19 of the 37 earlier findings of this class, and part of 5".
- They tell a running cycle: `resume` exits 1 for contradictions and lost content and still prints the state; outcomes need not be named; `correct-head` and `correct-source` are gone and the reports they corrected are accepted; `resume` can read a cycle whose launch is still refused, and then prints the refusal instead of a command.
- They name the two known limits of the source: nobody can check who confirmed a decision, and a printed gap is the only sign of a writer head that never existed.
- `DELIVERY-STATUS.md` states the deletion table and the statement count at the base and at the result.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| One state of a cycle, folded from HEAD, that never refuses | IMPL-1, IMPL-2, IMPL-3 | `tools/cycle_fold.py` `read`, `fold` | IMPL-4, IMPL-7, IMPL-9 |
| One question for a new document, asked before its commit | IMPL-6 | `tools/cycle_fold.py` `refusals` | IMPL-8 |
| One chain reader for a guide | IMPL-1 | `tools/cycle_fold.py` | IMPL-4, IMPL-10 |

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. Writers and the verifier launch only through `tools/wave_driver.py` and the Workflow tool, with explicit model and effort per agent. All three waves belong to this guide's initial `/start-impl` attempt, and its fresh verification completes one delivery round. Each agent works its cards in the order given. No card's Scope names a lifecycle document, so no `corpus-sweep` reader owes a line. The context figures of the skills are re-recorded by the integration step of each close, never by a writer.

Four agents carry eleven cards. Nearly every card edits `tools/round_close.py`, so its line is one agent per wave. The order follows the source: the closing path and the false readings first (waves 1 and 2), then OP-02, the printed gap and the rest of OP-08. IMPL-5 runs in wave 1 beside them because it shares no file and makes the room under the code cap.

**Why waves 2 and 3 stay apart.** A P1 writer with three smaller cards already filled 442,000 tokens of context, and IMPL-6 to IMPL-11 together change 95 tests over 59 files, about twice that work. The close between them is also the only reading that can tell whether the computed rows or the shared chain broke a launch, because the writers do not run the 56 end-to-end modules (7,499 s of module time at the base).

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — IMPL-1 to IMPL-4 share `tools/round_close.py` and the new module, so Agent 1 runs them in sequence
- Relation forced by: extends an artifact a sibling creates — IMPL-2 to IMPL-4 extend `tools/cycle_fold.py`, which IMPL-1 creates
- **Agent 1 — Workstream A: one state of a cycle** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 — files: `tools/cycle_fold.py`, `tests/test_cycle_fold.py`, `tools/round_close.py`, `review-cycle/SKILL.md`, `references/continuous-mode.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_resume_closures.py`, `tests/test_global_gate_resumption.py`, `tests/test_observation_targets.py`, `tests/test_observation_zero.py`, `tests/test_source_reports_correction.py`, `tests/test_source_field_census.py`, `tests/test_admission_parity_census.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/test_continuous_mode_contract.py`, `tests/test_lifecycle_path_census.py`, `tools/round_evidence.py`, `progress-status/SKILL.md`, `tests/test_round_evidence.py` — complexity: L — reasoning: high (resolved from high+standard; IMPL-4 pays the uplift)
- **Agent 2 — Workstream B: dead oracle forms** — IMPL-5 — files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`, `references/divergent-ledger-dispatch.md`, `references/review-cycle-scheduling.md`, `references/report-draft-preflight.md`, `start-impl/SKILL.md`, `CLAUDE.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_attempt_identity_census.py`, `tests/test_goal_loop_contract.py`, `tests/test_prototype_delivery_handoff_contract.py` — complexity: M — reasoning: standard

The kept bundle costs the high tier for IMPL-4. Splitting it off would cost one more wave boundary, with a close that runs nearly the whole suite.

### Guide execution wave 2 (after wave 1)

- Relation forced by: dependency — `refusals` and the computed row use the state of wave 1
- Relation forced by: file ownership — IMPL-6 and IMPL-7 share `tools/round_close.py`, IMPL-6 and IMPL-8 share `tools/report_preflight.py`
- **Agent 3 — Workstream C: asked on the draft** — IMPL-6, IMPL-7, IMPL-8 — requires: Workstream A — files: `tools/cycle_fold.py`, `tools/round_close.py`, `tools/report_preflight.py`, `outcome-review/SKILL.md`, `references/review-lifecycle.md`, `tests/test_cycle_fold.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_report_preflight.py`, `tests/test_report_content_contract.py`, `tests/test_terminal_effect_branch.py`, `tests/test_launch_outcome_routes.py`, `tests/test_outcome_review_achieved_contract.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/refusal_routes_report_preflight.py`, `review-cycle/SKILL.md`, `references/continuous-mode.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_observation_targets.py`, `tests/test_observation_zero.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_close_effect_branch.py`, `tests/test_resume_closures.py`, `tests/test_global_gate_resumption.py`, `tests/test_global_gate_floor_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_terminal_owner_3.py`, `tests/test_continuous_mode_contract.py`, `tests/test_admission_parity_census.py`, `impl-verify/SKILL.md` — complexity: L — reasoning: standard

### Guide execution wave 3 (after wave 2)

- Relation forced by: dependency — IMPL-10 needs the draft checks of IMPL-8 on the chain reader, and IMPL-9 needs `observe` on the state
- Relation forced by: records a measurement over another card's bytes — IMPL-11 states the final statement count, so it is the last card
- **Agent 4 — Workstream D: one chain, and what becomes redundant** — IMPL-9, IMPL-10, IMPL-11 — requires: Workstreams A, B, C — files: `tools/cycle_fold.py`, `tools/worker_terminal_record.py`, `tools/round_close.py`, `progress-status/SKILL.md`, `tests/test_cycle_fold.py`, `tests/test_worker_terminal_record.py`, `tests/test_round_close.py`, `tools/report_preflight.py`, `tools/context_packet.py`, `tools/reader_adjudications.py`, `references/report-draft-preflight.md`, `references/continuous-mode.md`, `CLAUDE.md`, `tests/test_round_close_2.py`, `tests/test_round_close_effect_branch.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_measurement_corrections.py`, `tests/test_source_reports_correction.py`, `tests/test_source_reports_correction_e2e.py`, `tests/test_source_reports_admission_e2e.py`, `tests/test_implementation_authorship.py`, `tests/test_terminal_owner_2.py`, `tests/test_source_field_census.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/refusal_routes_report_preflight.py`, `tests/test_attempt_identity_census.py`, `tests/test_admission_parity_census.py`, `tests/test_report_content_contract_2.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_historical_reader_corrections.py`, `tools/wave_driver.py`, `references/review-cycle-phase-contract.py`, `references/review-cycle-scheduling.md`, `tests/test_observation_zero.py`, `tests/test_launch_preconditions.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_round_evidence.py`, `tests/test_attempt_identity.py`, `tests/test_launch_outcome_routes.py`, `tests/test_terminal_effect_branch.py`, `tests/test_terminal_owner_3.py`, `tests/refusal_routes_wave_driver.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 5 | L | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p2-w1-closing-path` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 3 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p2-w1-closing-path` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 3 | L | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p2-w1-closing-path` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

`references/gate-depth.md` supplies the lane admission. The final integration re-runs all nine readings on the joined tree and requires their targets. It runs `tools/skill_payload_budget.py` and the full published local block of `CLAUDE.md` once and requires every stage green. The test count may fall only by the tests that the report names with their replacing rule. Then come the `## Orchestrator steps outside the repository`. After the implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification (`references/full-measurements.md`). The independent verifier breaks each invariant test once in a managed probe worktree, looks for a second reader of the chain or of "complete" outside the cards' files, and reads the deletion table against the diff. The closing outcome measures all seven effects of the source.

## Handoff

- Source: `docs/audits/operator-findings-20261223-1212-closing-path.md`
- Scope: `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-01`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-02`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-03`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-04`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-05`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-06`, `docs/audits/operator-findings-20261223-1212-closing-path.md#OP-08`, `docs/audits/pragmatic-review-report-v182.md#CR-01`, `docs/audits/pragmatic-review-report-v182.md#CR-03`
- State: `planned`
- Evidence: `uncommitted`; planned against the base `8d5489a1e8801adef3f1f8e690ff8483edad7193` (16.13.11). The nine readings of this guide were run there before the commit, and each printed the value recorded beside it
- Next: `/start-impl docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md`
