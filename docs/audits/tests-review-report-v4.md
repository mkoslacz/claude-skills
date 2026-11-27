# Tests Review — v4

## Review moment
- **Date:** 2026-11-27 15:58:00
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** `d17773ce383fd23fb68c0919fe835a263a8567e2` — release: 16.12.30 — guardian mode, unattended guardian start, canonical source layout, pragmatic v108-v116 and v118
- **Target:** /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts (read in a `git clone --shared` of it at the same commit)
- **Reviewer:** Claude (tests-review skill)
- **Toolkit version:** 16.12.30

## Measurement boundary
- **Suite executed:** yes. The operator asked for it: "po najblizszym wydaniu zrob review testow i gatow i zobacz co trwa najdluzej i zoptymalizuj". The run is scoped to where the gates spend wall clock and how to cut it.
  - **Host.** mac-mini-bot: Apple M5 Pro, 18 physical cores, macOS 27.2, `git` 2.54.0 (Apple Git-157), `python3` 3.14.10, `coverage` 7.15.4. Other sessions ran on the host throughout, at a one-minute load of 1.5–13 outside the full run.
  - **Trees.** `clone`, `base` and `alt` are three `git clone --shared` checkouts at `d17773ce`, made by this review. `base` stayed clean. Each patch was measured in `clone` or `alt` against `base`, started at the same moment under the same load. `clone` was restored to clean before the report was staged.
  - **Per-test readings.** The runner records no per-test duration, which is v3 `CR-03`, still open. This review therefore used an out-of-tree runner (`pertest.py` in its evidence directory). It records per-test wall clock, own CPU, reaped-children CPU and direct `subprocess.Popen` spawns by program. Profiles came from `python3 -m cProfile -m unittest <test>`, and `/usr/bin/time -l` gave the maximum resident set size. Spawn counts for the expected effects come from the repository's own `tools/git_spawn_census.py`.
  - **Full gate, once.** It ran in `clone` with the three patches below applied together. The diff is byte-identical to `fix-CR-01.patch` + `fix-CR-02.patch` + `fix-CR-03.patch` applied in order. The command was `PLUMBRULE_HOST_GATE_LOCK=<private file> /usr/bin/time -l python3 tools/concurrent_test_run.py --timing-log <private copy>`. The timing log was a private copy seeded with the release gate's 127 records, so submission order matched the release run. It exited 0 after 290.09 s: `Ran 6113 tests in 289.1s across 127 modules (0 failed)`. The one-minute load was 5.3 at its start and 22.2 at its end. All five coverage floors passed on its combined dataset, and `ruff check`, `ruff format --check` and `mypy` were clean on that tree.
  - **Baseline full gate.** The release gate of 16.12.30 at `f1aa3add` (same host, 18 jobs): `Ran 6113 tests in 403.1s across 127 modules (0 failed)`, from its log and its 127 timing records. It was not re-run here. Its tree differs from `d17773ce` only by the release commit, and that commit touches no test or tool.
  - **Writes outside the evidence directory.** One empty scratch file, `/tmp/x`, was created by a redirect while the patches were being split. It was deleted at once. Every test child used a fresh `TMPDIR` under the system temporary directory, as the gate's own children do.
- **Subjects measured:** 3 (Per-test economics) for six of the eight slowest modules of the release gate. The other two, `tests.test_round_close_outcome_recovery` and `tests.test_delivery_flow_e2e_2`, were read only from the timing log. 6 (Gate scope) for the staged-role report gate and the dispatcher's targeted gate, from their recorded logs plus a reproduction of the report gate's staged run and this report's own dispatcher run. 2 (Flakiness) only as far as one full run's red set reaches.
- **Subjects NOT MEASURED:** 1 (Pyramid shape), 4 (Host reproducibility) and 5 (Lane assignment), because the operator scoped this run to wall clock. `docs/audits/tests-review-report-v1.md` and `-v2.md` hold the last readings, cited as history only.

## Summary

The full gate is not bounded by its slowest module alone. At the 16.12.30 release it summed 5,827 CPU-seconds over 18 cores, a floor of 324 s, and its one-minute load rose to 34. It is CPU-bound, so splitting modules only moves the long pole. A cut has to remove work.

Three whole-corpus sweeps are the long poles. Each one replays every committed lifecycle report through Git, one subprocess per question, and most of those questions repeat:
- `test_every_recorded_probe_waiver_still_names_a_live_defect` makes 11,545 `git` spawns, 77% of them repeats (CR-01);
- the admission sweep and the bound-dispatch sweep make 8,951 and 7,479, and they re-run the same provenance reads per report (CR-02).

