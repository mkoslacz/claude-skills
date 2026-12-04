# Implementation guide — 16.12.70: the recurring defect classes fixed as classes — every class census proven on its own past, the handover's route on every refusal that renders it, one reach owner for every test-running step, one gap deriver, one attempt owner, layout-new delivery-flow cells, the ledger-admitted corpus row, a reading on every Definition-of-Done bullet, fixture Git maintenance off, the second-sighting trigger and the returned artifact path (v166 CR-01..CR-11)

**Toolkit version:** 16.12.69
**Source:** `docs/audits/pragmatic-review-report-v166.md`
**Generated:** 2026-12-04 23:10 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261204-2310.md`
**Acceptance sweep:** none

## Subject history and triage

This guide is step 6 of `/toolkit-repair` for one package with one root, admitted by `docs/audits/operator-decisions-20261204-2305-v166-admission.md#G-450`: `docs/audits/pragmatic-review-report-v166.md`, `CR-01` (❌ crit.), `CR-02` to `CR-09` (⚠️ med.), and `CR-10` and `CR-11` (💡 low). The severity filter is `low`, so all eleven rows become cards. Pragmatic reviews use the native vocabulary `❌ crit.`, `⚠️ med.` and `💡 low`, which `references/severity-mapping.md`'s first row maps. The package stamp `2310` is the coordinator's; it writes the parent plan `docs/impl-guides/review-cycle-delivery-20261204-2310.md` under it.

Every class row is fixed as a class (`G-449-D5-A`, `G-435-Q3` D3-A, `G-391`): one owner module, plus the census that refuses the next instance, proven on its own class's past through `CR-01`'s class-history check. Long rows are split where their files and Definitions of Done separate (`G-449-D13-C`), so the 22 cards map to the rows as follows:

| Row | Cards |
|---|---|
| `CR-01` the class-history check | IMPL-3 (the helper), IMPL-4 (the parity census reads R2), IMPL-5 (the seed rule in `references/finding-class.md` and `toolkit-repair` step 3) |
| `CR-02` the handover's route | IMPL-1 (the fix and its census), IMPL-17 (its cell) |
| `CR-03` one reach owner | IMPL-7 (the owner and the targeted gate), IMPL-14 (the writer, `G-449-D18`), IMPL-15 (the wave close, `D10-B` and `D22`), IMPL-21 (its cell) |
| `CR-04` one gap deriver | IMPL-13 (the fix and its census), IMPL-19 (its cell, shared with `CR-07`) |
| `CR-05` one attempt owner | IMPL-8 (the owner's record forms, `inner_redispatch`, `report_kit`), IMPL-16 (the wave driver and the inverted census), IMPL-22 (its cell) |
| `CR-06` layout-new delivery-flow cells | IMPL-10 |
| `CR-07` the ledger-admitted corpus row | IMPL-9 (the fix and its census), IMPL-19 (its cell, shared with `CR-04`) |
| `CR-08` a reading on every DoD bullet | IMPL-11 (the reader and the template), IMPL-20 (the readings at each close), IMPL-18 (its cell) |
| `CR-09` fixture Git maintenance off | IMPL-2 |
| `CR-10` the second-sighting trigger | IMPL-6 |
| `CR-11` the returned artifact path | IMPL-12 |

A finding closes only when every card citing it verifies. The rows that say "**Cell**" (`CR-02`, `CR-03`, `CR-04`, `CR-05`, `CR-07`, `CR-08`) each get a two-layout `CHAIN_MATRIX` cell to `cycle_complete` and `terminal`, with the refused variant as negative control and no `NO_CHAIN_SHAPE` exemption (`G-435-Q1`, `G-444-D6`); `CR-01`, `CR-06`, `CR-09`, `CR-10` and `CR-11` say "No `CHAIN_MATRIX` cell" and get none.

**Open set.** `python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 71 / 1989` (`plan/runs/open-base.txt`). The eleven source refs are among them, each `unplanned`, `no guide`. Every prior fix v166 cites in a `Prior fix:` clause is closed (`plan/runs/closed-base.txt`): v165 `CR-02`, `CR-03`, `CR-05`, `CR-06` and v164 `CR-05`, `CR-07` by `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-verify-report-20261204-1925.md`; v158, v157, v156, v154, v148, v143 and v115 `CR-01` by their `landed` registers. No other open row names these subjects' sites (`writer_test_scope`, `close_round_plan`, `targeted_gate`, `gap_collection`, `attempt_identity`, `_corpus_sweep_run`, `maintenance.auto`, `_PUBLICATION`, `next_step`, `global-gate-resumption`, `Definition of Done`, `NOT_IN_LANE`; `plan/runs/open-recurrence-scan.txt`), so no card carries an extra recurrence `**Source:**`.

**Lineage, walked before any card was written** (one line per prior cycle that named the subject):

| Subject | Prior cycle | What it changed | What came after it about the subject | Card and recorded outcome |
|---|---|---|---|---|
| class censuses proven on siblings only (`CR-01`) | `docs/audits/pragmatic-review-report-v154.md#CR-01` | built the admission-parity census | this root (R2 inside an already-classified point) | not attempted: `landed` (`docs/audits/operator-decisions-20261130-2243-v154-landed.md`) |
| class censuses proven on siblings only | `docs/audits/pragmatic-review-report-v165.md#CR-02` | routed every target-subset refusal | this root (the census still counts a `Next: none` tail as swept) | the v165 guide's IMPL-2 `verified` by `…-20261204-1110-verify-report-20261204-1925.md`: converged |
| the handover's route (`CR-02`) | `docs/audits/pragmatic-review-report-v165.md#CR-02` | the target-subset route composer | this root (the handover-rendering sites) | the v165 guide's IMPL-2 `verified`, same report: converged |
| test selection by reach (`CR-03`) | `docs/audits/pragmatic-review-report-v148.md#CR-01` | built the import reach for the targeted gate | v164 `CR-05` | not attempted: `landed` (`docs/audits/operator-decisions-20261129-2130-v148-landed.md`) |
| test selection by reach | `docs/audits/pragmatic-review-report-v164.md#CR-05` | the `- Pinned text:` Scope line, the per-layout `Test scope` | this root (R1) | the v165 guide's IMPL-8 `verified`, same report: converged |
| gap derivers (`CR-04`) | `docs/audits/pragmatic-review-report-v157.md#CR-01` | one gap rule, two derivers | v165 `CR-03` | not attempted: `landed` (`docs/audits/operator-decisions-20261201-0748-v157-landed.md`) |
| gap derivers | `docs/audits/pragmatic-review-report-v165.md#CR-03` | `_collection_bases` for both derivers | this root (`cc60cce5` changed both again) | the v165 guide's IMPL-4 `verified`, same report: converged |
| attempt identity (`CR-05`) | `docs/audits/pragmatic-review-report-v164.md#CR-07` | `_unspent_reservation` and `_combined_round_cards` routed through owner calls (`df68ed90`) | v165 `CR-06` | the v165 guide's record-only IMPL-16 `verified`, same report: converged |
| attempt identity | `docs/audits/pragmatic-review-report-v165.md#CR-06` | report-kit's card list from the bound basis | this root (defect 6) | the v165 guide's IMPL-7 `verified`, same report: converged |
| layout-new coverage (`CR-06`) | `docs/audits/pragmatic-review-report-v158.md#CR-01` | folded identity in seven readers | this root | not attempted: `landed` (`docs/audits/operator-decisions-20261201-2025-v158-landed.md`) |
| delegated records (`CR-07`) | `docs/audits/pragmatic-review-report-v115.md#CR-01` | the recorded interpreter | v165 `CR-05` | not attempted: `landed` (`docs/audits/operator-decisions-20261127-0739-v115-landed-and-release-order.md`) |
| delegated records | `docs/audits/pragmatic-review-report-v165.md#CR-05` | the environment prefix | this root | the v165 guide's IMPL-6 `verified`, same report: converged |
| DoD readings (`CR-08`) | none found (`git grep -l -F 'judgment mark' -- 'docs/audits/pragmatic-review-report-v*.md' impl-guide/SKILL.md`, exit 1) | — | this root | not attempted: first carded here |
| fixture Git maintenance (`CR-09`) | `docs/audits/pragmatic-review-report-v143.md#CR-01` | one fixture-local guard | this root | not attempted: `landed` (`docs/audits/operator-decisions-20261129-1111-v143-landed.md`) |
| the second sighting (`CR-10`) | none found (`git grep -l -F 'second sighting' -- 'docs/audits/pragmatic-review-report-v*.md' toolkit-repair/SKILL.md references/continuous-mode.md`, exit 1) | — | this root | not attempted: first carded here |
| the returned artifact path (`CR-11`) | `docs/audits/pragmatic-review-report-v156.md#CR-01` | path, bytes and SHA-256, never the text | this root | not attempted: `landed` (`docs/audits/operator-decisions-20261130-2310-v156-landed.md`) |

**Convergence gate.** No subject has an attempted cycle that ended unconverged: each carded prior cycle closed what it named (`verified`), and the rest closed `landed` or carded nothing. Every attempted count is 0, so the gate does not fire. **Paperwork gate.** Every listed cycle changed a tool, a test or a skill, so none is a paperwork cycle, and the gate does not fire.

This guide proposes nothing `rejected`, `discharged` or `landed`, and it writes no decision row. **No card needs a decision** (`## Open at planning` names the two contingencies that would raise one).

## Planning base and evidence

- **Base.** `9c90028983151bfe82bc9425d0b3796473add058` on `claude/delivery-overhead-cuts-20261013`, where `version.txt` reads `16.12.69`: the 16.12.69 release, the v165 cycle's `cycle_complete` (`c0dade4d`), `G-449` (`3dc116ad`), v166 (`a06bfe1d`) and `G-450` (`9c900289`). No tool, test, reference or skill differs from the reviewed commit `3dc116ad33aeed15dbe70a5777aeecd221fd4f95` or from the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86`.
- **Trees.** Each is under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/tr3plan/`; `plan/` below is that folder's `plan/`:
  - `pbase`, a `git clone --shared` detached at the base: every base reading, the open and closed sets, the context packet, the reach sets;
  - `ccopy`, a sparse `docs/` shared clone of the replay's consumer copy `…/c30-next-20261116/replay-16169/consumer`, detached at the consumer's HEAD `9d9ff299b07d69f2b20a2007b5d6ea13509b7e35`: read only, by `resume`;
  - `pclone`, at the base: the staged gate and plan admission over this guide and its Goal doc, staged. It is left in place.
- **Interpreter and environment.** `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`), `TMUX` and `TMUX_PANE` unset, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR` under `tr3plan/tmp`, `PLUMBRULE_HOST_GATE_LOCK` at `tr3plan/lock`.
- **Planning route.** `python3 tools/launch_preconditions.py rung --task-class planning --variant default --runtime claude-code --selectors model,effort` exits 1, `CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache`, and `--variant high` the same (`plan/runs/planning-rung.out`); refreshing the cache starts a headless `claude`, which this planner's brief does not admit. The brief names the pair, `claude-opus-5-5` at `max`, and that is the model this planner ran on.
- **Source cells.** `plan/cells.py` extracts each row's `Read how` command and its `Read how` and `Value at emission` cells from the committed report with `markdown-it-py`, and `plan/render.py` copies them into this guide byte for byte; `tools/report_preflight.py`'s `finding_classes` reads each class clause's sweep, and every one equals its row's `Read how` command. Command SHA-256 (with its trailing newline), `plan/cells/CR-NN.cmd`:
  - `CR-01` `e9b5a71eb6e7e64c9b7b922a3522347683b87acec139a05818b6969645acdd69`, `CR-02` `87dcdb9b62327d86fa28fad76221bb77339b67882125c202a151f91fa31f7678`, `CR-03` `ec611b2d69abaf9ecbba8ec39d8fc79b00bd6af29034130d2fcb73673d136a5d`, `CR-04` `446509dbdd018a6986838ba8ae8ab58824f344f8bc8d8ef157dbd95b94e75190`;
  - `CR-05` `591c89c72bf28d546c005bf1efdc627f3b18c0bef118cdb9e6c2877aa9c92268`, `CR-06` `5f900e800ad399f26ab782b3f4e4b620296a5c740ea003bd8d5dd065253be63c`, `CR-07` `d6d5352455c31c1c11e2853ace66d53f75034732d224b7ad61be914cec1ae748`, `CR-08` `729959913035a54bd2fa740e504fa2d33d4a83ff40b285ff4d6404b15d1b24b3`;
  - `CR-09` `0d3f8e272ab6ac524631e8045f02333d988ffc44a6e6a52dd2fa071a6b11d57b`, `CR-10` `7ca7fad9ce06bdb04b0d57c0a826d6da48fc4b78e0d8074fb9bc3f55125becea`, `CR-11` `b9b72addf9308cb535e79501cce1e4069337a4ef194e15f32f26d34fad1087a7`.

### What the base reads

1. **The eleven source readings** each exit 0 at the base and print their value at emission (`plan/runs/base-CR-NN.out`): `CR-01` the three census paths; `CR-02` `tools/round_close.py:2958`, `:8567` and `:8640`; `CR-03` `tools/wave_driver.py:994`, `tools/wave_driver.py:6833` and `tools/lifecycle_gate_dispatch.py:1838`; `CR-04` `tools/wave_driver.py:5477` and `:9790`; `CR-05` its eight lines; `CR-06` its three lines; `CR-07` `tools/workflow_codex.py:1297`; `CR-08` `impl-guide/SKILL.md:489` to `:492`; `CR-09` its 54 modules; `CR-10` `0`; `CR-11` `tools/wave_driver.py:199` and `:207`.
2. **Each class's sweep on its historical pre-fix bytes**, the seeds this guide's censuses carry (`plan/runs/seed-*.out`), each over a scratch copy of the base's `tools`, `references`, `tests` and `version.txt` with the named files taken from the fix's parent:
   - `CR-02`'s sweep with every lifecycle file at `b84353b510c14b5a6bc69a7ef6fa18a6e2f2a265` (`082e3cb6^`) prints `tools/round_close.py:2877`, `:8299` and `:8372`, and at `8ddb7818c3601f1a1c1b0af4481942dd7591798c` (`cc60cce5^`) `:2958`, `:8557` and `:8630`;
   - `CR-03`'s at `28a3f298516986cce3fdd454847f4a46dfc0dc46` (`85604780^`, R1's parent) prints `tools/wave_driver.py:994`, `tools/wave_driver.py:6736` and `tools/lifecycle_gate_dispatch.py:1838`;
   - `CR-04`'s at `8ddb7818c3601f1a1c1b0af4481942dd7591798c` prints `tools/wave_driver.py:5438` and `:9750`;
   - `CR-05`'s at `e7db19a52a66522e6f2baef7fec4e94311e8c781` (`60edd621^`) prints `tools/report_kit.py:337` beside the base's seven other instances, which this round moves;
   - `CR-07`'s at `045a2e92fb275c886820de7f3fe18387391d8360` (`1b084d45^`) prints `tools/workflow_codex.py:1273`.
   - **R2 on its own bytes.** In a scratch tree of the base with `tools/round_evidence.py`, `tools/wave_driver.py` and `tools/round_close.py` from `8ddb7818c3601f1a1c1b0af4481942dd7591798c`, `python3 tools/round_evidence.py plan-admission --root . --guide docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110.md --wave N` exits 1 for every wave 1 to 4 ("the guide's own plan does not admit every path its cards require"); at the base it exits 0 for all four. So R2 is observable behaviourally, and IMPL-4's census can read it.
