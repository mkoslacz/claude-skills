# Implementation Report — code review v14, the Node quality gate, and chain-head lineage

## Summary

- **Source guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Source report:** `docs/audits/code-review-report-v14.md`, `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md`
- **Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
- **First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`
- **Result commit:** `3060a448944a21efc7cb7f367d600140c65a6941`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code. Two sub-agent launch calls were available — `Agent` (per-agent model and workspace isolation, **no** `effort`) and `Workflow` (per-agent model **and** `effort`, gated on an explicit user opt-in to multi-agent orchestration). `Workflow` was chosen because the guide spans two tiers, so the weaker call would have collapsed the effort coordinate to the orchestrating session's single value for every card; the parent Review Cycle's `run` directive supplied the per-turn opt-in. **Isolated workspace** — one detached Git worktree per agent, each agent committing and tagging `impl-save/{letter}`, the orchestrator cherry-picking.
- **Reasoning tier applied:**
  - Wave 1 (Workstreams A, C, D, F) — `standard` / `default` → **Sonnet 5**, effort **`xhigh`**, per-agent (not inherited), the first-listed combination for that rung.
  - Wave 2 (Workstreams G, H, E) — `high` → **Opus 5**, effort **`xhigh`**, per-agent, the first-listed `high` combination. No card was uplifted, none resolved off-table, and no within-row alternative was reached for.
  - Wave 3 (Workstream B) — `standard` / `default` → **Sonnet 5**, effort **`xhigh`**, per-agent.
  - No tier degraded, no mixed bundle was kept, and no card failed and escalated a rung.
- **Agent bases:** every one of the eight agents first read `02e17924ddf07acdeeb2e4a6626334635b62e648` rather than the expected base. See `## Agent base mismatch` below — this is the round's most consequential operational event and it is recorded, not summarised away.
- **Baseline tests:** Python 921; Node 305 (301 pass / 4 skipped)
- **Final tests:** Python **981** (+60); Node **310** (306 pass / 0 fail / 4 skipped, +5)
- **Branch coverage (changed files):** `references/scratch_workspace.py` **83.6887%** (floor 83); `references/finding_guard.py` **92.8635%** (floor 91); `tools/*` and `references/review-cycle-phase-contract.py` floors both rc 0
- **Mutation score (changed files):** N/A — no mutation harness is configured. Non-inertness was measured with revert probes instead (`## Probe results`).
- **Managed-probe capacity evidence:** `not applicable` — no managed production probe was allocated against this repository. Every agent worked in an ordinary detached Git worktree provisioned by the launch runtime, and every disposable fixture repository was built under the platform temporary root.
- **Managed-probe owner closeout:** `not applicable` — no owner was allocated.
- **Source-integrity evidence:** `git status --porcelain` was empty before wave 1 and after every wave merge. All eight agent worktrees were removed and `git worktree prune` run at each wave boundary; `git worktree list` shows only the primary checkout. All `impl-save/*` tags were deleted after their commits were merged. No shared or local Git configuration, refs, hooks or object maintenance were modified.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (594 findings, 344 cards, 225 open); compared 571 of 571 artifacts against the base`, re-run with this report staged (`## Staged re-run`).
- **Total cards:** 11 | ✅ 11 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-01` | implemented | `c04664b`; all six execution mechanisms reproduced at base and closed; `tests/test_foreign_repo_gate.py` 6 → 30 tests; revert probe reddens exactly the 24 new cases |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-02` | implemented | `0c9b2e4`; `_ident_worst_case(4000)` 36800 → 47000, measured per path against a real checkout |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-03` | implemented | `0c9b2e4`; `submodule.recurse=false` in `_TRUSTED_MUTATION_CONFIG`; three argv assertions widened, derived-key assertion added |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-04` | implemented | `0143712`; `Popen(start_new_session=True)` + `_kill_child_group` SIGTERM→grace→SIGKILL, bounded reap before `close()`; four revert probes matched |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-05` | implemented | `3a4adfa`; `COVERAGE_PACKAGE_BUDGET_MS = 300000`, `detached: true`, group kill swallowing `ESRCH`; bound test 517 ms; revert probe matched |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | implemented | `28b08e8`; tools README records the determination and both refuted hypotheses; four browser tests bounded at 300000 ms; new `nested-gate-contract.test.js` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-07` | implemented | `12d7433`; `refuse[sd]? by name` 2 → 0; eight shapes derived by AST and floored at 8; differential classification; three non-vacuity tests |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-08` | implemented | `0b4687a`; `ChainHeadInImplementationReportsTests` with boundary `d3109e3`, floors 26/5, mutation self-probe; `start-impl/SKILL.md` 29,996 B |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-09` | implemented | `12d7433`; identical disclosure line in all three fences naming the 300000 ms bound; `read_gate_blocks` still one distinct value |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-10` | implemented | `12d7433`; `setup-node@v4` on `markdown-toolkit`; `tests/node_runtime.py` skip-guard; npm-audit anchor re-scoped to the `prototype-tools` slice |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-11` | implemented | `1370770`; derived floor-inventory guard plus two non-vacuity subtests, no exclusion list |

