# Implementation guide — protected delivery under Antigravity (`agy`), round 5: a canonical `pre-admission-blocked-v1` refusal passes the staged verification gate, and the repaired IV-01, IV-03 and IV-04 re-measure at target with no product byte (target-IV replan of IV-01..IV-04)

**Toolkit version:** 16.12.66
**Source:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md`
**Generated:** 2026-12-03 10:09 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261202-2202.md`
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-direct-change-20261202-2202.md`, for delivery round 5 of bound 20. It replaces `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202.md` as the cycle's current guide, in the same Goal package. Its one source is the cycle's verification head, `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md`. That head verified IMPL-2 to IMPL-6 of the first guide (IMPL-1 `not checked` there, verified earlier), closed `OP-04`, emitted no new IV, and carries four open target IVs by their original refs:
- `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-01` (⚠️ med., `Class: singular`, `Reach: pipeline`, card IMPL-5 of the first guide) → IMPL-1, record-only. Under agy a launched verifier could not reach a verdict, because the payload ordered admission before any read while the adapter admits only after `kill`. The first guide's IMPL-5 repaired it in rounds 3 and 4 with the host-bound judgment admission, and the 0928 head read its expected effect at target in a live G-441 run.
- `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-02` (ℹ️ low, `Class: singular`, `Reach: pipeline`, `Source` holistic) → IMPL-2, this round's one product card. The canonical `pre-admission-blocked-v1` verification report cannot pass the staged verification gate. Without `**Source:**`, `StagedFindingClassTests.report_guide` refuses it; with one, the canonical grammar refuses the preamble.
- `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-03` (⚠️ med., `Class: singular`, `Reach: pipeline`, card IMPL-4) and `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-04` (⚠️ med., `Class: singular`, `Reach: pipeline`, card IMPL-5) → IMPL-3, record-only. The shared agy member proof refused a completed member whose database held status-7 steps (tool calls agy rejected and the member retried), at the writer and at the judgment collect alike. The first guide's IMPL-4 and IMPL-5 repaired it in round 4, and the 0928 head read both expected effects at target.

The invocation was `/impl-guide docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md low --goal`. The head's own Handoff `Next` is the same command without `--goal`. With `--goal` and a verification report, the skill validates the Goal package and resumes it: the head carries the five identity values, and the executable oracle routes its target-IV evidence to the re-plan phase, which is this guide. So it is written as an IV re-plan. It copies the five identity values and the Acceptance sweep row, re-extracts no business criterion, and writes no Goal doc (`## Goal package`).

At the guide base `49e8a7d6a1226ad135d0168259371cfcce860351`, `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202.md --verification docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md --ledger docs/cycle-state/review-cycle-direct-change-20261202-2202-ledger-20261202-2234.md` exits 0 (`plan/runs/resume-base.out`). It prints:
- `phase` `verify dirty` and `next_action` `target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only`;
- `next_attempt` 5, `spent_rounds` 4, `round_bound` 20 and `budget_state` `available`;
- `dirty` empty, `repair_selection` empty, and `verified` the first guide's `IMPL-1` to `IMPL-6`;
- `open_target_ivs` exactly the four refs above, `open_historical_ivs` and `open_below_floor_ivs` empty, and `outcome_pending` the one root `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md`.

`python3 references/finding_guard.py open --root .` at the guide base reads `open findings: 64 / 1953` (`plan/runs/open-base.txt`). Of this lineage it lists exactly the four IVs, each `unplanned`, `no guide`. The floor is `low`, so all four clear the severity filter. Each open ref's own finding row was matched case-insensitively against `antigravity`, `agy`, `gemini`, `swarm`, `pre-admission`, `preamble`, `source tuple`, `StagedFindingClass`, `report_guide`, `status 7`, `status-7`, `error_details`, `_executor_models`, `agy_member_return`, `collect_judgment`, `deadlock`, `admission before` and `admission-first` (`plan/open_keyword_match.py`, `plan/runs/open-keyword-match.out`). Only these four rows match, so no card carries an extra recurrence Source.

Triage of the four IVs, Step 1 item 6:
- All four declare `Reach: pipeline`. Item 6 proposes each a decision row routing it to the next release's source report, with `Revisit when` that release. That proposal stands for Mateusz. No operator is in this planning conversation, so it is unconfirmed: no row is written, and a target-IV replan cards them instead. `resume` admits a direct-only replan only when its cards source every target IV of its head that no committed decision closed.
- None is proposed `rejected`: no reach is `synthetic` or `none`.
- No `landed` row is proposed. The work of IV-01, IV-03 and IV-04 went in through the first guide's own cards, IMPL-4 and IMPL-5 in rounds 3 and 4, which the 0928 head verified. It is no direct commit outside the cycle's cards, and the closure the lifecycle gives a carried target IV is this replan's card, independently verified. IV-02's work has not landed: its Read how, re-run at the guide base, prints its value at emission.
- Each class still holds at the guide base. `report_guide` is the one staged reader that demands a standalone Source tuple of a verification report; its two verification callers are the two tests IMPL-2 names. `_executor_models` is the one step-status check every agy member proof runs (`_agy_prove`). `launch-verify` and `launch-outcome` are the two judgment launches that host-bind admission.

Attempted cycles on each subject, Step 1 item 7. An attempted cycle wrote a card for the subject, executed it and recorded an outcome, and the subject still did not close; convergence clears the count. The lines come from the four verification reports, the four implementation reports and `git log` over the subjects' files.

