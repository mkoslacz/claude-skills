# Tests Review — v3

## Review moment
- **Date:** 2026-11-26 21:32:34
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** `bafda534ebe7323fd3fa393d066119ef38dce9a9` — fix(round_close): start children through sys.executable as given, keeping the venv [v110 CR-01]
- **Target:** /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts (read in a `git clone --shared` of it at the same commit)
- **Reviewer:** Claude (tests-review skill)
- **Toolkit version:** 16.12.28

## Measurement boundary
- **Suite executed:** yes. The operator chose this run (D3-A, 2026-11-26). It covers the three host-dependent reds that `docs/audits/pragmatic-review-report-v108.md` measured and routed here in its `## Open operator questions` item 3 and its `## Additive recommendations found and dropped`.
  - **Host.** mac-mini-bot: Apple M5 Pro, 18 physical cores, 64 GiB, macOS 27.2, `git` 2.54.0 (Apple Git-157), `python3` 3.14.10.
  - **Tree.** A `git clone --shared` at `bafda534`, clean apart from the diffs named per run. Other sessions ran on the host throughout, at a one-minute load of 2–47.
  - **Full gate, once.** `PLUMBRULE_HOST_GATE_LOCK=<private file> /usr/bin/time -l python3 tools/concurrent_test_run.py --timing-log <file>` exited 1 after 485.45 s: `Ran 6058 tests in 484.3s across 125 modules (1 failed)`, peak load 36.9.
    - The tree carried a diagnostic-only diff. It wrote git's stderr to a log on every failing fixture `git` call and on every `is unavailable at` refusal in `tools/round_close.py`. It has since been reverted.
    - The one failed module is `tests.test_host_gate_lock` with 2 ERRORs. They come from how the run was launched, measured as CR-04.
  - **Named tests and single modules,** with exit status per command, in `## Subject verdicts`.
  - **Load stress.** 12 copies and then 16 copies of `python3 -m unittest tests.test_round_close_2` ran in parallel, each with its own `TMPDIR`. The first lasted 201 s at peak load 45.4, the second 580 s at peak load 41.0, and the second wrapped `git` to record the stderr of every non-zero exit.
    - The first batch ran from the toolkit checkout instead of the clone. A variable clash in the driver caused it, and only ignored `__pycache__` files were written.
  - **Git race probe.** A 90-line Python script ran outside the suite, in 16 parallel loops of 40 repositories × 16 commits.
- **Subjects measured:** 2 (Flakiness), for `tests.test_round_close_2`, `tests.test_outcome_measurement_recovery`, `tests.test_concurrent_test_run.ChildRusageTests` and `tests.test_host_gate_lock`. 3 (Per-test economics), only for the five nested-gate modules' stall.
- **Subjects NOT MEASURED:** 1 (Pyramid shape), 4 (Host reproducibility: toolchain pins), 5 (Lane assignment) and 6 (Gate scope). The operator scoped this run to three named reds. `docs/audits/tests-review-report-v1.md` and `-v2.md` hold the last readings, cited as history only.

## Summary

The three reds are three different things, and only one of them is explained.

The CPU-burn test is a host-speed false red. It asserts a fixed CPU threshold over a fixed amount of work, so a fast idle host fails it 3 times out of 3. A CPU-time-bounded burn makes it measure the child's own CPU time on any host (CR-01).

The fixture-Git flake could not be reproduced here, in 0 of 1 full gate, 28 parallel module copies and 10,240 probe commits. Its cause is not established. Every hypothesis the brief named was read and refuted, and one new candidate, git's detached auto-repack, was found, shown to run during fixtures, and stress-tested without a failure. What is established is that the suite throws away the only reading that names the cause: the fixture `git()` helper raises `CalledProcessError` without git's stderr. Every one of v108's four reds therefore says only "exit status 128" (CR-02).

The nested-gate stall was five modules, not four. Their CPU time fell below normal while their wall clock rose 3–12×, so they waited rather than computed. Neither lock named in the brief can serialize them, and the per-module timing record cannot say which test waited (CR-03).

A fourth red surfaced in this review's own full gate. Two host-gate-lock tests go red whenever the gate is started as a background job (CR-04).

## Subject verdicts

