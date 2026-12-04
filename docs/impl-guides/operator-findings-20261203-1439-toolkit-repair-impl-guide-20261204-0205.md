# Implementation guide — the toolkit-repair route, round 3: the refusal census stops a command tail at its command, the terminal-step rule meets a two-layout pair that stops short, and IV-01 re-measures at target with no product byte (target-IV replan of IV-01..IV-03)

**Toolkit version:** 16.12.67
**Source:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md`
**Generated:** 2026-12-04 02:30 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261203-1447.md`
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-direct-change-20261203-1447.md`, for delivery round 3 of bound 20. It replaces `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md` as the cycle's current guide, in the same Goal package. Its one source is the cycle's verification head, `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md`. That head verified the first guide's IMPL-3, IMPL-14, IMPL-15, IMPL-17 and IMPL-19 and re-measured eight more (cumulative 20 of 20 verified), emitted no new IV, and carries three open target IVs by their original refs, all three `low`, `Class: singular`, emitted by `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md`:
- `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-01` (`Reach: none`, card IMPL-3 of the first guide) → IMPL-1, record-only. `test_the_attempt_s_earlier_waves_are_the_owner_s_verdict` stayed green when `_attempt_earlier_runs` stopped consulting the owner (probe P03-2). The round-2 writer of IMPL-3 appended a pinning `assertEqual` at `df68ed90`, and the 0200 head read `IV-01`'s expected effect at target.
- `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-02` (`Reach: synthetic`, card IMPL-11) → IMPL-2, a test-only fix. `ends_with_tail` in `tests/test_refusal_route_census.py` counts a command `Next:` followed by more text as a tail, and `test_a_mid_message_next_is_no_tail` covers only the `none` form, so dropping the `\Z` anchor (probe P11-4) goes unnoticed.
- `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-03` (`Reach: none`, card IMPL-13) → IMPL-3, a test-only fix. `test_cells_must_reach_terminal_in_both_layouts` stays green when `unshaped_consumer_reports` drops its terminal-step check (probe P13-1): its short cells are single-layout, so a legacy and new pair stopping at `launch-verify` is never tested.

The invocation was `/impl-guide docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md low --goal`, the head's own Handoff `Next`. With `--goal` and a verification report, the skill validates the Goal package and resumes it: the head carries the five identity values byte for byte, and the executable oracle routes its target-IV evidence to the re-plan phase, which is this guide. So it is written as an IV re-plan. It copies the five identity values and the Acceptance sweep row, re-extracts no business criterion, and writes no Goal doc (`## Goal package`).

At the guide base `24c8576ff4b1456d9a48665f360c14b0165c2b7b`, `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md --verification docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md --ledger docs/cycle-state/review-cycle-direct-change-20261203-1447-ledger-20261203-1556.md` exits 0 (`plan/runs/resume-base.out`). It prints:
- `phase` `verify dirty` and `next_action` `target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only`;
- `next_attempt` 3, `spent_rounds` 2, `round_bound` 20 and `budget_state` `available`;
- `dirty` empty, `repair_selection` empty, and `verified` the first guide's `IMPL-1` to `IMPL-20`;
- `open_target_ivs` exactly the three refs above, `open_historical_ivs` and `open_below_floor_ivs` empty, `stop_reason` null, and `outcome_pending` the one root `docs/audits/operator-findings-20261203-1439-toolkit-repair.md`.

`python3 references/finding_guard.py open --root .` at the guide base reads `open findings: 70 / 1970` (`plan/runs/open-base.txt`). Of this lineage it lists exactly the three IVs, each `unplanned`, `no guide`. The floor is `low`, so all three clear the severity filter. Each open ref's own finding row was matched case-insensitively against `_attempt_earlier_runs`, `earlier waves`, `same_dispatch`, `owner's verdict`, `ends_with_tail`, `mid-message`, `refusal_route_census`, `\Z`, `tail predicate`, `unshaped_consumer_reports`, `reach_terminal`, `terminal step`, `launch-verify`, `layout pair`, `NO_CHAIN_SHAPE`, `test_consumer_chain_e2e`, `test_refusal_route_census` and `test_wave_driver_2` (`plan/open_keyword_match.py`, `plan/runs/open-keyword-match.out`). Besides the three IVs, one row matches: `CR-06` of the v164 pragmatic review, on `launch-verify` alone, which names `integrate`'s integration paths, another subject. So no card carries an extra recurrence Source. This guide cites no v164 row as a `path#ID` ref: `resume` counts every report a guide cites that way as the cycle's own, and v164's rows entered at `O(1)` outside the cycle (`D-01`).

Triage of the three IVs, Step 1 item 6:
- `IV-01` and `IV-03` declare `Reach: none` and `IV-02` `Reach: synthetic`. Item 6 proposes each `rejected` by default, its declared trigger as `Revisit when`: for `IV-01`, a regression of `_attempt_earlier_runs`; for `IV-02`, a refusal whose `Next:` command is followed by detail; for `IV-03`, a regression of the terminal check. Those proposals stand for Mateusz. No operator is in this planning conversation, so they are unconfirmed: no row is written, and a target-IV replan cards them instead. `resume` admits a direct-only replan only when its cards source every target IV of its head that no committed decision closed.
- No `landed` row is proposed. `IV-01`'s work went in through the first guide's own IMPL-3 in round 2, which the 0200 head verified. It is no direct commit outside the cycle's cards, and the closure the lifecycle gives a carried target IV is this replan's card, independently verified. The work of `IV-02` and `IV-03` has not landed: each reading, re-run at the guide base, prints its value at emission.
- Each class still holds at the guide base. `ends_with_tail` is the census's one literal-tail predicate: `_raise_sites` calls it for every rendering of every raise. `test_cells_must_reach_terminal_in_both_layouts` is the one test of the terminal-step rule. `test_the_attempt_s_earlier_waves_are_the_owner_s_verdict` is the one test named for `_attempt_earlier_runs`' owner verdict.

Attempted cycles on each subject, Step 1 item 7. An attempted cycle wrote a card for the subject, executed it and recorded an outcome, and the subject still did not close; convergence clears the count. The lines come from the two verification reports, the two implementation reports, the ledger's dispatch table and `git log` over the subjects' files.

| Subject | Earlier cycle that named or touched it | What it changed | Card ref and recorded outcome | Attempted |
|---|---|---|---|---|
| IV-01: `_attempt_earlier_runs`' use of the owner's verdict, and the test named for it | Round 1, wave `c30-tr-w2`, writer commit `de906cd7` | `tools/wave_driver.py` (three sites routed) and `tests/test_wave_driver_2.py` (+81/-0, the test among it) | `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md#IMPL-3` `partial` in the 2340 report, on its routing bullet; that report's probe P03-2 found the test green under the owner-ignoring mutant and emitted `IV-01` | 1 |
| IV-01 | Round 2, wave `c30-tr-r2-w2`, writer commit `df68ed90` | `tools/wave_driver.py` (the two unrouted sites), `tools/attempt_identity.py`, `tests/test_attempt_identity.py`, `tests/test_attempt_identity_census.py` and `tests/test_wave_driver_2.py` (+163/-0, the `IV-01` pin among it) | IMPL-3 `verified` in the 0200 report, whose `IV-01` reading printed `False`, its target, and whose probe Q03-4 reddened the named test. The subject converged, which clears the count | 0 |
| IV-02: the census's literal-tail predicate | Round 1, wave `c30-tr-w4`, writer commit `021d3fb1` | `tools/refusal_route.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_review_cycle_phase_contract.py`, `review-cycle/SKILL.md` and `tests/artifact_layout.py` (IMPL-11) | `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md#IMPL-11` `verified` in the 2340 report. That cycle converged; its probe P11-4 found the gap afterwards, which is fresh growth | 0 |
| IV-02 | Round 2 | nothing on the subject; IMPL-11 was not in the repair selection, and the 0200 head carried `IV-02` | not attempted | 0 |
| IV-03: the terminal-step rule of `unshaped_consumer_reports` | Round 1, wave `c30-tr-w4d`, writer commit `ecf3469c` | `tests/test_consumer_chain_e2e.py` (IMPL-13) | `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md#IMPL-13` `verified` in the 2340 report. Converged; its probe P13-1 found the gap afterwards, fresh growth | 0 |
| IV-03 | Round 2 | nothing on the subject; carried | not attempted | 0 |

