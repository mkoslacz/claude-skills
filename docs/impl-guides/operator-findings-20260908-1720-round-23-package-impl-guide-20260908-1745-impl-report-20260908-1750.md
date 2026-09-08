# Implementation Report — the round-23 package — the first wave delivered entirely on Codex

**Delivery round:** 23 of 50 (`D-12`)
**Source:** `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md`
- **Source report:** `docs/audits/operator-findings-20260908-1720-round-23-package.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-6`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-7`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-8`
- **Worker terminal receipts:** seven captured writers; the eighth is recorded `blocked` below with its refusal.
- **Ownership result:** clean for the seven. Each changed only its own scoped files, 2 to 4 paths, all disjoint.
- **Installation:** `tracked 30; agent 30` — `./install.sh` exit 0
- **Result commit:** `0555c4886d1c2db324a96aa6c512ac243dd474f5` — seven delegated writer commits cherry-picked (`eaaaff5`, `cd34c21`, `c70250a`, `e114040`, `60f7b1f`, `6d9db92`, `9d790f4`) and the integration commits above them
- **Toolkit version:** 14.0.0
- **Runtime and workspace mode:** **Codex, for the whole wave** — the first wave of this cycle to leave the Claude harness entirely. Eight agents, one detached worktree each, `--sandbox workspace-write`, launched by `python3 tools/codex_wave.py`. **The route was derived rather than assumed**, which is `F-98`'s rule applied for the first time: both registered runtimes were measured against this exact wave before one was chosen — `codex ACCEPTS — 8 briefs bound to 8 agents`, `claude-code ACCEPTS — 8 agents, every brief on disk` — and the choice is recorded beside the rejection of none, because there was none.
- **Reasoning tier applied:** resolved live from the Codex catalogue rather than typed: `high` → `gpt-5.6-sol` at `ultra` (Agents 1 and 5), `standard` → `gpt-5.6-luna` at `max` (the other six).
- **Agent bases:** all eight opened at the wave base.
- **Routing receipt:** `codex-wave-v1` with its own `tier-resolution.json`, `calls.json` and `model-list.json`.
- **Cost vector:** eight delegated Codex writers. Prompt/context bytes: **266,561 B** of worker briefs, passed by path. Token and wall-clock totals are `unavailable` from the wave record. Orchestrator-side: **2 launches** — the first produced nothing and is recorded as a failure below — 1 re-run of a single card, 0 handoffs, four whole-tree runs.
- **Baseline tests:** `Ran 3357 tests in 376.3s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `a21e4d3e3177c7a4b5d37be83cd9bbd7e3bf608b`
- **Final tests:** 3376 (+19 against the 3357 baseline), `Ran 3376 tests in 240.4s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `0555c4886d1c2db324a96aa6c512ac243dd474f5`, exit 0
- **Branch coverage (changed files):** every floor exit 0 at the result commit
- **Mutation score (changed files):** `unavailable` — no card declared a mutation probe
- **Managed-probe capacity evidence:** `unavailable`
- **Managed-probe owner closeout:** `unavailable`
- **Source-integrity evidence:** worktrees beyond the primary checkout **48** (`git worktree list | wc -l` minus one); `impl-save/*` tags **0**; `worktree-wf_*` branches **86**; uncommitted paths at the result commit **0**.
- **Final post-join global audit:** `finding_guard.py check` exit 0 (1175 findings, 1239 cards, 124 open); `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck --severity=error` all exit 0
- **Total cards:** 8 | ✅ 7 | ❌ 0 | ⏸️ 1

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-1` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`: ``{'integration_capture_mentions': {'start-impl/SKILL.md': 2, 'impl-verify/SKILL.md': 3, 'outcome-review/SKILL.md': 2, 'tools/round_evidence.py': 4, 'tools/wave_driver.py': 2}, 'surfaces_naming_it': 5, 'surfaces_total': 5}`` — the reading **moved**: `surfaces_naming_it` 3 → **5 of 5**. The two tools that take the capture, which the round-21 card left silent, now name it. |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-2` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`: ``{'core_hooksPath': 'hooks', 'tracked_hook_files': 1, 'install_sh_sets_it': True}`` — the reading **moved on every key**: `core_hooksPath` `None` → `hooks`, `tracked_hook_files` 0 → 1, `install_sh_sets_it` False → True. The hook is live in this checkout and refuses `F-94`'s exact scenario. |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-3` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`: ``{'reader_exists': True, 'referenced_by_dispatcher': True, 'referenced_by_gate_scope': False, 'undeclared_proxies_in_the_newest_source_report': 7}`` — the reading **moved**: `referenced_by_dispatcher` False → True. `referenced_by_gate_scope` stays False, which the DoD did not require. The 7 undeclared proxies are round 21's committed report, which the prospective rule does not condemn. |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-4` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`: ``{'codex_wave_writes_an_events_stream': True, 'tier_honouring_globs_every_jsonl': False, 'close_integration_exists': True}`` — the reading **moved**: `tier_honouring_globs_every_jsonl` True → False, so the event stream is no longer read as a launch record. |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-5` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`: ``{'fixed_numeric_timeouts': 0, 'configurable_bound': True}`` — the reading **moved on both keys**: `fixed_numeric_timeouts` 1 → 0 and `configurable_bound` False → True. |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-6` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`: ``{'start-impl/SKILL.md': {'mentions': 2, 'states_ordering': True}, 'impl-verify/SKILL.md': {'mentions': 3, 'states_ordering': True}, 'outcome-review/SKILL.md': {'mentions': 2, 'states_ordering': True}}`` — the reading **moved**: `states_ordering` False → True on `outcome-review/SKILL.md`, the surface that was blocked, and the obligation now sits on all three. |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-7` | blocked | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`: ``{'skills': 30, 'skills_naming_the_toolkit_root': 0, 'artifacts_born_under_the_toolkit_root': 0}`` — **unchanged, and correctly so — this card never integrated.** See `## Failed / skipped cards`. |
| `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-8` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`: ``7`` — the reading returns `7`. Its emission value was the prose `inadmissible — 7 undeclared-proxy rows`, so the two are not directly comparable and this report does not claim the reading moved; the card is judged on its DoD and named for the verifier's attention. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|----------------------------|----------------|
| 1 | IMPL-1 | `tests.test_lightweight_contract` | a rule about a toolkit action was prose pinned by a sentence-presence assertion → `references/review-lifecycle.md` states the three admissible enforcement shapes and `tests/gate_scope.py` carries the declaration, undeclared counting as behavioural | the rule exists with a prospective reader; the 150 committed assertions are untouched |
| 2 | IMPL-2 | `tests.test_foreign_repo_gate` | nothing guarded a bare pathspec-free commit → a tracked `hooks/pre-commit` plus `install.sh` setting `core.hooksPath` | the hook is live in this checkout and refuses `F-94`'s scenario; it names its own bypasses rather than overclaiming |
| 3 | IMPL-3 | `tests.test_falsifiable_card_contract` | a working proxy reader was wired into no gate → the staged-role gate runs it over a staged source report | `referenced_by_dispatcher` False → True |
| 4 | IMPL-4 | `tests.test_codex_wave` | the events stream and the native record were indistinguishable to a `*.jsonl` glob → they are separated | the glob no longer swallows the event stream |
| 5 | IMPL-5 | `tests.test_launch_preconditions` | a fixed 10 s bound raced the runner → the bound is configurable | `fixed_numeric_timeouts` 1 → 0 |
| 6 | IMPL-6 | `tests.test_runtime_execution_contract` | the capture obligation sat on two skills and not on the surface that was blocked → all three name it | `surfaces_naming_it` 3 → 5 |
| 7 | IMPL-8 | `tests.test_continuous_mode_contract` | the status display was a heading → the emission is observable | reported for the verifier's judgement rather than claimed |

## Probe results

No card declared a mutation probe. One reader repair during integration carried its own four-case control set and is described under `## Warnings`.

`docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-5` — no probe owed for DoD 3: that bullet's "genuine probe failure" is the `codex --version` precondition the module itself runs, not a mutation probe of this card's own bytes, and it is read by the card's own reading together with `tests.test_launch_preconditions`, which the wave gate ran green.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

**The toolkit gains its first executable enforcement of its own conduct.** `hooks/pre-commit` under a tracked `core.hooksPath` refuses a lifecycle path reaching an ordinary commit, and `install.sh` installs it — so the rule runs rather than being read. That is `IMPL-1`'s contract and `IMPL-2` is its first instance.

## Warnings

**`IMPL-7` never integrated and this report claims nothing for it.** Its writer finished with correct bytes, and two independent refusals kept them out. `F-106`: the writer's Codex rollout carries 5 truncated JSON lines of 646 in a 6.8 MB file, so `round_evidence.py capture` refused `DELEGATED_CHILDREN_UNREADABLE`; seven siblings of the same wave wrote clean rollouts, so it is one file rather than the launch. `F-107`: the `--cards IMPL-7` re-run then blocked before bootstrap, because `git merge --ff-only` writes `ORIG_HEAD` under the **primary** checkout's Git administration, which `--sandbox workspace-write` forbids — **the HEAD-recovery clause every brief carries cannot be executed by the runtime this cycle has just made the default**. Both refusals are correct; the consequence is that finished work has no admissible route in.