3. **Defect 1 on the consumer copy, read only.** In `ccopy`, `python3 <base>/tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261201-2009-booking-money-path-impl-guide-20261201-2009.md --verification docs/impl-guides/operator-findings-20261201-2009-booking-money-path-impl-guide-20261201-2009-verify-report-20261201-2305.md --ledger docs/cycle-state/review-cycle-delivery-20261201-1953-ledger-20261201-1953.md` exits 1; its handover reads `stop_reason: global gate` and its last line ends `Next: none at 16.12.69 — report it (toolkit-repair)`. The same command with `--global-gate-resumption 'docs/audits/operator-decisions-20261203-1601-booking-money-path-resume.md#RESUME-01'` exits 0: phase `verify dirty`, `stop_reason` null, `next_attempt` 2, spent 1 of 8 (`plan/runs/bc2-plain.err`, `plan/runs/bc2-act.out`).
4. **The leads**, each run at the base (`plan/cells/LEAD-*.cmd`, outputs in `plan/runs/`): L2 prints `''`; L3 `absent`; L5 `0 0`; L7 `absent`; L10 `1 FAILED (failures=1)`; L11 `absent`; L16 `['c30-v165-w1', 'c30-v165-w2', 'c30-v165-w3']`; L20 `[('IMPL-1', 'echo block')]`; the matrix leads M17, M18, M19, M21 and M22 print `[]` for each of their refs, `True` and `10`, and the matrix lead's positive control over `docs/audits/pragmatic-review-report-v165.md#CR-01` prints `['legacy', 'new']`. `CHAIN_MATRIX` holds 24 cells in 12 shapes; `NO_CHAIN_SHAPE` holds its ten keys.
5. **Pinning tests of changed texts** (v164 `CR-05`'s rule), `git grep -l -F -e <text> 9c90028983151bfe82bc9425d0b3796473add058 -- tests`: `no executable next attempt` in `tests/test_round_close.py`; `delivery round bound reached` in `tests/test_review_cycle_phase_contract.py` and `tests/test_round_close.py`; `fix the failed global gates` in `tests/test_global_gate_resumption.py`; `must have a successful test row at workstream final commit` in `tests/test_workflow_codex_reports.py`; `integrator table is absent` in `tests/test_workflow_codex.py`; `Existing tests pass` and `Local gate block passes` in `tests/test_falsifiable_card_contract.py`. Each card that changes one names it on its `- Pinned text:` line and lists the pinning tests in `- Files:`.
6. **Fixtures the changes reach.** The delegated integrator's corpus row is written into a `.integration.md` table by `tests/test_delivery_flow_e2e.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_workflow_codex.py` and `tests/test_workflow_codex_reports.py` (IMPL-9 owns them). The staged gate reads a fixture guide's Definition of Done in `tests/test_consumer_chain_e2e.py` (its target-IV replan guide through `dispatcher_commit`), `tests/test_source_reports_admission_e2e.py`, `tests/test_replan_admission_e2e.py` and `tests/test_foreign_repo_gate.py` (IMPL-11 owns them); the base fixture guide of `DeliveryFlowFixture` carries no Definition-of-Done section. The publication constants are read, never re-spelled, by `tests/test_agy_routes.py`, `tests/test_agy_delivery_e2e.py` and `tests/test_wave_driver_2.py`, and `tests/test_report_preflight.py` pins their substrings `TMPDIR set to verifier_scratch` and `TMPDIR set to outcome_scratch`.
7. **Reach sets** (`plan/runs/reach-sets.txt`), the base's own `targeted_gate_modules` over each card's changed Python paths: `tools/wave_driver.py` reaches 122 test modules, `tools/round_evidence.py` 120, `references/review-cycle-phase-contract.py` with `tools/round_close.py` 124, `tools/gate_depth.py` with `tools/lifecycle_gate_dispatch.py` 106, `tools/attempt_identity.py` with `tools/inner_redispatch.py` and `tools/report_kit.py` 109, `tools/report_preflight.py` 108, `tests/artifact_layout.py` 119, `tools/writer_checks.py` with `tools/workflow_codex.py` 27, and `tests/__init__.py` every module. Each of the first eight sets holds the same 57 end-to-end, chain and delivery-flow modules. This is why the execution plan has the integration owner run each wave's reach set before the next wave launches (R1 and R2 surfaced waves late in v165).
8. **Context figures.** The `CLAUDE.md` one-liner prints `(46936, 'delivery')` for `impl-guide/SKILL.md`, `(246404, 'delivery')` for `toolkit-repair/SKILL.md` and `references/finding-class.md`, `(172369, 'delivery')` for `references/continuous-mode.md`, `(26016, 'delivery')` for `start-impl/SKILL.md`, and `[]` for `references/execution-cost-controls.md` and `tools/wave_driver.py` (`plan/runs/base-context-oneliner.out`). `wc -c` reads `impl-guide/SKILL.md` 47,997 B, `toolkit-repair/SKILL.md` 11,289 B, `references/finding-class.md` 3,799 B and `references/continuous-mode.md` 32,871 B; `python3 tools/skill_payload_budget.py` reports `impl-guide` 3 B under its 48,000 B target, with re-deriving the target unavailable (53,000 B over the 50,000 B cap). `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
9. **The context packet.** `python3 tools/context_packet.py build --root . --commit 9c90028983151bfe82bc9425d0b3796473add058` with the eleven requests in caller order exits 2, decision `blocked` ("committed artifact is unavailable: source.md", a quoted example ref inside an older report), and `verify` with the same requests exits 2 (`plan/runs/packet.json`). Its `full_read_paths` are v166, v154, v165, v117, v164 and v64. This planner read v166 in full and the rows of v165, v164 and v154 its `Prior fix:` clauses quote, beside the registers, the code, the tests and the v165 first guide.
10. **Whole-tree baseline.** The 16.12.69 release gate at `5f645d601aa8de28d04ee13a99b023f663e40ca0`: `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, on this host; its 181 records in `~/.local/state/plumbrule/gate-timings.jsonl` are at `jobs` 18 and depth `full`, every `returncode` 0 (`plan/runs/baseline-modules.txt`). The latest close `aa61bfbfb9597c1c430ec67da120beb682006f86`, whose code tree is the base's, read `Ran 6826 tests in 767.8s across 181 modules (0 failed)` on its rerun. `python3 tools/round_evidence.py gate-reuse --root . --measured <either> --head HEAD` exits 1 for both: thirteen changed gate inputs from the release gate (`tests/test_delivery_flow_e2e.py` among them) and seven lifecycle documents from the close (`plan/runs/gate-reuse-base.out`, `plan/runs/gate-reuse-aa61.out`). No whole-tree run is reused, and the round's own integrated run is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261204-2305-v166-admission.md`: `G-450` admits v166 `CR-01`..`CR-11` as one `delivery` package with one root, floor `low`, round bound 20, release 16.12.70; the two defects v166 did not file (Node 26, `impl-guide/SKILL.md`'s headroom) stay outside.
- `docs/audits/operator-decisions-20261204-2152-speed-reliability-and-release-order.md`: `G-449-D5` (D5-A, every class plus the class-history check; `toolkit-repair` steps 1 and 3 and `references/finding-class.md` extended), `D6` (D6-B, scheduled for 16.12.73: until then nothing leaves a delivery skill's prose), `D10` (D10-B), `D13` (D13-C), `D18` (D18-A), `D22` (D22-A), `D23` (D23-B), `D26` (D26-A) and `D27` (D27-B).
- `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`: `G-444-D1`..`D9` and `P17` (the route, its steps, the refusal-fix cell, admission parity).
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md`: `G-435-Q1` (D1-A), `G-435-Q2` (D2-A, consumer repositories read only), `G-435-Q3` (D3-A) and `G-429-Q1`.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` (release authority), and `docs/audits/operator-decisions-20261201-1920-ldr-cycle-and-consumer-queue.md`: `G-426` (blocker mode) and `G-422-Q2`.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md#G-428-Q13`: nothing moves off a delivery skill's mandatory path.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: `economy` and `standard` implementation goes to Codex Luna, and `high` stays with Claude.
- `docs/plumbrule/repo-conventions.md` does not exist. No card creates a `tools/*.py` module; every new module is under `tests/`, so no `review-cycle/SKILL.md` step-table row is claimed (`G-422-Q2`, `G-429-Q1`).
- The planner was launched by a stage brief and does not read the vault; the cycle coordinator owns memory. The auto-memory entries `hotfix-blocker-mode` (`G-426`) and `consumer-repos-read-only` (`G-435`) are applied below.

**Tiers** (`X-10`, and the brief's rule that `high` goes only where a card changes the phase contract or an admission oracle):
- **`high`:** IMPL-1 gives the phase contract's `BlockedHandover` its route and makes three refusals of committed state use it. IMPL-15 changes what `close-round`, an admission point the parity census classes `parity`, refuses before the next wave.
- **`standard`:** every other card by its nature. Each is work against a stated Definition of Done and an existing model; none repeats a `failed` or `partial` card. The seed schema every census card shares is fixed in `## New Patterns This Guide Introduces`, so IMPL-3 creates the helper against a contract and not an open design.
- **Agent 10** carries IMPL-14, IMPL-15 and IMPL-16, the three wave-2 changes of `tools/wave_driver.py`, and resolves to `high`. IMPL-14 and IMPL-16 are `standard` work by their nature; their cards record the agent's resolved `high`, and they pay the uplift (`## Execution plan` states the boundary a tier-only split would cost).

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **The seed schema is this guide's, and each census carries its own rows.** v166 `CR-01` names one table of `(census, fix commit, paths)`. Here each census module declares its rows as a literal `CLASS_HISTORY_SEEDS` beside its own `class_history_sites(root)`, and `tests/class_history.py` discovers them by AST, owns the overlay and runs them all in the whole-tree gate. A census and its history change in one card, and the parallel class cards of wave 1 never contend for one file. A row names the commit whose bytes carry the instance: the fix's parent for a historical seed, and the guide's base `9c90028983151bfe82bc9425d0b3796473add058` for a fix of this round, whose parent holds every instance v166 measured (deviation 1).
2. **The parity census reads R2's class through its own entry-point derivation.** v166 `CR-01` seeds the parity census at `cc60cce5^`, and its reading computes `len(t.derived_entry_points()^set(t.ADMISSION_POINTS))`, so the census can report R2 only through `derived_entry_points()`. IMPL-4 derives, beside each subcommand, a point for every plan-admitting subcommand whose own required paths its ownership reader does not own on a probe guide. R2's bytes derive that point and fail the census; this commit's derive none (deviation 2).
3. **The DoD form this guide uses is the reader's.** `G-449-D26` asks for a reading or a `judgment` mark on every bullet. A bullet carries a reading when it holds `reading: ` followed by a backticked command, and a judgment when it holds `judgment:`. Every Definition-of-Done bullet of this guide is written that way, so IMPL-11's reader reads this guide clean, which its prospective-reader record states.
4. **The reach owner's layout-new half.** `G-449-D22` runs both layouts of a wave's reach set; v166 `CR-03` excludes `tests/test_artifact_layout.py` from the layout-new half by a declared reason. `G-421-Q3` keeps the layout lane at eleven modules, and widening it is an open operator question v166 names as additive. So the layout-new half is the reach set less the modules `tests/artifact_layout.py`'s `NOT_IN_LANE` places outside the lane, and less `tests.test_artifact_layout`, whose subject is the selector itself: the lane's own modules and the modules that read no lifecycle path (deviation 3).
5. **The reach step applies where the target carries this toolkit's test-depth owner.** A non-final close runs the reach set, ruff and mypy where the target tree carries `tools/gate_depth.py`, which is this repository and a fixture built to mirror it. A consumer's close keeps today's steps plus the wave's readings, and its own commands stay inert without the per-invocation opt-in (deviation 4). The `cross-module` mark is a word in a wave heading, documented in `references/execution-cost-controls.md`, because `impl-guide/SKILL.md` cannot grow until `D6-B`.
6. **Censuses land with the last instance they read.** A census test that went in before its last instance moved would be red at that wave's integration. So `CR-03`'s census lands with IMPL-15, `CR-04`'s with IMPL-13 and `CR-05`'s inverted census with IMPL-16, each after the cards that move its instances.
7. **Two cells extend existing ones.** `CR-02`'s cell is the existing `global-gate-floor` pair, which already blocks at `GLOBAL_GATE` and commits an act, gaining the plain `resume` steps. `CR-04`'s and `CR-07`'s are the existing `with-run` pair, which already closes a delegated sibling into a multi-base collection, gaining the writer-recovery act and the ledger-recorded corpus row. `CR-03`, `CR-05` and `CR-08` get new pairs (deviation 5).
8. **A context re-record is planned at the final close.** IMPL-5 and IMPL-6 grow `toolkit-repair/SKILL.md`, `references/finding-class.md` and `references/continuous-mode.md`, which are on the delivery family's mandatory path; `impl-guide/SKILL.md` stays 47,997 B. The final close re-records by the two-pass route `start-impl/SKILL.md` `### Step 4` states, before its whole-tree gate.

**Deviations from the source, with reasons.**
1. **Seed rows beside each census** (choice 1); the source names one table in `tests/class_history.py`. The helper still owns the schema, the overlay and the one reading, and `toolkit-repair` step 3 and `references/finding-class.md` name it.
2. **The parity census's probe** (choice 2); the source names the seed but no mechanism for the parity census to report it.
3. **The layout-new half** (choice 4); the source expects only `tests/test_artifact_layout.py` excluded, and here every module `NOT_IN_LANE` places outside the lane stays out too, by `G-421-Q3`.
4. **The reach step's applicability and the `cross-module` mark** (choice 5); D10-B names neither the consumer case nor the mark's syntax.
5. **Extended cells** (choice 7); the source names a new shape `global-gate-plain-resume` for `CR-02` and "the with-run chain cell" for `CR-04`, and none for `CR-07`'s shape.
6. **Added cards.** IMPL-17, IMPL-18, IMPL-19, IMPL-21 and IMPL-22 add cells no `Area` cell names; they follow `G-435-Q1`, `G-444-D6` and `toolkit-repair` step 6.

## Open at planning

- **No card needs a decision.** Every binding answer is in the registers.
- **Contingency 1.** IMPL-11 rewords the template's four bullets in `impl-guide/SKILL.md` byte-neutrally: the file is 3 B under its 48,000 B target, the re-derived target is over the 50,000 B cap, and `G-428-Q13` and `G-449-D6-B` move nothing out before 16.12.73. If the writer finds no wording at 47,997 B, IMPL-11 stops `blocked`, naming the bytes it is short, and the question returns to the operator. Recommended answer, should it be needed: the four bullets as `reading:` and `judgment:` placeholders at their own bytes, reviewed in the verifier's `## Holistic audit`.
- **Contingency 2.** If a layout-new sibling of IMPL-10 reveals a product defect beyond `_mid_round_observation`'s path comparison, IMPL-10 stops `blocked`, naming the test and the defect, and it enters through `toolkit-repair`'s intake; v166 did not measure the 24 tests' layout-new run.
- **The round bound** is 20 (`G-450`), the parent plan's `**Budget decision:**`.
- **The consumer.** No card and no test reads, copies or changes a consumer repository (`G-435-Q2`). BC-2 reads defect 1's `resume` on a fresh shared clone of the replay's consumer copy, read only.
- **Byte-unchanged files.** `references/runtime-execution.md` (admitted only through `--commit-index`), `start-impl/SKILL.md` (47,614 B), `impl-verify/SKILL.md`, `review-cycle/SKILL.md`, `references/finding_guard.py` and `references/review-lifecycle.md` stay byte-unchanged; `impl-guide/SKILL.md` stays 47,997 B. A writer that finds a reason to change one reports a deviation and changes nothing.
- **No subcommand is added** to a tool the parity census derives (`tools/codex_wave.py`, `tools/inner_redispatch.py`, `tools/lifecycle_gate_dispatch.py`, `tools/outcome_measurement_recovery.py`, `tools/protected_runtime_record.py`, `tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`): a new one would need a class in IMPL-4's `ADMISSION_POINTS`, in another agent's file.
- **A toolkit defect a card exposes** stops that card `blocked`, naming the defect, and enters through `toolkit-repair`'s intake. No card repairs anything outside its Scope.
- **The release step.** After every card is verified, `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, to 16.12.70, and `./install.sh` links the skills (`G-162`).
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed: IMPL-16's lead and BC-4 read the retained `records.noindex/c30-v165-w4c`.

**Outside this guide's scope, named so their absence is not read as completion:**
- the other 60 refs `finding_guard.py open` lists at the base;
- widening the layout lane past eleven modules (`G-421-Q3`, an open operator question);
- `resume` on the newest committed ledger and plan admission on the newest committed guide in the whole-tree gate, and plan admission at every close (`G-449-D9-A`, 16.12.71);
- the 43 functions that read raw attempt keys and name no owner (v166 `CR-05`, recorded and not filed);
- the Node 26 gate interpreter and `impl-guide/SKILL.md`'s headroom (v166's two unfiled defects).

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v166.md#CR-01` | `tests/class_history.py` (IMPL-3), run by `tests/test_class_history.py` in the whole-tree gate; the parity census's derivation (IMPL-4); the seed rule in `references/finding-class.md` and `toolkit-repair` step 3 (IMPL-5); the seeds of IMPL-1, IMPL-2, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-15 and IMPL-16 | `CR-01`'s reading; lead L3; lead L5 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-02` | `BlockedHandover`'s route (`references/review-cycle-phase-contract.py`) and its composer in `tools/refusal_route.py`, called by `replay` and `resume_machine` in `tools/round_close.py` (IMPL-1); the `global-gate-floor` cells (IMPL-17) | `CR-02`'s reading; IMPL-1's tests; lead M17; BC-2's consumer `resume` | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-03` | `gate_depth.test_reach` (IMPL-7), called by `targeted_gate` (IMPL-7), `writer_test_scope` (IMPL-14) and `close_round_plan` with the non-final close's steps (IMPL-15); the `wave-close-reach` cells (IMPL-21) | `CR-03`'s reading; lead L7; lead M21 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-04` | `round_evidence.round_gaps` (IMPL-13), called by `_collect_between_collections` (`launch-verify`) and `_outcome_collections_with_gaps` (`launch-outcome`, `terminal_owner`); the `with-run` cells (IMPL-19) | `CR-04`'s reading; lead M19 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-05` | the record forms of `tools/attempt_identity.py` (IMPL-8), called by `inner_redispatch` and `report_kit` (IMPL-8) and by the wave driver's four (IMPL-16); the inverted census (IMPL-16); the `same-wave-redispatch` cells (IMPL-22) | `CR-05`'s reading; lead L16; lead M22 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-06` | the `NOT_IN_LANE` predicates of `tests/artifact_layout.py` and the three cells' layout-new siblings (IMPL-10) | `CR-06`'s reading; lead L10 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-07` | the ledger record of `tools/writer_checks.py`, read by `_close_agent` in `tools/workflow_codex.py` (IMPL-9); the `with-run` cells (IMPL-19) | `CR-07`'s reading; lead M19 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-08` | `report_preflight.dod_reading_errors` in the staged guide gate and the template (IMPL-11); `guide_readings` read by `final_readings` at each close (IMPL-20); the `dod-reading` cells (IMPL-18) | `CR-08`'s reading; leads L11, L20 and M18 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-09` | `tests/__init__.py`, imported by every test process (IMPL-2) | `CR-09`'s reading; lead L2 | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v166.md#CR-10` | `toolkit-repair` step 1 and the `references/continuous-mode.md` pointer, read by the coordinator (IMPL-6) | `CR-10`'s reading | the verifier |
| `docs/audits/pragmatic-review-report-v166.md#CR-11` | the three publication contracts and the host reader of `tools/wave_driver.py`, read by `launch-verify`, `launch-outcome` and the agy `--collect` (IMPL-12) | `CR-11`'s reading | Orchestrator integration owner |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| **Class-history seeds.** A census module declares, beside its sweep, `class_history_sites(root: Path) -> list[str]` (the census's own site lines for a tree root) and a literal `CLASS_HISTORY_SEEDS`: a tuple of dicts `{"commit": "<40-hex commit whose bytes carry the instance>", "paths": ("<repository path>", …), "sites": ("<a line the census must print>", …)}`. `commit` is the fix's parent for a historical seed and `9c90028983151bfe82bc9425d0b3796473add058` for a fix of this round; `paths` hold the census's own table where it has one. `tests/class_history.py` discovers the rows by AST (`discover(root)`), puts each seed's paths back over a copy of the checkout and runs the census in a child interpreter (`seed_failures(root, module, seed)`), and `tests/test_class_history.py` requires every seed to report every expected site. | IMPL-3 (the reader); this guide (the schema) | `tests/class_history.py`, and each census module | IMPL-1, IMPL-2, IMPL-4, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-15, IMPL-16, every later class fix |
| **The reach owner.** `gate_depth.test_reach(root, changed_paths, messages=())` returns `{"default": [...], "new": [...]}`: the import and by-path reach of the changed paths plus each test module whose source spells one of `messages`; the `new` half less the modules outside the layout lane and less `tests.test_artifact_layout`. | IMPL-7 | `tools/gate_depth.py` | IMPL-14, IMPL-15, `targeted_gate` |
| **The handover's route.** A BLOCKED handover states its lawful route beside `next_action`, and a refusal that renders it ends with that route through `tools/refusal_route.py`; `render()` and every frozen form stay byte-identical. | IMPL-1 | `references/review-cycle-phase-contract.py`, `tools/refusal_route.py` | `tools/round_close.py`, every later handover-rendering refusal |
| **The attempt owner's record forms.** The attempt's runs (a same-wave first pass included), a dispatch match and a card union over records, and the readers of `cards`, `wave`, `attempt_context`, `feedback` and `dispatch`, all in `tools/attempt_identity.py`. | IMPL-8 | `tools/attempt_identity.py` | IMPL-8's call sites, IMPL-16 |
| **One gap deriver.** `round_evidence.round_gaps(root, collections, head, admitted_acts)` builds every gap range of a round's collections. | IMPL-13 | `tools/round_evidence.py` | `launch-verify`, `launch-outcome`, `terminal` |
| **The ledger-admitted corpus row.** The delegated integrator runs `tests.test_lightweight_contract` through `tools/writer_checks.py`; the close admits the ledger record whose argv is the corpus command after the owner's one normalisation. | IMPL-9 | `tools/writer_checks.py`, `tools/workflow_codex.py` | every later delegated close |
| **The DoD form.** A Definition-of-Done bullet holds `reading: ` and a backticked command, or `judgment:`; `report_preflight.dod_readings` lists the commands and `dod_reading_errors` refuses a bullet with neither. | IMPL-11 | `tools/report_preflight.py`, `impl-guide/SKILL.md` | IMPL-20, this guide, every later guide |
| **The returned artifact path.** A protected owner's publication returns the `--artifact-path` its preflight named, and the host stages the draft only there. | IMPL-12 | `tools/wave_driver.py` | `launch-verify`, `launch-outcome`, the agy `--collect` |
| **The `cross-module` wave.** A wave heading carrying the word `cross-module` makes that wave's non-final close also run the full gate. | IMPL-15 | `tools/wave_driver.py`, `references/execution-cost-controls.md` | later guides' plans |
| **Layout-new siblings by predicate.** A module `NOT_IN_LANE` places as building both layouts has a layout-new sibling class or a `CHAIN_MATRIX` pairing, read by the census. | IMPL-10 | `tests/artifact_layout.py` | every later `DeliveryFlowFixture` cell |
| **Five consumer-shape cell pairs.** `global-gate-floor` and `with-run` extended; `dod-reading`, `wave-close-reach` and `same-wave-redispatch` new; each legacy and new to `terminal`, the refused variant as negative control. | IMPL-17, IMPL-18, IMPL-19, IMPL-21, IMPL-22 | `tests/test_consumer_chain_e2e.py` and the cells' modules | `unshaped_consumer_reports` |

**Note:** the seed schema is fixed above, so every census card declares its rows in wave 1 or 2 and IMPL-3's helper reads them all at the round's result commit. IMPL-7 creates what IMPL-14, IMPL-15 and IMPL-21 use; IMPL-8 what IMPL-16 and IMPL-22 use; IMPL-11 what IMPL-18 and IMPL-20 use; IMPL-1 what IMPL-17 drives; IMPL-9 and IMPL-13 what IMPL-19 drives. The execution plan orders them so.

## Cards

### IMPL-1: a refusal that renders the oracle's BLOCKED handover ends with the lawful route the handover names — the exact `resume … --global-gate-resumption <act>` for a `GLOBAL_GATE` stop with one approved act, the operator act route without one, and the budget amendment for `BOUND` — and the refusal-route census stops counting a `Next: none` tail as swept on a handover-rendering site

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — the handover's route
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_refusal_route_census 4.3 s, tests.test_round_close 119.5 s, tests.test_round_close_2 208.4 s, tests.test_global_gate_resumption 39.6 s, tests.test_review_cycle_phase_contract 5.6 s, tests.test_global_gate_floor_chain_e2e 227.2 s, tests.test_global_gate_floor_chain_e2e_2 227.3 s, tests.test_refusal_route_chain_e2e 408.5 s

#### Context

Three raises in `tools/round_close.py` render the phase oracle's BLOCKED handover and end with a bare `next_step()`, so their tail is `Next: none … report it` even though the handover's own `next_action` names the lawful route: `replay`'s `package: no executable next attempt` and `resume_machine`'s `begin_implementation_attempt` stop (both `BOUND`, whose handover names the budget amendment), and `resume_machine`'s global-gate stop (`GLOBAL_GATE`, whose handover names `round_close.py observe/resume --global-gate-resumption`). The consumer side of `toolkit-repair` says a consumer stops a branch whose refusal names no route, so a consumer told `Next: none` may not run the command its own handover prints.

Defect 1 reproduces at the base on the replay's consumer copy (`## Planning base and evidence` item 3): plain `resume` ends `Next: none at 16.12.69 — report it (toolkit-repair)` while `RESUME-01`, the consumer's committed `global-gate-resumption-v1` act naming that verification, is in the tree, and the same `resume` with the act exits 0. The refusal-route census passes all three sites because it counts a none tail as swept, and `tests/refusal_routes_round_close.py` classifies none of them. `BlockedHandover` holds `next_action` as prose only; the oracle states no command.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-02` — Read how: `python3 -c "import ast,pathlib as P;F=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');[print(f'{p}:{n.lineno}') for p in F for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Raise) and n.exc is not None and '.render()' in (s:=ast.unparse(n.exc)) and 'next_step()' in s]"` — from the toolkit root. proxy: a raise in the seven census files whose exception source contains `.render()` and a bare `next_step()` call; negative control: the scratch clone `ctl`, whose `:8640` raise calls `next_step(blocked.route)` (R-N) → `tools/round_close.py:8640` gone, `:2958` and `:8567` printed

Value at emission: 3 instances: `tools/round_close.py:2958`, `tools/round_close.py:8567`, `tools/round_close.py:8640`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. Re-run at the planning base, it prints the value at emission, exit 0 (`plan/runs/base-CR-02.out`). It is a proxy over the seven lifecycle files' raise sites: this card's tests are its behavioural half, and BC-2 reads the consumer's `resume`.

#### What to do

1. In `references/review-cycle-phase-contract.py`, `BlockedHandover` carries its lawful route as data beside `next_action`, in a form `tools/round_close.py` can render as an exact command: for `GLOBAL_GATE`, the caller's own `resume` with `--global-gate-resumption <act>`, or the operator act route when no act binds the report; for `BOUND`, the operator's budget amendment (`references/package-intake.md`) and then `resume`. `stop` sets it for the stops that carry one. `render()`, the frozen v1 terminal attestation and every serialized form of the handover stay byte-identical: the route is a field, never a new rendered line.
2. In `tools/refusal_route.py`, the one composer of a refusal's tail, add the form a handover-rendering refusal calls: its tail is the handover's own route, never `next_step()`'s none form while the handover names one.
3. In `tools/round_close.py`, the three raises call it — `replay`'s package-preflight stop (line 2958) and `resume_machine`'s two stops (lines 8567 and 8640). For `GLOBAL_GATE`, the route names `--global-gate-resumption <ref>` when exactly one approved act in the tree binds the blocked report's path and digest, read through `tools/global_gate_resumption.py`, which already validates those fields; with none, or with more than one, it names the operator act route and, for more than one, every ref. Each tail passes the census's `ends_with_tail`: no `. ` and no `; ` inside the route.
4. In `tests/test_refusal_route_census.py`, a site whose message renders a handover (`.render()` in its message) no longer counts a none-route tail as swept. Keep `refusal_route_census(root)`'s name and signature, because `CR-01`'s reading calls it. Declare `class_history_sites(root)` (the census's own lines) and two `CLASS_HISTORY_SEEDS` rows in the schema of `## New Patterns This Guide Introduces`:
   - commit `b84353b510c14b5a6bc69a7ef6fa18a6e2f2a265` (`082e3cb6^`), paths `tools/round_close.py`, `tools/observation_correction.py` and `tests/refusal_routes_round_close.py`, sites `tools/round_close.py:2877`, `tools/round_close.py:8299` and `tools/round_close.py:8372`;
   - commit `9c90028983151bfe82bc9425d0b3796473add058`, paths `tools/round_close.py` and `tests/refusal_routes_round_close.py`, sites `tools/round_close.py:2958`, `tools/round_close.py:8567` and `tools/round_close.py:8640`.
   Touch `tests/refusal_routes_round_close.py` only where a key must move with the three raises.
5. Cover it, comparing exact values with `assertEqual`:
   - `tests/test_global_gate_resumption.py`: a `GLOBAL_GATE`-blocked verification with one committed approved act — plain `resume` refuses, its last line is `Next: ` followed by the exact command with that act, and running that command exits 0 reading `verify dirty`; with no act the tail names the operator act route; with two approved acts for the one report it names that route and both refs;
   - `tests/test_round_close.py`: a spent bound at `package-preflight` and at `resume` ends with the budget-amendment route;
   - `tests/test_review_cycle_phase_contract.py`: each stop that carries a route states it, and `render()` equals the base's bytes for the same handover;
   - `tests/test_refusal_route_census.py`: a planted handover-rendering raise with a none tail is reported, and the same raise ending with the handover's route is swept.

Reuse: `grep -n "def next_step" tools/refusal_route.py` → hit, line 25; `grep -n "class BlockedHandover" references/review-cycle-phase-contract.py` → hit, line 4328; `grep -n "def report_errors" tools/global_gate_resumption.py` → hit, line 229; `grep -n "def ends_with_tail" tests/test_refusal_route_census.py` → hit, line 178.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/refusal_route.py`, `tools/global_gate_resumption.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/test_round_close.py`, `tests/test_global_gate_resumption.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none
- Pinned text: `no executable next attempt` `delivery round bound reached` `fix the failed global gates`
- Class instances, all in this card's files: `tools/round_close.py` (lines 2958, 8567 and 8640 at the base).
- Run whole by the writer, under the default and under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` (`G-449-D18`): `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_review_cycle_phase_contract`, `tests.test_global_gate_resumption`, `tests.test_refusal_route_census`. A layout-new red in a module outside `tests.artifact_layout.LANE` that the base shows red too is recorded with that base reading and not repaired here.
- Reach set, run by the integration owner before wave 2 (the base's `targeted_gate_modules` over this card's Python paths: 124 modules); its chain and delivery-flow members include `tests.test_global_gate_floor_chain_e2e`, `tests.test_global_gate_floor_chain_e2e_2`, `tests.test_refusal_route_chain_e2e`, `tests.test_delivery_flow_e2e` and `tests.test_consumer_chain_e2e`, beside the frozen-form readers `tests.test_terminal_owner`, `tests.test_terminal_owner_3` and `tests.test_durable_projection`.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;F=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');[print(f'{p}:{n.lineno}') for p in F for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Raise) and n.exc is not None and '.render()' in (s:=ast.unparse(n.exc)) and 'next_step()' in s]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints `tools/round_close.py:2958`, `tools/round_close.py:8567` and `tools/round_close.py:8640`.
- [ ] **The routes.** reading: `python3 -m unittest tests.test_global_gate_resumption tests.test_round_close tests.test_review_cycle_phase_contract` exits 0; its new tests hold the act route, the operator act route with no act and with two, the budget-amendment route at `package-preflight` and at `resume`, and a byte-identical `render()`. Reverting the composer call in any one of the three raises reddens one of them.
- [ ] **The census.** reading: `python3 -m unittest tests.test_refusal_route_census` exits 0; a planted handover-rendering raise with a none tail is reported, and the same raise with the handover's route is swept.
- [ ] **The seed.** reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;T=(('tests/test_refusal_route_census.py','082e3cb6',('tools/round_close.py','tools/observation_correction.py','tests/refusal_routes_round_close.py'),'test_refusal_route_census','len(t.refusal_route_census(P.Path(chr(46))))'),('tests/test_attempt_identity_census.py','60edd621',('tools/report_kit.py',),'test_attempt_identity_census','len(t.attempt_identity_census(P.Path(chr(46))))'),('tests/test_admission_parity_census.py','cc60cce5',('tools/round_evidence.py','tools/wave_driver.py','tools/round_close.py'),'test_admission_parity_census','len(t.derived_entry_points()^set(t.ADMISSION_POINTS))'));A=S.run(['git','archive','HEAD','tools','references','tests','version.txt'],capture_output=True,check=True).stdout;R=lambda c,f,ps,m,x:(d:=tempfile.mkdtemp(),S.run(['tar','-x','-C',d],input=A,check=True),[P.Path(d,p).write_bytes(S.run(['git','show',f+'^:'+p],capture_output=True,check=True).stdout) for p in ps],S.run([sys.executable,'-c','import sys,pathlib as P;sys.path.insert(0,chr(46));from tests import '+m+' as t;print('+x+')'],cwd=d,capture_output=True,text=True).stdout.strip()=='0' and print(c));[R(*s) for s in T]"` prints no `tests/test_refusal_route_census.py` line at the round's result commit; the planning base prints it.
- [ ] **Frozen forms.** reading: `git diff --quiet 9c90028983151bfe82bc9425d0b3796473add058 HEAD -- tests/test_terminal_owner.py tests/test_terminal_owner_3.py tests/test_durable_projection.py && python3 -m unittest tests.test_durable_projection` exits 0: no frozen-form reader needed an edit.
- [ ] **Both layouts.** reading: `python3 -m unittest tests.test_round_close tests.test_round_close_2 && env PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_round_close tests.test_round_close_2` exits 0.
- [ ] **Readers pass.** reading: `python3 -m unittest tests.test_lightweight_contract.LifecycleFixtureRoleTests` exits 0.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check references/review-cycle-phase-contract.py tools/round_close.py tools/refusal_route.py tools/global_gate_resumption.py && python3 -m ruff check references/review-cycle-phase-contract.py tools/round_close.py tools/refusal_route.py tools/global_gate_resumption.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- An approved act whose digest no longer matches the blocked report is not counted, and the tail names the operator act route.
- Two approved acts binding one blocked report give the operator act route naming both refs, never one picked silently.
- `render()` is byte-identical to the base's for every stop reason; a test compares the two strings.

#### Test scenarios
- **Unit:** a `GLOBAL_GATE` handover states the act route and a `BOUND` handover the amendment route; a handover built with no route keeps it empty and renders the base's bytes.
- **Integration:** plain `resume` over a blocked report with one approved act exits non-zero ending with the exact act command, and that command exits 0 reading `verify dirty`; at the planning base the same `resume` ends `Next: none`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-17

### IMPL-2: every Git repository a test fixture builds runs with automatic maintenance off — `tests/__init__.py` exports `maintenance.auto=false` through `GIT_CONFIG_COUNT` for the test process and its children, v143's fixture-local guard goes, and v143's repack test opts back in

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-09`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — fixture Git maintenance
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`, `tests/test_finding_guard.py`, `tests/test_lightweight_contract.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_runtime_execution_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_round_evidence 129.4 s, tests.test_report_content_contract 29.4 s, tests.test_git_spawn_census 0.7 s, tests.test_managed_probe_entrypoint_contract 48.8 s, tests.test_scratch_workspace_contract 62.5 s, tests.test_fixture_git_maintenance unmeasured

#### Context

Git 2.54's `git commit` starts `git maintenance run --auto --detach`, whose repack can still run when a fixture's `TemporaryDirectory.cleanup()` starts; v166 measured `OSError: [Errno 66] Directory not empty` on `.git` in 6 of 6 runs at 0.3 s after a 3,000-file commit, and in 0 of 6 with `maintenance.auto=false` (R-D2b). Defect 2 is that error in the v165 IV round's final close, which then reran its whole gate (14 min 49 s). v143 `CR-01` turned maintenance off in one fixture of `tests/test_round_evidence.py`; 54 test modules build `init` and `commit` fixtures without it, and `tests/__init__.py`, which already owns the suite's `git`, leaves it on.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-09` — Read how: `python3 -c "import ast,sys,subprocess as S,tempfile,pathlib as P;sys.path.insert(0,'.');import tests;d=tempfile.mkdtemp();S.run(['git','init','-q',d],check=True);on=S.run(['git','-C',d,'config','--get','maintenance.auto'],capture_output=True,text=True).stdout.strip() not in ('false','0');[print(p.as_posix()) for p in sorted(P.Path('tests').glob('*.py')) if on for c in [{n.value for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.Constant) and isinstance(n.value,str)}] if 'init' in c and 'commit' in c and not any('maintenance.auto' in x for x in c)]"` — from the toolkit root. proxy: while a repository created after `import tests` reads `maintenance.auto` unset or true, each `tests/*.py` module whose string constants include `init` and `commit` and none containing `maintenance.auto`; negative control: `ctl`, whose `tests/__init__.py` exports `GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=maintenance.auto` and `GIT_CONFIG_VALUE_0=false` (R-N) → nothing printed

Value at emission: 54 instances: `tests/outcome_recovery_fixture.py`, `tests/test_admission_parity_e2e_5.py`, `tests/test_agy_launch.py`, `tests/test_agy_routes.py`, `tests/test_artifact_roots.py`, `tests/test_binding_behaviour_claim_contract.py`, `tests/test_brain_memory_contract.py`, `tests/test_codex_native_flow.py`, `tests/test_codex_thread.py`, `tests/test_codex_wave.py`, `tests/test_context_budget_rerecord.py`, `tests/test_context_packet.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_durable_projection.py`, `tests/test_evidence_retention.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_finding_guard.py`, `tests/test_foreign_repo_gate.py`, `tests/test_global_gate_resumption.py`, `tests/test_host_gate_lock.py`, `tests/test_implementation_authorship.py`, `tests/test_inner_redispatch.py`, `tests/test_launch_preconditions.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_lifecycle_paths.py`, `tests/test_lightweight_contract.py`, `tests/test_managed_probe_entrypoint_contract.py`, `tests/test_measurement_corrections.py`, `tests/test_outcome_review_achieved_contract.py`, `tests/test_pr_export.py`, `tests/test_protected_codex_guards.py`, `tests/test_protected_gate_evidence.py`, `tests/test_protected_measurement.py`, `tests/test_protected_runtime_record.py`, `tests/test_protected_workspace.py`, `tests/test_reader_repair_evidence.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_report_preflight.py`, `tests/test_resume_closures.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_review_evidence.py`, `tests/test_review_route_plan.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_runtime_execution_contract.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_skill_behaviour.py`, `tests/test_terminal_bootstrap_sandbox.py`, `tests/test_verification_checks.py`, `tests/test_wave_driver.py`, `tests/test_worker_terminal_record.py`; target: 0

`tests/__init__.py` — From the repository root run `python3 -c "import sys,subprocess as S,tempfile;sys.path.insert(0,'.');import tests;d=tempfile.mkdtemp();S.run(['git','init','-q',d],check=True);print(repr(S.run(['git','-C',d,'config','--get','maintenance.auto'],capture_output=True,text=True).stdout.strip()))"`. Lead L2 prints the `maintenance.auto` value a repository created after `import tests` reads. Exact reading of Git's own configuration; positive control: the same command with `GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=maintenance.auto` and `GIT_CONFIG_VALUE_0=false` in its environment prints `'false'` at the base.

Re-run at the planning base, the source cell prints its 54 modules and L2 prints `''`, each exit 0 (`plan/runs/base-CR-09.out`, `plan/runs/lead-02.out`). The source cell is a proxy over string constants; L2 reads the mechanism itself.

#### What to do

1. In `tests/__init__.py`, the suite's git owner, export `maintenance.auto=false` at import through `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_<n>` and `GIT_CONFIG_VALUE_<n>`, appending one pair after any pairs the environment already carries and never overwriting one, so every repository the test process or its children build reads it.
2. In `tests/test_round_evidence.py`, drop v143's fixture-local `git("config", "maintenance.auto", "false")` line and its comment (near line 1803), and pass `-c maintenance.auto=true` beside `-c maintenance.autoDetach=false` in v143's repack test (near line 2234), the one test that wants a repack.
3. Create `tests/test_fixture_git_maintenance.py`: v166 `CR-09`'s sweep as `class_history_sites(root)`, a test that it prints nothing at this commit, and one `CLASS_HISTORY_SEEDS` row: commit `9c90028983151bfe82bc9425d0b3796473add058`, path `tests/__init__.py`, sites including `tests/test_report_content_contract.py`, defect 2's module.
4. Cover it: a repository made after `import tests` reads `false`; an inherited pair survives and the count grows by one; v143's repack test still counts its packs.

Reuse: `grep -n "def install_developer_git_on_path" tests/__init__.py` → hit, line 82; `grep -n "maintenance.autoDetach=false" tests/test_round_evidence.py` → hit, line 2234.

#### Scope
- Files: `tests/__init__.py`, `tests/test_round_evidence.py`
- New files: `tests/test_fixture_git_maintenance.py`
- Dependencies: none
- Class instances, fixed by the export and never edited here: `tests/outcome_recovery_fixture.py`, `tests/test_admission_parity_e2e_5.py`, `tests/test_agy_launch.py`, `tests/test_agy_routes.py`, `tests/test_artifact_roots.py`, `tests/test_binding_behaviour_claim_contract.py`, `tests/test_brain_memory_contract.py`, `tests/test_codex_native_flow.py`, `tests/test_codex_thread.py`, `tests/test_codex_wave.py`, `tests/test_context_budget_rerecord.py`, `tests/test_context_packet.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_durable_projection.py`, `tests/test_evidence_retention.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_finding_guard.py`, `tests/test_foreign_repo_gate.py`, `tests/test_global_gate_resumption.py`, `tests/test_host_gate_lock.py`, `tests/test_implementation_authorship.py`, `tests/test_inner_redispatch.py`, `tests/test_launch_preconditions.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_lifecycle_paths.py`, `tests/test_lightweight_contract.py`, `tests/test_managed_probe_entrypoint_contract.py`, `tests/test_measurement_corrections.py`, `tests/test_outcome_review_achieved_contract.py`, `tests/test_pr_export.py`, `tests/test_protected_codex_guards.py`, `tests/test_protected_gate_evidence.py`, `tests/test_protected_measurement.py`, `tests/test_protected_runtime_record.py`, `tests/test_protected_workspace.py`, `tests/test_reader_repair_evidence.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_report_preflight.py`, `tests/test_resume_closures.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_review_evidence.py`, `tests/test_review_route_plan.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_runtime_execution_contract.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_skill_behaviour.py`, `tests/test_terminal_bootstrap_sandbox.py`, `tests/test_verification_checks.py`, `tests/test_wave_driver.py`, `tests/test_worker_terminal_record.py`
- Reach set: every test module (`tests/__init__.py` is the package's own, so `runs_every_test_module` holds), so the integration owner's reach-set run after wave 1 is the whole tree. The writer runs `tests.test_fixture_git_maintenance`, `tests.test_round_evidence` in both layouts, `tests.test_report_content_contract.ClaimResolutionBindingTests` (defect 2's class), `tests.test_git_spawn_census`, `tests.test_managed_probe_entrypoint_contract` and `tests.test_scratch_workspace_contract`, the last two of which build their own `GIT_CONFIG_*` pairs for a child.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,sys,subprocess as S,tempfile,pathlib as P;sys.path.insert(0,'.');import tests;d=tempfile.mkdtemp();S.run(['git','init','-q',d],check=True);on=S.run(['git','-C',d,'config','--get','maintenance.auto'],capture_output=True,text=True).stdout.strip() not in ('false','0');[print(p.as_posix()) for p in sorted(P.Path('tests').glob('*.py')) if on for c in [{n.value for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.Constant) and isinstance(n.value,str)}] if 'init' in c and 'commit' in c and not any('maintenance.auto' in x for x in c)]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints the 54 modules.
- [ ] **The switch.** reading: `python3 -c "import sys,subprocess as S,tempfile;sys.path.insert(0,'.');import tests;d=tempfile.mkdtemp();S.run(['git','init','-q',d],check=True);print(repr(S.run(['git','-C',d,'config','--get','maintenance.auto'],capture_output=True,text=True).stdout.strip()))"` prints `'false'`; the planning base prints `''`.
- [ ] **The repack test.** reading: `python3 -m unittest tests.test_round_evidence && env PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_round_evidence` exits 0, with v143's repack assertion's expected counts unchanged.
- [ ] **The census and its seed.** reading: `python3 -m unittest tests.test_fixture_git_maintenance` exits 0; IMPL-3's lead L3 lists `tests.test_fixture_git_maintenance` with 0 failing seeds at the round's result commit.
- [ ] **Inherited pairs.** reading: `python3 -m unittest tests.test_git_spawn_census tests.test_managed_probe_entrypoint_contract tests.test_scratch_workspace_contract` exits 0.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tests/__init__.py tests/test_round_evidence.py tests/test_fixture_git_maintenance.py && python3 -m ruff check tests/__init__.py tests/test_round_evidence.py tests/test_fixture_git_maintenance.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A child whose environment already carries `GIT_CONFIG_COUNT=1` keeps its own pair at index 0 and gains `maintenance.auto=false` at index 1.
- A test that builds its child's environment from nothing keeps maintenance on in that child; this card changes none of those tests.
- `git -c maintenance.auto=true` on one command overrides the export for that command only, which is how v143's repack test keeps its repack.

#### Test scenarios
- **Unit:** after `import tests`, `git config --get maintenance.auto` in a new repository prints `false`; with the export taken out it prints nothing, and the test fails.
- **Integration:** not testable as a fast unit, and why: the race needs a detached repack still running when cleanup starts (R-D2b: 6 of 6 at 0.3 s after a 3,000-file commit, none at shorter delays), so the sweep and L2 are its proxy and the integrated whole-tree run is its witness.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: the class-history check — `tests/class_history.py` puts each seed's pre-fix bytes back over a copy of the tree, the census's own table included, and requires the census to report the instance's own site there, and `tests/test_class_history.py` runs every seed in the whole-tree gate

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** C — the class-history proof
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_refusal_route_census 4.3 s, tests.test_attempt_identity_census 8.9 s, tests.test_admission_parity_census 0.7 s, tests.test_class_history unmeasured

#### Context

Every class fix that shipped a census proved it on a sibling its own sweep already reads, never on its own class's past. Put back on their own pre-fix bytes, three censuses report nothing (v166 R-H): the refusal-route census at `082e3cb6^` (a `Next: none` tail counts as swept), the attempt-identity census at `60edd621^` (a function that names the owner counts as routed) and the admission-parity census at `cc60cce5^` (R2 changed a reader inside an already-classified point). `references/finding-class.md`'s verifier control plants one sibling of the verifier's choosing, a shape the sweep already reads. `G-449-D5-A` approves the class-history check.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-01` — Read how: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;T=(('tests/test_refusal_route_census.py','082e3cb6',('tools/round_close.py','tools/observation_correction.py','tests/refusal_routes_round_close.py'),'test_refusal_route_census','len(t.refusal_route_census(P.Path(chr(46))))'),('tests/test_attempt_identity_census.py','60edd621',('tools/report_kit.py',),'test_attempt_identity_census','len(t.attempt_identity_census(P.Path(chr(46))))'),('tests/test_admission_parity_census.py','cc60cce5',('tools/round_evidence.py','tools/wave_driver.py','tools/round_close.py'),'test_admission_parity_census','len(t.derived_entry_points()^set(t.ADMISSION_POINTS))'));A=S.run(['git','archive','HEAD','tools','references','tests','version.txt'],capture_output=True,check=True).stdout;R=lambda c,f,ps,m,x:(d:=tempfile.mkdtemp(),S.run(['tar','-x','-C',d],input=A,check=True),[P.Path(d,p).write_bytes(S.run(['git','show',f+'^:'+p],capture_output=True,check=True).stdout) for p in ps],S.run([sys.executable,'-c','import sys,pathlib as P;sys.path.insert(0,chr(46));from tests import '+m+' as t;print('+x+')'],cwd=d,capture_output=True,text=True).stdout.strip()=='0' and print(c));[R(*s) for s in T]"` — from the toolkit root, in a clone with full history. proxy: a census's own count (the refusal-route census's unswept sites, the attempt-identity census's unrouted sites, the parity census's entry-point difference) is 0 on this commit's tree with the named paths taken from the fix's parent; negative control: the same command with the attempt-identity seed `60edd621` and `tools/report_kit.py` replaced by `df68ed90` and `tools/wave_driver.py`, before `_unspent_reservation` was routed (R-N1) → `tests/test_attempt_identity_census.py` gone, the other two printed

Value at emission: 3 instances: `tests/test_refusal_route_census.py`, `tests/test_attempt_identity_census.py`, `tests/test_admission_parity_census.py`; target: 0

`tests/class_history.py` — From the repository root run `python3 -c "import sys,pathlib as P,importlib,importlib.util as u;sys.path.insert(0,'.');h=importlib.import_module('tests.class_history') if u.find_spec('tests.class_history') else None;print('absent' if h is None else sorted((m,len(z),sum(bool(h.seed_failures(P.Path('.'),m,x)) for x in z)) for m,z in h.discover(P.Path('.')).items()))"`. Lead L3 prints `absent` while the helper does not exist, and otherwise, per census module that declares seeds, its seed count and its failing-seed count. Exact reading of the helper's own result; negative control: a planted census module whose `class_history_sites` prints nothing on its seed shows 1 failing seed.

Re-run at the planning base, the source cell prints its three census paths and L3 prints `absent`, each exit 0 (`plan/runs/base-CR-01.out`, `plan/runs/lead-03.out`). The source cell is a proxy over each census's count on its overlay; L3 is the helper's own reading.

#### What to do

1. Create `tests/class_history.py`, the one owner of the seed schema in `## New Patterns This Guide Introduces`, of the overlay and of the reading:
   - `discover(root)` reads each `tests/*.py` module's module-level `CLASS_HISTORY_SEEDS` by AST (`ast.literal_eval`, never an import) and returns census module name → seeds, refusing a malformed row by name;
   - `seed_failures(root, module, seed)` copies the checkout's tracked tree (`git ls-files`, `docs/` left out unless a seed path is under it) into a temporary directory, writes `git show <commit>:<path>` over each seed path, runs `class_history_sites(Path('.'))` of that module in a child interpreter whose working directory is that copy and first on `sys.path`, and returns each expected site the census did not print, or the child's error; an empty list is a pass;
   - the child runs without the `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_<n>` and `GIT_CONFIG_VALUE_<n>` pairs and the `PLUMBRULE_TEST_ARTIFACT_LAYOUT` value this process exports, so the overlay's own `tests/__init__.py` decides them.
2. Create `tests/test_class_history.py`: every discovered seed has no failure, the reader that refuses the next instance in the whole-tree gate. Controls on planted modules in a temporary repository: a census printing nothing on its seed is named; a census that raises is named with its error and never read as a site; a seed naming a commit the repository lacks is refused by name; a malformed `CLASS_HISTORY_SEEDS` is refused by name.

Reuse: `grep -n "def refusal_route_census" tests/test_refusal_route_census.py` → hit, line 409; `grep -n "def attempt_identity_census" tests/test_attempt_identity_census.py` → hit, line 290; `grep -n "def derived_entry_points" tests/test_admission_parity_census.py` → hit, line 141; v166 `CR-01`'s reading is the overlay's first form.

#### Scope
- Files: none
- New files: `tests/class_history.py`, `tests/test_class_history.py`
- Dependencies: none
- Class instances, read here and changed by IMPL-1, IMPL-4 and IMPL-16: `tests/test_refusal_route_census.py`, `tests/test_attempt_identity_census.py`, `tests/test_admission_parity_census.py`
- Readers run by name: `tests.test_class_history`, by the writer on planted modules and by the integration owner at the round's result commit, once every card's seeds exist.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;T=(('tests/test_refusal_route_census.py','082e3cb6',('tools/round_close.py','tools/observation_correction.py','tests/refusal_routes_round_close.py'),'test_refusal_route_census','len(t.refusal_route_census(P.Path(chr(46))))'),('tests/test_attempt_identity_census.py','60edd621',('tools/report_kit.py',),'test_attempt_identity_census','len(t.attempt_identity_census(P.Path(chr(46))))'),('tests/test_admission_parity_census.py','cc60cce5',('tools/round_evidence.py','tools/wave_driver.py','tools/round_close.py'),'test_admission_parity_census','len(t.derived_entry_points()^set(t.ADMISSION_POINTS))'));A=S.run(['git','archive','HEAD','tools','references','tests','version.txt'],capture_output=True,check=True).stdout;R=lambda c,f,ps,m,x:(d:=tempfile.mkdtemp(),S.run(['tar','-x','-C',d],input=A,check=True),[P.Path(d,p).write_bytes(S.run(['git','show',f+'^:'+p],capture_output=True,check=True).stdout) for p in ps],S.run([sys.executable,'-c','import sys,pathlib as P;sys.path.insert(0,chr(46));from tests import '+m+' as t;print('+x+')'],cwd=d,capture_output=True,text=True).stdout.strip()=='0' and print(c));[R(*s) for s in T]"` prints nothing at the round's result commit, exit 0 (target 0), once IMPL-1, IMPL-4 and IMPL-16 have integrated; the planning base prints `tests/test_refusal_route_census.py`, `tests/test_attempt_identity_census.py` and `tests/test_admission_parity_census.py`.
- [ ] **The helper.** reading: `python3 -m unittest tests.test_class_history` exits 0 at the round's result commit, and each planted control is named.
- [ ] **Every seed.** reading: `python3 -c "import sys,pathlib as P,importlib,importlib.util as u;sys.path.insert(0,'.');h=importlib.import_module('tests.class_history') if u.find_spec('tests.class_history') else None;print('absent' if h is None else sorted((m,len(z),sum(bool(h.seed_failures(P.Path('.'),m,x)) for x in z)) for m,z in h.discover(P.Path('.')).items()))"` prints, at the round's result commit, a list in which every entry ends with 0 failing seeds and which names at least `tests.test_admission_parity_census`, `tests.test_attempt_identity_census`, `tests.test_fixture_git_maintenance` and `tests.test_refusal_route_census`; the planning base prints `absent`.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tests/class_history.py tests/test_class_history.py && python3 -m ruff check tests/class_history.py tests/test_class_history.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A census that raises on its overlay is a failing seed naming the error and never counts as reporting a site; v166 `CR-01`'s own reading would count it, because it compares the child's stdout with `0`.
- A seed whose commit the clone lacks, as in a shallow clone, fails by name and is never skipped.
- An expected site the census prints among others passes; a site it does not print fails, naming that site.

#### Test scenarios
- **Unit:** a planted census module whose `class_history_sites` returns `['a.py:1']` on its overlay passes a seed expecting `a.py:1` and fails one expecting `a.py:2`.
- **Integration:** at the round's result commit every discovered seed passes, among them the three v166 `CR-01` measured.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-4

### IMPL-4: the admission-parity census reads R2's class — a plan-admitting subcommand whose own required paths its ownership reader does not own derives an unclassified entry point, so `cc60cce5^`'s bytes fail the census and this commit's pass

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** C — the class-history proof
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_admission_parity_census 0.7 s, tests.test_class_history unmeasured

#### Context

R2 of the v165 round (repaired by `cc60cce5`): `card_scope_paths` added a `tests/<m>_2.py` shard that `plan_admission` then required while `plan_ownership` never owned it, so the committed guide refused its own wave 4. The admission-parity census checks that each subcommand carries a class word, and R2 changed a reader inside the already-classified `declare`, so the census reports nothing on R2's bytes. At the base, R2 is observable behaviourally: with `cc60cce5^`'s three files, plan admission refuses all four waves of the committed v165 guide, and at the base it admits them (`## Planning base and evidence` item 2). `CR-01`'s reading reads the census through `len(t.derived_entry_points()^set(t.ADMISSION_POINTS))`, so the census can report R2 only through `derived_entry_points()`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-01` — Read how: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;T=(('tests/test_refusal_route_census.py','082e3cb6',('tools/round_close.py','tools/observation_correction.py','tests/refusal_routes_round_close.py'),'test_refusal_route_census','len(t.refusal_route_census(P.Path(chr(46))))'),('tests/test_attempt_identity_census.py','60edd621',('tools/report_kit.py',),'test_attempt_identity_census','len(t.attempt_identity_census(P.Path(chr(46))))'),('tests/test_admission_parity_census.py','cc60cce5',('tools/round_evidence.py','tools/wave_driver.py','tools/round_close.py'),'test_admission_parity_census','len(t.derived_entry_points()^set(t.ADMISSION_POINTS))'));A=S.run(['git','archive','HEAD','tools','references','tests','version.txt'],capture_output=True,check=True).stdout;R=lambda c,f,ps,m,x:(d:=tempfile.mkdtemp(),S.run(['tar','-x','-C',d],input=A,check=True),[P.Path(d,p).write_bytes(S.run(['git','show',f+'^:'+p],capture_output=True,check=True).stdout) for p in ps],S.run([sys.executable,'-c','import sys,pathlib as P;sys.path.insert(0,chr(46));from tests import '+m+' as t;print('+x+')'],cwd=d,capture_output=True,text=True).stdout.strip()=='0' and print(c));[R(*s) for s in T]"` — from the toolkit root, in a clone with full history. proxy: a census's own count (the refusal-route census's unswept sites, the attempt-identity census's unrouted sites, the parity census's entry-point difference) is 0 on this commit's tree with the named paths taken from the fix's parent; negative control: the same command with the attempt-identity seed `60edd621` and `tools/report_kit.py` replaced by `df68ed90` and `tools/wave_driver.py`, before `_unspent_reservation` was routed (R-N1) → `tests/test_attempt_identity_census.py` gone, the other two printed

Value at emission: 3 instances: `tests/test_refusal_route_census.py`, `tests/test_attempt_identity_census.py`, `tests/test_admission_parity_census.py`; target: 0

The two lines above are the source cell and its value, verbatim; this card moves its `tests/test_admission_parity_census.py` line, and IMPL-1 and IMPL-16 the other two. Re-run at the planning base, it prints its three census paths, exit 0 (`plan/runs/base-CR-01.out`).

#### What to do

1. In `tests/test_admission_parity_census.py`, `derived_entry_points()` also derives, beside each subcommand, one point for each plan-admitting subcommand whose own required-path reader requires a path its ownership reader does not own on a probe guide: one card whose Scope section names one test module, on an agent line that owns that module. The probe runs `round_evidence.plan_admission`, which `plan-admission` and `declare` share, and the derived point names the subcommand and the unowned path. At this commit it derives none.
2. Keep `derived_entry_points()` and `ADMISSION_POINTS` by name and signature: `CR-01`'s reading computes their symmetric difference.
3. Declare `class_history_sites(root)` (the sorted symmetric difference, one line per point) and one `CLASS_HISTORY_SEEDS` row: commit `8ddb7818c3601f1a1c1b0af4481942dd7591798c` (`cc60cce5^`), paths `tools/round_evidence.py`, `tools/wave_driver.py` and `tools/round_close.py`, its site the derived plan-admission point.
4. Cover it: at this commit the probe derives nothing and `test_every_admission_entry_point_is_classified_once` passes; a planted copy of the shard rule that adds the shard to the required side only derives the point; run `tests/class_history.py`, this agent's previous card, on the seed.

Reuse: `grep -n "def plan_admission" tools/round_evidence.py` → hit, line 2160; `grep -n "def with_test_shards" tools/round_evidence.py` → hit, line 1803; `plan/runs/seed-r2-plan-admission.out`, R2's four refused waves at `8ddb7818`.

#### Scope
- Files: `tests/test_admission_parity_census.py`
- New files: none
- Dependencies: none
- Class instances, read here and changed by IMPL-1 and IMPL-16: `tests/test_refusal_route_census.py`, `tests/test_attempt_identity_census.py`
- Readers run by name: `tests.test_admission_parity_census`, `tests.test_class_history`.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;T=(('tests/test_refusal_route_census.py','082e3cb6',('tools/round_close.py','tools/observation_correction.py','tests/refusal_routes_round_close.py'),'test_refusal_route_census','len(t.refusal_route_census(P.Path(chr(46))))'),('tests/test_attempt_identity_census.py','60edd621',('tools/report_kit.py',),'test_attempt_identity_census','len(t.attempt_identity_census(P.Path(chr(46))))'),('tests/test_admission_parity_census.py','cc60cce5',('tools/round_evidence.py','tools/wave_driver.py','tools/round_close.py'),'test_admission_parity_census','len(t.derived_entry_points()^set(t.ADMISSION_POINTS))'));A=S.run(['git','archive','HEAD','tools','references','tests','version.txt'],capture_output=True,check=True).stdout;R=lambda c,f,ps,m,x:(d:=tempfile.mkdtemp(),S.run(['tar','-x','-C',d],input=A,check=True),[P.Path(d,p).write_bytes(S.run(['git','show',f+'^:'+p],capture_output=True,check=True).stdout) for p in ps],S.run([sys.executable,'-c','import sys,pathlib as P;sys.path.insert(0,chr(46));from tests import '+m+' as t;print('+x+')'],cwd=d,capture_output=True,text=True).stdout.strip()=='0' and print(c));[R(*s) for s in T]"` prints no `tests/test_admission_parity_census.py` line from this card's integration on, and nothing at the round's result commit (target 0); the planning base prints all three census paths.
- [ ] **The census.** reading: `python3 -m unittest tests.test_admission_parity_census` exits 0, and the planted required-only shard derives the point.
- [ ] **R2 on its own bytes.** reading: `python3 -c "import sys,pathlib as P,importlib,importlib.util as u;sys.path.insert(0,'.');h=importlib.import_module('tests.class_history') if u.find_spec('tests.class_history') else None;print('absent' if h is None else sorted((m,len(z),sum(bool(h.seed_failures(P.Path('.'),m,x)) for x in z)) for m,z in h.discover(P.Path('.')).items()))"` lists `tests.test_admission_parity_census` with 0 failing seeds at the round's result commit.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tests/test_admission_parity_census.py && python3 -m ruff check tests/test_admission_parity_census.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A plan-admitting subcommand whose required and owned sides agree derives no point, which is this commit.
- A probe that raises is a census failure naming the error, never an empty derivation.

#### Test scenarios
- **Unit:** the planted required-only shard derives one point naming `plan-admission` and the `tests/<m>_2.py` shard.
- **Integration:** over `8ddb7818`'s three files the symmetric difference is non-empty, and over this commit's it is empty.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: nothing

### IMPL-5: a fix that closes a class finding appends its seed to the class-history check — `references/finding-class.md`'s writer and verifier bullets name `tests/class_history.py`, and `toolkit-repair` step 3 points there (`G-449-D5-A`)

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** D — the toolkit-repair route text
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_toolkit_repair_contract 0.3 s, tests.test_lightweight_contract 13.2 s, tests.test_skill_payload_budget 0.3 s

#### Context

`references/finding-class.md` `## Card, writer and verifier` makes a planted sibling the class's only proof, and `toolkit-repair` step 3 reads the prior fixes of a class without asking for its past to be replayed. `git grep -l -F pre-fix -- references/finding-class.md toolkit-repair/SKILL.md` exits 1 (v166). `G-449-D5-A` extends step 3 and `references/finding-class.md`; IMPL-3 builds the check they name.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-01` — Read how: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;T=(('tests/test_refusal_route_census.py','082e3cb6',('tools/round_close.py','tools/observation_correction.py','tests/refusal_routes_round_close.py'),'test_refusal_route_census','len(t.refusal_route_census(P.Path(chr(46))))'),('tests/test_attempt_identity_census.py','60edd621',('tools/report_kit.py',),'test_attempt_identity_census','len(t.attempt_identity_census(P.Path(chr(46))))'),('tests/test_admission_parity_census.py','cc60cce5',('tools/round_evidence.py','tools/wave_driver.py','tools/round_close.py'),'test_admission_parity_census','len(t.derived_entry_points()^set(t.ADMISSION_POINTS))'));A=S.run(['git','archive','HEAD','tools','references','tests','version.txt'],capture_output=True,check=True).stdout;R=lambda c,f,ps,m,x:(d:=tempfile.mkdtemp(),S.run(['tar','-x','-C',d],input=A,check=True),[P.Path(d,p).write_bytes(S.run(['git','show',f+'^:'+p],capture_output=True,check=True).stdout) for p in ps],S.run([sys.executable,'-c','import sys,pathlib as P;sys.path.insert(0,chr(46));from tests import '+m+' as t;print('+x+')'],cwd=d,capture_output=True,text=True).stdout.strip()=='0' and print(c));[R(*s) for s in T]"` — from the toolkit root, in a clone with full history. proxy: a census's own count (the refusal-route census's unswept sites, the attempt-identity census's unrouted sites, the parity census's entry-point difference) is 0 on this commit's tree with the named paths taken from the fix's parent; negative control: the same command with the attempt-identity seed `60edd621` and `tools/report_kit.py` replaced by `df68ed90` and `tools/wave_driver.py`, before `_unspent_reservation` was routed (R-N1) → `tests/test_attempt_identity_census.py` gone, the other two printed

Value at emission: 3 instances: `tests/test_refusal_route_census.py`, `tests/test_attempt_identity_census.py`, `tests/test_admission_parity_census.py`; target: 0

`toolkit-repair/SKILL.md` — From the repository root run `python3 -c "import pathlib as P;t=P.Path('toolkit-repair/SKILL.md').read_text(encoding='utf-8').partition('3. **Class census.**')[2].partition('4. **Scoped')[0];v=P.Path('references/finding-class.md').read_text(encoding='utf-8').partition('- **Verifier:**')[2];print(t.count('tests/class_history.py'),v.count('tests/class_history.py'))"`. Lead L5 counts `tests/class_history.py` in `toolkit-repair` step 3 and in `references/finding-class.md`'s Verifier bullet. proxy: a substring count inside two named spans; negative control: the same count over step 2's span (`2. **Copy and reproduce.**` to `3. **Class census.**`) prints `0` at the round's result commit.

Re-run at the planning base, the source cell prints its three census paths and L5 prints `0 0`, each exit 0 (`plan/runs/lead-05.out`).

#### What to do

1. In `references/finding-class.md` `## Card, writer and verifier`, one rule across the writer and verifier bullets: the writer of a class card declares its census's `CLASS_HISTORY_SEEDS` row (the pre-fix commit, the paths with the census's own table among them, the expected sites), and the verifier runs `tests/class_history.py` on that row beside the planted sibling (`G-449-D5-A`).
2. In `toolkit-repair/SKILL.md` step 3, one sentence names that seed as the census's proof on its own class's past and points at `references/finding-class.md` without restating the rule; if the step cites `G-449-D5`, it joins `## The rules this skill owns` with its register path.
3. In `tests/test_toolkit_repair_contract.py`, step 3's obligations (`STEP_OBLIGATIONS["class census"]`) gain `tests/class_history.py`, so deleting the sentence reddens.

Reuse: `grep -n '"class census": (' tests/test_toolkit_repair_contract.py` → hit, line 124; `grep -n "^- \*\*Verifier" references/finding-class.md` → hit, line 49.

#### Scope
- Files: `references/finding-class.md`, `toolkit-repair/SKILL.md`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none
- Class instances, read here: `tests/test_refusal_route_census.py`, `tests/test_attempt_identity_census.py`, `tests/test_admission_parity_census.py`
- Readers run by name: `tests.test_toolkit_repair_contract`, `tests.test_lightweight_contract` (its corpus sweeps read every skill and reference), `tests.test_skill_payload_budget`.
- Context: both prose files are on the delivery family's mandatory path; the integration owner re-records at the final close (choice 8), and this card edits no fixture.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;T=(('tests/test_refusal_route_census.py','082e3cb6',('tools/round_close.py','tools/observation_correction.py','tests/refusal_routes_round_close.py'),'test_refusal_route_census','len(t.refusal_route_census(P.Path(chr(46))))'),('tests/test_attempt_identity_census.py','60edd621',('tools/report_kit.py',),'test_attempt_identity_census','len(t.attempt_identity_census(P.Path(chr(46))))'),('tests/test_admission_parity_census.py','cc60cce5',('tools/round_evidence.py','tools/wave_driver.py','tools/round_close.py'),'test_admission_parity_census','len(t.derived_entry_points()^set(t.ADMISSION_POINTS))'));A=S.run(['git','archive','HEAD','tools','references','tests','version.txt'],capture_output=True,check=True).stdout;R=lambda c,f,ps,m,x:(d:=tempfile.mkdtemp(),S.run(['tar','-x','-C',d],input=A,check=True),[P.Path(d,p).write_bytes(S.run(['git','show',f+'^:'+p],capture_output=True,check=True).stdout) for p in ps],S.run([sys.executable,'-c','import sys,pathlib as P;sys.path.insert(0,chr(46));from tests import '+m+' as t;print('+x+')'],cwd=d,capture_output=True,text=True).stdout.strip()=='0' and print(c));[R(*s) for s in T]"` prints nothing at the round's result commit (target 0), once IMPL-1, IMPL-4 and IMPL-16 have integrated.
- [ ] **The rule.** reading: `python3 -c "import pathlib as P;t=P.Path('toolkit-repair/SKILL.md').read_text(encoding='utf-8').partition('3. **Class census.**')[2].partition('4. **Scoped')[0];v=P.Path('references/finding-class.md').read_text(encoding='utf-8').partition('- **Verifier:**')[2];print(t.count('tests/class_history.py'),v.count('tests/class_history.py'))"` prints two counts of at least `1`; the planning base prints `0 0`.
- [ ] **The contract.** reading: `python3 -m unittest tests.test_toolkit_repair_contract tests.test_lightweight_contract tests.test_skill_payload_budget` exits 0, and deleting step 3's sentence from a copy reddens `tests.test_toolkit_repair_contract`.
- [ ] **One statement.** judgment: the seed rule is stated once, in `references/finding-class.md`, and step 3 points at it (`toolkit-repair`'s "a rule written twice" edge case).
- [ ] **Lint.** reading: `python3 -m ruff format --check tests/test_toolkit_repair_contract.py && python3 -m ruff check tests/test_toolkit_repair_contract.py` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- Step 3's existing obligations (`prior fix:` clause, `prior fix: none found —`, the census command) keep their bytes, and the contract test's other obligations still pass.
- A seed row the writer cannot name, for a class declared `Class: singular`, is not owed: the rule binds class-form findings only.

#### Test scenarios
- **Unit:** the contract test's step-3 obligations include `tests/class_history.py`, and removing the sentence from a copy of the skill names step 3.
- **Integration:** not testable beyond the contract test, and why: the rule's consumers are the next class card's writer and verifier.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: a defect sighted twice makes `toolkit-repair` step 1's intake due before the next wave — one sentence in step 1, a pointer from `references/continuous-mode.md`, and a contract test

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-10`
**Severity/Priority:** 💡 low
**Workstream:** D — the toolkit-repair route text
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_toolkit_repair_contract 0.3 s, tests.test_continuous_mode_contract 0.7 s, tests.test_lightweight_contract 13.2 s

#### Context

A defect the coordinator meets while delivering stays a prose line in its run log until a review mints it: every v165 row but `CR-01` began there, and v164 `CR-01` and `CR-02` recurred over eight weeks (`q3`). `G-162` and `toolkit-repair` give a met defect its route, not its timing; `G-449-D5-A` extends step 1. The class is singular: the sightings live in the coordinator's log outside this repository.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-10` — Read how: `python3 -c "import pathlib as P;t=P.Path('toolkit-repair/SKILL.md').read_text(encoding='utf-8');print(t.partition('1. **Intake.**')[2].partition('2. **Copy and reproduce.**')[0].count('second sighting'))"` — from the toolkit root. proxy: occurrences of the phrase `second sighting` between step 1's and step 2's headings of `toolkit-repair/SKILL.md`; negative control: `ctl`, whose step 1 carries the sentence (R-N) → `1`

Value at emission: `0`, no trigger in step 1; target: `1`

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, it prints `0`, exit 0 (`plan/runs/base-CR-10.out`).

#### What to do

1. In `toolkit-repair/SKILL.md` step 1, one sentence: once the same refusal code, or the same "G-162 candidate", is sighted a second time, the intake is due before the next wave; the second sighting makes it due.
2. In `references/continuous-mode.md`'s **Carded** clause (line 419), one pointer to `toolkit-repair` step 1's second-sighting trigger.
3. In `tests/test_toolkit_repair_contract.py`, step 1's obligations carry `second sighting`, so deleting the sentence reddens.

Reuse: `grep -n '"intake"' tests/test_toolkit_repair_contract.py` → hit, line 42; `grep -n "^- \*\*Carded" references/continuous-mode.md` → hit, line 419.

#### Scope
- Files: `toolkit-repair/SKILL.md`, `references/continuous-mode.md`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none
- Readers run by name: `tests.test_toolkit_repair_contract`, `tests.test_continuous_mode_contract`, `tests.test_lightweight_contract`, `tests.test_skill_payload_budget`.
- Context: both prose files are on the delivery family's mandatory path; the integration owner re-records at the final close (choice 8).

#### Definition of Done
- [ ] **The trigger.** reading: `python3 -c "import pathlib as P;t=P.Path('toolkit-repair/SKILL.md').read_text(encoding='utf-8');print(t.partition('1. **Intake.**')[2].partition('2. **Copy and reproduce.**')[0].count('second sighting'))"` prints `1` at the round's result commit; the planning base prints `0`.
- [ ] **The pointer.** reading: `python3 -c "import pathlib as P;t=P.Path('references/continuous-mode.md').read_text(encoding='utf-8');print(t.partition('- **Carded.**')[2].partition('- **Continues.**')[0].count('toolkit-repair'))"` prints at least `2`; the planning base prints `1`.
- [ ] **The contract.** reading: `python3 -m unittest tests.test_toolkit_repair_contract tests.test_continuous_mode_contract tests.test_lightweight_contract` exits 0, and deleting step 1's sentence from a copy reddens `tests.test_toolkit_repair_contract`.
- [ ] **Lint.** reading: `python3 -m ruff format --check tests/test_toolkit_repair_contract.py && python3 -m ruff check tests/test_toolkit_repair_contract.py` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- Step 1's owner and stop conditions keep their bytes, and the contract test's existing step-1 checks still pass.
- A single sighting adds no obligation: not testable, and why: the sighting count lives in the coordinator's run log outside this repository.

#### Test scenarios
- **Unit:** the contract test's step-1 obligations include `second sighting`, and removing the sentence from a copy names step 1.
- **Integration:** not testable, and why: the trigger's subject is the coordinator's log, which no test in this repository reads.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: one reach owner — `gate_depth.test_reach` holds the targeted gate's import and by-path reach plus the modules that spell a given message, per layout, and `targeted_gate` selects through it while the dispatcher's own copy goes

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — the reach owner
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_gate_depth 0.8 s, tests.test_lifecycle_gate_dispatch 55.6 s, tests.test_concurrent_test_run 2.4 s, tests.test_foreign_repo_gate 28.9 s

#### Context

Three steps choose which tests a change reaches, by three rules: `writer_test_scope` takes the owned `tests/*.py` paths only, the same list for both layouts; a non-final `close_round_plan` runs no test at all; and `targeted_gate` holds the one import-reach deriver (`targeted_gate_modules`, 16.12.52), which only the P1 targeted gate reaches. Agent 2 of the v165 guide owned `tools/wave_driver.py` and got three modules; that file's import reach is 122, among them `tests.test_delivery_flow_e2e`, the module R1 reddened a wave later (v166 R-C5b, R-C5c). `G-449-D10-B`, `D18` and `D22` put the reach where the change lands; this card builds its one owner, and IMPL-14 and IMPL-15 route the other two steps through it.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-03` — Read how: `python3 -c "import ast,pathlib as P;S={'tools/wave_driver.py':('writer_test_scope','close_round_plan'),'tools/lifecycle_gate_dispatch.py':('targeted_gate',)};[print(f'{p}:{f.lineno}') for p,N in S.items() for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and f.name in N and 'test_reach' not in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` — from the toolkit root. proxy: one of the three named functions none of whose calls is named `test_reach`; negative control: `ctl`, whose `writer_test_scope` calls `gate_depth.test_reach(agent.files)` (R-N) → `tools/wave_driver.py:994` gone, the other two printed

Value at emission: 3 instances: `tools/wave_driver.py:994`, `tools/wave_driver.py:6833`, `tools/lifecycle_gate_dispatch.py:1838`; target: 0

`tools/gate_depth.py` — From the repository root run `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import gate_depth as g;f=getattr(g,'test_reach',None);r=None if f is None else f(P.Path('.'),('tools/wave_driver.py','tests/artifact_layout.py'));print('absent' if r is None else tuple(m in r[h] for m,h in (('tests.test_delivery_flow_e2e','default'),('tests.test_delivery_flow_e2e','new'),('tests.test_artifact_layout','default'),('tests.test_artifact_layout','new'),('tests.test_round_close','new'))))"`. Lead L7 prints `absent` while `test_reach` does not exist, and otherwise five memberships of the reach of `tools/wave_driver.py` and `tests/artifact_layout.py`: `tests.test_delivery_flow_e2e` in the default half and in the new half (`NOT_IN_LANE` places it outside the lane), `tests.test_artifact_layout` in the default and in the new half (the selector's own test), and `tests.test_round_close`, a lane module, in the new half. Exact reading of the owner's own result; negative control: at the base, R1's module is absent from the three modules `writer_test_scope` gave v165's Agent 2 (R-C5c).

Re-run at the planning base, the source cell prints its three lines and L7 prints `absent`, each exit 0 (`plan/runs/base-CR-03.out`, `plan/runs/lead-07.out`).

#### What to do

1. In `tools/gate_depth.py`, the owner of test-depth membership, add `test_reach(root, changed_paths, messages=())` returning `{"default": [...], "new": [...]}`, each a sorted list of dotted test modules:
   - the import and by-path reach `tools/lifecycle_gate_dispatch.py` derives today through `importers_in_tests` and `targeted_gate_modules`, moved here with its rule unchanged;
   - each test module whose source spells one of `messages` (`G-449-D18`);
   - the `new` half is the `default` half less the modules `tests/artifact_layout.py`'s `NOT_IN_LANE` places outside the lane, read as data by AST and never by importing a test module into a tool, and less `tests.test_artifact_layout`, whose subject is the selector itself, each under a reason declared beside the rule (choice 4).
2. In `tools/lifecycle_gate_dispatch.py`, `targeted_gate` (line 1838) selects through `gate_depth.test_reach`'s `default` half, its own run staying one layout, and the dispatcher's own copy of the reach goes; any other caller moves to the owner. The `targeted gate: modules …` line and the `TARGETED_GATE_SELECTS_NOTHING` refusal keep their bytes, and `runs_every_test_module` stays the dispatcher's rule.
3. Cover it in `tests/test_gate_depth.py`: R1's selection, `test_reach` over the paths `85604780` changed (`tools/wave_driver.py`, `tests/test_wave_driver_2.py`), holds `tests.test_delivery_flow_e2e` in its `default` half; a message spelled only in one module selects that module; a module `NOT_IN_LANE` places is in `default` and not in `new`, `tests.test_artifact_layout` is not in `new`, and a lane module is in both. The targeted-gate tests of `tests/test_lifecycle_gate_dispatch.py` keep their selections.

Reuse: `grep -n "def targeted_gate_modules" tools/lifecycle_gate_dispatch.py` → hit, line 1763; `grep -n "def importers_in_tests" tools/lifecycle_gate_dispatch.py` → hit, line 1726; `grep -n "def modules_for_depth" tools/gate_depth.py` → hit, line 180.

#### Scope
- Files: `tools/gate_depth.py`, `tools/lifecycle_gate_dispatch.py`, `tests/test_gate_depth.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none
- Class instances: `tools/lifecycle_gate_dispatch.py` (line 1838, this card), and `tools/wave_driver.py` (lines 994 and 6833, routed by IMPL-14 and IMPL-15).
- Readers run by name: `tests.test_gate_depth`, `tests.test_lifecycle_gate_dispatch`, `tests.test_concurrent_test_run`, `tests.test_foreign_repo_gate`.
- Reach set, run by the integration owner before wave 2 (the base's `targeted_gate_modules` over `tools/gate_depth.py` and `tools/lifecycle_gate_dispatch.py`: 106 modules), its delivery-flow and chain members included.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;S={'tools/wave_driver.py':('writer_test_scope','close_round_plan'),'tools/lifecycle_gate_dispatch.py':('targeted_gate',)};[print(f'{p}:{f.lineno}') for p,N in S.items() for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and f.name in N and 'test_reach' not in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` prints nothing at the round's result commit, exit 0 (target 0), once IMPL-14 and IMPL-15 have integrated, and no `tools/lifecycle_gate_dispatch.py` line from this card's integration on; the planning base prints `tools/wave_driver.py:994`, `tools/wave_driver.py:6833` and `tools/lifecycle_gate_dispatch.py:1838`.
- [ ] **The owner.** reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import gate_depth as g;f=getattr(g,'test_reach',None);r=None if f is None else f(P.Path('.'),('tools/wave_driver.py','tests/artifact_layout.py'));print('absent' if r is None else tuple(m in r[h] for m,h in (('tests.test_delivery_flow_e2e','default'),('tests.test_delivery_flow_e2e','new'),('tests.test_artifact_layout','default'),('tests.test_artifact_layout','new'),('tests.test_round_close','new'))))"` prints `(True, False, True, False, True)`; the planning base prints `absent`.
- [ ] **The targeted gate.** reading: `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_gate_depth` exits 0, with the targeted-gate selections unchanged and the new reach tests passing.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/gate_depth.py tools/lifecycle_gate_dispatch.py tests/test_gate_depth.py && python3 -m ruff check tools/gate_depth.py tools/lifecycle_gate_dispatch.py tests/test_gate_depth.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A staged non-Python path or `tests/__init__.py` makes `targeted_gate` run every test module, as at the base.
- A message no test module spells adds nothing to either half.
- A module in `NOT_IN_LANE` stays in the `default` half; only the `new` half leaves it out.

#### Test scenarios
- **Unit:** `test_reach(root, ('tools/wave_driver.py',))['default']` holds `tests.test_delivery_flow_e2e`, the module R1 reddened; a planted module spelling a message is selected by that message alone.
- **Integration:** `targeted_gate` over a staged `tools/` path selects the same modules it did at the base.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-14, IMPL-15, IMPL-21

### IMPL-8: the attempt owner takes the records — `tools/attempt_identity.py` gains the record forms (an attempt's runs, a dispatch match, a card union over records), and `inner_redispatch`'s `amend`, `admit` and `reserved_at` and report-kit's `generate` read no raw attempt key

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — the attempt owner's record forms
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_attempt_identity 0.6 s, tests.test_inner_redispatch 45.4 s, tests.test_report_kit 1.1 s, tests.test_attempt_identity_census 8.9 s, tests.test_attempt_identity_chain_e2e 227.5 s

#### Context

`G-435-Q3` D3-A made `tools/attempt_identity.py` the owner in 16.12.68, and its census marks a function routed when its body names `attempt_identity`. Eight such functions still read `cards`, `wave`, `attempt_context`, `feedback` or `dispatch` of a launch, collection or reservation record themselves; one of them, `_attempt_earlier_runs`, takes another run only when `other["wave"] < wave`, so the final close of the v165 same-wave repair redispatch `c30-v165-w4c` dropped w4b's first pass (defect 6). This card gives the owner the forms that take the records and routes the four outside `tools/wave_driver.py`; IMPL-16 routes the wave driver's four and inverts the census.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-05` — Read how: `python3 -c "import ast,pathlib as P;K={'cards','wave','attempt_context','feedback','dispatch'};R=lambda n:(isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Constant) and n.slice.value in K) or (isinstance(n,ast.Call) and getattr(n.func,'attr','')=='get' and bool(n.args) and isinstance(n.args[0],ast.Constant) and n.args[0].value in K);[print(f'{p}:{f.lineno}') for p in sorted(map(str,[*P.Path('tools').glob('*.py'),*P.Path('references').glob('*.py')])) if p not in ('tools/attempt_identity.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and any(isinstance(n,ast.Name) and n.id=='attempt_identity' for n in ast.walk(f)) and any(R(n) for n in ast.walk(f))]"` — from the toolkit root. proxy: a top-level function outside `tools/attempt_identity.py` that names `attempt_identity` and subscripts or gets a constant key among cards, wave, attempt_context, feedback and dispatch; negative control: `ctl` with a planted `planted_same_wave` in `tools/wave_driver.py` that calls `attempt_identity.same_dispatch` and compares `other['wave']` (R-N) → 9 lines, the planted `tools/wave_driver.py:11573` among them

Value at emission: 8 instances: `tools/inner_redispatch.py:939`, `tools/inner_redispatch.py:1384`, `tools/inner_redispatch.py:1874`, `tools/report_kit.py:337`, `tools/wave_driver.py:572`, `tools/wave_driver.py:6254`, `tools/wave_driver.py:6318`, `tools/wave_driver.py:6473`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, it prints its eight lines, exit 0 (`plan/runs/base-CR-05.out`). This card moves its `tools/inner_redispatch.py` and `tools/report_kit.py` lines, and IMPL-16 the four `tools/wave_driver.py` lines.

#### What to do

1. In `tools/attempt_identity.py`, add the forms that take the records themselves:
   - the attempt's runs: every run whose launch input declares the same guide, verification, reader supplement and attempt context, a same-wave earlier run included and the current run excluded;
   - a dispatch match over two records, the label compare `admit` makes today;
   - a card union over records, equal to `combined_cards` over their card lists;
   - the readers of `cards`, `wave`, `attempt_context`, `feedback` and `dispatch` of a launch, collection or reservation record, which live here and nowhere else among the eight.
2. In `tools/inner_redispatch.py`, `amend` (line 939), `admit` (line 1384) and `reserved_at` (line 1874), and in `tools/report_kit.py`, `generate` (line 337), read those keys only through the owner, with their behaviour unchanged.
3. Cover the forms in `tests/test_attempt_identity.py`: a same-wave first pass is one of the attempt's runs; the current run, and a run of another attempt context, are not; the card union over records equals `combined_cards` over their lists. The existing tests of `tests/test_inner_redispatch.py` and `tests/test_report_kit.py` pass unchanged.

Reuse: `grep -n "def same_dispatch" tools/attempt_identity.py` → hit, line 91; `grep -n "def combined_cards" tools/attempt_identity.py` → hit, line 116; `grep -n "def dispatch_identity" tools/attempt_identity.py` → hit, line 75.

#### Scope
- Files: `tools/attempt_identity.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tests/test_attempt_identity.py`, `tests/test_inner_redispatch.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none
- Class instances: `tools/inner_redispatch.py` (lines 939, 1384 and 1874) and `tools/report_kit.py` (line 337), this card's; `tools/wave_driver.py` (lines 572, 6254, 6318 and 6473), IMPL-16's.
- Readers run by name: `tests.test_attempt_identity`, `tests.test_inner_redispatch`, `tests.test_report_kit`, `tests.test_attempt_identity_census` (it stays green: each routed function still names the owner).
- Reach set, run by the integration owner before wave 2 (109 modules), among them `tests.test_attempt_identity_chain_e2e` and `tests.test_attempt_identity_chain_e2e_2`, each alone.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;K={'cards','wave','attempt_context','feedback','dispatch'};R=lambda n:(isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Constant) and n.slice.value in K) or (isinstance(n,ast.Call) and getattr(n.func,'attr','')=='get' and bool(n.args) and isinstance(n.args[0],ast.Constant) and n.args[0].value in K);[print(f'{p}:{f.lineno}') for p in sorted(map(str,[*P.Path('tools').glob('*.py'),*P.Path('references').glob('*.py')])) if p not in ('tools/attempt_identity.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and any(isinstance(n,ast.Name) and n.id=='attempt_identity' for n in ast.walk(f)) and any(R(n) for n in ast.walk(f))]"` prints no `tools/inner_redispatch.py` or `tools/report_kit.py` line from this card's integration on, and nothing at the round's result commit (target 0) once IMPL-16 has integrated; the planning base prints the eight lines.
- [ ] **The forms.** reading: `python3 -m unittest tests.test_attempt_identity tests.test_inner_redispatch tests.test_report_kit tests.test_attempt_identity_census` exits 0, and the same-wave first pass is one of the attempt's runs.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/attempt_identity.py tools/inner_redispatch.py tools/report_kit.py && python3 -m ruff check tools/attempt_identity.py tools/inner_redispatch.py tools/report_kit.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A run of the same wave under another attempt context is not one of the attempt's runs.
- A record with no `cards` reads as no cards through the owner, as `combined_cards` reads `None` today.

#### Test scenarios
- **Unit:** the attempt's runs over w1, w2, w3, w4b and w4c, with w4c current, are w1, w2, w3 and w4b.
- **Integration:** `inner_redispatch` admits and amends the same requests as at the base, its tests unchanged.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-16, IMPL-22

### IMPL-9: the delegated close admits the corpus row from the writer-checks ledger — the integrator runs `tests.test_lightweight_contract` through `tools/writer_checks.py`, `_close_agent` admits the ledger record whose argv is the corpus command after the owner's one normalisation, and `_corpus_sweep_run` goes

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-07`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — the delegated ledger and the layout seam
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_workflow_codex 97.0 s, tests.test_workflow_codex_reports 5.9 s, tests.test_writer_checks 6.6 s, tests.test_delegated_pipeline_integrity 4.4 s, tests.test_with_run_chain_e2e 115.2 s, tests.test_with_run_chain_e2e_2 113.8 s, tests.test_delivery_flow_e2e 126.9 s, tests.test_delegated_record_census unmeasured

#### Context

`_close_agent` reads `<prefix>.integration.md` with `_table_rows` and admits a corpus row whose command cell `_corpus_sweep_run` accepts and whose exit cell is the text `0`. Each repair widened the accepted text (v115 `CR-01` the recorded interpreter, v165 `CR-05` an environment prefix), and the next forms still read `False`: `cd /tmp/wt && python3 -m unittest tests.test_lightweight_contract` and `timeout 1800 python3 -m unittest tests.test_lightweight_contract` (v166 R-C6). Four recurrences in six days each cost an orchestrator re-measurement and a second final close. `tools/writer_checks.py` already runs a check in the writer's own sandbox and records its argv, working directory and exit status.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-07` — Read how: `python3 -c "import ast,pathlib as P;[print(f'{p}:{f.lineno}') for p in sorted(map(str,P.Path('tools').glob('*.py'))) if p not in ('tools/writer_checks.py',) for f in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef) and any(isinstance(c,ast.Constant) and isinstance(c.value,str) and c.value.endswith('.integration.md') for c in ast.walk(f)) and any(isinstance(c,ast.Call) and getattr(c.func,'id','')=='_table_rows' for c in ast.walk(f))]"` — from the toolkit root. proxy: a function of a `tools/` module other than `tools/writer_checks.py` holding a string constant that ends with `.integration.md` and a call of `_table_rows`; negative control: `ctl`, whose `_close_agent` reads `writer_checks.ledger_rows(spec)` (R-N) → nothing printed

Value at emission: 1 instance: `tools/workflow_codex.py:1297`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, it prints `tools/workflow_codex.py:1297`, exit 0 (`plan/runs/base-CR-07.out`). It is a proxy over string constants and calls; this card's tests read the admission itself.

#### What to do

1. In `tools/writer_checks.py`, the owner's one normalisation of a recorded corpus run (a leading `timeout <n>` and an `env` or `NAME=VALUE` prefix dropped, the working directory taken from the record, `LIFECYCLE_GATE_*` names and narrowing forms refused) and a reader of a workstream's ledger records that the close calls; each record carries the commit it ran at.
2. In `tools/workflow_codex.py`, the integrator brief's corpus lines (near lines 974 to 1005) tell the integrator to run `python3 -m unittest tests.test_lightweight_contract` through `tools/writer_checks.py` at the workstream's final commit, and `_close_agent` (line 1297) admits the ledger record whose argv is the corpus command after that normalisation, at that commit, with exit 0. `_corpus_sweep_run` and `_close_agent`'s table read of the corpus row go; a table-only row with no ledger record stays refused `DELEGATED_REMEASUREMENT_REQUIRED`, naming the ledger route.
3. Every fixture that plays the delegated integrator's corpus row records it through the ledger: `tests/test_delivery_flow_e2e.py` (near lines 1229 and 3138), `tests/test_with_run_chain_e2e.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_workflow_codex.py` and `tests/test_workflow_codex_reports.py`.
4. Create `tests/test_delegated_record_census.py`: v166 `CR-07`'s sweep as a test and as `class_history_sites(root)`, with two `CLASS_HISTORY_SEEDS` rows: commit `045a2e92fb275c886820de7f3fe18387391d8360` (`1b084d45^`), path `tools/workflow_codex.py`, site `tools/workflow_codex.py:1273`; and the base, the same path, site `tools/workflow_codex.py:1297`.
5. Cover it: a ledger record under a `cd <worktree> &&` working directory and under `timeout 1800` is admitted; a record whose argv narrows the corpus (`-k`, or another module alone) is refused; a table-only row is refused `DELEGATED_REMEASUREMENT_REQUIRED`; a record at another commit is refused.

Reuse: `grep -n "def run_check" tools/writer_checks.py` → hit, line 583; `grep -n "def ledger_path" tools/writer_checks.py` → hit, line 191; `grep -n "^CORPUS_CHECK" tools/workflow_codex.py` → hit, line 48.

#### Scope
- Files: `tools/writer_checks.py`, `tools/workflow_codex.py`, `tests/test_writer_checks.py`, `tests/test_workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_delivery_flow_e2e.py`
- New files: `tests/test_delegated_record_census.py`
- Dependencies: none
- Pinned text: `must have a successful test row at workstream final commit` `integrator table is absent`
- Class instances, all in this card's files: `tools/workflow_codex.py` (line 1297).
- Run whole by the writer, under the default and under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` (`G-449-D18`): `tests.test_workflow_codex`, `tests.test_workflow_codex_reports`; a layout-new red the base shows too is recorded with that base reading.
- Reach set, run by the integration owner before wave 2 (27 modules), among them `tests.test_with_run_chain_e2e`, `tests.test_with_run_chain_e2e_2` and `tests.test_agy_delivery_e2e`, each alone, and `tests.test_delivery_flow_e2e`, which a writer's sandbox cannot run.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;[print(f'{p}:{f.lineno}') for p in sorted(map(str,P.Path('tools').glob('*.py'))) if p not in ('tools/writer_checks.py',) for f in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef) and any(isinstance(c,ast.Constant) and isinstance(c.value,str) and c.value.endswith('.integration.md') for c in ast.walk(f)) and any(isinstance(c,ast.Call) and getattr(c.func,'id','')=='_table_rows' for c in ast.walk(f))]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints `tools/workflow_codex.py:1297`.
- [ ] **The ledger.** reading: `python3 -m unittest tests.test_workflow_codex tests.test_workflow_codex_reports tests.test_writer_checks tests.test_delegated_pipeline_integrity tests.test_delegated_record_census` exits 0; a `cd`- and `timeout`-wrapped ledger record is admitted, and a narrowed record, a table-only row and a record at another commit are each refused.
- [ ] **The prose parse is gone.** reading: `python3 -c "import ast,pathlib as P;t=ast.parse(P.Path('tools/workflow_codex.py').read_text(encoding='utf-8'));print(sorted(f.name for f in ast.walk(t) if isinstance(f,ast.FunctionDef) and f.name=='_corpus_sweep_run'))"` prints `[]`; the planning base prints `['_corpus_sweep_run']`.
- [ ] **The with-run chain.** reading: `python3 -m unittest tests.test_with_run_chain_e2e.LegacyWithRunChainTests.test_with_run` exits 0; the integration owner runs `tests.test_with_run_chain_e2e_2.NewWithRunChainTests.test_with_run` alone as well.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/writer_checks.py tools/workflow_codex.py tests/test_delegated_record_census.py && python3 -m ruff check tools/writer_checks.py tools/workflow_codex.py tests/test_delegated_record_census.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- The integrator brief names one exact command for the corpus run, and a brief whose corpus line differs from `CORPUS_CHECK` fails a test.
- A ledger record whose working directory is not the workstream's worktree is refused.
- `_corpus_sweep_run`'s refusal of narrowing forms survives as the normalisation's (v166 `## Priced and kept`).

#### Test scenarios
- **Unit:** the normalisation maps `timeout 1800 python3 -m unittest tests.test_lightweight_contract` and `env TMPDIR=/x python3 -m unittest tests.test_lightweight_contract` to the corpus command and refuses `python3 -m unittest -k x tests.test_lightweight_contract`.
- **Integration:** the with-run chain's delegated sibling closes on a ledger record and is refused on a table-only row.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-19

### IMPL-10: every DeliveryFlowFixture cell runs in layout new — the lane's "builds both layouts" reasons become predicates the census checks, the three delivery-flow cells gain layout-new siblings, and `_mid_round_observation` compares folded identities

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — the delegated ledger and the layout seam
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_artifact_layout 11.1 s, tests.test_delivery_flow_e2e 126.9 s, tests.test_delivery_flow_e2e_4 85.1 s, tests.test_delivery_flow_e2e_6 38.2 s, tests.test_consumer_chain_e2e 212.4 s

#### Context

`tests/artifact_layout.py`'s `NOT_IN_LANE` gives `test_delivery_flow_e2e` and `test_delivery_flow_e2e_4` the reason `_SEAM_BUILDS_BOTH`, yet neither module, nor any subclass, sets `artifact_root = LAYOUT_NEW_ROOT`, and no `CHAIN_MATRIX` cell pairs them; `test_delivery_flow_e2e_6` is outside the census population because it imports no lifecycle reader. So 24 tests (20, 3 and 1) never run in layout new, and one is red there: `test_mid_round_observation_under_another_phase_label` compares the folded `docs/impl-guides/…#IMPL-1` `resume` returns with the physical guide path (v166 R-D3b). `G-421-Q3` keeps the lane at eleven modules; this row asks only that a cell said to build both layouts builds both.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-06` — Read how: `python3 -c "import ast,sys,pathlib as P;sys.path.insert(0,'.');from tests.test_consumer_chain_e2e import CHAIN_MATRIX as M;X={(c.module.rpartition('.')[2],c.test.partition('.')[0]) for c in M};C=[(p,c) for p in sorted(P.Path('tests').glob('*.py')) for c in ast.parse(p.read_text(encoding='utf-8')).body if isinstance(c,ast.ClassDef)];B={c.name:{ast.unparse(b).rpartition('.')[2] for b in c.bases} for p,c in C};N={c.name for p,c in C if any(isinstance(n,ast.Assign) and any(getattr(t,'id','')=='artifact_root' for t in n.targets) and 'LAYOUT_NEW_ROOT' in ast.unparse(n.value) for n in c.body)};K={c.name for p,c in C if any(isinstance(f,ast.FunctionDef) and f.name.startswith('test_') for f in c.body)};F=lambda s:s if not (g:={k for k,v in B.items() if v & s}-s) else F(s.union(g));[print(f'{p.as_posix()}:{c.lineno}') for p,c in C if 'DeliveryFlowFixture' in B[c.name] and (p.stem,c.name) not in X and not (F({c.name}) & N) and bool(F({c.name}) & K)]"` — from the toolkit root. proxy: a class whose bases name `DeliveryFlowFixture`, named by no `CHAIN_MATRIX` cell, whose family by class name holds a test method and no `artifact_root` assignment naming `LAYOUT_NEW_ROOT`; negative control: `ctl` with `class NewDeliveryFlowE2ETests(DeliveryFlowE2ETests)` setting `artifact_root = LAYOUT_NEW_ROOT` appended to `tests/test_delivery_flow_e2e.py` (R-N) → `tests/test_delivery_flow_e2e.py:2866` gone, the other two printed

Value at emission: 3 instances: `tests/test_delivery_flow_e2e.py:2866`, `tests/test_delivery_flow_e2e_4.py:12`, `tests/test_delivery_flow_e2e_6.py:8`; target: 0

`tests/test_delivery_flow_e2e.py` — From the repository root run `python3 -c "import os,subprocess as S,sys;r=S.run([sys.executable,'-m','unittest','tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_mid_round_observation_under_another_phase_label'],env={**os.environ,'PLUMBRULE_TEST_ARTIFACT_LAYOUT':'new'},capture_output=True,text=True);print(r.returncode,r.stderr.strip().splitlines()[-1])"`. Lead L10 prints the exit status and last summary line of the one layout-new red test (R-D3b). Exact reading of unittest's own summary; negative control: the same test without the layout selector prints `0 OK` at the base.

Re-run at the planning base, the source cell prints its three lines and L10 prints `1 FAILED (failures=1)`, each exit 0 (`plan/runs/base-CR-06.out`, `plan/runs/lead-10.out`).

#### What to do

1. In `tests/artifact_layout.py`, `_SEAM_BUILDS_BOTH` and `_BUILDS_NEW_ITSELF` become predicates the census checks: a module placed with either needs a layout-new sibling class (`artifact_root = LAYOUT_NEW_ROOT`) or a `CHAIN_MATRIX` pairing, and the population follows `DeliveryFlowFixture` inheritance, so a fixture subclass in a module that imports no lifecycle reader is read too. `NOT_IN_LANE`'s keys and `LANE` stay as they are (`G-421-Q3`).
2. In `tests/test_artifact_layout.py`, v166 `CR-06`'s sweep as a test and as `class_history_sites(root)`, with one `CLASS_HISTORY_SEEDS` row: the base, paths `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_4.py` and `tests/test_delivery_flow_e2e_6.py`, sites `tests/test_delivery_flow_e2e.py:2866`, `tests/test_delivery_flow_e2e_4.py:12` and `tests/test_delivery_flow_e2e_6.py:8`.
3. Give `DeliveryFlowE2ETests`, `DeliveryFlowSlowE2ETests` and `DeliveryFlowObservationE2ETests` each a layout-new sibling subclass in its own module (`tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_4.py`, `tests/test_delivery_flow_e2e_6.py`).
4. `_mid_round_observation` (`tests/test_delivery_flow_e2e.py`, line 2751) compares `identity()` on both sides, so the folded `resume` row and the physical guide path agree in layout new.
5. A layout-new red the siblings reveal that comes from a test's own path spelling is repaired with `identity()`; one that is a product defect stops this card `blocked`, naming the test (contingency 2).

Reuse: `grep -n "^_SEAM_BUILDS_BOTH" tests/artifact_layout.py` → hit, line 191; `grep -n "def unplaced_modules" tests/artifact_layout.py` → hit, line 423; `grep -n "def _mid_round_observation" tests/test_delivery_flow_e2e.py` → hit, line 2751.

#### Scope
- Files: `tests/artifact_layout.py`, `tests/test_artifact_layout.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_4.py`, `tests/test_delivery_flow_e2e_6.py`
- New files: none
- Dependencies: none
- Class instances, all in this card's files: `tests/test_delivery_flow_e2e.py` (line 2866), `tests/test_delivery_flow_e2e_4.py` (line 12), `tests/test_delivery_flow_e2e_6.py` (line 8).
- Readers run by the integration owner, whole in the default layout (a writer's sandbox cannot run them; the siblings make both layouts run inside): `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_4`, `tests.test_delivery_flow_e2e_6`; and `tests.test_artifact_layout`, `tests.test_consumer_chain_e2e.ChainCensusTests`.
- Reach set, run by the integration owner before wave 2 (119 modules over `tests/artifact_layout.py`).

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,sys,pathlib as P;sys.path.insert(0,'.');from tests.test_consumer_chain_e2e import CHAIN_MATRIX as M;X={(c.module.rpartition('.')[2],c.test.partition('.')[0]) for c in M};C=[(p,c) for p in sorted(P.Path('tests').glob('*.py')) for c in ast.parse(p.read_text(encoding='utf-8')).body if isinstance(c,ast.ClassDef)];B={c.name:{ast.unparse(b).rpartition('.')[2] for b in c.bases} for p,c in C};N={c.name for p,c in C if any(isinstance(n,ast.Assign) and any(getattr(t,'id','')=='artifact_root' for t in n.targets) and 'LAYOUT_NEW_ROOT' in ast.unparse(n.value) for n in c.body)};K={c.name for p,c in C if any(isinstance(f,ast.FunctionDef) and f.name.startswith('test_') for f in c.body)};F=lambda s:s if not (g:={k for k,v in B.items() if v & s}-s) else F(s.union(g));[print(f'{p.as_posix()}:{c.lineno}') for p,c in C if 'DeliveryFlowFixture' in B[c.name] and (p.stem,c.name) not in X and not (F({c.name}) & N) and bool(F({c.name}) & K)]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints `tests/test_delivery_flow_e2e.py:2866`, `tests/test_delivery_flow_e2e_4.py:12` and `tests/test_delivery_flow_e2e_6.py:8`.
- [ ] **The red test.** reading: `python3 -c "import os,subprocess as S,sys;r=S.run([sys.executable,'-m','unittest','tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_mid_round_observation_under_another_phase_label'],env={**os.environ,'PLUMBRULE_TEST_ARTIFACT_LAYOUT':'new'},capture_output=True,text=True);print(r.returncode,r.stderr.strip().splitlines()[-1])"` prints `0 OK`; the planning base prints `1 FAILED (failures=1)`.
- [ ] **The siblings.** reading: `python3 -m unittest tests.test_delivery_flow_e2e tests.test_delivery_flow_e2e_4 tests.test_delivery_flow_e2e_6` exits 0, and each layout-new sibling subclasses its legacy class and defines no test of its own, so the run counts each legacy test twice (24 at the planning base: 20, 3 and 1).
- [ ] **The census.** reading: `python3 -m unittest tests.test_artifact_layout` exits 0, and a planted `_SEAM_BUILDS_BOTH` module with neither a sibling nor a pairing is reported.
- [ ] **Placement.** reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tests.artifact_layout import unplaced_modules,LANE;print(unplaced_modules(P.Path('.')),len(LANE))"` prints `[] 11`.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tests/artifact_layout.py tests/test_artifact_layout.py tests/test_delivery_flow_e2e.py tests/test_delivery_flow_e2e_4.py tests/test_delivery_flow_e2e_6.py && python3 -m ruff check tests/artifact_layout.py tests/test_artifact_layout.py tests/test_delivery_flow_e2e.py tests/test_delivery_flow_e2e_4.py tests/test_delivery_flow_e2e_6.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A module placed `_SEAM_BUILDS_BOTH` with neither a sibling nor a pairing is reported, and placing it `_OUTSIDE_THE_LANE` instead is the only other lawful route.
- The lane keeps its eleven modules: the placement reading prints `11`.

#### Test scenarios
- **Unit:** the predicate refuses a planted `_SEAM_BUILDS_BOTH` module with no sibling and admits it once a sibling sets `artifact_root = LAYOUT_NEW_ROOT`.
- **Integration:** `test_mid_round_observation_under_another_phase_label` passes in its legacy class and in its layout-new sibling.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: every Definition-of-Done bullet carries a reading or a `judgment:` mark — `report_preflight.dod_reading_errors` refuses a staged guide card's unmarked bullet in the staged guide gate, the template's four bullets are reworded in place at 47,997 B, and the fixture guides the gate stages comply

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-08`
**Severity/Priority:** ⚠️ med.
**Workstream:** H — the DoD reader
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_falsifiable_card_contract 5.2 s, tests.test_report_preflight 41.7 s, tests.test_foreign_repo_gate 28.9 s, tests.test_consumer_chain_e2e 212.4 s, tests.test_source_reports_admission_e2e 469.4 s, tests.test_replan_admission_e2e 219.9 s, tests.test_skill_payload_budget 0.3 s

#### Context

A card's Definition of Done is read bullet by bullet only by the verifier: the close runs each card's reading block, never its bullets, and the template's four bullets carry no reading. In the toolkit-repair round 1 all 17 non-final card readings printed nothing and exited 0, and five of those cards were `partial` at the verifier (`q6`). `G-449-D26-A` keeps the verifier as the control and adds the reading at the close; `impl-guide/SKILL.md` is 3 B under its 48,000 B target (v166 R-D5), so the rule arrives as a reader with the four bullets reworded in place (`G-449-D6-B`). Every Definition-of-Done bullet of this guide already carries the form (choice 3).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-08` — Read how: `python3 -c "import pathlib as P;L=P.Path('impl-guide/SKILL.md').read_text(encoding='utf-8').splitlines();s=L.index('#### Definition of Done');[print(f'impl-guide/SKILL.md:{i}') for i,l in enumerate(L[s+1:],s+2) if l.startswith('- [ ]') and chr(96) not in l and 'judgment' not in l and not any(x.startswith('#') for x in L[s+1:i-1])]"` — from the toolkit root. proxy: a `- [ ]` line of the first `#### Definition of Done` block of `impl-guide/SKILL.md` with no backtick and no word `judgment`; negative control: `ctl`, whose second bullet reads `- [ ] judgment: existing tests pass` (R-N) → `impl-guide/SKILL.md:490` gone, the other three printed

Value at emission: 4 instances: `impl-guide/SKILL.md:489`, `impl-guide/SKILL.md:490`, `impl-guide/SKILL.md:491`, `impl-guide/SKILL.md:492`; target: 0

`tools/report_preflight.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tools import report_preflight as r;f=getattr(r,'dod_reading_errors',None);print('absent' if f is None else f(open('docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md',encoding='utf-8').read()))"`. Lead L11 prints `absent` while the reader does not exist, and otherwise its defects over this guide, the round's own: the prospective reader's record. Exact reading of the reader's own result; negative control: the same reader over a copy of this guide with one bullet's `reading: ` removed names that card and that bullet.

Re-run at the planning base, the source cell prints `impl-guide/SKILL.md:489` to `:492` and L11 prints `absent`, each exit 0 (`plan/runs/base-CR-08.out`, `plan/runs/lead-11.out`).

#### What to do

1. In `tools/report_preflight.py`, beside `class_card_errors` (line 896): `dod_readings(guide_text)` lists each card's Definition-of-Done `reading:` commands in card order, and `dod_reading_errors(guide_text)` refuses each `- [ ]` bullet, read with its continuation lines, that holds neither `reading: ` followed by a backticked command nor `judgment:`, naming the card and the bullet. A command holding a backtick is fenced by a longer backtick run.
2. In `tests/test_falsifiable_card_contract.py`, a staged-artifact test beside `test_staged_guides_check_class_scope_and_missing_sources` (line 8277) runs `dod_reading_errors` on each staged guide: prospective, with no historical sweep.
3. In `impl-guide/SKILL.md`, reword the template's four bullets (lines 489 to 492) in place, so each holds `reading: ` and a backticked placeholder or `judgment:`; the file stays 47,997 B and no other line moves (contingency 1).
4. The fixture guides the staged gate reads carry the form: the target-IV replan guide of `tests/test_consumer_chain_e2e.py`, and the guides of `tests/test_source_reports_admission_e2e.py`, `tests/test_replan_admission_e2e.py` and `tests/test_foreign_repo_gate.py`.
5. In `tests/test_report_preflight.py`, the reader's unit tests, and the census `class_history_sites(root)` (the first Definition-of-Done block of `impl-guide/SKILL.md`'s template read by `dod_reading_errors`) with one `CLASS_HISTORY_SEEDS` row: the base, path `impl-guide/SKILL.md`, its sites the four template bullets (lines 489 to 492 at the base).
6. Run `dod_reading_errors` over this guide and record the result in the implementation report: `[]`.

Reuse: `grep -n "def class_card_errors" tools/report_preflight.py` → hit, line 896; `grep -n "def test_staged_guides_check_class_scope_and_missing_sources" tests/test_falsifiable_card_contract.py` → hit, line 8277; `grep -n "def guide_readings" tools/wave_driver.py` → hit, line 5912, the reading-block parser whose backtick rule the bullet parser follows.

#### Scope
- Files: `tools/report_preflight.py`, `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_report_preflight.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_source_reports_admission_e2e.py`, `tests/test_replan_admission_e2e.py`, `tests/test_foreign_repo_gate.py`
- New files: none
- Dependencies: none
- Pinned text: `Existing tests pass` `Local gate block passes`
- Class instances, all in this card's files: `impl-guide/SKILL.md` (lines 489 to 492).
- Readers run by name: `tests.test_falsifiable_card_contract`, `tests.test_report_preflight` in both layouts, `tests.test_lightweight_contract`, `tests.test_skill_payload_budget`, `tests.test_skill_behaviour`, and the modules that write guides with a Definition of Done: `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_runtime_execution_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_round_close`, `tests.test_measurement_corrections`, `tests.test_context_packet`, `tests.test_critical_paths`, `tests.test_report_kit`, `tests.test_source_field_census`, `tests.test_agy_routes`.
- Reach set, run by the integration owner before wave 2 (108 modules), among them `tests.test_source_reports_admission_e2e`, `tests.test_replan_admission_e2e`, `tests.test_admission_parity_e2e` and `tests.test_effect_attempt_context_chain_e2e`, each alone.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import pathlib as P;L=P.Path('impl-guide/SKILL.md').read_text(encoding='utf-8').splitlines();s=L.index('#### Definition of Done');[print(f'impl-guide/SKILL.md:{i}') for i,l in enumerate(L[s+1:],s+2) if l.startswith('- [ ]') and chr(96) not in l and 'judgment' not in l and not any(x.startswith('#') for x in L[s+1:i-1])]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints `impl-guide/SKILL.md:489`, `impl-guide/SKILL.md:490`, `impl-guide/SKILL.md:491` and `impl-guide/SKILL.md:492`.
- [ ] **Byte-neutral.** reading: `wc -c < impl-guide/SKILL.md` prints `47997`.
- [ ] **This guide reads clean.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tools import report_preflight as r;f=getattr(r,'dod_reading_errors',None);print('absent' if f is None else f(open('docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md',encoding='utf-8').read()))"` prints `[]` at the round's result commit; the planning base prints `absent`.
- [ ] **The gate.** reading: `python3 -m unittest tests.test_falsifiable_card_contract tests.test_report_preflight` exits 0; with a staged synthetic guide whose one bullet is unmarked, the staged test names that card and that bullet.
- [ ] **Fixture guides.** reading: `python3 -m unittest tests.test_foreign_repo_gate tests.test_consumer_chain_e2e.LayoutNewChainTests.test_target_iv_replan` exits 0; the integration owner runs `tests.test_source_reports_admission_e2e` and `tests.test_replan_admission_e2e` whole.
- [ ] **Budget.** reading: `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/report_preflight.py tests/test_report_preflight.py tests/test_falsifiable_card_contract.py && python3 -m ruff check tools/report_preflight.py tests/test_report_preflight.py tests/test_falsifiable_card_contract.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A bullet whose command wraps onto a continuation line is read with that line.
- A `judgment:` bullet adds no command to `dod_readings`.
- A guide committed before the reader's boundary is never swept: the reader reads the staged guide only.

#### Test scenarios
- **Unit:** over one card whose three bullets carry a `reading:` command, a `judgment:` mark and neither, `dod_reading_errors` names the third bullet only, and `dod_readings` returns the one command.
- **Integration:** the target-IV replan chain's staged replan guide is admitted with marked bullets and refused with one unmarked.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-18, IMPL-20

### IMPL-12: the protected owner returns the artifact path it preflighted — `VERIFY_PUBLICATION`, `OUTCOME_PUBLICATION` and `_agy_publication` ask for it beside path, bytes and SHA-256, and the host stages the draft only at that path

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-11`
**Severity/Priority:** 💡 low
**Workstream:** I — the wave driver
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_wave_driver_2 222.2 s, tests.test_report_preflight 41.7 s, tests.test_agy_routes 31.1 s, tests.test_launch_outcome_routes 24.5 s, tests.test_agy_delivery_e2e 332.3 s, tests.test_publication_census unmeasured

#### Context

`VERIFY_PUBLICATION` and `OUTCOME_PUBLICATION` tell a protected owner to preflight its draft with `round_close.py preflight --role … --staged-gate`, whose `--artifact-path` is required, and to return only the draft's path, byte count and SHA-256. No tracked file writes or reads the committed path, so the orchestrator names it a second time by hand: in `launch-outcome-22` the coordinator's commit step wrote `draft/artifact-path.txt` and read it back (v166 R-D7). A path that differs from the one the owner preflighted is caught only by the staged gate after the copy. v156 `CR-01` keeps report text out of the return, and stays.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-11` — Read how: `python3 -c "import ast,pathlib as P;p='tools/wave_driver.py';[print(f'{p}:{n.lineno}') for n in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(n,ast.Assign) and any(getattr(t,'id','').endswith('_PUBLICATION') for t in n.targets) and isinstance(n.value,ast.Constant) and 'artifact' not in n.value.value]"` — from the toolkit root. proxy: a top-level `*_PUBLICATION` string constant of `tools/wave_driver.py` without the word `artifact`; negative control: `ctl`, whose `OUTCOME_PUBLICATION` asks for the artifact path the owner preflighted (R-N) → only `tools/wave_driver.py:199`

Value at emission: 2 instances: `tools/wave_driver.py:199`, `tools/wave_driver.py:207`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, it prints `tools/wave_driver.py:199` and `tools/wave_driver.py:207`, exit 0 (`plan/runs/base-CR-11.out`).

#### What to do

1. In `tools/wave_driver.py`, `VERIFY_PUBLICATION` (line 199), `OUTCOME_PUBLICATION` (line 207) and `_agy_publication` (line 235) ask the owner to return the `--artifact-path` its preflight named, beside the draft's path, byte count and SHA-256, and to record it beside its draft. The substrings `tests/test_report_preflight.py` reads (`TMPDIR set to verifier_scratch`, `TMPDIR set to outcome_scratch`, and the role and preflight phrases) keep their bytes.
2. One host-side reader in the same module returns the path to stage for a returned draft: the recorded artifact path, refused by name when it is absent, outside the target's lifecycle roots, or a path the draft fails `round_close.py preflight --role <role>` at. The agy `--collect` result carries it as `artifact_path`. No subcommand is added (`## Open at planning`).
3. Create `tests/test_publication_census.py`: v166 `CR-11`'s sweep as a contract test and as `class_history_sites(root)`, with one `CLASS_HISTORY_SEEDS` row: the base, path `tools/wave_driver.py`, sites `tools/wave_driver.py:199` and `tools/wave_driver.py:207`.
4. Cover the reader in `tests/test_wave_driver_2.py`: a draft with its recorded path is admitted and that path named; an absent path, a path outside the roots and a path the draft fails preflight at are each refused by name.

Reuse: `grep -n "^VERIFY_PUBLICATION" tools/wave_driver.py` → hit, line 199; `grep -n "def _agy_publication" tools/wave_driver.py` → hit, line 235; `grep -n "def bind_agy_admission" tools/wave_driver.py` → hit, line 8463.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: `tests/test_publication_census.py`
- Dependencies: none
- Class instances, all in this card's files: `tools/wave_driver.py` (lines 199 and 207).
- Readers run by name: `tests.test_wave_driver_2` in both layouts, `tests.test_report_preflight`, `tests.test_agy_routes`, `tests.test_launch_outcome_routes`, `tests.test_publication_census`.
- Reach set, run by the integration owner before wave 2 (122 modules over `tools/wave_driver.py`), among them `tests.test_agy_delivery_e2e` alone.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;p='tools/wave_driver.py';[print(f'{p}:{n.lineno}') for n in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(n,ast.Assign) and any(getattr(t,'id','').endswith('_PUBLICATION') for t in n.targets) and isinstance(n.value,ast.Constant) and 'artifact' not in n.value.value]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints `tools/wave_driver.py:199` and `tools/wave_driver.py:207`.
- [ ] **The host reader.** reading: `python3 -m unittest tests.test_wave_driver_2 tests.test_publication_census tests.test_report_preflight tests.test_agy_routes tests.test_launch_outcome_routes` exits 0; the recorded path is admitted, and an absent path, a path outside the roots and a path the draft fails preflight at are each refused by name.
- [ ] **Both layouts.** reading: `env PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_wave_driver_2` exits 0.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/wave_driver.py tests/test_publication_census.py && python3 -m ruff check tools/wave_driver.py tests/test_publication_census.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A return whose artifact path differs from the one the draft passes preflight at is refused before any byte is staged.
- The return still never carries the report text (v156 `CR-01`).

#### Test scenarios
- **Unit:** the host reader over a draft whose recorded path names a `docs/audits/` outcome report returns that path; with no recorded path it refuses, naming the draft.
- **Integration:** an agy `--collect` over a retained collection returns `artifact_path` beside `bytes` and `sha256`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: one gap deriver — `round_evidence.round_gaps` builds every gap range of a round's collections for `launch-verify`, `launch-outcome` and `terminal`, and both `append_gap` closures and the second derivation go

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — the wave driver
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_wave_driver_2 222.2 s, tests.test_round_evidence 129.4 s, tests.test_terminal_owner 204.4 s, tests.test_terminal_owner_2 97.5 s, tests.test_terminal_owner_3 149.3 s, tests.test_with_run_chain_e2e 115.2 s, tests.test_gap_census unmeasured

#### Context

`_collect_between_collections` (`launch-verify`) and `_outcome_collections_with_gaps` (`launch-outcome`, and `tools/terminal_owner.py` through it) each order a round's collections, read every base, keep their own `append_gap` closure and call `round_evidence.gap_collection`. v165 `CR-03`'s fix (`85604780`) changed both, and R1's repair (`cc60cce5`) changed both again, one `_receipt_covered_start` call in each (v166 R-C3); v157 `CR-01` unified the admission rule and kept two derivers.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-04` — Read how: `python3 -c "import ast,pathlib as P;[print(f'{p}:{f.lineno}') for p in sorted(map(str,P.Path('tools').glob('*.py'))) if p not in ('tools/round_evidence.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and 'gap_collection' in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` — from the toolkit root. proxy: a top-level function of a `tools/` module other than `tools/round_evidence.py` that calls a function named `gap_collection`; negative control: `ctl`, whose `_collect_between_collections` calls `round_evidence.round_gaps(` instead (R-N) → only `tools/wave_driver.py:9790`

Value at emission: 2 instances: `tools/wave_driver.py:5477`, `tools/wave_driver.py:9790`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, it prints `tools/wave_driver.py:5477` and `tools/wave_driver.py:9790`, exit 0 (`plan/runs/base-CR-04.out`).

#### What to do

1. In `tools/round_evidence.py`, beside `gap_collection` (line 6335), add `round_gaps(root, collections, head, admitted_acts)`, which builds every gap range of a round's collections: it orders them, reads every writer base a collection records, moves an inner range past receipt-covered spans as `_receipt_covered_start` does today, applies the one admission rule `_gap_commits_admitted` applies, and returns the ordered gap collections; the helpers it needs move into the owner.
2. In `tools/wave_driver.py`, `_collect_between_collections` (line 5477) and `_outcome_collections_with_gaps` (line 9790) call `round_evidence.round_gaps`; both `append_gap` closures and the second derivation go. `tools/terminal_owner.py` reaches the owner through `_outcome_collections_with_gaps` or directly.
3. Create `tests/test_gap_census.py`: v166 `CR-04`'s sweep as a test and as `class_history_sites(root)`, with two `CLASS_HISTORY_SEEDS` rows: commit `8ddb7818c3601f1a1c1b0af4481942dd7591798c` (`cc60cce5^`), path `tools/wave_driver.py`, sites `tools/wave_driver.py:5438` and `tools/wave_driver.py:9750`; and the base, the same path, sites `tools/wave_driver.py:5477` and `tools/wave_driver.py:9790`. `round_gaps`' unit tests live beside them.
4. The gap tests of `tests/test_wave_driver_2.py` pass unchanged: R1's writer-recovery span, the inner-range rule, and an unadmitted range still refused.

Reuse: `grep -n "def gap_collection" tools/round_evidence.py` → hit, line 6335; `grep -n "def _receipt_covered_start" tools/wave_driver.py` → hit, line 5407; `grep -n "def _gap_commits_admitted" tools/wave_driver.py` → hit, line 9683; `grep -n "def _collection_bases" tools/wave_driver.py` → hit, line 5342.

#### Scope
- Files: `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/terminal_owner.py`, `tests/test_wave_driver_2.py`
- New files: `tests/test_gap_census.py`
- Dependencies: none
- Class instances, all in this card's files: `tools/wave_driver.py` (lines 5477 and 9790).
- Readers run by name: `tests.test_gap_census`, `tests.test_wave_driver_2` and `tests.test_round_evidence` in both layouts.
- Reach set, run by the integration owner before wave 2 (122 modules over `tools/wave_driver.py`, 120 over `tools/round_evidence.py`), among them `tests.test_terminal_owner`, `tests.test_terminal_owner_2`, `tests.test_terminal_owner_3`, and `tests.test_with_run_chain_e2e` and `tests.test_with_run_chain_e2e_2`, each alone.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;[print(f'{p}:{f.lineno}') for p in sorted(map(str,P.Path('tools').glob('*.py'))) if p not in ('tools/round_evidence.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and 'gap_collection' in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints `tools/wave_driver.py:5477` and `tools/wave_driver.py:9790`.
- [ ] **One deriver.** reading: `python3 -m unittest tests.test_gap_census tests.test_wave_driver_2` exits 0, with the existing gap tests unchanged.
- [ ] **Both layouts.** reading: `python3 -m unittest tests.test_round_evidence && env PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_wave_driver_2 tests.test_round_evidence` exits 0.
- [ ] **Terminal.** reading: `python3 -m unittest tests.test_terminal_owner` exits 0; the integration owner runs `tests.test_terminal_owner_2` and `tests.test_terminal_owner_3` too.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/round_evidence.py tools/wave_driver.py tools/terminal_owner.py tests/test_gap_census.py && python3 -m ruff check tools/round_evidence.py tools/wave_driver.py tools/terminal_owner.py tests/test_gap_census.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A round whose collections each record one writer base yields the same gaps as at the base.
- An unadmitted inner range stays refused at `launch-verify` and at `launch-outcome`, by the one rule.

#### Test scenarios
- **Unit:** `round_gaps` over two collections, the second recording two writer bases, returns the inner range once and moves it past a receipt-covered span.
- **Integration:** the with-run chain reaches `terminal` through both launches over one deriver.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-19

### IMPL-14: a writer whose change alters refusal or message text runs every module that spells it, whole and in both layouts — `writer_test_scope` selects through `gate_depth.test_reach` with the agent's cards' pinned messages (`G-449-D18`)

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — the wave driver
**Wave:** 2
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_wave_driver 123.7 s, tests.test_runtime_execution_contract 8.0 s, tests.test_lightweight_contract 13.2 s

#### Context

`writer_test_scope` (line 994) lists the agent's owned `tests/*.py` paths, the same list for both layouts. v164 `CR-05`'s fix moved the tests that pin a changed text into the guide's Scope by hand; `G-449-D18-A` asks the writer whose change alters refusal or message text to run, whole and in both layouts, every module its scope census names. IMPL-7 gives the reach owner a by-text channel; this card routes the writer's selection through it. Its card tier is `standard`, and it runs in Agent 10, which resolves to `high` for IMPL-15.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-03` — Read how: `python3 -c "import ast,pathlib as P;S={'tools/wave_driver.py':('writer_test_scope','close_round_plan'),'tools/lifecycle_gate_dispatch.py':('targeted_gate',)};[print(f'{p}:{f.lineno}') for p,N in S.items() for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and f.name in N and 'test_reach' not in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` — from the toolkit root. proxy: one of the three named functions none of whose calls is named `test_reach`; negative control: `ctl`, whose `writer_test_scope` calls `gate_depth.test_reach(agent.files)` (R-N) → `tools/wave_driver.py:994` gone, the other two printed

Value at emission: 3 instances: `tools/wave_driver.py:994`, `tools/wave_driver.py:6833`, `tools/lifecycle_gate_dispatch.py:1838`; target: 0

The two lines above are the source cell and its value, verbatim; this card moves its `writer_test_scope` line. Re-run at the planning base, it prints its three lines, exit 0 (`plan/runs/base-CR-03.out`).

#### What to do

1. In `tools/wave_driver.py`, `writer_test_scope` (line 994) selects the agent's owned test modules plus `gate_depth.test_reach(root, (), messages)`, where `messages` are the agent's cards' `- Pinned text:` spans read from the guide, each half for its own layout. The `selection` and `whole_tree_owner` fields keep their names and values, which `tests/test_wave_driver.py` pins.
2. In `references/execution-cost-controls.md`, the writer-scope sentence (near line 210) gains `D18`'s exception in one sentence: a message-text change runs every module that spells the message, whole and in both layouts.
3. Cover it in `tests/test_wave_driver.py`: an agent whose card pins a message an unowned module spells gets that module in both layout lists; an agent with no pinned text gets exactly its owned modules, as at the base.

Reuse: `grep -n "def writer_test_scope" tools/wave_driver.py` → hit, line 994; `gate_depth.test_reach`, IMPL-7's owner.

#### Scope
- Files: `tools/wave_driver.py`, `references/execution-cost-controls.md`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none
- Class instances: `tools/wave_driver.py` (line 994 this card's, line 6833 IMPL-15's) and `tools/lifecycle_gate_dispatch.py` (line 1838, IMPL-7's).
- Readers run by name: `tests.test_wave_driver` in both layouts, `tests.test_runtime_execution_contract` (the writer-scope readers), `tests.test_lightweight_contract` (the reference corpus).
- Reach set, run by the integration owner before wave 3 (122 modules over `tools/wave_driver.py`).

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;S={'tools/wave_driver.py':('writer_test_scope','close_round_plan'),'tools/lifecycle_gate_dispatch.py':('targeted_gate',)};[print(f'{p}:{f.lineno}') for p,N in S.items() for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and f.name in N and 'test_reach' not in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` prints nothing at the round's result commit, exit 0 (target 0), once IMPL-15 has integrated; the planning base prints three lines.
- [ ] **The writer's scope.** reading: `python3 -m unittest tests.test_wave_driver` exits 0, and the pinned-message case lists the unowned module in both layouts while the no-pin case lists exactly the owned modules.
- [ ] **Both layouts.** reading: `env PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_wave_driver` exits 0.
- [ ] **Readers pass.** reading: `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract` exits 0.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/wave_driver.py tests/test_wave_driver.py && python3 -m ruff check tools/wave_driver.py tests/test_wave_driver.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- An agent whose cards pin no text gets the base's selection, byte for byte.
- A pinned message no module spells adds nothing.

#### Test scenarios
- **Unit:** as in step 3, both directions.
- **Integration:** a prepared brief's `Test scope` names the pinning module in both layouts.

#### Dependencies
- Blocked by: IMPL-7
- Blocks: IMPL-21

### IMPL-15: each non-final wave close runs the wave diff's reach set in both layouts, ruff and mypy over the diff, and that wave's card readings, refusing a red reached module and admitting no next wave; a wave the plan marks `cross-module` also runs the full gate (`G-449-D10-B`, `D22`)

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — the wave driver
**Wave:** 2
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_wave_driver 123.7 s, tests.test_wave_driver_2 222.2 s, tests.test_wave_driver_routes 20.8 s, tests.test_delivery_flow_e2e 126.9 s, tests.test_admission_parity_census 0.7 s, tests.test_reach_census unmeasured

#### Context

`close_round_plan` returns `['retain', 'close']` for a non-final close: no test, reading, layout or lint step (v166 R-C5a). R1, an IMPL-4 change of the v165 round that reddened `tests.test_delivery_flow_e2e` outside its writer's modules, was found a wave late and repaired serially; `q6` prices such integration repairs at up to 2 h 06 min each. `G-449-D10-B` runs each wave close's reach set and card readings and keeps the full gate for `--final` and for waves the plan marks cross-module; `D22` adds both layouts and ruff and mypy. `close-round` is an admission point the parity census classes `parity`, which is why this card is `high`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-03` — Read how: `python3 -c "import ast,pathlib as P;S={'tools/wave_driver.py':('writer_test_scope','close_round_plan'),'tools/lifecycle_gate_dispatch.py':('targeted_gate',)};[print(f'{p}:{f.lineno}') for p,N in S.items() for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and f.name in N and 'test_reach' not in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` — from the toolkit root. proxy: one of the three named functions none of whose calls is named `test_reach`; negative control: `ctl`, whose `writer_test_scope` calls `gate_depth.test_reach(agent.files)` (R-N) → `tools/wave_driver.py:994` gone, the other two printed

Value at emission: 3 instances: `tools/wave_driver.py:994`, `tools/wave_driver.py:6833`, `tools/lifecycle_gate_dispatch.py:1838`; target: 0

The two lines above are the source cell and its value, verbatim; this card moves its `close_round_plan` line, the last of the three. Re-run at the planning base, it prints its three lines, exit 0 (`plan/runs/base-CR-03.out`).

#### What to do

1. In `tools/wave_driver.py`, `close_round_plan` (line 6833) derives a non-final close's checks through `gate_depth.test_reach` over the wave diff (the wave's base to its integrated head): one reach step per layout half, one lint step (`ruff format --check`, `ruff check` and `mypy` over the diff's Python paths), and one readings step for that wave's cards through `final_readings`. The final close keeps its steps and their order.
2. A red reached module refuses the close, naming the module and its layout, and the handover's next step is the repair, never the next wave's `prepare`.
3. The reach and lint steps apply where the target tree carries this toolkit's test-depth owner, `tools/gate_depth.py`: this repository, and a fixture built to mirror it. Elsewhere the close records the reach step as not applicable with that reason and runs the wave's readings; a target's own commands stay inert without the per-invocation opt-in.
4. A wave whose heading in the guide's execution plan carries the word `cross-module` also runs the full gate at its non-final close. State the rule beside the wave-close costs in `references/execution-cost-controls.md`; `impl-guide/SKILL.md` stays 47,997 B.
5. Create `tests/test_reach_census.py`: v166 `CR-03`'s sweep as a test and as `class_history_sites(root)`, with two `CLASS_HISTORY_SEEDS` rows: commit `28a3f298516986cce3fdd454847f4a46dfc0dc46` (`85604780^`), paths `tools/wave_driver.py` and `tools/lifecycle_gate_dispatch.py`, sites `tools/wave_driver.py:994`, `tools/wave_driver.py:6736` and `tools/lifecycle_gate_dispatch.py:1838`; and the base, the same paths, sites `tools/wave_driver.py:994`, `tools/wave_driver.py:6833` and `tools/lifecycle_gate_dispatch.py:1838`. Beside them, R1's own selection: `test_reach` over the paths `85604780` changed holds `tests.test_delivery_flow_e2e` in its `default` half.
6. Cover it in `tests/test_wave_driver_2.py`: a mirror fixture's wave whose diff reddens a reached module of another agent's file is refused at its close naming it, and its repair is admitted; a `cross-module` wave runs the full gate; a consumer-shaped target keeps today's steps plus the readings step. The close-plan pins of `tests/test_delivery_flow_e2e.py` (near line 3585) move with the new steps.

Reuse: `grep -n "def close_round_plan" tools/wave_driver.py` → hit, line 6833; `grep -n "^CLOSE_ROUND_FINAL_STEPS" tools/wave_driver.py` → hit, line 5086; `grep -n "def final_readings" tools/wave_driver.py` → hit, line 5970; `gate_depth.test_reach`, IMPL-7's owner.

#### Scope
- Files: `tools/wave_driver.py`, `references/execution-cost-controls.md`, `tests/test_wave_driver_2.py`, `tests/test_delivery_flow_e2e.py`
- New files: `tests/test_reach_census.py`
- Dependencies: none
- Class instances: `tools/wave_driver.py` (line 6833 this card's, line 994 IMPL-14's) and `tools/lifecycle_gate_dispatch.py` (line 1838, IMPL-7's).
- Readers run by name: `tests.test_wave_driver` and `tests.test_wave_driver_2` in both layouts, `tests.test_wave_driver_routes`, `tests.test_reach_census`, `tests.test_admission_parity_census`.
- Reach set, run by the integration owner before wave 3 (122 modules over `tools/wave_driver.py`), among them `tests.test_delivery_flow_e2e` and the `SELECTIVE` parity cells `tests.test_admission_parity_e2e.LegacySelectiveRepairTests` and `tests.test_admission_parity_e2e.NewSelectiveRepairTests`, which pin `close-round`.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;S={'tools/wave_driver.py':('writer_test_scope','close_round_plan'),'tools/lifecycle_gate_dispatch.py':('targeted_gate',)};[print(f'{p}:{f.lineno}') for p,N in S.items() for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and f.name in N and 'test_reach' not in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints `tools/wave_driver.py:994`, `tools/wave_driver.py:6833` and `tools/lifecycle_gate_dispatch.py:1838`.
- [ ] **The close refuses.** reading: `python3 -m unittest tests.test_wave_driver_2` exits 0; its new tests hold the refused red reached module named with its layout, the admitted repair, the `cross-module` full gate and the consumer-shaped close.
- [ ] **The census.** reading: `python3 -m unittest tests.test_reach_census` exits 0, and R1's selection holds `tests.test_delivery_flow_e2e`.
- [ ] **Parity.** reading: `python3 -m unittest tests.test_admission_parity_census tests.test_admission_parity_e2e.LegacySelectiveRepairTests tests.test_admission_parity_e2e.NewSelectiveRepairTests` exits 0.
- [ ] **Both layouts.** reading: `python3 -m unittest tests.test_wave_driver tests.test_wave_driver_2 && env PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_wave_driver tests.test_wave_driver_2` exits 0.
- [ ] **Delivery flow.** reading: `python3 -m unittest tests.test_delivery_flow_e2e` exits 0, run by the integration owner when the writer's sandbox cannot.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/wave_driver.py tests/test_reach_census.py && python3 -m ruff check tools/wave_driver.py tests/test_reach_census.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A non-final close whose wave diff reaches no test module runs no reach step, and its record says so.
- A wave whose heading lacks `cross-module` runs no full gate at a non-final close.
- The final close's steps and their order are unchanged.

#### Test scenarios
- **Unit:** `close_round_plan` for a non-final close over a diff of a mirror fixture's tool module returns the reach, lint and readings steps; for a consumer-shaped target, today's steps and the readings step.
- **Integration:** the `wave-close-reach` cells (IMPL-21) refuse the reddening wave and carry its repair to `terminal`.

#### Dependencies
- Blocked by: IMPL-7
- Blocks: IMPL-20, IMPL-21

### IMPL-16: the wave driver reads the attempt through its owner — `_unspent_reservation`, `_attempt_collections`, `_attempt_earlier_runs` and `_combined_round_cards` read no raw attempt key, a same-wave first pass is one of the attempt's runs, and the attempt-identity census counts a raw key read as unrouted

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — the wave driver
**Wave:** 2
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_attempt_identity_census 8.9 s, tests.test_wave_driver_2 222.2 s, tests.test_inner_redispatch 45.4 s, tests.test_attempt_identity_chain_e2e 227.5 s

#### Context

`_attempt_earlier_runs` takes another run only when `other["wave"] < wave`, so the final close of the v165 same-wave repair redispatch `c30-v165-w4c` read runs w1 to w3 and itself; IMPL-10 and IMPL-12 to IMPL-16, w4b's first pass, were missing, and so were their required readings and w4b's collection in the handover's `launch-verify` command (defect 6, R-D6). The attempt-identity census marks a function routed when its body names `attempt_identity`, so all eight readers of raw keys pass. IMPL-8 gave the owner its record forms and routed four; this card routes the wave driver's four and inverts the census. Its card tier is `standard`, and it runs in Agent 10, which resolves to `high` for IMPL-15.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-05` — Read how: `python3 -c "import ast,pathlib as P;K={'cards','wave','attempt_context','feedback','dispatch'};R=lambda n:(isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Constant) and n.slice.value in K) or (isinstance(n,ast.Call) and getattr(n.func,'attr','')=='get' and bool(n.args) and isinstance(n.args[0],ast.Constant) and n.args[0].value in K);[print(f'{p}:{f.lineno}') for p in sorted(map(str,[*P.Path('tools').glob('*.py'),*P.Path('references').glob('*.py')])) if p not in ('tools/attempt_identity.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and any(isinstance(n,ast.Name) and n.id=='attempt_identity' for n in ast.walk(f)) and any(R(n) for n in ast.walk(f))]"` — from the toolkit root. proxy: a top-level function outside `tools/attempt_identity.py` that names `attempt_identity` and subscripts or gets a constant key among cards, wave, attempt_context, feedback and dispatch; negative control: `ctl` with a planted `planted_same_wave` in `tools/wave_driver.py` that calls `attempt_identity.same_dispatch` and compares `other['wave']` (R-N) → 9 lines, the planted `tools/wave_driver.py:11573` among them

Value at emission: 8 instances: `tools/inner_redispatch.py:939`, `tools/inner_redispatch.py:1384`, `tools/inner_redispatch.py:1874`, `tools/report_kit.py:337`, `tools/wave_driver.py:572`, `tools/wave_driver.py:6254`, `tools/wave_driver.py:6318`, `tools/wave_driver.py:6473`; target: 0

`tools/wave_driver.py` — From the repository root run `python3 -c "import json,sys,pathlib as P;sys.path.insert(0,'.');from tools import wave_driver as w;R=P.Path('/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex');d=json.loads((R/'c30-v165-w4c'/'launch-input.json').read_text(encoding='utf-8'));g=P.Path(d['guide']).read_text(encoding='utf-8');print(sorted(r for r,_o,_p in w._attempt_earlier_runs(R,'c30-v165-w4c',d['wave'],d,g,())))"`. Lead L16 prints the earlier runs `_attempt_earlier_runs` reads for the retained repair redispatch `c30-v165-w4c` (defect 6, R-D6), over committed and retained bytes. Exact reading of the function's own result; negative control: `c30-v165-iv-w1`, a run of another guide's attempt, is never in it.

Re-run at the planning base, the source cell prints its eight lines and L16 prints `['c30-v165-w1', 'c30-v165-w2', 'c30-v165-w3']`, each exit 0 (`plan/runs/base-CR-05.out`, `plan/runs/lead-16.out`).

#### What to do

1. In `tools/wave_driver.py`, `_unspent_reservation` (line 572), `_attempt_collections` (line 6254), `_attempt_earlier_runs` (line 6318) and `_combined_round_cards` (line 6473) read the attempt only through IMPL-8's forms. `_attempt_earlier_runs` reads every run of the attempt, a same-wave first pass included, so a repair redispatch's final close reads the first pass's cards, required readings and collection, and its handover's `launch-verify` names it. Keep `_attempt_earlier_runs(records_root, run_id, wave, declared, guide_text, collections)` callable as L16 calls it.
2. In `tests/test_attempt_identity_census.py`, invert the census: beside today's rule, a function that names `attempt_identity` and subscripts or `.get`s `cards`, `wave`, `attempt_context`, `feedback` or `dispatch` of a record is unrouted. Keep `attempt_identity_census(root)`'s name and signature, because `CR-01`'s reading calls it. Declare `class_history_sites(root)` and two `CLASS_HISTORY_SEEDS` rows: commit `e7db19a52a66522e6f2baef7fec4e94311e8c781` (`60edd621^`), path `tools/report_kit.py`, its site `generate` in `tools/report_kit.py`; and the base, paths `tools/inner_redispatch.py`, `tools/report_kit.py` and `tools/wave_driver.py`, the eight sites.
3. Cover it in `tests/test_wave_driver_2.py`: a same-wave repair redispatch's final close reads the first pass's cards and collection; a run of another attempt context in the same wave is not read.

Reuse: IMPL-8's record forms in `tools/attempt_identity.py`; `grep -n "def _attempt_earlier_runs" tools/wave_driver.py` → hit, line 6318; `grep -n "def _owner_sites" tests/test_attempt_identity_census.py` → hit, line 262.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_attempt_identity_census.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none
- Class instances: `tools/wave_driver.py` (lines 572, 6254, 6318 and 6473), this card's; `tools/inner_redispatch.py` and `tools/report_kit.py`, routed by IMPL-8.
- Readers run by name: `tests.test_attempt_identity_census`, `tests.test_wave_driver_2` in both layouts, `tests.test_inner_redispatch`.
- Reach set, run by the integration owner before wave 3 (122 modules over `tools/wave_driver.py`), among them `tests.test_attempt_identity_chain_e2e` and `tests.test_attempt_identity_chain_e2e_2`, each alone.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;K={'cards','wave','attempt_context','feedback','dispatch'};R=lambda n:(isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Constant) and n.slice.value in K) or (isinstance(n,ast.Call) and getattr(n.func,'attr','')=='get' and bool(n.args) and isinstance(n.args[0],ast.Constant) and n.args[0].value in K);[print(f'{p}:{f.lineno}') for p in sorted(map(str,[*P.Path('tools').glob('*.py'),*P.Path('references').glob('*.py')])) if p not in ('tools/attempt_identity.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and any(isinstance(n,ast.Name) and n.id=='attempt_identity' for n in ast.walk(f)) and any(R(n) for n in ast.walk(f))]"` prints nothing at the round's result commit, exit 0 (target 0); the planning base prints its eight lines.
- [ ] **The first pass.** reading: `python3 -c "import json,sys,pathlib as P;sys.path.insert(0,'.');from tools import wave_driver as w;R=P.Path('/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex');d=json.loads((R/'c30-v165-w4c'/'launch-input.json').read_text(encoding='utf-8'));g=P.Path(d['guide']).read_text(encoding='utf-8');print(sorted(r for r,_o,_p in w._attempt_earlier_runs(R,'c30-v165-w4c',d['wave'],d,g,())))"` prints `['c30-v165-w1', 'c30-v165-w2', 'c30-v165-w3', 'c30-v165-w4b']`; the planning base prints the first three only.
- [ ] **The census.** reading: `python3 -m unittest tests.test_attempt_identity_census` exits 0, and a planted function that names the owner and reads `other['wave']` is reported.
- [ ] **The seed.** reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;T=(('tests/test_refusal_route_census.py','082e3cb6',('tools/round_close.py','tools/observation_correction.py','tests/refusal_routes_round_close.py'),'test_refusal_route_census','len(t.refusal_route_census(P.Path(chr(46))))'),('tests/test_attempt_identity_census.py','60edd621',('tools/report_kit.py',),'test_attempt_identity_census','len(t.attempt_identity_census(P.Path(chr(46))))'),('tests/test_admission_parity_census.py','cc60cce5',('tools/round_evidence.py','tools/wave_driver.py','tools/round_close.py'),'test_admission_parity_census','len(t.derived_entry_points()^set(t.ADMISSION_POINTS))'));A=S.run(['git','archive','HEAD','tools','references','tests','version.txt'],capture_output=True,check=True).stdout;R=lambda c,f,ps,m,x:(d:=tempfile.mkdtemp(),S.run(['tar','-x','-C',d],input=A,check=True),[P.Path(d,p).write_bytes(S.run(['git','show',f+'^:'+p],capture_output=True,check=True).stdout) for p in ps],S.run([sys.executable,'-c','import sys,pathlib as P;sys.path.insert(0,chr(46));from tests import '+m+' as t;print('+x+')'],cwd=d,capture_output=True,text=True).stdout.strip()=='0' and print(c));[R(*s) for s in T]"` prints no `tests/test_attempt_identity_census.py` line at the round's result commit; the planning base prints it.
- [ ] **Both layouts.** reading: `python3 -m unittest tests.test_wave_driver_2 && env PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_wave_driver_2` exits 0.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/wave_driver.py tests/test_attempt_identity_census.py && python3 -m ruff check tools/wave_driver.py tests/test_attempt_identity_census.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- The current run is never one of its own earlier runs.
- A run of the same wave under another attempt context is not read.

#### Test scenarios
- **Unit:** the attempt's runs for a w4c-shaped redispatch hold its w4b first pass.
- **Integration:** the `same-wave-redispatch` cells (IMPL-22) carry the redispatch's final close to `terminal` with the first pass read.

#### Dependencies
- Blocked by: IMPL-8
- Blocks: IMPL-22

### IMPL-17: the consumer's plain `resume` runs to `terminal` — the `global-gate-floor` cells, legacy and new, gain plain `resume` steps: refused before the act naming the operator act route, refused after it naming `resume … --global-gate-resumption <act>`, and the named route carried to `cycle_complete` and `terminal`

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** J — the chain cells
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_global_gate_floor_chain_e2e 227.2 s, tests.test_global_gate_floor_chain_e2e_2 227.3 s, tests.test_consumer_chain_e2e 212.4 s

#### Context

`G-435-Q1` (D1-A), `G-444-D6` and `toolkit-repair` step 6 require the fix to carry a cell that drives the consumer's shape to `cycle_complete` and `terminal` in both layouts, the refused variant as negative control and no `NO_CHAIN_SHAPE` exemption. The consumer's shape is defect 1: a `GLOBAL_GATE`-blocked round with a committed act, resumed by a plain `resume` that names no route. The existing `global-gate-floor` pair already blocks at `GLOBAL_GATE` and commits a `global-gate-resumption-v1` act (choice 7).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-02` — Read how: `python3 -c "import ast,pathlib as P;F=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');[print(f'{p}:{n.lineno}') for p in F for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Raise) and n.exc is not None and '.render()' in (s:=ast.unparse(n.exc)) and 'next_step()' in s]"` — from the toolkit root. proxy: a raise in the seven census files whose exception source contains `.render()` and a bare `next_step()` call; negative control: the scratch clone `ctl`, whose `:8640` raise calls `next_step(blocked.route)` (R-N) → `tools/round_close.py:8640` gone, `:2958` and `:8567` printed

Value at emission: 3 instances: `tools/round_close.py:2958`, `tools/round_close.py:8567`, `tools/round_close.py:8640`; target: 0

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-02'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"`. Lead M17 prints, for `CR-02`, the layouts of the `CHAIN_MATRIX` cells ending at `terminal` whose provenance names it, then whether `NO_CHAIN_SHAPE` and `NO_CHAIN_SHAPE_REPORTS` name the same reports, then `NO_CHAIN_SHAPE`'s size. Exact reading of the matrix's own values; negative control: the same command over `docs/audits/pragmatic-review-report-v165.md#CR-01` prints `['legacy', 'new']` for it at the base.

Re-run at the planning base, the source cell prints its three lines and M17 prints `[('CR-02', [])] True 10`, each exit 0 (`plan/runs/lead-M17.out`).

#### What to do

1. In `tests/test_global_gate_floor_chain_e2e.py`, whose cell class `tests/test_global_gate_floor_chain_e2e_2.py` subclasses for layout new, add plain `resume` steps: after the `GLOBAL_GATE` stop and before the act is committed, plain `resume` refuses naming the operator act route, with the ledger byte-unchanged (the negative control); after the act is committed, plain `resume` refuses naming the exact `resume … --global-gate-resumption <act ref>`, and the chain runs exactly the command that tail names, then continues to `cycle_complete` and `terminal` as today.
2. In `tests/test_consumer_chain_e2e.py`, both `global-gate-floor` cells' provenance gains `identity("docs/audits/pragmatic-review-report-v166.md#CR-02")`; their steps still end at `terminal`, and `NO_CHAIN_SHAPE` keeps its ten keys.

Reuse: `grep -n "class GlobalGateFloorChainCell" tests/test_global_gate_floor_chain_e2e.py` → hit, line 41; the plain-`resume` tail IMPL-1 composes.

#### Scope
- Files: `tests/test_global_gate_floor_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`
- New files: none
- Dependencies: none
- Class instances the cells drive, read and never changed here: `tools/round_close.py`
- Readers run by the integration owner, each chain test alone in its own process: `tests.test_global_gate_floor_chain_e2e.LegacyGlobalGateFloorChainTests.test_global_gate_floor`, `tests.test_global_gate_floor_chain_e2e_2.NewGlobalGateFloorChainTests.test_global_gate_floor`; and `tests.test_consumer_chain_e2e.ChainCensusTests`, `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`.

#### Definition of Done
- [ ] **The cells.** reading: `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-02'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"` prints `[('CR-02', ['legacy', 'new'])] True 10`; the planning base prints `[('CR-02', [])] True 10`.
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;F=('tools/round_close.py','tools/round_evidence.py','tools/wave_driver.py','tools/inner_redispatch.py','tools/report_kit.py','tools/report_preflight.py','references/review-cycle-phase-contract.py');[print(f'{p}:{n.lineno}') for p in F for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Raise) and n.exc is not None and '.render()' in (s:=ast.unparse(n.exc)) and 'next_step()' in s]"` prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **Legacy to terminal.** reading: `python3 -m unittest tests.test_global_gate_floor_chain_e2e.LegacyGlobalGateFloorChainTests.test_global_gate_floor` exits 0, its `resume` printing `"cycle_complete": true` and both plain-`resume` refusals naming their routes.
- [ ] **New to terminal.** reading: `python3 -m unittest tests.test_global_gate_floor_chain_e2e_2.NewGlobalGateFloorChainTests.test_global_gate_floor` exits 0.
- [ ] **The census.** reading: `python3 -m unittest tests.test_consumer_chain_e2e.ChainCensusTests tests.test_consumer_chain_e2e.UnshapedConsumerReportTests` exits 0.
- [ ] **Lint.** reading: `python3 -m ruff format --check tests/test_global_gate_floor_chain_e2e.py tests/test_consumer_chain_e2e.py && python3 -m ruff check tests/test_global_gate_floor_chain_e2e.py tests/test_consumer_chain_e2e.py` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- The plain `resume` before the act leaves the ledger byte-identical, and the chain asserts it.
- The command the chain runs after the act is exactly the tail's, never a hand-built one.

#### Test scenarios
- **Unit:** not testable by a unit test, and why: the card adds an end-to-end shape; its two cells and their negative controls are the check.
- **Integration:** both layouts reach `"cycle_complete": true`; reverting IMPL-1's composer call makes both plain-`resume` refusals end with `Next: none` and the cells fail.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-18: a consumer guide's unmarked Definition-of-Done bullet is refused at its staged gate, naming the card and the bullet, and the marked guide runs to `terminal` — two `dod-reading` cells, legacy and new

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-08`
**Severity/Priority:** ⚠️ med.
**Workstream:** J — the chain cells
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_consumer_chain_e2e 212.4 s, tests.test_artifact_layout 11.1 s, tests.test_dod_reading_chain_e2e unmeasured, tests.test_dod_reading_chain_e2e_2 unmeasured

#### Context

v166 `CR-08`'s cell: a consumer guide with an unmarked bullet is refused at its staged gate, naming the card and the bullet; the marked guide is admitted and its round reaches `terminal`, both layouts (`G-435-Q1`, `G-444-D6`). IMPL-11 puts the reader in the staged guide gate; the `DeliveryFlowFixture` base guide carries no Definition-of-Done section, so this cell writes one.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-08` — Read how: `python3 -c "import pathlib as P;L=P.Path('impl-guide/SKILL.md').read_text(encoding='utf-8').splitlines();s=L.index('#### Definition of Done');[print(f'impl-guide/SKILL.md:{i}') for i,l in enumerate(L[s+1:],s+2) if l.startswith('- [ ]') and chr(96) not in l and 'judgment' not in l and not any(x.startswith('#') for x in L[s+1:i-1])]"` — from the toolkit root. proxy: a `- [ ]` line of the first `#### Definition of Done` block of `impl-guide/SKILL.md` with no backtick and no word `judgment`; negative control: `ctl`, whose second bullet reads `- [ ] judgment: existing tests pass` (R-N) → `impl-guide/SKILL.md:490` gone, the other three printed

Value at emission: 4 instances: `impl-guide/SKILL.md:489`, `impl-guide/SKILL.md:490`, `impl-guide/SKILL.md:491`, `impl-guide/SKILL.md:492`; target: 0

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-08'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"`. Lead M18 prints, for `CR-08`, the layouts of the `CHAIN_MATRIX` cells ending at `terminal` whose provenance names it, then the `NO_CHAIN_SHAPE` agreement and size. Exact reading of the matrix's own values; negative control: as M17's.

Re-run at the planning base, M18 prints `[('CR-08', [])] True 10`, exit 0 (`plan/runs/lead-M18.out`).

#### What to do

1. Create `tests/test_dod_reading_chain_e2e.py` (the legacy cell, one test) and `tests/test_dod_reading_chain_e2e_2.py` (its layout-new subclass, one test), on `DeliveryFlowFixture` and the chain seam (`run_toolkit_step`, `logged_chain_steps`, `dispatcher_commit`): the package's guide carries a card with a Definition of Done; staged through the dispatcher's staged-role gate with one bullet unmarked, it is refused naming the card and the bullet and nothing is committed (the negative control); marked with `reading:` and `judgment:`, it is admitted, and the round runs to `cycle_complete` and `terminal`.
2. In `tests/test_consumer_chain_e2e.py`, two `CHAIN_MATRIX` cells, shape `dod-reading`, steps `THROUGH_TERMINAL`, provenance `identity("docs/audits/pragmatic-review-report-v166.md#CR-08")`. In `tests/artifact_layout.py`, place both modules in `NOT_IN_LANE` with `_OUTSIDE_THE_LANE`, as v165's cells are.

Reuse: `grep -n "def dispatcher_commit" tests/test_delivery_flow_e2e.py` → hit, line 2099; `grep -n "test_global_gate_floor_chain_e2e" tests/artifact_layout.py` → hits, lines 222 and 223, the placement precedent.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_dod_reading_chain_e2e.py`, `tests/test_dod_reading_chain_e2e_2.py`
- Dependencies: none
- Class instances the cells drive, read and never changed here: `impl-guide/SKILL.md`
- Readers run by the integration owner, each chain test alone in its own process: `tests.test_dod_reading_chain_e2e.LegacyDodReadingChainTests.test_dod_reading`, `tests.test_dod_reading_chain_e2e_2.NewDodReadingChainTests.test_dod_reading`; and `tests.test_consumer_chain_e2e.ChainCensusTests`, `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`, `tests.test_artifact_layout`.

#### Definition of Done
- [ ] **The cells.** reading: `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-08'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"` prints `[('CR-08', ['legacy', 'new'])] True 10`; the planning base prints `[('CR-08', [])] True 10`.
- [ ] **The class sweep.** reading: `python3 -c "import pathlib as P;L=P.Path('impl-guide/SKILL.md').read_text(encoding='utf-8').splitlines();s=L.index('#### Definition of Done');[print(f'impl-guide/SKILL.md:{i}') for i,l in enumerate(L[s+1:],s+2) if l.startswith('- [ ]') and chr(96) not in l and 'judgment' not in l and not any(x.startswith('#') for x in L[s+1:i-1])]"` prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **Legacy to terminal.** reading: `python3 -m unittest tests.test_dod_reading_chain_e2e.LegacyDodReadingChainTests.test_dod_reading` exits 0; its unmarked guide is refused naming the card and the bullet, with nothing committed.
- [ ] **New to terminal.** reading: `python3 -m unittest tests.test_dod_reading_chain_e2e_2.NewDodReadingChainTests.test_dod_reading` exits 0.
- [ ] **The census.** reading: `python3 -m unittest tests.test_consumer_chain_e2e.ChainCensusTests tests.test_consumer_chain_e2e.UnshapedConsumerReportTests tests.test_artifact_layout` exits 0.
- [ ] **Lint.** reading: `python3 -m ruff format --check tests/test_dod_reading_chain_e2e.py tests/test_dod_reading_chain_e2e_2.py && python3 -m ruff check tests/test_dod_reading_chain_e2e.py tests/test_dod_reading_chain_e2e_2.py` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- The refused staging leaves `HEAD` where it was, and the cell asserts it.
- A cell whose last logged step is not `terminal` fails its own step assertion.

#### Test scenarios
- **Unit:** not testable by a unit test, and why: the card adds an end-to-end shape; its two cells and their negative controls are the check.
- **Integration:** both layouts reach `"cycle_complete": true`; reverting IMPL-11's staged test admits the unmarked guide and the negative control fails.

#### Dependencies
- Blocked by: IMPL-11
- Blocks: nothing

### IMPL-19: the `with-run` cells carry an approved writer-recovery act inside a multi-base collection and a delegated integrator's corpus row recorded through the ledger under a `cd` working directory and a `timeout` wrapper, through `launch-verify` and `launch-outcome` to `terminal`, the unadmitted inner range and the table-only row still refused

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-04`, `docs/audits/pragmatic-review-report-v166.md#CR-07`
**Severity/Priority:** ⚠️ med.
**Workstream:** J — the chain cells
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_with_run_chain_e2e 115.2 s, tests.test_with_run_chain_e2e_2 113.8 s, tests.test_consumer_chain_e2e 212.4 s

#### Context

v166 `CR-04`'s cell is the with-run chain carrying an approved writer-recovery act inside a multi-base collection through `launch-verify` and `launch-outcome` to `terminal`, the unadmitted inner range still refused; v166 `CR-07`'s is a delegated wave whose integrator runs the corpus row through the ledger under a `cd` and a `timeout` wrapper, a table-only row still refused `DELEGATED_REMEASUREMENT_REQUIRED`. The existing `with-run` pair closes a native run and a delegated sibling into one multi-base collection, so both shapes ride in it (choice 7).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-04` — Read how: `python3 -c "import ast,pathlib as P;[print(f'{p}:{f.lineno}') for p in sorted(map(str,P.Path('tools').glob('*.py'))) if p not in ('tools/round_evidence.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and 'gap_collection' in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` — from the toolkit root. proxy: a top-level function of a `tools/` module other than `tools/round_evidence.py` that calls a function named `gap_collection`; negative control: `ctl`, whose `_collect_between_collections` calls `round_evidence.round_gaps(` instead (R-N) → only `tools/wave_driver.py:9790`

Value at emission: 2 instances: `tools/wave_driver.py:5477`, `tools/wave_driver.py:9790`; target: 0

`docs/audits/pragmatic-review-report-v166.md#CR-07` — Read how: `python3 -c "import ast,pathlib as P;[print(f'{p}:{f.lineno}') for p in sorted(map(str,P.Path('tools').glob('*.py'))) if p not in ('tools/writer_checks.py',) for f in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef) and any(isinstance(c,ast.Constant) and isinstance(c.value,str) and c.value.endswith('.integration.md') for c in ast.walk(f)) and any(isinstance(c,ast.Call) and getattr(c.func,'id','')=='_table_rows' for c in ast.walk(f))]"` — from the toolkit root. proxy: a function of a `tools/` module other than `tools/writer_checks.py` holding a string constant that ends with `.integration.md` and a call of `_table_rows`; negative control: `ctl`, whose `_close_agent` reads `writer_checks.ledger_rows(spec)` (R-N) → nothing printed

Value at emission: 1 instance: `tools/workflow_codex.py:1297`; target: 0

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-04','docs/audits/pragmatic-review-report-v166.md#CR-07'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"`. Lead M19 prints, for `CR-04` and `CR-07`, the layouts of the `CHAIN_MATRIX` cells ending at `terminal` whose provenance names each, then the `NO_CHAIN_SHAPE` agreement and size. Exact reading of the matrix's own values; negative control: as M17's.

Re-run at the planning base, M19 prints `[('CR-04', []), ('CR-07', [])] True 10`, exit 0 (`plan/runs/lead-M19.out`).

#### What to do

1. In `tests/test_with_run_chain_e2e.py`, whose cell class `tests/test_with_run_chain_e2e_2.py` subclasses for layout new, extend the chain:
   - an approved writer-recovery act inside the multi-base `--with-run` collection, carried through `launch-verify` and `launch-outcome` (R1's shape); before the act, the unadmitted inner range stays refused (a negative control);
   - the delegated sibling's integrator records the corpus row through the writer-checks ledger with a `cd` working directory and a `timeout 1800` wrapper, and the close admits it; a table-only row with no ledger record stays refused `DELEGATED_REMEASUREMENT_REQUIRED` (a negative control).
   The chain still reaches `cycle_complete` and `terminal`.
2. In `tests/test_consumer_chain_e2e.py`, both `with-run` cells' provenance gains `identity("docs/audits/pragmatic-review-report-v166.md#CR-04")` and `identity("docs/audits/pragmatic-review-report-v166.md#CR-07")`.

Reuse: `grep -n "class WithRunChainCell" tests/test_with_run_chain_e2e.py` → hit, line 33; IMPL-9's ledger route and IMPL-13's one deriver.

#### Scope
- Files: `tests/test_with_run_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`
- New files: none
- Dependencies: none
- Class instances the cells drive, read and never changed here: `tools/wave_driver.py`, `tools/workflow_codex.py`
- Readers run by the integration owner, each chain test alone in its own process: `tests.test_with_run_chain_e2e.LegacyWithRunChainTests.test_with_run`, `tests.test_with_run_chain_e2e_2.NewWithRunChainTests.test_with_run`; and `tests.test_consumer_chain_e2e.ChainCensusTests`, `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`.

#### Definition of Done
- [ ] **The cells.** reading: `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-04','docs/audits/pragmatic-review-report-v166.md#CR-07'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"` prints `[('CR-04', ['legacy', 'new']), ('CR-07', ['legacy', 'new'])] True 10`; the planning base prints `[]` for both.
- [ ] **The gap sweep.** reading: `python3 -c "import ast,pathlib as P;[print(f'{p}:{f.lineno}') for p in sorted(map(str,P.Path('tools').glob('*.py'))) if p not in ('tools/round_evidence.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and 'gap_collection' in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **The record sweep.** reading: `python3 -c "import ast,pathlib as P;[print(f'{p}:{f.lineno}') for p in sorted(map(str,P.Path('tools').glob('*.py'))) if p not in ('tools/writer_checks.py',) for f in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef) and any(isinstance(c,ast.Constant) and isinstance(c.value,str) and c.value.endswith('.integration.md') for c in ast.walk(f)) and any(isinstance(c,ast.Call) and getattr(c.func,'id','')=='_table_rows' for c in ast.walk(f))]"` prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **Legacy to terminal.** reading: `python3 -m unittest tests.test_with_run_chain_e2e.LegacyWithRunChainTests.test_with_run` exits 0, with both negative controls refused.
- [ ] **New to terminal.** reading: `python3 -m unittest tests.test_with_run_chain_e2e_2.NewWithRunChainTests.test_with_run` exits 0.
- [ ] **The census.** reading: `python3 -m unittest tests.test_consumer_chain_e2e.ChainCensusTests tests.test_consumer_chain_e2e.UnshapedConsumerReportTests` exits 0.
- [ ] **Lint.** reading: `python3 -m ruff format --check tests/test_with_run_chain_e2e.py tests/test_consumer_chain_e2e.py && python3 -m ruff check tests/test_with_run_chain_e2e.py tests/test_consumer_chain_e2e.py` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- Each negative control leaves the records and the ledger it refused byte-unchanged, and the chain asserts it.
- The chain's existing steps keep their order; the new ones are inserted where their stage runs.

#### Test scenarios
- **Unit:** not testable by a unit test, and why: the card extends an end-to-end shape; its two cells and their negative controls are the check.
- **Integration:** both layouts reach `"cycle_complete": true`; reverting IMPL-13's deriver or IMPL-9's ledger admission fails the chain at `launch-verify` or at the close.

#### Dependencies
- Blocked by: IMPL-9, IMPL-13
- Blocks: nothing

### IMPL-20: each close runs every Definition-of-Done bullet's reading — `guide_readings` adds each card's `reading:` bullets through `report_preflight.dod_readings`, so the wave close and the final close read them before the verifier

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-08`
**Severity/Priority:** ⚠️ med.
**Workstream:** I — the wave driver
**Wave:** 3
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_wave_driver_2 222.2 s, tests.test_codex_wave 69.8 s, tests.test_report_kit 1.1 s

#### Context

`final_readings` runs the commands of each card's reading block (`guide_readings`), and a reading that prints nothing records `(no stdout; exit N)`; a card's Definition-of-Done bullets are read only by the verifier. `G-449-D26-A` adds the reading at the close, and `D10-B` runs each wave's card readings at its close. IMPL-11 gives every bullet its form and the parser `report_preflight.dod_readings`; IMPL-15 gives the non-final close its readings step; this card makes the readings both closes run include the bullets'.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-08` — Read how: `python3 -c "import pathlib as P;L=P.Path('impl-guide/SKILL.md').read_text(encoding='utf-8').splitlines();s=L.index('#### Definition of Done');[print(f'impl-guide/SKILL.md:{i}') for i,l in enumerate(L[s+1:],s+2) if l.startswith('- [ ]') and chr(96) not in l and 'judgment' not in l and not any(x.startswith('#') for x in L[s+1:i-1])]"` — from the toolkit root. proxy: a `- [ ]` line of the first `#### Definition of Done` block of `impl-guide/SKILL.md` with no backtick and no word `judgment`; negative control: `ctl`, whose second bullet reads `- [ ] judgment: existing tests pass` (R-N) → `impl-guide/SKILL.md:490` gone, the other three printed

Value at emission: 4 instances: `impl-guide/SKILL.md:489`, `impl-guide/SKILL.md:490`, `impl-guide/SKILL.md:491`, `impl-guide/SKILL.md:492`; target: 0

`tools/wave_driver.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tools import wave_driver as w;t=chr(96);g='## Cards\n\n### IMPL-1: one card\n\n#### Reading at guide time\n\nRead how: '+t+'echo block'+t+'\n\n#### Definition of Done\n- [ ] **One.** reading: '+t+'echo bullet'+t+' prints bullet.\n- [ ] judgment: the verifier reads it.\n';print(w.guide_readings(g))"`. Lead L20 prints the readings `guide_readings` takes from one synthetic card whose reading block runs `echo block` and whose two bullets carry `reading: ` with `echo bullet` and a `judgment:` mark. Exact reading of the parser's own result; negative control: the `judgment:` bullet adds no reading, before and after.

Re-run at the planning base, L20 prints `[('IMPL-1', 'echo block')]`, exit 0 (`plan/runs/lead-20.out`).

#### What to do

1. In `tools/wave_driver.py`, `guide_readings` (line 5912) adds each card's Definition-of-Done `reading:` commands, read through `report_preflight.dod_readings`, after its reading-block commands and de-duplicated, so `final_readings` (line 5970) runs them at the final close and at each non-final close's readings step; a `judgment:` bullet adds nothing. The `(no stdout; exit N)` row text keeps its bytes.
2. Cover it in `tests/test_wave_driver_2.py`: a card's bullet reading is run and recorded like a reading-block command; a `judgment:` bullet is not run; a bullet repeating a reading-block command runs once.

Reuse: `report_preflight.dod_readings`, IMPL-11's parser; `grep -n "def guide_readings" tools/wave_driver.py` → hit, line 5912.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none
- Class instances, read here: `impl-guide/SKILL.md`
- Readers run by name: `tests.test_wave_driver_2` in both layouts, `tests.test_codex_wave` and `tests.test_report_kit` (they pin the `(no stdout; exit N)` row).
- Reach set, run by the integration owner before the final close (122 modules over `tools/wave_driver.py`); the fixture guides of the chain cells carry no bullet readings, so their closes read nothing new.

#### Definition of Done
- [ ] **The class sweep.** reading: `python3 -c "import pathlib as P;L=P.Path('impl-guide/SKILL.md').read_text(encoding='utf-8').splitlines();s=L.index('#### Definition of Done');[print(f'impl-guide/SKILL.md:{i}') for i,l in enumerate(L[s+1:],s+2) if l.startswith('- [ ]') and chr(96) not in l and 'judgment' not in l and not any(x.startswith('#') for x in L[s+1:i-1])]"` prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **The bullets.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tools import wave_driver as w;t=chr(96);g='## Cards\n\n### IMPL-1: one card\n\n#### Reading at guide time\n\nRead how: '+t+'echo block'+t+'\n\n#### Definition of Done\n- [ ] **One.** reading: '+t+'echo bullet'+t+' prints bullet.\n- [ ] judgment: the verifier reads it.\n';print(w.guide_readings(g))"` prints `[('IMPL-1', 'echo block'), ('IMPL-1', 'echo bullet')]`; the planning base prints `[('IMPL-1', 'echo block')]`.
- [ ] **The closes.** reading: `python3 -m unittest tests.test_wave_driver_2 tests.test_codex_wave tests.test_report_kit` exits 0, with a bullet reading run once and a `judgment:` bullet not run.
- [ ] **Both layouts.** reading: `env PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_wave_driver_2` exits 0.
- [ ] **Lint and types.** reading: `python3 -m ruff format --check tools/wave_driver.py && python3 -m ruff check tools/wave_driver.py && python3 -m mypy` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A card whose bullets are all `judgment:` adds no reading, and `final_readings` still runs its reading block.
- A bullet reading identical to a reading-block command runs once.

#### Test scenarios
- **Unit:** L20's synthetic card yields the block reading and the bullet reading, and never the judgment.
- **Integration:** a close over a guide whose card carries a bullet reading records that reading's row.

#### Dependencies
- Blocked by: IMPL-11, IMPL-15
- Blocks: nothing

### IMPL-21: a wave close refuses a diff that reddens a reached test in another module and admits its repair — two `wave-close-reach` cells, legacy and new, to `terminal`

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** J — the chain cells
**Wave:** 3
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_consumer_chain_e2e 212.4 s, tests.test_artifact_layout 11.1 s, tests.test_wave_close_reach_chain_e2e unmeasured, tests.test_wave_close_reach_chain_e2e_2 unmeasured

#### Context

v166 `CR-03`'s cell: a wave whose diff reddens a reached test in another module; the close refuses naming it and admits no next wave, and after the repair the close admits and the round reaches `terminal`, both layouts (`G-435-Q1`). IMPL-15's reach step applies where the target tree carries `tools/gate_depth.py`, so this cell's fixture mirrors this toolkit's test layout.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-03` — Read how: `python3 -c "import ast,pathlib as P;S={'tools/wave_driver.py':('writer_test_scope','close_round_plan'),'tools/lifecycle_gate_dispatch.py':('targeted_gate',)};[print(f'{p}:{f.lineno}') for p,N in S.items() for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and f.name in N and 'test_reach' not in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` — from the toolkit root. proxy: one of the three named functions none of whose calls is named `test_reach`; negative control: `ctl`, whose `writer_test_scope` calls `gate_depth.test_reach(agent.files)` (R-N) → `tools/wave_driver.py:994` gone, the other two printed

Value at emission: 3 instances: `tools/wave_driver.py:994`, `tools/wave_driver.py:6833`, `tools/lifecycle_gate_dispatch.py:1838`; target: 0

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-03'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"`. Lead M21 prints, for `CR-03`, the layouts of the `CHAIN_MATRIX` cells ending at `terminal` whose provenance names it, then the `NO_CHAIN_SHAPE` agreement and size. Exact reading of the matrix's own values; negative control: as M17's.

Re-run at the planning base, M21 prints `[('CR-03', [])] True 10`, exit 0 (`plan/runs/lead-M21.out`).

#### What to do

1. Create `tests/test_wave_close_reach_chain_e2e.py` (the legacy cell, one test) and `tests/test_wave_close_reach_chain_e2e_2.py` (its layout-new subclass, one test), on `DeliveryFlowFixture`: the fixture repository mirrors this toolkit's test layout (it carries `tools/gate_depth.py`), and wave 1's writer changes a fixture tool module that another agent's test module imports, reddening it; `close-round 1` refuses naming that module and its layout, and no wave-2 `prepare` is admitted (the negative control); after the repair commit the close admits, and the round runs to `cycle_complete` and `terminal`.
2. In `tests/test_consumer_chain_e2e.py`, two `CHAIN_MATRIX` cells, shape `wave-close-reach`, steps `THROUGH_TERMINAL`, provenance `identity("docs/audits/pragmatic-review-report-v166.md#CR-03")`. In `tests/artifact_layout.py`, place both modules in `NOT_IN_LANE` with `_OUTSIDE_THE_LANE`.

Reuse: IMPL-15's reach step; `grep -n "def close_round" tests/test_delivery_flow_e2e.py` → hit, line 1418.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_wave_close_reach_chain_e2e.py`, `tests/test_wave_close_reach_chain_e2e_2.py`
- Dependencies: none
- Class instances the cells drive, read and never changed here: `tools/wave_driver.py`, `tools/lifecycle_gate_dispatch.py`
- Readers run by the integration owner, each chain test alone in its own process: `tests.test_wave_close_reach_chain_e2e.LegacyWaveCloseReachChainTests.test_wave_close_reach`, `tests.test_wave_close_reach_chain_e2e_2.NewWaveCloseReachChainTests.test_wave_close_reach`; and `tests.test_consumer_chain_e2e.ChainCensusTests`, `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`, `tests.test_artifact_layout`.

#### Definition of Done
- [ ] **The cells.** reading: `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-03'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"` prints `[('CR-03', ['legacy', 'new'])] True 10`; the planning base prints `[('CR-03', [])] True 10`.
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;S={'tools/wave_driver.py':('writer_test_scope','close_round_plan'),'tools/lifecycle_gate_dispatch.py':('targeted_gate',)};[print(f'{p}:{f.lineno}') for p,N in S.items() for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and f.name in N and 'test_reach' not in {getattr(c.func,'attr',getattr(c.func,'id','')) for c in ast.walk(f) if isinstance(c,ast.Call)}]"` prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **Legacy to terminal.** reading: `python3 -m unittest tests.test_wave_close_reach_chain_e2e.LegacyWaveCloseReachChainTests.test_wave_close_reach` exits 0; its reddening wave is refused naming the module, with no wave-2 `prepare` admitted.
- [ ] **New to terminal.** reading: `python3 -m unittest tests.test_wave_close_reach_chain_e2e_2.NewWaveCloseReachChainTests.test_wave_close_reach` exits 0.
- [ ] **The census.** reading: `python3 -m unittest tests.test_consumer_chain_e2e.ChainCensusTests tests.test_consumer_chain_e2e.UnshapedConsumerReportTests tests.test_artifact_layout` exits 0.
- [ ] **Lint.** reading: `python3 -m ruff format --check tests/test_wave_close_reach_chain_e2e.py tests/test_wave_close_reach_chain_e2e_2.py && python3 -m ruff check tests/test_wave_close_reach_chain_e2e.py tests/test_wave_close_reach_chain_e2e_2.py` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- The refused close leaves no next-wave launch input behind, and the cell asserts it.
- A cell whose last logged step is not `terminal` fails its own step assertion.

#### Test scenarios
- **Unit:** not testable by a unit test, and why: the card adds an end-to-end shape; its two cells and their negative control are the check.
- **Integration:** both layouts reach `"cycle_complete": true`; reverting IMPL-15's reach step admits the reddening wave and the negative control fails.

#### Dependencies
- Blocked by: IMPL-7, IMPL-14, IMPL-15
- Blocks: nothing

### IMPL-22: a card failed and redispatched in the same wave is read whole by the final close — two `same-wave-redispatch` cells, legacy and new, whose final close's readings and handover cover the first pass, through `launch-verify` to `terminal`

**Source:** `docs/audits/pragmatic-review-report-v166.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** J — the chain cells
**Wave:** 3
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6826 tests in 760.0s across 181 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5f645d601aa8de28d04ee13a99b023f663e40ca0` on this host by the 16.12.69 release gate; `gate-reuse` refuses it and the latest close `aa61bfbfb9597c1c430ec67da120beb682006f86` at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_consumer_chain_e2e 212.4 s, tests.test_artifact_layout 11.1 s, tests.test_same_wave_redispatch_chain_e2e unmeasured, tests.test_same_wave_redispatch_chain_e2e_2 unmeasured

#### Context

v166 `CR-05`'s cell: a wave whose card fails and is redispatched in the same wave; the final close's readings and handover cover the first pass, and `launch-verify` reaches `terminal`, both layouts (`G-435-Q1`). It is defect 6's shape, the v165 round's `c30-v165-w4b` first pass and `c30-v165-w4c` redispatch.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v166.md#CR-05` — Read how: `python3 -c "import ast,pathlib as P;K={'cards','wave','attempt_context','feedback','dispatch'};R=lambda n:(isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Constant) and n.slice.value in K) or (isinstance(n,ast.Call) and getattr(n.func,'attr','')=='get' and bool(n.args) and isinstance(n.args[0],ast.Constant) and n.args[0].value in K);[print(f'{p}:{f.lineno}') for p in sorted(map(str,[*P.Path('tools').glob('*.py'),*P.Path('references').glob('*.py')])) if p not in ('tools/attempt_identity.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and any(isinstance(n,ast.Name) and n.id=='attempt_identity' for n in ast.walk(f)) and any(R(n) for n in ast.walk(f))]"` — from the toolkit root. proxy: a top-level function outside `tools/attempt_identity.py` that names `attempt_identity` and subscripts or gets a constant key among cards, wave, attempt_context, feedback and dispatch; negative control: `ctl` with a planted `planted_same_wave` in `tools/wave_driver.py` that calls `attempt_identity.same_dispatch` and compares `other['wave']` (R-N) → 9 lines, the planted `tools/wave_driver.py:11573` among them

Value at emission: 8 instances: `tools/inner_redispatch.py:939`, `tools/inner_redispatch.py:1384`, `tools/inner_redispatch.py:1874`, `tools/report_kit.py:337`, `tools/wave_driver.py:572`, `tools/wave_driver.py:6254`, `tools/wave_driver.py:6318`, `tools/wave_driver.py:6473`; target: 0

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-05'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"`. Lead M22 prints, for `CR-05`, the layouts of the `CHAIN_MATRIX` cells ending at `terminal` whose provenance names it, then the `NO_CHAIN_SHAPE` agreement and size. Exact reading of the matrix's own values; negative control: as M17's.

Re-run at the planning base, M22 prints `[('CR-05', [])] True 10`, exit 0 (`plan/runs/lead-M22.out`).

#### What to do

1. Create `tests/test_same_wave_redispatch_chain_e2e.py` (the legacy cell, one test) and `tests/test_same_wave_redispatch_chain_e2e_2.py` (its layout-new subclass, one test), on `DeliveryFlowFixture`: a wave whose card fails and is redispatched in the same wave through `tools/inner_redispatch.py`'s route; the redispatch run's final close reads the first pass, so its attempt cards and required readings cover both runs' cards and its handover's `launch-verify` names both collections; `launch-verify` then reaches `cycle_complete` and `terminal`. The negative control: a run of the same wave under another attempt context is not read.
2. In `tests/test_consumer_chain_e2e.py`, two `CHAIN_MATRIX` cells, shape `same-wave-redispatch`, steps `THROUGH_TERMINAL`, provenance `identity("docs/audits/pragmatic-review-report-v166.md#CR-05")`. In `tests/artifact_layout.py`, place both modules in `NOT_IN_LANE` with `_OUTSIDE_THE_LANE`.

Reuse: IMPL-16's attempt runs; `grep -n "def admit" tools/inner_redispatch.py` → hit, line 1384.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_same_wave_redispatch_chain_e2e.py`, `tests/test_same_wave_redispatch_chain_e2e_2.py`
- Dependencies: none
- Class instances the cells drive, read and never changed here: `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/wave_driver.py`
- Readers run by the integration owner, each chain test alone in its own process: `tests.test_same_wave_redispatch_chain_e2e.LegacySameWaveRedispatchChainTests.test_same_wave_redispatch`, `tests.test_same_wave_redispatch_chain_e2e_2.NewSameWaveRedispatchChainTests.test_same_wave_redispatch`; and `tests.test_consumer_chain_e2e.ChainCensusTests`, `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`, `tests.test_artifact_layout`.

#### Definition of Done
- [ ] **The cells.** reading: `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v166.md#CR-05'];print([(r.rsplit('#',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"` prints `[('CR-05', ['legacy', 'new'])] True 10`; the planning base prints `[('CR-05', [])] True 10`.
- [ ] **The class sweep.** reading: `python3 -c "import ast,pathlib as P;K={'cards','wave','attempt_context','feedback','dispatch'};R=lambda n:(isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Constant) and n.slice.value in K) or (isinstance(n,ast.Call) and getattr(n.func,'attr','')=='get' and bool(n.args) and isinstance(n.args[0],ast.Constant) and n.args[0].value in K);[print(f'{p}:{f.lineno}') for p in sorted(map(str,[*P.Path('tools').glob('*.py'),*P.Path('references').glob('*.py')])) if p not in ('tools/attempt_identity.py',) for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and any(isinstance(n,ast.Name) and n.id=='attempt_identity' for n in ast.walk(f)) and any(R(n) for n in ast.walk(f))]"` prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **Legacy to terminal.** reading: `python3 -m unittest tests.test_same_wave_redispatch_chain_e2e.LegacySameWaveRedispatchChainTests.test_same_wave_redispatch` exits 0; its final close's required readings and handover cover the first pass.
- [ ] **New to terminal.** reading: `python3 -m unittest tests.test_same_wave_redispatch_chain_e2e_2.NewSameWaveRedispatchChainTests.test_same_wave_redispatch` exits 0.
- [ ] **The census.** reading: `python3 -m unittest tests.test_consumer_chain_e2e.ChainCensusTests tests.test_consumer_chain_e2e.UnshapedConsumerReportTests tests.test_artifact_layout` exits 0.
- [ ] **Lint.** reading: `python3 -m ruff format --check tests/test_same_wave_redispatch_chain_e2e.py tests/test_same_wave_redispatch_chain_e2e_2.py && python3 -m ruff check tests/test_same_wave_redispatch_chain_e2e.py tests/test_same_wave_redispatch_chain_e2e_2.py` exits 0.
- [ ] **Existing tests.** judgment: the existing tests stay green; the integration owner's reach-set run and the round's integrated whole-tree run, at its result commit, are the readings of record.
- [ ] **New tests.** judgment: each new behaviour has a test that reddens when the change is reverted.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- The first pass's card that the redispatch repeats is read once, from the redispatch.
- A cell whose last logged step is not `terminal` fails its own step assertion.

#### Test scenarios
- **Unit:** not testable by a unit test, and why: the card adds an end-to-end shape; its two cells and their negative control are the check.
- **Integration:** both layouts reach `"cycle_complete": true`; reverting IMPL-16's same-wave rule drops the first pass from the final close and the cells fail.

#### Dependencies
- Blocked by: IMPL-8, IMPL-16
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 1 of this package; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

The `high` agents (Agent 1 in wave 1, Agent 10 in wave 2) run natively on Claude. `standard` agents are delegated to Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort with the fast service tier (`G-449-D1`), through the Claude Workflow delegated pipeline, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. Waves 1 and 2 each run a native run for their `high` agent beside a delegated run for their `standard` agents, closed together by `close-round --with-run`; wave 3 is one delegated run. No card needs an operator answer before its wave is prepared.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the handover's route** — IMPL-1 — files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/refusal_route.py`, `tools/global_gate_resumption.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`, `tests/test_round_close.py`, `tests/test_global_gate_resumption.py`, `tests/test_review_cycle_phase_contract.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: fixture Git maintenance** — IMPL-2 — files: `tests/__init__.py`, `tests/test_round_evidence.py`, `tests/test_fixture_git_maintenance.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: the class-history proof** — IMPL-3, IMPL-4 — files: `tests/class_history.py`, `tests/test_class_history.py`, `tests/test_admission_parity_census.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: the toolkit-repair route text** — IMPL-5, IMPL-6 — files: `references/finding-class.md`, `toolkit-repair/SKILL.md`, `tests/test_toolkit_repair_contract.py`, `references/continuous-mode.md` — complexity: S — reasoning: standard
- **Agent 5 — Workstream E: the reach owner** — IMPL-7 — files: `tools/gate_depth.py`, `tools/lifecycle_gate_dispatch.py`, `tests/test_gate_depth.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: the attempt owner's record forms** — IMPL-8 — files: `tools/attempt_identity.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tests/test_attempt_identity.py`, `tests/test_inner_redispatch.py`, `tests/test_report_kit.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream G: the delegated ledger and the layout seam** — IMPL-9, IMPL-10 — files: `tools/writer_checks.py`, `tools/workflow_codex.py`, `tests/test_writer_checks.py`, `tests/test_workflow_codex.py`, `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delegated_record_census.py`, `tests/artifact_layout.py`, `tests/test_artifact_layout.py`, `tests/test_delivery_flow_e2e_4.py`, `tests/test_delivery_flow_e2e_6.py` — complexity: L — reasoning: standard
- **Agent 8 — Workstream H: the DoD reader** — IMPL-11 — files: `tools/report_preflight.py`, `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_report_preflight.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_source_reports_admission_e2e.py`, `tests/test_replan_admission_e2e.py`, `tests/test_foreign_repo_gate.py` — complexity: M — reasoning: standard
- **Agent 9 — Workstream I: the wave driver** — IMPL-12, IMPL-13 — files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_publication_census.py`, `tools/round_evidence.py`, `tools/terminal_owner.py`, `tests/test_gap_census.py` — complexity: M — reasoning: standard

The nine agents own disjoint paths, each `tests/<m>.py` with its `_2` shard. Agents 3, 4, 7 and 9 each pack two cards by file ownership (Agent 3 also by dependency: IMPL-4 proves its seed with IMPL-3's helper). The four relations between the agents, derived from their cards and from what this repository binds to their paths:
- **None records a measurement over another's bytes.** The cards that carry `CR-01`'s, `CR-03`'s or `CR-05`'s class sweep while a sibling still moves it (IMPL-3, IMPL-4, IMPL-5, IMPL-7, IMPL-8) state the row's target at the round's result commit, which the verifier reads after IMPL-14, IMPL-15 and IMPL-16 integrate; none records a figure over a sibling's bytes at its own commit. IMPL-11's 47,997 B is over `impl-guide/SKILL.md`, which no sibling touches.
- **None extends an artifact another creates this round.** Each census card declares its seed rows in its own module, and IMPL-3 reads them by AST at the round's result commit.
- **None moves a value another records.** IMPL-5 and IMPL-6, in one agent, grow mandatory-path prose, which the integration writer re-records once at the final close (`python3 tools/context_budget_rerecord.py check --root .` reads `0 files changed` at the base); `impl-guide/SKILL.md` stays 47,997 B. IMPL-7 reads only `NOT_IN_LANE`'s keys, which IMPL-10 keeps.
- **None removes anything another needs.** IMPL-9 removes `_corpus_sweep_run`, which no sibling reads; IMPL-13 removes the second gap derivation inside its own agent.
- **No claim conflict.** IMPL-11's reader reads staged guides only, and no wave-1 fixture guide another agent changes carries a Definition of Done; IMPL-4's probe runs `round_evidence.plan_admission`, which IMPL-13 does not change; no card adds a subcommand IMPL-4 would have to class.

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: dependency — IMPL-14 and IMPL-15 need IMPL-7's `test_reach`, IMPL-16 needs IMPL-8's record forms, IMPL-17 drives IMPL-1, IMPL-18 drives IMPL-11, and IMPL-19 drives IMPL-9 and IMPL-13; file ownership — `tools/wave_driver.py` and `tests/test_wave_driver_2.py` after Agent 9, `tests/test_delivery_flow_e2e.py`, `tests/test_with_run_chain_e2e.py` and `tests/artifact_layout.py` after Agent 7, `tests/test_consumer_chain_e2e.py` after Agent 8
- **Agent 10 — Workstream I: the wave driver** — IMPL-14, IMPL-15, IMPL-16 — files: `tools/wave_driver.py`, `references/execution-cost-controls.md`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_reach_census.py`, `tests/test_attempt_identity_census.py` — complexity: L — reasoning: high (resolved from standard+high; IMPL-14 and IMPL-16 pay the uplift)
- **Agent 11 — Workstream J: the chain cells** — IMPL-17, IMPL-18, IMPL-19 — files: `tests/test_global_gate_floor_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`, `tests/test_dod_reading_chain_e2e.py`, `tests/test_dod_reading_chain_e2e_2.py`, `tests/test_with_run_chain_e2e.py` — complexity: L — reasoning: standard

Wave 2 keeps one mixed bundle: Agent 10 resolves to `high`, and IMPL-14 and IMPL-16 (`standard`) pay the uplift. A tier-only split would move them to an ordered wave of their own, one more serialization point and one more close, with IMPL-22's cell a further wave behind it; that boundary is not taken. The agent runs IMPL-14, then IMPL-15, then IMPL-16, so the inverted census reads every wave-2 line of `tools/wave_driver.py`. The two agents own disjoint paths, and the four relations between them are none: IMPL-15's reach and lint steps apply only where the target tree carries `tools/gate_depth.py`, which the `global-gate-floor`, `dod-reading` and `with-run` fixtures do not; IMPL-16 changes only which same-wave runs a final close reads, and the three cells run no same-wave repair.

### Guide execution wave 3 (parallel; after wave 2)
- Relation forced by: dependency — IMPL-20 needs IMPL-11's `dod_readings` and IMPL-15's readings step, IMPL-21 drives IMPL-7, IMPL-14 and IMPL-15, and IMPL-22 drives IMPL-8 and IMPL-16; file ownership — `tools/wave_driver.py` and `tests/test_wave_driver_2.py` after Agent 10, `tests/test_consumer_chain_e2e.py` and `tests/artifact_layout.py` after Agent 11
- **Agent 12 — Workstream I: the wave driver** — IMPL-20 — files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py` — complexity: S — reasoning: standard
- **Agent 13 — Workstream J: the chain cells** — IMPL-21, IMPL-22 — files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`, `tests/test_wave_close_reach_chain_e2e.py`, `tests/test_wave_close_reach_chain_e2e_2.py`, `tests/test_same_wave_redispatch_chain_e2e.py`, `tests/test_same_wave_redispatch_chain_e2e_2.py` — complexity: L — reasoning: standard

The two agents own disjoint paths, and the four relations between them are none: IMPL-20 adds bullet readings to the closes, and the fixture guides of IMPL-21's and IMPL-22's cells carry no Definition-of-Done section, so their closes read nothing new.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 9 | 13 | L | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 2 | 6 | L | high, standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 2 | 3 | L | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

**Worker targeted commands.** A worker runs its cards' own readings and the tests that reach or read its files, by module, class or test name, never as the whole suite:
- each card's source cells and leads, each in its own invocation;
- the card's new and changed test modules, whole, once under the default and once under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` where the module is in `tests.artifact_layout.LANE` or the card's Scope says so (`G-449-D18`);
- each chain-cell test by its full name, alone in its own process, never two chain modules in one process;
- the readers its Scope names, by module, class or test name;
- for IMPL-5, IMPL-6 and IMPL-11, the `CLAUDE.md` context one-liner over each touched `*/SKILL.md` and `references/*.md`, `wc -c` over them, and `python3 tools/skill_payload_budget.py`;
- `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy`.

A check the writer's sandbox refuses (scratch outside the worktree, a delivery-flow or chain module's Git children) is a pending check through `tools/writer_checks.py`, never a card failure; each card's Scope names the modules its integration owner runs (`G-449-D8` fixes the sandbox in 16.12.71).

**Not in a worker:** the whole suite; two chain modules in one process; `python3 tools/context_budget_rerecord.py apply`, in any form; `./install.sh`; any consumer repository or consumer copy; a real `agy`, `claude` or `codex`; any read or write under `~/.gemini`; any push or remote call.

**Environment.** Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them, and with `TMUX` and `TMUX_PANE` unset.

Runs and integration:
- **Records root.** Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`. Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
- **Run IDs.** Wave 1: the native run `c30-v166-w1` (Agent 1) and the delegated run `c30-v166-w1d` (Agents 2 to 9), closed by `close-round 1 c30-v166-w1 --with-run c30-v166-w1d`. Wave 2: `c30-v166-w2` (Agent 10) and `c30-v166-w2d` (Agent 11), closed by `close-round 2 c30-v166-w2 --with-run c30-v166-w2d`. Wave 3: the delegated run `c30-v166-w3`, closed by `close-round 3 c30-v166-w3 --final`. `close-round` takes no `--attempt-context`; this attempt is the guide's first and has none.
- **Executor flags.** A delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. Under another session ID it refuses `EXECUTOR_INVOCATION_MISMATCH`; the coordinator then needs a fresh executor act, or runs those agents natively at their tier.
- **The delegated integrator's corpus row** is recorded as the bare command `python3 -m unittest tests.test_lightweight_contract`, run as the whole shell command with no prefix: this round's closes run the released 16.12.69 toolkit, whose table reader IMPL-9 replaces only from 16.12.70.
- **Each wave's reach set, by hand.** This round's closes run 16.12.69, whose non-final close runs no test; the D10-B and D22 close this package builds is applied by hand. After collecting a wave and before preparing the next, the integration owner derives the wave diff's reach with the base's own `targeted_gate_modules` over the wave's changed Python paths, runs each module whole through `python3 tools/concurrent_test_run.py --module <module>` in the default layout and the set's `LANE` members under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, each chain module alone, plus `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` over the diff. Wave 1 changes `tests/__init__.py`, so its set is every module: that run is a whole-tree run under the host gate lock. A red reached module is repaired before the next wave launches, as an integration repair under a declared `--integration-path`, and named in the wave's report.
- **Observations.** Each `observe` names in `--target-subset` only refs still open at that observation; a ref that left is dropped, and a refusal's named list is the row to write.
- **Blocker mode** (`G-426`). Before each wave, the final close and the verifier, check whether a separate hotfix is in flight; while one is, start none of them. This package's own waves are its fix's delivery.
- **Integration.** Integrators run the whole suite: the final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, with the layout-differential lane included, under the host gate lock on a quiet host. A test one card's change breaks in a module another agent owns is named and repaired by the integration owner under a declared `--integration-path`.
- **Context re-record.** IMPL-5 and IMPL-6 change mandatory-path prose, so at the final close the integration owner commits those inputs, runs `python3 tools/context_budget_rerecord.py apply --advance-provenance` before the whole-tree run, declares its three outputs (`tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `CLAUDE.md`) in the integration writer's owned set, commits the generated outputs and repeats the command for the second pass, then runs `python3 tools/context_budget_rerecord.py check --root .` before the final output commit (`start-impl/SKILL.md` `### Step 4`).
- **Final readings.** `close-round --final` runs every card's source cells and leads L2, L3, L5, L7, L10, L11, L16, L20 and M17 to M22 in its clean clone; the Definition-of-Done `reading:` commands are the verifier's under 16.12.69.
- **Report kit.** Run `round_close.py report-kit` at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-v166` and every run directory. The implementation report records IMPL-11's prospective-reader record (L11 over this guide).
- **Before the verifier.** With no wave, gate or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. Besides the cards' readings and the class negative controls, it runs, read only and in its own scratch clones, BC-2's consumer `resume` on a fresh shared clone of `…/replay-16169/consumer` at `9d9ff299b07d69f2b20a2007b5d6ea13509b7e35`. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- **Release step.** Under `G-162`, the coordinator releases 16.12.70 once, after every card is verified.
- **Closing outcome.** At the closing verification-chain head, the one root is accounted for in a fresh session; Business-verify then reads the Goal doc's BC-1 to BC-8.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v166.md`
- Scope: `docs/audits/pragmatic-review-report-v166.md#CR-01`, `docs/audits/pragmatic-review-report-v166.md#CR-02`, `docs/audits/pragmatic-review-report-v166.md#CR-03`, `docs/audits/pragmatic-review-report-v166.md#CR-04`, `docs/audits/pragmatic-review-report-v166.md#CR-05`, `docs/audits/pragmatic-review-report-v166.md#CR-06`, `docs/audits/pragmatic-review-report-v166.md#CR-07`, `docs/audits/pragmatic-review-report-v166.md#CR-08`, `docs/audits/pragmatic-review-report-v166.md#CR-09`, `docs/audits/pragmatic-review-report-v166.md#CR-10`, `docs/audits/pragmatic-review-report-v166.md#CR-11`
- State: `planned`
- Evidence: `uncommitted`; planned at `9c90028983151bfe82bc9425d0b3796473add058`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md`