Every attempted count is 0 at the guide base, so the non-converging gate does not fire. The paperwork gate reads what each prior cycle changed. Rounds 1 and 2 each changed tool and test files, so no paperwork cycle precedes this round, and this round changes two test modules, so that gate does not fire either.

This guide writes no decision row. No card waits for an operator decision.

The stamp `0205` is the coordinator's: its planning brief names this basename, and the brief dates from 02:06 CET on 2026-12-04. The planner's shared clone dates from 02:10 CET. The planner wrote this guide off-tree from 02:30 CET and ran the staged gate, plan admission and resume in shared clones.

## Planning base and evidence

- **Base.** The guide base is `24c8576ff4b1456d9a48665f360c14b0165c2b7b` on `claude/delivery-overhead-cuts-20261013`, the commit of the cycle's `O(2)` observation. The head was measured at `91a2982591acda914192918fd76156405a703730`. `git diff --name-only 91a29825 24c8576f` names only the head itself, the ledger and the ledger's `open-refs-2.json` evidence. So every product and test byte the three IVs read is byte-identical to what the head verified. At the base, `tests/test_wave_driver_2.py` and `tools/wave_driver.py` hash to the head's own recorded blobs (`47c2645a…` and `e31cad39…`), `tests/test_refusal_route_census.py` (39,034 B) hashes to `7a2009aa0f8f7787d1c7cf68ecf7e73b7c536534048a391160fc9e8f09780cb4`, and `tests/test_consumer_chain_e2e.py` (49,154 B) to `3e3ba0635173d031ab0272ee7d38f09ac8abae19c2605d0f859bc2eafbb4f4cd`.
- **Trees,** `git clone --shared` clones of this repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/triv/`:
  - `pclone`, detached at the guide base. It ran `resume`, the open set, `gate-reuse`, the context packet, every base reading and lead, the reader census, then the staged gate, plan admission and `prospective_replan_errors` over this guide, staged. It is left in place;
  - `pprev`, detached at `7d6da96558f637cdb23fb807415feff5e02a9922`, the commit the 2340 report verified and the three IVs' emission commit: the off-target control of every reading;
  - `pstand`, the guide base plus the two uncommitted planning stand-ins `plan/standin.py` (SHA-256 `a095070a9c69064566e2b24e87f1a4867e1bf1e536f7cf3c1c0e91ae3f2bc3ea`) writes. In `tests/test_refusal_route_census.py` (39,436 B, SHA-256 `279afe28a5ae7abd4836dd8761495069ecfb940836b8a15e15fbe441a0ae21d6`) a route holding `; ` is no tail, and `test_a_mid_message_next_is_no_tail` plants the two command-form cases. In `tests/test_consumer_chain_e2e.py` (49,400 B, SHA-256 `5f4a6b49f4faf3d6c912942b2c3801b2918acf9c9b2d3dd82014034168909904`) `test_cells_must_reach_terminal_in_both_layouts` checks the pair stopping at `launch-verify`. The two stand in for the round's result commit (+18/-3 lines). They are planning evidence, not deliverables: a writer may read them and need not follow them;
  - `presume`, the guide base plus one planning scratch commit holding this guide's final bytes alone, so that public `resume` could read its admission from committed bytes. That commit is planning evidence, not this guide's commit.
- **How the readings ran.** `plan/` below is this planner's folder in that `triv/` directory. Every command ran through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`. `PYTHONPATH` and `VIRTUAL_ENV` were unset (`scripts/env.sh`), `TMUX` and `TMUX_PANE` removed, `PYTHONDONTWRITEBYTECODE=1` set, and `PLUMBRULE_HOST_GATE_LOCK` pointed at `triv/private-host-gate.lock`. `plan/cells.py` (SHA-256 `ac1c9f3d4a1d552f2a3296770589c2445910bca6bfe475368f8c9922a9056164`) copied each IV's four Expected-effects cells byte for byte from the committed 2340 report into `plan/cells/cells.json`, and each command into `plan/cells/iv-0N-read-how.cmd` (command SHA-256 `f8c7744798199ac0a78221087e5b22ca04a50d64e82e1e3a61d9fbda0addfedb`, `062c0fd0a4c426dd5222a6e81f7068c95b28e448b566b9c1377b821477b43d5b` and `df1485070d64aedddd3d593b7d1428ca99da9e7289706919661b5cd1d6696629`). The leads are `plan/leads/L1.cmd` (`21991c6267435b582a4ec528f4f370ab19418ad0197d2305e2965df16fee6ab6`) and `plan/leads/L2.cmd` (`f22f0220a8bb56d82237246bb1c4d2c1b2a10a3c8837746148be9e9ba0e5ad4b`), each a line of IMPL-2 below.
- **Readings at the guide base, on the stand-in and in `pprev`** (`plan/runs/iv-0N-*.out`, `plan/runs/leads.log`), each exit 0 with empty stderr:
  - `IV-01`'s reading prints `False`, `False` and `True`. The base already holds the pin, so the stand-in changes nothing for it, and `pprev` reproduces the value at emission;
  - `IV-02`'s reading prints `True`, `False` and `True`;
  - `IV-03`'s reading prints `True`, `False` and `True`;
  - lead L1, `IV-02`'s `\Z` mutant over the named test, prints `True`, `False` and `True`;
  - lead L2, the whole-tree census, prints `1041 [] []` in all three trees: 1,041 of the 1,135 raise sites of the seven lifecycle files are tailed, the census returns `[]` and the prospective rule `[]`.
