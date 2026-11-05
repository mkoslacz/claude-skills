# Implementation guide — 16.12.5: `resume` reads the declared Stall window from the Goal and its parent plan, the delivery-flow e2e module runs as two gate processes, an explicit `launch-verify --cards` drops a receiptless card as the derived selection does, and `observe`'s contradiction refusal names its refs (pragmatic reviews v63 and v64)

**Toolkit version:** 16.12.3
**Source:** `docs/audits/pragmatic-review-report-v63.md`, `docs/audits/pragmatic-review-report-v64.md`
**Generated:** 2026-11-05 01:48 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261105-0120.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.5 delivery. It covers two sources, in this root order:
- `docs/audits/pragmatic-review-report-v63.md`: `CR-01` (⚠️ med.);
- `docs/audits/pragmatic-review-report-v64.md`: `CR-01` (⚠️ med.), `CR-02` (💡 low) and `CR-03` (💡 low).

`docs/audits/operator-decisions-20261105-0031-v63-routing-and-iv01-landed.md#G-191` ships v63 `CR-01` as 16.12.5, its own small package after 16.12.4, with any pragmatic-review findings admitted before this guide is committed. `#G-192` of the same register sets the amended window's floor at 2. `docs/audits/operator-decisions-20261105-0110-v64-joins-16125.md#G-195` admits v64 into this one guide beside v63, all three findings carded, with the reviewer's proposals for v64's two content questions. Both registers are committed at the planning base, and the coordinator releases 16.12.5 under the standing authority of `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`.

The package stamp `0120` is the coordinator's run identity, shared with the parent cycle plan, which the coordinator writes after this guide. It is not a clock reading. This planner wrote this guide on 2026-11-05 from 01:22 CET, after its brief was written at 01:19 CET.

The severity filter is `low`, the floor the coordinator set for this package. All four findings clear it, and each gets one card:
- IMPL-1 plans v63 `CR-01`;
- IMPL-2 plans v64 `CR-01`, IMPL-3 v64 `CR-02` and IMPL-4 v64 `CR-03`.

`python3 references/finding_guard.py open --root .` at the planning base lists 60 refs of 1,722 findings. The four findings of the two sources are four of them, each `unplanned` with `no guide`. None of the other 56 is a recurrence of a carded subject. Each of the 56 rows was read from its own report and matched case-insensitively against each subject's keywords:
- for v63 `CR-01`, `stall`, `global_stall`, `left(n)`, `empty left`, `quiet observation`, `round bound`, `budget amendment`, `terminal stall` and `package field`;
- for v64 `CR-01`, `delivery_flow_e2e`, `delivery-flow`, `e2e`, `1,800`, `1800`, `module bound`, `module_timeout`, `timeout`, `shard`, `split_shards`, `killed`, `wall clock` and `per-module bound`;
- for v64 `CR-02`, `receiptless`, `--cards`, `skipped`, `launch-verify`, `launch_verify`, `missing card receipts`, `required_card_ids` and `collection_card_coverage`;
- for v64 `CR-03`, `contradict`, `target subset`, `target-subset`, `deltas`, `outside the set`, `_resume_observations` and `observe`.

As a control, the scan finds each of the four new rows under its own keywords. Over the 56 rows it matched twelve rows, fifteen times across the four subjects, and none is on a carded subject:
- `stall` matched eight rows. In six of them it is a substring of `install`, `installed` or `installation`: `docs/audits/code-review-report-v15.md#CR-07`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-17`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39` and `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02`. The other two are `docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md#OP-01` and `#OP-02`. Their subject is `tools/terminal_owner.py` `_subject` refusing closing outcomes for a derived stall or bound, and its regression tests, not which window the stall reads.
- `skipped` matched `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-verify-report-20261006-1940.md#IV-01`, a managed probe runner that counts a skipped test as executed.
- `observe` and `contradict` matched six rows in other senses: "observed while round 15 ran" (`docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`), an expected effect that "observes only two constructors" (`docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md#EFF-01`), "a claim the artifact contradicts" (`#IV-18` of the code-review v11 chain above), and the same `#IV-39`, `#IV-02` and probe-runner `#IV-01` rows.

Before it became a card, each subject's lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` that names its mechanism, open or closed. No subject has an attempted cycle, so the convergence gate does not fire. No prior cycle was a paperwork cycle, so the paperwork gate does not fire either:
- v63 `CR-01`, the stall window `K` that no reader reads: no prior finding names it. `docs/audits/operator-findings-20260806-1540.md#OP-01` mentions "the stall window K" only as content the `/goal` condition string must encode against its 4,000-character bound, a different subject. v63's own history: `9fc4a38b` wrote the input row, `6fecfc7b` added `GLOBAL_STALL_WINDOW = 2` without reading it, and `f2ee32e4` added the second reader. Attempted cycles: 0.
- v64 `CR-01`, the delivery-flow module's run time against the 1,800 s module bound. `docs/audits/pragmatic-review-report-v55.md#CR-02` was carded as `docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md#IMPL-6` and closed `verified` by that guide's verification report: it moved the fixture under the excluded work root, so a killed run leaves the checkout clean. It changed `tests/test_delivery_flow_e2e.py`, so it was no paperwork cycle. Its subject was the residue of a kill, not the run time, and v55's `## Priced and kept` priced the time and routed it to the test-cost lens without a card. That routing is not an attempt. The other rows naming the module use it as a test home: `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-01`, which created it, `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-02`, `docs/audits/pragmatic-review-report-v14.md#CR-02`, `docs/audits/pragmatic-review-report-v32.md#CR-06`, `docs/audits/pragmatic-review-report-v41.md#CR-01`, `docs/audits/pragmatic-review-report-v50.md#CR-01` and `docs/audits/pragmatic-review-report-v57.md#CR-01`. `docs/audits/tests-review-report-v2.md#CR-02` split four other modules and closed `verified`: a converged cycle, and the remedy this card follows. Attempted cycles: 0.
- v64 `CR-02`, the receiptless exemption that covers only the derived `launch-verify` selection. `docs/audits/pragmatic-review-report-v7.md#CR-02` introduced the exemption for the derived list (`a958094d`) and closed by the `landed` row of `docs/audits/operator-decisions-20261023-1405-landed-rows-and-op-09-reading.md`, with no card: not attempted. `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md#OP-03` added `blocked` to the exempt outcomes and closed `verified`: a converged cycle. `docs/audits/pragmatic-review-report-v56.md#CR-01` normalised the derived list's spelling (`af35c9fe`), recorded "An explicit `--cards` is unchanged", and closed by G-178's `landed` row, with no card: not attempted. v10 `CR-04` and v12 `CR-02` concern `close`'s capture subset, not `launch_verify`. Attempted cycles: 0.
- v64 `CR-03`, the contradiction refusal that names none of the refs it computed: no prior finding names it. The text arrived with `288cd96e` (2026-09-21) and has not changed since. Attempted cycles: 0.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are listed in `## Triage notes`. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in a production effect:
- IMPL-1's is v63's own reading: its test runs the real `round_close.resume_machine` and the real phase contract over a committed Goal amendment. Every consumer of a cycle's state reconstructs through `resume_machine`, so the NOP consumer cycle that v63 measured can commit a `**Stall window:**` amendment once 16.12.5 ships, and its `resume` then continues past two quiet observations. That consumer's commit is its operator's act. This guide reads no consumer repository.
- IMPL-2's is the round's own integrated whole-tree gate. The runner reports `tests.test_delivery_flow_e2e` with 17 tests and `tests.test_delivery_flow_e2e_2` with 2, each its own module process and each `ok`, so neither was killed at the unchanged 1,800 s bound. The implementation report records each line's seconds from the runner's timing lines, as data.
- IMPL-3's and IMPL-4's are v64's own readings. Each test drives the real `launch_verify` or `observe` over the consumer's shape: a repair's explicit `--cards` naming a zero-padded `skipped` card, and an O(n) target subset still naming a ref that has left the open set.

Each card's new tests fail against the planning base, so reverting any card's fix turns named tests red. IMPL-2 adds no test of its own: its observable is v64 `CR-01`'s structural reading, which reads `19` and `1` at the planning base and `17` and `2` with the fix, and `SplitShardCollectionTests` gains the new shard as a subject.