Every remaining `git` spawn forks the test process. The fork costs parent CPU in proportion to its resident set, and `posix_spawn` would avoid that (CR-03).

All three repairs keep every assertion. Applied together and measured end to end, the full gate fell from 403.1 s to 289.1 s and from 5,827 to 4,519 CPU-seconds, with 0 failures. The targeted gate is cut by the same repairs: its recorded long poles are the same three modules. It was not re-run here. The staged-role report gate costs 34 s, and 16 s of that is two sweeps that read the whole corpus before narrowing to the one staged file. Narrowing first takes that module from 19.4 to 3.5 s (CR-04).

## Subject verdicts

| # | Subject | Verdict | Reading | Command |
|---|---------|---------|---------|---------|
| 1 | Pyramid shape | NOT MEASURED | outside the operator's scope | none |
| 2 | Flakiness | holds (this run) | the one full run's red set was empty, so the detection method has nothing to re-run. v3 `CR-04` (SIGINT) was not re-measured | the full gate above |
| 3 | Per-test economics | weak | In 5 of the 8 slowest modules, one or two tests carry 71–86% of module time. Every dominant test is bound by `git` subprocess count, not by sleeps: no `time.sleep` in `tests.test_report_content_contract*`, `tests.test_outcome_measurement_recovery`, `tests.test_round_close_outcome_recovery_2` or `tests/outcome_recovery_fixture.py`. | `pertest.py <module>` per module; `grep -c 'sleep(' <file>` |
| 4 | Host reproducibility | NOT MEASURED | outside the operator's scope | none |
| 5 | Lane assignment | NOT MEASURED | outside the operator's scope. `references/gate-depth.md` admits no depth below `full`, and no lane move is proposed here | none |
| 6 | Gate scope | weak | The targeted gate's recorded long poles are the three corpus-sweep modules: `v114-CR-01` 322.3 s, `v117-CR02` 367.9 s, `v118-CR-01` 383.6 s, each led by `tests.test_report_content_contract` at 295.0–322.4 s. For the staged report gate, see `### Subject 6` | `grep -E '^ +[0-9.]+s  tests\.' <commit log>` |

### Subject 3: the six outputs for the measured modules

Per-test wall clock comes from `pertest.py` on an otherwise lightly loaded host (load 2–13). Under coverage, the reading is marked `cov`; plain reads with no coverage. These are not gate wall clocks, which ran at load up to 34.

| Module (mode) | Tests | Mean / median (s) | Deviants (> p90 and > 10 s) | 80% set | 90% set |
|---|---|---|---|---|---|
| `tests.test_report_content_contract` (cov) | 212 | 1.234 / 0.0055 | `NoncanonicalPayloadWaiverTests.test_every_recorded_probe_waiver_still_names_a_live_defect` 185.9; `DiffReviewEvidenceInReportsTests.test_every_post_rule_implementation_or_verification_report_binds_its_review` 13.0; `ClaimResolutionBindingTests.test_every_post_rule_report_binds_unadmitted_writer_deviations` 13.0 | those 3 | 10 tests |
| `tests.test_report_content_contract_2` (cov) | 131 | 1.792 / 0.0049 | `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` 202.4 (86% of the module) | that 1 | 2 tests (+ `test_the_recorded_admission_exception_still_names_a_live_defect` 8.2) |
| `tests.test_report_content_contract_3` (plain) | 63 | 2.682 / 0.0003 | `BoundDispatchReportTests.test_new_verification_reports_bind_the_actual_dispatch` 120.4; `ImplementationAuthorshipBindingTests.test_new_implementation_reports_require_a_final_signer` 21.8; `GuideFindingCoverageTests.test_the_live_prospective_guide_sweep_is_clean` 15.2 | first 2 | those 3 |
| `tests.test_terminal_owner` (plain) | 47 | 3.021 / 2.260 | `TerminalOwnerTests.test_real_staged_role_gate_checks_the_external_terminal_ledger` 27.8 | 22 tests | 28 tests |
| `tests.test_outcome_measurement_recovery` (plain) | 12 | 9.248 / 7.358 | three tests at 20.8–23.2, plus a 21.1 s `RecoveryCommittedEvidenceTests` class fixture outside any test | 6 tests | 8 tests |
| `tests.test_round_close_outcome_recovery_2` (cov) | 3 | 71.6 / 71.8 | all three (58.6–84.3) | all 3 | all 3 |

