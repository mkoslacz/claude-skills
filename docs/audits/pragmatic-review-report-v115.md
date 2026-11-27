# Pragmatic Review — v115

## Review moment
- **Date:** 2026-11-27 05:24:41
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 3d7291a0f423eaf8a19a869c6bd4e788c77c6517 — docs: reserve planned dispatch c30-hi-w1 for wave 1 of docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md
- **Scope:** one subject: the delegated close's corpus-sweep row, which must start with a bare `python3` even though the run records the interpreter the integrator was told to use.
  - **The subject.** Run `c30-hi-w1` delivered IMPL-2 of `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md` as commit `a4a364f9ecc2536acc19ca96c445cc03bc447b38` in `worktrees/B`, and that commit touches `tests/`. Line 24 of the integrator brief `codex-B.integrator.md` owes one `test` row for `python3 -m unittest tests.test_lightweight_contract`. Line 21 of the same brief commits through `/Users/botmateusz/.claude/skills-runtime/bin/python3`, the spec's recorded `interpreter`. The integrator's bare `python3` failed at import. It re-ran on the recorded interpreter and recorded that exact command (`| 0 | Ran 132 tests, OK |`). `close-round 1 c30-hi-w1 --final` then refused: `DELEGATED_REMEASUREMENT_REQUIRED: python3 -m unittest tests.test_lightweight_contract must have a successful test row at workstream final commit a4a364f9…`.
  - **Toolkit text read:**
    - `tools/workflow_codex.py`: `CORPUS_CHECK`, `_corpus_sweep_run`, `_corpus_owed`, `stages` (the integrator and fix briefs), `validate_stages`, `read_spec`, `collect`, `completed`, `_close_agent`, `close_receipts`, `write_close_record`, `resume_workflow` and `prepare_executor` (`"interpreter": sys.executable`);
    - `tools/wave_driver.py`: `close_round`, `close`, `_admit_delegated_run`, `_launch_declaration`, `CLOSE_STEPS` and the `close-round` parser (it has no `--toolkit` option);
    - `tools/round_evidence.py`: `declare`'s call to `validate_stages`, and the `full-gate-run-v1` record keys;
    - `references/inline-repair.md`, `references/implementation-report-authorship.md` (`close.json`), and `references/finding_guard.py` `inline_repair_bound`;
    - the tests that reach the matcher or the brief sentence: `tests.test_workflow_codex_reports.DelegatedCardAdmissionTests`, and in `tests.test_workflow_codex`, `test_close_requires_per_card_remeasurement_and_attributed_commits` and `DelegatedStageTests.test_the_fix_stage_brief_re_measures_the_corpus_sweep_at_its_final_commit`.
  - **History read:**
    - `git log -S'CORPUS_CHECK'` and `-S'_corpus_sweep_run'` on `tools/workflow_codex.py` give `efbb743b` (v6 CR-04, "require the lightweight corpus-sweep row for a test-touching delegated workstream"), `e402e136` (v12 CR-01/CR-03), `0de754bd` (IMPL-10), `7e8e16f1` (IMPL-3) and `da5c1cc7` (IV-01). None of them gives a reason for the literal interpreter. v6 CR-04 is the measured failure behind the row itself. v32 kept the row ("It caught 5 of the cycle's 7 regressions") and refused deleting it.
    - v49 to v114 were searched for `CORPUS_CHECK`, `_corpus_sweep_run` and `DELEGATED_REMEASUREMENT_REQUIRED`, with 0 hits. v113 CR-01 is the nearest finding: the *writer's* check runner starts a bare `python3`. Its card, IMPL-2, is the bytes this refusal blocks. IMPL-2 changes `tools/wave_driver.py` and `tools/writer_checks.py` only. Neither reaches the integrator, a Claude stage whose Bash is this host's login shell (H1), so IMPL-2 cannot fix this.
  - **Where readings ran.**
    - All readings ran in fresh `git clone --shared` clones under `…/c30-next-20261116/v115/`.
    - `clone` is at the reviewed commit. `fix.patch` was built and tested there, then reverted before the final gate.
    - `clone0` is pristine at the reviewed commit. `clone_b` adds option (b) on top of `fix.patch`.
    - `dry/records.noindex/c30-hi-w1` is a copy of the run directory with its JSON paths rewritten. Its `worktrees/B` is a fresh clone detached at `a4a364f9`, and `rootcopy` is a clone at `3d7291a0` on a scratch branch.
    - `records.noindex/` was only read. Nothing ran against the real checkout or the real run directory.
    - Every Bash command ran with `env.sh` sourced, `PLUMBRULE_HOST_GATE_LOCK` set to the private lock and `TMUX`/`TMUX_PANE` dropped. Every reading is in `test.log` beside this report.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.28

