*plumbrule v12.0.1*

# Workstream report — round 7, wave 1, Agent 2, Workstream B

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_0a03c915-e5c`, agent `aa5111b5ea3908fdf`, declared `claude-opus-5`/`xhigh` for tier `high`), one worktree each; its bytes are the producing commit `00e556b`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream B: the guide-less probe — complete
Base: 3c564088af64941dc7c554d1b3e2f080731d112c (observed HEAD was ad535d725f7b1cf7d554490ba93410717676c511, a clean ancestor; `git merge --ff-only 3c56408` applied per the recovery contract, protocol digest re-verified `c3f0a88f…` after recovery)
Commit: not committed — orchestrator integrates

IMPL-3: OK
  Root cause/Fix: `record_launch` indexed `metadata["calls"]` and `metadata["guide"]` and then declared against a wave's agent lines, so a probe with no guide behind it was refused three times before the daemon was reached; it now reads `metadata.get("guide")`, treats a context whose `task_class` is the probe class and which names no guide as a probe (call recorded with `provenance: probe` plus the resolved pair, wave `declare` skipped), and allocates its own inventory beside the context via `tempfile.mkstemp` when the context names none.
  Reading re-run: `{'record_launch_has_a_guide_less_probe_branch': True, 'client_allocates_the_calls_inventory_when_absent': True, 'control_probe_class_exists': True}`
  DoD: 6/7 | Tests: 7 new | Files: /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_0a03c915-e5c-2/tools/launch_preconditions.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_0a03c915-e5c-2/references/runtime-execution.md, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_0a03c915-e5c-2/tests/test_launch_preconditions.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_0a03c915-e5c-2/tests/test_codex_thread.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_0a03c915-e5c-2/tests/test_runtime_execution_contract.py
  The unsatisfied DoD box is box 3, "The implementation report records one live `--list-threads exec` run through the CLI with a guide-less context" — the card's own item 6 assigns it to the orchestrator, not the writer.

Gates: each issued alone, never chained.
- `python3 -m unittest tests.test_launch_preconditions tests.test_codex_thread tests.test_runtime_execution_contract` — exit 0, `Ran 308 tests in 33.124s / OK`
- `python3 -m ruff format --check .` — exit 0, `209 files already formatted`
- `python3 -m ruff check .` — exit 0, `All checks passed!`
- `python3 -m mypy` — exit 0, `Success: no issues found in 23 source files`
- `python3 tools/skill_payload_budget.py` — not run: no `*/SKILL.md` changed
- Breadth pass (one run, modules my `references/runtime-execution.md` edit reaches): `python3 -m unittest tests.test_goal_loop_contract tests.test_tier_honouring tests.test_lightweight_contract tests.test_review_cycle_change_brief_contract` — `Ran 231 tests in 33.992s / OK`

Changed paths: references/runtime-execution.md, tests/test_codex_thread.py, tests/test_launch_preconditions.py, tests/test_runtime_execution_contract.py, tools/launch_preconditions.py

Terminal state: complete
Workspace closeout:
```
 M references/runtime-execution.md
 M tests/test_codex_thread.py
 M tests/test_launch_preconditions.py
 M tests/test_runtime_execution_contract.py
 M tools/launch_preconditions.py
```
(0 untracked paths under `--untracked-files=all`)

Deviations:
1. **`tools/codex_thread.py` is unchanged, and card item 3 is still satisfied.** The card offered "the recorder (or the client, one place)" for the inventory allocation; the recorder is that one place, and `--list-threads` already performed `initialize` → `initialized` → `thread/list` — `record_launch` was its only blocker. With the recorder accepting a guide-less probe context the listing runs, prints its rows, and is recorded with `provenance: probe`, measured by `test_list_threads_runs_with_a_guide_less_probe_context`. Editing the client too would have duplicated the branch, against Surgical Changes.
2. **"Records the path in the call" read as both meanings.** The allocated inventory is where the call is written *and* the recorded probe call carries `"calls": "<that path>"`, so a probe's evidence is self-locating without the context having named it. The card's reading cannot discriminate the two readings; this one satisfies both.
3. **A probe context may name no `agent`.** The card said the probe context names no `guide` and no `wave` and was silent on `agent`, so the probe branch reads `metadata.get("agent")` rather than manufacturing an identity, while the guide branch keeps `metadata["agent"]` byte for byte.
4. **Inventory allocation is unconditional, not probe-only** — the card's item 2 says "When the context names no `calls`", with no restriction to probes. A guide context missing `calls` previously raised `KeyError`; it now allocates and still declares.

Measured walk (apply, run, restore — `tools/launch_preconditions.py` restored and verified byte-identical afterwards):
- `probe = guide is None and metadata.get("task_class") == PROBE_TASK_CLASS` → `probe = False`: reddened exactly the three guide-less probe tests (`test_a_guide_less_probe_context_records_a_probe_and_declares_no_wave`, `test_list_threads_runs_with_a_guide_less_probe_context`, `test_cli_probe_turn_runs_with_a_guide_less_probe_context`); the three controls stayed green. Predicted = observed.
- Dropping the `guide is None` conjunct (the card's edge case "the guide, not the class, decides"): reddened exactly `test_a_guide_context_naming_the_probe_class_still_declares_its_wave`, nothing else. Predicted = observed.
- Named inventory mode `"x"` → `"w"`: reddened exactly `test_a_named_inventory_that_already_exists_still_refuses_the_launch`. Predicted = observed.
- The contract sentence carries its own executed control inside `test_a_probe_or_a_listing_launches_outside_every_guide_wave`, which replaces the normalized phrase and asserts the single named defect.

Hazard 1 discharged: the `proceed` anchor tuple in `test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence` was re-derived from the edited file, `(46266, 629, [804])` → `(46551, 633, [808])`, and that test's docstring updated to the same readings.
Hazard 2: `references/runtime-execution.md` grew ~300 B; live-derived binding headroom is `(50586, 'review')`, so the integration writer's `context_budget_rerecord.py apply` then `check` is a re-record, not a ceiling raise. No `*/SKILL.md` touched.
Hazard 3: no table cell added anywhere; the contract addition is prose with no bar character.

For the orchestrator's item 6 (the live `--list-threads exec` reading), the probe context shape this branch accepts is exactly three keys and no more — `{"task_class": "probe", "record": "<native record path>", "catalogue": "<model/list JSON path>"}` — with no `guide`, `wave`, `calls` or `output`; the inventory is created as `launch-calls-*.json` beside the context file, and its path is echoed in the recorded call's `calls` field. Reference implementation: `probe_launch_fixture` in /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_0a03c915-e5c-2/tests/test_launch_preconditions.py.

Blocked: No card blocker
```
