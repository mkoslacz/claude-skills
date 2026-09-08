# Implementation Report — the round-22 repair of IMPL-2, second attempt: the regression the first one shipped

**Delivery round:** 22 of 50 (`D-12`)
**Source:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md`, `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1538.md`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md`
- **Source report:** `docs/audits/operator-findings-20260908-1112-round-21-package.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** dirty exact repair, second attempt
- **Verification feedback:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1538.md` — `pre-admission-blocked-v1`, which nevertheless measured the four questions and found a regression
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1538.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-impl-report-20260908-1520.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-2`
- **Worker terminal receipts:** one delegated writer, `complete`, dirty closeout as the protocol requires.
- **Ownership result:** clean. The writer changed exactly its two scoped paths.
- **Installation:** `tracked 30; agent 30` — `./install.sh` exit 0
- **Result commit:** `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b` — one delegated writer commit cherry-picked; no integration commit was needed.
- **Toolkit version:** 14.0.0
- **Runtime and workspace mode:** **Codex**, `gpt-5.6-luna` at effort `max`, `--sandbox workspace-write`, its own detached worktree, launched by `python3 tools/codex_wave.py --cards IMPL-2`. **The integration capture was taken before this launch**, unlike the previous attempt — that omission is `F-103` and it blocked the round-22 verification on `admitted_writer_owners`.
- **Reasoning tier applied:** `standard` per the plan's Agent 4 line, resolved live by the Codex adapter to `gpt-5.6-luna` / `max`.
- **Agent bases:** the writer opened at the repair base `6371f8bc3c6dab3d2fd426679376405ef1ebe09e` and reported it.
- **Routing receipt:** `codex-wave-v1` with its own `tier-resolution.json`, `calls.json` and `model-list.json`.
- **Cost vector:** one delegated Codex writer. Prompt/context bytes: **32,149 B** of worker brief, passed by path. Tokens: 534,125 at the last sampled point of the writer's event stream. Orchestrator-side: 1 launch, 0 retries, 0 handoffs, one whole-tree run.
- **Baseline tests:** `Ran 3356 tests in 396.0s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `88287cf24118c5f38fddf3a916d11ba3ed248983` by the independent verifier
- **Final tests:** 3357 (+1 against the 3356 baseline), `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, exit 0, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`
- **Branch coverage (changed files):** every floor exit 0 at the result commit
- **Mutation score (changed files):** the orchestrator ran the discriminating probe itself — see `## Probe results`
- **Managed-probe capacity evidence:** `unavailable`
- **Managed-probe owner closeout:** `unavailable`
- **Source-integrity evidence:** worktrees beyond the primary checkout **39** (`git worktree list | wc -l` minus one); `impl-save/*` tags **0** (`git tag --list 'impl-save/*' | wc -l`); `worktree-wf_*` branches **86** (`git branch --list 'worktree-wf_*' | wc -l`); uncommitted paths at the result commit **0** (`git status --porcelain`).
- **Final post-join global audit:** `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck --severity=error` all exit 0
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-2` | implemented | Codex, `gpt-5.6-luna`/`max` — DoD 4/4, re-measured by the orchestrator at the result commit `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`. The regression is gone and the fix is falsified **behaviourally**, which the previous attempt's evidence was not: the writer's new test `GateCommitTests.test_staged_rename_requested_subject_reaches_git_commit` was run by the orchestrator against the **pre-fix** production module and **failed**, then against the fix and **passed**, with the whole module at ``Ran 78 tests … OK``. Commit admission now unions each staged entry's rename `source_path` into the admitted paths, so a staged rename that is the requested subject reaches `git commit` exactly as it did before the first repair. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|----------------------------|----------------|
| 1 | IMPL-2 | `tests.test_lifecycle_gate_dispatch` | the first repair passed only `plan.evidence` paths as the admitted set while the guard adds `entry.source_path`, and `source_path` occurs nowhere else in the module, so a staged rename that was the requested subject was refused after the gates ran → admission unions each staged entry's rename source | the rename scenario goes red-before / green-after under the orchestrator's own run; module 77 tests to 78, all green |

## Probe results

One probe, run by the orchestrator, because the previous attempt was integrated on a probe that proved only that a line executes. This one reverts the fix and measures the regression returning.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| PROBE-01 | IMPL-2 | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBzdGFnZWRfcGF0aHNfbWF0Y2hfZGlzcGF0Y2gocm9vdCwgdHVwbGUoaXRlbS5wYXRoIGZvciBpdGVtIGluIHBsYW4uZXZpZGVuY2UpKVxuIiwib2xkIjoiICAgIHN0YWdlZF9lbnRyaWVzLCBzdGF0dXNfZXJyb3JzID0gX0dVQVJEX01PRFVMRS5fc3RhZ2VkX3N0YXR1cyhyb290KVxuICAgIGlmIHN0YXR1c19lcnJvcnM6XG4gICAgICAgIHJhaXNlIERpc3BhdGNoUmVmdXNlZChcImNhbm5vdCByZWFkIHN0YWdlZCBpbmRleDogXCIgKyBcIjsgXCIuam9pbihzdGF0dXNfZXJyb3JzKSlcbiAgICBhZG1pdHRlZF9wYXRocyA9IHR1cGxlKGl0ZW0ucGF0aCBmb3IgaXRlbSBpbiBwbGFuLmV2aWRlbmNlKSArIHR1cGxlKFxuICAgICAgICBlbnRyeS5zb3VyY2VfcGF0aFxuICAgICAgICBmb3IgZW50cnkgaW4gc3RhZ2VkX2VudHJpZXNcbiAgICAgICAgaWYgZW50cnkuaW5kZXggbm90IGluIChcIiBcIiwgXCI_XCIpIGFuZCBlbnRyeS5zb3VyY2VfcGF0aCBpcyBub3QgTm9uZVxuICAgIClcbiAgICBzdGFnZWRfcGF0aHNfbWF0Y2hfZGlzcGF0Y2gocm9vdCwgYWRtaXR0ZWRfcGF0aHMpXG4iLCJ0YXJnZXQiOiJ0b29scy9saWZlY3ljbGVfZ2F0ZV9kaXNwYXRjaC5weSJ9` | `python3 -m unittest tests.test_lifecycle_gate_dispatch.GateCommitTests.test_staged_rename_requested_subject_reaches_git_commit` | reddens | the one-member set difference `GateCommitTests.test_staged_rename_requested_subject_reaches_git_commit` |