## Summary

**Two interpreter conventions do one job, and close trusts the one the run does not use.** `prepare_executor` records `sys.executable` as the run's `interpreter`, and every command the integrator brief hands out starts on it, except the corpus row. `_corpus_sweep_run` accepts only `argv[:3] == ['python3','-m','unittest']`. In this host's login shell the bare `python3` is Homebrew's 3.14 without `markdown_it` (H1), so the bare row exits 1 (H2). The recorded interpreter's row exits 0 (H3) and is refused.

**The close rewards the less exact record.** An earlier admitted row on this host (`c30-gu-w1`) reads `python3 -m unittest tests.test_lightweight_contract`. Its integrator ran it through a wrapper that first exported the venv `bin` onto `PATH` (G1), so the cell left out what made it pass. This integrator recorded the command it actually ran and was refused.

**The fix.** `_corpus_sweep_run` takes the spec's recorded interpreter as an admitted `argv[0]` beside `python3`, and `_close_agent` passes it: +5/−3 in `tools/workflow_codex.py`, plus an add-only test of +46. That is option (a). It does not fit the inline bound, because the caller's line re-wraps (R-bound).

**Recovery.** Run the same `close-round … --final` invocation from a clean `git clone --shared` at `3d7291a0` that carries `fix.patch`, against the real `--root` and records root (route i). The pinned run records no toolkit identity (K1). A dry run of the non-final close on copies admits IMPL-2 and integrates it (D2), and the pristine toolkit refuses the same copy (D2c).

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/workflow_codex.py` `_corpus_sweep_run`: the literal `argv[: len(expected) - 1] == expected[:-1]` over `CORPUS_CHECK = "python3 -m unittest tests.test_lightweight_contract"`, called from `_close_agent` without the spec's recorded `interpreter` | **The cost is being paid now, on this wave.** The Codex writer ran 04:37:49 to 05:06:55 (29 min, 6,488,787 input tokens) and delivered IMPL-2 complete. The integrator's bare `python3` row failed at import. It recorded the exact command it ran on the recorded interpreter (exit 0, `Ran 132 tests, OK`), and close refused that row at 05:09:36. A resumed integrator (`wf_9e164f66-67a`) made 7 read-only tool calls and returned the same table (G1). The only honest way to produce the demanded row on this host is to change `PATH` and leave it out of the cell, which is what `c30-gu-w1`'s admitted row did (G1). The brief's own words, "preserving the exact command", forbid that. A dry run of admission on a copy of this run refuses at `3d7291a0` and admits with `fix.patch` (D1). | **Nothing.** The bare `python3` form stays admitted, so every earlier row still passes. Any other absolute interpreter is still refused, as are options and a missing module name (F1's second case). `tests.test_workflow_codex`, `_reports` and `test_delegated_pipeline_integrity` pass with it, 125 tests (T1). No brief text changes, so no retained `brief_sha256` moves (S1 is unchanged by `fix.patch`). | **None for the literal interpreter.** `efbb743b` introduced the row as "the module-level constant" and states no reason for its first word. v6 CR-04 and v32 justify the row's existence, which stays. The rest of the route already names the recorded interpreter: `launcher_brief`, `stages`' `collect` and commit commands, and `prepare_executor` ("The wrapper starts on this interpreter, never on whatever PATH finds"). | **Collapse the matcher to the run's recorded interpreter.** `_corpus_sweep_run(command)` becomes `_corpus_sweep_run(command, interpreter="python3")`. Its first-word test becomes `argv[: len(expected) - 1] in (expected[:-1], [interpreter, *expected[1:-1]])`. `_close_agent` passes `spec["interpreter"]` (+5/−3, ruff re-wraps the comprehension's condition). `tests/test_workflow_codex_reports.py` `DelegatedCardAdmissionTests` gains `test_a_corpus_row_started_on_the_recorded_interpreter_is_admitted` (+46/−0). It writes the corpus row once with the recorded interpreter and once with another absolute `python3`, and asserts `[(1, 0), (0, 1)]` with `assertEqual`. **Inline fit: no.** `inline_repair_bound` refuses at "it changes tools/workflow_codex.py by more than 3 added or removed lines" (R-bound). It lands as a card, or as an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (`references/inline-repair.md` P1). Placement forbids either before this wave's close. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v115.md#CR-01` | whether delegated close admits a corpus-sweep row started on the run's recorded interpreter, and still refuses one started on a different absolute interpreter | From the repository root run `python3 -m unittest tests.test_workflow_codex_reports.DelegatedCardAdmissionTests.test_a_corpus_row_started_on_the_recorded_interpreter_is_admitted`. This is an exact structural reading: unittest's own result line over an `assertEqual` on the list of (admitted, refused) counts that `close_receipts` returns for the two rows | `FAILED (errors=1)` at `3d7291a0`, where the test is absent (F0). With the test alone it is `FAILED (failures=1)`: `[(0, 1), (0, 1)] != [(1, 0), (0, 1)]` (F2). With `fix.patch` it is `OK` (F1). |

