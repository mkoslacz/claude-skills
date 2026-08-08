# Implementation Verification Report — probe-runner command-group evidence

## Verification moment

- **Date:** 2026-08-09 01:18:19 +0200
- **Branch:** `main`
- **Commit:** `7bba4c2ae0b1baba0de2a2456f56b5a8159d42fb` — `docs: record immutable named-model outcome review`
- **Impl guide:** `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md`
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01`
- **Source reports:** `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent context
- **Toolkit version:** 7.2.0
- **Reasoning tier applied:** verifier: `standard` capability resolved to `gpt-5.6-sol` at inherited `high` effort; implementation: the guide requires `standard`, but the exact retrospective implementation report explicitly states that the historical runtime, model, effort, launch call, workspace mode, and agent base were not retained, so the implementing coordinates are `not stated` rather than inferred.

**Source:** `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md`; `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md`; previous verification-chain head: none.

`Implementation report under test: docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md`

The exact two-argument invocation is admissible. Git proves the guide/source commit
`bedb6f458871f7c01bdbe13cb823bbf7bf1388b6` precedes result commit
`d6541c3e6240a7b6b1e280de4efa6e2a80dcaf96`, which precedes the exact implementation-report
commit `c64fd77a6094399ed37af9a12d20ef7b18fce8f6`. The implementation report is committed,
names the same guide in metadata and Handoff, carries one duplicate-free attempted card equal to
the guide's initial target set, and names `Previous verification-chain head: none`. No earlier
verification report names this guide, so `none` is derived rather than assumed.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 4 |
| DoD points met | 4 (100%) |
| Focused witness | 20 / 20 passing on the current tree; 3 / 3 passing at exact result commit |
| Complete `tests.test_probe_runner` repeats | 3 × 64 / 64 passing |
| Full Python discovery | 722 / 722 passing |
| Branch coverage | 93% `references/finding_guard.py`; 89% `tools/*` |
| Node 22 tests | 285 passed, 3 intentional skips, 0 failed / 288 |
| Mutation score | N/A — no score-producing mutation runner is configured; an isolated pre-fix/fix witness discriminates the change |
| New target findings | 0 (`IV=[]`, `EFF=[]`) |

## Completion score: 100%

`(1 × 1.0 + 0 × 0.5) / 1 × 100`.

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01` | verified | `d6541c3e6240a7b6b1e280de4efa6e2a80dcaf96`; isolated pre-fix reproduction, 20/20 current focused runs, 3/3 exact-result focused runs, 3 × 64/64 module runs, and all global gates green. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-verify-report-20260809-0118.md`
- Attempted set: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01`
- Re-measured set: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01`
- Cumulative verified set: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01`
- Target `IV` / `EFF` emitted by this verification: `[]` / `[]`

---

## Independent behavior witness

The guide specified no revert-probe JSON, so no `## Probe results` table is invented. The behavior
was instead reproduced against exact commits in a clean local scratch clone:

- At pre-fix guide commit `bedb6f458871f7c01bdbe13cb823bbf7bf1388b6`,
  `python3 -m unittest tests.test_probe_runner.SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore`
  fails in the restricted sandbox with `ValueError: invalid literal for int() with base 10: ''`
  while parsing the empty externally generated `command-group` file.
- At result commit `d6541c3e6240a7b6b1e280de4efa6e2a80dcaf96`, the same command passes 3/3 in the
  isolated clone. On the current tree it passes 20/20, and the entire module passes 64/64 on each
  of three consecutive runs.
- The scratch clone remains clean. `tests/test_probe_runner.py` has no commit or byte diff from
  `d6541c3` through the verification commit, so later unrelated commits do not alter the measured
  fixture.

---

## Per-card verification

### IMPL-01 — Make process-group evidence independent of external `ps`

**Status:** ✅ Verified. The fixture records the live shell PID with a POSIX built-in and resolves
its actual group in Python without weakening the restore-ordering witness.

**DoD checklist:**

- [x] The test does not parse `ps` output or a `command-group` file — the mutation fixture uses
  built-in `printf` to write `command-pid` at `tests/test_probe_runner.py:163-172`, and the test
  reads only that PID at `tests/test_probe_runner.py:1476-1479`.
- [x] The PGID is resolved from the live command PID after the fixture window opens —
  `wait_for_the_window` returns only after `inside-window` exists, then `os.getpgid(command_pid)`
  runs at `tests/test_probe_runner.py:1476-1479`.
- [x] The test still proves restored bytes survive past the scheduled clobber and the whole process
  group dies — delayed write/linger setup is `tests/test_probe_runner.py:146-172`; the post-delay
  byte equality, `killpg(..., 0)` death poll, and non-zero runner status are
  `tests/test_probe_runner.py:1484-1494`.
- [x] The focused case and complete module pass repeatedly in the restricted sandbox — 20/20
  focused and 3 × 64/64 module runs on the current tree, plus 3/3 focused at the exact result commit.

**Tests:**

- Unit: ✅ the exact signal-during-close case passes 20/20 on the current tree.
- Integration: ✅ `python3 -m unittest tests.test_probe_runner` passes 64/64 on each of three
  consecutive runs.
- Regression discrimination: ✅ the exact pre-fix commit fails with the source report's empty-file
  parse symptom while the exact fix commit passes.

**Edge cases:**