| Subject | Earlier cycle that named or touched it | What it changed | Card ref and recorded outcome | Attempted |
|---|---|---|---|---|
| IV-01: the agy judgment roles' admission order | Round 1, wave `c30-agy-w4` | the agy route at the verifier, the outcome owner and the terminal owner, in `tools/wave_driver.py`, `tools/protected_runtime_record.py`, `tools/terminal_owner.py`, `tools/round_close.py`, `tools/agy_models.py`, `references/antigravity-runtime.md` and their tests | `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202.md#IMPL-5` `verified` in the 0127 report. That cycle converged; the 0346 report's live run found `IV-01` afterwards, which is fresh growth | 0 |
| IV-01 | Round 2, waves `c30-agy-r2-w1`, `-w3`, `-w5` | `tools/agy_models.py`, `tools/wave_driver.py`, `references/antigravity-runtime.md`, `tests/test_agy_launch.py`, `tests/test_agy_routes.py` and `tests/test_agy_delivery_e2e.py` (IMPL-1, IMPL-4, IMPL-6) | IMPL-5 was not attempted; the 0346 report re-measured it `partial` and emitted `IV-01` | 0 |
| IV-01 | Round 3, waves `c30-agy-r3-w4`, `-w5` | the host-bound judgment admission: `tools/wave_driver.py`, `references/antigravity-runtime.md`, `tests/test_agy_routes.py` and `tests/test_agy_delivery_e2e.py` | IMPL-5 `partial` in the 0705 report, on `IV-04`, a fresh finding; that report's live run 2 read `IV-01`'s verifier half at target, and quota stopped the outcome owner | 1 |
| IV-01 | Round 4, waves `c30-agy-r4-w3`, `-w4`, `-w5` | `tools/protected_runtime_record.py`, `tests/test_agy_routes.py` and `tests/test_agy_delivery_e2e.py` | IMPL-5 `verified` in the 0928 report, whose live G-441 run read `IV-01`'s expected effect at target with `"cycle_complete": true`. The subject converged, which clears the count | 0 |
| IV-03 and IV-04: the agy step-status proof | Round 3's verification, the 0705 report | nothing; its live run 1 found the status-7 refusal | no card was written for the subject before the 0705 report emitted it | 0 |
| IV-03 and IV-04 | Round 4, waves `c30-agy-r4-w3`, `-w4` | `_executor_models` in `tools/protected_runtime_record.py`, and `tests/test_agy_routes.py` (IMPL-6's wave 5 added recorded-error members to `tests/test_agy_delivery_e2e.py`) | IMPL-4 and IMPL-5 `verified` in the 0928 report, both readings `complete`. Converged | 0 |
| IV-02: a canonical pre-admission refusal at the staged gate | `d5e99e77` (2026-09-27) and `0598cf05` (2026-11-29, the finding-class package's IMPL-2) | the canonical preamble check, then `StagedFindingClassTests.report_guide` | no card on this subject; the conflict between the two was first named by the 0346 report | 0 |

Every attempted count is 0 at the guide base, so the non-converging gate does not fire. The paperwork gate reads what each prior cycle changed. Rounds 1 to 4 each changed tool and test files, so no paperwork cycle precedes this round, and this round changes one test module, so that gate does not fire either.

This guide proposes nothing `rejected`, `discharged` or `landed`, and writes no decision row. No card waits for an operator decision.

The stamp `0937` is this planning run's identity: the coordinator's planning brief, the run's first artifact, dates from 09:37 CET on 2026-12-03, and the planner's shared clone from 09:40 CET. The planner wrote this guide off-tree from 10:09 CET and ran the staged gate, plan admission and resume in shared clones.

## Planning base and evidence

- **Base.** The guide base is `49e8a7d6a1226ad135d0168259371cfcce860351` on `claude/delivery-overhead-cuts-20261013`, the commit of the cycle's `O(4)` observation. The head was measured at `82fa4fd96693a1f1dae2c68d0d989ad87d0522ac`. `git diff --name-only 82fa4fd9 49e8a7d6` names only the head itself, the ledger and the ledger's `open-refs-4.json` evidence. So every product byte the four IVs read is byte-identical to what the head verified. Since `IV-03`'s emission at `69816d926deca0d86b641b963b6728dc65c7536e`, `tools/protected_runtime_record.py` changed by 27 insertions and 5 deletions, the round-4 repair.
- **Trees,** `git clone --shared` clones of this repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/agyiv/`:
  - `pclone`, detached at the guide base. It ran `resume`, the open set, `gate-reuse`, the context packet, every base reading and every lead, then the staged gate, plan admission and `prospective_replan_errors` over this guide, staged. It is left in place;
  - `pprev`, detached at `69816d926deca0d86b641b963b6728dc65c7536e`, the emission commit of `IV-03` and `IV-04`: the off-target control of their reading and of lead L3;
  - `pstand`, the guide base plus two uncommitted planning stand-ins: `plan/standin_iv02.py` (SHA-256 `f3e0e8944d6b2fdb8f3ba1e2cfccee21b380b9b9f0784e6131d8ff94ba05a215`) puts the exemption into the two staged verification tests, and `plan/standin_iv02_test.py` (SHA-256 `3b8369297ce4c0ef457f2315bec59e7955b54f300a16564175acdef494daec43`) adds one self-test. The resulting module is `plan/standin-final.py`, 375,640 B, SHA-256 `c3aa5e368396a0aa550ae7c5292011e019f615a7ec28fac98ffd6c6092f2cd4f` (+102 lines over the base's 371,228 B). It stands in for the round's result commit. It is planning evidence, not a deliverable: a writer may read it and need not follow it;
  - `presume`, the guide base plus one planning scratch commit holding this guide's final bytes alone, so that public `resume` could read its admission from committed bytes. That commit is planning evidence, not this guide's commit;
  - `plan/roots/`, disposable `git clone --shared` roots of the IV-02 sample at `62b71fa14cd7e71bbe482fc0873fd75fa74b1b29`, for IV-02's reading and its controls.
- **How the readings ran.** `plan/` below is this planner's folder in that `agyiv/` directory. Every command ran through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`. `PYTHONPATH` and `VIRTUAL_ENV` were unset (`scripts/env.sh`), `TMUX` and `TMUX_PANE` removed, `PYTHONDONTWRITEBYTECODE=1` set, and `PLUMBRULE_HOST_GATE_LOCK` pointed at `agyiv/private-host-gate.lock`. `plan/cells.py` (SHA-256 `5be614ca92882efbcb0d297812df6407534730ce02a34907a2918011ea25fd51`) copied each IV's four Expected-effects cells byte for byte from the committed source reports into `plan/cells/cells.json`, and `IV-03`'s and `IV-04`'s command, byte-identical in both cells, into `plan/cells/iv-03-read-how.cmd` (command SHA-256 `fca0b05bbe1950f1224f88f4e0d416966ed06fce3ffb168a745dbd88da3638ee`). The leads are `plan/leads/L1.cmd` (`a28a1a2548677017c29e315df6c365c40ba4d9639c4baac161861a9172ea1fa1`), its control `plan/leads/L1-neg.cmd` (`bce799c5ae86a6033b7467474702f95fb825f64ac087cb42e3139b9d6dbc6801`), `plan/leads/L2.cmd` (`2de0de72827bf6017120564a2491427fd477ca4592388672447d3143a8ce6ef1`) and `plan/leads/L3.cmd` (`b1c18b9f94a0c6316fd69d746c8049e0419858ae3c81c053e66338f7ef9de3fa`), each a line of the cards below.
- **Readings at the guide base, then on the stand-in** (the cards list them with their targets, `plan/runs/leads.log`):
  - `IV-02`'s reading, as lead L1, prints `{'exit': 1, 'mechanically_valid': False, 'errors': 2}`, then `{'exit': 0, 'mechanically_valid': True, 'errors': 0}`. The two errors at the base are `StagedFindingClassTests.test_staged_verification_reports_check_critical_path_exercises` and `test_staged_verification_reports_have_class_and_control_readings`, each refusing `verification report has no readable Source tuple`: `IV-02`'s value at emission (`plan/runs/iv02-base.out`). L1's control, the 0346 verifier's `draft-with-source.md`, which adds a `**Source:**` preamble line, prints `{'exit': 1, 'mechanically_valid': False, 'errors': 2}` at both: `pre-admission blocked report preamble is not canonical` and the report reader's `BoundDispatchReportTests` with it.
  - The staged dispatcher over the canonical draft, staged in a sample clone (`plan/roots/iv02-plan`), with the stand-in toolkit exits 0. All seven gates it selects for the `verification` role pass: `lossless`, then the finding, falsifiability, goal, lightweight, report and runtime readers, with 21, 128, 18, 79, 338 and 208 tests (`plan/runs/iv02-stand-dispatch.out`). At the base the dispatcher stops at the falsifiability reader, the third gate, so this is the first run in which the four readers after it read the canonical draft.
  - Two more controls exit 1 at the base and on the stand-in alike (`plan/drafts/`, `plan/runs/iv02-no-marker-*.out`, `plan/runs/iv02-with-iv-*.out`). The canonical draft without its `Protected admission` marker line, an ordinary verification report with no `**Source:**`, still fails both staged class tests. The canonical draft with an `IV-01` token in its Card verification Evidence fails the grammar (`pre-admission blocked report emits IV`) and both staged class tests.
  - `IV-03`'s and `IV-04`'s reading prints `complete` at the base and on the stand-in, and `ProtectedAdmissionError: Antigravity collection: conversation database holds an unfinished step`, their value at emission, in `pprev`. The same command on run 2's writer and verifier collections prints `complete` in both trees.
  - Lead L3, the four status-7 route tests, prints `4 0 0` at the base and on the stand-in, and `4 0 4` in `pprev`, where none of the four exists yet.
  - Lead L2, `IV-01`'s in-suite control, prints `1 0 0` at the base and on the stand-in.
  - `IV-01`'s own reading is a live agy run, and this planning stage may start no agy. The 0928 head read it at target: a `[done]` verifier post, a published verification report, the outcome owner admitted at `gemini-4-neon-xhigh`, and `"cycle_complete": true`.
- **The stand-in's self-test, both directions.** On `pstand` the self-test passes, and so do all 18 `StagedFindingClassTests`. With the exemption removed and the self-test kept (`plan/probe-revert.py`), it fails on the canonical case, `('refused', 'refused')`. With the exemption widened to the marker alone (`plan/probe-widen.py`), it fails on the `IV` token and `Source` preamble cases, `('passed', 'passed')`.
- **Census.** Not the full suite. The candidate readers are every test whose module enumerates test sources (`glob("test`, `"tests").glob`, `tracked_records("tests`, `getsource`, `discover_modules` and the `tests/*.py`, `tests/test*.py` and `tests/test_*.py` patterns), the tests that name `tests/test_falsifiable_card_contract.py` or `StagedFindingClassTests`, and all 92 declared `corpus-sweep` tests of the 11 modules `GATE_COMMANDS` runs. `plan/census.py` (SHA-256 `e61205cca27ae6237e76429d0fd30215c21e4f57a97bbc84776fc1166633748e`) ran each on the stand-in in its own process, under an audit hook recording every `open` of `tests/test_falsifiable_card_contract.py`; a read made by a grandchild process is not observed. Every one passes (`plan/runs/census-standin.json`, `plan/runs/census-sweeps-standin.json`). Outside the module itself, the ones that open the file are the readers IMPL-2's Definition of Done names, and exactly one of them is a corpus sweep, `LifecycleFixtureRoleTests`.
- **Budgets,** at the guide base, then on the stand-in. `tests/test_falsifiable_card_contract.py` grows 371,228 → 375,640 B. The `CLAUDE.md` context one-liner prints `[]` for it at both: no family reads it on a mandatory path. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at both. `python3 tools/skill_payload_budget.py` exits 0 at both, with byte-identical output (SHA-256 `0be435f35f3645d557dd8a34ee3d109ed805baacab7962188e73b603d9f1de1a`). It warns about `impl-guide` (47,997 B, 3 B under the 48,000 B target) at both, and no card touches `impl-guide/SKILL.md`. **No mandatory-path byte count and no recorded context figure moves.**
- **Quality on the stand-in.** `python3 -m ruff format --check tests/test_falsifiable_card_contract.py` prints `1 file already formatted`, `python3 -m ruff check tests/test_falsifiable_card_contract.py` prints `All checks passed!`, and `python3 -m mypy` prints `Success: no issues found in 59 source files`.
- **The context packet.** `python3 tools/context_packet.py build --root . --commit 49e8a7d6a1226ad135d0168259371cfcce860351` with the four IV requests exits 0, and `verify` with the same requests exits 0. Its `full_read_paths` are the 0346 and 0705 reports, which this planner read in full, beside the 0928 head.
- **This guide's own gates,** run on its final bytes, staged in `pclone`:
  - `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261203-0937.md --execute` exits 0 (`plan/runs/gate-final.log`). It derives the role `guide-goal-plan`, its lossless check reads `finding guard: ok (1953 findings, 1749 cards, 64 open)`, and all seven Markdown readers it selects read `OK`: the finding, falsifiability, goal, lightweight, report, review-cycle and runtime readers, with 21, 128, 18, 79, 338, 37 and 208 tests;
  - `round_close.prospective_replan_errors`, which that gate's `test_every_staged_replan_guide_passes_resumes_own_admission` calls, resolves the predecessor to the 0928 head and the first guide, runs `resume_machine` with the cycle's one ledger on this staged guide, and returns `[]`;
  - `python3 tools/round_evidence.py plan-admission --root . --guide docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261203-0937.md --wave 1` exits 0 with `{"agents":["Agent 1"],"refusals":[],"schema":"guide-plan-admission-v1","wave":1}`. The form `prepare` uses, with `--cards IMPL-1,IMPL-2,IMPL-3`, prints the same, exit 0;
  - `python3 references/finding_guard.py open --root .` with this guide staged still reads `open findings: 64 / 1953`, and lists `IV-01` planned by `IMPL-1`, `IV-02` by `IMPL-2`, and `IV-03` and `IV-04` by `IMPL-3`, each `not attempted`;
  - public `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261203-0937.md --verification docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md --ledger docs/cycle-state/review-cycle-direct-change-20261202-2202-ledger-20261202-2234.md` refuses a guide that is only staged, exit 1: `round close blocked: resume/committed-artifact: docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261203-0937.md is unavailable at 49e8a7d6a1226ad135d0168259371cfcce860351`;
  - the same command in `presume`, with this guide committed alone on the guide base as a planning scratch commit, exits 0. It prints `phase` `implement`, `next_action` `admitted target-IV replan: first attempt of the new guide`, `next_attempt` 5, `repair_selection` empty, `launch_admitted` false, `repair_invocation` null, `spent_rounds` 4 of `round_bound` 20, `budget_state` `available`, `stop_reason` null and `open_target_ivs` empty. Its `guide_chain` links this guide to the first guide through `source_verification`, the 0928 head. That scratch commit is planning evidence, not this guide's commit.
- **Version.** The toolkit reads `16.12.66` from `version.txt` at the guide base, and that is the version recorded above. The 16.12.67 release is the coordinator's step after every card is verified.
- **Whole-tree baseline.** `Ran 6626 tests in 775.0s across 168 modules (0 failed)`: `python3 tools/concurrent_test_run.py` at `40447ea88449c0782655ad0a10cf51f9aa67303e` on this host, the round-4 final close. `~/.local/state/plumbrule/gate-timings.jsonl` holds its 168 module rows at `jobs` 18, 6,626 tests, every `returncode` 0. `python3 tools/round_evidence.py gate-reuse --root . --measured 40447ea88449c0782655ad0a10cf51f9aa67303e --head 49e8a7d6a1226ad135d0168259371cfcce860351` exits 1 with `"reusable": false`: the ledger and its `open-refs-4.json` evidence are changed gate inputs, and the 0830 implementation report and the 0928 head are receipted (`plan/runs/gate-reuse-40447ea8.json`). So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. The round removes no test and adds at least one, so that count is at least 6,627.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261202-2201-op05-and-antigravity-delivery.md`:
  - `G-440-Q1` to `G-440-Q4`: the swarm route, writer collection before `kill`, the refusal when the floor model is unavailable, and `gemini-4-neon-xhigh` as the only judge;
  - `G-441` (Mateusz, "D1-A"): the live acceptance runs unattended with `--dangerously-skip-permissions`, only on a sample repository under `.plumbrule/tmp.noindex/`, and the verifier owns it.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md#G-435-Q1`: every end-to-end cell runs to `cycle_complete` in both layouts, with no `NO_CHAIN_SHAPE` exemption. This round adds no cell.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md`, `G-428-Q13` (nothing moves off a delivery skill's mandatory path) and `G-428-Q15` (rules reach each role by code-owned inclusion and fail-closed readers). IMPL-2 changes one test module and no mandatory-path file.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline, and `high` stays with Claude. Delegated writers run readings with the absolute interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3`. This planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`).
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` and `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: the release authority. This guide plans no release step.
- `G-443`, the coordinator's default named in the planning brief: an agy 429 quota stop is an external stop, never a toolkit verdict; the live run uses the smallest sample cycle, and on a 429 it waits and resumes from committed state. It has no committed register row (the 0830 implementation report's Warning 6, and the 0928 head's holistic audit), so it binds the coordinator's procedure, not a card.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. No card creates a module. Memory was not read: this planning stage runs from a Plumbrule stage brief, and the cycle coordinator owns memory.

**Deviations from the sources, with reasons.** None narrows a requirement:
1. **IV-01, IV-03 and IV-04 are record-only.** Their Recommendations were carried out by the first guide's own IMPL-4 and IMPL-5 in rounds 3 and 4, and the 0928 head read each expected effect at target over bytes unchanged since. What remains is their closure. The lifecycle's form for a card that closes on its reading, not on new bytes, is the record-only card: `references/review-lifecycle.md` `## Card verification` closes it on its own `#### Reading at guide time` re-run returning its target, with outcome `verified` and no linked commit. `references/historical-reader-adjudication.md` step 6 gives a direct-only target-IV replan the same card when an independent verification already checked the repair and the bytes are unchanged: Scope `Files: none`, an execution-plan files cell carrying no path of its own, and a verifier needing a fresh positive reading at target plus a negative control off target. The delivery route carries the shape end to end: `RECORD_ONLY_CONTEXT` in `tools/wave_driver.py`, the `— measure-only` status line in `tools/workflow_codex.py`, the `none — record-only` Commit cell in `references/implementation-report-authorship.md`, and `tests/test_delivery_flow_e2e_5.py`, a re-plan of a head's `IV-01` whose record-only re-cards close the attempt. Those route texts name a blocked round and a historical adjudication. The condition they rest on holds here too: an independent verification already measured each reading at target, over bytes `git diff --name-only 82fa4fd9 49e8a7d6` shows unchanged. No product byte would make any of the three readings more true.
2. **IV-03 and IV-04 share one card.** One command reads both, byte-identical in both cells, and IV-04's Recommendation reads "Fix it with IV-03 in the shared proof". IV-01 keeps its own card, because its reading is the verifier's live run. An agy quota stop can delay that run without touching the deterministic reading of IV-03 and IV-04.
3. **IV-02's mechanism: the exemption, not the Source line.** The Recommendation offers two mechanisms: exempt `pre-admission-blocked-v1` from the class readers, or admit its Source line. `references/report-draft-preflight.md` already states that the canonical refusal's only Source tuple is its Handoff tuple, and that an extra preamble still refuses. `references/runtime-execution.md` `### Pre-admission blocked disposition` permits no other heading or prose. Admitting a preamble Source line would rewrite both. One of them is the file the dispatcher's `--targeted-gate` cannot admit, and both sit on delivery mandatory paths. The class readers have nothing to read in a canonical refusal: the grammar refuses any `IV-` token, every card is `not checked`, and the five permitted sections leave no room for a Critical path exercise table. So IMPL-2 takes the first mechanism, scoped to a report the complete grammar admits, and both readers keep reading every other verification report.
4. **A lead for IV-02's Read how.** The source cell is a manual procedure with `<root>` and `<toolkit>` placeholders, so `close-round --final` would record it as a manual row. Lead L1 is the same procedure as one command, run from the toolkit root at the commit under test. It prints exact structural values: the preflight's own exit status, its JSON's `mechanically_valid`, and its error count.
5. **IMPL-1's in-suite control.** `IV-01`'s off-target value was observed live by the 0346 verifier, at `b40fcc69`. Lead L2 runs the suite's own reproduction of it, `LegacyAgyChainTests.test_the_admission_first_payload_blocks_the_verifier`, at the result commit. Under the payload before `IV-01`'s repair, the verifier member posts the live `[blocked]` deadlock, and publication is refused. A live off-target agy run would cost a second agy session for no new fact.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **One agent, one wave.** IMPL-2 owns one test module, and IMPL-1 and IMPL-3 own no path. One agent carries all three: the record-only cards add no owned path and no writer commit, and a second agent would cost a second delegated executor run for two status lines. No relation forces the sharing.
2. **The four wave relations, derived for each pair:**
   - Relation 1: no card's Definition of Done states a byte count, payload size or headroom figure over a path a sibling rewrites. IMPL-2's file is read by no sibling's reading.
   - Relation 2: no card extends an artifact a sibling creates.
   - Relation 3, derived by running the readers that write the values. On the stand-in, `context_budget_rerecord.py check` prints `0 files changed`, the context one-liner prints `[]` for `tests/test_falsifiable_card_contract.py`, and `skill_payload_budget.py` prints byte-identical output. `git grep -l test_falsifiable_card_contract -- tests/fixtures .plumbrule` prints nothing. No recorded value moves.
   - Relation 4: no card removes anything.
   - No claim conflict. IMPL-1's live reading runs at the result commit, which carries IMPL-2's change. That change only lets the staged gate publish a canonical refusal: a verifier that blocked before admission could now publish its abstention, which still reads off target for IMPL-1, never on.
3. **Tier.** All three cards are `standard`, so Agent 1 is `standard`, which X-10 sends to Codex Luna.
   - IMPL-2 is not `economy`: it changes a staged gate reader, which is verification-related work, and it leaves design choices to the executor (where the exemption sits, how it recognises a canonical refusal, how the self-test stages its variants). It is not `high`: no card on its subject recorded `failed` or `partial`, and it creates no mechanism another card depends on.
   - IMPL-1 and IMPL-3 are re-measurements, verification-related work that never goes below `standard`. Neither repeats a failed or partial attempt: the cards whose partial outcomes they follow were repaired and verified.
   - ⚠️ severity selects no tier.
4. **Scope floor, derived.** The IV tables carry no `Area` column, so `card_source_finding_paths` judges none of them. IV-02's Location names `tests/test_falsifiable_card_contract.py`, IMPL-2's Scope, and `tools/report_preflight.py`. The second is left out: the preamble check the fix agrees with lives in `tools/pre_admission_report.py`, which `tools/report_preflight.py` imports. Both stay byte-unchanged, because the canonical form is theirs. The tracked `tests/*.py` naming the module were read (`git grep -l test_falsifiable_card_contract -- 'tests/*.py'`). `tests/test_source_field_census.py` lists it as a census file, `tests/test_lifecycle_gate_dispatch.py` and `tests/test_round_evidence.py` name it as a staged input or a census row, `tests/test_runtime_execution_contract.py` uses its name as synthetic `Area` data, `tests/artifact_layout.py` places it outside the lane, and `tests/test_round_close_2.py` drives its staged reader. None asserts the module's bytes, and each passes on the stand-in, so none joins the Scope. IMPL-1 and IMPL-3 read `Files: none`.
5. **Gate reader.** `tests/test_falsifiable_card_contract.py` is the module the `markdown-falsifiability-reader` gate runs whole, so IMPL-2 carries it as its `**Gate reader:**`.
6. **Whole-tree readers, named.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So IMPL-2's Definition of Done names every reader the census measured opening its file, and the one corpus sweep whose live subject holds it.
7. **No release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md` stay as they are. The 16.12.67 release, and the agy note `CLAUDE.md` defers to it, are the coordinator's step under G-162 and G-175, after every card is verified.

Source assumptions carried into the cards:
- The singular classes hold (`## Subject history and triage`).
- agy records a rejected, retried tool call as a finished `steps.status` 7 with its `error_details`, the model the 0928 head verified (the 0830 implementation report's Warning 4).
- The IV-02 sample `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0254/sample` and its draft (SHA-256 `90ae1f722850e1bbcb4bbddd0abc4cc50c87940e9771b4b4f120bf0e95540237`), and run 1's retained writer collection `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0559/retained-writer-run/agy/agent1-workstream-a/collection.json` (SHA-256 `d5956272b763e84deccd510c200b5cf67a382e164e37f6c2f12fa35f1f59b97c`), stay in place until the closing outcome is committed. The IVs' own readings read them.

## Open at planning

- The coordinator commits this guide and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close. If a commit changes `tests/test_falsifiable_card_contract.py`, `tools/pre_admission_report.py`, `tools/report_preflight.py`, `tools/protected_runtime_record.py` or `tools/wave_driver.py` before the wave is prepared, the writer starts from the then-current HEAD and re-runs every reading of the three cards before writing.
- This guide's first dispatch is fed by its replan source (`references/execution-cost-controls.md`). Its execution budget names `"feedback"` as `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md`, and `prepare` passes `--verification` with the same path. Its implementation report records `Previous verification-chain head` `none` and that report as its `Verification feedback`.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from Mateusz, or runs the agent natively at its tier.
- If the integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index --message-file` and records it as a deviation.
- **For Mateusz, not blocking this round: the routing proposals.** All four IVs are `Reach: pipeline`, which Step 1 item 6 proposes as decision rows routing them to the next release's source report. Unconfirmed, they are carded here. A confirmed routing row before the wave would drop a card, and that goes through a decision report and a new admission, never through the writer.
- **No class rows are owed.** All four IVs declare `Class: singular`, so the implementation report owes no `## Class sweeps` row, and the verification owes no `## Class negative controls` row. Every `IV-nn` the verifier emits still declares its class and its `First found by:` clause before `Reach:`.
- **IMPL-1's reading is the verifier's live run (`G-441`).** Under `G-443`'s defaults it is the smallest sample cycle, and on an agy 429 the verifier waits and resumes from committed state. A quota stop is an external stop, never this card's `failed`: an unread live reading leaves IMPL-1 unverified, and `IV-01` open, until a fresh run reads it. On this host an agy coordinator resolves `/review-cycle` through `~/.gemini/config/skills` (the primary checkout) before a workspace clone, so the prompt names the clone under test, as the 0346, 0705 and 0928 verifiers' prompts did. That line is the verifier's procedure, not a product change.
- **The record-only writer.** Agent 1's executor ends the status lines of IMPL-1 and IMPL-3 with exactly ` — measure-only` and gives them no delivered path. The integrator records each one's Commit cell as `none — record-only`, with one row of Kind `measure-only` whose Observed cell gives the reading it re-ran.
- **For Business-verify, not blocking this round.**
  - BC-5 reads the live acceptance in the verification report of the closing chain. If this round's verification becomes the closing head, IMPL-1's live run is that evidence.
  - BC-6's count floor of 6,484 holds: this round removes no test.
  - BC-6's "no test weakened": IMPL-2 narrows what two staged readers demand of a report the complete canonical grammar admits, and nothing else. Its self-test and L1's control show both readers still refusing an ordinary report without `**Source:**`, a marked report with an `IV-` token, and a marked report with a preamble Source line.
- **No writer runs the whole suite or a long module whole.** `tests.test_round_close_2`, `tests.test_round_evidence`, `tests.test_lifecycle_gate_dispatch` and `tests.test_agy_delivery_e2e` run by class or test name in a worker, never whole. The whole-tree gate runs them.
- At the baseline the slowest modules were `tests.test_agy_delivery_e2e` (381.9 s) and `tests.test_round_close_2` (235.2 s), against the 1,800 s module bound. A timeout or an error under host load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- There is one closing outcome, for `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` (`OP-01` to `OP-04`), at the closing verification-chain head. Business-verify then reads the Goal doc's BC-1 to BC-7.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. `agyiv/` holds this guide's planning evidence and its stand-ins, and `records.noindex/c30-agy-r2-w5/` holds L1's control draft.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 60 refs `finding_guard.py open` lists at the guide base;
- G-442 and G-443's rows in a committed decision register, which the 0928 head recorded missing;
- the pre-existing nit the 0705 and 0928 heads recorded: `tests/test_agy_routes.py` defines `AgyOutcomeTargetTests` after its `if __name__ == "__main__"` block;
- the release-step `CLAUDE.md` note on the agy route and the 0928 head's suggested `CLAUDE.md` updates, which no card applies;
- any byte of `tools/`, `references/`, a `SKILL.md`, `CLAUDE.md`, any test module other than `tests/test_falsifiable_card_contract.py`, any fixture, `version.txt`, `CHANGELOG.md`, the Goal doc or any committed lifecycle artifact.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-01` | The host-bound judgment admission, unchanged since the 0928 head verified it. `wave_driver.py launch-verify` and `launch-outcome` render the role's swarm plan with a host-bound `native_admission`. The member reads, drafts and posts `[done]`. After `kill` and `retain`, the launch's `--collect` (`collect_judgment` → `agy_member_return` → the protected producer) admits it, the report publishes, and `round_close.py resume` reads the cycle. IMPL-1, Agent 1, record-only | the verifier's live G-441 run at the result commit; lead L2 | The verifier owns the live run (`G-441`); the orchestrator's final close runs L2 |
| `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-02` | The staged role gate, `tools/lifecycle_gate_dispatch.py --execute`, at publication and under `round_close.py preflight --staged-gate`. Its `markdown-falsifiability-reader` runs `tests.test_falsifiable_card_contract`, whose `StagedFindingClassTests` IMPL-2 changes. Its `markdown-report-reader` keeps the canonical grammar (`BoundDispatchReportTests` → `pre_admission_blocked_report_errors`). IMPL-2, Agent 1 | lead L1 and its control; the self-test | Orchestrator integration owner, whose final close runs L1 and the whole-tree gate |
| `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-03` | `_executor_models` through `_agy_prove`, reached from close-round's `retain` and `read_writers`. Unchanged since the 0928 head verified it. IMPL-3, Agent 1, record-only | the source reading; lead L3; the control in a tree at `69816d92` | Orchestrator integration owner, whose final close runs the reading and L3; the verifier re-measures |
| `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-04` | The same proof, reached from `collect_judgment` → `agy_member_return` for the verifier and the outcome owner. IMPL-3, Agent 1, record-only | the same reading, L3 and control | the same |

One leg is not the cards' bytes: `IV-01`'s live run, which only the verifier may start (`G-441`).

## Cards

### IMPL-1: record-only re-measurement of IV-01 — the verifier's live agy run at the result commit reads a `[done]` verifier post, a published verification report and `"cycle_complete": true`, and the suite's admission-first control still reproduces the live block

**Source:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — the carried target IVs
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6626 tests in 775.0s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `40447ea88449c0782655ad0a10cf51f9aa67303e` on this host, the round-4 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_agy_delivery_e2e` 381.9 s (4 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

`IV-01` downgraded the first guide's IMPL-5. Under agy a launched verifier blocked before admission, because the protected payload ordered native admission before any read, while the `antigravity` adapter admits only after `kill`. IMPL-5's repair in rounds 3 and 4 made the judgment admission host-bound: the member reads, judges and drafts under its plan, and the host admits it after `kill` and `retain` through the launch's `--collect`. The 0928 head verified IMPL-5 and read `IV-01`'s expected effect at target in a live G-441 run: verifier `verifier` admitted at `gemini-4-neon-xhigh`, run `66a6a7dc-dad1-422b-92ae-fa9dcc85becf`, `complete`, report published `30835014`; outcome owner admitted at `gemini-4-neon-xhigh`, outcome published `bbe0560c`; and `"cycle_complete": true`. The inherited requirement is `OP-04`'s: every protected step under agy reaches `cycle_complete`, one verifier and one outcome owner per round. No product byte of that route changed since (`## Planning base and evidence`).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-01` — Read how: Manual observation — live agy acceptance (G-441): the independent verifier creates a fresh sample repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/` whose `.agents/skills` links every skill to a clean toolkit clone at the round's result commit, commits one synthetic operator-findings source, runs `agy -p "/review-cycle <source> --direct-change"` (naming the clone as the toolkit) with `--dangerously-skip-permissions --output-format stream-json`, and reads the verifier member's terminal `@coordinator` post and whether `round_close.py resume` prints `"cycle_complete": true`; record both.

Value at emission: verifier member posted `[blocked] Pre-admission deadlock … (missing admission coordinate: direct_launch_receipt)` at `b40fcc6949e5abe375462627626ff0132558f1b0`; no resume ran; target: a `[done]` verifier post, a published verification report and `"cycle_complete": true`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` records the reading as manual: the verifier reads it live. Re-read by the 0928 head at `82fa4fd9`: a `[done]` verifier post, a published verification report and `"cycle_complete": true`, its target. Lead L2 is the reading's negative control, and it stands on its own line so `close-round --final` runs it:

`tests/test_agy_delivery_e2e.py` — From the repository root run `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_agy_delivery_e2e.LegacyAgyChainTests.test_the_admission_first_payload_blocks_the_verifier'));print(r.testsRun,len(r.failures),len(r.errors))"`. Lead L2 runs the suite's reproduction of `IV-01`'s off-target value: a verifier launched under the payload before the repair posts the live `[blocked]` deadlock, and publication is refused. It prints unittest's own result. Exact reading: a test run's counts, with no substring or regular-expression match reading a value.

At the guide base L2 prints `1 0 0`, and it prints the same on the stand-in.

#### What to do

1. Change no file. This card owns no path, and the route's bytes already carry the repair the 0928 head verified.
2. Run lead L2 at the agent's base, and record `1 0 0` with the base commit. Then report the card with the status line `IMPL-1: OK — measure-only`, nothing after it; the integrator's `measure-only` row names the live reading the verifier owns. A sandbox that refuses L2 leaves it a pending check through `tools/writer_checks.py`, never a card failure; the final close runs it.
3. Start no agy, `claude` or `codex`, and read or write nothing under `~/.gemini`. The live reading belongs to the verifier alone (`G-441`).
4. **The live reading, verifier-owned (`G-441`, `G-443`).** After the round's integration, the verifier runs the smallest sample cycle, as the 0928 head did:
   - a fresh sample repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-<stamp>/`, whose `.agents/skills/` links every skill to a clean toolkit clone at the round's result commit;
   - one synthetic operator-findings source with one small code finding and its expected effect;
   - `agy -p "/review-cycle <that source> --direct-change"` with `--dangerously-skip-permissions --output-format stream-json`, the prompt naming the clone as the toolkit;
   - on an agy 429, a wait and a resume from committed state.
   It retains the stream, every collection record and the run directories.

Reuse: `grep -n "def test_the_admission_first_payload_blocks_the_verifier" tests/test_agy_delivery_e2e.py` → hit, line 1217, the control; `grep -n "PRE_ADMISSION_DEADLOCK = (" tests/test_agy_delivery_e2e.py` → hit, line 93, the live post it reproduces; `grep -n "def collect_judgment" tools/wave_driver.py` → hit, line 7400, the host-bound admission the live run exercises.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] **The live reading, at target (verifier-owned, `G-441`).** One live `/review-cycle` under agy on a fresh sample repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/`, at the round's result commit, reads all four of the following, where the 0346 head recorded `[blocked] Pre-admission deadlock …` at `b40fcc69` and no resume:
  - the verifier member's terminal post `[done]`, with its collection record admitted by the adapter at `gemini-4-neon-xhigh`;
  - its verification report published;
  - the outcome owner admitted at `gemini-4-neon-xhigh`, and its outcome report published;
  - `round_close.py resume` printing `"cycle_complete": true`.
  The verifier's report records the sample's path, the agy version its collection records carry, the stream's SHA-256, each protected role's collection admitted at its plan's model, and the resume line. The stream carries no `ANTIGRAVITY_PROTECTED_STEP`.
- [ ] **The negative control.** Lead L2 prints `1 0 0` at the round's result commit, as at the guide base: under the payload before the repair, the verifier member posts the live `[blocked]` deadlock, and publication is refused.
- [ ] **No byte.** The card's Commit cell reads `none — record-only`, and `git diff --name-only 49e8a7d6a1226ad135d0168259371cfcce860351 <result commit> -- tools/wave_driver.py tools/protected_runtime_record.py tools/agy_models.py tools/terminal_owner.py tools/round_close.py references/antigravity-runtime.md tests/test_agy_routes.py tests/test_agy_delivery_e2e.py` prints nothing.
- [ ] **No consumer, no `~/.gemini/config/skills`.** The live run touches no consumer repository and no `~/.gemini/config/skills` entry. Under `~/.gemini`, agy writes only its own records of that run.
- [ ] No new test is owed: the card changes no byte.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A live verifier member that reads, drafts and posts `[done]` is admitted after `kill`, and its report publishes: the live reading's first two bullets.
- A payload that orders admission before reading still reproduces the live block in the suite: L2 prints `1 0 0`, and a regression to that order reddens it.
- A live run that blocks before admission now publishes a canonical `pre-admission-blocked-v1` abstention through the staged gate (IMPL-2). It records the card `not checked` and is not at target, so the card stays unverified.
- The terminal owner is not requested by the live cycle (`resume` reads `no terminal is owed (an attestation runs only on operator request)`), so its agy route stays covered by the route tests, not by the live run.
- The live reading is not testable in the suite, because it starts real agy members (`G-441`). The verifier reads it once per verification, and its evidence is the stream and the collection records.

#### Test scenarios
- **Unit:** none: the card changes no byte, and no new test is owed.
- **Integration:** `LegacyAgyChainTests.test_the_admission_first_payload_blocks_the_verifier` passes at the result commit: under the admission-first payload, the verifier member's `[blocked]` post refuses publication by name, and HEAD does not move.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: a canonical `pre-admission-blocked-v1` verification report passes the staged verification gate — `StagedFindingClassTests` judges it by its own complete grammar, and every other verification report keeps both class readers

**Source:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-02`
**Severity/Priority:** ℹ️ low
**Workstream:** A — the carried target IVs
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6626 tests in 775.0s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `40447ea88449c0782655ad0a10cf51f9aa67303e` on this host, the round-4 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_falsifiable_card_contract` 5.6 s (238 tests), `tests.test_gate_reader_scope_contract` 2.8 s (23), `tests.test_lifecycle_gate_dispatch` 65.3 s (125), `tests.test_lightweight_contract` 15.6 s (130), `tests.test_probe_runner` 23.3 s (169), `tests.test_round_close_2` 235.2 s (134), `tests.test_round_evidence` 146.1 s (235), `tests.test_source_field_census` 18.6 s (24), `tests.test_version_consistency` 0.4 s (32). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

A verifier that blocks before admission writes the canonical `pre-admission-blocked-v1` report. `tools/pre_admission_report.py` owns its grammar, `pre_admission_blocked_report_errors`, which `references/runtime-execution.md` `### Pre-admission blocked disposition` and `references/report-draft-preflight.md` describe. Its preamble is the title alone. Its only Source tuple is the canonical Handoff tuple. Every card is `not checked`, and no `IV-` token, Findings section or other heading may appear. The staged verification gate selects seven gates for a staged verification report. The third, `markdown-falsifiability-reader`, runs `tests.test_falsifiable_card_contract`. There, `StagedFindingClassTests.test_staged_verification_reports_have_class_and_control_readings` and `test_staged_verification_reports_check_critical_path_exercises` both call `report_guide`, which demands exactly one standalone `**Source:**` tuple and refuses `verification report has no readable Source tuple` without one. A canonical refusal therefore fails that gate. With a `**Source:**` line added, the grammar refuses the preamble at the report-reader gate. So no fail-closed abstention can be published under any runtime: the 0346 verifier's live agy member hit exactly this (`IV-02`). The first mechanism of `IV-02`'s Recommendation is the one these two references already describe (`## Triage notes`, deviation 3).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-02` — Read how: Create a fresh disposable root with `git clone --shared /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0254/sample <root> && git -C <root> checkout --detach 62b71fa14cd7e71bbe482fc0873fd75fa74b1b29`, then from `<root>` run `python3 <toolkit>/tools/round_close.py preflight --root . --draft /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0254/sample/.plumbrule/tmp.noindex/waves/wave1-20261203-020607/launch-verify/verifier/report.md --artifact-path docs/impl-guides/operator-findings-20261203-0254-average-empty-impl-guide-20261203-0300-verify-report-20261203-0331.md --role verification --staged-gate` with `TMPDIR` set to a scratch directory, where `<toolkit>` is a toolkit checkout at the commit under test

Value at emission: exit 1 at `b40fcc6949e5abe375462627626ff0132558f1b0` with two `StagedFindingClassTests` failures (`no readable Source tuple`); target: exit 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. The cell is a manual procedure, so `close-round --final` records it as manual. Lead L1 is that procedure as one command, run from the toolkit root at the commit under test, and it stands on its own line so the final close runs it:

`tests/test_falsifiable_card_contract.py` — From the repository root run `python3 -c "import json,os,subprocess as s,sys,tempfile,shutil;S='/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0254/sample';D=S+'/.plumbrule/tmp.noindex/waves/wave1-20261203-020607/launch-verify/verifier/report.md';T=os.getcwd();W=os.path.realpath(tempfile.mkdtemp());R=W+'/r';s.run(['git','clone','-q','--shared',S,R],check=True);s.run(['git','-C',R,'checkout','-q','--detach','62b71fa14cd7e71bbe482fc0873fd75fa74b1b29'],check=True);os.mkdir(W+'/t');p=s.run([sys.executable,T+'/tools/round_close.py','preflight','--root','.','--draft',D,'--artifact-path','docs/impl-guides/operator-findings-20261203-0254-average-empty-impl-guide-20261203-0300-verify-report-20261203-0331.md','--role','verification','--staged-gate'],cwd=R,env={**os.environ,'TMPDIR':W+'/t'},capture_output=True,text=True);J=json.loads(p.stdout);shutil.rmtree(W);print({'exit':p.returncode,'mechanically_valid':J['mechanically_valid'],'errors':len(J['errors'])})"`. Lead L1 clones the sample into a temporary root it deletes, detaches it at `62b71fa1`, and runs this toolkit's `round_close.py preflight --staged-gate` over the live member's canonical draft, with `TMPDIR` inside the same temporary root. It prints the preflight's exit status, its JSON's `mechanically_valid` and the number of its errors. Exact reading: a process exit status and two fields of the preflight's own JSON, with no substring or regular-expression match reading a value. Its negative control is the same command with `D` set to `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-agy-r2-w5/launch-verify/verifier/draft-with-source.md`, the 0346 verifier's draft with a `**Source:**` preamble line (`plan/leads/L1-neg.cmd`).

Re-run at the guide base `49e8a7d6`, L1 prints `{'exit': 1, 'mechanically_valid': False, 'errors': 2}`, `IV-02`'s value at emission. Its two errors are the two `StagedFindingClassTests` failures `verification report has no readable Source tuple`. Its control prints `{'exit': 1, 'mechanically_valid': False, 'errors': 2}`. On the stand-in, L1 prints `{'exit': 0, 'mechanically_valid': True, 'errors': 0}`, its target, and its control still prints `{'exit': 1, 'mechanically_valid': False, 'errors': 2}`.

#### What to do

1. **`tests/test_falsifiable_card_contract.py`, `StagedFindingClassTests`:** make `test_staged_verification_reports_have_class_and_control_readings` and `test_staged_verification_reports_check_critical_path_exercises` judge a staged verification report that is a canonical `pre-admission-blocked-v1` refusal by that refusal's own complete grammar, never by the class readers. Recognise one by the two functions `round_close._retried_blocks` also combines: the report selects the grammar (`selects_pre_admission_blocked_form`), and `pre_admission_blocked_report_errors` returns no error for it under its defaults, which require both coordinate fields, as editable preflight does for a new report. Such a report emits no IV, verifies no card and can carry no Critical path exercise section, so the class readers have nothing to read in it. The `markdown-report-reader` gate keeps validating its grammar (`BoundDispatchReportTests`).
2. Every other staged verification report keeps both readers exactly as today. One that only carries the marker, or fails any clause of the grammar, is read and refused as now. Leave `report_guide` and its refusal text for every other report as they are, and keep the existing `restated_verification` skip.
3. **One whole-tree self-test** in `StagedFindingClassTests`, declared `@gate_scope(WHOLE_TREE_SCOPE)` as the module's other staged self-tests are. In a synthetic target holding a guide whose cards name a critical business path, stage the shared canonical fixture, `tests/fixtures/pre-admission/canonical-block.md`, through `canonical_pre_admission_report()`, and three variants of it. Run both staged verification tests over each, and compare the outcomes with `assertEqual`, never `assertIn` or `assertRegex` on text (`ProseAssertionSubjectTests`). The four cases are listed in the Definition of Done.
4. Leave `tools/pre_admission_report.py`, `tools/report_preflight.py`, `references/runtime-execution.md`, `references/report-draft-preflight.md` and the fixture as they are: the canonical form is theirs, and this card makes the class readers agree with it.

Reuse: `grep -n "def selects_pre_admission_blocked_form\|def pre_admission_blocked_report_errors" tools/pre_admission_report.py` → hits, lines 79 and 147; `grep -n "def _retried_blocks" tools/round_close.py` → hit, line 8844, the same recognition of a canonical refusal; `grep -n "def canonical_pre_admission_report" tests/test_report_content_contract_2.py` → hit, line 3532, which the module already imports from; `grep -n "restated_verification(relative, text, root=target)" tests/test_falsifiable_card_contract.py` → hits, lines 8104 and 8233, the skip beside which the exemption belongs; `grep -n "def test_staged_critical_path_verification_self_test" tests/test_falsifiable_card_contract.py` → hit, line 8247, the synthetic-target pattern.

Run L1 and its control each in its own invocation. A sandbox that refuses L1's clone or its temporary root leaves it a pending check through `tools/writer_checks.py`, never a card failure; the final close runs it. Run every reading with `/Users/botmateusz/.claude/skills-runtime/bin` first on `PATH`, so each `python3` the readings start is that interpreter.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Lead L1, `IV-02`'s reading, prints `{'exit': 0, 'mechanically_valid': True, 'errors': 0}` at the round's result commit, where the guide base prints `{'exit': 1, 'mechanically_valid': False, 'errors': 2}`.
- [ ] L1's negative control, the same command over `draft-with-source.md`, prints `{'exit': 1, 'mechanically_valid': False, 'errors': 2}` at the round's result commit, as at the guide base: the grammar still refuses a preamble Source line.
- [ ] **One canonical form.** The exemption requires `selects_pre_admission_blocked_form` and an empty `pre_admission_blocked_report_errors` result, never the marker alone. `git diff --name-only 49e8a7d6a1226ad135d0168259371cfcce860351 <result commit> -- tools references tests/fixtures` prints nothing, and `git diff --name-only 49e8a7d6a1226ad135d0168259371cfcce860351 <result commit> -- . ':(exclude)docs'` prints exactly `tests/test_falsifiable_card_contract.py`.
- [ ] **The self-test,** over the fixture and its three variants staged in one synthetic target, compares these outcomes with `assertEqual`:
  - the canonical fixture → both staged verification tests pass;
  - the fixture without its `Protected admission` marker line, an ordinary verification report with no standalone `**Source:**` → both refuse, and `report_guide` returns `['verification report has no readable Source tuple']`;
  - the fixture with an `IV-01` token in a Card verification Evidence cell → both refuse;
  - the fixture with a `**Source:**` preamble line → the critical-path test refuses, `critical_paths.verification_errors` returning `['IMPL-01: ## Critical path exercise table is missing', 'IMPL-02: ## Critical path exercise table is missing']`.
- [ ] **Both directions.** With the exemption removed, the self-test fails on its canonical case. With the exemption widened to the marker alone, it fails on its `IV-01` and `Source` preamble cases. Both were measured on the stand-in (`plan/probe-revert.py`, `plan/probe-widen.py`).
- [ ] **Ordinary reports keep both readers.** `StagedFindingClassTests` passes whole, its existing tests unchanged, and so does `tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_pre_clause_verification_s_correction_passes_its_staged_reader`, which drives the staged reader over a restated verification.
- [ ] `tests.test_falsifiable_card_contract` passes whole at the round's result commit.
- [ ] The whole-tree readers measured to open the card's file pass at the round's result commit, each run by class or test name:
  - `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`;
  - `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests` and `TargetedGateModuleSelectionTests`;
  - `tests.test_lightweight_contract`: `ProseAssertionSubjectTests`;
  - `tests.test_probe_runner`: `NodeTestInventoryTests` and `InProcessCommandLineTests.test_a_refusal_renders_its_reason_in_the_table_and_returns_one`;
  - `tests.test_round_evidence`: `ReceiptRoleCensusTests`;
  - `tests.test_source_field_census`: `SourceFieldCensusTests` and `PhysicalOpenCensusTests`;
  - `tests.test_version_consistency`: `VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
- [ ] The corpus sweep whose live subject holds the card's file passes at the round's result commit: `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at the round's result commit, as at the guide base, the `CLAUDE.md` context one-liner prints `[]` for `tests/test_falsifiable_card_contract.py`, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] `python3 -m ruff format --check tests/test_falsifiable_card_contract.py` and `python3 -m ruff check tests/test_falsifiable_card_contract.py` exit 0, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- The live agy member's canonical draft passes the whole staged verification gate: L1 prints `'exit': 0`, and all seven gates the dispatcher selects pass.
- A canonical refusal of another runtime passes too: the shared fixture names `accepted_model` and the `--preflight` call, where the live draft names `direct_launch_receipt` and the `swarm` call, and the self-test stages the fixture.
- A guide whose cards name a critical business path does not make a canonical refusal fail: a blocked verifier exercises nothing, and its cards stay `not checked`.
- A report carrying the marker with a preamble Source line still fails publication: the report-reader gate's grammar refuses it, as L1's control shows.
- A report carrying the marker with an `IV-` token is read by the class readers and refused.
- An ordinary verification report with no standalone `**Source:**` is still refused `verification report has no readable Source tuple`.
- A staged implementation report is untouched: `test_staged_implementation_reports_check_writer_sweeps` reads it as today.

#### Test scenarios
- **Unit:** the self-test's four cases give `('passed', 'passed')`, `('refused', 'refused')`, `('refused', 'refused')` and `('passed', 'refused')`. Removing the exemption turns the first into `('refused', 'refused')`, and widening it to the marker alone turns the third and fourth into `('passed', 'passed')`.
- **Integration:** L1 runs the staged verification gate over the live member's canonical draft, staged in a clone of the sample, and exits 0 at the result commit, where the guide base exits 1. With the draft carrying a preamble Source line it exits 1 at both.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: record-only re-measurement of IV-03 and IV-04 — the shared agy member proof admits a completed member whose database holds recorded-error (status 7) steps, at the writer's close-round and at the judgment collect, and still refuses an unfinished step

**Source:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-03`, `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — the carried target IVs
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6626 tests in 775.0s across 168 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `40447ea88449c0782655ad0a10cf51f9aa67303e` on this host, the round-4 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_agy_routes` 36.8 s (42 tests), `tests.test_agy_delivery_e2e` 381.9 s (4). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

`IV-03` downgraded the first guide's IMPL-4, and `IV-04` held its IMPL-5 at `partial`. agy stores a tool call it rejected, and the member then retried, as a finished step with `steps.status` 7 and the error text in `steps.error_details`. `_executor_models` in `tools/protected_runtime_record.py`, the one step-status check `_agy_prove` runs, refused any status other than 3. So live run 1's completed writer stopped at close-round's `retain`, and a judgment member in the same shape would stop at `collect_judgment`. The round-4 repair reads 7 with non-empty `error_details` as finished, and still refuses 2 and a 7 without error text. It added `AgyCloseRoundTests` and `AgyJudgmentCollectTests` cases to `tests/test_agy_routes.py`, and `RECOVERED_STEPS` to the end-to-end cells. The 0928 head verified IMPL-4 and IMPL-5, read both readings `complete`, and matched four singleton probes against the repair. The inherited requirement is `OP-04`'s: every protected role under agy is admitted at its plan's model, one verifier and one outcome owner per round, and the cycle reaches `cycle_complete`. No product byte of the proof changed since (`## Planning base and evidence`).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-03` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools.protected_runtime_record import agy_member_return as f;K='terminal_state';exec('def C(p):\n try:\n  return f(Path(p)).get(K)\n except Exception as e:\n  return type(e).__name__+chr(58)+chr(32)+str(e)');print(C('/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0559/retained-writer-run/agy/agent1-workstream-a/collection.json'))"` — from the toolkit root; an exact structural reading of the shared Antigravity member proof's own return value or exception (the retained collection of live run 1's completed writer, relocated with its retained root)

Value at emission: `ProtectedAdmissionError: Antigravity collection: conversation database holds an unfinished step` at `69816d926deca0d86b641b963b6728dc65c7536e`; the same command on run 2's writer collection `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0625/sample/.plumbrule/tmp.noindex/waves/wave1-20261203-053252/agy/agent1-workstream-a/collection.json` prints `complete`; target: `complete`

`docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-04` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools.protected_runtime_record import agy_member_return as f;K='terminal_state';exec('def C(p):\n try:\n  return f(Path(p)).get(K)\n except Exception as e:\n  return type(e).__name__+chr(58)+chr(32)+str(e)');print(C('/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0559/retained-writer-run/agy/agent1-workstream-a/collection.json'))"` — from the toolkit root; an exact structural reading of the shared Antigravity member proof's own return value or exception (the retained collection of live run 1's completed writer, relocated with its retained root)

Value at emission: `ProtectedAdmissionError: Antigravity collection: conversation database holds an unfinished step` at `69816d926deca0d86b641b963b6728dc65c7536e`; the same command on run 2's verifier collection `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0625/sample/.plumbrule/tmp.noindex/waves/wave1-20261203-053252/launch-verify/agy/verifier/collection.json` prints `complete`; target: `complete`

The four lines above are the two source cells and their values, verbatim, behind each ref and a `Read how:` label. The two commands are byte-identical, so `close-round --final` runs the command once. Lead L3 reads the Recommendations' test halves. It stands on its own line, so the final close runs it too:

`tests/test_agy_routes.py` — From the repository root run `python3 -c "import sys,unittest;sys.path.insert(0,'.');N=['tests.test_agy_routes.AgyCloseRoundTests.test_a_writer_that_recorded_tool_errors_is_integrated','tests.test_agy_routes.AgyCloseRoundTests.test_an_unfinished_writer_step_still_refuses_at_close_round','tests.test_agy_routes.AgyJudgmentCollectTests.test_a_member_that_recorded_tool_errors_is_admitted','tests.test_agy_routes.AgyJudgmentCollectTests.test_an_unfinished_step_still_refuses_publication'];r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromNames(N));print(r.testsRun,len(r.failures),len(r.errors))"`. Lead L3 runs the four status-7 route tests by name: a writer whose database holds recorded-error steps is integrated at close-round, and a judgment member in the same shape is admitted at the collect, while a status-2 step, or a status 7 without error text, still refuses both. It prints unittest's own result. Exact reading: a test run's counts, with no substring or regular-expression match reading a value.

Re-run at the guide base `49e8a7d6`, the source command prints `complete`, both targets, and L3 prints `4 0 0`; the stand-in prints the same. In `pprev`, a checkout at `69816d926deca0d86b641b963b6728dc65c7536e`, the source command prints `ProtectedAdmissionError: Antigravity collection: conversation database holds an unfinished step`, the value at emission, and L3 prints `4 0 4`, where none of the four tests exists yet. The source command on run 2's writer and verifier collections prints `complete` in both trees.

#### What to do

1. Change no file. This card owns no path, and the proof's bytes already carry the repair the 0928 head verified.
2. Run the source command and lead L3 at the agent's base, and record `complete` and `4 0 0` with the base commit. Then report the card with the status line `IMPL-3: OK — measure-only`, nothing after it. A sandbox that refuses either leaves it a pending check through `tools/writer_checks.py`, never a card failure; the final close runs them.
3. Read run 1's retained collection read-only. The proof opens its database with `mode=ro&immutable=1`, so it writes nothing there.

Reuse: `grep -n "^_AGY_STEP_ERROR = 7" tools/protected_runtime_record.py` → hit, line 2157, the recorded-error status the repair reads; `grep -n "RECOVERED_STEPS = " tests/test_agy_delivery_e2e.py` → hit, line 102, the end-to-end cells' recorded-error members; `grep -n "class AgyCloseRoundTests\|class AgyJudgmentCollectTests" tests/test_agy_routes.py` → hits, lines 463 and 1445.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `IV-03`'s and `IV-04`'s reading, one command, prints `complete` at the round's result commit, both targets.
- [ ] **The negative control off target.** The same command, run from a `git clone --shared` checkout of this repository detached at `69816d926deca0d86b641b963b6728dc65c7536e`, prints `ProtectedAdmissionError: Antigravity collection: conversation database holds an unfinished step`. The same command on run 2's writer collection and on run 2's verifier collection prints `complete` at the round's result commit.
- [ ] **The Recommendations' test halves.** Lead L3 prints `4 0 0` at the round's result commit, as at the guide base. `tests.test_agy_routes` passes whole. In the round's whole-tree gate, `tests.test_agy_delivery_e2e` passes whole with `RECOVERED_STEPS` giving every member of both layouts recorded-error steps.
- [ ] **No byte.** The card's Commit cell reads `none — record-only`, and `git diff --name-only 49e8a7d6a1226ad135d0168259371cfcce860351 <result commit> -- tools/protected_runtime_record.py tools/wave_driver.py tests/test_agy_routes.py tests/test_agy_delivery_e2e.py` prints nothing.
- [ ] Run 1's retained collection keeps its bytes: `shasum -a 256` of `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/agy-acceptance-20261203-0559/retained-writer-run/agy/agent1-workstream-a/collection.json` prints `d5956272b763e84deccd510c200b5cf67a382e164e37f6c2f12fa35f1f59b97c` at the verification, as at planning.
- [ ] No new test is owed: the card changes no byte.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A completed writer whose database holds two status-7 steps with error text is admitted at close-round: the source command prints `complete`.
- A completed judgment member in the same shape is admitted at the collect: L3's third test passes.
- A status-2 step, or a status 7 with empty `error_details`, still refuses with `conversation database holds an unfinished step`: L3's second and fourth tests pass.
- A member whose database holds only status-3 steps keeps `complete`: the run-2 collections print `complete` at both commits.
- An edit to the retained database after `retain` is refused, because the collection binds each retained file's digest.

#### Test scenarios
- **Unit:** none: the card changes no byte, and no new test is owed.
- **Integration:** at the result commit, `agy_member_return` on run 1's retained writer collection returns `complete`, and the four status-7 route tests pass. At `69816d92` the same call raises `ProtectedAdmissionError`, and the four tests do not exist.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Goal package

The Goal package is reused, not written. The Goal doc, `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-goal.md` (18,184 B, SHA-256 `f4a67985b752194318a1a241fb20eb8269c1afb766109fb23f7311f4398031c4`), and the parent plan (29,555 B, SHA-256 `0e30e4d3124088c22a139fc90f2f47fb474c4c1641b4afeb6377e39bd35959d9`) carry the same five values as the first guide, its four implementation reports and its four verification reports: Goal doc, First guide, Parent cycle, Severity floor `low` and Start profile `default`, with Round bound 20 and 4 rounds spent. The Goal doc's embedded condition is 3,962 characters, SHA-256 `a4ed1b396b971412e0c7fedffb8738bd80a6d880d427e957da84fa207a3fc772`, the same bytes as the parent plan's `~~~text` block. The parent `run` keeps driving that condition through the direct phase driver. It is not re-emitted here, and its `--runtime-profile` suffix stays empty, because the Start profile is `default`.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 5 of this cycle; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. IMPL-1 and IMPL-3 are record-only and own no path, so the agent's files are IMPL-2's; no relation forces the three cards into one agent (`## Triage notes`, choices 1 and 2). No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the carried target IVs** — IMPL-1, IMPL-2, IMPL-3 — files: `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 3 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are the cards' own readings plus the tests that reach or read IMPL-2's file. Run a test by its full name, each module in its own process. Concretely, for Agent 1:
- IMPL-2: lead L1, then its control, each in its own invocation; the self-test by name; `python3 -m unittest tests.test_falsifiable_card_contract`, whole; then the readers and the corpus sweep its Definition of Done names, by class or test name;
- IMPL-2: the two `git diff --name-only` commands of its Definition of Done, `python3 -m ruff format --check tests/test_falsifiable_card_contract.py`, `python3 -m ruff check tests/test_falsifiable_card_contract.py`, `python3 -m mypy`, `python3 tools/context_budget_rerecord.py check --root .` and `python3 tools/skill_payload_budget.py`;
- IMPL-3: the source command and lead L3;
- IMPL-1: lead L2.

Not in a worker: the whole suite; `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_round_close_2`, `tests.test_round_evidence`, `tests.test_probe_runner` and `tests.test_agy_delivery_e2e`, each whole; two modules in one process; `python3 tools/context_budget_rerecord.py apply` in any form; `./install.sh`, any consumer repository, a real `agy`, `claude` or `codex`, any read or write under `~/.gemini`, and any push or remote call. The whole-tree gate runs the modules.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run one, it is a pending check, and the final close runs it. L1 builds its clone and its `TMPDIR` under a temporary directory it deletes.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- Wave 1. The delegated run `c30-agy-iv-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3`, `--verification docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md` and `--execution-budget` naming `{"record":"docs/cycle-state/review-cycle-direct-change-20261202-2202-ledger-20261202-2234.md","feedback":"docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md","kind":"planned","cycle":0,"dispatch":"c30-agy-iv-w1"}`. It is closed by `close-round 1 c30-agy-iv-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- No context re-record. No recorded value moves (`## Triage notes`, choice 2). So the final close's `context` step prints `context budget: apply OK; 0 files changed`, its `commit` step has nothing of its own to land, and one final close suffices. If it prints anything else, that is a deviation, re-recorded by `CLAUDE.md`'s two-pass route before the whole-tree gate.
- Whole-tree gate. The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, with the layout-differential lane included. It runs under the host gate lock on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone: IMPL-1's lead L2 and its manual row, IMPL-2's lead L1 and its manual row, and IMPL-3's source command and lead L3.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with the run directory `records.noindex/c30-agy-iv-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. Besides the cards' readings, it runs, read-only and in its own scratch clones:
  - L1's control, and IMPL-2's self-test with the exemption removed and with it widened to the marker alone;
  - IMPL-3's source command from a checkout at `69816d926deca0d86b641b963b6728dc65c7536e`, and on run 2's two collections;
  - IMPL-1's live G-441 run at the round's result commit, the smallest sample cycle, under `G-443`'s defaults.
  It may re-run the planner's `plan/` readings and stand-ins. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` re-runs `OP-01` to `OP-04`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-7.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0928.md`
- Scope: `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-01`, `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0346.md#IV-02`, `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-03`, `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-verify-report-20261203-0705.md#IV-04`
- State: `planned`
- Evidence: `uncommitted`; planned at `49e8a7d6a1226ad135d0168259371cfcce860351`, where every planning reading ran. Its staged gate, plan admission and resume ran in a shared clone of it with this guide staged, and `resume` admitted it from a scratch commit in a second clone (`## Planning base and evidence`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261203-0937.md`