Fix level: inline (1 occ.) for every card; no card reached the 3+ shared-mechanism threshold.

## Agent base mismatch — every agent, both dispatches

Each of the eight agents' first action returned `02e17924ddf07acdeeb2e4a6626334635b62e648`, an
ancestor twelve to fifteen commits behind the expected base, in whose tree the guide file does not
exist. The launch runtime provisioned every worktree from a ref cached before the round's plan
commit landed.

- **Wave 1, first dispatch.** Workstream A investigated, confirmed the expected base was a pure
  fast-forward descendant with a clean tree, ran `git merge --ff-only`, and completed both its cards.
  Workstreams C, D and F followed the procedure as written — which prescribes only "stop" — and
  returned having read and written nothing. That dispatch cost 2,283,970 ms and 547,175 subagent
  tokens for one workstream's output.
- **Recovery.** The orchestrator added an explicit authorised recovery to every subsequent prompt:
  clean tree plus HEAD an ancestor of the expected base means fast-forward and proceed; divergent or
  dirty still stops. All seven remaining agents took that path and none was wasted.
- **This is the second recorded occurrence of the same failure.** `references/runtime-execution.md`
  already documents the 2026-08-02 instance. The 2026-08-02 fix was detection-only, and detection
  fired correctly here while the run was still wasted.

The defect is recorded as open work in
`docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-01`, together with
`#OP-02` for the related finding that the block `start-impl/SKILL.md` copies into every agent prompt
tells each agent to run the whole suite. Both entered the open set during this round under an
operator-confirmed scope change; neither is planned by this guide and neither is claimed as done here.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-A1` | `…#IMPL-02` | `references/scratch_workspace.py` | `return size + (size // 4) * 43` → `return size + (size // 5) * 41` | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_ident_keyword_expansion_is_bounded_instead_of_underestimated` | match | `test_ident_keyword_expansion_is_bounded_instead_of_underestimated` (`36800 not greater than or equal to 47000`) |
| `PROBE-A2` | `…#IMPL-03` | `references/scratch_workspace.py` | the `submodule.recurse=false` pair and its comment removed from `_TRUSTED_MUTATION_CONFIG` | `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_teardown_revalidates_the_row_after_clean_before_unlock` | match | `test_worktree_preserves_functional_probe_contract`, `test_teardown_revalidates_the_row_after_clean_before_unlock` |
| `PROBE-G1` | `…#IMPL-01` | `references/finding_guard.py` | whole file reverted to `3e5e1c3` (byte-identical blob to the base) | `python3 -m unittest tests.test_foreign_repo_gate` | match | behavioural failures — `test_a_repository_configured_clean_filter_never_executes`, `test_a_clean_filter_on_unguarded_paths_never_executes`, `test_a_default_post_index_change_hook_never_executes`, `test_a_configured_hooks_path_hook_never_executes`, `test_a_promisor_repository_never_executes_its_transport`, `test_a_submodule_owned_clean_filter_never_executes`, `test_a_nested_repository_under_a_guarded_tree_is_refused_by_name`, `test_a_constant_filter_cannot_launder_a_rewritten_committed_report`, `test_a_filtered_guarded_path_is_refused_by_driver_not_as_immutability`, `test_a_driver_name_no_override_can_express_is_refused_by_name`; plus `AttributeError` errors from the missing helpers, a weaker signal stated rather than counted as behavioural evidence — `test_a_tree_with_no_gitlink_reports_none`, `test_a_gitlink_under_a_guarded_tree_is_reported_by_path`, `test_a_wedged_git_is_an_error_not_an_empty_gitlink_list`, `test_a_root_outside_a_work_tree_is_an_error_not_an_empty_list`, `test_no_declared_driver_is_the_empty_override_not_an_error`, `test_a_declared_driver_becomes_four_empty_overrides`, `test_a_driver_name_no_override_can_express_is_named_in_the_error`, `test_a_wedged_git_is_an_error_not_an_empty_override_set`, `test_an_empty_path_list_asks_git_nothing`, `test_an_unattributed_path_is_not_reported`, `test_an_attributed_path_is_reported_with_its_driver`, `test_an_explicitly_unset_filter_is_not_a_violation`, `test_a_wedged_git_is_an_error_not_an_unattributed_verdict`, `test_a_failing_check_attr_is_an_error_not_an_unattributed_verdict`. The six pre-existing cases stay green |
| `PROBE-H1` | `…#IMPL-04` | `references/scratch_workspace.py` | `process.communicate(timeout=child_timeout)` → `process.communicate()` | `python3 -m unittest …ScratchWorkspaceContractTests.test_every_module_subprocess_carries_an_explicit_bound` | match | `test_every_module_subprocess_carries_an_explicit_bound` |
| `PROBE-H2` | `…#IMPL-04` | `references/scratch_workspace.py` | the SIGTERM/SIGKILL loop reduced to `((signal.SIGKILL, CHILD_GROUP_REAP_SECONDS),)` | `python3 -m unittest …ScratchWorkspaceContractTests.test_a_child_deaf_to_sigterm_is_escalated_to_sigkill` | match | `test_a_child_deaf_to_sigterm_is_escalated_to_sigkill` |
| `PROBE-H3` | `…#IMPL-04` | `references/scratch_workspace.py` | the surfaced-teardown block → the pre-card `contextlib.suppress(Exception)` shape | `python3 -m unittest …ScratchWorkspaceContractTests.test_a_teardown_failure_on_the_bound_path_is_never_reported_as_clean` | match | `test_a_teardown_failure_on_the_bound_path_is_never_reported_as_clean` |
| `PROBE-H4` | `…#IMPL-04` | `references/scratch_workspace.py` | `self._kill_child_group(process)` moved to after `self.close()` | same as `PROBE-H3` | match | `test_a_teardown_failure_on_the_bound_path_is_never_reported_as_clean` |
| `PROBE-E1` | `…#IMPL-05` | `design-prototype/tools/test/quality/executable-quality.test.js` | `detached: true,` removed and `killCoverageProcessGroup(result.pid)` → `true`; `timeout:` kept | `NODE_V8_COVERAGE=<scratch> node --test test/quality/executable-quality.test.js` | match | `the nested coverage bound fails by name and takes the whole process group with it` (`grandchild 60590 outlived the bound`) |