## Questions answered

1. **Is the bare-`python3` demand a toolkit defect? Yes.**
   - **Why.** The spec carries an absolute `interpreter` that `read_spec` requires. The brief that demands the bare row also commits through that interpreter (brief line 21). On this host the bare name resolves to an interpreter that cannot import the corpus module (H1, H2). A literal integrator therefore either records a failing row or records the passing command and is refused. Only an integrator that changes `PATH` and leaves it out of the cell gets through (G1).
   - **Options, priced.**

     | Option | Size | Effect (measured) | What else it moves |
     |---|---|---|---|
     | (a) **CR-01:** the matcher admits `argv[0]` equal to `spec["interpreter"]` | +5/−3 in `tools/workflow_codex.py`; +46/−0 test | Admits this run's row: D1 refuses at HEAD and admits patched, and D2 closes the copy. The bare form stays admitted, and another absolute interpreter is refused (F1). | Nothing in any brief. No retained digest moves, and 125 delegated tests pass (T1). |
     | (b) the brief renders `CORPUS_CHECK` as `shlex.join([spec["interpreter"], …])` | +3/−2 more source in `stages` (8/5 with (a)); one test edit, not add-only | On its own it makes things worse: the brief would demand a form that the unpatched matcher refuses. With (a) it only removes the integrator's first failing attempt, which here cost seconds. | The integrator and fix brief digests of every prepared, unclosed run stop matching a re-render. For this run, launcher stays `True` and integrator and fix become `False` (S2), so `resume_workflow` would refuse to resume it. It fails `DelegatedStageTests.test_the_fix_stage_brief_re_measures_the_corpus_sweep_at_its_final_commit` (`[0, 0, 0] != [0, 0, 1]`, B1). |
     | (c) both | the sum | Same admission as (a). The brief stops prescribing a command that fails on this host. | Everything (b) moves. |

     The recommendation is (a). (b) can follow in any later guide that edits `stages` while no delegated run is open.
   - **Tests that pin the current behaviour.**
     - `DelegatedCardAdmissionTests`' three corpus tests write the bare `CORPUS_CHECK` row and pass under (a): `test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card`, `test_final_corpus_sweep_rejects_failure_and_earlier_measurement` and `test_malformed_table_off_base_row_and_shared_executor_commit_are_admitted`. So do `test_card_subjects_control_failed_card_fix_attribution_not_table_cells` and `test_workflow_codex`'s `test_close_requires_per_card_remeasurement_and_attributed_commits`.
     - `DelegatedStageTests.test_the_fix_stage_brief_re_measures_the_corpus_sweep_at_its_final_commit` pins the brief's `{CORPUS_CHECK}` sentences, so only (b) breaks it.
     - No test pins that a recorded-interpreter row is refused.