Planning base and evidence:
- The planning base is `89f324ea61ee144867203207d374d5d98561260c`, the G-195 commit. Every planning reading of this guide ran there, in clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v16125-plan/`. `clone` is the staged-gate clone, and `probe` holds the prototype states. The toolkit read `16.12.3` from `version.txt` when this guide started, and that is the version recorded above. The coordinator commits the 16.12.4 release (`version.txt`, `CHANGELOG.md`, `CLAUDE.md`) after the planning base, and no card changes any of those three files.
- The reviewers' trees match the planning base where the cards read them.
  - v63's reviewer measured at `1e8687f0e6f794a85c44cafcf7ee34c7fca1ab71`. Since then `git diff --stat 1e8687f0 89f324ea` over v63's four files and `references/review-cycle-phase-contract.py` reads one file: `tools/round_close.py` +30/−1, from 16.12.4's `9ef15685` and `71623ba0` (IMPL-1 and IMPL-2 of the 16.12.4 guide, both in `_replay_outcome_group`). v63's hunk is in `resume_machine`, so it still applies (below).
  - v64's reviewer measured at `69dcb97d92ba6d1931c927ae8a48d09dd550c06b`. `git diff --quiet 69dcb97d 89f324ea -- tools tests references` exits 0: the two commits since are v64 itself and the G-195 register.
- The two prototypes are evidence for planning, not deliverables. The cards reuse their approach. Together they touch ten files, nine changed and one new. Each applies at the planning base on its own (`git apply --check` exits 0), and each applies on top of the other, in both orders.
  - v63: `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v63/fix.patch`, SHA-256 `c66fd3bb757e1dd355d625975af6dc9213f524b1b313e2ba051f9d13a4e68734`. `git apply --numstat` reads `references/package-intake.md` +3/−0, `tests/test_round_close.py` +39/−0, `tests/test_round_close_2.py` +56/−0 and `tools/round_close.py` +17/−0. Its `test.log` has SHA-256 `7986fc22ed54be0d0b568de7e80c1b8b45511c0ea64ffed3f1e205ac641a8a1c`.
  - v64: `…/v64/fix.patch`, SHA-256 `a39f1204ffa4451245e4bc0ffb371022eae4330c5e0dbacec16a60d23f00356b`. It reads `tests/test_concurrent_test_run.py` +1/−0, `tests/test_delivery_flow_e2e.py` +10/−97, `tests/test_delivery_flow_e2e_2.py` +109/−0 (new), `tests/test_observation_targets.py` +10/−0, `tests/test_wave_driver.py` +34/−0, `tools/round_close.py` +2/−0 and `tools/wave_driver.py` +4/−2. Its `test.log` has SHA-256 `3737d0810da4a17eecd6499d943655e360dee5249f58233671ee2075f6dc39fa`.
  - The reviewers' logs are carried as data. v63's Run 3 ran the readers of `references/package-intake.md` and the stall terminal tests with its fix (`Ran 67 tests in 343.325s`, `OK`), `TerminalOwnerStallTests` among them. v64's Run 4 ran `tests.test_observation_targets.ObservationTargetAdmissionTests` (`Ran 12 tests`, `OK`) and four base-module e2e tests, `test_skipped_card` among them (`Ran 4 tests`, `OK`). Its Run 5 ran both moved scenarios from the shard (both passed; a `tearDownClass` error was the fixture's status guard catching the reviewer's own mid-run `git add -N`, and the short test reran `OK` on an unchanged index). Its Run 6 ran `tests.test_wave_driver.LaunchVerifyTests` (`Ran 27 tests`, `OK`).
  - With both prototypes applied, this guide ran by name in `probe` v63's three tests, v64's two tests and `tests.test_concurrent_test_run.SplitShardCollectionTests` (`Ran 6 tests`, `OK`), v64 `CR-01`'s structural reading, five neighbours (`Ran 5 tests`, `OK`), `tests.test_wave_driver_routes.WaveDriverRouteTests.test_launch_verify_fills_a_leading_product_gap_before_preflight` (`OK`), the three readers of `references/package-intake.md` (`Ran 4 tests`, `OK`) and `tests.test_lightweight_contract.ProseAssertionSubjectTests` with the new shard staged (`Ran 10 tests`, `OK`). `python3 -m ruff format --check` (`9 files already formatted`) and `python3 -m ruff check` (`All checks passed!`) pass over the nine changed Python files, and `python3 -m mypy tools/round_close.py tools/wave_driver.py` reads `Success: no issues found in 2 source files`. It ran no module whole.
- The whole-tree baseline is the 16.12.4 release gate: `Ran 5952 tests in 3310.4s across 118 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` under `tools/host_gate_lock.py run --` at `69dcb97d`, whose clone's `.git/HEAD` file reads that commit. Its log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16124-full.log` has SHA-256 `9aa668f0a0b0eefd2c7207ac7f0b64f65a02263a7b394e8b796da394bb00191c` and an empty `Failing records:` block, and its quality log ends `QUALITY GATES OK` with eleven `EXIT=0` lines. No `full-gate-run-v1` record is retained beside it.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured 69dcb97d92ba6d1931c927ae8a48d09dd550c06b --head 89f324ea61ee144867203207d374d5d98561260c` exits 1 with `"reusable":false`. It names two changed gate inputs, v64 and the G-195 register. So the baseline sizes the run and is not reused.
  - The 16.12.4 verifier's run `Ran 5952 tests in 3034.9s across 118 modules (0 failed)` at `9f98767e5b32ce8925919d86f0567599c466ecc7` is the same count (record `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-16124-w1b/launch-verify/verifier/full-gate.record.json`, `full-gate-run-v1`, log SHA-256 `93aaba546db40b6321a7f4fa48f0f2e9601d132b22ef384228e3198d37c1651c`). `gate-reuse --measured 9f98767e` exits 1 too, naming seven changed gate inputs: `CLAUDE.md`, v63, v64, the two registers and the 16.12.4 O(1) observation's two ledger files.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261105-0031-v63-routing-and-iv01-landed.md#G-191`: v63 `CR-01` ships as 16.12.5, one guide rooted in v63, with pragmatic-review findings admitted before it is committed (under G-175), delivered, verified and released under G-162. It answers v63's question 1.
- `#G-192` of the same register: `resume` refuses a `**Stall window:**` value that is not an integer of at least 2, as v63's prototype does. It answers v63's question 2.
- `#G-193` of the same register: the NOP consumer does not discharge its `OP-01` and waits for its `IMPL-01`'s verification. That answers v63's question 4 and is relayed to the consumer's session; no row of this repository decides it. v63's question 3 (committing the consumer's 5 → 8 bound raise) is the consumer operator's act.
- `docs/audits/operator-decisions-20261105-0110-v64-joins-16125.md#G-195`: v64's three findings join this one guide beside v63, carded, delivered, verified and released as 16.12.5 under G-162. It answers v64's question 1 with a card rather than an inline repair of `CR-03`, because the 16.12.5 round is owed anyway. Under the overnight instruction of 2026-11-04 23:17 it takes the reviewer's proposal for each content question, both open to the operator's revision: `CR-02` drops a receiptless card from an explicit `--cards` silently (question 2), and `CR-01` moves `test_full_flow` and `test_failed_card_no_bytes` together (question 3).
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: the coordinator releases patch versions without asking again, and every other decision is deferred to the operator.
- `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`: economy and standard implementation under this session's invocation `claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

Choices the sources left to the planner, taken here and not operator decisions:
- **v63 `CR-01` takes the prototype's form.** One read in `resume_machine`, after the machine is built and before the stall replay, mirroring the `Round bound` read and its parent check above it. The contract, its two readers, every `next_action` text and the mandatory-path files are unchanged, as v63 prices them. Its rejected alternatives stay rejected: (b) a `stall-continuation-v1` act, and (c) deleting the stall.
- **IMPL-1 adds one test to the prototype's three.** v63's recommendation names two refusals, "a value below the default or not an integer", and its prototype tests only the first, with `1`. The fourth test refuses `two` and `3.5`. It pins the recommendation's own qualifier and is not a narrower target. At planning, `two`, `3.5` and a backticked `` `3` `` each refused with the exact message under the prototype (IMPL-1's Reading).
- **v63's `references/package-intake.md` sentence is the prototype's.** It names the line, its floor, the Goal/parent equality, its reader, and that the plan's Termination row only displays it. v63's dropped additions stay dropped: a `references/goal-loop.md` template line (a mandatory-path addition, and an absent line already means 2), a `launch-verify --harness-constraint` envelope, and naming the amendment in the STALL `next_action`.
- **v64 `CR-01` takes the prototype's form, as G-195 directs.** `DeliveryFlowFixture` keeps `setUpClass`, `tearDownClass`, `setUp` and every helper and defines no test. The two scenarios move with byte-identical bodies, and the shard reaches the fixture through the module. Raising `MODULE_TIMEOUT_SECONDS` and deleting slow scenarios stay refused on record.
- **v64 `CR-02` takes the prototype's predicate, as G-195 directs.** One filter over `inputs.cards or attempted_cards` that compares `tier.normalise_card(card)` with the receiptless set. It adds no warning and no refusal string; v64 dropped the warning.
- **v64 `CR-03` takes the prototype's two clauses.** The contract's own `ScopeViolation("target subset must be a subset of O(n)")` stays, as v64 prices it.
- **Tiers.** IMPL-1 and IMPL-3 are `standard`: IMPL-1 changes how `resume` reconstructs every cycle's stall stop, and IMPL-3's subject is the protected verifier launch's card selection, which the tier rule keeps at `standard` or above. IMPL-2 is `economy`: it is well-specified mechanical work with an exact Definition of Done in three files and a revert-checkable reading, with no design decision left. No card is `high`: none repeats a `failed` or `partial` card, and none is a new shared mechanism or a cross-module contract rewrite.
- **IMPL-4 is `standard`, although its work is `economy`-grade.** It is two message clauses and one test, but it changes `tools/round_close.py` beside IMPL-1. An `economy` agent of its own would need a second guide execution wave after Agent 1: one more serialization point, close-round and orchestrator gate pass, which costs more than running two lines at `standard`. Inside Agent 1 it takes that agent's one tier, and the plan reader requires a card's own tier to equal its agent's. This guide's first staged-gate run refused the `economy` card inside the `standard` agent with `card IMPL-4 resolves ('economy', 'default'), but wave 1 agent resolves ('standard', 'default')`.
- **Three agents in one wave.** File ownership makes three components: `tools/round_close.py` with its three test modules and `references/package-intake.md`, the delivery-flow modules with `tests/test_concurrent_test_run.py`, and `tools/wave_driver.py` with `tests/test_wave_driver.py`. IMPL-1 and IMPL-4 share `tools/round_close.py`, so they are one agent.
- **The four wave relations, derived for every pair.**
  - No card records a byte count, payload size or headroom figure over a path a sibling rewrites.
  - No card extends an artifact a sibling creates: IMPL-2 creates the one new file and is the only card that writes it.
  - No card's edit moves a value recorded elsewhere. The context-budget one-liner, in its list form, prints `[]` for each of the ten files. No `SKILL.md` changes, so `tools/skill_payload_budget.py`'s figures do not move. `SPLIT_SHARDS` is IMPL-2's own file, and `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` keys only committed guides.
  - No card's subject exists only after a sibling's removal.