- **Probes,** each one mutation over one named test, executed in-process by `plan/probe.py` (SHA-256 `689c9e19f48e8c128db952c10c537086d7ab9b0418fcdb9be0943133ba65536c`) from byte-exact payload files under `plan/probes/` (`plan/runs/probes.out`, `plan/runs/iv01-probes.out`). Each prints `wasSuccessful`, tests run, failures and errors:
  - P11-4 (`TAIL` without `\Z`) over `test_a_mid_message_next_is_no_tail`: `True 1 0 0` at the base (`IV-02`'s gap), `False 1 1 0` on the stand-in;
  - the stand-in's `; ` clause removed, its new test cases kept: `False 1 1 0`;
  - a variant stand-in whose named test carries the same-line command case alone (`plan/variant/single-line-only.py`): P11-4 gives `True 1 0 0` and the clause's removal `False 1 1 0`. A one-line case cannot pin `\Z`, because `[^\n]+` runs to the end of a one-line message with or without it, so the next-line case is the one that does;
  - P13-1 (the terminal-step check dropped) over `test_cells_must_reach_terminal_in_both_layouts`: `True 1 0 0` at the base (`IV-03`'s gap), `False 1 1 0` on the stand-in;
  - `IV-01`'s two halves. At the base, the owner call in `_attempt_earlier_runs` replaced by `True` reddens `test_the_attempt_s_earlier_waves_are_the_owner_s_verdict` (`False 1 1 0`), and replaced by `False` reddens `test_two_waves_of_one_attempt_at_two_context_paths_are_one_attempt` (`False 1 1 0`). In `pprev` the first gives `True 1 0 0`, the value at emission, and the second `False 1 1 0`. So a run the owner refuses is absent and one it admits is present, both pinned at the base, and only the first half was missing at emission;
  - every unmutated control passes, `True 1 0 0`.
- **Census of the readers.** Not the full suite. `plan/census_candidates.py` (SHA-256 `627f21016480a0f4144e8a6cf282bf861b805d8f40f99dcd7edfa891de8ef0df`) listed 138 candidates: all 92 declared `corpus-sweep` tests of the 11 modules `GATE_COMMANDS` runs, the 36 tests that reach a source enumeration over `tests/` (a `glob`, `rglob`, `tracked_records`, `getsource` or `discover_modules` over test sources, by AST), and the 10 that name `test_refusal_route_census` or `test_consumer_chain_e2e`. `plan/census_run.py` (`dde7ba11cf64a7cb55ff8e1448122c37004cae27a988398187cd5861ae57e8ae`) ran each in its own process under the audit hook of `plan/census_child.py` (`95a9aa4c4eae8d2fcf4be2ee33e077d9dee6ca9335936372957b64c432e8f287`), which records every `open` of the two scoped modules and separates an import from a read; a read made by a grandchild process is not observed. All 138 pass at the base and on the stand-in, with identical opens (`plan/runs/census-base.jsonl`, `plan/runs/census-standin.jsonl`). Nineteen read both modules' bytes, and exactly one of them is a corpus sweep, `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`. The six callers of `refusal_route_census` and `raise_sites` outside the module import it. Each card's Scope names these readers by class.
- **The named reader classes, whole, on the stand-in,** each in its own process (`plan/runs/readers-standin.out`): `tests.test_refusal_route_census` 19 tests; `RefusalRouteTests` of `tests.test_inner_redispatch` 5 and of `tests.test_round_evidence` 4; `tests.test_round_close.RefusalRouteTailTests` 1; `tests.test_wave_driver_routes.WaveDriverRefusalRouteTests` 3; `tests.test_consumer_chain_e2e` `UnshapedConsumerReportTests` 11 and `ChainCensusTests` 12; `tests.test_artifact_layout.LiveCensusTests` 4; `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests` 11; `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests` 4; `tests.test_lifecycle_gate_dispatch` `CycleStateHookTests` 27 and `TargetedGateModuleSelectionTests` 5; `tests.test_lightweight_contract` `ProseAssertionSubjectTests` 10 and `LifecycleFixtureRoleTests` 1; `tests.test_probe_runner.NodeTestInventoryTests` 16; `tests.test_round_evidence.ReceiptRoleCensusTests` 6; and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test` 1. Every one reads `OK`.
- **The census predicate over the shipped tree** (`plan/iv02_tail_census.py`, `plan/runs/iv02-tail-census-base.out`). With the stricter predicate patched into the base module, the census reads 1,135 sites, 1,041 tailed under both predicates, no tailed flag changed, the census `[]` and the prospective rule `[]`. No tailed shipped message carries `; ` in its route.
- **Budgets,** at the guide base, then on the stand-in. The `CLAUDE.md` context one-liner prints `[]` for both modules at both: no family reads either on a mandatory path. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at both. `python3 tools/skill_payload_budget.py` exits 0 at both, with byte-identical output (SHA-256 `ae6097f0fbaac90b6cd47b9601b832e970fc31f3b7501817825babfe5f3aa510`). It warns about `impl-guide` (3 B under the 48,000 B target) at both, and no card touches `impl-guide/SKILL.md`. `git grep -l -E 'test_refusal_route_census|test_consumer_chain_e2e' -- tests/fixtures .plumbrule` prints nothing. **No mandatory-path byte count and no recorded context figure moves.**
- **Quality on the stand-in.** `python3 -m ruff format --check tests/test_refusal_route_census.py tests/test_consumer_chain_e2e.py` prints `2 files already formatted`, `python3 -m ruff check` over the two prints `All checks passed!`, and `python3 -m mypy` prints `Success: no issues found in 61 source files`, with the caches outside the tree.
- **The context packet.** `python3 tools/context_packet.py build --root . --commit 24c8576ff4b1456d9a48665f360c14b0165c2b7b` with the three IV requests exits 0, and `verify` with the same requests exits 0. Its `full_read_paths` is the 2340 report. This planner read the head in full. It read the 2340 report's Verification moment, Global checks, the three IV rows and their Expected effects, the per-card sections of IMPL-3, IMPL-11 and IMPL-13, its Holistic audit, Recommendation and Handoff, and its P03, P11 and P13 probe payloads, but not its admission and diff-review JSON blocks.
- **This guide's own gates,** run on its final bytes, staged in `pclone`:
  - `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205.md --execute` exits 0 (`plan/runs/gate-final.log`). It derives the role `guide-goal-plan`, its lossless check reads `finding guard: ok (1970 findings, 1772 cards, 70 open)`, and all seven Markdown readers it selects read `OK`: the finding, falsifiability, goal, lightweight, report, review-cycle and runtime readers, with 21, 129, 18, 79, 338, 37 and 208 tests. A first draft failed one of them, `test_every_staged_replan_guide_passes_resumes_own_admission` (`plan/runs/gate-1.log`): it cited one v164 row as a `path#ID` ref, `resume` then counted v164 as the cycle's own report, and refused its `CR-01` as an entering subject with no IV evidence. This guide cites no v164 row that way;
  - `round_close.prospective_replan_errors`, which that gate's `test_every_staged_replan_guide_passes_resumes_own_admission` calls, resolves the predecessor to the 0200 head and the first guide, runs `resume_machine` with the cycle's one ledger on this staged guide, and returns `[]`;
  - `python3 tools/round_evidence.py plan-admission --root . --guide docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205.md --wave 1` exits 0 with `{"agents":["Agent 1"],"refusals":[],"schema":"guide-plan-admission-v1","wave":1}`. The form `prepare` uses, with `--cards IMPL-1,IMPL-2,IMPL-3`, prints the same, exit 0;
  - `python3 references/finding_guard.py open --root .` with this guide staged still reads `open findings: 70 / 1970`, and lists `IV-01` planned by `IMPL-1`, `IV-02` by `IMPL-2` and `IV-03` by `IMPL-3`, each `not attempted`;
  - public `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205.md --verification docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md --ledger docs/cycle-state/review-cycle-direct-change-20261203-1447-ledger-20261203-1556.md` refuses a guide that is only staged, exit 1: `round close blocked: resume/committed-artifact: docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205.md is unavailable at 24c8576ff4b1456d9a48665f360c14b0165c2b7b`;
  - the same command in `presume`, with this guide committed alone on the guide base as a planning scratch commit, exits 0. It prints `phase` `implement`, `next_action` `admitted target-IV replan: first attempt of the new guide`, `next_attempt` 3, `repair_selection` empty, `launch_admitted` false, `repair_invocation` null, `spent_rounds` 2 of `round_bound` 20, `budget_state` `available`, `stop_reason` null and `open_target_ivs` empty. Its `guide_chain` links this guide to the first guide through `source_verification`, the 0200 head. That scratch commit is planning evidence, not this guide's commit.
- **Version.** The toolkit reads `16.12.67` from `version.txt` at the guide base, and that is the version recorded above. The 16.12.68 release is the coordinator's step after every card is verified.
- **Whole-tree baseline.** `Ran 6758 tests in 830.7s across 175 modules (0 failed)`: `python3 tools/concurrent_test_run.py` at `10d107720eded8085c28e1cd970d50ebda5f3b1d` on this host, the round-2 final close. `~/.local/state/plumbrule/gate-timings.jsonl` holds its 175 module rows at `jobs` 18, 6,758 tests, every `returncode` 0. `python3 tools/round_evidence.py gate-reuse --root . --measured 10d107720eded8085c28e1cd970d50ebda5f3b1d --head 24c8576ff4b1456d9a48665f360c14b0165c2b7b` exits 1 with `"reusable": false`: the ledger and its `open-refs-2.json` evidence are changed gate inputs, and the 0135 implementation report and the 0200 head are receipted (`plan/runs/gate-reuse-10d10772.json`). So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. The round removes no test, and IMPL-2 and IMPL-3 extend two existing tests, so that count is at least 6,758.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`, `G-444-D1` to `G-444-D9` and `G-444-P17`. `G-444-D4` makes every chain-step refusal name its lawful next step under a census, and `P17` adds the admission-parity classes to the same census. `ends_with_tail` is that census's literal-tail predicate, so IMPL-2 tightens the reader of `D4`'s rule and changes no refusal.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md#G-435-Q1`: every end-to-end cell runs to `cycle_complete` in both layouts, with no `NO_CHAIN_SHAPE` exemption. `unshaped_consumer_reports` is that rule's reader. IMPL-3 pins its terminal-step half and adds no cell and no exemption.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md`, `G-428-Q13` (nothing moves off a delivery skill's mandatory path) and `G-428-Q15` (rules reach each role by code-owned inclusion and fail-closed readers). This round changes two test modules and no mandatory-path file, and IMPL-2 makes a fail-closed reader stricter.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline, and `high` stays with Claude. Delegated writers run readings with the absolute interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3`. This planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`).
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` and `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: the release authority. This guide plans no release step.
- `docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`: the 16.12.10 close failed on whole-tree reader classes its writer had not run. So each card's Scope names every reader the census measured reading its file.
- `D-01` of `docs/cycle-state/review-cycle-direct-change-20261203-1447-decisions-20261204-0058.md`: the `/add-to-cycle` verdict `queue` on `docs/audits/pragmatic-review-report-v164.md`. Its rows stay outside this cycle, and so outside this guide.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. No card creates a module. Memory was not read: this planning stage runs from a Plumbrule stage brief, and the cycle coordinator owns memory.