2. **Recovery of this round, with no commit before close.**

   | Route | Legal under the toolkit's own contracts | Evidence it leaves | Could a fresh verifier accept it |
   |---|---|---|---|
   | (i) **Recommended.** Run the same `close-round 1 c30-hi-w1 --final` from a clean clone at `3d7291a0` that carries `fix.patch`, against the real `--root` and records root | Yes, as the v111 precedent (`rebind` from `v111/clone`, D1-B) for a different tool. It commits no toolkit source, so `inline-repair.md` Placement does not apply. The launch input and calls record no toolkit identity (K1: 0 keys). `close-round` reaches `workflow_codex` through `TOOLKIT_ROOT`, the clone. The clone differs from the checkout's HEAD only in `fix.patch`'s two files, and close imports neither the test file nor any other changed function. The real tree's own suite runs the final gate in `final-clone`. `--final`'s `context`, `commit`, `full-gate`, `quality-gate` and `readings` steps were not dry-run, because `full-gate` cannot be skipped and runs the concurrent runner. | `close-round-1-run-2.json` and the `close-round/` step logs, whose argv name `…/v115/closekit/tools/round_evidence.py`. The handover's next command names the clone (D2's `next_command`). `close.json` holds the admitted receipt with the interpreter row in `remeasurement_table`. The cherry-picked IMPL-2 commit carries its unchanged `Executed-by` trailer (D2: `3089d2b7` on the copy). A `full-gate-run-v1` record is measured at the integrated head. | Yes, if the implementation report states the deviation: close ran on `3d7291a0` plus `fix.patch` (its SHA-256), and why. The verifier re-measures IMPL-2's DoD on the integrated tree, and nothing on its path re-runs `_corpus_sweep_run`. The `--final` full gate runs `tests.test_lightweight_contract` at the integrated head anyway, so the row's claim is re-measured under the gate's own interpreter. |
   | (ii) A resumed integrator or fix stage | The route is legal, but it cannot help. Rendered from the clone, every stage digest differs (S1), so `resume_workflow` refuses. Rendered from the checkout, it hands over the same bare-row sentence. The measured resume re-read the table and returned it unchanged (G1). The fix stage runs only after `REMEASUREMENT=FAIL` or an executor failure, and neither happened. | A third Workflow record and about 16 s per try. | Only if the integrator records `python3 …` while running it under a changed `PATH` (the `gu` pattern). That cell is less exact, and nothing makes an integrator do it. |
   | (iii) Let close refuse, report IMPL-2 `blocked`, and redeliver in repair round 2 after CR-01 lands | Yes. The round record's legal absence is `wave 1: blocked — DELEGATED_CLOSE_REFUSED …`. CR-01 then lands as a card or a P1 `landed` fix before round 2's close. | A blocked implementation report, an independent verification of it, a ledger observation, and then a full second delivery. It spends one of the goal's 5 rounds, about 29 min of Codex writer for bytes `a4a364f9` already holds (W), about 6 min of full gate (r2's `full-gate.record.json`: 01:45:04 to 01:50:47), and two verifier runs instead of one. | Yes. It has the cleanest provenance, because no unreleased code touches the live run. Its cost is one round and about an hour. |
   | (iv-a) The orchestrator appends a bare `python3` row to `codex-B.integration.md` | No. The table is the integrator stage's re-measurement, and an orchestrator row is not one. Running it bare fails (H2), and running it under a changed `PATH` repeats the `gu` cell defect. | A hand-written row in a stage artifact. | It should not. |
   | (iv-b) Skip admission | No. `--skip` admits only `retain`, `CLOSE_STEPS` and `readings`. Admission runs inside the `close` step before any of them, and a refused admission integrates nothing. | none | n/a |
   | (iv-c) Commit CR-01 to the checkout, then close from it | No. The brief's hard constraint and `inline-repair.md` Placement forbid it, and v111 Q3 measured that a source commit above the wave base breaks collection ownership. | none | n/a |

   **The recommended commands** (route i). `env.sh` exports `E`:

   ```text
   source /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/scripts/env.sh
   V=$E/v115
   git clone --shared -q /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts $V/closekit
   git -C $V/closekit checkout -q --detach 3d7291a0f423eaf8a19a869c6bd4e788c77c6517
   git -C $V/closekit apply $V/fix.patch
   shasum -a 256 $V/fix.patch    # 0d39b33dcdba6c1a1b8f76a8df549f73560631b73ec00c0d6cf7d7ae44489c84
   git -C $V/closekit diff --numstat    # 46 0 tests/test_workflow_codex_reports.py / 5 3 tools/workflow_codex.py
   git -C /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts rev-parse HEAD    # 3d7291a0f423eaf8a19a869c6bd4e788c77c6517
   export PLUMBRULE_HOST_GATE_LOCK=$E/records.noindex/private-host-gate-hi.lock
   cd /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts && python3 $V/closekit/tools/wave_driver.py close-round 1 c30-hi-w1 --final --root . --records-root $E/records.noindex --workflow-dir /Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-overhead-cuts/04987605-2793-42c9-8947-388e1b544925/subagents/workflows/wf_49bd35c4-95d --workflow-dir /Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-overhead-cuts/04987605-2793-42c9-8947-388e1b544925/subagents/workflows/wf_9e164f66-67a
   ```

   This is `scripts/close-hi.sh` with only the `wave_driver.py` path changed. Keep `closekit` until the implementation report and its verification are committed. Then commit this report, and land CR-01 by a card or by an operator-confirmed P1 `landed` fix. Until CR-01 lands, every delegated close on this host whose workstream touches `tests/` can refuse the same way.