- **No two cards' claims conflict.** The e2e scenarios drive the real `resume`, `observe` and `launch-verify` that IMPL-1, IMPL-4 and IMPL-3 change.
  - The fixture's Goal and plan carry no `**Stall window:**` line, so IMPL-1's read is inert there.
  - IMPL-4 changes only a refusal's text, and no scenario expects that refusal (`git grep -n "contradict the recorded set"` finds only the raise).
  - With IMPL-3's predicate, `test_skipped_card` and the moved `test_failed_card_no_bytes` pass (v64's Runs 4 and 5, with its whole patch).

Source assumptions carried into the cards:
- IMPL-1: an operator who amends the window commits the same line in the Goal and its parent plan, as the bound's amendment does. `resume` refuses a mismatch rather than choosing a side. The card tests the reader, not the operator.
- IMPL-2: the runner starts one process per discovered `test*.py` module under one 1,800 s bound per process, and a module killed at the bound reads as a failed module in the gate. That is the runner's existing behaviour, read and not changed.
- IMPL-3: a `skipped` card has no writer delivery, so the verifier reads it from the report's Card results rather than from a collected receipt. `judgment_tier_fields` already takes the report's attempted cards, so the card changes nothing on the verifier's side.
- IMPL-4: an orchestrator that reads the named refs drops them from its next `--target-subset`. That is display text and not testable here.

## Open at planning

- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. The 16.12.4 release commit lands after the planning base and changes none of the ten files the four cards change. If a commit changes any of them before the wave is prepared, the writer starts from the then-current HEAD and re-runs its card's Reading before editing.
- The parent cycle plan `docs/impl-guides/review-cycle-delivery-20261105-0120.md` and this package's live ledger are the coordinator's, written after this guide. Neither exists at the planning base.
- G-195's two content answers stay open to the operator's revision, and are listed here for that review:
  - `CR-02`'s silent drop. v64's alternative refuses an explicit receiptless card by name, for example "IMPL-1 is skipped: omit it from --cards".
  - `CR-01`'s balance. v64's alternative moves `test_full_flow` alone (367 s against 422 s alone).
- **A cost of `CR-01` that v64 did not price.** `tools/concurrent_test_run.py` `discover_modules` starts modules largest source file first, with six jobs on this host. The 4,290 B shard sorts 116th of 119 modules, so it starts near the end of a run.
  - Replaying the 16.12.4 verifier's and release gate's module seconds through that order reproduces their wall clocks: 3,034.7 s against 3,034.9 s measured, and 3,310.1 s against 3,310.4 s.
  - With the split, dividing the module's seconds by v64's measured shares, the shard starts at about 2,562 s and 2,760 s. The replays end 102.5 s and 237.1 s later than without it.
  - Each process stays far below the bound, which is the finding's subject, and no Definition of Done reads wall clock. Moving the sixteen other scenarios into the shard instead would sort it about 54th (its scenario section is 37,318 B). That inverts the two-test move G-195 approved and the 17-and-2 counts this package's production effect names, so this guide does not take it. It is the operator's to choose under G-195's revision clause.
- The NOP consumer applies v63 after 16.12.5 ships. It commits its bound raise and, if it wants one, a `**Stall window:** K` line, equal in its Goal and its parent plan. That is its operator's act, relayed by the coordinator (G-193). This guide reads and changes no consumer repository.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.5) and `CHANGELOG.md` change at the release step, after the four cards are verified and `CLAUDE.md`'s readers run (G-162, G-191, G-195).

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of the two sources: for v63, the stall terminator itself, `_skipped_card_errors`' origin rule, the STALL `next_action` text and `review-cycle/SKILL.md`'s two `K` rows; for v64, subjects 2, 3 and 6, the 1,800 s bound, the slow scenarios and the contract's `ScopeViolation` text;
- every dropped additive recommendation of the two;
- v63's rejected alternatives (b) and (c);
- `references/goal-loop.md`'s Goal-doc template and its `Stall:` guardrail line, which state the default and stay as they are;
- the historical-attestation reader `tools/reader_adjudications.py`, whose Goal comparison admits only a changed `**Round bound:**` integer (IMPL-1's Edge cases).

So no card of this guide changes these files: `references/review-cycle-phase-contract.py`, `references/goal-loop.md`, `references/continuous-mode.md`, `review-cycle/SKILL.md`, `CLAUDE.md`, `tools/concurrent_test_run.py`, `tools/gate_depth.py`, `tools/report_preflight.py`, `tools/round_evidence.py`, `tools/reader_adjudications.py`, `tools/terminal_owner.py` and `tools/global_gate_resumption.py`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v63.md#CR-01` | `round_close.resume_machine`, which every reconstruction of a cycle runs: `round_close.py resume` (`resume`) and `observe` (`_validate_observation_targets`), `round_evidence.py repair-preflight` (`repair_preflight`), `wave_driver.py launch-outcome` (`_validate_outcome_observation`), `terminal_owner._subject`, `observation_correction.correct` and `outcome_measurement_recovery._replay_eligibility`. The window it sets is the one `DeliveryPhaseMachine.record_iteration` and `accept_full_reaudit` compare the empty-left streak with. The operator writes the line through `references/package-intake.md`'s amendment procedure, and a refusal reaches the operator as `round close blocked: …` with exit 1. IMPL-1, Agent 1 | v63 `CR-01` reading, on IMPL-1's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v64.md#CR-01` | `tools/concurrent_test_run.py` in the published gate, which discovers `tests.test_delivery_flow_e2e` and the new `tests.test_delivery_flow_e2e_2` and starts one process for each under its 1,800 s bound. `gate_depth.members_for_depth("full")` admits both, and each module's `setUpClass` checks its own membership. `SplitShardCollectionTests` reads `SPLIT_SHARDS`. IMPL-2, Agent 2 | v64 `CR-01` reading and the round gate's two module lines, on IMPL-2's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v64.md#CR-02` | `wave_driver.launch_verify`, which `wave_driver.py launch-verify` (`main`) runs before every protected verifier launch. Its selection becomes `collect --cards` through `collect_flags`, and `round_evidence.collection_card_coverage` reads it as the required receipts. IMPL-3, Agent 3 | v64 `CR-02` reading, on IMPL-3's Definition of Done | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v64.md#CR-03` | `round_close._resume_observations`, reached by `observe` through `_validate_observation_targets` and `resume_machine(_prospective_observation=…)` once the guide has a verification, and by every `resume_machine` caller above. `main` prints the refusal as `round close blocked: …` and exits 1, before any write. IMPL-4, Agent 1 | v64 `CR-03` reading, on IMPL-4's Definition of Done | Orchestrator integration owner |

Every leg of the four findings is code, from the Goal's field, the module files, the report's Card results and the ledger's target subset to the refusal, the runner's module lines and `collect`'s argv. Three legs are not code:
- an operator committing a `**Stall window:**` line in a Goal and its parent plan (IMPL-1), which is an act;
- the gate host's load, which decides each module's seconds (IMPL-2);
- an orchestrator acting on IMPL-4's named refs, which is display.

Each card's Edge cases names its own.

## Cards

### IMPL-1: `resume` reads the declared `**Stall window:**` from the Goal and its parent plan, so a raised window lifts a stall stop

**Source:** `docs/audits/pragmatic-review-report-v63.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — `round_close` reads the declared stall window and names the contradiction's refs
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5952 tests in 3310.4s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `69dcb97d92ba6d1931c927ae8a48d09dd550c06b` (the 16.12.4 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16124-full.log`, SHA-256 `9aa668f0a0b0eefd2c7207ac7f0b64f65a02263a7b394e8b796da394bb00191c`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; two gate inputs changed, v64 and the G-195 register), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_round_close_2` 598.4 s, `tests.test_round_close` 377.9 s, `tests.test_goal_loop_contract` 141.0 s, `tests.test_full_measurements_contract` 1.9 s; the seconds figures are retained only to size the run.

#### Context

`references/review-cycle-phase-contract.py` fixes `DeliveryPhaseMachine.GLOBAL_STALL_WINDOW = 2`. The ordinary observation's stall check in `record_iteration` and the full re-audit's in `accept_full_reaudit` both read it as `self.GLOBAL_STALL_WINDOW`. `review-cycle/SKILL.md` `## Input` declares a per-cycle "stall window `K`" (an integer, default 2), and its `## Termination` template prints `{K}`. No reader reads a plan or Goal value, so a plan that records `K = 4` gets 2 with no warning.

