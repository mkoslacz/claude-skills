*plumbrule v12.0.1*

# Workstream report — round 7, wave 1, Agent 1, Workstream A

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_c7bae37c-f22`, agent `a4d7d0196ce0af696`, declared `claude-sonnet-5`/`xhigh` for tier `standard`), one worktree each; its bytes are the producing commit `1553874`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream A: the round's own measurement and the contract's prose — complete
Base: 850d8bc866b777468df3af0d2b086d93711d4351
Commit: not committed — orchestrator integrates

IMPL-1: OK
  Root cause/Fix: The whole-tree run was pinned as "the gate that decides a wave" in both `start-impl/SKILL.md` step 7 and `references/worker-execution-protocol.md`, forcing a full-suite run at every wave boundary; replaced both copies with a once-per-round rule (whole-tree runs only at the round's final integration, wave verdict is the cards' named modules plus the wave gate) and pointed a late regression's attribution at `tools/concurrent_test_run.py`'s own failing-record-set block (round 7 `IMPL-3`).
  Reading re-run: `{'start_impl_takes_the_whole_tree_once_at_the_final_integration': True, 'wave_verdict_no_longer_whole_tree_per_wave': True, 'control_start_impl_read': True}`
  DoD: 6/6 | Tests: 5 new (`WholeTreeOncePerRoundTests` replaces the retired `WholeTreeVerdictTests`, which pinned exactly the sentence removed) | Files: `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `tests/test_lightweight_contract.py`

IMPL-2: OK
  Root cause/Fix: The wave-close description (both `codex_wave.py close` invocations, their order, the `retained-clean` rule) lived inline in `start-impl/SKILL.md` step 6, leaving only 86 B of payload headroom; moved it verbatim into `references/runtime-execution.md` → `### Generated round inputs`, leaving one pointer sentence in step 6.
  Reading re-run: `{'start_impl_headroom_over_1000_bytes': True, 'runtime_execution_carries_the_close_integration_invocation': True, 'control_target_read': True}` (headroom measured at 1,403 B)
  DoD: 6/6 | Tests: 0 new (the existing `ROUND_DELIVERY_CONTRACT_CLAUSES` entry in `tests/test_runtime_execution_contract.py` was repointed from `start-impl/SKILL.md` to `references/runtime-execution.md`, and the `proceed`-anchor tuple in `test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence` was re-derived once, after both this card's and IMPL-4's edits, to `(49246, 666, [841])`) | Files: `start-impl/SKILL.md`, `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`

IMPL-4: OK
  Root cause/Fix: No contract paragraph owned worktree/branch pruning, so 48 worktrees and 91 `worktree-wf_*` branches accumulated before round 9's manual sweep; added a "Wave-close pruning" paragraph to `references/runtime-execution.md` naming the rule (ancestor-of-`main` or patch-equivalent → removed; unique → kept and named; dirty → reported, left alone; a `wip/*`/`codex/*`/`feat/*`-branch worktree → never touched, the ledger's business) and implemented `prune_writers` + `codex_wave.py close --prune --root <repo> [--upstream <branch>]`.
  Reading re-run: `{'contract_names_the_pruning_rule': True, 'close_tool_has_a_prune_step': True, 'control_tool_read': True}`
  DoD: 6/7 | Tests: 4 new (`CodexWavePruneTests`: equivalent-removed/unique-kept, dirty-skipped, parked-branch-untouched, orphaned-`worktree-wf_*`-branch-pruned) | Files: `references/runtime-execution.md`, `tools/codex_wave.py`, `tests/test_codex_wave.py`
  Deviation: the DoD's `…-1707.md#IV-02` re-read raises `StopIteration`, not its target value — its `Read how` splits `references/runtime-execution.md` on blank lines looking for a block containing the literal phrase "delete the `impl-save/*` tags", which was already absent from that file at the base commit `850d8bc` (the live text there reads "then delete tags.", not that exact phrase). This is a pre-existing stale reader in an immutable committed verification report, not a regression from this card — same StopIteration before and after my edit — and `tests/test_report_content_contract.py` (the module that would own repairing it) is outside this workstream's file scope.

IMPL-11: OK
  Root cause/Fix: `start-impl/SKILL.md`'s declared-commit template line (`` - **Result commit:** `{SHA}`, or `uncommitted` with reason ``) was pinned by no assertion in the suite, so probe `V-09`'s backtick removal reddened nothing; added `ResultCommitTemplateLineTests` in `tests/test_lightweight_contract.py` pinning it byte-for-byte.
  Reading re-run: `{'template_line_present': True, 'template_line_pinned_by_an_assertion': True, 'control_skill_read': True}`
  DoD: 6/6 | Tests: 2 new (`test_the_template_line_is_present_verbatim_and_once`, `test_removing_the_backticks_reddens`) | Files: `start-impl/SKILL.md` (unchanged; read only), `tests/test_lightweight_contract.py`

IMPL-18: OK
  Root cause/Fix: Orchestrator-only card ("executed by no delegated writer" per its own text) — no writer action taken. Its DoD was already satisfied at the guide's base: `docs/audits/tests-review-report-v1.md` exists (committed at `37d2668`, an ancestor of this attempt's base) and the stage register `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md` already names it under round 10's row ("`docs/audits/tests-review-report-v1.md` admitted at `37d2668` (`D-27`)").
  Reading re-run: `{'tests_review_reports': ['tests-review-report-v1.md']}`
  DoD: 2/2 | Tests: 0 new (no code) | Files: none changed

Gates: {each gate: exit status and its summary line}
- `python3 -m unittest tests.test_codex_wave tests.test_runtime_execution_contract` — exit 0, "Ran 244 tests ... OK"
- `python3 -m unittest tests.test_lightweight_contract` — exit 0, "Ran 95 tests ... OK"
- `python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract` — exit 0, "Ran 321 tests ... OK"
- `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract` — exit 0, "Ran 321 tests ... OK"
- `python3 -m ruff format --check .` — exit 0, "209 files already formatted"
- `python3 -m ruff check .` — exit 0, "All checks passed!"
- `python3 -m mypy` — exit 0, "Success: no issues found in 23 source files"
- `python3 tools/skill_payload_budget.py` — exit 0, `start-impl` 42,497 B "ok" (was 43,814 B before IMPL-1; net of all three cards touching the file)

Changed paths: `references/runtime-execution.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_codex_wave.py`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`, `tools/codex_wave.py`

Terminal state: complete

Workspace closeout:
```
 M references/runtime-execution.md
 M references/worker-execution-protocol.md
 M start-impl/SKILL.md
 M tests/test_codex_wave.py
 M tests/test_lightweight_contract.py
 M tests/test_runtime_execution_contract.py
 M tools/codex_wave.py
```
(uncommitted by design — I am a delegated writer; the orchestrator re-measures and commits these bytes verbatim)

Deviations:
- IMPL-4's `…-1707.md#IV-02` DoD re-read is unsatisfiable as written (see IMPL-4 above): pre-existing stale `Read how` needle, not a regression this card introduced.
- IMPL-2's DoD line "New tests cover the change" is satisfied by repointing/re-deriving existing structural readers rather than adding a wholly new test method, since the card's own work is a verbatim text relocation with no new behavior to cover.

Blocked: No card blocker
```