| # | Subject | Verdict | Reading | Command |
|---|---------|---------|---------|---------|
| 1 | Pyramid shape | NOT MEASURED | outside the operator's scope | none |
| 2 | Flakiness | broken | `ChildRusageTests` red 3/3 alone on an idle host (0.0974 / 0.0961 / 0.0945 against `> 0.1`) and green in the loaded full gate. The fixture-Git red was 4 of 15 full runs in v108, and here 0/1 full run, 0/28 parallel copies and 0/10,240 probe commits. Two `tests.test_host_gate_lock` tests were red 2/2 started as a background job (201.4 s) and green 2/2 in the foreground (2.95 s). | `python3 -m unittest tests.test_concurrent_test_run.ChildRusageTests` ×3; the full gate above; `../probe/stress.sh s2 16 tests.test_round_close_2 wrap`; `python3 race3.py <dir> 40` ×16; `zsh -c 'python3 -m unittest <the two tests> & wait $!'` |
| 3 | Per-test economics | weak | The persisted record is per module only: `child_command` has no per-test duration flag, and no record carries a start offset. The five stalled modules' CPU-to-wall ratio fell from 0.78–0.95 to 0.06–0.27. | `python3 -c "…print(r.child_command('tests.x', python='python3'))"`; v108 `logs/h-lpt-timings.jsonl` |
| 4 | Host reproducibility | NOT MEASURED | outside the operator's scope (toolchain pins). CR-04 is a launch-mode dependence, recorded under subject 2. | none |
| 5 | Lane assignment | NOT MEASURED | outside the operator's scope | none |
| 6 | Gate scope | NOT MEASURED | outside the operator's scope | none |

### Subject 2, fixture Git: what was read and ruled out

- **The four recorded reds.** They are in v108's `logs/sigign-single.err`, `logs/lpt27.err`, `logs/hp-c.err` and `logs/j6.err`.
  - Three are `git add --all` or `git commit -qm` exiting 128 in the shared `tests/test_round_close.py` `git()` helper. That covers three `RoundCloseReplanResumeTests` cases and `test_outcome_measurement_recovery`'s `setUp`.
  - Two are a just-committed path read back as `is unavailable at <HEAD>`. One comes from `_committed_text` (`git show HEAD:path`). The other comes from the `cat-file --batch` reader after `ls-tree` had listed the same path at the same HEAD.
  - None of them carries git's message.
- **index.lock or a concurrent writer to the same fixture.** Ruled out for the toolkit's own code.
  - Each fixture is a `tempfile.TemporaryDirectory()` under the module's own `pm-*` `TMPDIR`, and it stays reachable from the running test through `addCleanup`.
  - `tools/round_close.py` starts no thread, no `Popen` and no process pool, and every git call it makes is synchronous.
- **Shared HOME or git config, hooksPath, LFS filter.** Ruled out.
  - The global config sets only `filter.lfs.*`, credentials and user. No fixture writes a `.gitattributes`.
  - No test writes the real global or system config: every `GIT_CONFIG_GLOBAL` in `tests/` points at a fixture or the null device.
  - The global ignore file names two `.claude` paths.
- **PATH.** Ruled out. `tests/__init__.py` prepends a directory holding only a `git` link to the developer binary.
- **Timeouts.** Ruled out. The helper and `_committed_blob` pass no `timeout`, and a killed git returns a negative status, not 128.
- **Host file or vnode tables.**
  - The Virtualization VM holds 210,410 open files, and `kern.num_files` reads 219,907 against a maximum of 491,520.
  - `kern.free_vnodes` never fell below 21,523 in 2 s samples across the full gate.
  - `log show` from 16:30 to 21:10 holds no `table is full` and no `numvnodes` line. Its retention reaches 16:44, so it covers all four red windows.
- **New candidate: git's own detached maintenance.** Measured.
  - A commit whose repository holds more than one loose object under `objects/17/` starts a detached `git repack -d -l --cruft --cruft-expiration=2.weeks.ago --quiet --write-midx`. A 4-object repository is enough. Git 2.54's auto-maintenance chooses it, it runs alongside the fixture's next git calls, and later repacks delete the packs earlier ones wrote. Whether a fixture commit triggers it depends on object ids, so it is random per run.
  - The race probe forced one repack per commit, 10,240 times at load 47, and every add, commit, show and `cat-file` read back correctly.
  - **Not shown to cause the red.** `maintenance.auto=false` would remove it, but no measured failure licenses that as a repair yet.

### Subject 2, the stall: which modules, and what could serialize them

- **Five modules in v108's `h-lpt` run.** v108 named four. The rows are `h-lpt` against `h-lpt2`, same order and seed, wall/CPU in s:
  - `tests.test_delivery_flow_e2e_2` 660.3/124.0 against 262.8/189.5;
  - `tests.test_delivery_flow_e2e` 609.8/75.0 against 145.2/112.9;
  - `tests.test_wave_driver_2` 540.3/148.0 against 183.0/149.7;
  - `tests.test_delivery_flow_e2e_3` 360.1/67.6 against 120.9/101.8;
  - `tests.test_wave_driver_routes` 201.3/11.8 against 17.1/15.0 (11.8×).