**Deviations from the sources, with reasons.** None narrows a requirement:
1. **IV-01 is record-only.** Its Recommendation was carried out by the first guide's own IMPL-3 in round 2, and the 0200 head read its expected effect at target over bytes unchanged since. What remains is its closure. The lifecycle's form for a card that closes on its reading, not on new bytes, is the record-only card: `references/review-lifecycle.md` closes it on its own `#### Reading at guide time` re-run returning its target, with outcome `verified` and no linked commit. `references/historical-reader-adjudication.md` step 6 gives a direct-only target-IV replan the same card when an independent verification already checked the repair and the bytes are unchanged: Scope `Files: none`, no owned path, and a verifier needing a fresh positive reading at target plus a negative control off target. The delivery route carries the shape end to end: `RECORD_ONLY_CONTEXT` in `tools/wave_driver.py`, the `— measure-only` status line in `tools/workflow_codex.py`, and the `none — record-only` Commit cell in `references/implementation-report-authorship.md`. The previous cycle's replan, `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261203-0937.md`, closed three carried IVs this way. Both halves of the Recommendation hold at the base (`## Planning base and evidence`, Probes). No byte would make the reading more true.
2. **IV-02's mechanism.** The Recommendation reads "Treat a route that contains `; ` or a later sentence as no tail, and add the command-form mid-message case to the test." The later-sentence half already holds (`". " not in route`), so the new rule is the `; ` half, in the same branch. The Problem cell names two gaps, the predicate and the unnoticed `\Z` drop, and one command-form case cannot pin both: the variant stand-in shows a same-line case alone leaves P11-4 green. So the named test plants two command-form cases, one continuing after `; ` on the same line and one continuing on the next line. `TAIL` stays byte-identical, because its `\Z` is what the second case pins and lead L1 reads that line.
3. **IV-03's mechanism** is the Recommendation's, inside the test the reading runs. A separate new test would leave the reading at `True`.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **One agent, one wave.** IMPL-2 and IMPL-3 each own one test module, and IMPL-1 owns no path. One delegated agent carries all three: a second agent would cost a second Codex executor run for a few lines, and no relation forces the sharing.
2. **The four wave relations, derived for each pair:**
   - Relation 1: no card's Definition of Done states a byte count, payload size or headroom figure over a path a sibling rewrites. IMPL-1 reads `tools/wave_driver.py` and `tests/test_wave_driver_2.py`, which no card changes. IMPL-2's leads read the seven lifecycle files, which no card changes. `tests/test_refusal_route_census.py` imports `CHAIN_STEPS` from `tests/test_consumer_chain_e2e.py`, and IMPL-3 changes only one test method there.
   - Relation 2: no card extends an artifact a sibling creates; no card creates one.
   - Relation 3, derived by running the readers that write the values. On the stand-in, `context_budget_rerecord.py check` prints `0 files changed`, the context one-liner prints `[]` for both modules, and `skill_payload_budget.py` prints byte-identical output. No fixture names either module. No recorded value moves.
   - Relation 4: no card removes anything.
   - No claim conflict: IMPL-2's census claims read files IMPL-3 does not touch, and IMPL-3's class claims read nothing IMPL-2 changes. All 138 census candidates pass on the stand-in, which carries both changes together.
3. **Tier.** All three cards are `standard`, so Agent 1 is `standard`, which X-10 sends to Codex Luna.
   - IMPL-1 is a re-measurement, verification-related work that never goes below `standard`. It repeats no failed or partial attempt: the card whose `partial` it follows was repaired and verified.
   - IMPL-2 changes a whole-tree census reader, verification-related work, and leaves its executor a design choice (how the clause reads, how the two planted cases are spelled). IMPL-3 extends the one test of a census rule and leaves its executor the fixture's shape. Neither repeats a failed or partial attempt, and neither creates a mechanism another card depends on, so neither is `high`.
   - Severity selects no tier.
4. **Scope floor, derived.** The IV tables carry no `Area` column, so `card_source_finding_paths` judges none of them. The Location cells name `tests/test_wave_driver_2.py` (`IV-01`), `tests/test_refusal_route_census.py` (`IV-02`) and `tests/test_consumer_chain_e2e.py` (`IV-03`). IMPL-1 is record-only and reads its file. No tracked `tests/*.py` spells either scoped path. The modules naming them by import are the seven refusal-route tables (docstrings), the census's four callers and the end-to-end modules that import cells and helpers. None asserts the scoped modules' bytes, and the readers that read them are named in each Scope and pass on the stand-in. So no module joins a `Files` line.
5. **Gate reader.** Neither scoped module is a module `GATE_COMMANDS` runs, so no card carries `**Gate reader:**`.
6. **No release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md` stay as they are. The 16.12.68 release is the coordinator's step under G-162 and G-175, after every card is verified.

Source assumptions carried into the cards:
- The singular classes hold (`## Subject history and triage`).
- No shipped refusal ends with a command route continued by `; ` or by a later line (`plan/runs/iv02-tail-census-base.out`). A refusal added later in that form fails the census at once, which is the rule IMPL-2 pins.

## Open at planning

- The coordinator commits this guide and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close. If a commit changes `tests/test_refusal_route_census.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_wave_driver_2.py`, `tools/wave_driver.py`, `tools/refusal_route.py` or any of the seven lifecycle files before the wave is prepared, the writer starts from the then-current HEAD and re-runs every reading of the three cards before writing.
- This guide's first dispatch is fed by its replan source (`references/execution-cost-controls.md`). Its execution budget names `"feedback"` as `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md`, and `prepare` passes `--verification` with the same path. Its implementation report records `Previous verification-chain head` `none` and that report as its `Verification feedback`.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from Mateusz, or runs the agent natively at its tier.
- If the integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index --message-file` and records it as a deviation.
- **For Mateusz, not blocking this round: the default rejection proposals.** `IV-01` and `IV-03` are `Reach: none` and `IV-02` `Reach: synthetic`, which Step 1 item 6 proposes `rejected`, each with its declared trigger as `Revisit when`. Unconfirmed, they are carded here, and the planner recommends carding: `IV-01` costs one reading, and `IV-02` and `IV-03` cost a few test lines that make two census rules falsifiable (BC-3, BC-6). A confirmed `rejected` row before the wave would drop a card, and that goes through a decision report and a new admission, never through the writer.
- **No class rows are owed.** All three IVs declare `Class: singular`, so the implementation report owes no `## Class sweeps` row, and the verification owes no `## Class negative controls` row. Every `IV-nn` the verifier emits still declares its class and its `First found by:` clause before `Reach:`.
- **The record-only writer.** Agent 1's executor ends IMPL-1's status line with exactly ` — measure-only` and gives it no delivered path. The integrator records its Commit cell as `none — record-only`, with one row of Kind `measure-only` whose Observed cell gives the reading it re-ran.
- **For Business-verify, not blocking this round.**
  - BC-3: `tests.test_refusal_route_census` passes and the seven tables still declare `COMPLETE = True`; IMPL-2 classifies nothing and lead L2 reads the census `[]`.
  - BC-6: `sorted(NO_CHAIN_SHAPE)` keeps the ten keys, and `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests` passes.
  - BC-8's count floor of 6,627 holds, and so does this round's own 6,758: no test is removed.
  - BC-8's "no test weakened": IMPL-2 makes the census stricter, and IMPL-3 adds a case to a test. Neither relaxes an assertion.