**The card's own DoD was unsatisfiable and its writer said so.** `IMPL-7` demanded that new tests cover the change while its `#### Scope` named three files, none of them a test file. The writer reported `FAILED` rather than claiming the bullet. That is a defect of the plan — mine — of the `F-80`/`F-81` shape, and it is recorded here rather than as an implementation failure.

**Two integration repairs, each with its control set.** `_literals_ordered_unchanged` in `tests/test_falsifiable_card_contract.py` produced a false positive against `IMPL-7`'s reading — it matched a retention word governing a different subject — and also missed a genuine pin when the retention word preceded the literal. Repaired to require the retention word to govern the literal, with four cases held. And the context-budget fixture was normalised by its own tool after I hand-wrote it with a different serialisation. Both are recorded as `F-109` and `F-111`, each **correcting an earlier row of mine that was wrong** (`F-108` and `F-110`).

**Three failures of my own in this round's mechanics.** The first Codex launch produced nothing because `$PF` was unquoted and zsh does not word-split, which is `F-01` recurring; I then reported it launched because the wrapper exited 0 while `codex_wave.py` exited 2, which is `F-101`; and I committed once behind a correctly-refusing dispatcher for the same reason.

**A gate that cannot pass, found while committing this round.** `F-112`: staging any executable-role path selects the full integration block, whose `node-integration` gate runs `npm ci`, and this repository has had no `package.json` since `design-prototype` left on 2026-09-07. The dispatcher spends 403 s and then fails on every staged executable path, and has since the extraction; it went unseen because all 62 `tools/`/`tests/` commits since were ordinary commits, which `hooks/pre-commit` deliberately permits.

## CLAUDE.md Changes Made

One, by `tools/context_budget_rerecord.py apply` rather than by hand: the quoted family maxima moved with the wave's mandatory-path growth.

## Deviations from plan

`IMPL-7` is the only card not delivered; every other card kept to its scope. The `experience` family was re-floored a second consecutive round, derived through `headroom_rule_floor` rather than a second copy of the arithmetic, and its acknowledgement records that the answer which scales is moving content off the mandatory path rather than raising the number again.

## Failed / skipped cards

- `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-7` — **blocked**, not failed. Bytes correct and in the writer's worktree; `F-106` made its provenance unreadable and `F-107` made its re-run impossible. Carried to round 24 with both refusals named.

## Suggested Memory Updates

- Derive which registered runtimes accept a wave before choosing one, and record the rejected alongside the chosen. Applied here for the first time; both accepted.
- A Codex writer under `workspace-write` cannot run `git merge --ff-only`: it writes `ORIG_HEAD` under the primary checkout's Git administration.

## Follow-up

- `IMPL-7`, `F-106`, `F-107` and `F-112` are round 24's, alongside the `IMPL-2` retirement the operator authorised in `D-48` and the 20 live failure rows.
- `F-26` is carried live by `D-51` and its effect is expected to re-emit.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md`
- Scope: `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-6`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-7`, `docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md#IMPL-8`
- State: `implemented`
- Evidence: result commit `0555c4886d1c2db324a96aa6c512ac243dd474f5`; `Ran 3376 tests in 283.7s across 56 modules (0 failed)` exit 0; five coverage floors exit 0; seven of eight cards captured and integrated
- Next: `/impl-verify docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745.md docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745-impl-report-20260908-1750.md`