- **They waited, they did not compute.** CPU stayed level or fell while wall clock grew. The one-minute load at their end was 2.4–5.4.
- **Not repeated here.** In this review's full gate the same five read 123.2–230.4 s.
- **The host gate lock cannot serialize them.** Under a live holder, `tests/__init__.py` `isolate_host_gate_lock` keeps the real lock and `tools/host_gate_lock.py` `hold()` returns `nested` without waiting. Under no holder, each process gets its own `mkdtemp` lock. Either way no two modules share a waitable lock.
- **No shared temporary lock was found either.** `tools/writer_checks.py` flocks a shared `/tmp/plumbrule-writer-checks/<brief digest>-<agent>.jsonl` with no timeout, but the name is unique per brief, so two modules never meet on one file. `references/scratch_workspace.py`'s registry flock is used by none of the five.
- **Is it a defect?** Not shown to be a defect of the suite. What is a defect is that no record can name the test that waited (CR-03).

## Findings

| ID | Subject | Severity | Location | Reading | Repair |
|----|---------|----------|----------|---------|--------|
| CR-01 | 2 | medium | `tests/test_concurrent_test_run.py` `ChildRusageTests._BURN_SCRIPT`, read by `test_a_cpu_bound_childs_own_cpu_time_is_reported` | **A fixed amount of work against a fixed CPU threshold.** `sum(i * i for i in range(3_000_000))` costs 0.0945–0.0974 CPU s on this host, idle, against `assertGreater(cpu_seconds, 0.1)`. That is red in 3 of 3 runs of `python3 -m unittest tests.test_concurrent_test_run.ChildRusageTests` at `bafda534`. The same test passed in this review's loaded full gate and in v108's 18-job runs, where contention slows the burn past 0.1 s. The verdict depends on host speed and load, not on `_run_child`. | **Burn to a CPU-time target instead:** `_BURN_SCRIPT = "import time\nwhile time.process_time() < 0.3: pass"`. `_run_child` reads 0.3010–0.3014 s three times; three module runs pass; `tests.test_concurrent_test_run` passes 54/54. The sibling negative fixture still holds, because the parent's own bracket stays near 0 while it waits. Size: 1 line removed, 1 added, one test file (`fix.patch`). **Inline fit: yes by size** (≤3/≤3, one file); a tests-review CR is admissible inline only through G-64. |
| CR-02 | 2 | medium | `tests/test_round_close.py` `git()` (the fixture helper that `tests.test_round_close*`, `tests.test_outcome_measurement_recovery`, `tests/outcome_recovery_fixture.py` and 15 other importing modules reach) | **The intermittent fixture-Git red cannot be classified, because the helper discards the one reading that names it.** `subprocess.run(..., capture_output=True, check=True)` raises `CalledProcessError`, whose message omits `stderr`, so every recorded red reads only `returned non-zero exit status 128`. Frequency: 4 of 15 full runs in v108 (`sigign-single`, `lpt27`, `hp-c`, `j6`) and 0 of 1 here. Every hypothesis in the brief was read and refuted, and so far one candidate is unproven (`### Subject 2, fixture Git`). Under the lens's rule a flake needs its isolation defect named before any quarantine, and this suite cannot yet name it. | **Make the next red name its cause.** Read with `check=False` and raise `AssertionError(f"git {arguments} {result.returncode}: {result.stderr}")` when git fails (`fix.patch`). Probe: before the patch `CalledProcessError False`; after it `AssertionError True` ('fatal:' in the message). `tests.test_round_close_2` passes 114/114 with the patch, the `ProseAssertionSubjectTests` sweep 10/10, and `ruff format --check` and `ruff check` are clean on both files. **When a red next appears,** classify its stderr and repair that class. If it is the detached repack, the repair is `maintenance.auto=false` in the fixture repositories. No quarantine is proposed. Size: 1 removed, 3 added, one test file. **Inline fit: yes by size**, subject to G-64 as for CR-01. |
| CR-03 | 3 | low | `tools/concurrent_test_run.py` `child_command` and the timing-log record | **The stall cannot be attributed to a test.** `child_command('tests.x')` is `[python, '-m', 'coverage', 'run', '--branch', '-m', 'unittest', 'tests.x']`: no per-test durations. Each record carries `seconds`, `cpu_seconds`, `load_before/after` and `inflight_at_start`, but no start offset and no per-test time. So v108's five-module stall (CPU/wall 0.06–0.27 against 0.78–0.95 normally) can only be called a wait, not located. | **Make the runner emit per-test durations first,** this subject's own repair shape. Add unittest's `--durations 0` (CPython 3.12+) to `child_command`, and persist the slowest-test lines and the module's start offset in the existing record. Then a repeat of the stall names its test. Size: about 15–25 lines in the runner plus its test. **Inline fit: no** (more than 3 lines, and the record schema changes). |
| CR-04 | 2 | low | `tests/test_host_gate_lock.py` `BoundAndReleaseTests.test_an_interrupted_waiter_leaves_the_holder_holding` and `SerializationTests.test_a_protected_gate_measurement_is_serialized_and_a_reading_is_not` | **The verdict depends on how the gate was launched.** A shell starts a background job with SIGINT ignored. One test sends SIGINT to a waiter child that inherited the ignore. The other sends SIGINT to its own process through `threading.Timer(1.0, os.kill, …)`, which raises no `KeyboardInterrupt` there. Started as `zsh -c '… & wait $!'`, both tests ERROR (exit 1, 201.4 s). In the foreground both pass (2.95 s). The same pair reddened this review's full gate and v108's `sigign-*` runs. | **Make each test set the SIGINT disposition it asserts on.** The child gets `preexec_fn` resetting SIGINT to `SIG_DFL`, and the in-process case installs `signal.default_int_handler` for its duration through `enterContext`/`addCleanup`. Nothing asserted changes. Size: about 3–6 lines in one test file; not prototyped. **Inline fit: not determined** (it may exceed 3 added lines). |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/tests-review-report-v3.md#CR-01` | exit status of the CPU-burn test class run alone on an idle host | `python3 -m unittest tests.test_concurrent_test_run.ChildRusageTests`, three times, one-minute load below 5 | exit 1 in 3 of 3 at `bafda534` (cpu_seconds 0.0974, 0.0961, 0.0945); exit 0 in 3 of 3 with `fix.patch` |
| `docs/audits/tests-review-report-v3.md#CR-02` | whether a failing fixture `git()` call carries git's own message | From the repository root in zsh or bash: `python3 -c $'import sys,tempfile\nfrom pathlib import Path\nsys.path.insert(0,".")\nimport tests.test_round_close as t\ntry:\n t.git(Path(tempfile.mkdtemp()),\'commit\',\'-qm\',\'x\')\n print("none")\nexcept Exception as e:\n print(type(e).__name__, "fatal:" in str(e))'`; proxy: substring `fatal:` in the raised message; negative control: the same command with the arguments `'init','-q'` (a git call that succeeds) -> `none` | `CalledProcessError False` at `bafda534`; `AssertionError True` with `fix.patch`; the negative control printed `none` on both trees |
| `docs/audits/tests-review-report-v3.md#CR-03` | the argv a module's child runs | `python3 -c "import sys;sys.path.insert(0,'.');import tools.concurrent_test_run as r;print(r.child_command('tests.x', python='python3'))"` | `['python3', '-m', 'coverage', 'run', '--branch', '-m', 'unittest', 'tests.x']` |
| `docs/audits/tests-review-report-v3.md#CR-04` | exit status of the two SIGINT tests started as a background job | `zsh -c 'python3 -m unittest tests.test_host_gate_lock.BoundAndReleaseTests.test_an_interrupted_waiter_leaves_the_holder_holding tests.test_host_gate_lock.SerializationTests.test_a_protected_gate_measurement_is_serialized_and_a_reading_is_not & wait $!'` | exit 1, `FAILED (errors=2)`, 201.4 s at `bafda534`; the same two tests in the foreground: exit 0, 2.95 s |

## Out of scope, routed elsewhere

| Observation | Owner | Why not a row here |
|---|---|---|
| `tools/round_close.py` `_committed_blob` and the `cat-file --batch` reader in the committed-report scan refuse with `is unavailable at <head>` and drop git's stderr, so a real consumer's refusal is as unclassifiable as the test's | `/extended-code-review` | a diagnostic gap in production code, not in the suite |
| Git 2.54's detached auto-repack runs inside every fixture repository whose `objects/17/` holds two loose objects, so background `git` processes outlive the test that started them | `/pragmatic-review` or a later tests-review once CR-02 has classified a red | not shown to cause any red, so no repair is licensed yet |
| v108 says four modules stalled; its own `h-lpt` timing log shows five (`tests.test_wave_driver_routes`, 11.8×) | `/pragmatic-review` (v108's owner) | a correction to another report's reading |

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`
- State: `reviewed`
- Evidence: `bafda534ebe7323fd3fa393d066119ef38dce9a9`
- Next: `/impl-guide docs/audits/tests-review-report-v3.md`
