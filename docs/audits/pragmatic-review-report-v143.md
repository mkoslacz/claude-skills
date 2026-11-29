# Pragmatic Review — v143

## Review moment
- **Date:** 2026-11-29 10:57:33
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached clone)
- **Commit:** f2a2c64aec58890058b44b8e2be2406c9b6f5de0 — release: 16.12.46 — the route for a product path outside an agent line is named
- **Scope:** the `git count-objects -v` comparison in `tests/test_round_evidence.py`, the fixture `RoundEvidenceTests._unadmitted_fixture` that both of its readers use, and the Git background activity that can move that reading. The `tests-review` lenses for flakiness and host reproducibility in `references/tests-review-areas.md` apply too.
  - **Subject.** The 16.12.46 release gate (`release-16146/gate-1/full-gate.log`, measured at `75fbad57`) failed `tests.test_round_evidence.RoundEvidenceTests.test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role`, subtest `case='repeat in this guide'`. Before the refusal it read `count: 22 … in-pack: 22 packs: 1 … prune-packable: 22`, and after it `count: 0 … in-pack: 22 packs: 1 … prune-packable: 0`. The same test passed alone 3 of 3 times, and the gate rerun was green.
  - **Toolkit text read:**
    - `tests/test_round_evidence.py`: `_unadmitted_fixture` (line 1759), `_unadmitted_capture_args`, `test_unadmitted_capture_reads_committed_trees_without_writing_objects` (1912), and `test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role` with its `assert_refusal` (2198, 2211).
    - `tools/round_evidence.py`: `git`, `capture` (4610, which returns into `_capture_unadmitted` at 4365 before the `hash-object -w` at 4762), and `_capture_unadmitted`.
    - `tests/__init__.py`: the `git` shim, the agent-CLI stand-ins and `spawn_git_without_fork`.
    - `tools/concurrent_test_run.py` `child_environment`, which gives each module its own `TMPDIR`.
    - `references/inline-repair.md` and `references/finding_guard.py` `inline_repair_bound`.
  - **Predecessors read:**
    - `docs/audits/tests-review-report-v3.md` `### Subject 2`. It measured that Git 2.54 starts a detached `git repack -d -l --cruft …` after a commit whose `objects/17/` holds more than one loose object, and it left `maintenance.auto=false` unlicensed: "no measured failure licenses that as a repair yet". CR-02 there predicted: "If it is the detached repack, the repair is `maintenance.auto=false` in the fixture repositories."
    - `docs/audits/code-review-report-v16.md`, "Run 1's failure". The same test failed on subtest `unadopted path outside scope`, "at the highest load of the session … It is reported, not explained."
    - The coordinator's run notes record a tempdir-cleanup flake (11-28 02:36: `tests.test_inner_redispatch` `test_amend_refusal_names_another_cycle_ledger`, `Errno 66`, `.git` not empty, 3 of 3 OK on rerun). The 16.12.38 entry lists "tempdir flake" as a watch item.
    - `git grep -n -i -E 'count-objects|loose object|maintenance' -- docs/audits/` shows no pragmatic report from v49 to v141 that carries this subject. v142 was being written in parallel on another subject and was not read.
  - **Where readings ran.**
    - A `git clone --shared` checkout under `…/c30-next-20261116/v143/clone`, detached at the reviewed commit.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK`, and used a fresh `TMPDIR` under the session scratchpad. Git was `2.54.0 (Apple Git-157)`, the binary the gate recorded (`/usr/bin/git`, sha256 `ed6f5284…`). No host or global Git configuration sets any `gc.*` or `maintenance.*` key.
    - The forced runs (R2, R5, R6) put a directory named `plumbrule-suite-git-force` first on `PATH`. Its `git` symlink points at a wrapper that writes two fresh loose blobs whose ids start with `17` before every `git -C ROOT commit`, then runs the real developer `git` with the same argv. That makes Git's own auto-maintenance choose the repack on every fixture commit. A pre-seeded `plumbrule-suite-agent-cli-force` directory holds refusing `claude`/`codex` stand-ins, so `tests/__init__.py` keeps the forcer first. No real `claude` or `codex` was started.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.46

## Summary

**The assertion reads Git's own housekeeping as well as the code under test.**
- `assert_refusal` and the sibling capture test compare `git count-objects -v` before and after a `capture --unadmitted` call, byte for byte. The property is real: `_capture_unadmitted` reads committed trees, while ordinary `capture` hashes working bytes with `hash-object -w`. A refused recovery must write nothing.
- But `count-objects -v` also prints how objects are stored (`count`, `in-pack`, `packs`, `prune-packable`). A repack moves those fields without adding or removing an object.
- Every fixture commit starts `git maintenance run --auto --quiet --detach` (R0: 1,368 of 1,368 commits). When two loose ids happen to share `objects/17/`, that process runs `git repack -d -l --cruft … --write-midx` in the background (R1). Its pack-write and prune-packed steps can fall on either side of the refusal.
- The gate's reading is exactly the window between those two steps. Before the refusal there were 22 loose objects that were also in the pack (`prune-packable: 22`). After it there were 0 loose objects, and `in-pack` was unchanged at 22. R1 reproduces the same transition in plain Git: `count: 4 … in-pack: 4 packs: 1 … prune-packable: 4`, then `count: 0 … prune-packable: 0`.
- The trigger depends on commit ids, so it is random per run and rare (R0: no repack in 270 unforced fixtures). It is now on record twice for this test: v16's run 1 and the 16.12.46 gate.

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** The fixture leaves Git's detached auto-maintenance running in a repository whose object store the test reads byte for byte.
- The repair adds one line to `_unadmitted_fixture`: `git("config", "maintenance.auto", "false")`, right after `git init`. The byte-for-byte comparison stays exact.
- Forced, the unpatched subject test fails 5 of 5 runs, with 19–21 subtests red. With the patch it passes 5 of 5 (R2, R5). A capture made to write one object still reddens 25 subtests on the patched tree (R7).

**Lens note.** This lens never adds, and the pin is an addition. It comes from the `tests-review` flakiness lens, as the brief directs. The subtraction is the background writer that the fixture never asked for.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | ⚠️ med. | `tests/test_round_evidence.py` `RoundEvidenceTests._unadmitted_fixture`: `git("init", "-q")` at line 1787 sets no maintenance config. Its two readers compare `git count-objects -v` around `capture --unadmitted`: `test_unadmitted_capture_reads_committed_trees_without_writing_objects` (lines 1925/1928) and `test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role` through `assert_refusal` (2216/2221, 21 refusal subtests). | **A false red in a release gate, and a rerun each time.** On record twice for this test: v16 run 1 (subtest `unadopted path outside scope`) and the 16.12.46 gate-1 (subtest `repeat in this guide`, `count: 22 … prune-packable: 22` ≠ `count: 0 … prune-packable: 0`). Each red cost one whole-tree rerun; gate-1 ran 09:24:20Z–09:28:14Z. Mechanism: every fixture commit starts a detached `git maintenance run --auto` (R0: 1,368 of 1,368). When two loose ids share `objects/17/`, it runs `git repack -d -l --cruft --cruft-expiration=2.weeks.ago --quiet --write-midx` (R1, which reproduces the gate's exact field shape in plain Git). The trigger rests on commit ids, so it is random per run. Unforced it is rare: no repack in 270 fixtures, 18-way parallel at load 11–13 (R0). Forced, the unpatched test reddens 5 of 5 runs, 21/21/21/21/19 subtests, each with the same signature (`count: 4 … prune-packable: 4` ≠ `count: 0 … prune-packable: 0`). The sibling test reddens 3 of 3 (R2, R6) | **Nothing that reads the property.** On the patch, forced: the subject test and its sibling pass 5 of 5 (R5). The property stays live: with `capture` monkeypatched to write one blob, the patched subject test fails 25 subtests, `count: 12` ≠ `count: 13` (R7). `tests.test_round_evidence` passes 234/234 (R8), and `ProseAssertionSubjectTests` 10/10 (R9). `tests.test_git_spawn_census` 42/42 is unchanged by one more fixture `git config` (R11). Nothing in production changes, and no other fixture changes | **For leaving maintenance on in this fixture: none.** The fixture sets only `user.email` and `user.name`. No comment or commit asks for Git maintenance. The assertion came with `a3f5eb3a`/`f778e2f0` (IMPL-1/IMPL-2, 2026-11-03), and neither names packing. **For the byte-for-byte comparison, kept.** It is the one reading that tells `_capture_unadmitted` (committed trees) from `capture`'s `hash-object -w` path (`tools/round_evidence.py:4762`). **For the repair:** `tests-review-report-v3.md` CR-02 named it in advance ("If it is the detached repack, the repair is `maintenance.auto=false` in the fixture repositories"), and that review's subject 2 held it back only until a red was classified. This red is classified. Searched: `git grep -n -i -E 'count-objects\|loose object\|maintenance' -- docs/audits/`, `git log -S'count-objects' -- tests/test_round_evidence.py` | **Subtract the background writer from the fixture repository.** In `_unadmitted_fixture`, right after `git("init", "-q")`, add `git("config", "maintenance.auto", "false")` with a two-line comment that names the cause. Pin: `test_the_unadmitted_fixture_repository_starts_no_automatic_maintenance` plants `seed 40\n` and `seed 78\n` (asserting that both ids start `17`). It then commits once with `-c maintenance.autoDetach=false`, so any auto-repack would run in the foreground. It asserts `packs`/`in-pack` stay `0`/`0` (unpatched control: `('0', '0') != ('2', '20')`, R4). `fix-CR-01.patch` numstat: `31 0 tests/test_round_evidence.py`. **Inline fit: yes by the bound** (R13: `inline_repair_bound` returns `None` for one added-only test file). As a pragmatic-review CR, the subject is admissible inline only through a G-64 admission into the running version; otherwise P1 or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v143.md#CR-01` | whether a commit in the `_unadmitted_fixture` repository can start Git's automatic repack | From the repository root run `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_the_unadmitted_fixture_repository_starts_no_automatic_maintenance`. This is an exact structural reading: unittest's own result line over `assertEqual` on the two planted ids' first two characters and on the `packs`/`in-pack` fields parsed from `count-objects -v`, after a commit whose auto-maintenance runs in the foreground | At `f2a2c64a` the test is absent: `FAILED (errors=1)`, `AttributeError: type object 'RoundEvidenceTests' has no attribute …` (R14). With `fix-CR-01.patch` it is `OK` (R3). With the patch minus the fixture's `maintenance.auto` line it is `FAILED (failures=1)`, `('0', '0') != ('2', '20')` (R4) |