- **No writer runs the whole suite or a long module whole.** `tests.test_consumer_chain_e2e` (274.4 s at the baseline, its end-to-end cells), `tests.test_round_close` (143.3 s), `tests.test_round_evidence` (151.9 s), `tests.test_lifecycle_gate_dispatch` (65.1 s), `tests.test_inner_redispatch` (57.9 s) and `tests.test_wave_driver_2` (239.6 s) run by class or test name in a worker, never whole. The whole-tree gate runs them. A timeout or an error under host load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- **OP-07 and the closing outcome.** There is one closing outcome, for `docs/audits/operator-findings-20261203-1439-toolkit-repair.md` (`OP-01` to `OP-07`), at the closing verification-chain head. Business-verify then reads the Goal doc's BC-1 to BC-9. `OP-07`'s reading still prints four sites carried by v164's open rows. Its target waits on the v164 rows that `D-01` queued outside this cycle, and the first guide's `## Open at planning` choice between a `G-162` hotfix before the final close and the boundary stays the coordinator's. BC-7 states that the closing outcome measures `OP-07`'s own target separately.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. `triv/` holds this guide's planning evidence and its stand-ins.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 67 refs `finding_guard.py open` lists at the guide base;
- `docs/audits/pragmatic-review-report-v164.md` `CR-01` to `CR-07`, queued by `D-01`. `CR-07` named the two `tools/wave_driver.py` sites the first guide's IMPL-3 has since routed, and the row stays open until it is delivered or decided through its own route;
- the 16.12.68 release step (`CLAUDE.md`, `version.txt`, `CHANGELOG.md`, and `./install.sh` linking `toolkit-repair`);
- any byte of `tools/`, `references/`, a `SKILL.md`, `CLAUDE.md`, any test module other than `tests/test_refusal_route_census.py` and `tests/test_consumer_chain_e2e.py`, any fixture, `version.txt`, `CHANGELOG.md`, the Goal doc or any committed lifecycle artifact.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-01` | `wave_driver.py close-round` and `close` call `_attempt_earlier_runs`, which keeps an earlier wave only on `attempt_identity.same_dispatch`. Unchanged since the 0200 head verified it; `tests/test_wave_driver_2.py` pins both directions. IMPL-1, Agent 1, record-only | the source reading; its off-target control in a tree at `7d6da965` | Orchestrator integration owner, whose final close runs the reading; the verifier re-measures and runs the control |
| `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-02` | The whole-tree gate, `tools/concurrent_test_run.py`, runs `tests.test_refusal_route_census` and the four sweep modules' refusal tests. Each calls `refusal_route_census`, `prospective_rule_defects` or `raise_sites`, which apply `ends_with_tail` to every rendering of every raise in the seven lifecycle files. IMPL-2, Agent 1 | the source reading; leads L1 and L2 | Orchestrator integration owner, whose final close runs the reading, L1, L2 and the whole-tree gate |
| `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-03` | The whole-tree gate runs `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`, whose `test_newest_release_section_is_shaped` reads the newest `CHANGELOG.md` section through `unshaped_consumer_reports`, the release step's census of consumer-shaped reports (`G-435-Q1`). IMPL-3, Agent 1 | the source reading | Orchestrator integration owner, whose final close runs the reading and the whole-tree gate |

No leg is outside the cards' bytes or the final close: the three observables are commands the final close runs in its clean clone.

## Cards

### IMPL-1: record-only re-measurement of IV-01 — `test_the_attempt_s_earlier_waves_are_the_owner_s_verdict` reddens when `_attempt_earlier_runs` ignores the owner, at unchanged bytes

**Source:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-01`
**Severity/Priority:** low
**Workstream:** A — the carried target IVs
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6758 tests in 830.7s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `10d107720eded8085c28e1cd970d50ebda5f3b1d` on this host, the round-2 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_wave_driver_2` 239.6 s (124 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

`IV-01` was emitted against the first guide's IMPL-3, which the 2340 report held at `partial` on its routing bullet. `test_the_attempt_s_earlier_waves_are_the_owner_s_verdict` stayed green when `_attempt_earlier_runs` replaced its `attempt_identity.same_dispatch` call with `True` (probe P03-2): with the owner patched to refuse, `_attempt_collections` returned nothing, so the filter in `_attempt_earlier_runs` was never reached. The round-2 writer of IMPL-3 appended a second block to that test at `df68ed90`. It names the earlier waves' collections explicitly, so the filter runs, and asserts with `assertEqual` that a run the owner refuses is absent. `test_two_waves_of_one_attempt_at_two_context_paths_are_one_attempt` already asserted that a run the owner admits is present. The 0200 head verified IMPL-3, read `IV-01`'s reading `False`, its target, and matched probe Q03-4, the same mutant, against the named test. The inherited requirement is `OP-01`'s: every site that derives or compares an attempt's identity calls the owner, and its tests prove the call. No byte of `tools/wave_driver.py` or `tests/test_wave_driver_2.py` changed since (`## Planning base and evidence`).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-01` — Read how: `python3 -c "import sys,types,unittest,importlib;sys.path.insert(0,chr(46));from pathlib import Path;p=Path('tools/wave_driver.py');s=p.read_text(encoding='utf-8');o='            and other['+chr(34)+'wave'+chr(34)+'] < wave'+chr(10)+'            and attempt_identity.same_dispatch(other, declared)'+chr(10)+'        ):';n='            and other['+chr(34)+'wave'+chr(34)+'] < wave'+chr(10)+'            and True'+chr(10)+'        ):';assert s.count(o)==1;m=types.ModuleType('tools.wave_driver');m.__file__=str(p.resolve());m.__package__='tools';sys.modules['tools.wave_driver']=m;setattr(importlib.import_module('tools'),'wave_driver',m);exec(compile(s.replace(o,n),str(p),'exec'),m.__dict__);r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_wave_driver_2.AttemptContextIdentityTests.test_the_attempt_s_earlier_waves_are_the_owner_s_verdict'));print(r.wasSuccessful())"` — from the toolkit root; proxy: the `str.replace` of the quoted owner-call lines inside `_attempt_earlier_runs` stands in for that function dropping the owner verdict; negative control: the same command with the replacement applied to `_attempt_collections`' owner call -> False (executed at emission)

Value at emission: True; target: False

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. Re-run at the guide base `24c8576f`, it prints `False`, its target, exit 0 (`plan/runs/iv-01-base.out`), as the 0200 head read it at `91a29825`. In `pprev`, a checkout at `7d6da96558f637cdb23fb807415feff5e02a9922`, the emission commit, it prints `True`, the value at emission (`plan/runs/iv-01-prev.out`): that run is the reading's negative control off target. The command's own `assert` refuses a tree where the quoted owner-call lines do not occur exactly once, so a reading that ran is a reading of `_attempt_earlier_runs`.

#### What to do

1. Change no file. This card owns no path, and the bytes already carry the pin the 0200 head verified.
2. Run the source command at the agent's base, and record `False` with the base commit. Then report the card with the status line `IMPL-1: OK — measure-only`, nothing after it. A sandbox that refuses it leaves it a pending check through `tools/writer_checks.py`, never a card failure; the final close runs it.

Reuse: `grep -n "def _attempt_earlier_runs" tools/wave_driver.py` → hit, line 6208, the filter the reading mutates; `grep -n "def test_the_attempt_s_earlier_waves_are_the_owner_s_verdict" tests/test_wave_driver_2.py` → hit, line 7004, the named test and its pin; `grep -n "def test_two_waves_of_one_attempt_at_two_context_paths_are_one_attempt" tests/test_wave_driver_2.py` → hit, line 6980, the admitted-run half.

#### Scope
- Files: none
- New files: none
- Dependencies: none
- Whole-tree readers: none beyond the round's whole-tree gate; the card changes no byte.

