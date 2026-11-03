# Pragmatic Review — v43

## Review moment
- **Date:** 2026-11-03 08:17:55
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 60200a15dd4d9f0707b3f22c5ec46a77b0f0c747 — release: 16.11.1 — the final close-round handover names the earlier waves it lacks
- **Scope:** `tools/delegated_routing.py`, `tools/inner_redispatch.py` and `tools/round_close.py`, limited to six defects a consumer session ("NOP Figma parity 1:1", `claude-code:adb518ff-69e3-4706-b329-2c56965859fd`) reported on 16.11.1 from `szallasappsource` worktree `nop-figma-parity-20261102` at `8833482825d1eb562fd35ba99ab06d687bb74847`
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.11.1

## Summary

Three of the six reports are refusals or displays whose text points at the wrong cause. Every check involved decides correctly, so the fix is to change what they say, not what they check. The executor-scope refusal is one message for two conditions. The execution-budget refusal names the fields of a contract but not where the contract lives. `progress` reads `version.txt` from the target repository instead of the toolkit. The consumer paid for the second one by launching Codex writers directly around the refusal, which the contract forbids, so its delivery has no writer or launch records. The other three reports ask for additions: a gate-feedback resume loop, a harness worktree warning and short-SHA expansion. Each is dropped or kept below with its reason.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | 💡 low | `tools/delegated_routing.py` `executor_choice_proof`, the `EXECUTOR_CHOICE_SCOPE: card tier is outside delegation scope` refusal | One refused `prepare` and a misdiagnosis in the consumer cycle on 2026-11-02. Act `#EXEC-08` of `docs/audits/operator-decisions-20261102-1400-nop-figma-parity-cycle-executor.md` (consumer commit `8657887`) carries the Delegation scope cell `economy+standard — IMPL-05 … IMPL-21 of the first guide (all `standard`); supersedes EXEC-07 for those cards`. The card was `standard`, so the refusal blamed the tier while the cause was the cell. The same command with `#EXEC-06` (cell exactly `economy+standard`) passed this step | Nothing. One `if` covers two conditions: a cell that is neither `economy+standard` nor `all`, and a tier outside `economy+standard`. Only the first condition's message changes; the exact two-value match stays | `e3aa3e09` ("Bind executor choice to one Review Cycle") wrote one message for both. `references/runtime-execution.md` already fixes the cell to `economy+standard` or `all`; a prefix match was weighed and rejected, because prose after the value could narrow or contradict it and the act format has no per-card scope | Split the existing condition: when the cell is not one of the two values, refuse with `EXECUTOR_CHOICE_SCOPE: Delegation scope cell must be exactly economy+standard or all; read '<cell>'`; keep the tier message for the tier case. No new check |
| CR-02 | 5 | ⚠️ med. | `tools/inner_redispatch.py` `admit` and `reserved_at`, the refusal `INNER_REDISPATCH: launch needs exact execution_budget {record, feedback, kind, cycle, dispatch}` | One refused `prepare` in the consumer cycle on 2026-11-02, followed by direct `codex exec --model gpt-6-luna … --sandbox workspace-write` launches for every later `standard` card. Those launches wrote no writer or launch records for `worker_terminal_record.py`, `tier_honouring.py` or protected admission. The consumer reported it found "no documented producer" for a wave's first launch. The producer is the operator, from the literal example in `references/execution-cost-controls.md` `### Internal redispatch bound`. `start-impl/SKILL.md` names only the `references/runtime-execution.md` hop, and that hop is a two-line pointer | Nothing. The refusal is correct and stays. Only its text gains the name of the section that holds the example | `ee103dad` ("enforce bounded scoped execution") wrote the refusal with the field set and no pointer; searched `git log -S"launch needs exact execution_budget"` | Change both copies of the string to end `… {record, feedback, kind, cycle, dispatch}; see references/execution-cost-controls.md ### Internal redispatch bound for the request (the ledger round_close.py ledger-init created; feedback initial on a wave's first attempt)`. Pinned strings in `tests/test_inner_redispatch.py`, `tests/test_round_close.py` and `tests/test_wave_driver.py` move with it. No check is added |
| CR-03 | 5 | 💡 low | `tools/round_close.py` `render_progress`, `version_file = root / "version.txt"` | Every `progress` run on a target repository prints `**Toolkit version:** unavailable`, as the consumer reported for its guide `docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400.md`. The read is a second version lookup beside the module's own `TOOLKIT_ROOT` | Nothing. `references/version-display.md` says the version comes from the toolkit's own `version.txt`, "never a signal about the target project". Inside this repository both paths are the same file, which is why no test noticed | `8e300525` added it with `--root`; no record chooses the target's file; searched `git log -S'version_file = root / "version.txt"'` | Read `TOOLKIT_ROOT / "version.txt"` (the constant `round_close.py` already defines) instead of `root / "version.txt"`. No new lookup |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v43.md#CR-01` | A Delegation scope cell carrying prose after `economy+standard` is refused with a message that names the cell it read, while a tier outside the scope keeps the tier message | From the repository root: `python3 -m unittest tests.test_delegated_routing.DelegatedRoutingTests.test_a_scope_cell_with_prose_names_the_cell_it_read`. The observable is the exit status of a test the card writes over `executor_choice_proof` | `FAILED (errors=1)` at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`; the test is absent |
| `docs/audits/pragmatic-review-report-v43.md#CR-02` | A launch without `execution_budget` on a cycle guide is refused with a message that names `references/execution-cost-controls.md` | From the repository root: `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests.test_a_missing_execution_budget_names_its_contract`. The observable is the exit status of a test the card writes over `inner_redispatch.admit` | `FAILED (errors=1)` at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`; the test is absent |
| `docs/audits/pragmatic-review-report-v43.md#CR-03` | `progress` on a target repository without `version.txt` prints the toolkit's version | From the repository root: `python3 -m unittest tests.test_round_close.RoundCloseProgressTests.test_progress_prints_the_toolkit_version_not_the_target_version`. The observable is the exit status of a test the card writes over `render_progress` on a fixture repository | `FAILED (errors=1)` at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`; the test is absent |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `prepare`'s full-SHA base refusal (`WAVE_DRIVER_BASE: base must be a full lowercase SHA`, D6) | One retry for an operator who types a short SHA; the message already says what to pass | The base binds the reservation commit, the writer briefs and the HEAD precondition byte for byte; expanding a short SHA adds a resolution step whose answer can change as objects arrive. The refusal is clear and costs one `git rev-parse` | `tools/wave_driver.py` `FULL_SHA`, from `f0614804` |
| The isolated-workspace base rule (D4) | One blocked worker per stale provisioning, caught before any edit | `references/runtime-execution.md` `## Isolated workspace` already says the harness may cut a worktree from a stale ref ("measured at 30 of 54 agents in one session"), that the worktree "must be provisioned at the expected base before launch", and that the `## Mandatory HEAD precondition` stops the worker. The consumer's precondition caught exactly that, so the rule worked as written. The harness setting `worktree.baseRef: "head"` is host configuration, outside the toolkit | consumer F-01 in `docs/cycle-state/review-cycle-capability-20261102-1400-failures-20261102-2330.md` |
| The exact two-value Delegation scope cell | One cell an operator must write without prose | It is what makes an act machine-readable; CR-01 changes only the message | `references/runtime-execution.md` executor acts |

## Additive recommendations found and dropped

- A gate-feedback resume loop for a delegated writer whose sandbox cannot run the toolchain (D3): an addition. The existing route is `tools/writer_checks.py`, which leaves an unrunnable check pending for `final-integration`. Its failure there then goes through the delegated fix stage or a repair attempt, and each attempt has its own records. The consumer's hand-driven `codex exec resume` passes sit outside that route.
- Generating `execution_budget` for a wave's first launch (D2): an addition beside a literal one-line example. CR-02 points the refusal at it instead.
- Accepting a prefix of the Delegation scope cell (D1): it loosens a machine-read cell. Rejected in CR-01.
- Expanding a short SHA in `prepare` (D6): an addition. Kept above.
- A `start-impl` warning about harness worktree bases (D4): an addition to a mandatory-path file whose rule already exists in `references/runtime-execution.md`.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v43.md low`