`tools/round_close.py` `resume_machine` already reads the neighbouring `**Round bound:**` from the Goal through `_package_field`, and refuses `resume: parent cycle Round bound differs from Goal` when the parent plan's value differs. `references/package-intake.md` `**Budget amendment.**` is that value's amendment procedure. Every reconstruction of a cycle runs `resume_machine`: `resume` and `observe`, `repair-preflight`, `launch-outcome`, the terminal owner, the observation correction and the not-read recovery (the seven call sites the Requirement trace names). So one read there sets the window for all of them.

v63 measured the price on the NOP consumer cycle (toolkit 16.12.3). Its O(1) left 5 refs, and its O(2) left none. If O(3) leaves none too, the cycle ends `BLOCKED` on `STALL`, and `resume` then refuses every later round as "follows the terminal stall stop". That would happen although the operator decided to continue and approved a bound of 8. No act continues a `STALL`: `resume_global_gate` requires `StopReason.GLOBAL_GATE`. G-191 ships the read as 16.12.5, and G-192 keeps the floor at 2, so an amendment can only lift a stop and never create one.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v63.md#CR-01` — Read how: From the repository root: `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_raised_stall_window_resumes_past_two_quiet_observations`. The observable is the exit status of a test the card adds over the real `round_close.resume_machine` and the real phase contract. Its revert probe: with `tools/round_close.py` at `1e8687f0`, the same test errors with `RoundCloseError: resume: delivery round 5 follows the terminal stall stop; history after a stop is contradictory`

Value at emission: At `1e8687f0e6f794a85c44cafcf7ee34c7fca1ab71` the test is absent. With the test added and the code at that commit: `ERROR`, `RoundCloseError: resume: delivery round 5 follows the terminal stall stop; history after a stop is contradictory` (`test.log`, Run 1). With `fix.patch`: `ok` (Run 2)

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. This lead carries the cell's command, so the final close runs it:

`tools/round_close.py` — From the repository root run `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_raised_stall_window_resumes_past_two_quiet_observations`. This is an exact structural reading: the exit status of the test.

Re-run at the planning base `89f324ea`:
- as it stands: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'RoundCloseReplanResumeTests' has no attribute 'test_a_raised_stall_window_resumes_past_two_quiet_observations'`;
- with the prototype's test hunks and the code at the planning base (`probe`): the test reads `ERROR`, `RoundCloseError: resume: delivery round 5 follows the terminal stall stop; history after a stop is contradictory`. The prototype's two other tests fail: `test_a_stall_window_below_the_default_is_refused` with `AssertionError: "^resume: Stall window must be an integer of at least 2$" does not match "resume: delivery round 5 follows the terminal stall stop; history after a stop is contradictory"`, and `test_resume_refuses_a_parent_stall_window_that_differs_from_the_goal` with `AssertionError: RoundCloseError not raised`;
- with both prototypes applied (`probe`): all three read `ok`.

Planning checks, run under the published gate's interpreter:
- v63's `fix.patch` applies at the planning base (`git apply --check` exits 0), on top of v64's and under it. 16.12.4 changed `tools/round_close.py` only in `_replay_outcome_group`, and v63's hunk lands in `resume_machine` after both machine constructions (the `rehydrate_committed_ledger_cost` cost baseline and the plain `DeliveryPhaseMachine`) and before the `stopped` replay.
- A scratch test over the prototype gave the fourth test's values, `two` and `3.5`, plus a backticked `` `3` ``, each its own fresh fixture. Each was refused with exactly `resume: Stall window must be an integer of at least 2` (`Ran 1 test`, `OK`). The scratch file was removed.
- With both prototypes applied, three neighbours pass by name: `test_a_delivery_round_after_a_replayed_stall_is_refused` and `test_a_replan_after_a_replayed_stall_is_refused` of `RoundCloseReplanResumeTests`, and `RoundCloseResumeTests.test_resume_refuses_pending_budget_and_parent_bound_drift`.
- `references/package-intake.md` is read by three test classes: `tests.test_full_measurements_contract.RoundBoundAmendmentTests` (substrings after `**Budget amendment.**`), `tests.test_goal_loop_contract.PackageIntakeTargetFindingsTests` and `tests.test_round_close.LedgerInitInstructionTests`. Each asserts sentences this card leaves unchanged, and all three pass with the prototype (`Ran 4 tests`, `OK`).
- `grep -c '\*\*Stall window:\*\* K' references/package-intake.md` prints `0` (exit 1) at the planning base and `1` with the prototype. Its negative control over `references/goal-loop.md` prints `0`.
- `git grep -n -i "stall window"` outside `docs/` finds no reader of a value: the two `review-cycle/SKILL.md` rows, a third sentence there in another sense ("the stall window never fires"), `references/continuous-mode.md`'s "the stall window [is] unchanged" on resume, a `CHANGELOG.md` line and three test lines. Each stays true after the card.

#### What to do

1. In `resume_machine` (`tools/round_close.py`), read the optional `**Stall window:**` package field from the Goal with `_package_field`, the reader the `Round bound` above it uses. Do it after the phase machine is built in either branch and before the stall replay begins.
2. When the package names a real parent cycle, refuse with exactly `resume: parent cycle Stall window differs from Goal` when the parent plan's field differs from the Goal's, exactly as the bound's check does. A line on one side only differs too.
3. When the Goal carries the field, refuse with exactly `resume: Stall window must be an integer of at least 2` when the value is not a run of ASCII digits or is below the machine's own `GLOBAL_STALL_WINDOW` default. Format the floor from that default. Otherwise set the built machine's window to the integer. Leave the class constant, both contract readers and every `next_action` text unchanged.
4. In `references/package-intake.md`, after the `**Budget amendment.**` paragraph's last sentence ("emit it again from the amended Goal before the next attempt."), add the prototype's sentence. It says that the stall window `K` (default 2) is amended the same way: one `**Stall window:** K` line, an integer of at least 2, equal in the Goal and its parent plan, which `round_close.py resume` reads. So a raised `K` lifts a stall stop as a raised bound lifts BOUND, and the plan's Termination row only displays it. Change no other byte of the file.
5. In `tests/test_round_close_2.py` `RoundCloseReplanResumeTests`, add a helper that builds the class's replayed-stall history, whose O(2) and O(3) both leave nothing, with an optional `**Stall window:**` line inserted after the Goal's `**Round bound:** 6`. Then add three tests:
   - `test_a_raised_stall_window_resumes_past_two_quiet_observations`: with `3`, `resume` replays round 5 with no stop, and `(machine.terminal_reason, result["stop_reason"], machine.GLOBAL_STALL_WINDOW)` equals `(None, None, 3)` by `assertEqual`;
   - `test_a_stall_window_below_the_default_is_refused`: with `1`, `assertRaisesRegex` on `^resume: Stall window must be an integer of at least 2$`;
   - `test_a_stall_window_that_is_not_an_integer_is_refused`: `two` and `3.5`, each in its own `subTest` over its own fresh fixture, refused with the same anchored message.
6. In `tests/test_round_close.py` `RoundCloseResumeTests`, add `test_resume_refuses_a_parent_stall_window_that_differs_from_the_goal`. The Goal carries `**Stall window:** 4` after `**Round bound:** 50`, and a parent plan carries the Goal's package lines without the window, with the guides and the ledger pointing at it. Assert `assertRaisesRegex` on `^resume: parent cycle Stall window differs from Goal$`.
7. Leave `references/review-cycle-phase-contract.py`, `review-cycle/SKILL.md`, `references/goal-loop.md` and `references/continuous-mode.md` byte-identical. Do not change `_resume_observations`, which IMPL-4 changes.

Follow the pattern in: the `Round bound` read and its parent check in `resume_machine`, and the replayed-stall history of `test_a_delivery_round_after_a_replayed_stall_is_refused`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v63/fix.patch` (SHA-256 `c66fd3bb757e1dd355d625975af6dc9213f524b1b313e2ba051f9d13a4e68734`) carries steps 1 to 3 in its `tools/round_close.py` hunk, step 4 in its `references/package-intake.md` hunk, and the helper and the first two tests of step 5 and step 6 in its test hunks. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_close` or `tests.test_round_close_2` whole: each takes several minutes on this host.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_close.py`, `references/package-intake.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `resume_machine` reads the optional `**Stall window:**` field from the Goal with `_package_field`, after the machine is built and before the stall replay. With a real parent cycle it refuses `resume: parent cycle Stall window differs from Goal` when the parent plan's value differs. It refuses `resume: Stall window must be an integer of at least 2` for a value that is not ASCII digits or is below the default, and otherwise the built machine's `GLOBAL_STALL_WINDOW` is that integer. With no line the window stays 2, and `references/review-cycle-phase-contract.py` is byte-identical.
- [ ] `test_a_raised_stall_window_resumes_past_two_quiet_observations`, `test_a_stall_window_below_the_default_is_refused` and `test_a_stall_window_that_is_not_an_integer_is_refused` exist in `RoundCloseReplanResumeTests`, and `test_resume_refuses_a_parent_stall_window_that_differs_from_the_goal` in `RoundCloseResumeTests`. All four pass, the resume tuple asserted whole with `assertEqual` and each refusal with an anchored `assertRaisesRegex`. With `tools/round_close.py` at the planning base, the first errors with `RoundCloseError: resume: delivery round 5 follows the terminal stall stop; history after a stop is contradictory` and the other three fail.
- [ ] `references/package-intake.md`'s `**Budget amendment.**` paragraph ends with step 4's sentence, and no other byte of the file changes. `grep -c '\*\*Stall window:\*\* K' references/package-intake.md` prints `1` (`0` at the planning base), and the same command over `references/goal-loop.md` prints `0`.
- [ ] The three neighbours this card's Reading names pass unchanged, and so do `tests.test_full_measurements_contract.RoundBoundAmendmentTests`, `tests.test_goal_loop_contract.PackageIntakeTargetFindingsTests` and `tests.test_round_close.LedgerInitInstructionTests`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v63 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK` (the test is absent at the planning base, and errors on the stall stop with the planning base's code). Its subject is the real `round_close.resume_machine` and phase contract over a committed Goal amendment. Every consumer of a cycle's state reconstructs through that function, so the NOP consumer's amended Goal and plan are read the same way after the release.

#### Edge cases
- A Goal and parent plan with no `**Stall window:**` line keep the window at 2, so every committed cycle replays as before: `test_a_delivery_round_after_a_replayed_stall_is_refused` and `test_a_replan_after_a_replayed_stall_is_refused` pass unchanged.
- A lowered window is refused rather than applied, so an amendment never turns committed history after an earlier quiet streak into "contradictory history": `1` refuses with the floor message.
- A value that is not ASCII digits, such as `two` or `3.5`, refuses with the floor message, and none is parsed loosely. A backticked `` `3` `` refuses the same way, so the window is written bare, as the bound is.
- A parent plan whose value differs from the Goal's refuses in either direction. A Goal line with no parent line, and a parent line with no Goal line, both refuse with the parent message.
- Two `**Stall window:**` lines in one file refuse with `_package_field`'s existing `package: duplicate Stall window metadata`.
- With `**Stall window:** 3`, a third consecutive quiet observation still stops the cycle on `STALL`. The contract's two readers compare the streak with the machine's own window, and the card leaves that comparison as it is.
- Every caller the Requirement trace names reads the same window through `resume_machine`, so none of them needs an edit of its own.
- A fresh historical closure attestation compares its Goal between its measured head and HEAD and admits only a changed `**Round bound:**` integer (`tools/reader_adjudications.py` `_BUDGET_FIELD`). A `**Stall window:**` line committed inside that span therefore refuses there with `fresh historical attestation source or Goal changed`, as any other Goal byte already does. The source names no change to that reader, and the card makes none.

#### Test scenarios
- **Integration:** over the replayed-stall history whose O(2) and O(3) leave nothing, a committed `**Stall window:** 3` makes `resume` return `(None, None, 3)`. With the planning base's code the same call raises `RoundCloseError: resume: delivery round 5 follows the terminal stall stop; history after a stop is contradictory`.
- **Integration:** `1`, `two` and `3.5` each refuse `resume: Stall window must be an integer of at least 2`. A Goal value beside a parent plan without one refuses `resume: parent cycle Stall window differs from Goal`, and with the planning base's code that test fails `RoundCloseError not raised`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: The delivery-flow e2e module runs as two gate processes: `test_full_flow` and `test_failed_card_no_bytes` move unchanged into a `_2` shard

**Source:** `docs/audits/pragmatic-review-report-v64.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — the delivery-flow e2e module splits into a `_2` shard
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5952 tests in 3310.4s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `69dcb97d92ba6d1931c927ae8a48d09dd550c06b` (the 16.12.4 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16124-full.log`, SHA-256 `9aa668f0a0b0eefd2c7207ac7f0b64f65a02263a7b394e8b796da394bb00191c`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; two gate inputs changed, v64 and the G-195 register), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_delivery_flow_e2e` 1,595.5 s for 19 tests, `tests.test_concurrent_test_run` 5.8 s, `tests.test_lightweight_contract` 50.4 s; the seconds figures are retained only to size the run.

#### Context

`tests/test_delivery_flow_e2e.py` runs the whole delivery-flow suite in one gate process: `DeliveryFlowE2ETests` holds `setUpClass`, the helpers and all 18 scenarios, beside `FixtureResidueTests`. `tools/concurrent_test_run.py` starts one process per module under `MODULE_TIMEOUT_SECONDS = 1800.0`, and a module killed there fails the gate, which is then rerun whole. v64 read the module killed at 1,800.03 s (`38ae17fb`) and 1,800.04 s (`8beb577f`), and at 1,795.4 s and 1,785.7 s on two other runs. At the 16.12.4 release gate it read 1,595.5 s (this card's Test baseline). v64 measured it alone with `--durations 0` at 791.1 s: `test_full_flow` 367.3 s, then `test_discharged_partial` 105.5 s and the two mid-round tests 99.8 s and 93.9 s, while the other 15 tests took 124.7 s together.

The recorded remedy is a `_2` shard. `docs/audits/tests-review-report-v2.md#CR-02` split four other modules that way without raising the bound, and `CLAUDE.md` keeps the bound at 1,800 s: "Slow modules are split by `TestCase` into `_2` shards that reach the original module by attribute". `tests/test_concurrent_test_run.py` `SPLIT_SHARDS` lists the shards, and `SplitShardCollectionTests` asserts that each listed shard collects only tests defined in itself. The fixture's `setUpClass` checks that the literal `"tests.test_delivery_flow_e2e"` is in `gate_depth.members_for_depth("full", ROOT)`. A shard must prove its own membership instead, and `references/gate-depth.md` puts an undeclared module in `full`.