#### Definition of Done
- [ ] **The reading, at target.** `IV-01`'s source command prints `False` at the round's result commit, exit 0, where the 2340 report recorded `True` at `7d6da96558f637cdb23fb807415feff5e02a9922`.
- [ ] **The negative control off target.** The same command, run from a `git clone --shared` checkout of this repository detached at `7d6da96558f637cdb23fb807415feff5e02a9922`, prints `True`.
- [ ] **No byte.** The card's Commit cell reads `none — record-only`, and `git diff --name-only 24c8576ff4b1456d9a48665f360c14b0165c2b7b <result commit> -- tools/wave_driver.py tools/attempt_identity.py tests/test_wave_driver_2.py` prints nothing.
- [ ] `tests.test_wave_driver_2.AttemptContextIdentityTests` passes at the round's result commit, its tests unchanged.
- [ ] No new test is owed: the card changes no byte.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A run the owner refuses is absent from `_attempt_earlier_runs` even when its collection is named explicitly: the pin's `assertEqual([], named)`, which the `True` mutant reddens (the source reading prints `False`).
- A run the owner admits is present: `test_two_waves_of_one_attempt_at_two_context_paths_are_one_attempt` returns `["wave1", "wave2"]`, and an owner call replaced by `False` reddens it at the base, as it did at the emission commit.
- A tree where the owner-call lines in `_attempt_earlier_runs` were rewritten makes the reading raise on its `assert`, never print a vacuous value.

#### Test scenarios
- **Unit:** none: the card changes no byte, and no new test is owed.
- **Integration:** at the result commit the source command prints `False`; in a tree at `7d6da965` it prints `True`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: the refusal census's literal tail stops at its command — `ends_with_tail` counts no command route continued after `; `, and `test_a_mid_message_next_is_no_tail` plants the command form continued on the same line and on the next line, so the `\Z` anchor is pinned

**Source:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-02`
**Severity/Priority:** low
**Workstream:** A — the carried target IVs
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6758 tests in 830.7s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `10d107720eded8085c28e1cd970d50ebda5f3b1d` on this host, the round-2 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_refusal_route_census` 3.8 s (19 tests), `tests.test_inner_redispatch` 57.9 s (91), `tests.test_round_close` 143.3 s (190), `tests.test_round_evidence` 151.9 s (243), `tests.test_wave_driver_routes` 26.4 s (22), `tests.test_artifact_layout` 12.7 s (20), `tests.test_falsifiable_card_contract` 6.8 s (241), `tests.test_gate_reader_scope_contract` 3.4 s (23), `tests.test_lifecycle_gate_dispatch` 65.1 s (125), `tests.test_lightweight_contract` 15.3 s (130), `tests.test_probe_runner` 24.2 s (169), `tests.test_version_consistency` 0.5 s (32). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`tests/test_refusal_route_census.py` is the census `G-444-D4` and `P17` put over the seven lifecycle files: a raise is swept when every rendering of its message ends with the tail `tools/refusal_route.py` composes, or when its file's table classifies it. `ends_with_tail` decides the first. `TAIL` matches a `Next: ` whose route runs, on one line, to the end of the message (`\Z`); a `none` route must be exactly the `none` form, and a command route is refused only when it holds `. `, a later sentence. So `x; Next: python3 tools/round_close.py observe; then the reason` reads as tailed, though its route is a command followed by detail, not an exact command (`IV-02`). `test_a_mid_message_next_is_no_tail` plants only the `none` form, so nothing reddens when `TAIL` loses `\Z` (probe P11-4). The planner's readings below show that no shipped message takes either form, so the census of the shipped tree keeps its value.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-02` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_refusal_route_census import ends_with_tail;print(ends_with_tail('x; Next: python3 tools/round_close.py observe; then the reason'))"` — from the toolkit root

Value at emission: True; target: False

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. Re-run at the guide base `24c8576f`, it prints `True`, the value at emission, and on the stand-in `False`, its target. It is an exact reading of the predicate's own return value. Leads L1 and L2 read the two other halves of the source. Each stands on its own line, so the final close runs it:

`tests/test_refusal_route_census.py` — From the repository root run `python3 -c "import sys,types,unittest,importlib;sys.path.insert(0,chr(46));from pathlib import Path;p=Path('tests/test_refusal_route_census.py');s=p.read_text(encoding='utf-8');b=chr(92);q=chr(34);o='TAIL = re.compile(r'+q+'(?<!'+b+'w)Next: (?P<route>[^'+b+'n]+)'+b+'Z'+q+')';n=o.replace(b+'Z'+q,q);assert s.count(o)==1;m=types.ModuleType('tests.test_refusal_route_census');m.__file__=str(p.resolve());m.__package__='tests';sys.modules['tests.test_refusal_route_census']=m;setattr(importlib.import_module('tests'),'test_refusal_route_census',m);exec(compile(s.replace(o,n),str(p),'exec'),m.__dict__);r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_refusal_route_census.RefusalRouteCensusUnitTests.test_a_mid_message_next_is_no_tail'));print(r.wasSuccessful())"`. Lead L1 executes the module with `TAIL`'s `\Z` dropped, probe P11-4's mutant, and runs the named test. It prints whether the test still passes. Proxy: the `str.replace` of the one quoted `TAIL` line stands in for the census losing its end anchor; its own `assert` refuses a tree where that line does not occur exactly once. Negative control: the stand-in with the same-line case alone (`plan/variant/single-line-only.py`) → `True`.

`tests/test_refusal_route_census.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests.test_refusal_route_census import raise_sites,refusal_route_census,prospective_rule_defects;S=raise_sites(Path('.'));print(sum(s.tailed for v in S.values() for s in v),refusal_route_census(Path('.')),prospective_rule_defects(Path('.')))"`. Lead L2 reads the census over the shipped tree: the number of tailed raise sites of the seven lifecycle files, the census and the prospective rule. Exact reading: a count and two lists the census module returns, with no substring or regular-expression match reading a value.

At the guide base, L1 prints `True` and L2 `1041 [] []`. On the stand-in, L1 prints `False` and L2 `1041 [] []`. In `pprev`, at `7d6da965`, L1 prints `True` and L2 `1041 [] []`.

#### What to do

1. **The predicate.** In `tests/test_refusal_route_census.py`, `ends_with_tail`'s command branch refuses a route holding `; `, beside the later-sentence check it already makes. The `none` branch, `NONE_ROUTE` and `TAIL` stay as they are: `TAIL`'s `\Z` is what step 2's second case pins, and lead L1 reads that line byte for byte. If the function's docstring states the rule, it says so too.
2. **The test.** In `RefusalRouteCensusUnitTests.test_a_mid_message_next_is_no_tail`, beside the planted `none`-form raise, plant two command-form raises: one whose `Next: <command>` continues after `; ` on the same line, and one whose command continues on the next line of the same message. Compare the census's whole return with `assertEqual`: all three planted sites, as `path:line`, in order.
3. Classify no shipped site and edit no table: the shipped tree already holds no message of either form (L2).

Reuse: `grep -n "def ends_with_tail" tests/test_refusal_route_census.py` → hit, line 116, the predicate; `grep -n "def test_a_mid_message_next_is_no_tail" tests/test_refusal_route_census.py` → hit, line 881, the named test; `grep -n "^NONE_TAIL = " tests/test_refusal_route_census.py` → hit, line 813, the planted `none` form; `grep -n "def _plant" tests/test_refusal_route_census.py` → hit, line 816, the planted-tree helper the test already uses.

Run the source command and L1 each in its own invocation. A sandbox that refuses a reading leaves it a pending check through `tools/writer_checks.py`, never a card failure; the final close runs it. Run every reading with `/Users/botmateusz/.claude/skills-runtime/bin` first on `PATH`, so each `python3` the readings start is that interpreter.