## Architectural changes

None. One admission set widened and one test added.

## Warnings

**The guard this card delivers has no reachable effect on the normal call path, and the writer said so when asked.** Its exact words: *"inert but harmless on the normal call path; surplus is rejected earlier during plan re-derivation (`guard_calls=0`)"*. `_commit_gated_plan` re-derives the plan and refuses unless the staged set equals the requested set, and `--then-commit` requires `--path`, so by the time the guard runs the two sets are already equal. The card's DoD is met and the regression is gone; what the card does **not** do is close `F-94`.

**`F-94` remains open and this report does not claim otherwise.** Its scenario is an artifact staged in one invocation and swept by a later bare, pathspec-free `git commit`, which never enters this module. Closing it needs a guard on the index outside the dispatcher — a separate card, named in `## Follow-up`.

**Two attempts were needed because the first was integrated on the wrong evidence.** The orchestrator's probe made the new call inert and watched one named test redden; that proves reachability and says nothing about behaviour, and a regression shipped behind it. Recorded as `F-104`.

## CLAUDE.md Changes Made

None.

## Deviations from plan

None.

## Failed / skipped cards

None.

## Suggested Memory Updates

- A revert probe answers only the question it asks. Making a call inert proves the call runs; it does not prove the guard is correct, and the difference is where a regression hides.
- `codex_wave.py` writes both an event stream and a native record; `round_evidence.py capture --record` wants the **native** one. A Codex agent driven through the app-server has no `codex exec` child, so process absence is not evidence it died — the event stream is.

## Follow-up

- **`F-94`'s real closure**: guard the index outside the dispatcher, where the bare-commit sweep happens.
- `IV-01` and `IV-02` of `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md` remain open for round 23's package.
- `F-98`'s card: derive which registered runtimes accept a wave before choosing one.
- `F-103`'s lesson: the capture-ordering rule is stated and read by a test, and executed by nothing at launch time — which is why its own author broke it within hours.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md`
- Scope: `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-2`
- State: `implemented`
- Evidence: result commit `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`; `Ran 3357 tests in 376.3s across 56 modules (0 failed)` exit 0; five coverage floors exit 0; the rename scenario measured red against the pre-fix module and green against the fix
- Next: `/impl-verify docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-impl-report-20260908-1610.md`