- ✅ `shell=True` exec/retention ambiguity is handled by resolving the persisted live PID's PGID,
  rather than assuming PID = PGID.
- ✅ Cleanup remains bounded and kills a lingering group in `finally` at
  `tests/test_probe_runner.py:1495-1498`.
- ✅ The production runner still creates a new session, tracks the returned process PID as the group,
  kills that group before restore, and reaps it at `tools/probe_runner.py:710-770,937-977`.

**Architecture:** ✅ The implementation changes only the declared test fixture. Production behavior,
dependencies, interfaces, and lifecycle state are unchanged.

**Endpoints and contracts:** N/A — no network or API surface changed.

---

## Phase snapshot and queue accounting

| Pointer / queue | Exact value at this verification boundary |
|---|---|
| entry projection | `none` |
| ordered root sources | [`docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`] |
| work source | `docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md` |
| current guide | `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md` |
| latest implementation report | `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md` |
| previous verification-chain head | `none` |
| new verification-chain head | this report |
| outcome pending | [`docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md`] |
| effect queue | `[]` |
| current effect source | `none` |
| repair cards | `[]` |
| invocation-interface cards | `[]` — the two-argument interface is open |
| target subset | `[]` after `OP-01` leaves through this verified card |
| delivery round | `0/5` consumed — the guide explicitly declares this a single-agent repair outside Review Cycle delivery-round accounting |
| branch-local attempt cost | `1` initial implementation → fresh independent verification attempt |

The committed pre-report graph is `O(n-1)=203`. This report projects `O(n)=202`:

- `left(n)` = [`docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md#OP-01`]
- `entered(n)` = `[]`
- target subset before = [`docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md#OP-01`]
- target subset after = `[]`

| Entering ref | Subject | Prior cycles | Current-cycle cost | Delivery round |
|---|---|---:|---:|---|
| none | probe-runner command-group witness | 0 | 1 | outside Review Cycle (`0/5` consumed) |

---

## Holistic audit

### Consistency across cards — ✅

There is one card. The source intent, guide, implementation commit, report metadata, and live test
all describe the same narrow evidence repair. The fixture now observes the process group without an
external `ps`, while the runner's kill-before-restore behavior and assertions remain intact.

### Regressions — ✅

- Full Python branch-coverage discovery: 722 / 722 passing.
- Coverage floors: 93% `references/finding_guard.py` (floor 91%) and 89% `tools/*` (floor 83%).
- Lifecycle guard before this report: 509 findings, 279 cards, 203 open; 479 / 479 artifacts compared.
- Payload budget, Ruff format/check, MyPy, ShellCheck, and `git diff --check`: green.
- Named-model content gate: 10 / 10 passing; the previously deferred global blocker is green.
- Node `v22.23.2`: `npm ci` succeeds; the sandboxed audit correctly fails closed as
  `AUDIT_UNAVAILABLE`, and the permitted read-only network retry accepts 0 advisory paths with 0
  approved exceptions; 285 tests pass, 3 are intentionally skipped, native coverage receipt
  `sha256:36a4911df447cedc2af6aa574519e9caea5fef90c26478487686aef4a9e52643` is green,
  and Prettier/ESLint pass.

### Missed aspects — ✅

The source asked only to remove the sandbox-dependent process-group witness while preserving the
live-writer, restore ordering, dead-group, and non-zero-exit evidence. Every item is independently
observed; no skipped low-severity source item or new target problem remains.

### Implementation cleanliness — ✅

The result commit changes only `tests/test_probe_runner.py` (13 lines: 8 additions, 5 deletions).
No later commit changes that file. No debug code, TODO, dependency, production behavior, or unrelated
artifact is introduced by the implementation.

### Quality metrics — ✅

The changed file is test-only, so separate changed-production branch coverage is N/A and no
mutation-score runner is configured. The isolated exact-commit comparison is stronger for this
fixture: the old witness fails for the recorded sandbox cause, while the replacement repeatedly
executes the intended restore/process-group invariant. Repository coverage and all configured floors
remain green.

### Security & performance of new code — ✅

No external input, authorization path, network call, dependency, unbounded loop, or production
performance surface changed. The test's waits remain bounded and cleanup remains fail-safe.

## Findings (sorted by severity)

No target `IV-nn` findings. The card independently satisfies all four DoD points and the global gate
that deferred this verification is now green.

## Recommendation

✅ **Implementation complete** — cumulative closure covers the guide's only card, no target `IV-nn`
is open, and all global checks are green. This verification does not execute outcome review.

## Next step

In a separate fresh session, run:

```text
/outcome-review docs/audits/operator-findings-20260808-2014-probe-runner-command-group.md docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-verify-report-20260809-0118.md
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md`; `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014-impl-report-20260808-2210.md`; previous verification-chain head `none`
- Scope: `docs/impl-guides/operator-findings-20260808-2014-probe-runner-command-group-impl-guide-20260808-2014.md#IMPL-01`; no target `IV-nn` or `EFF-nn`
- State: verified
- Evidence: `d6541c3e6240a7b6b1e280de4efa6e2a80dcaf96`; exact pre-fix/fix witness; 20/20 focused, 3 × 64/64 module, 722/722 Python, 10/10 named-model, and all Node 22/global gates green
- Next: the exact fresh-session `/outcome-review` command above
