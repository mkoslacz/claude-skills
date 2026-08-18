# Implementation Report — IMPL-06 repair, the nested-gate determination record

## Summary

- **Source guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Source report:** `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`
- **Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
- **First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- **Previous verification-chain head:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- **Newest prior implementation evidence:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0249.md`
- **Attempted card subset:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06`
- **Result commit:** `0cd81afcc60de389dd9450cd17248f7b4ca9f550` — no production file changed; see `## Deviations from plan`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code, `Workflow` launch call (per-agent model **and** effort; the session's Review Cycle `run` directive supplied the multi-agent opt-in), isolated Git worktree per agent, orchestrator integrating.
- **Reasoning tier applied:** `standard` / `default` → **Sonnet 5**, effort **`xhigh`**, per-agent (not inherited). No degradation, no uplift, no escalation.
- **Agent bases:** the agent first read `02e17924ddf07acdeeb2e4a6626334635b62e648`, confirmed a clean tree and ancestry, fast-forwarded to the expected base `78657e3a1608741fee369e970cce3fd1f3943d3d` under the authorised recovery, and reported doing so.
- **Baseline tests:** Python 981; Node 310 (306 pass / 4 skipped)
- **Final tests:** Python **985**; Node **310** (306 pass / 0 fail / 4 skipped). The Python rise is the sibling round-2 workstream's guard, not this card.
- **Branch coverage (changed files):** N/A — this card changed no source file.
- **Mutation score (changed files):** N/A; non-inertness measured by two revert probes (`## Probe results`).
- **Managed-probe capacity evidence:** `not applicable` — no managed probe was allocated.
- **Managed-probe owner closeout:** `not applicable`.
- **Source-integrity evidence:** measured on the integrated tree at the result commit, not asserted: `0` worktrees beyond the primary checkout (`git worktree list | tail -n +2 | wc -l`); `0` `impl-save` tags (`git tag -l 'impl-save/*' | wc -l`); `0` `worktree-wf` branches (`git branch --list 'worktree-wf_*' | wc -l`). `git status --porcelain` empty. No shared or local Git configuration, hooks, or object maintenance modified.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` → `ok (595 findings, 345 cards, 216 open); compared 574 of 574 artifacts against the base`.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | implemented | `0cd81af`; the two previously-unmet DoD bullets are met by the record below and by two revert probes, both `match` |

Fix level: inline (1 occ.).

## The five evidence elements the card required

### 1. Per-hop stdio table

| Hop | Process | Spawn call | `stdio` | `maxBuffer` | `timeout` |
|---|---|---|---|---|---|
| 0 | `npm run test` | npm's run-script spawn | inherited from the parent shell | n/a | none — bounded only by the external `timeout 900` wrapper |
| 1 | `node --test` (outer runner) | Node's internal test-runner child management | piped back for TAP | n/a | none from this repo; this is the level at which the four browser tests' own `{ timeout }` genuinely fires |
| 2 | `test/quality/executable-quality.test.js` → `runCoveragePackageCommand()` | `spawnSync(command, commandArgs, {…})` | **unset → default `pipe`** (`encoding: 'utf8'`) | **unset → Node default 1,048,576 B** | **set: `COVERAGE_PACKAGE_BUDGET_MS` = 300000 ms**, plus `detached: true` and a group kill on expiry |
| 3 | `npm run test:coverage` | npm's run-script spawn | inherits hop 2's pipes | n/a | none of its own; bounded transitively |
| 4 | `quality/run-node-coverage.js` `run()` | `spawn(runtime, ['--experimental-test-coverage','--test',…], { cwd: root })` | **unset → default `pipe`** (no `encoding`, raw buffers) | **unset → Node default 1,048,576 B** | **NOT SET — unbounded on its own**; bounded only because it is a descendant of hop 2's process group |
| 5 | inner `node --experimental-test-coverage --test` | Node's internal child management | piped to hop 4, concatenated into the evidence transcript | n/a | none from this repo |
| 6 | inner `test/comments/panel-controls.test.js` | Node's internal child management | piped to hop 5 | n/a | its four tests each declare `{ timeout: BROWSER_TEST_TIMEOUT_MS }` = 300000 ms, enforced by hop 5's loop timer |

Both nested synchronous hops (2 and 4) block their own JS event loop for the whole nested run, which
is why a `node:test` `{ timeout }` declared on hop 2's own test cannot fire against it. The bound
that works is hop 2's `spawnSync` `timeout`, evaluated outside the blocked loop, plus the group kill.

### 2. Captured process tree, including the row the original capture lacked

```text
  PID  PPID %CPU STAT COMMAND
41547 41545  0.0 S    timeout 900 npm run test
41548 41547  0.0 S    npm run test
41570 41548  0.0 S    node --test
41607 41570 18.6 S    node test/comments/panel-controls.test.js
41668 41570  0.0 S    node test/quality/executable-quality.test.js
41745 41668  0.0 Ss   npm run test:coverage --evidence-file .../explicit.log
41815 41745  0.0 S    node quality/run-node-coverage.js --evidence-file .../explicit.log
41891 41815  0.0 S    node --experimental-test-coverage --test
41953 41891 15.4 S    node test/comments/panel-controls.test.js
42417 41891  0.6 S    node test/refresh/refresh-manifest-execution.test.js
42733 42417 54.9 R    (node)
```

Row `41953` — PPID `41891`, the inner coverage-instrumented runner — is the `panel-controls` row the
operator's original five-process capture did not list. Rows `41668` and `41815`, the two synchronous
hops, sat at 0.0 % CPU in state `S` at both capture points, matching the original `kevent`-blocked
signature. Row `41745` is `Ss`, a session leader, because hop 2 passes `detached: true`.

### 3. Ranked determination

1. **Primary, not refuted:** the two nested synchronous spawn hops plus the four browser-backed tests
   are *the only unbounded waits in the measured spine, with the CPU-idle and stack signatures
   matching the capture*. This is explicitly **not** offered as the proven cause of the original
   57-minute instance.
2. stdio / `maxBuffer` deadlock — **refuted** (below).
3. `COVERAGE_INSTRUMENTED` recursion — **refuted** (below).
4. Shared lock / port / temp-path contention — **refuted**; re-read at this HEAD rather than
   re-measured, because no code moved it: the evidence file is a fresh `mkdtemp` plus exclusive
   open, and the panel-controls server binds an ephemeral port.

### 4. Each refuted hypothesis with the measurement that refuted it

- **stdio / `maxBuffer` deadlock.** A real transcript from `node quality/run-node-coverage.js
  --evidence-file <path>` measured **85,467 B** for 310 tests, against the **1,048,576 B** default
  that neither spawn overrides. A deliberate overflow probe does **not** hang: writing 2 MiB with no
  `maxBuffer` override returned `{"status":null,"signal":"SIGTERM","error":"ENOBUFS","elapsed_ms":152}`.
- **`COVERAGE_INSTRUMENTED` recursion.** A throwaway probe printing the child's environment measured
  `{"NODE_V8_COVERAGE":null,"execArgv":[]}` under a plain `node --test` and
  `{"NODE_V8_COVERAGE":"/var/…/node-coverage-hImTn7","execArgv":[]}` under
  `--experimental-test-coverage --test`. So nesting stops at exactly one level — **and the guard's
  `process.execArgv.includes('--experimental-test-coverage')` disjunct is dead for every runner
  child**, leaving the whole guard resting on the environment half.

### 5. Reproduction attempts

| # | rc | elapsed | pass / fail | note |
|---|----|---------|-------------|------|
| 1 | 0 | 101 s | 306 / 0 | clean |
| 2 | **1** | 102 s | 305 / 1 | **discarded, self-inflicted:** this run overlapped this card's own revert-probe mutation, so the nested suite read `README.md` and `panel-controls.test.js` mid-mutation. Recorded rather than deleted; superseded by run 3, taken after every probe file was restored and `git status --porcelain` verified empty |
| 3 | 0 | 94 s | 306 / 0 | clean |
| 4 | 0 | 184 s | 306 / 0 | clean |
| 5 | 0 | 200 s | 306 / 0 | clean |

No stall reproduced, consistent with the earlier five-run record (400 / 160 / 141 / 120 / 111 s). The
hang remains intermittent and is not reproducible on demand; a DoD requiring reproduction would be
unmeetable, which is why the card required a recorded determination instead.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-F1` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | `design-prototype/tools/README.md` | the whole `### Nested full-suite run…` subsection (4,462 B, heading to end of file) → deleted, file truncated to its first 8,677 bytes | `node --test test/quality/nested-gate-contract.test.js` | match | `README nested-run diagnosis names every required element`, `README states the determination is not the proven cause` |
| `PROBE-F2` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | `design-prototype/tools/test/comments/panel-controls.test.js` | the 40-byte line `  { timeout: BROWSER_TEST_TIMEOUT_MS },\n` at offset 15166, first of four → deleted | `node --test test/quality/nested-gate-contract.test.js` | match | `"held stale initialization…": "browser-backed" and "declares a test-level timeout" must coincide exactly` |

Baseline for both: `# tests 4 / # pass 4 / # fail 0`. `PROBE-F1` measured `4/0 → 2/2`; `PROBE-F2`
measured `4/0 → 3/1`. Both restores were verified byte-identical with `cmp`, `git status --porcelain`
was empty immediately after each, and a post-restore sanity run returned to `4/0`. The command is
scoped to the single module carrying the guard, so an unrelated cascade cannot inflate the difference.

## Architectural changes

None. This repair produced evidence, not code.

## Warnings

- **`quality/run-node-coverage.js`'s own spawn (hop 4) is unbounded on its own.** It survives only
  because hop 2's process-group kill reaches it transitively. `IMPL-05` declared that file out of
  scope and this table is the measurement confirming the class is still open there. Not claimed as
  fixed; no card plans it.
- **The `COVERAGE_INSTRUMENTED` guard's `execArgv` disjunct is dead** for every runner child, so the
  whole recursion guard rests on `NODE_V8_COVERAGE`. Measured above; not carded.

## Deviations from plan

- **No file changed and no commit was made for this card.** The verification marked `IMPL-06`
  `partial` on two bullets that are both about the *record*, and its other four bullets `[x]`. The
  agent re-derived every artifact claim independently and found the README subsection and the
  contract test already correct, so it declined to create an empty commit or to churn correct prose.
  The deliverable is this report's evidence sections plus the two probes.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0938.md`.

## Handoff
- Source: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- Scope: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06`
- State: `implemented`
- Evidence: `0cd81afcc60de389dd9450cd17248f7b4ca9f550`; Python `Ran 985 tests`, `OK`; four coverage floors rc 0; guard ok (595 findings, 345 cards, 216 open); Node `timeout 900 npm run test` rc 0 in 99 s with 310 tests / 306 pass / 0 fail / 4 skipped; `test:coverage`, `format:check`, `lint` rc 0; two revert probes, both `match`
- Next: `/impl-verify docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0938.md`
