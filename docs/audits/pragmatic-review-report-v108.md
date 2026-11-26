# Pragmatic Review — v108

## Review moment
- **Date:** 2026-11-26 20:20:25
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 48d9cb87d1bec36cabbd4b7ef03c48d85b37ee8e — docs: record G-306/G-307 (the guardian wrapper runs from an installed copy outside every Codex workspace)
- **Scope:** the one-full-gate-per-host lock and the suite's parallelism on the new host, taken under the standing G-162 route.
  - **The question.** The operator asked in this session's chat on 2026-11-26, verbatim: "jako ze jestesmy na nowej poteznej maszynie to tez mozesz zdjac ten limit jednego gatu na raz, w ogole mozna zaczac pracowac nad paralelizacja testow tez".
  - **Subjects read:**
    - `tools/host_gate_lock.py` (500 lines), `tools/concurrent_test_run.py` (740 lines);
    - the lock's callers in `tools/lifecycle_gate_dispatch.py` (`targeted_gate` and the integration gates), `tools/round_evidence.py` `gate-run` and `tools/protected_workspace.py`;
    - `tests/__init__.py` (`isolate_host_gate_lock`, `install_developer_git_on_path`);
    - `tests/test_concurrent_test_run.py` (`TimingLogReadBackTests`, `ChildRusageTests`).
  - **Rules read:**
    - `references/runtime-execution.md` `## Cross-invocation concurrency`;
    - `references/full-measurements.md` "One gate block per host";
    - `references/inline-repair.md`.
  - **Host.** mac-mini-bot, Apple M5 Pro, 64 GiB, arm64.
    - `sysctl hw.physicalcpu` reads `18`; `hw.perflevel0.physicalcpu` reads `6` and `hw.perflevel1.physicalcpu` reads `12`.
    - `kern.maxprocperuid` is 10,666; the highest process count sampled during any run was 1,134.
  - **Where readings ran:** `git clone --shared` clones of the toolkit checkout under `…/c30-next-20261116/v108/`.
    - The clones were at `be082a1f5eb9a19c5cf86a7f4a4a0ca69e6eaa1d` for every reading marked "HEAD". `git diff --name-only be082a1f 48d9cb87 -- tools tests references` is empty: the only change since is one added `docs/audits` decision register.
    - Earlier readings at `0497ea382a8ec468b1ec2f2ac64cd3dec9913785`, taken before the 18:11 host incident, are reused where noted.
    - Each run's stdout, stderr, `/usr/bin/time -l` output and per-module timing log are in `logs/<label>.*`. The 5 s samples of load, free memory, swap and process count are in `logs/<label>-load.tsv`. Every run used `--timing-log logs/<label>-timings.jsonl`, so the host's own `gate-timings.jsonl` was never written.
    - **Harness note.** Every run was launched in the background from zsh, so it ran at `nice 5` (zsh's `BG_NICE`). That holds for all the runs alike, so they can be compared with each other.
  - **Earlier work searched:**
    - `docs/diagnostics/20260929-1500-writer-environment-checks-and-host-gate-lock.md`;
    - `docs/audits/latest-changes-review-20261004-0902.md`, `docs/audits/tests-review-report-v2.md` and `docs/audits/merged-review-v8.md`;
    - `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-5`;
    - `docs/audits/operator-decisions-20261109-2033-v71-v72-join-16128.md`;
    - `git log -S` on `MODULE_TIMEOUT_SECONDS = 1800`, `_LOG_NEEDLES` and `the targeted gate in {root}`.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

On this host the lock costs little. One full gate takes 470.8 s here, against 2,688.7–3,949.5 s on the MacBook, so waiting for a whole gate now means waiting about eight minutes.

Two toolkit gates run at once in two clones, each with its own lock file, did not time out. Their highest one-minute load was 59.7 and their longest module took 652.1 s, against the 1,800 s bound. Memory stayed at least 88% free, with no swap. But each overlapped gate took 1.8–1.9 times as long as one run alone, and the pair saved only 4.8–8.2% against running the two one after the other. One gate already keeps the host's 18 cores busy.

Lifting the lock trades a short wait for a gate that runs twice as long. It also cannot be shown to cause no false red: one fixture-git flake reddened one paired run out of six and three unpaired runs out of nine.

The honest cut is the submission order, not the lock. The runner submits modules in discovery order, so the slowest modules start last. Submitting the longest recorded module first took the full gate from 470.8 s to 398.0 s at HEAD (−15.5%). Every gate that waits for the lock gains the same amount. That is one finding, CR-01. It reverses a recorded guide rule, so it does not fit the inline bound.

Further `_N` shards, more jobs than cores and performance-core affinity each buy nothing or cost time, as measured below. The 1,800 s bound does not limit any green run on this host.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | ⚠️ med. | `tools/concurrent_test_run.py` `run_gate`, which passes `modules` to `run_modules` in discovery order; the module docstring ("keeps no state between runs") and the `--timing-log` help ("Data only — never read back to decide anything") | **Every full gate pays 72.8 s for the order it submits modules in.** The default-order run at HEAD took 470.8 s (`logs/h-single.meta`). A list-schedule simulation over that run's own module durations reproduces it: 470 s. The same durations submitted longest first schedule in 364 s, which equals their sum divided by 18 jobs. With the order reversed by `fix.patch`, the measured run took 398.0 s (`logs/h-lpt2.meta`, rc 0, 6,057 tests). At `0497ea38` the same change measured 433.8 → 381.8 s (`logs/single2.meta`, `logs/lpt.meta`). The cause is that long modules are submitted after most short ones: `tests.test_outcome_measurement_recovery` (233.8 s) goes 83rd, `tests.test_terminal_effect_branch` (209.4 s) 94th and `tests.test_round_close_outcome_recovery` (210.5 s) 112th of 125. The run then ends on their tail. Every gate that waits for the lock gains the same 72.8 s. | No result changes: the same modules run, and the exit status still comes only from their results. A host with no timing log, or a module not yet recorded, keeps discovery order: the sort is stable and an unrecorded module counts as longest. Two contract sentences of this file stop being true and are rewritten in `fix.patch`. No test reddens. `tests.test_concurrent_test_run` shows the same single failure with and without the patch, the pre-existing CPU-burn failure named below (`test.log` Runs 1–2). `test_nothing_in_the_repository_reads_the_timing_log_back` skips `runner.__file__`, so it does not see this read. | **Recorded:** `merged-review-v7-impl-guide-20260904-1216.md#IMPL-5` rule 5, "The record is data, never a gate. No code path reads it back to decide anything … no stage gates on wall clock, because a mode that decides anything from elapsed time decides it from host contention." Reading the log only for submission order decides nothing the rule protects: the set of modules, the verdict and the bound are unchanged. A contended run's durations can only give a worse order, never a different result. It is still a reversal of a written rule, so the operator decides it. | **A small addition, priced:** +20/−4 lines in one file (`fix.patch`). It adds a 9-line `recorded_seconds(path)`, which keeps each module's last logged `seconds` and treats an unreadable log as empty, and one stable `sorted(...)` before `run_modules`. It also rewrites the docstring and help sentences above. `ruff format --check`, `ruff check` and `mypy` pass on the file (`test.log` Run 3). **Inline fit: no.** That bound allows 3 added and 3 removed lines, and reversing a guide rule is a judgment call, which `references/inline-repair.md` § Escalation sends to the full route. Route: `/add-to-cycle`, then an `operator-brief` that reverses IMPL-5 rule 5, then a guide. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v108.md#CR-01` | the order in which `run_gate` submits two modules when the timing log records `tests.a` at 1 s and `tests.b` at 9 s | From the repository root run `python3 -c "import sys,json,tempfile,pathlib,argparse;sys.path.insert(0,'.');import tools.concurrent_test_run as r;d=pathlib.Path(tempfile.mkdtemp());log=d/'t.jsonl';log.write_text(''.join(json.dumps(dict(module=m,seconds=s))+chr(10) for m,s in (('tests.a',1),('tests.b',9))));seen=[];r.run_modules=lambda root,mods,**k:seen.extend(mods) or [];r.write_timing_log=lambda *a,**k:None;r.repository_commit=lambda root:'x';r.missing_shards=lambda *a:[];r.run_coverage=lambda *a:0;r.clear_shards=lambda *a:None;r.report=lambda *a:None;r.run_gate(d,['tests.a','tests.b'],argparse.Namespace(timing_log=str(log),jobs=1,timeout=1.0,depth='full'));print(seen)"` | `['tests.a', 'tests.b']` at `be082a1f` (`test.log` Run 4b, clean clone); `['tests.b', 'tests.a']` with `fix.patch`; with an empty log the patched tree still prints `['tests.a', 'tests.b']` |

## Measurements

All readings are on mac-mini-bot.
- **Wall** is `/usr/bin/time` real time for the whole command.
- **CPU** is the user + sys time of the runner and its children.
- **Peak load** is the highest sampled one-minute load average.
- Free memory never fell below 86% in any run counted here, and swap stayed at 0.00 M.

| Run | Commit | Order, jobs, lock | Wall | CPU (user + sys) | Peak load | Longest modules | Result |
|---|---|---|---|---|---|---|---|
| `h-single` | `be082a1f` | discovery, 18, real host lock | 470.8 s | 2,486.7 + 2,990.9 s | 22.9 | `test_report_content_contract` 345.9 s, `…_2` 306.1 s, `test_terminal_owner` 279.2 s, `…_3` 273.4 s | 6,057 tests, 0 failed |
| `h-lpt2` | `be082a1f` + `fix.patch` | longest first, 18, real | 398.0 s | 2,561.4 + 3,131.7 s | 27.2 | `test_report_content_contract` 371.1 s, `…_2` 339.9 s | 0 failed |
| `h-lpt` | `be082a1f` + `fix.patch` | longest first, 18, real | 661.4 s | 2,408.8 + 2,945.9 s | 20.7 | `test_delivery_flow_e2e_2` 660.3 s, `test_delivery_flow_e2e` 609.8 s, `test_wave_driver_2` 540.3 s (usually 197, 140 and 180 s) | 0 failed; a stall, see below |
| `h-lpt27` | `be082a1f` + `fix.patch` | longest first, 27, real | 419.9 s | 2,532.1 + 3,171.4 s | 73.4 | `test_report_content_contract` 418.3 s | 0 failed |
| `hp-a` ‖ `hp-c` | `be082a1f` + `fix.patch` | longest first, 18 each, own lock files, concurrent | 757.9 s ‖ 757.7 s | 2,550.0 + 3,234.4 s ‖ 2,549.3 + 3,231.8 s | 59.7 | `test_report_content_contract` 606.8 ‖ 611.3 s | `hp-a` 0 failed; `hp-c` 2 FAIL in `tests.test_round_close_2`; no timeout |
| `single2` | `0497ea38` | discovery, 18, real | 433.8 s | 2,451.9 + 2,831.9 s | 25.0 | `test_report_content_contract` 341.7 s | 6,051 tests, 0 failed |
| `lpt` | `0497ea38` + patch | longest first, 18, real | 381.8 s | 2,519.3 + 3,076.4 s | 23.2 | `test_report_content_contract` 379.2 s | 0 failed |
| `pair2-b` ‖ `pair2-c` | `0497ea38` | discovery, 18 each, own lock files, concurrent | 796.2 s ‖ 797.6 s | 2,515.1 + 3,130.9 s ‖ 2,514.2 + 3,121.8 s | 58.2 | `test_report_content_contract` 652.1 ‖ 642.7 s | both 0 failed; no timeout |
| `j6` | `0497ea38` | discovery, 6 (the performance-core count), real | 1,257.1 s | 1,981.8 + 2,059.9 s | 16.5 | `test_delivery_flow_e2e_3` 618.6 s (usually 97 s) | 2 failed, see below |

**Not counted:**
- **`lpt27` at `0497ea38`.** It waited 233 s for another session's targeted gate, then ran across the 18:11 incident, and its runner reported 449.4 s. Its ERROR (`test_contradictory_ledger_guide_runs_are_refused`, `git commit` exit 128) was checked in isolation at HEAD: `tests.test_round_close_2` passed all 114 tests (`logs/isolated-reds-2.out`). `h-lpt27` replaces the reading.
- **The `sigign-*` runs.** A background `&` left SIGINT ignored, and the same two `tests.test_host_gate_lock` ERRORs appear in the single run and in both paired runs, so they come from the harness. The paired runs did show that three full gates can overlap. Another session's real gate (host log, `bde1d571`, 16:16 UTC, 0 failed, highest recorded load 68.5) ran beside them, and the sampled peak was 69.1 with no module timeout.

**The cost of overlapping, from the pairs.**
- **Longest first.** The pair took 757.9 s, against 2 × 398.0 = 796.0 s run one after the other: 4.8% less. Each gate took 1.90 times as long as alone.
- **Discovery order.** The pair took 797.6 s, against 2 × 433.8 = 867.6 s: 8.1% less. Each gate took 1.84 times as long.
- **Why so little.** One gate already keeps 14.3 cores busy on average (5,693.1 CPU s / 398.0 s), so a second gate has only about 4 idle cores to use.

**Intermittent reds on this host.**
- **Fixture Git.** `git add --all` or `git commit` exits 128 in a fixture repository, or a just-committed artifact is "unavailable at" its commit. It hit `tests.test_round_close_2` in `sigign-single`, `lpt27` and `hp-c`, and `tests.test_outcome_measurement_recovery` in `j6`.
  - **Rate.** Four of 15 full runs: one of the six paired runs, three of the nine unpaired.
  - **Load.** Peak load ranged from 16.5 to 59.7 across those runs.
  - **Alone.** Both modules pass alone (`logs/isolated-reds-2.out`). They also passed in an 18-module stress run at load 19.7 with Git stderr captured (`logs/gitprobe.out`).
  - **Status.** Neither load nor overlap is shown to cause it, and nothing rules them out.
- **Nested-gate stall.** In `h-lpt`, four modules that run nested gates (three delivery-flow modules and `tests.test_wave_driver_2`) took 3.0–4.4 times their usual time while the host's load fell to 3–5. `j6`'s `test_delivery_flow_e2e_3` did the same at 618.6 s.
  - **Not reproduced.** It did not happen in `h-lpt2`, which used the same order and seed. The four modules alone took 128.8 s together (`logs/e2e4.out`).
  - **Status.** The cause is unknown. It is not overload, because the load was low.

## Questions answered

1. **The suite on this host.**
   - **Default run.** 470.8 s at the default 18 jobs. CPU was 5,477.6 s, the peak load 22.9, and the long pole `tests.test_report_content_contract` at 345.9 s.
   - **Concurrent pair.** 796.2 / 797.6 s in discovery order and 757.9 / 757.7 s longest first. There was no module timeout and no memory or disk pressure. Free memory stayed at 88–89% in both pairs, swap at 0, and `df -h` read 272 GiB free after all runs. The pair showed one red that no single run at that moment showed (`hp-c`, the fixture-Git flake above).
   - **Should `physical_cores()` count performance cores only? No.** Six jobs took 1,257.1 s. Even scheduled longest first, that run's own durations need 803 s, about twice the 18-job run. With 27 jobs the run took 419.9 s against 398.0 s at 18. The current reading of `hw.physicalcpu` (18) is the right default. No change.
2. **The lock: option (c), keep it with the host-specific override it already has.**
   - **(a) Delete it: refused.**
     - **What was measured.** `docs/diagnostics/20260929-1500-…-host-gate-lock.md` § 2 records the overlap it was built against: load up to 221 on 12 logical CPUs, and a 3,504 s sweep. `latest-changes-review-20261004-0902.md` records the false red itself: "under host load average 340–560 … four per-module 1800 s timeouts and three timing failures".
     - **The rule.** A measured failure on record ends the removal question.
     - **Consumer gates.** The Flutter and docker SPA gates take the same lock on this host. Their load was not measured here, because the brief forbids touching them.
   - **(b) N slots: priced, not chosen.**
     - **Code.** About 20–30 lines in `tools/host_gate_lock.py`: try N lock files without blocking, and wait on all of them. Nesting already works, because a holder exports the path it actually holds. Then add a regression test.
     - **Rule text.** `references/runtime-execution.md`'s sentence "two full gate blocks never run at once regardless of checkout" has to change. That file is on the `review` family's mandatory path (20,518 B of headroom), so the change owes a two-pass context re-record. The diagnostic's "one gate block per host" and `full-measurements.md`'s pointer change too.
     - **Return.** A 4.8–8.1% throughput gain between toolkit gates, while the gate that started first finishes 360 s later.
     - **No false red.** That guarantee cannot be shown while the fixture-Git flake is live.
   - **(c) Keep one slot by default, with the existing override.**
     - **Price.** Zero lines. A waiting gate gives up at most one gate's wall clock, 398–471 s here, and the pair's 4.8–8.1% is forgone.
     - **The override already exists.** `PLUMBRULE_HOST_GATE_LOCK` names the lock file. A session that points it at its own file deliberately takes a second slot. The diagnostic's own Limits say so: "Two gates configured with different lock paths do not serialize".
     - **Nothing breaks.** It keeps the guarantee the lock was built for exactly as it stands.
3. **Parallelism.**
   - **The long pole.** `tests.test_report_content_contract`: 345.9 s alone in the run, 371.1 s longest first. The family's three modules hold 925 of the 6,546 module-seconds at HEAD.
   - **Longest first: −72.8 s (−15.5%).** Prototyped and measured as CR-01.
   - **Further `_N` shards: 0 s.** Halving the four longest modules in a longest-first simulation moves 398 s to 397 s and 364 s to 365 s, because the run is already as short as its total work divided by 18 jobs. Each shard is one more module with its own coverage shard, so `missing_shards` keeps its meaning and nothing is gained. Price: a new file per split, for no wall-clock gain. Not proposed.
   - **More jobs than cores: +21.9 s.** 27 jobs took 419.9 s against 398.0 s, and the long pole grew from 371.1 s to 418.3 s. Not proposed.
   - **Performance-core affinity: cannot be done here.** macOS gives a user process no way to pin to performance cores: `taskpolicy` can only clamp a process down (`-b`, `-c`). Limiting the run to the 6 performance cores is the 1,257.1 s `j6` reading. Not proposed.
   - **The 1,800 s bound: 0 s on any green run.** The longest module was 418.3 s alone and 652.1 s in a pair. The bound stays.
     - **History.** It is recorded as having caught real overload (`tests-review-report-v2.md#CR-02`, and v71's targeted gate timing out two modules).
     - **The MacBook.** Its runs still reach 1,331 s at 6 jobs.
     - **Lowering it** would only shorten a hang, and no hang was seen.
   - **What remains.** The next real saving is total work, not scheduling: sys CPU (3,131.7 s) exceeds user CPU (2,561.4 s), which is the cost of forking `git` and Python. That is the per-test cost question, which belongs to `tests-review` (subject 3). It is not one of the cheap cuts.
4. **Inline fit.** CR-01 does not fit, so it takes the guide route described in its row. Option (b), if the operator wants it, also takes an `operator-brief` and a guide: it changes code, a test and the rule text on a mandatory path.

## Open operator questions

1. **Reverse IMPL-5 rule 5 for submission order only (CR-01)?** The rule forbids reading the timing log back. Reading it only to order submission leaves every result unchanged and saves 72.8 s per full gate on this host. Recommended default: **yes**, through `/add-to-cycle` and an `operator-brief` that narrows rule 5 to "never to decide a result". The guide then decides whether `test_nothing_in_the_repository_reads_the_timing_log_back` keeps skipping the runner.
2. **Lift the lock to N = 2 slots (option b)?** Recommended default: **no**, keep option (c).
   - **The measured gain is small.** 4.8–8.1% between toolkit gates.
   - **The guarantee is unproven.** "No false red from overload" stays unproven while the fixture-Git flake is live.
   - **Where it could pay.** A consumer gate running beside a toolkit gate, which was not measured. If the operator wants that, the cheapest test is one deliberate overlap: a consumer session sets `PLUMBRULE_HOST_GATE_LOCK` to its own file for one gate, records both gates' results, and only then plans option (b).
3. **Who owns the two intermittent reds?** Recommended default: a `tests-review` run scoped to `tests.test_round_close_2`, `tests.test_outcome_measurement_recovery` and the delivery-flow modules. Each red should be explained before any overlap is admitted. This review proposes no fix for either, because both are defects and not subtractions.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `tools/host_gate_lock.py` and its five holders | 500 lines plus 874 test lines; a waiter waits at most one gate, 398–471 s on this host | the overlap it prevents is measured on the MacBook (load 221; four 1,800 s timeouts and three timing failures at load 340–560); on this host, two overlapping gates gain only 4.8–8.1% | `docs/diagnostics/20260929-1500-writer-environment-checks-and-host-gate-lock.md` § 2; `docs/audits/latest-changes-review-20261004-0902.md`; the `hp` and `pair2` rows above |
| the targeted gate taking the full host lock (`lifecycle_gate_dispatch.targeted_gate`) | one 233 s wait observed in this session (`logs/lpt27.err`) | a targeted gate can be large: v36's ran 63 modules in 3,927.2 s, and v71's timed out two modules at the 1,800 s bound under load | `operator-decisions-20261031-0954-v36-inline-repair.md`; `operator-decisions-20261109-2033-v71-v72-join-16128.md` |
| `MODULE_TIMEOUT_SECONDS = 1800` | 0 s on every green run here | it caught real overload, and the MacBook's modules still reach 1,331 s | `tests-review-report-v2.md#CR-02`; host `gate-timings.jsonl`, run of 2026-11-19 15:03 UTC |
| `physical_cores()` counting all 18 cores | none | 6 jobs: 1,257.1 s; 27 jobs: 419.9 s; 18 jobs: 398.0 s | `logs/j6.meta`, `logs/h-lpt27.meta`, `logs/h-lpt2.meta` |
| the `_2`/`_3` shards of the report-content family | 3 modules | they keep each module under the bound on the MacBook, where `…_2` was killed at 1,800 s; here they cost nothing, because longest-first scheduling absorbs them | `merged-review-v8.md` (`…-1951`'s 1,800 s kill of `tests.test_report_content_contract_2`) |

## Additive recommendations found and dropped

- **Raising the CPU-burn workload in `ChildRusageTests.test_a_cpu_bound_childs_own_cpu_time_is_reported` (`_BURN_SCRIPT`, 3,000,000 squares).** On a quiet M5 Pro the burn measures 0.076–0.082 CPU s against the test's `> 0.1`. So it fails alone and in the 6-job run, and passes only when a loaded host slows it down (`test.log` Runs 1–2, `logs/isolated-reds-2.out`, `logs/j6.err`). It is a host-speed false red. It belongs to `tests-review`, as a defect rather than a subtraction. A full run of 18 jobs on a quiet host can still go red on it.
- **Recording each module's start offset in the timing log.** Every record carries the same end timestamp, so a run's schedule can only be reconstructed by simulation. Dropped: the simulation reproduced every measured wall clock to within one second.
- **Checking `hw.perflevel*` in `physical_cores()`.** Dropped: the measurements above show the current count is right.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `48d9cb87d1bec36cabbd4b7ef03c48d85b37ee8e`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v108.md`