- **Waits.** None of the dominant tests waits. `tests/test_terminal_owner.py` holds two 0.02 s poll sleeps and one fixture delay read from `TERMINAL_FIXTURE_DELAY`, and none of them is in a deviant.
- **Slow by construction.** Legitimately expensive, so a lane question and not a repair:
  - `test_real_staged_role_gate_checks_the_external_terminal_ledger` runs the real staged-role readers in a child.
  - Each `tests.test_round_close_outcome_recovery_2` test drives the production `round_close` publish and terminal routes over a real fixture history: setUp 2.2 s, `publish()` 33.4 s and 3,380 `git`, `terminal()` 42.4 s and 3,110 `git` (`phases.py`, plain).
- **Why the deviants cost what they cost.** cProfile, plain, one test each:
  - The waiver test spends 92.4 of 107.4 s in `subprocess.run`, over 11,546 calls; `fork_exec` alone is 33.5 s.
  - The admission sweep spends 102.3 of 128.3 s in `subprocess.run`, over 8,952 calls. `fork_exec` is 39.2 s, process sys time 63.3 s, and 5,979 of those calls come from `tools/worker_terminal_record.py` `_git_bytes`.
  - `tests.test_round_close_outcome_recovery_2.…test_terminal_requires_fresh_independent_goal_assessment` makes 7,892 spawns. 7,834 are `git`, and only 58 are the fixture's own: `tools/round_close.py` `_read_step` makes 2,560 `git show`, `_committed_blob` 1,315 and `context_packet._git` 1,060.

### Subject 6: the staged-role report gate

- **What it runs.** The dispatcher runs a report's gates one after another (`tools/lifecycle_gate_dispatch.py` `_run_fixed`). `markdown-report-reader` is one serial `python3 -m unittest tests.test_report_content_contract tests.test_report_content_contract_2 tests.test_report_content_contract_3` under `LIFECYCLE_GATE_SCOPE=staged-artifact` (`GATE_COMMANDS[GateId.REPORT_READER]`).
- **It is the staged gate's cost.** The recorded staged commits print `Ran 349 tests` in 31.755 s (`commit-trv3.log`), 32.562 s (`commit-g346.log`), 36.803 s (`commit-verify-gu-rm3.log`) and 42.022 s (`commit-g348.log`). Every other reader in those logs takes 0.04–7.7 s.
- **This report's own staged run.** `/usr/bin/time -p python3 tools/lifecycle_gate_dispatch.py --root . --path docs/audits/tests-review-report-v4.md --execute`, run on this report's previous staged draft, exited 0 in 41.97 s wall clock. Its `markdown-report-reader` took `Ran 349 tests in 33.583s`, and the other three readers 0.169–1.809 s.
- **Where its time goes.** This report was staged in `clone`, and the reader's environment was reproduced: the dispatcher's scope variable plus `LIFECYCLE_GATE_STAGED_PATHS='["docs/audits/tests-review-report-v4.md"]'`. The serial run took 34.2 s for 349 tests. The modules take 5.8 s, 7.4 s and 19.1 s alone.
- **Two corpus sweeps read the whole corpus before narrowing.** Two `corpus-sweep` tests in `_3` are 16.3 s of its 19.4 s: `ImplementationAuthorshipBindingTests.test_new_implementation_reports_require_a_final_signer` 11.0 s and `BoundDispatchReportTests.test_new_verification_reports_bind_the_actual_dispatch` 5.3 s. They narrow to the staged subject only after `implementation_authorship_subjects` and `bound_dispatch_report_corpus` have walked every stage-0 report under `docs/`. The first also spends one `git log --diff-filter=A` per prospective implementation report, 87 `git` in total.
- **Not proposed: running the three modules in parallel.** It would take the reader to its slowest module, 19.1 s. But each gate's argv is digest-bound into receipts (`argv_sha256` over `GATE_COMMANDS`). The narrowing in CR-04 gets more than that saving without touching the dispatcher.

## Findings