## Readings

- **H1:** in `/bin/zsh -lc` with `TMUX` dropped and `env.sh`'s `PATH` inherited, `command -v python3` gives `/opt/homebrew/bin/python3`, and `python3 -c "import markdown_it"` gives `ModuleNotFoundError: No module named 'markdown_it'`. `/Users/botmateusz/.claude/skills-runtime/bin/python3` imports it (3.14.10).
- **H2:** at `a4a364f9` (a dry clone of worktree B), `python3 -m unittest tests.test_lightweight_contract` in that login shell gives `ImportError: Failed to import test module: test_lightweight_contract`, `Ran 1 test`, `FAILED (errors=1)`.
- **H3:** the same command started on the recorded interpreter gives `Ran 132 tests in 7.425s`, `OK`.
- **G1:**
  - `c30-gu-w1/codex-A.integration.md` (11-26 22:31) records `python3 -m unittest tests.test_lightweight_contract` with exit `0`. Its integrator ran it through `runrow.sh`, whose fourth line is `export PATH=/Users/botmateusz/.claude/skills-runtime/bin:$S/sc/bin:$PATH`.
  - `c30-hi-w1`'s integrator ran the bare command (`EXIT=1`, ImportError), then the interpreter form (exit 0), and recorded the second.
  - The resumed integrator `wf_9e164f66-67a` made 7 tool calls, all reads. `codex-B.integration.md`'s mtime stays 05:09:07.
