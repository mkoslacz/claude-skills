# Pragmatic Review — v24

## Review moment
- **Date:** 2026-10-27 13:55:00
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 8857ae756b301c5512f2a035d25d999d52658815 — docs: reserve planned dispatch attempt1-wave2 for wave 2 of docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md
- **Scope:** two delivery-pipeline defects from the Discweave delivery prompt Mateusz relayed on 2026-10-27, judged under G-48.
  - The prompt has seven items. Items 1–5 are already in 16.9.0 or were dropped with a reason:
    - Item 1 is `0b2a44c0` plus the cycle's `IMPL-17`.
    - Item 2 is `2f132ea3`, closed `landed` by G-115.
    - Item 3 is v22 `CR-19`, the cycle's `IMPL-18`.
    - Item 4 is v22 `CR-20`, `IMPL-19`.
    - Item 5 was dropped in v22: the verifier re-measures every DoD bullet.
  - This report prices item 6 (a native writer's continuation after context compaction) and item 7 (operator budget recovery).
- **Consumer evidence:** Discweave (`mkoslacz/discinventoryz`, branch `codex/wip-discweave-release-20261027`) was read only, at the pinned commits `c68650bb383f65237256143135e73375eded3d12`, `c25647532f8686fdd0ae00c7948a61f93a020a1f` and `7b5311ad299ab073edf341074dc53b5692080c4a`, in a scratch clone. The originating host's native logs were not available.
- **Evidence:** readings, outputs and fixtures are under `R24` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/v24/`, and `R24/SHA256SUMS` pins every file. `R24/RESULT.md` holds the full block per item.
- **Reviewer:** Claude (pragmatic-review skill). One read-only pricing agent measured both items, and each verdict was re-read against its block.
- **Toolkit version:** 16.8.3

## Summary

Both items are toolkit defects, and both reproduce in fixtures built from the toolkit's own test classes.
- `CR-01`: `start-native` cannot tell a writer's first start from its continuation. After a context compaction replays the brief, a native writer that re-runs the startup check against its own admitted edits is refused, and its completed work is stranded. The fix binds continuation to the retained first admission; it does not loosen first-write cleanliness.
- `CR-02`: the budget-amendment precondition is right, but its refusal names none of its four causes and no route. It also rejects the phase oracle's own word `implement`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 2 | ❌ crit. | `tools/codex_native.py` `admit_workspace` (at startup only siblings' dirty paths are allowed, so the starter's own edits always refuse); `tools/round_evidence.py` `start_native` and its `start-native` parser; the `startup` text `tools/wave_driver.py` renders into a native brief | **One writer's 45-minute delivery stranded in Discweave.** Agent 6's wave 4 dispatch was reserved at `9885443` (12:28:40) and survives only as the orchestrator's WIP commit `c2564753` (13:14:24): 9 files, +1505/−74, exactly the agent's owned set. Those bytes are no native writer capture, so the card still owes a delegated re-delivery out of a 2-cycle grant. Reproduced in a `NativeFlowTests` fixture. The first `start-native` returns `decision: proceed`; after the writer edits its own file, the second exits 1, `CODEX_NATIVE_EVIDENCE: the shared checkout carries unrelated or altered paths: f1.py` (`R24/out/6-repro.txt`). No continuation mode exists: `start-native --continue` exits 2, unrecognized (`R24/out/6-continue-flag-now.txt`). Compaction replays a brief whose only startup instruction is "Before writing, run …". | **Nothing.** A pre-existing own edit before any first start still refuses (`test_shared_start_refuses_foreign_self_ledger_and_head_changes`, unchanged). The canonical sentence "native shared writers need start-native PASS, others CLEAN" stays byte-identical in its 5 readers. | `b8af78c3` and `docs/context/native-codex-writer-20260927-0112.md`: "The new writer's own scope must remain untouched. Foreign edits, changed HEAD and overlapping scope still refuse." That rule targets a stale writer's leftovers *before* admission; no recorded case covers a writer's own edits *after* its admission. | **Bind continuation to the retained first admission.** On a pass, `start-native` appends one first-admission row binding declaration hash, agent, task, dispatch, base and HEAD to an append-only per-launch file beside the writer-checks ledger. `start-native --continue` admits only that writer's own owned paths when that row exists for the same declaration, dispatch and agent, and HEAD still equals the launch base. Every attempt, refusals included, is appended. No assistant or final-message text is read. `bind-native` refuses a first row outside the native spawn-to-terminal window. The brief adds one sentence: start once; after writing, continue with `--continue`. A completed native turn remains no product verdict. Rejected: admitting own edits whenever HEAD matches; a brief-only fix; reading exec output from the rollout. |
| CR-02 | 2 | ⚠️ med. | `tools/inner_redispatch.py` amend precondition (`--amend-request`; `_pending_implementation`) | **One refusal with no cause or route.** It sent Discweave to read the source, and the nearest-looking recovery, re-running `replay`, would have spent delivery round 2 of 5. `INNER_REDISPATCH: amendment needs the existing pending implementation ledger` covers four causes: not a ledger, wrong parent, not the single cycle ledger, wrong phase or guide. `_pending_implementation` requires the cell `implementation`, while the oracle's phase word is `implement` (`Phase.IMPLEMENT`). A ledger whose latest row says `implement` exits 2; `implementation` exits 0 with `effective_limit=3` (`R24/out/7-repro-vocabulary.txt`). Committed ledgers carry `implement` (toolkit 3, Discweave 5) more often than `implementation` (2, 3). | **Nothing.** The precondition stays. An amendment still needs a durable pending implementation observation; v6 `CR-03` kept `_pending_implementation` deliberately. Discweave's recovery (`8919d95`, a late honest O1 through the public `observe`, then the grant at `61efd50`) is the existing correct route. | `R24/out/7-justification-gitlog.txt`. Nothing records why the refusal is one sentence for four causes or why `implement` is refused. | **Split the refusal into its causes.** The phase branch names the latest Iter, phase and guide, and names `round_close.py observe` (same round, exact O(n) predecessor, costs unchanged) with "never re-run replay". Accept the exact cell `implement` beside the legacy `implementation`. Not proposed: inferring permission from a package row, resetting costs, backdating admission, a new round, or an unauthenticated increase. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v24.md#CR-01` | The continuation regression's verdict | From the repository root: `python3 -m unittest tests.test_codex_native_flow.NativeFlowTests.test_start_native_continuation_binds_the_first_admission`. The observable is the exit status; the test covers true continuation, a missing first admission, another declaration, dispatch or HEAD, foreign edits, and contradictory terminal prose. | Exit 1, `FAILED (errors=1)`: the test is absent at `8857ae75` (`R24/readings/cr01.txt`) |
| `docs/audits/pragmatic-review-report-v24.md#CR-02` | The named amend refusal and the `implement` phase word | From the repository root: `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests.test_amend_refusal_names_the_observe_route_and_accepts_implement`. The observable is the exit status. | Exit 1, `FAILED (errors=1)`: the test is absent at `8857ae75` (`R24/readings/cr02.txt`); the fixture reading prints `PHASE='implement': 2 INNER_REDISPATCH: amendment needs the existing pending implementation ledger` (`R24/out/7-repro-vocabulary.txt`) |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| First-write cleanliness at `start-native` | One refused restart per compacted writer, until `CR-01` lands | A stale writer's pre-admission leftovers must still refuse; `CR-01` adds continuation only behind the retained first admission. | `b8af78c3` |
| The amend precondition (`_pending_implementation`) | One extra public `observe` when the latest durable row is the package row | Kept by v6 `CR-03`; a grant must attach to a durable pending implementation, never to a package row. | `R24/out/7-repro.txt` |

## Additive recommendations found and dropped

- **A guard on "DoD n/n" beside pending checks (Discweave item 5):** dropped in v22 for the same reason. Pending is never a pass, and `impl-verify` re-measures every DoD bullet.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `8857ae756b301c5512f2a035d25d999d52658815`
- Next: `/add-to-cycle` for the running 16.9.0 Review Cycle, beside v23 (Q-01)