| ID | Subject | Severity | Location | Reading | Repair |
|----|---------|----------|----------|---------|--------|
| CR-01 | 3 | medium | `tests/test_report_content_contract_2.py` `git_regular_file_blob`, reached from `tests/test_report_content_contract.py` `NoncanonicalPayloadWaiverTests._live_violations` through `report_payload_violations` | **The full gate's long pole repeats three Git reads per probe row.** `test_every_recorded_probe_waiver_still_names_a_live_defect` is 185.9 s of its module's 262.4 s (cov). That module is the release gate's slowest at 403.1 s, and the targeted gate's slowest at 295.0–322.4 s in `v114`/`v117`/`v118`. The test spawns 11,545 `git`, and only 2,586 distinct argvs. `git_regular_file_blob` runs `cat-file -t`, `ls-tree` and `cat-file blob` for each of 3,013 probe rows, and the rows of one report share their result commit and target. Every argument is a full 40-hex SHA, so each answer is content-addressed. | **Memoize the reader:** `@functools.lru_cache(maxsize=32)` on `git_regular_file_blob` (`fix-CR-01.patch`). A failing read raises, and `lru_cache` stores no exception, so every refusal still reaches its caller. Both callers pass a full SHA: `report_result_commit` admits exactly 40 hex characters, and the tree test passes `rev-parse HEAD^{tree}`. Measured against `base` at the same moment, plain: 146.6 → 65.0 s, spawns 11,545 → 5,038, CPU 142.0 → 63.1 s. Under `/usr/bin/time`: 125.1 → 83.9 s, maximum RSS 246 → 280 MB. `maxsize=4096` reads 80.8 s at 342 MB, so the small bound keeps nearly all of the saving. Size: 1 line added, one test file. **Inline fit: yes by size** (≤3/≤3, one file, an executable `Read how`); as a tests-review CR it is admissible inline only through G-64. |
| CR-02 | 3 | medium | `tools/worker_terminal_record.py` `_writer_provenance` (the three base-ordering `merge-base` scans) and `_blob_commits`; the sweeps `tests/test_report_content_contract_2.py` `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` and `tests/test_report_content_contract_3.py` `BoundDispatchReportTests.test_new_verification_reports_bind_the_actual_dispatch` | **Two corpus sweeps re-derive the same provenance facts once per report.** The admission sweep is 202.4 s of its module's 235.5 s (cov); the bound-dispatch sweep is 120.4 s of 169.1 s (plain). Each replays `protected_runtime_record.validate_record` over the post-rule verification reports. In the admission sweep, `_git_bytes` runs 5,979 times for 3,176 distinct argvs. The top repeats are `merge-base --is-ancestor X X`, from the O(n²) base-ordering scans that bypass the existing scoped memo `_READ_MEMO`. `_identity_git` runs 868 times for 376 distinct argvs, including the same full-history `git log --raw … <HEAD sha>` from `_blob_commits` 124 times, 17.6 s cumulative. `_READ_MEMO` is active only inside `outcome_measurement_recovery.validate_report`, never in these sweeps. | **Route the repeated full-SHA reads through the existing memo and open it for the two sweeps** (`fix-CR-02.patch`). The three scans call `_memoized_git_bytes`; every base reaching them was already read by `_commit_tree`, which refuses a non-full SHA. `_blob_commits` reads through a new `_memoized_identity_git` when its commit is a full SHA. Each sweep enters `patch("tools.worker_terminal_record._READ_MEMO", {})`. Outside an open memo nothing changes. Measured against `base` at the same moment, plain: admission sweep 197.8 → 140.4 s (spawns 8,951 → 6,127), bound-dispatch sweep 165.6 → 126.4 s (7,479 → 5,169). A wider prototype that memoized every HEAD-free full-SHA read of both helpers read 190.5 → 134.3 s, so the narrow form keeps nearly all of the saving. Size: 18 added and 4 removed in `tools/worker_terminal_record.py`, plus 1 and 2 added lines in the two test files. **Inline fit: no** (a production file over 3 lines, and three files). |
| CR-03 | 3 | medium | `tests/__init__.py` (the suite's single entry point, already the place that makes every `git` spawn cheaper) | **Every bare-`git` spawn forks the whole test process.** CPython uses `posix_spawn` only when the executable is a path and `close_fds` is false: `subprocess._HAVE_POSIX_SPAWN_CLOSEFROM` is `False` on macOS, and every `git` call in the suite passes a bare `"git"`. The fork's parent cost grows with the resident set. `spawnbench.py`, 300 `git rev-parse HEAD` calls with the developer `git`, gave fork / `posix_spawn` parent CPU per spawn of 1.15 / 0.20 ms at 50 MB, 6.72 / 0.21 ms at 600 MB and 16.53 / 0.19 ms at 1.5 GB. The dominant sweep holds 460 MB under coverage (`/usr/bin/time -l`), with 81.9 s of sys time over 8,952 spawns. | **Route each eligible bare-`git` `Popen` through `posix_spawn`** (`fix-CR-03.patch`). Eligible means a list argv starting exactly `"git"` and none of `cwd`, `pass_fds`, `preexec_fn`, `close_fds`, `executable`, `process_group`, a new session, user, group or umask. For such a call, `executable` becomes the `git` that the call's own `os.get_exec_path(env)` resolves, which is the program `execvp` would run, and `close_fds` is set false. The argv is untouched, and every Python descriptor is non-inheritable (PEP 446). Off Darwin, or without `posix_spawn`, nothing changes. Measured with the same rule in an evidence harness against `base` at the same moment, plain: the admission sweep 182.4 → 129.8 s (parent CPU 89.0 → 31.8 s), and `tests.test_round_close_outcome_recovery_2.…test_terminal_requires_fresh_independent_goal_assessment` 98.1 → 78.4 s (parent CPU 23.1 → 9.5 s), spawn counts unchanged. With the patch itself and a 600 MB ballast, parent CPU fell from 11.48 to 0.68 ms per spawn and wall clock from 17.48 to 5.60 ms. `tests.test_git_spawn_census`, `test_suite_entrypoint_contract`, `test_worker_terminal_record`, `test_recovery_read_memo`, `test_concurrent_test_run`, `test_host_gate_lock` and `test_install_contract` pass, 228 tests. Size: 49 added lines in one test-support file. **Inline fit: no** (over 3 lines). |
| CR-04 | 6 | low | `tests/test_report_content_contract_2.py` `implementation_authorship_subjects` and `bound_dispatch_report_corpus`, called from `tests/test_report_content_contract_3.py` `ImplementationAuthorshipBindingTests.test_new_implementation_reports_require_a_final_signer` and `BoundDispatchReportTests.test_new_verification_reports_bind_the_actual_dispatch` | **The staged-role report gate walks the whole corpus to validate one file.** Both sweeps are `corpus-sweep`, so the staged gate runs them for every staged lifecycle report. They read every stage-0 report under `docs/`, plus one `git log` per prospective implementation report, and only then keep the staged subject. Staged-scope `tests.test_report_content_contract_3` takes 19.4 s of the reader's 34.2 s serial run, and these two tests are 16.3 s of it. | **Narrow before the walk:** each helper takes `only=` (the staged subject) and skips every other record before reading it. Each test computes `staged_subject_paths()` first and passes it (`fix-CR-04.patch`). With no staged subject, `only` is `None` and the whole-tree sweep is byte-for-byte the old path. Measured against `base` at the same moment, this report staged in both: `Ran 62 tests in 19.431s` → `3.498s`, own CPU 13.3 → 1.8 s, `git` 435 → 354. All 62 per-test outcomes are identical, 8 skipped each. The `markdown-report-reader` gate falls from about 34 s to about 18 s per staged report. A staged implementation or verification report was not measured. Size: 13 added and 5 removed lines across two test files. **Inline fit: no** (two files, over 3 lines). |
## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/tests-review-report-v4.md#CR-01` | `git` processes `tests.test_report_content_contract` spawns, as the repository's census counts them | `python3 tools/git_spawn_census.py --module tests.test_report_content_contract --max-processes 100000 --json`, field `git_processes` | 14,376 at `d17773ce`; 7,869 with `fix-CR-01.patch` alone (212 tests both) |
| `docs/audits/tests-review-report-v4.md#CR-02` | `git` processes `tests.test_report_content_contract_3` spawns, as the repository's census counts them | `python3 tools/git_spawn_census.py --module tests.test_report_content_contract_3 --max-processes 100000 --json`, field `git_processes` | 8,496 at `d17773ce`; 6,186 with `fix-CR-02.patch` alone (63 tests both) |
| `docs/audits/tests-review-report-v4.md#CR-03` | whether importing the suite's entry point routes bare-`git` spawns through `posix_spawn` | `python3 -c "import sys; sys.path.insert(0, '.'); import tests; print(getattr(tests, 'GIT_SPAWN_WITHOUT_FORK', None))"` from the repository root on Darwin | `None` at `d17773ce`; `True` with `fix-CR-03.patch` |
| `docs/audits/tests-review-report-v4.md#CR-04` | `git` processes staged-scope `tests.test_report_content_contract_3` spawns for one staged source report | `LIFECYCLE_GATE_SCOPE=staged-artifact LIFECYCLE_GATE_STAGED_PATHS='["docs/audits/tests-review-report-v4.md"]' python3 tools/git_spawn_census.py --module tests.test_report_content_contract_3 --max-processes 100000 --json`, field `git_processes` | 435 at `d17773ce` with this report staged; 354 with `fix-CR-04.patch` (the same run printed `Ran 62 tests in 19.407s` and `3.420s`) |
## End-to-end reading of the three repairs together

The full gate in `clone`, with all three patches, against the 16.12.30 release gate:

| Reading | Release gate (`f1aa3add`) | All three patches (`d17773ce` + patches) |
|---|---|---|
| Wall clock | 403.1 s | 289.1 s |
| Sum of module CPU | 5,827 s | 4,519 s |
| Sum of module wall clock | 7,192 s | 5,185 s |
| Maximum one-minute load at a module's end | 34.2 | 23.5 |
| Slowest module | `tests.test_report_content_contract` 403.1 s | `tests.test_round_close_outcome_recovery_2` 233.2 s |
| `tests.test_report_content_contract` / `_2` / `_3` | 403.1 / 332.9 / 300.4 s | 117.8 / 121.8 / 152.8 s |
| Tests, failures | 6113, 0 | 6113, 0 |

- **Attribution.** CR-01 and CR-02 touch only the three corpus-sweep modules.
- **CR-02 has a second path.** `outcome_measurement_recovery.validate_report` already opens `_READ_MEMO`, so CR-02 also reaches the outcome-recovery modules there.
- **The other modules fell by CR-03.** They dropped 20–27% in CPU, for example `tests.test_round_close_2` 183.3 → 140.0 s and `tests.test_terminal_owner` 232.0 → 184.3 s. Only CR-03 reaches them, apart from that `validate_report` path.
- **The two baselines are not one tree.** The release gate is a different run at a different moment, not a same-moment A/B. The per-finding rows above are same-moment A/B readings.

## Risk reading

The cost this report addresses is the one the operator named. Its history is in the coordinator's own gate logs under the evidence directory:
- **Before 16.12.28.** From 2026-11-16 to 2026-11-25, eight release full gates took 3,232–4,330 s, and the targeted gates of the pragmatic rounds took 2,720–3,804 s.
- **From 16.12.28.** From 2026-11-26 18:57 the full gates took 403–703 s, and the targeted gates 322–384 s. In every targeted log read (`v114-CR-01`, `v117-CR02`, `v118-CR-01`), the slowest module is `tests.test_report_content_contract`, and the next two are `_2` and `tests.test_round_close_outcome_recovery_2`.
- **This report does not explain the 16.12.28 step.** It is cited only as the reason the current figures, not the older ones, are the baseline.

## Out of scope, routed elsewhere

| Observation | Owner | Why not a row here |
|---|---|---|
| `tools/round_close.py` resume and terminal routes read committed artifacts one subprocess per blob: `_read_step` 2,560 `git show`, `_committed_blob` 1,315, `context_packet._git` 1,060 in one 7,892-spawn test. Real consumers pay this fan-out too, and a batched `cat-file --batch` reader is the obvious shape | `/extended-code-review` | a property of the implementation; CR-03 only makes each of these spawns cheaper |
| `tests.test_report_content_contract_2`'s admission sweep and `tests.test_report_content_contract_3`'s bound-dispatch sweep both run `direct_protected_admission_corpus_errors` over the same post-rule verification reports, in two processes; the second adds only the v2 payload-binding check | `/pragmatic-review` | the only way to stop paying twice is to merge or remove one sweep, which is a removal decision |
| The three `tests.test_round_close_outcome_recovery_2` tests each rebuild the same fixture and run the same default `publish()` (33.4 s, 3,380 `git` each) before diverging | none yet | sharing it is not shown safe: the fixture binds absolute record, ledger and runtime paths. With no measured repair, there is no row |
| v3 `CR-03`, no per-test durations in the timing record, is still open; this review needed an out-of-tree runner to answer the operator's first question | `docs/audits/tests-review-report-v3.md#CR-03` | already a finding; cited, not duplicated |

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`
- State: `reviewed`
- Evidence: `d17773ce383fd23fb68c0919fe835a263a8567e2`
- Next: `/impl-guide docs/audits/tests-review-report-v4.md`