Every restore was verified byte-identical (`cmp` / `filecmp`). `PROBE-E1` is a Node-side probe, which
`tools/probe_runner.py` correctly refuses (`predicted-test-unknown` — it resolves names only under
`tests/`), so it was measured by hand with the baseline half checked first, per CLAUDE.md. Its
command is scoped with `NODE_V8_COVERAGE` on purpose: without it the reverted file is also executed
by the two real nested coverage runs, and the set difference becomes two tests for one defect.

**One mutation was deliberately not probed.** Reverting `start_new_session=True` in `IMPL-04` would
put the child in the *test runner's* process group, so `os.killpg` would signal the test process
itself. Workstream H stated this rather than running it.

## Architectural changes

- **Deny-by-default host Git configuration plus a path-attribute refusal** (`references/finding_guard.py`).
  `_HOST_GIT_CONFIG` now also neutralises `core.hooksPath`; `_git` passes `GIT_NO_LAZY_FETCH=1`;
  `_declared_filter_drivers`, `_filter_attributed_paths` and `_nested_repositories` add a refusal
  before any `diff`/`status`. The comment claiming "the executable hook is the one thing worth
  closing" is gone, replaced by the deny-by-default rationale.
- **Process-group bound for the managed probe child** (`references/scratch_workspace.py`):
  `CHILD_TERMINATION_GRACE_SECONDS`, `CHILD_GROUP_REAP_SECONDS`, `_kill_child_group`.
- **Injectable bound plus process-group reap for a synchronous spawn**
  (`design-prototype/tools/test/quality/executable-quality.test.js`).
- **Shared Node-major resolver for Python tests that shell into Node** (`tests/node_runtime.py`).
- **Production-derived, floored subject sets for two prose-versus-code guards**
  (`tests/test_binding_behaviour_claim_contract.py`, and `ChainHeadInImplementationReportsTests` in
  `tests/test_report_content_contract.py`).

## Warnings

- **`tools/probe_runner.py::_terminate` retains the latent pipe-drain hang.** Workstream H
  deliberately did not copy that shape into `ScratchWorkspace.run`, because the card's own edge case
  — a grandchild holding the capture pipes blocks the post-kill drain for the whole bound — is
  exactly what it does. `probe_runner` was outside H's file ownership and was not touched. This is
  the same instance-versus-class shape as `CR-01`: the instance is closed in `scratch_workspace.py`
  and the class remains open one file away. It is **not** claimed as fixed and no card planned it.
