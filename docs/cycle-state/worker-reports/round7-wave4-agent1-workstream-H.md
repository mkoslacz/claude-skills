*plumbrule v12.0.1*

# Workstream report — round 7, wave 4, Agent 1, Workstream H

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_978020bb-0d0`, agent `a4415106691114144`, declared `claude-opus-5`/`xhigh` for tier `high`), one worktree each; its bytes are the producing commit `fd33313`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream H: closing a wave is code — complete
Base: ad535d725f7b1cf7d554490ba93410717676c511 observed, clean and an ancestor of the expected base; `git merge --ff-only c7c4b22c25254c854e0d3ab64f1c6d48829c029e` → HEAD c7c4b22c25254c854e0d3ab64f1c6d48829c029e
Commit: not committed — orchestrator integrates

IMPL-8: OK
  Root cause/Fix: the closing half of a wave existed only as scratch each round; `tools/codex_wave.py` gains a `close` subcommand that performs producing commit → tree equality → cherry-pick, and, as `close --integration`, integration capture → collect → wave gate → tier honouring, refusing on the first failure.
  Reading re-run: `{'a_close_step_is_code': True, 'closing_names_cherry_pick': True, 'control_launcher_read': True}` (emission-time negative control re-run too — `tools/codex_thread.py` in place of the launcher still gives `{'a_close_step_is_code': False, 'closing_names_cherry_pick': False, 'control_launcher_read': True}`)
  DoD: 7/7 | Tests: 8 new | Files: /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_978020bb-0d0-1/tools/codex_wave.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_978020bb-0d0-1/tests/test_codex_wave.py, /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_978020bb-0d0-1/start-impl/SKILL.md

Gates:
- `python3 -m unittest tests.test_codex_wave tests.test_round_evidence tests.test_worker_terminal_record` — exit 0, `Ran 86 tests in 49.497s` / `OK`
- `python3 -m ruff format --check .` — exit 0, `209 files already formatted`
- `python3 -m ruff check .` — exit 0, `All checks passed!`
- `python3 -m mypy` — exit 0, `Success: no issues found in 23 source files`
- `python3 tools/skill_payload_budget.py` — exit 0, `start-impl 43814 B ok`, target 43900 B
- also run because my change reaches them: `python3 -m unittest tests.test_runtime_execution_contract tests.test_worker_terminal_record tests.test_lifecycle_gate_dispatch tests.test_lightweight_contract` — exit 0, `Ran 424 tests` / `OK` (includes the `InstalledToolkitRecipeSweepTests` sweep over my new `start-impl` recipe and the `proceed`-offset reader)
- `python3 -m unittest tests.test_skill_behaviour tests.test_version_consistency tests.test_falsifiable_card_contract tests.test_goal_loop_contract` — exit 1, 8 failures, **all** the context-budget re-record left to the orchestrator (see Deviations)

Changed paths: start-impl/SKILL.md, tests/test_codex_wave.py, tools/codex_wave.py
Terminal state: complete
Workspace closeout:
```
 M start-impl/SKILL.md
 M tests/test_codex_wave.py
 M tools/codex_wave.py
```
Deviations:
1. **`references/runtime-execution.md` untouched** — the card's `#### What to do` item 3 makes moving material to `### Generated round inputs` conditional ("if needed"), and it is not needed: `start-impl/SKILL.md` is 43,814 B against the 43,900 B target with the whole close description carried there. It is also not *possible* from this card's scope: `### Generated round inputs` starts at line 147, and `test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence` in `tests/test_runtime_execution_contract.py` pins that file's first `proceed` at character offset 46266, line 629, plus the recovery sentence at line 804. Measured, not predicted: my first attempt added 1,870 B / 22 lines to that section and the assertion turned `(46266, 629, [804])` into `(48136, 651, [826])`. Re-deriving that tuple requires editing `tests/test_runtime_execution_contract.py`, which this card's `#### Scope` does not list, so the edit was reverted (`git checkout -- references/runtime-execution.md`) and the exact `close` and `close --integration` invocations live in `start-impl/SKILL.md`. To pay for them under the payload target, two hand-listed closing steps the tool now performs and enforces were removed from step 6 — the `capture`/`collect`/integration-writer step list, and "Retain each worker's base and receipt across cherry-pick … / For delegated uncommitted work …". Neither is pinned by any test (verified by a fragment sweep of `tests/` over every sentence of step 6); every pinned sentence, the wave-gate fence, the tier-gate invocation and the `**Wave gate exit status:**` field are untouched.
2. **Context-budget re-record is owed and not done** — `start-impl/SKILL.md` shrank 71 B (43,885 → 43,814), so `python3 tools/context_budget_rerecord.py check` reports exactly three −71 B deltas: `delivery.measured_max_bytes` recorded 197063 / live 196992, `mandated_delivery_round.mandatory_path_bytes` recorded 699522 / live 699451, `mandated_delivery_round.distinct_bytes` recorded 338711 / live 338640. Those are the 8 `tests.test_skill_behaviour.ContextCostTests` failures and their only cause. The fix is `context_budget_rerecord.py apply`, whose three outputs (`tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `CLAUDE.md`) are not in my owned set, and my brief leaves the re-record to the orchestrator.
3. **`close` is dispatched on its leading argv token, not by making launch a subcommand** — `PARALLEL_DELEGATED_WAVE_SENTENCES` in `tests/test_runtime_execution_contract.py` pins `start-impl`'s bare-flag launch recipe byte-for-byte, so the launcher's own command line cannot gain a subcommand word. `_close_parser()` still carries a real `add_parser("close", …)`; the reason is a comment in the module.
4. **Coverage gaps left after two passes** (protocol Step 5 bound): `tools/codex_wave.py` is 85% from `tests.test_codex_wave` alone (82% before the two coverage passes). Two lines of new code stay uncovered — the defensive "worktree still unclean after its producing commit" refusal, unreachable once `git add --all` has run, and the `CODEX_WAVE_WAVE_GATE` non-zero raise, whose underlying gate CLI exit statuses are covered by `WaveGateExitStatusTests` in `tests/test_worker_terminal_record.py`. The remaining misses (`_parser`, `main`'s launch branch) are pre-existing and untouched.

Blocked: No card blocker

Notes the orchestrator needs:
- The close tool consumes the launcher's own layout: `--records <dir>` holding `agent-{i}-native.jsonl` and `--worktrees <dir>` holding `agent-{i}`, in plan order, so `prepare_wave` and `close` share one naming convention (`_agent_label`).
- `close --integration` must run **before** `git worktree remove <worker-checkout>`: it re-captures every writer worktree, which is what makes the collection read `retained-clean`.
- The card's guide-time reading is a proxy; the substantive evidence is `tests.test_codex_wave.CodexWaveCloseTests.test_a_two_writer_wave_closes_through_the_tool_end_to_end`, which drives the shipped CLI twice against a two-writer fixture repository and asserts two producing commits, two cherry-picks, one integration capture, three receipts, `wave_gate_exit == 0` and `tier_honouring_exit == 0`.
```