- **W:** `codex-B.started` 04:37:49, `.done` 05:06:55, `.integration.md` 05:09:07, `close.json` 05:09:36, resume script 05:10:56. Codex usage: 6,488,787 input and 87,533 output tokens.
- **D1:** `close_receipts` over the copied run's `launch-input.json`. At `3d7291a0` (`clone0`) it gives `admitted: []` and the measured refusal text. With `fix.patch` (`clone`) it gives `admitted: ["Agent 2"]`, commit `a4a364f9…`, card `IMPL-2`, `Executed-by: codex gpt-6-luna max (delegated)`.
- **D2:** a non-final `close-round 1 c30-hi-w1` on copies, run with the patched clone's `wave_driver.py` (`--root` is `rootcopy` at `3d7291a0`, `--records-root` is the dry copy, `--skip retain=…`). It exits 0 in 1.6 s with status `ok`. All seven inner close steps are `ok` or `skipped` (`integrate`, `reclaim`, `context`/`commit` skipped as non-final, `collect`, `gate`, `honouring`). The integration head is `3089d2b7`, and `close.json` reads `{'status': 'complete', 'admitted_workstreams': ['Agent 2']}`. `next_command` names the clone's `wave_driver.py`.
- **D2c:** the same command with `clone0`'s `wave_driver.py`, after `rootcopy` was reset and `close.json` restored. It exits 1 with status `refused` and `close:refused admission`, the measured text.
- **K1:** `launch-input.json` has no key containing `toolkit`, and `grep -c '"toolkit'` gives 0 for both `launch-input.json` and `calls.json`.
- **S1:** `stages(write=False)` re-renders the run's retained stages, read-only. With the checkout's toolkit path every `brief_sha256` matches (`launcher`, `integrator`, `fix`: `True`). With the v115 clone path all three differ.
- **S2:** `clone_b`'s `stages` with the checkout's toolkit path gives `launcher: True`, `integrator: False`, `fix: False`.
- **B1:** with `clone_b`, `DelegatedStageTests.test_the_fix_stage_brief_re_measures_the_corpus_sweep_at_its_final_commit` gives `[0, 0, 0] != [0, 0, 1]`, `FAILED (failures=1)`. The same test passes on `clone` (a only).
- **B2:** with `clone_b`, `tests.test_workflow_codex`, `_reports` and `test_delegated_pipeline_integrity` give `Ran 124 tests`, `FAILED (failures=1)`, B1's test.
- **F0:** at `3d7291a0`, the Expected-effects command gives `AttributeError: type object 'DelegatedCardAdmissionTests' has no attribute …` and `FAILED (errors=1)`.
- **F2:** with the test alone it gives `AssertionError: Lists differ: [(0, 1), (0, 1)] != [(1, 0), (0, 1)]`, `FAILED (failures=1)`.
- **F1:** with `fix.patch` it gives `Ran 1 test`, `OK`.
- **T1:** with `fix.patch`, `tests.test_workflow_codex`, `tests.test_workflow_codex_reports` and `tests.test_delegated_pipeline_integrity` give `Ran 125 tests in 52.091s`, `OK`.
- **T2:** `tests.test_lightweight_contract.ProseAssertionSubjectTests` gives `Ran 10 tests`, `OK`. `ruff format --check`, `ruff check` and `mypy tools/workflow_codex.py` are clean.
- **A1:** `git apply --check fix.patch` at `3d7291a0` is clean. `fix.patch` has SHA-256 `0d39b33dcdba6c1a1b8f76a8df549f73560631b73ec00c0d6cf7d7ae44489c84`, numstat `46 0 tests/test_workflow_codex_reports.py` and `5 3 tools/workflow_codex.py`.
- **R-bound:** `inline_repair_bound` over that numstat gives "it changes tools/workflow_codex.py by more than 3 added or removed lines". It gives the same for the source half alone.

## Open operator questions

1. **Route (i) runs unreleased toolkit code on a live run's close.** It is the same kind of step as v111's D1-B `rebind`, but this one commits to the branch: it integrates IMPL-2 and runs the final gates. The alternative is route (iii), which costs one of five rounds and about an hour. Which route?
2. **How CR-01 lands.** It exceeds the inline bound by two added lines, only because ruff re-wraps the caller. It can land as a card, or as an operator-confirmed `landed` fix through the P1 targeted gate. Which one?

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The corpus-sweep row itself (`_corpus_owed`, the `_close_agent` check) | about 40 s per test-touching workstream (v6) | It has a recorded measured failure: a post-integration `LifecycleFixtureRoleTests` failure blocked lifecycle commits. v32 measured that it caught 5 of 7 regressions and refused deleting it. | `efbb743b`; v6 CR-04; v32 |
| The bare `python3` form's admission | 0 lines | Every earlier admitted row uses it, and a host whose bare `python3` is the toolkit's still passes. CR-01 adds the recorded interpreter beside it rather than replacing it. | G1; T1 |
| The brief's bare `{CORPUS_CHECK}` sentences (option b) | +3/−2 source, one non-add-only test edit | Rewriting them now changes the integrator and fix digests of an open run (S2). With (a), the sentence no longer causes a refusal. | S2; B1 |

## Additive recommendations found and dropped

- **A preflight in the integrator brief that checks whether the bare `python3` imports the corpus module.** Dropped as additive. CR-01 removes the need for it.
- **A `--toolkit` option for `close-round`, so a patched toolkit can be named instead of started by path.** Dropped as additive. Route (i) needs no new option.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `3d7291a0f423eaf8a19a869c6bd4e788c77c6517`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v115.md`