- **`test_a_child_deaf_to_sigterm_is_escalated_to_sigkill` runs 8.5 s**, above the card's ~8 s
  guidance (which was written for the grandchild test, at 7.7 s). Both are Darwin-only and skip
  cleanly elsewhere.
- **On a host whose ambient Node is not major 22, `IMPL-10`'s skip-guard silently skips an entire
  test class.** Wave 3's own suite run reported 976 tests with `skipped=2`; the orchestrator's run
  with `/usr/local/opt/node@22/bin` first on `PATH` reported **981 with zero skips**. A suite that
  skips those tests is not the suite that proves them — select Node 22 before running the Python
  block, not only the Node one.

## CLAUDE.md Changes Made

`## Current state` was rewritten for the estimator passage (no claim of a refusal the estimator does
not perform; the upgrade-path sentence deleted; `_assert_required_paths_materialized` named as what
flags the sparse-checkout risk after allocation), a new `### Checkout estimator dispositions`
subsection carries one machine-readable claim per production shape, the `- Version:` line moved to
`9.0.0`, the published quality-gate fence gained the nested-coverage disclosure line, and the round's
behaviour changes were recorded — the guard's structural denial and new refusals, the probe child's
process-group kill, and the nested Node command's budget.

## Deviations from plan

- **`IMPL-01` deliberately did not follow its source finding's recommendation.** The guide said so in
  advance and the card's Context records why: enumerate-and-neutralise was refuted during planning.
  The implementation closes the surfaces structurally and refuses by path attribute instead.
- **`IMPL-01`'s pathspec re-measurement changed the plan's expectation.** The guide required the
  question be re-measured with the marker cleared after fixture setup and the result recorded either
  way. It **reproduces**, under a condition neither prior measurement isolated: a driver attached
  only to non-guarded paths executes when a guarded path is *simultaneously* stat-dirty — the
  ordinary state of every lifecycle round, since the round writes its own report. Per-driver
  neutralisation was therefore added on top of the structural denial, which the guide had made
  conditional on exactly this reading.
- **`IMPL-03` found three argv-pinning assertions, not the four the card's edge-case note implied**
  (two `[:8]` slices plus one full-equality tuple). Verified by revert probe rather than by reading.
- **`IMPL-04` did not copy `probe_runner._terminate` literally**, for the reason in `## Warnings`.
- **`IMPL-07`'s non-vacuity companion iterates over shapes, not over instruction files.** The card
  said "plants a wrong disposition in each instruction file in turn", but only `CLAUDE.md` carries
  disposition claims, so a per-file reading would be vacuous. Workstream B flagged this
  interpretation explicitly for `impl-verify` to judge.

## Failed / skipped cards

None.

## Suggested Memory Updates

- *Orchestration preference (feedback)* — when a wave of parallel agents shares one repository, give
  each agent the authorised recovery for a stale base rather than only the stop rule. The stop rule
  alone cost three of four workstreams in this round's first dispatch, and the recovery is a
  non-destructive fast-forward that one agent found unaided.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0249.md`
  using this exact implementation-report path; never discover or substitute it.

## Staged re-run

This report is staged (`git add`) and the full Python suite re-run with it staged, because
`tracked_markdown_records()` reads `git ls-files` and a content-level gate cannot see an unstaged
report. `REPORT_ROLE_NAME` matches `-impl-report-`, so this report is a subject of the report-content
contract — and specifically it is the **first post-boundary subject** of `IMPL-08`'s new
`ChainHeadInImplementationReportsTests`, whose `Previous verification-chain head` cell must read
`none` on this first pass. That guard biting this report is the intended first bite, predicted by the
card, not an accident.

Measured with this report staged, results recorded in `## Handoff`.

## Handoff
- Source: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- Scope: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`
- State: `implemented`
- Evidence: `3060a448944a21efc7cb7f367d600140c65a6941`; Python `Ran 981 tests`, `OK`, zero skips with Node 22 on `PATH`; four coverage floors rc 0 (`scratch_workspace.py` 83.6887%, `finding_guard.py` 92.8635%); `finding_guard.py check` ok (594 findings, 344 cards, 225 open); `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy`, `shellcheck` all rc 0; Node block green under `timeout 900` — `npm run test` rc 0 in 93 s with 310 tests / 306 pass / 0 fail / 4 skipped, npm-audit policy 0 advisory paths, `test:coverage`/`format:check`/`lint` rc 0; eight revert probes, all `match`
- Next: `/impl-verify docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0249.md`
