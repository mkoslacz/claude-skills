*plumbrule v12.0.1*

# Workstream report — round 7, wave 2, Agent 1, Workstream H

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_4421b50a-4bd`, agent `aeca16af10a6498af`, declared `claude-sonnet-5`/`xhigh` for tier `standard`), one worktree each; its bytes are the producing commit `d03f916`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream H: historical delivery evidence — complete
Base: e762978a010d812533f21b442490925e623992bb
Commit: not committed — orchestrator integrates

IMPL-12: OK
  Root cause/Fix: Documentation-only reading card — no code defect to fix. Recorded that the `…-1152` guide's implementation report exists at `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-impl-report-20260805-1259.md`, added in commit `1bc8d4f` (2026-08-05T13:02:51+02:00) — the **same commit** that added the verify-report carrying IV-09 itself (neither predates the other; recorded that nuance since the card's edge case only anticipated "predates"). All three deleted tests are named individually with their invariants, including the one deletion that did weaken coverage (item 1, `test_a_multi_token_candidate_needs_a_matching_closer_to_open`, called out explicitly by the report as taking one subcase of coverage with it).
  Reading re-run: `{'implementation_report_exists_for_the_1152_guide': True, 'control_guide_exists': True}`
  DoD: 5/5 | Tests: 0 new (record-only card, no code change) | Files: `docs/cycle-state/worker-reports/README-round10-iv09-1301.md`

IMPL-14: OK
  Root cause/Fix: Documentation-only reading card. Confirmed `tests/test_prototype_refresh_workflow_contract.py` (adding commit `16d54ff`) is the structural YAML-parsing test OP-04 asked for — it uses `yaml.safe_load` and walks trigger keys, per-scope effective permissions (including `write-all`/`read-all` shorthand), a `git commit`/`git push` regex guard, and a forbidden-package-roots check, versus the pre-existing `test_design_prototype_stakeholder_loop.py` which only does a raw-text substring reference. Recorded both, with the gate run green.
  Reading re-run: `{'a_test_reads_the_refresh_workflow_template': True, 'modules': ['test_design_prototype_stakeholder_loop.py', 'test_prototype_refresh_workflow_contract.py']}`
  DoD: 5/5 | Tests: 0 new (record-only card; the asked-for test module already exists and passes) | Files: `docs/cycle-state/worker-reports/README-round10-op04-2119.md`

IMPL-15: OK
  Root cause/Fix: Documentation-only reading card. Both named tests pass (`Ran 2 tests ... OK`). Recorded the adding commit: `git log --diff-filter=A` on the file alone returns two ambiguous hits (`bc7bb3b` and an earlier, non-ancestor `465a357` "wip... preserve clone prototype for salvage" that explicitly disclaims itself as the implementation base). Resolved with `git log -S` pickaxed to each exact test name — both resolve unambiguously to `bc7bb3b` ("feat: manage mutation probes with detached worktrees"), and confirmed `465a357`'s blob contains neither test name (0 matches).
  Reading re-run: `Ran 2 tests in 2.594s` / `OK`
  DoD: 5/5 | Tests: 0 new (record-only card, no code change) | Files: `docs/cycle-state/worker-reports/README-round10-op01-1404.md`

Gates: `python3 -m unittest tests.test_prototype_refresh_workflow_contract` — exit 0 (Ran 7 tests, OK); `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data` — exit 0 (Ran 2 tests, OK); `python3 -m ruff format --check .` — exit 0 (209 files already formatted); `python3 -m ruff check .` — exit 0 (All checks passed!); `python3 -m mypy` — exit 0 (Success: no issues found in 23 source files). `tools/skill_payload_budget.py` not run — no `*/SKILL.md` file was touched.
Changed paths: `docs/cycle-state/worker-reports/README-round10-iv09-1301.md`, `docs/cycle-state/worker-reports/README-round10-op04-2119.md`, `docs/cycle-state/worker-reports/README-round10-op01-1404.md`
Terminal state: complete
Workspace closeout: `?? docs/cycle-state/worker-reports/README-round10-iv09-1301.md` / `?? docs/cycle-state/worker-reports/README-round10-op01-1404.md` / `?? docs/cycle-state/worker-reports/README-round10-op04-2119.md`
Deviations:
1. **The brief's "Files you own" header omitted `docs/cycle-state/worker-reports/README-round10-iv09-1301.md`**, listing only the two other report paths, while IMPL-12's own `#### Scope` names exactly that file (`Files: docs/cycle-state/worker-reports/README-round10-iv09-1301.md`) and my Return-format template explicitly carries an IMPL-12 result row. Per the worker protocol's "Think Before Coding" rule (take the reading the card's own source authorizes, record the ambiguity, proceed without escalating), I created that file since IMPL-12 is one of my three assigned cards and its own Scope is unambiguous — I did not treat the header's omission as forbidding the one file my own card requires.
2. **IMPL-12's Scope says "New files: none" for `README-round10-iv09-1301.md`, though the file did not exist on disk before this wave.** Recorded as a discrepancy rather than silently resolved; I created it as a new file since the card's `#### What to do` step 1 requires writing to it and it had no prior existence to append to.
3. **IMPL-12's "if the report predates the IV" edge case did not anticipate same-commit authorship.** The …-1152 implementation report and the verify-report carrying IV-09 were both added in commit `1bc8d4f` — neither predates the other. Recorded verbatim in the report file rather than forcing it into the "predates" framing.

Blocked: No card blocker
```
