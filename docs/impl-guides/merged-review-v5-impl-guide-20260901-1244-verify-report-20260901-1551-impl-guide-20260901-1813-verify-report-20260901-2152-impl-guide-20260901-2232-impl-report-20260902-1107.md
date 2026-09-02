*plumbrule v12.0.1*

# Implementation Report — the Node gate block cannot complete

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md`
- **Source report:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md`
- **Goal doc:** none — see `## Deviations from plan`, item 2; the derived path cannot be created without reddening a gate
- **First guide:** none
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260902-1023.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1`
- **Worker terminal receipts:** none — the worker ran in the shared working directory and made no commit, so no `worker-terminal-receipt-v1` was collected; integration was orchestrator-only and the ownership result below is the substitute evidence
- **Ownership result:** the worker declared and changed exactly its four owned paths — `design-prototype/tools/quality/browser-executable.js`, `design-prototype/tools/test/comments/panel-controls.test.js`, `design-prototype/tools/test/quality/executable-quality.test.js`, `design-prototype/tools/test/quality/nested-gate-contract.test.js`. The global changed-path set measured by `git status --porcelain` after the worker returned equals that union exactly, with zero untracked paths.
- **Result commit:** `uncommitted at report authoring; committed with this report`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code with the Workflow tool as the sub-agent launch call, chosen because it is the only call in this session that records a per-agent `effort` coordinate, which `references/runtime-execution.md` → `## Protected independent admission` requires in the routing receipt. Workspace mode: **shared working directory** — one agent, no isolation claimed, orchestrator made every commit.
- **Reasoning tier applied:** Workstream A, card tier `high`, start profile `default`. Resolved model: `claude-opus-5`; resolved effort: `high`, set per-agent on the launch call rather than inherited from the orchestrating session. No degradation, no mixed-bundle uplift, no off-table card.
- **Agent bases:** the single agent reported `3e19baf46d65e7dda6d00b2718cd7ded424d941f`, equal to the expected base; no mismatch and no recovery.
- **Routing receipt:** task class `implementation`, route `card tier high`, authority `advisory`, capability `general implementation`, tier/profile/rung `high`/`default`/`high`. Actual call: Workflow `agent()`, model `claude-opus-5`, effort `high`. Expected base `3e19baf46d65e7dda6d00b2718cd7ded424d941f`; started HEAD identical. Workspace: shared working directory. Execution owner `worker:cycle1-impl1-browser-preflight`; verdict owner `orchestrator` for integration only — the closing verdict belongs to the independent `/impl-verify`, not to this report. Fallback: none invoked. Escalation: none. Admission: `begin_implementation_attempt(guide, {IMPL-1})` returned ACCEPTED at `delivery_round 1/5`, printed before the agent launched; the machine was built with an exact `TerminalPackageContext` whose `goal_doc` is the contract-derived path for this guide, whose `goal_sha256` is the SHA-256 of the empty string (`e3b0c442…b855`) standing explicitly for an absent Goal doc, and whose BC inventory is `BC-1..BC-4`. Nothing on the admission path reads those fields; they are recorded here rather than left implicit.
- **Cost vector:** tokens — 150,550 subagent tokens for the implementation worker (runtime-reported); money — `unavailable` from this runtime; prompt/context bytes: `7431 bytes`, the rendered launch prompt handed to the single worker, measured from its own transcript (`python3 -c` over the agent JSONL's first user message); no sub-agent context packet was created, so no packet bytes are owed. Wall clock — worker 1,108,777 ms end to end; orchestrator gate block afterwards: Python whole-tree 236.5 s, five coverage floors and four lint/type/shell gates together under 120 s. Coordination — 1 launch, 0 retries, 0 handoffs, 1 wait; 43 worker tool uses.
- **Baseline tests:** Node lane 371 (`# tests 371 / # pass 366 / # fail 0 / # skipped 5`), re-measured by the worker at `3e19baf` before its first edit. Python lane `Ran 1920 tests in 236.5s across 47 modules (2 failed)`.
- **Final tests:** Node lane 379 (`# tests 379 / # pass 374 / # fail 0 / # skipped 5`) (+8 new). Python lane unchanged at 1920, same two failing modules.
- **Branch coverage (changed files):** `browser-executable.js` lines 100.00, branches 97.50, functions 100.00 against baseline floors 100 / 90.91 / 100. Branches rose from the pre-change reading; no floor moved and `quality/executable-quality-baseline.json` is byte-unchanged.
- **Mutation score (changed files):** N/A — this package declares no mutation-score tool. Falsifiability is carried by the `## Card walk` table below.
- **Managed-probe capacity evidence:** `not applicable` — no managed probe worktree or owner was allocated; see `## Deviations from plan`, item 3.
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** measured with commands after the worker returned. Worktree count beyond the primary checkout: 5, from `git worktree list --porcelain | grep -c '^worktree '` reporting 6 and subtracting the primary — unchanged from the 5 the preceding round recorded, so this round created none. `impl-save/*` tag count: 0, from `git tag -l 'impl-save/*' | wc -l`. `worktree-wf_*` branch count: 0, from `git branch --list 'worktree-wf_*' | wc -l`. Tracked-file residue: `git status --porcelain` listed exactly the four owned files as ` M ` with zero untracked paths. `git diff --quiet -- design-prototype/tools/quality/run-node-tests.js design-prototype/tools/quality/run-node-coverage.js design-prototype/tools/quality/executable-quality-baseline.json` → rc 0. No local or shared Git configuration, ref, or administration state was modified.
- **Final post-join global audit:** `not applicable` — no managed probe worktree existed to audit.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — single card

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | implemented | `probeBrowserExecutable` added to `design-prototype/tools/quality/browser-executable.js` with `BROWSER_PROBE_TIMEOUT_MS = 90_000`; all four browser-backed guards in `test/comments/panel-controls.test.js` now decide from the probe verdict. Strongest tests: `node --test test/quality/executable-quality.test.js` → `# tests 41 / # pass 41 / # fail 0`, and `node --test test/quality/nested-gate-contract.test.js` → `# tests 5 / # pass 5 / # fail 0`. Whole Node lane `npm run test` rc 0, `npm run test:coverage` rc 0. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — no candidate path skips unchanged and launches nothing` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | `test/quality/executable-quality.test.js :: the browser preflight attempts no launch at all when the host has no candidate path` | `if (!executablePath) return Promise.resolve({ executablePath: null, skipDetail: '' });` → `if (executablePath === ' never') return Promise.resolve({ executablePath: null, skipDetail: '' });` | `match` — `# pass 0 # fail 1`; restored, `diff -q` identical |
| `edge 2 — a working host runs all four, none skipped` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | the card's own `Read how` integration run | `const BROWSER_PROBE_TIMEOUT_MS = 90_000;` → `const BROWSER_PROBE_TIMEOUT_MS = 1;` | `match` — `# tests 6 / # pass 2 / # skipped 4`, skip text naming the 1 ms probe; at 90,000 ms the same command is `# skipped 0`; restored, `diff -q` identical |
| `edge 3 — a close that never returns is unlaunchable, not success` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | `test/quality/executable-quality.test.js :: a browser that never returns from close is classified unlaunchable and killed by pid` | deleted `await browser.close();` from the probe cycle | `match` — `# pass 0 # fail 1`; restored, `diff -q` identical |
| `edge 4 — one module run costs one launch attempt` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | `test/quality/executable-quality.test.js :: the browser preflight returns the candidate path once a launch and its close both complete` | `const memoized = memo.get(executablePath);` → `const memoized = undefined;` | `match` — `# pass 0 # fail 1`; restored, `diff -q` identical |
| `edge 5a — no Chrome survives a skipping run` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | `test/quality/executable-quality.test.js :: a browser that never returns from close is classified unlaunchable and killed by pid` | `const child = browser && browser.process();` → `const child = null;` | `match` — `# pass 0 # fail 1`; restored, `diff -q` identical |
| `edge 5b — the runner exits unaided` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | none — host process-table property | `unnameable` — no source mutation can falsify it | `unnameable` — measured instead: with `PUPPETEER_EXECUTABLE_PATH=/bin/echo` the file exited unaided, rc 0, `# tests 6 / # skipped 4`, `# duration_ms 463.95`; `pgrep -fl 'Google Chrome.*remote-debugging'` after the final run returned nothing. Repeated in `## Deviations from plan`, item 4 |
| `edge 6 — browser-backed and test-level timeout still coincide` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | `test/quality/nested-gate-contract.test.js :: every browser-backed panel-controls test declares a test-level timeout, and no other test does` | gave the non-browser test `source mutations cannot restore a body toolbar, …` an options object `{ timeout: 1000 }` | `match` — `# pass 0 # fail 1` naming that test; restored, `diff -q` identical |
| `edge 7 — all four skipped still meets every coverage floor` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | `npm run test:coverage` under `PUPPETEER_EXECUTABLE_PATH=/bin/echo` | forced all four browser-backed tests to skip | `green-control` — rc 0, receipt `"status":"passed","tests":379`, `browser-executable.js 100.00 / 97.50 / 100.00`, identical to the working-browser run; no floor or budget lowered |
| `edge 8 — this host's Chrome being unlaunchable is a machine property` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1` | none — the card itself declares it not testable | `unnameable` — and its premise is additionally false today | `unnameable` — this host's Chrome 152.0.7977.65 IS driveable. Repeated in `## Deviations from plan`, item 1 |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows: no managed mutation probe was run, so this report claims no probe evidence. The
falsifiability evidence for this round is the `## Card walk` table above, whose mechanism and its
divergence from the managed-probe contract are stated in `## Deviations from plan`, item 3.

## Architectural changes

`design-prototype/tools/quality/browser-executable.js` becomes the single place that answers "can
this browser actually be driven", beside the existing `pinnedBrowserEnvironment`, which already
owned "which browser do the tests get". Both are consumed through the same `overrides` injection
seam, and both are required by `quality/run-node-tests.js` and `quality/run-node-coverage.js` on
every gate entry — which is why the new default launcher `require`s `puppeteer-core` lazily inside
the call rather than at module top level.

## Warnings

`npm run test` moved from 37.5 s to 57.4 s on this host. The probe performs one real Chrome
launch-and-close per module run, and `panel-controls.test.js` is executed twice inside that command
— once by the outer `node --test` and once by the nested coverage child — so the change costs about
two probe cycles per gate run. That is well inside the 1,200,000 ms `NODE_TEST_BUDGET_MS` and is the
cost the card explicitly buys. It is recorded here because a second, unrelated slowdown landing on
top of it would be harder to attribute later.

## CLAUDE.md Changes Made

None. The Node gate block published in `## Quality gates` is unchanged — the same two commands, both
still rc 0 — and no new shared mechanism crosses a skill boundary. The measured facts this round
established about `IV-01` belong to the lifecycle artifacts, not to project memory, and
`session-wrap-up` owns any later CLAUDE.md revision.

## Deviations from plan

1. **The card's premise did not reproduce, and its attributed cause is falsified.** The card states
   that this host's Chrome is installed but unlaunchable, that the four browser-backed tests never
   reach their `t.skip` guards, and that each burns its full 300,000 ms bound so that four of them
   consume exactly `NODE_TEST_BUDGET_MS`. Re-measured at `3e19baf` on a clean tree with `CHROME_PATH`
   and `PUPPETEER_EXECUTABLE_PATH` both unset — the default selection the card calls broken — the
   orchestrator and the worker independently recorded: `IV-01`'s own `Read how` returning `rc=0 ok=6`
   against `rc=137 ok=1` at emission; `npm run test` rc 0 with 371 tests and 0 failures in 37–87 s
   against a recorded `NODE_TEST_BUDGET_EXCEEDED` after 1,200,000 ms; `npm run test:coverage` rc 0 in
   12–22 s against a recorded `COVERAGE_CHILD_TIMEOUT`; and the whole `panel-controls.test.js` file
   green in 32.1 s, 6 of 6, zero skipped. Two candidate explanations were examined and neither is
   asserted as the cause of the failing session: host contention — an orchestrator probe returned
   `rc=137 ok=3` at load average 93, where one browser test took 63,148 ms against roughly 8 s
   unloaded — and a mid-update browser, since `quality/browser-executable.js` records its pathology
   on 2026-08-31 while `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` has mtime
   2026-09-01 00:01 and now reports 152.0.7977.65.

   The card was implemented anyway, and the reason is a rule rather than a preference:
   `references/review-lifecycle.md` → `## Finding decisions` states that a rejection "closes only
   work no active guide plans" and that `landed` "closes a finding no card planned", and
   `references/finding_guard.py` enforces both at `:2147` and `:2227`. `IMPL-1` is a live card
   planning `IV-01`, so no decision row of any of the three words could close it, and `landed`
   additionally requires a `Delivery commit` that does not exist because no work had been done. The
   only available closure was an independently `verified` card. The change is also sound on its own
   terms — deciding by an attempted launch rather than by `fs.existsSync` is correct whichever host
   is broken — and no bound, budget or coverage floor was lowered to accommodate it.

   What does not survive the correction is the guide's urgency claim, that "until it lands, every
   delivery round pays the twenty-minute fail-closed kill". Measured today the whole Node block
   costs about 108 s, so no other delivery was ever waiting on this one.

2. **No Goal doc exists for this package, and creating one is currently impossible.** The cycle plan
   records the decision; this is the measurement behind it.
   `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_filled_condition_template_stays_under_the_bound`
   substitutes the longest tracked goal-doc path into the published `/goal` condition template and
   asserts the result stays under 4,000 characters. This guide's contract-derived goal-doc path is
   174 bytes against a current worst case of 134, and staging it produced a filled condition of
   4,036 characters and `GATE_RC=1` from `tools/lifecycle_gate_dispatch.py`. The file was removed,
   the gate returned to 18 tests OK, and the cycle ran with the direct phase driver. This is a live
   consequence of `docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md#OP-01`,
   which is open and planned as
   `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-7`. It is recorded here
   as evidence for that finding and is **not** claimed as work this round performed.

   The same defect bounds this chain's remaining headroom, measured: the guide basename is 150 B,
   this report is 176 B, its verification report will be 204 B, and the next artifact after that
   computes to 230 B against the 229 B ceiling
   `tests/test_lightweight_contract.py` enforces. One repair round therefore exhausts this
   lineage's writable names.

3. **The card walk's mutations were applied in place, not through a managed probe worktree.**
   `references/review-lifecycle.md` → `## Expected effects` requires mutation probes to follow
   `## Managed mutation-probe worktrees`, with the shared working directory never used as the
   mutable checkout. Each falsifying change in `## Card walk` was instead applied directly to the
   working tree, measured, and restored, with restoration proven by `diff -q` against a pre-mutation
   snapshot reporting the files identical, and with the final `git status --porcelain` showing
   exactly the four intended modifications. `## Probe results` therefore carries zero rows and this
   report claims no probe evidence. The verdict vocabulary in the walk is used as written there;
   a verifier treating those rows as runner-produced would be misreading them, which is why the
   mechanism is stated rather than implied.

4. **`edge 5b` and `edge 8` are recorded `unnameable`, as `## Card walk` requires.** Neither can be
   falsified by a source change: whether `node --test` exits unaided is a property of the host
   process table, and whether this host's default Chrome is undriveable is a property of the
   machine — one that is, additionally, false today. Both were measured rather than asserted, and
   the readings are in the walk's `Applied result` cells.

5. **`killProbedBrowser` is intentionally not exported.** The card requires the preflight to be
   exported and injectable; the kill helper is reached through `probeBrowserExecutable`'s injected
   `processKill` on all three of its branches, so exporting it would only widen the module surface.

6. **The worker did not re-measure the Python lane.** Its launch brief reserved
   `python3 tools/concurrent_test_run.py` for the orchestrator, because running it concurrently with
   the worker's Node timings saturates the machine — a failure this session measured directly. The
   orchestrator ran it after the worker returned; the reading is in `## Summary`.

## Failed / skipped cards

None. The single attempted card was implemented.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232-impl-report-20260902-1107.md`
  using this exact implementation-report path; never discover or substitute it.
- The verifier must re-read `## Deviations from plan`, item 1 before recording an outcome: the
  finding this card closes was already unreproducible before the work started, so a green reading of
  `IV-01`'s observable is not by itself evidence that this change did anything. What this change is
  answerable for is the preflight's own behaviour, which the injected-launcher tests and the
  forced-unlaunchable host run measure.

## Handoff
- Source: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md`
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md#IMPL-1`
- State: `implemented`
- Evidence: committed with this report; `cd design-prototype/tools && npm run test` rc 0 (`# tests 379 / # pass 374 / # fail 0 / # skipped 5`), `npm run test:coverage` rc 0, `npm run lint` rc 0, `npm run format:check` rc 0; `python3 tools/concurrent_test_run.py` → `Ran 1920 tests in 236.5s across 47 modules (2 failed)`, the same two pre-existing modules as the baseline; five coverage floors, `ruff format --check`, `ruff check`, `mypy`, `shellcheck` and `tools/skill_payload_budget.py` each rc 0; `python3 references/finding_guard.py check --root . --base HEAD` rc 0
- Next: `/impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232-impl-report-20260902-1107.md`
