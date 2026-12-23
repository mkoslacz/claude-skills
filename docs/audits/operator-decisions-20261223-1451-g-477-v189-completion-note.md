# Operator decisions — note to G-477: v189 CR-01 was incomplete at f04d8564, and what completes it

**Generated:** 2026-12-23 14:51:38
**Source:** the coordinating session (tmux `plumbrule-review`), 2026-12-23, in answer to this session's report: commit the completing fix, record it here, run one whole gate block, then publish. The operator was not asked.
**Target:** branch `claude/severity-scale-20261223`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-477, completion note | Does the `landed` row of `docs/audits/pragmatic-review-report-v189.md#CR-01` hold at its delivery commit? | not completely. The row in `docs/audits/operator-decisions-20261223-1413-v187-v188-v189-landed.md` names `f04d8564b843f2bfa89be4b35002842037862d00`. That commit moved the host hold into the module pool, but left a gap in this repository's own suite. `f452e1eb2de7fa3db6f2c473dd795b2a81993150` completes it | the completing commit; the row and its reading stay as they are. If the release block on the commit that holds this note is red, v187 and v188 are released without v189, and v189 gets its own delivery with an independent review | this delivery session, on the coordinating session's answer; not the operator's own answer | approved |

## The gap

- **What was wrong.** `tests/__init__.py` gives the suite a private lock unless a live holder started it, and it accepted a holder of any slot. Since `f04d8564` the pool can hold two of six slots. A test that starts its own whole gate then asked the real host for the other four and was refused while another session had them.
- **Effect.** A targeted gate of 4 to 17 modules in this repository could fail falsely on a busy host. Consumer repositories do not run this file.
- **Why the checks missed it.** The whole gates hold every slot. The 23-module check ran while the rest of the host was free. The author had noted the trap while designing v189 and did not close it.
- **How it was found.** The check of the release documents' readers ran under a medium hold on a busy host: 3 of 44 modules failed.

## What completes it

- `f452e1eb2de7fa3db6f2c473dd795b2a81993150`: only a holder of every slot shares its lock with the suite.
- `tests.test_host_gate_lock.ScopeTests.test_only_a_holder_of_every_slot_shares_its_lock_with_the_suite` fails without the change and passes with it.
- On a private lock of six slots, with a medium hold and the other slots taken, 23 tests of `tests.test_concurrent_test_run` gave 10 failures and 1 error before the change and `OK` after it.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v189.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `f452e1eb2de7fa3db6f2c473dd795b2a81993150`
- Next: `none`
