# Implementation Report — the round-21 repair of IMPL-2, delegated to Codex

**Delivery round:** 22 of 50 (`D-12`) — a dirty exact repair and its fresh verify are the next round
**Source:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md`, `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md`
- **Source report:** `docs/audits/operator-findings-20260908-1112-round-21-package.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** dirty exact repair
- **Verification feedback:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md` — `IMPL-2` recorded `partial`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-impl-report-20260908-1330.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-2`
- **Worker terminal receipts:** one delegated writer, `complete`, dirty closeout as the protocol requires.
- **Ownership result:** clean. The writer changed exactly its two scoped paths.
- **Result commit:** `44ac2e858a7c49fa42b310ba236180f5472de5bc` — one delegated writer commit cherry-picked; no integration commit was needed.
- **Installation:** `tracked 30; agent 30` — `./install.sh` exit 0
- **Toolkit version:** 14.0.0
- **Runtime and workspace mode:** **Codex**, `gpt-5.6-luna` at effort `max`, `--sandbox workspace-write`, its own detached worktree, launched by `python3 tools/codex_wave.py --cards IMPL-2`. **This is the first `--cards` subset launch the toolkit has performed**, on the form `IMPL-3` of this same guide delivered hours earlier, and it repairs a card of the round that built it. `F-62` — recorded in round 15, never carded, worked around for five rounds — is closed in use, not only in code.
- **Reasoning tier applied:** `standard` per the plan's Agent 4 line; the Codex adapter resolved it live from `references/runtime-execution.md` and the `model/list` catalogue to `gpt-5.6-luna` / `max`.
- **Agent bases:** the writer opened at the repair base and reported it.
- **Routing receipt:** `codex-wave-v1` at the wave record, with its own `tier-resolution.json`, `calls.json` and `model-list.json` catalogue snapshot.
- **Cost vector:** one delegated Codex writer: prompt/context bytes 32,564 B of brief, passed by path. Wall clock and token totals are `unavailable` from the wave record. Orchestrator-side: 1 launch, 0 retries, 0 handoffs, one whole-tree run.
- **Baseline tests:** `Ran 3355 tests in 401.1s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `cb52a103c56284baa51de40c116cfb8f9b117dbb` by the independent verifier
- **Final tests:** 3356 (+1 against the 3355 baseline), `Ran 3356 tests in 455.8s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, exit 0, measured at `44ac2e8`
- **Branch coverage (changed files):** every floor exit 0 at the result commit
- **Mutation score (changed files):** the orchestrator falsified the delivery itself — see `## Probe results`
- **Managed-probe capacity evidence:** `unavailable`
- **Managed-probe owner closeout:** `unavailable`
- **Source-integrity evidence:** worktrees beyond the primary checkout **38** (`git worktree list | wc -l` minus one); `impl-save/*` tags **0** (`git tag --list 'impl-save/*' | wc -l`); `worktree-wf_*` branches **86** (`git branch --list 'worktree-wf_*' | wc -l`); uncommitted paths at the result commit **0** (`git status --porcelain`).
- **Final post-join global audit:** `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck --severity=error` all exit 0
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-2` | implemented | Codex, `gpt-5.6-luna`/`max` — DoD 4/4. Reading re-run **by the orchestrator** in the writer's own worktree before integration and re-confirmed at the result commit `44ac2e858a7c49fa42b310ba236180f5472de5bc`: ``{'guard_symbol': True, 'production_call_sites': 1}``, against a value at the verification of ``{'guard_symbol': True, 'production_call_sites': 0}``. The call is placed in `_commit_gated_plan` immediately before the real `git commit`, and `staged_paths_match_dispatch` raises `DispatchRefused` naming every surplus path, so the unassigned call is a guard invocation rather than a discarded return. Falsified independently by the orchestrator: replacing the call with `pass` reddens exactly `GateCommitTests.test_commit_path_consults_staged_subject_guard_before_commit` (1 failure of 77) and restoring it returns the module to green. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|----------------------------|----------------|
| 1 | IMPL-2 | `tests.test_lifecycle_gate_dispatch` | `staged_paths_match_dispatch` was defined at `tools/lifecycle_gate_dispatch.py:864` and called only from five tests, so the guard `F-94` needed ran on no production path → it is called in `_commit_gated_plan` one line before `git commit`, over the plan's own admitted evidence paths | `production_call_sites` 0 to 1; the module goes 77 tests green, and 1 failure the moment the call is inert |

## Probe results

One probe, run by the orchestrator rather than the writer, because a delegated runtime's returned values are a claim set and this is the claim the whole repair rests on.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| PROBE-01 | IMPL-2 | `tools/lifecycle_gate_dispatch.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBwYXNzXG4iLCJvbGQiOiIgICAgc3RhZ2VkX3BhdGhzX21hdGNoX2Rpc3BhdGNoKHJvb3QsIHR1cGxlKGl0ZW0ucGF0aCBmb3IgaXRlbSBpbiBwbGFuLmV2aWRlbmNlKSlcbiIsInRhcmdldCI6InRvb2xzL2xpZmVjeWNsZV9nYXRlX2Rpc3BhdGNoLnB5In0` | `python3 -m unittest tests.test_lifecycle_gate_dispatch` | reddens | the one-member set difference `GateCommitTests.test_commit_path_consults_staged_subject_guard_before_commit` |

## Architectural changes

None. One call site and one test.

## Warnings

**The card this repairs shipped dead code, and my own implementation report did not notice.** The round-21 report credited `IMPL-2`'s guard with a refusal observed during integration; that refusal is `derive_staged_gate_plan`'s pre-existing `foreign staged work is outside the requested plan`, present at the guide's base commit `a4a2138`. The independent verification found it and this repair is its consequence. A guard that is correct in isolation and called by nothing is indistinguishable, from a green suite, from a guard that works — which is the same class as the round's own `F-99`.

## CLAUDE.md Changes Made

None.

## Deviations from plan

None. The card's `#### What to do`, `#### Scope` and `#### Definition of Done` were unchanged; only the wiring the verification found missing was added.

## Failed / skipped cards

None.

## Suggested Memory Updates

- A `--cards` subset repair on Codex works end to end: `codex_wave.py --cards <ids> --sandbox workspace-write` selects exactly the owning agents, resolves its own tier pair from the live catalogue, and leaves an uncommitted worktree the orchestrator integrates.

## Follow-up

- `IV-01` and `IV-02` of the round-21 verification remain open and are round 22's carry-forward.
- `F-98`'s card — derive which registered runtimes accept a wave before choosing one — is the successor to `IMPL-3` and belongs in the same round.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md`
- Scope: `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md#IMPL-2`
- State: `implemented`
- Evidence: result commit `44ac2e858a7c49fa42b310ba236180f5472de5bc`; `Ran 3356 tests in 455.8s across 56 modules (0 failed)` exit 0; five coverage floors exit 0; the orchestrator's own falsification reddens exactly one named test
- Next: `/impl-verify docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205.md docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-impl-report-20260908-1520.md`