## Questions answered

1. **(a) What the assertion protects, why it reads bytes, and what moved them** (`test.log` R0–R2, R6).
   - **The property.** `capture --unadmitted` turns a decided, committed delivery into a capture by reading committed trees (`_capture_unadmitted`). The ordinary path writes working bytes into the object store (`hash-object -w`, `tools/round_evidence.py:4762`). `git status --porcelain` plus `git count-objects -v` before and after pins that a refused or accepted unadmitted capture leaves no index change, no worktree change and no new object.
   - **Why byte for byte.** It is the simplest exact reading. But `-v` also reports the storage layout: `in-pack`, `packs`, `size-pack` and `prune-packable`. A repack changes those, and a prune-packed changes `count`, all without one object being written.
   - **Which activity.** Git's detached auto-maintenance, started by the fixture's own commits:
     - Every `git commit` starts `git maintenance run --auto --quiet --detach` (R0 trace: 1,368 commits, 1,368 such children).
     - With two loose ids under `objects/17/`, it runs `git repack -d -l --cruft --cruft-expiration=2.weeks.ago --quiet --write-midx`. Back-to-back reads in plain Git show `count: 4 in-pack: 0`, then `count: 4 in-pack: 4 packs: 1 prune-packable: 4`, then `count: 0 … prune-packable: 0` (R1). The middle state is the gate's "before"; the last is its "after". `in-pack: 22` equals all 22 objects of the `repeat` fixture's five commits, so the repack ran after the last one (`report the recovered writer`).
     - `gc.auto=0` does not stop it: the same commit still repacks (R15), so the trigger is not `gc --auto`'s loose-object threshold.
     - With `maintenance.auto=false` the same repository reads `count: 4 in-pack: 0 packs: 0` six times and again after 1 s, and no repack child is started (R1).
   - **Candidates ruled out.**
     - A sibling subtest's objects: each fixture is its own `tempfile.TemporaryDirectory`, and each module has its own `TMPDIR`. `in-pack` matched this fixture's own object count.
     - `core.fsmonitor`, `gc.auto` or `maintenance.*` from the host: `git config --show-origin --list` sets none of them. `tests/__init__.py` and `tools/concurrent_test_run.py` export no `GIT_CONFIG_*`.
     - Load alone: unforced, 18 parallel probe processes × 15 fixtures at load 11–13 produced no pack (R0). Load only widens the window once the id condition has started a repack.
   - **Reproduction under load, forced.** The wrapper plants two fresh `17…` blobs before each fixture commit, so Git's own auto-maintenance decides to repack (see `## Review moment`). The unpatched subject test reddened 5 of 5 runs, each listing 19–21 subtests, among them `repeat in this guide`. The sibling `test_unadmitted_capture_reads_committed_trees_without_writing_objects` reddened 3 of 3 (R2, R6).