G-195 takes v64's proposal: move `test_full_flow` and `test_failed_card_no_bytes` (390.3 s together alone, against 399.2 s for the rest).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v64.md#CR-01` — Read how: From the repository root: `python3 -c "import sys,unittest;sys.path.insert(0,'.');f=lambda s:[x for t in s for x in (f(t) if isinstance(t,unittest.TestSuite) else [t])];[print(m,len(c),sorted({type(t).__name__ for t in c})) for m in ('tests.test_delivery_flow_e2e','tests.test_delivery_flow_e2e_2') for c in [f(unittest.TestLoader().loadTestsFromName(m))]]"`. This is an exact structural reading of the unittest loader, the collection the runner starts one process for per module. The bound's own effect is read from the next whole-tree gate's two module rows in `~/.local/state/plumbrule/gate-timings.jsonl`

Value at emission: At `69dcb97d`: `tests.test_delivery_flow_e2e 19 ['DeliveryFlowE2ETests', 'FixtureResidueTests']` and `tests.test_delivery_flow_e2e_2 1 ['_FailedTest']` (the module does not exist). With `fix.patch`: `17 ['DeliveryFlowE2ETests', 'FixtureResidueTests']` and `2 ['DeliveryFlowSlowE2ETests']` (Reading R-3, `test.log` Run 3). The last module row in the gate is 1,785.7 s at `52507a6d`

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. This lead carries the cell's command, so the final close runs it:

`tests/test_delivery_flow_e2e.py` — From the repository root run `python3 -c "import sys,unittest;sys.path.insert(0,'.');f=lambda s:[x for t in s for x in (f(t) if isinstance(t,unittest.TestSuite) else [t])];[print(m,len(c),sorted({type(t).__name__ for t in c})) for m in ('tests.test_delivery_flow_e2e','tests.test_delivery_flow_e2e_2') for c in [f(unittest.TestLoader().loadTestsFromName(m))]]"`. This is an exact structural reading of the unittest loader.

Re-run at the planning base `89f324ea`:
- as it stands: `tests.test_delivery_flow_e2e 19 ['DeliveryFlowE2ETests', 'FixtureResidueTests']` and `tests.test_delivery_flow_e2e_2 1 ['_FailedTest']`;
- with both prototypes applied (`probe`): `tests.test_delivery_flow_e2e 17 ['DeliveryFlowE2ETests', 'FixtureResidueTests']` and `tests.test_delivery_flow_e2e_2 2 ['DeliveryFlowSlowE2ETests']`.