#### Scope
- Files: `tests/test_refusal_route_census.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_refusal_route_census`, whole;
  - the census's callers: `tests.test_inner_redispatch.RefusalRouteTests`, `tests.test_round_close.RefusalRouteTailTests`, `tests.test_round_evidence.RefusalRouteTests` and `tests.test_wave_driver_routes.WaveDriverRefusalRouteTests`;
  - the readers measured reading the module's bytes: `tests.test_artifact_layout.LiveCensusTests`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests`, `tests.test_lifecycle_gate_dispatch.CycleStateHookTests`, `tests.test_lifecycle_gate_dispatch.TargetedGateModuleSelectionTests`, `tests.test_lightweight_contract.ProseAssertionSubjectTests`, `tests.test_probe_runner.NodeTestInventoryTests`, `tests.test_round_evidence.ReceiptRoleCensusTests` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
  - the corpus sweep whose live subject holds the module: `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The predicate, at target.** `IV-02`'s source command prints `False` at the round's result commit, where the guide base prints `True`.
- [ ] **The anchor, pinned.** Lead L1 prints `False` at the round's result commit, where the guide base prints `True`: with `TAIL`'s `\Z` dropped, `test_a_mid_message_next_is_no_tail` fails.
- [ ] **The clause, pinned.** With the new `; ` clause reverted and the new test cases kept, `test_a_mid_message_next_is_no_tail` fails. Measured on the stand-in: `False 1 1 0`.
- [ ] **The shipped tree keeps its census.** Lead L2 prints the same tailed count, `[]` and `[]` at the round's result commit as at the agent's base (`1041 [] []` at the guide base). The seven tables are unchanged and still declare `COMPLETE = True`, and `git diff --name-only 24c8576ff4b1456d9a48665f360c14b0165c2b7b <result commit> -- tests/refusal_routes_*.py tools/refusal_route.py` prints nothing.
- [ ] **A tail is still a tail.** `RefusalRouteTailTests.test_the_composed_tails_are_tails_and_a_mid_message_next_is_not` passes unchanged, so a command at the end of a message and both composed tails still read as tails.
- [ ] `tests.test_refusal_route_census` passes whole at the round's result commit, with no existing assertion relaxed and no test removed.
- [ ] The whole-tree readers named in Scope pass at the round's result commit, each run by class or test name, and so does the corpus sweep `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at the round's result commit, as at the guide base, the `CLAUDE.md` context one-liner prints `[]` for `tests/test_refusal_route_census.py`, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Assertion style.** New checks compare exact values with `assertEqual`.
- [ ] `python3 -m ruff format --check tests/test_refusal_route_census.py` and `python3 -m ruff check tests/test_refusal_route_census.py` exit 0, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A command at the very end of a message is a tail: `ends_with_tail("refused. Next: python3 tools/round_close.py observe")` stays `True`.
- A command followed by `; ` and more text is no tail: the source reading prints `False`.
- A command followed by a newline and more text is no tail, and a census that loses `TAIL`'s `\Z` reads it as one: L1 prints `False`.
- The `none` form followed by `; ` and more text stays no tail, as at the base.
- A message variable whose rendering ends with a `{next_step(...)}` placeholder stays tailed: `test_a_message_variable_is_read_through_its_assignment` passes unchanged.
- Every shipped raise tailed at the agent's base stays tailed: L2's count does not move, and the census and the prospective rule stay `[]`.

#### Test scenarios
- **Unit:** a planted tree with three raises, the `none` form, a command continued after `; `, and a command continued on the next line, returns exactly those three sites. Dropping `TAIL`'s `\Z` makes the third read as tailed and fails the test; reverting the `; ` clause does the same to the second.
- **Integration:** the whole-tree census at the result commit returns `[]`, the prospective rule `[]`, and every refusal test of the four sweep modules passes.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: the terminal-step rule meets a two-layout pair that stops short — `test_cells_must_reach_terminal_in_both_layouts` asserts that a legacy and a new cell both ending at `launch-verify` leave the cited report unshaped

**Source:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-03`
**Severity/Priority:** low
**Workstream:** A — the carried target IVs
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6758 tests in 830.7s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `10d107720eded8085c28e1cd970d50ebda5f3b1d` on this host, the round-2 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_consumer_chain_e2e` 274.4 s (28 tests), `tests.test_refusal_route_census` 3.8 s (19), `tests.test_artifact_layout` 12.7 s (20), `tests.test_falsifiable_card_contract` 6.8 s (241), `tests.test_gate_reader_scope_contract` 3.4 s (23), `tests.test_lifecycle_gate_dispatch` 65.1 s (125), `tests.test_lightweight_contract` 15.3 s (130), `tests.test_probe_runner` 24.2 s (169), `tests.test_round_evidence` 151.9 s (243), `tests.test_version_consistency` 0.5 s (32). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`unshaped_consumer_reports` in `tests/test_consumer_chain_e2e.py` is `G-435-Q1`'s reader: a consumer report the newest release cites is shaped only by cells citing it in both layouts, each ending at `terminal`. Its loop first skips every cell whose steps stop before `terminal`, then requires the two layouts among the rest. `test_cells_must_reach_terminal_in_both_layouts` checks the layout half with a legacy pair, and the terminal half only with single-layout cells. A single-layout cell fails the layout half whether or not it reaches `terminal`, so the terminal check can be dropped with every assertion still green (`IV-03`, probe P13-1). A legacy and a new cell both stopping at `launch-verify` would be shaped by the loop without that check, and no test plants that pair.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-03` — Read how: `python3 -c "import sys,types,unittest,importlib;sys.path.insert(0,chr(46));from pathlib import Path;p=Path('tests/test_consumer_chain_e2e.py');s=p.read_text(encoding='utf-8');o='if not cell.steps or cell.steps[-1] != '+chr(34)+'terminal'+chr(34)+':';n='if not cell.steps:';assert s.count(o)==1;m=types.ModuleType('tests.test_consumer_chain_e2e');m.__file__=str(p.resolve());m.__package__='tests';sys.modules['tests.test_consumer_chain_e2e']=m;setattr(importlib.import_module('tests'),'test_consumer_chain_e2e',m);exec(compile(s.replace(o,n),str(p),'exec'),m.__dict__);r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_consumer_chain_e2e.UnshapedConsumerReportTests.test_cells_must_reach_terminal_in_both_layouts'));print(r.wasSuccessful())"` — from the toolkit root; proxy: the `str.replace` of the terminal-step condition stands in for the rule's regression; negative control: the same command replacing the layout pair with only `legacy` -> False (executed at emission)

Value at emission: True; target: False

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. Re-run at the guide base `24c8576f`, it prints `True`, the value at emission, and in `pprev`, at `7d6da965`, `True`. On the stand-in it prints `False`, its target, while the named test unmutated passes (`True 1 0 0`, `plan/runs/probes.out`). The command's own `assert` refuses a tree where the terminal-step condition does not occur exactly once, so a reading that ran is a reading of `unshaped_consumer_reports`.

#### What to do

1. **The pair.** In `tests/test_consumer_chain_e2e.py`, `UnshapedConsumerReportTests.test_cells_must_reach_terminal_in_both_layouts`: build a legacy and a new cell that both cite the test's report and both end at `launch-verify` (for instance `terminal_pair`, each cell's steps cut after `launch-verify`), and assert with `assert_report_paths` that `unshaped_consumer_reports` returns exactly that report for them. The case belongs inside this test, the one the reading runs.
2. Keep every existing case of the test, and leave `unshaped_consumer_reports` as it is: the reading's `str.replace` reads its terminal-step condition, which must stay once in the file, byte for byte.
3. Add no `CHAIN_MATRIX` cell and no `NO_CHAIN_SHAPE` key (`G-435-Q1`): the pair is fixture data built inside the test.

Reuse: `grep -n "def test_cells_must_reach_terminal_in_both_layouts" tests/test_consumer_chain_e2e.py` → hit, line 1146, the named test; `grep -n "def citing_cells" tests/test_consumer_chain_e2e.py` → hit, line 1101, the helper building `terminal_pair`; `grep -n "^THROUGH_TERMINAL = (" tests/test_consumer_chain_e2e.py` → hit, line 134, whose first five steps end at `launch-verify`; `grep -n "def unshaped_consumer_reports" tests/test_consumer_chain_e2e.py` → hit, line 337, the rule under test.