2. **(b) The smallest repair that keeps "a refused recovery writes no object".**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines; a random false red in some gates, each costing a whole-tree rerun and a triage | keeps everything; leaves the drift source | refused |
   | D1: compare only `count` minus `prune-packable` | about +4 −2 lines in two tests | the loose count still falls when the repack prunes. A pack written by the fixture's own last commit can land between the reads, so the reading stays unstable | rejected |
   | D2: snapshot the object **set** (`git cat-file --batch-all-objects --batch-check`, or `rev-list --objects --all` plus loose names) | about +8 −4 lines | storage-independent, but the background repack still runs inside a directory that `TemporaryDirectory.cleanup` removes. `--cruft` can also move unreachable objects, so the set and its storage keep moving under the read | rejected |
   | D3: `gc.auto=0` in the fixture | +1 line | measured not to work: with `gc.auto=0` the same plain-Git commit still starts `maintenance`, `repack`, two `pack-objects` and `multi-pack-index`, and ends `in-pack: 4 packs: 1` (R15). The repack is not `gc --auto`'s, so its threshold is the wrong switch | rejected |
   | **D4 (CR-01): `maintenance.auto=false` in `_unadmitted_fixture`** | +3 lines (1 config, 2 comment) plus a 28-line pin | no background process in that fixture repository. The comparison stays byte for byte, so a real write still reddens it (R7) | proposed |
   | D5: suite-wide, `GIT_CONFIG_COUNT`/`KEY`/`VALUE` exported by `tests/__init__.py` | about +4 lines | would reach every fixture, the tempdir-cleanup candidate included. But it also enters every child's environment: probe children, `gate-run` environment records and the managed child boundary. Command-line config also outranks a fixture's own config. Too broad to verify without the whole-tree runner | rejected here; routed below |