Planning checks, run under the published gate's interpreter:
- With both prototypes applied, `tests.test_concurrent_test_run.SplitShardCollectionTests` passes. With one line added to the shard that imports `DeliveryFlowE2ETests` by name, it fails `AssertionError: Lists differ: ['tests.test_delivery_flow_e2e', 'tests.test_delivery_flow_e2e_2'] != ['tests.test_delivery_flow_e2e_2']`. The shard was restored afterwards.
- With both prototypes applied, `gate_depth.members_for_depth("full", ROOT)` lists `tests.test_delivery_flow_e2e` and `tests.test_delivery_flow_e2e_2`.
- With the shard staged, so that the prose sweep's `git ls-files` sees it, `tests.test_lightweight_contract.ProseAssertionSubjectTests` passes (`Ran 10 tests`, `OK`). The moved methods assert with `assertEqual` only.
- Outside `docs/` and the module, the module's path is named by `CHANGELOG.md`, `CLAUDE.md` and one historical commit's path list in `tests/test_lifecycle_gate_dispatch.py`. Each stays true, and none of them names `DeliveryFlowE2ETests` or `DeliveryFlowFixture`.
- `discover_modules` sorts the 4,290 B shard 116th of 119 modules, with six jobs on this host. `## Open at planning` carries what that order costs a run.

#### What to do

1. In `tests/test_delivery_flow_e2e.py`, rename the fixture half of `DeliveryFlowE2ETests` to `DeliveryFlowFixture(unittest.TestCase)`. It keeps `setUpClass`, `tearDownClass`, `setUp` and every helper, defines no test, and its docstring says the shard reaches it by attribute.
2. In `setUpClass`, check `cls.__module__` rather than the literal module name against `gate_depth.members_for_depth("full", ROOT)`, so each module proves its own `full` membership. Keep the `AssertionError` text.
3. Keep every other scenario in `DeliveryFlowE2ETests(DeliveryFlowFixture)` in this module, with byte-identical bodies.
4. Create `tests/test_delivery_flow_e2e_2.py`, with a module docstring that says why the shard exists. It imports the base module as a module (`from tests import test_delivery_flow_e2e as base`), never a `TestCase` by name. Its one class is `DeliveryFlowSlowE2ETests(base.DeliveryFlowFixture)`. Move `test_full_flow` and `test_failed_card_no_bytes` into it, with byte-identical bodies.
5. Add `"tests.test_delivery_flow_e2e_2"` to `SPLIT_SHARDS` in `tests/test_concurrent_test_run.py`.
6. Leave `FixtureResidueTests`, `fixture_parent()`, the fixture prefix and `tearDownClass`'s status comparison byte-identical. Do not change `tools/concurrent_test_run.py`, `tools/gate_depth.py` or any gate depth declaration.