Run the source command in its own invocation, and `UnshapedConsumerReportTests` and `ChainCensusTests` by class, never the module whole: its end-to-end cells belong to the whole-tree gate. A sandbox that refuses a reading leaves it a pending check through `tools/writer_checks.py`, never a card failure; the final close runs it.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests` and `tests.test_consumer_chain_e2e.ChainCensusTests`; the whole-tree gate runs the module whole;
  - `tests.test_refusal_route_census`, whole: it imports `CHAIN_STEPS` from the module;
  - the readers measured reading the module's bytes: `tests.test_artifact_layout.LiveCensusTests`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests`, `tests.test_lifecycle_gate_dispatch.CycleStateHookTests`, `tests.test_lifecycle_gate_dispatch.TargetedGateModuleSelectionTests`, `tests.test_lightweight_contract.ProseAssertionSubjectTests`, `tests.test_probe_runner.NodeTestInventoryTests`, `tests.test_round_evidence.ReceiptRoleCensusTests` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
  - the corpus sweep whose live subject holds the module: `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The rule, pinned.** `IV-03`'s source command prints `False` at the round's result commit, where the guide base prints `True`: with the terminal-step check dropped, `test_cells_must_reach_terminal_in_both_layouts` fails.
- [ ] **The pair.** Inside that test, a legacy and a new cell that both cite its report and both end at `launch-verify` make `unshaped_consumer_reports` return exactly that report, compared with `assert_report_paths`.
- [ ] **Nothing else moves.** Every existing case of the test is kept. `unshaped_consumer_reports`, `CHAIN_MATRIX`, `NO_CHAIN_SHAPE` and `NO_CHAIN_SHAPE_REPORTS` are byte-unchanged, and `test_frozen_no_chain_shape_keys_match_the_ten_existing_reasons` passes, so `sorted(NO_CHAIN_SHAPE)` keeps the ten keys (BC-6).
- [ ] `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests` and `ChainCensusTests` pass at the round's result commit, and `test_newest_release_section_is_shaped` with them.
- [ ] The whole-tree readers named in Scope pass at the round's result commit, each run by class or test name, and so does the corpus sweep `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at the round's result commit, as at the guide base, the `CLAUDE.md` context one-liner prints `[]` for `tests/test_consumer_chain_e2e.py`, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Assertion style.** The new check compares exact values with `assertEqual`, through `assert_report_paths`.
- [ ] `python3 -m ruff format --check tests/test_consumer_chain_e2e.py` and `python3 -m ruff check tests/test_consumer_chain_e2e.py` exit 0, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A legacy and a new cell both ending at `terminal` shape the report: the test's first assertion returns `[]`, unchanged.
- A legacy and a new cell both ending at `launch-verify` leave it unshaped. With the rule's terminal-step check dropped they would shape it, and the test fails: the source reading prints `False`.
- Two legacy cells ending at `terminal` leave it unshaped: the layout half, unchanged.
- A single short legacy cell, a cell with no steps, and a cell citing an empty path leave it unshaped, as at the base.
- The newest `CHANGELOG.md` section stays shaped by the matrix as it stands: `test_newest_release_section_is_shaped` passes.

#### Test scenarios
- **Unit:** a legacy and a new cell citing one report, both ending at `launch-verify`, leave it unshaped. Dropping the rule's terminal-step check shapes it, and the test fails.
- **Integration:** `test_newest_release_section_is_shaped` passes at the result commit, with `CHAIN_MATRIX` unchanged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Goal package

The Goal package is reused, not written. The Goal doc, `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-goal.md` (19,269 B, SHA-256 `778887f5386639cb3678a784f26bac17c37423c2a34519cf8d45776b340d15d7`), and the parent plan (30,314 B, SHA-256 `7fe7691df882abcc484ff504b7edf60cddbec1b952bb7ae8c52061087aa2ab5b`) carry the same five values as the first guide, its two implementation reports and its two verification reports: Goal doc, First guide, Parent cycle, Severity floor `low` and Start profile `default`, with Round bound 20 and 2 rounds spent. Both came in with the package commit `c3f305fa1ffa082091b4124fdadafc4054dcb8b7`. The Goal doc's embedded condition is 3,956 characters (4,009 B), SHA-256 `be3ea8e5723c0eade85b9fb455b48c28f9023bbf2872f7efcd905f649041916a`, the same bytes as the parent plan's `~~~text` block. The parent `run` keeps driving that condition through the direct phase driver. It is not re-emitted here, and its `--runtime-profile` suffix stays empty, because the Start profile is `default`.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 3 of this cycle; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. IMPL-1 is record-only and owns no path, so the agent's files are IMPL-2's and IMPL-3's; no relation forces the three cards into one agent (`## Triage notes`, choices 1 and 2). No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the carried target IVs** — IMPL-1, IMPL-2, IMPL-3 — files: `tests/test_refusal_route_census.py`, `tests/test_consumer_chain_e2e.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 3 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are the cards' own readings plus the tests that reach or read the two owned files. Run a test by its full name, each module in its own process. Concretely, for Agent 1:
- IMPL-2: the source command, lead L1 and lead L2, each in its own invocation; `python3 -m unittest tests.test_refusal_route_census`, whole; then the readers and the corpus sweep its Scope names, by class or test name;
- IMPL-3: the source command; `UnshapedConsumerReportTests` and `ChainCensusTests` of `tests.test_consumer_chain_e2e`, by class; `tests.test_refusal_route_census`, whole; then the readers and the corpus sweep its Scope names, by class or test name;
- IMPL-2 and IMPL-3: the `git diff --name-only` commands of their Definitions of Done, `python3 -m ruff format --check` and `python3 -m ruff check` over the two files, `python3 -m mypy`, `python3 tools/context_budget_rerecord.py check --root .` and `python3 tools/skill_payload_budget.py`;
- IMPL-1: the source command.

Not in a worker: the whole suite; `tests.test_consumer_chain_e2e`, `tests.test_round_close`, `tests.test_round_evidence`, `tests.test_lifecycle_gate_dispatch`, `tests.test_inner_redispatch`, `tests.test_wave_driver_2`, `tests.test_refusal_route_chain_e2e` and `tests.test_lightweight_contract`, each whole; two modules in one process; `python3 tools/context_budget_rerecord.py apply` in any form; `./install.sh`, any consumer repository, a real `agy`, `claude` or `codex`, any read or write under `~/.gemini`, and any push or remote call. The whole-tree gate runs the modules.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- **Blocker mode** (`G-426`). Before the wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- Wave 1. The delegated run `c30-tr-iv-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3`, `--verification docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md` and `--execution-budget` naming `{"record":"docs/cycle-state/review-cycle-direct-change-20261203-1447-ledger-20261203-1556.md","feedback":"docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md","kind":"planned","cycle":0,"dispatch":"c30-tr-iv-w1"}`. It is closed by `close-round 1 c30-tr-iv-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- No context re-record. No recorded value moves (`## Triage notes`, choice 2). So the final close's `context` step prints `context budget: apply OK; 0 files changed`, its `commit` step has nothing of its own to land, and one final close suffices. If it prints anything else, that is a deviation, re-recorded by `CLAUDE.md`'s two-pass route before the whole-tree gate.
- Whole-tree gate. The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, with the layout-differential lane included. It runs under the host gate lock on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone: IMPL-1's source command, IMPL-2's source command with leads L1 and L2, and IMPL-3's source command.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with the run directory `records.noindex/c30-tr-iv-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. Besides the cards' readings, it runs, read-only and in its own scratch clones:
  - IMPL-1's source command from a checkout at `7d6da96558f637cdb23fb807415feff5e02a9922`, its negative control off target;
  - IMPL-2's source command and lead L1 from a checkout at the guide base, and the revert of its `; ` clause with its test cases kept;
  - IMPL-3's source command from a checkout at the guide base.
  It may re-run the planner's `plan/` readings and stand-ins. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261203-1439-toolkit-repair.md` re-runs `OP-01` to `OP-07`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-9.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261204-0200.md`
- Scope: `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-01`, `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-02`, `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-verify-report-20261203-2340.md#IV-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `24c8576ff4b1456d9a48665f360c14b0165c2b7b`, where every planning reading ran. Its staged gate, plan admission and resume ran in a shared clone of it with this guide staged, and `resume` admitted it from a scratch commit in a second clone (`## Planning base and evidence`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205.md`