3. **(c) The pin** (`fix-CR-01.patch`; one new test in `RoundEvidenceTests`).
   - `test_the_unadmitted_fixture_repository_starts_no_automatic_maintenance` is synthetic. Two fixed blobs (`seed 40\n`, `seed 78\n`) whose SHA-1 ids start with `17` provide Git 2.54's repack condition. The test asserts that precondition, so a change of object format or hash would show up as a failure rather than a vacuous pass.
   - `-c maintenance.autoDetach=false` makes any auto-repack run before `commit` returns. The reading is deterministic, with no sleep and no polling.
   - Control: with the fixture line removed it fails `('0', '0') != ('2', '20')` (R4). With it, it passes in 0.30 s (R3).
   - The pin uses `assertEqual` on parsed values, not `assertIn` on text, so `ProseAssertionSubjectTests` does not count it (R9).

## Readings

- **Mechanism:** `test.log` R0 (unforced load probe), R1 (plain Git) and R15 (`gc.auto=0` does not stop it). **Forced reproduction:** R2 (unpatched) and R6 (unpatched sibling). **Patched:** R3 (pin), R4 (pin control), R5 (forced, both tests) and R7 (property still live). **Pin at the reviewed commit:** R14.
- **Targeted tests** on the patched clone (one process and a fresh `TMPDIR` each):
  - `tests.test_round_evidence`: 234 tests, `OK`, 70.7 s (R8);
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests`: 10 tests, `OK` (R9);
  - `tests.test_git_spawn_census`: `OK` (R11).
- **Lint** on the patched clone (R10): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound** (R13): `inline_repair_bound([('31', '0', 'tests/test_round_evidence.py')], …)` returns `None`.
- **Patch application:** `git apply --cached --check fix-CR-01.patch` succeeds at `f2a2c64a`.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. The touched module, the prose sweep and the git-spawn census were run.
- **The unforced red was not reproduced.** 270 fixtures under load produced no natural repack. The finding rests on the gate's exact field signature, R1's plain-Git reproduction of that signature, and the forced runs.
- **The tempdir-cleanup flake** (`Errno 66`, `.git` not empty, in `tests.test_inner_redispatch`) fits the same mechanism: a detached repack writing under `.git` while `TemporaryDirectory.cleanup` walks it. It was not reproduced: 40 + 40 sequential and 18 × 30 parallel commit-then-`rmtree` races gave no error (R12). It is not part of CR-01, and its fixture is not changed.
- **Git's internal trigger rule was not read in source.** "Two loose ids under `objects/17/`" is the measured condition (tests-review v3 and R1), not a quotation of Git's code.
- The consumer repositories were not read.

## Open operator questions

1. **Should CR-01 land inline under a G-64 admission into 16.12.47**, as the bound admits, **or through P1?**
2. **Should the same `maintenance.auto=false` reach the other fixture repositories** (the tempdir-cleanup candidate first)? That needs either one measured red classified as this mechanism, or the suite-wide form (D5) measured under the whole-tree runner.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The byte-for-byte `count-objects -v` comparison in `assert_refusal` and the sibling capture test | two Git calls per check, on every refusal subtest and both iterations of the sibling test | it is the reading that separates the committed-tree route from `hash-object -w`. Weaker forms (D1, D2) would still read a moving store. Once the fixture stops its background writer, it is exact | R7: one written blob reddens 25 subtests on the patched tree |
| Git's auto-maintenance in every other fixture repository | one detached `git maintenance run --auto` per fixture commit, and a background repack when two ids share `objects/17/` | no other comparison reads object storage. The cleanup race is unmeasured (R12) | R0, R12 |

## Additive recommendations found and dropped

- **A suite-wide `GIT_CONFIG_*` export in `tests/__init__.py`** (D5). It reaches every child environment, and it is unmeasured without the whole-tree runner.
- **A retry or rerun around `assert_refusal`.** That is a quarantine shape, and the lens refuses it once the isolation defect is named.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `f2a2c64aec58890058b44b8e2be2406c9b6f5de0`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v143.md`