Follow the pattern in: the existing `_2` shards that `SPLIT_SHARDS` lists, such as `tests/test_round_close_2.py`, which reaches its base module as `base`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v64/fix.patch` (SHA-256 `a39f1204ffa4451245e4bc0ffb371022eae4330c5e0dbacec16a60d23f00356b`) carries steps 1 to 5 in its `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py` and `tests/test_concurrent_test_run.py` hunks. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_delivery_flow_e2e` or `tests.test_delivery_flow_e2e_2` whole, and never `test_full_flow` alone: they take many minutes on this host. Never stage a file while a delivery-flow test runs, because the fixture's status guard reads the checkout's status before and after its class.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tests/test_delivery_flow_e2e.py`, `tests/test_concurrent_test_run.py`
- New files: `tests/test_delivery_flow_e2e_2.py`
- Dependencies: none

#### Definition of Done
- [ ] v64 `CR-01`'s reading prints `tests.test_delivery_flow_e2e 17 ['DeliveryFlowE2ETests', 'FixtureResidueTests']` and `tests.test_delivery_flow_e2e_2 2 ['DeliveryFlowSlowE2ETests']` (`19` and `1 ['_FailedTest']` at the planning base).
- [ ] `test_full_flow` and `test_failed_card_no_bytes` exist only in `DeliveryFlowSlowE2ETests`, with bodies byte-identical to the planning base's. `DeliveryFlowFixture` defines no test method, and every other scenario body in `tests/test_delivery_flow_e2e.py` is byte-identical.
- [ ] `setUpClass` checks `cls.__module__` against `gate_depth.members_for_depth("full", ROOT)`, and the shard imports `tests.test_delivery_flow_e2e` as a module and no `TestCase` by name.
- [ ] `SPLIT_SHARDS` lists `tests.test_delivery_flow_e2e_2`, and `tests.test_concurrent_test_run.SplitShardCollectionTests` passes. With a by-name import of `DeliveryFlowE2ETests` added to the shard, it fails `Lists differ`.
- [ ] `tests.test_delivery_flow_e2e.FixtureResidueTests` and `tests.test_lightweight_contract.ProseAssertionSubjectTests` pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: in the round's integrated whole-tree gate, the runner's module lines read `tests.test_delivery_flow_e2e  17 tests  ok` and `tests.test_delivery_flow_e2e_2  2 tests  ok`. Each is its own module process, and neither is killed at the unchanged 1,800 s bound, which would read as a failed module. The implementation report records both lines with their seconds, as data and never as a threshold. At the planning base the gate has one such line, `tests.test_delivery_flow_e2e  19 tests  ok`, at 1,595.5 s.

#### Edge cases
- Each module's `setUpClass` builds its own base package, which v64 measured at about 1.6 s of CPU more per gate.
- In the shard's process, `tests.test_delivery_flow_e2e` is imported as a module. Its module names (`GUIDE`, `GOAL`, `fixture_parent()`) and every helper resolve there, so a scenario that patches `tests.test_delivery_flow_e2e.GUIDE` keeps patching the module its fixture reads. The two moved scenarios patch nothing.
- A shard that imports `DeliveryFlowE2ETests` by name collects its seventeen tests a second time, and `SplitShardCollectionTests` fails by name.
- With the literal membership check kept, the shard would check the base module's membership instead of its own. `cls.__module__` makes the shard's `setUpClass` fail if the shard ever leaves the `full` depth.
- The shard sorts 116th of 119 by source size, so the runner starts it near the end. That decides when it starts, never whether it passes, and no Definition of Done bullet reads it.
- Not testable here, and why: whether a loaded host keeps each process below the bound. That is the final gate's reading, and the Definition of Done reads the gate's module lines.

#### Test scenarios
- **Unit:** the unittest loader collects 17 tests from `DeliveryFlowE2ETests` and `FixtureResidueTests` in the base module and 2 from `DeliveryFlowSlowE2ETests` in the shard. A by-name import of `DeliveryFlowE2ETests` into the shard fails `SplitShardCollectionTests` with `Lists differ`.
- **Integration:** in the whole-tree gate, both delivery-flow modules read `ok` with 17 and 2 tests.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: An explicit `launch-verify --cards` drops a receiptless card from the collection, as the derived selection does

**Source:** `docs/audits/pragmatic-review-report-v64.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** C — an explicit `launch-verify --cards` drops receiptless cards
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5952 tests in 3310.4s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `69dcb97d92ba6d1931c927ae8a48d09dd550c06b` (the 16.12.4 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16124-full.log`, SHA-256 `9aa668f0a0b0eefd2c7207ac7f0b64f65a02263a7b394e8b796da394bb00191c`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; two gate inputs changed, v64 and the G-195 register), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_wave_driver` 679.9 s, `tests.test_wave_driver_routes` 49.7 s; the seconds figures are retained only to size the run.

#### Context

`tools/wave_driver.py` `launch_verify` selects the cards whose receipts `collect` requires: `selected_cards = inputs.cards or tuple(card for card in attempted_cards if card not in receiptless)`. `report_preflight.receiptless_cards` returns the `skipped` cards and the `failed` or `blocked` cards no collected receipt names, in the normalised spelling `round_evidence.required_card_ids` gives. `attempted_cards` is normalised with `tier.normalise_card` since `af35c9fe` (v56 `CR-01`). The derived list drops a receiptless card, but an explicit `--cards` bypasses the exemption whole.

A receiptless card is by definition one with no writer receipt, so naming it always refuses at `collect`. v64 read the route: `collect --cards` and `admitted-state --cards` put it in `required_card_ids`, and `collection_card_coverage` refuses `missing card receipts: IMPL-1`. The routes that refusal names (`capture`, `capture --lost`, a repair or `--unadmitted`) do not apply to a card the report records `skipped`. v64 reproduced it at `69dcb97d` on the v56 fixture: the default hands `collect --cards IMPL-3`, while `--cards IMPL-01,IMPL-3` hands `IMPL-01,IMPL-3`. The NOP consumer's round 3 recorded its `IMPL-01` `skipped` and met the refusal on its `--cards`.

`--cards` narrows only which receipts `collect` requires. It does not filter which receipts are collected, and the verifier's card set is the report's: `judgment_tier_fields(guide_text, attempted_cards)` does not read the selection. G-195 takes v64's proposal, a silent drop, as the derived path already does.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v64.md#CR-02` — Read how: From the repository root: `python3 -m unittest tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_explicit_cards_drop_a_zero_padded_skipped_row`. Revert probe: with `tools/wave_driver.py` at `69dcb97d`, the same test reads `FAIL` with `AssertionError: 'IMPL-3' != 'IMPL-01,IMPL-3'`

Value at emission: At `69dcb97d` the test is absent. With the test added and the code at that commit: `FAIL`, `'IMPL-3' != 'IMPL-01,IMPL-3'` (`test.log`, Run 1). With `fix.patch`: `ok` (Run 2)

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. This lead carries the cell's command, so the final close runs it:

`tools/wave_driver.py` — From the repository root run `python3 -m unittest tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_explicit_cards_drop_a_zero_padded_skipped_row`. This is an exact structural reading: the exit status of the test.

Re-run at the planning base `89f324ea`:
- as it stands: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'LaunchVerifyTests' has no attribute 'test_launch_verify_explicit_cards_drop_a_zero_padded_skipped_row'. Did you mean: 'test_launch_verify_default_cards_drop_a_zero_padded_skipped_row'?`;
- with the prototype's test hunk and the code at the planning base (`probe`): `FAIL`, `AssertionError: 'IMPL-3' != 'IMPL-01,IMPL-3'`;
- with both prototypes applied (`probe`): `ok`.

Planning checks, run under the published gate's interpreter:
- With both prototypes applied, `tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` (v56's test of the derived path) and `tests.test_wave_driver_routes.WaveDriverRouteTests.test_launch_verify_fills_a_leading_product_gap_before_preflight` (the leading-gap fill a receiptless card starts) pass by name.
- An explicit selection that the predicate empties takes the path a derived selection already takes when every attempted card is receiptless: `collect_flags` receives an empty tuple.
- `inputs.cards` is read once in `launch_verify`. The other `inputs.cards` reads in `tools/wave_driver.py` belong to `close` and `close-round`, which this card does not change.

#### What to do

1. In `launch_verify` (`tools/wave_driver.py`), apply the one receiptless predicate to both inputs. Iterate over `inputs.cards` when it is given and over `attempted_cards` otherwise, and keep a card only when its `tier.normalise_card` spelling is not in `receiptless`. Keep the kept cards in their given order and spelling.
2. Leave `judgment_tier_fields(guide_text, attempted_cards)`, the `receiptless_cards` call, the collection reads, the leading-gap fill and every other line of `launch_verify` as they are. Add no warning and no refusal string (G-195).
3. In `tests/test_wave_driver.py` `LaunchVerifyTests`, add `test_launch_verify_explicit_cards_drop_a_zero_padded_skipped_row` beside `test_launch_verify_default_cards_drop_a_zero_padded_skipped_row`. The report's rows are `#IMPL-01` `skipped` and `#IMPL-3` `implemented`, and an earlier collection holds `IMPL-3`'s receipt. `launch-verify --cards IMPL-01,IMPL-3` exits 0 with status `ok`, and the stubbed `round_evidence.py collect` receives `--cards IMPL-3`, asserted with `assertEqual`.

Follow the pattern in: `test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` and its fixture helpers (`write_report_cards`, `tool_argv`). The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v64/fix.patch` (SHA-256 `a39f1204ffa4451245e4bc0ffb371022eae4330c5e0dbacec16a60d23f00356b`) carries step 1 in its `tools/wave_driver.py` hunk and step 3 in its `tests/test_wave_driver.py` hunk. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_wave_driver` whole: it takes more than ten minutes on this host.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `launch_verify` filters the explicit `--cards` and the derived attempted cards through one predicate on `tier.normalise_card(card)` against `receiptless`. An explicit zero-padded `skipped` card is dropped, and every other explicit card is kept in its given order and spelling. `judgment_tier_fields` still reads `attempted_cards`, and no warning or refusal string is added.
- [ ] `test_launch_verify_explicit_cards_drop_a_zero_padded_skipped_row` exists in `LaunchVerifyTests` and passes, asserting `collect`'s `--cards` value with `assertEqual`. With the selection restored to the planning base's `inputs.cards or …` expression, it fails `AssertionError: 'IMPL-3' != 'IMPL-01,IMPL-3'`.
- [ ] `test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` and `tests.test_wave_driver_routes.WaveDriverRouteTests.test_launch_verify_fills_a_leading_product_gap_before_preflight` pass unchanged, and so does `tests.test_wave_driver.LaunchVerifyTests` as a class.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, `DeliveryFlowE2ETests.test_skipped_card` included.
- [ ] Production effect: v64 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `OK` (the test is absent at the planning base, and fails `'IMPL-3' != 'IMPL-01,IMPL-3'` with the planning base's code). Its fixture is the consumer's shape: a repair's explicit `--cards` naming a zero-padded `skipped` card over the real `launch_verify`.

#### Edge cases
- A `skipped` card that does have a no-op receipt is still collected, because `--cards` names the receipts `collect` requires and filters nothing it collects. `DeliveryFlowE2ETests.test_skipped_card` hands `cards=("IMPL-1", "IMPL-2")` with `IMPL-1` skipped, and it passed with v64's patch (v64's Run 4).
- A `failed` card that a collected receipt names is not receiptless, so an explicit `--cards` keeps it. `test_failed_card_no_bytes` passed from the shard with v64's patch (Run 5).
- An uncollected `failed` or `blocked` card named in `--cards` is dropped as a `skipped` one is, because `receiptless_cards` returns all three.
- An explicit card the report does not attempt keeps its place in the selection: the predicate drops only receiptless cards, so `collect` still judges it.
- The verifier still reads every attempted card from the report, because `judgment_tier_fields` is computed from `attempted_cards` and the selection does not reach it.
- The default path selects exactly what it selected before, so the v56 test passes unchanged.

#### Test scenarios
- **Integration:** over `LaunchVerifyTests`' stub toolkit, with `#IMPL-01` skipped and `#IMPL-3` implemented, `launch-verify --cards IMPL-01,IMPL-3` hands `collect --cards IMPL-3` and exits 0 with status `ok`. With the planning base's expression it hands `IMPL-01,IMPL-3`, and the test fails `'IMPL-3' != 'IMPL-01,IMPL-3'`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: `observe`'s contradiction refusal names the refs outside the open set and the refs left but still held

**Source:** `docs/audits/pragmatic-review-report-v64.md#CR-03`
**Severity/Priority:** 💡 low
**Workstream:** A — `round_close` reads the declared stall window and names the contradiction's refs
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5952 tests in 3310.4s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `69dcb97d92ba6d1931c927ae8a48d09dd550c06b` (the 16.12.4 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/release-gate-16124-full.log`, SHA-256 `9aa668f0a0b0eefd2c7207ac7f0b64f65a02263a7b394e8b796da394bb00191c`, with an empty `Failing records:` block; no `full-gate-run-v1` record is retained beside it). `gate-reuse` does not admit it at the planning base (exit 1, `"reusable":false`; two gate inputs changed, v64 and the G-195 register), so the round's own integrated whole-tree run is its measurement. Modules: `tests.test_observation_targets` 35.4 s; the seconds figure is retained only to size the run.

#### Context

`tools/round_close.py` `_resume_observations` refuses `resume: O({number}) target or deltas contradict the recorded set` when the observation's target is not inside the current open set, a ref it records as left is still in the current set, an entered ref is not in the current set, or a ref is both left and entered. All four sets are in scope at the raise, and the message reports none of them. `observe` reaches it through `_validate_observation_targets` and `resume_machine(_prospective_observation=…)` once the guide has a verification.

v64 read the NOP consumer's O(3) as data: it carried its previous `--target-subset`, which still named its `OP-01` after `IMPL-01`'s verification closed it. `observe` refused with the bare line, and the operator had to find the departed ref by hand among 91. No test or document pins the text: `git grep -n "contradict the recorded set"` finds only the raise outside `docs/`. The contract's own `ScopeViolation("target subset must be a subset of O(n)")` is pinned verbatim by `test_initial_observation_cannot_bootstrap_already_closed_guide_sources` and stays. G-195 cards this finding beside the others, although it fits the inline bound.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v64.md#CR-03` — Read how: From the repository root: `python3 -m unittest tests.test_observation_targets.ObservationTargetAdmissionTests.test_a_departed_target_is_named_in_the_contradiction_refusal`. Revert probe: with `tools/round_close.py` at `69dcb97d`, the same test reads `FAIL`, because stderr is the bare `round close blocked: resume: O(2) target or deltas contradict the recorded set`

Value at emission: At `69dcb97d` the test is absent. With the test added and the code at that commit: `FAIL` on the bare line (`test.log`, Run 1). With `fix.patch`: `ok` (Run 2)

The cell's own line leads with prose, so `close-round --final` would record it as a manual row and run nothing. This lead carries the cell's command, so the final close runs it:

`tests/test_observation_targets.py` — From the repository root run `python3 -m unittest tests.test_observation_targets.ObservationTargetAdmissionTests.test_a_departed_target_is_named_in_the_contradiction_refusal`. This is an exact structural reading: the exit status of the test.

Re-run at the planning base `89f324ea`:
- as it stands: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'ObservationTargetAdmissionTests' has no attribute 'test_a_departed_target_is_named_in_the_contradiction_refusal'`;
- with the prototype's test hunk and the code at the planning base (`probe`): `FAIL`, with the whole expected line `round close blocked: resume: O(2) target or deltas contradict the recorded set; outside the set: ['docs/audits/source.md#OP-01']; left but still held: []` against the bare `round close blocked: resume: O(2) target or deltas contradict the recorded set`;
- with both prototypes applied (`probe`): `ok`.

Planning checks, run under the published gate's interpreter:
- With both prototypes applied, `tests.test_observation_targets.ObservationTargetAdmissionTests.test_initial_observation_cannot_bootstrap_already_closed_guide_sources` passes by name.
- v64's hunk is about 3,500 lines from IMPL-1's in the same file, and the two prototypes apply in both orders.

#### What to do

1. In `_resume_observations` (`tools/round_close.py`), append two clauses to the contradiction refusal, as v64's prototype does. The first is `; outside the set: ` with the sorted refs the target or the entered refs hold outside the current set. The second is `; left but still held: ` with the sorted refs recorded as left that the current set or the entered refs still hold. Leave the condition, the bootstrap check after it and every other message of the function byte-identical.
2. In `tests/test_observation_targets.py` `ObservationTargetAdmissionTests`, add `test_a_departed_target_is_named_in_the_contradiction_refusal`. Its targets are the class's `OP-02` and `IV-01` plus the fixture source's closed `#OP-01`, through `refused_without_mutation`, which also asserts that nothing was written. It asserts the whole stderr with `assertEqual`: `round close blocked: resume: O(2) target or deltas contradict the recorded set; outside the set: ['<fixture source>#OP-01']; left but still held: []`, ending in one newline.
3. Leave `references/review-cycle-phase-contract.py` byte-identical. `resume_machine` is IMPL-1's.

Follow the pattern in: the class's other refusal tests through `refused_without_mutation`. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v64/fix.patch` (SHA-256 `a39f1204ffa4451245e4bc0ffb371022eae4330c5e0dbacec16a60d23f00356b`) carries step 1 in its `tools/round_close.py` hunk and step 2 in its `tests/test_observation_targets.py` hunk. It is evidence. The steps above are what the card delivers, and a writer that cannot read the prototype follows them.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_close.py`, `tests/test_observation_targets.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The contradiction refusal in `_resume_observations` ends with `; outside the set: ` and the sorted refs outside the current set, then `; left but still held: ` and the sorted refs left but still held. Its condition and every other message of the function are byte-identical to the planning base's.
- [ ] `test_a_departed_target_is_named_in_the_contradiction_refusal` exists in `ObservationTargetAdmissionTests` and passes, comparing the whole stderr with `assertEqual`. With the refusal at the planning base, it fails on the bare line.
- [ ] `test_initial_observation_cannot_bootstrap_already_closed_guide_sources` passes unchanged, and so does `tests.test_observation_targets` whole.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v64 `CR-03`'s reading, run from the toolkit repository root at the round's result commit, prints `OK` (the test is absent at the planning base, and fails on the bare line with the planning base's code). Its fixture is the consumer's shape: a target subset still naming a ref that has left the open set, refused through the real `observe` before any write.

#### Edge cases
- An empty clause prints `[]`. The consumer's shape prints `left but still held: []`.
- The refs are sorted, so the same sets always print the same line.
- A ref recorded as left that the current set still holds is named after `left but still held:`.
- An entered ref outside the current set is named after `outside the set:`, beside any target ref outside it.
- Before the guide has a verification, `observe` reaches the contract's `ScopeViolation` instead, which this card leaves unchanged and which still names no ref (v64 `## Priced and kept`).
- The refusal still comes before any write, so the ledger and its snapshots stay byte-identical: `refused_without_mutation` asserts that.

#### Test scenarios
- **Integration:** with the class's fixture and a target subset naming its `OP-02`, its `IV-01` and the closed `source.md#OP-01`, `observe` exits non-zero with the whole line `round close blocked: resume: O(2) target or deltas contradict the recorded set; outside the set: ['docs/audits/source.md#OP-01']; left but still held: []` and writes nothing. With the planning base's raise the test fails on the bare line.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and every agent in it is delegated. Agents 1 to 3 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`. Within Agent 1 the cards run IMPL-1, then IMPL-4. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — Agent 1 is one agent because IMPL-1 and IMPL-4 both change `tools/round_close.py`, in `resume_machine` and in `_resume_observations`
- **Agent 1 — Workstream A: `round_close` reads the declared stall window and names the contradiction's refs** — IMPL-1, IMPL-4 — files: `tools/round_close.py`, `references/package-intake.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_observation_targets.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: the delivery-flow e2e module splits into a `_2` shard** — IMPL-2 — files: `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_concurrent_test_run.py` — complexity: S — reasoning: economy
- **Agent 3 — Workstream C: an explicit `launch-verify --cards` drops receiptless cards** — IMPL-3 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 4 | S | standard, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- IMPL-1: the four new tests by name, v63 `CR-01`'s reading among them. Then the three neighbours its Reading names and the three `references/package-intake.md` reader classes, by name. Then `grep -c '\*\*Stall window:\*\* K' references/package-intake.md`. Never `tests.test_round_close` or `tests.test_round_close_2` whole.
- IMPL-4: the new test by name, which is v64 `CR-03`'s reading, and `test_initial_observation_cannot_bootstrap_already_closed_guide_sources` by name. Then `tests.test_observation_targets` whole (about a minute).
- Agent 1, once after IMPL-4: `python3 -m ruff format --check` and `python3 -m ruff check` over its four Python files, and `python3 -m mypy tools/round_close.py`.
- IMPL-2: v64 `CR-01`'s reading. Then `tests.test_concurrent_test_run.SplitShardCollectionTests`, `tests.test_delivery_flow_e2e.FixtureResidueTests` and `tests.test_delivery_flow_e2e_2.DeliveryFlowSlowE2ETests.test_failed_card_no_bytes`, by name (about half a minute). Then ruff over its three files. Never `test_full_flow` alone, and never either delivery-flow module whole.
- IMPL-3: the new test by name, which is v64 `CR-02`'s reading. Then `test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` and `tests.test_wave_driver_routes.WaveDriverRouteTests.test_launch_verify_fills_a_leading_product_gap_before_preflight` by name, then `tests.test_wave_driver.LaunchVerifyTests` as a class (about two and a half minutes), then ruff over its two files and `python3 -m mypy tools/wave_driver.py`. Never `tests.test_wave_driver` whole.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103`, which the 16.12.0 to 16.12.4 packages share. If it is absent, provision it with `python3 tools/evidence_retention.py root evidence c23-1612-20261103 --repo /Users/botmateusz/workspaces/claude/claude-skills`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09 --cycle-invocation claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5 --orchestrator-runtime claude-code`.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The shared root is closed once, with `evidence_retention.py close`, after the last package that shares it reaches `cycle_complete`, never while another is still open.
- Wave 1. The delegated run `c23-16125-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4` and closed by `close-round 1 c23-16125-w1 --final`, under the integration owner that `close-round` records.
- Context re-record. None is owed, because relation 3 derived no moved value: each of the ten files prints `[]` in the context-budget one-liner, and no `SKILL.md` changes. After the writers are integrated, the integration owner runs `python3 tools/context_budget_rerecord.py check --root .` once. If it prints anything other than `0 files changed`, that is a deviation, recorded and applied as its own commit with `apply --advance-provenance`.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock. It runs with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-w1b/launch-verify/verifier/asystent-frozen-9118d6c0` (the frozen Asystent clone at `9118d6c`) and with `/usr/local/opt/node@22/bin` first on `PATH`. Its two delivery-flow module lines, count, status and seconds, go into the implementation report as IMPL-2's production reading.
- Final readings. `close-round --final` runs each card's reading lead in its clean clone: v63 `CR-01`'s reading for IMPL-1, and v64 `CR-01`'s, `CR-02`'s and `CR-03`'s for IMPL-2, IMPL-3 and IMPL-4. Each source cell's own line leads with prose and is recorded as a manual row beside its lead. The `grep -c` reading in IMPL-1's Definition of Done is no reading lead, so it does not run there.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. Under G-162, G-191 and G-195 the coordinator releases 16.12.5 after the four cards are verified. It releases before the closing outcomes, as the 16.12.4 release preceded its closing outcomes. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change then, after `CLAUDE.md`'s readers run.
- Closing outcomes, in root order, at the closing verification-chain head:
  - The owner of `docs/audits/pragmatic-review-report-v63.md` re-runs `CR-01`'s reading.
  - The owner of `docs/audits/pragmatic-review-report-v64.md` re-runs `CR-01`'s, `CR-02`'s and `CR-03`'s readings. Beside `CR-01`'s verdict, it records the two delivery-flow module lines of the whole-tree run of record at the closing head (BC-4).

## Handoff
- Source: `docs/audits/pragmatic-review-report-v63.md`, `docs/audits/pragmatic-review-report-v64.md`
- Scope: `docs/audits/pragmatic-review-report-v63.md#CR-01`, `docs/audits/pragmatic-review-report-v64.md#CR-01`, `docs/audits/pragmatic-review-report-v64.md#CR-02`, `docs/audits/pragmatic-review-report-v64.md#CR-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `89f324ea61ee144867203207d374d5d98561260c`, where every planning reading ran. Its staged gate and plan admission ran there too
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120.md`
