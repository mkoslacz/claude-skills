*plumbrule v12.0.1*

# Implementation guide — the Node gate block cannot complete

**Toolkit version:** 12.0.1
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md`
**Generated:** 2026-09-01 22:32:02 CEST
**Severity filter:** low
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `f587b9c`

## Why this guide exists

`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md` verified `IMPL-78` and `IMPL-79` and emitted one target `IV-nn` in its holistic regression audit: the published Node gate block cannot complete on a clean tree. `impl-verify/SKILL.md` routes an emitted target IV through `/impl-guide {exact-verify-report} low`, so this guide plans that one finding and nothing else. `IMPL-79`, which that verification left `partial`, stays with its own guide and its three-argument repair form.

The verification attributed the cause rather than reporting a symptom: `chromeExecutable()` selects a browser by **path existence**, so an installed-but-unlaunchable Chrome never reaches the four `t.skip` guards and each browser-backed test burns its full 300,000 ms bound — four of which is exactly the outer budget. No file under `design-prototype/` changed since the previous verification measured this same command at roughly 131 s, so nothing in recent history explains it; the gap is that no fast, named failure sits in front of a fail-closed twenty-minute kill.

The cost is charged every round, not once: `references/protected-delivery-evidence.md`'s live-input rule reruns the whole Node block each delivery, and `CLAUDE.md`'s decision D6 retired the carry-forward that could have skipped it.

---

### IMPL-1: Make the panel-controls browser preflight prove a launch instead of a path

**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md#IV-01`
**Severity/Priority:** critical
**Workstream:** A — Node gate browser preflight
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** Node lane — `cd design-prototype/tools && npm run test` does **not** complete: exit 1, `NODE_TEST_BUDGET_EXCEEDED` after 1,200,000 ms, and `npm run test:coverage` exit 1, `COVERAGE_CHILD_TIMEOUT` after 300,000 ms, both stopping after `ok 96` with 0 `not ok`; the last recorded completing run of this command is exit 0 in 119 s with 371 tests, and the run before this one measured ~131 s at `1be48718b9aa2991d71a3c67f9285bbcce2b164e`. Python lane — `python3 tools/concurrent_test_run.py` → `Ran 1920 tests in 244.8s across 47 modules (2 failed)` (`tests.test_skill_behaviour` ×10, owned by `docs/audits/operator-findings-20260831-1449-tests-review-and-delegated-execution.md#OP-01`; `tests.test_dependency_contract` ×1, host toolchain drift owned by `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-06`). Both readings are **carried from** the source verification report at `b2551e6f2b1931806a6fe9eaf13df2db79829ce1`; planning ran read-only and re-measured neither. Only that report's own commit separates `b2551e6` from the planning HEAD `f587b9c4c19a53b88500620b66ba285a01b3722f`, and `git diff --name-only b2551e6..HEAD -- design-prototype/` is empty. Re-measure both lanes before the first edit and treat that reading, not this row, as the baseline.

#### Context

`design-prototype/tools/test/comments/panel-controls.test.js` decides whether its browser-backed tests can run by asking whether a Chrome **file** exists. `chromeExecutable()` at `:41` walks `PUPPETEER_EXECUTABLE_PATH`, the two macOS app paths and four Linux paths and returns `candidates.find(candidate => fs.existsSync(candidate)) || null`. The four tests at `:406`, `:433`, `:730` and `:773` each open with `const executablePath = chromeExecutable(); if (!executablePath) return t.skip('Chrome/Chromium is required …')` and then `await puppeteer.launch({ executablePath, headless: true, args: ['--no-sandbox'], timeout: BROWSER_LAUNCH_TIMEOUT_MS })`.

A Chrome that is installed but cannot be driven therefore never reaches a skip guard. The path exists, so `chromeExecutable()` returns it, and each of the four tests hangs inside `puppeteer.launch` (or, as the recorded measurement in `quality/browser-executable.js` describes, inside `browser.close()` afterwards) until its own `{ timeout: BROWSER_TEST_TIMEOUT_MS }` of 300,000 ms fires. Four of those is 1,200,000 ms, which is exactly `NODE_TEST_BUDGET_MS` in `quality/run-node-tests.js:46` — so the published `npm run test` dies at its budget, and the nested `npm run test:coverage` dies earlier at `COVERAGE_CHILD_TIMEOUT_MS = 300000` in `quality/run-node-coverage.js:30`. Both bounds are doing their job; there is simply no faster, named failure in front of them.

The repository already contains the neighbouring half of this fix and its measurements. `quality/browser-executable.js`'s `pinnedBrowserEnvironment()` bridges `CHROME_PATH` into `PUPPETEER_EXECUTABLE_PATH` for both gate entry points, and its comment records — **as a reading taken on this host at that commit, not re-measured during planning** — that the operator's `/Applications/Google Chrome.app` launched in 8,608 ms and then did not return from `browser.close()` inside a 120,000 ms probe, while the pinned Chrome for Testing did launch, set content and close in 4,349 ms and made the whole file green in 34 s, 6/6. That bridge only helps an operator who sets `CHROME_PATH`; the default selection still walks into the twenty-minute kill. This card closes the default path.

Two floors constrain the change. `test/quality/nested-gate-contract.test.js:121` asserts `value >= 300000`, where `value` is parsed at `:118` out of `panel-controls.test.js`'s own source by `/const\s+BROWSER_TEST_TIMEOUT_MS\s*=\s*([\d_]+)\s*;/`, failing with `BROWSER_TEST_TIMEOUT_MS is {value}, which is tighter than the 300000 ms floor`; `:119` additionally requires that constant to keep existing as a named module-level declaration that regex can find. The same file's test at `:95` asserts that "browser-backed" (`block.includes('puppeteer.launch(')`) and "declares a test-level timeout" coincide **exactly** across every top-level `test(` block — so moving the launch call out of the four test bodies breaks it just as surely as removing a timeout would.

#### Reading at guide time

`Read how` — Run from a clean tracked tree with Node 22 selected and nothing else running: `cd /Users/botmateusz/workspaces/claude/claude-skills/design-prototype/tools && PATH=/usr/local/Cellar/node@22/22.22.3/bin:$PATH bash -c 'node --test test/comments/panel-controls.test.js > /tmp/panel-controls-effect.log 2>&1 & p=$!; ( sleep 120; kill -9 $p 2>/dev/null ) & k=$!; wait $p; rc=$?; kill $k 2>/dev/null; echo "rc=$rc ok=$(grep -cE "^ok " /tmp/panel-controls-effect.log)"'` — the file declares 6 top-level tests, so a completed run reports all 6 and a non-137 exit status

`Value at emission` — `rc=137 ok=1` — killed by the bound after 1 of 6 tests, reproduced at 90 s, 45 s and 40 s bounds

#### What to do

1. Add the preflight to the existing `design-prototype/tools/quality/browser-executable.js`, beside `pinnedBrowserEnvironment` — **not** as a new file. `quality/check-node-coverage.js:77` walks every `.js` under `design-prototype/` except `test/`, `node_modules/` and `eslint.config.js`, and throws `INVENTORY_UNFLOORED` for any file absent from `quality/executable-quality-baseline.json`, so a new module means a new baseline entry and a unique base name. The existing module is already floored and already the shared home for "which Chrome do the browser tests get".
2. Give it the package's established injection shape — the one `pinnedBrowserEnvironment(overrides)` and `run(argv, overrides)` use: an `overrides` bag supplying the launcher, the clock/bound and the resolved candidate path, defaulting to the real `puppeteer-core` launch. Keep the module's startup cost honest: `quality/run-node-tests.js` and `quality/run-node-coverage.js` both `require` this file on every gate entry, and neither should start paying a `puppeteer-core` load for a function it does not call.
3. Make the probe attempt one real `launch` **and** the matching `close`, both inside a single named bound, and return either the usable `executablePath` or a skip reason naming what failed and how long it took. The recorded pathology on this host is a browser that launches in 8.6 s and then never returns from `close()`; a probe that stops at `launch` would pass it and the four tests would hang exactly as they do now.
4. Size that bound as a named module-level constant no lower than the existing `BROWSER_LAUNCH_TIMEOUT_MS = 60_000` in `panel-controls.test.js:30` — whose comment states that a loaded desktop can need longer than Puppeteer's default 30 s to publish the WebSocket endpoint — and record in its comment the measurements it was sized from. Never derive it from `BROWSER_TEST_TIMEOUT_MS`. A bound tight enough to look impressive turns a slow-but-working CI browser into four silent skips.
5. On expiry, hard-kill the process the probe obtained (`browser.process()`), not just the handle. An abandoned Chrome is a live child of `node --test`; `quality/run-node-tests.js`'s header exists because three such strays were found reparented to PID 1, idle for up to 10 h 40 m.
6. Memoize the probe so one module run costs one attempt however many browser-backed tests consult it, and expose the memo through the same override seam so a test can count launches.
7. In `panel-controls.test.js`, replace each of the four `if (!executablePath) return t.skip(…)` guards with the preflight's verdict, folding the returned cause into that test's **own** existing reason string (`…lifecycle proof.`, `…geometry proof.`, `…short-mobile geometry proof.`, `…integration proof.`). Leave every `await puppeteer.launch({ … })` call and every `{ timeout: BROWSER_TEST_TIMEOUT_MS }` option exactly where it is — `nested-gate-contract.test.js:95` reads those two facts out of the source and requires them to coincide.
8. Change no budget: `BROWSER_TEST_TIMEOUT_MS` stays `300_000`, `NODE_TEST_BUDGET_MS` stays `1_200_000`, `COVERAGE_CHILD_TIMEOUT_MS` stays `300000`.

Follow the pattern in: `pinnedBrowserEnvironment` in `quality/browser-executable.js` (injectable `env`/`exists`/`stderr`, silent on success, one named stderr line on the operator-configuration path) and its seam test at `test/quality/executable-quality.test.js:996`.

#### Scope

- Files: `design-prototype/tools/quality/browser-executable.js`, `design-prototype/tools/test/comments/panel-controls.test.js`, `design-prototype/tools/test/quality/executable-quality.test.js`, `design-prototype/tools/test/quality/nested-gate-contract.test.js`
- New files: none — see `INVENTORY_UNFLOORED` above
- Dependencies: none; `puppeteer-core@^25.4.0` is already a package dependency

#### Definition of Done

- [ ] All four browser-backed tests in `test/comments/panel-controls.test.js` decide their skip from an attempted launch; `chromeExecutable()`'s `fs.existsSync` walk survives only as the candidate-path input to that preflight.
- [ ] The preflight lives in `quality/browser-executable.js`, is exported, is injectable, and adds no `.js` file anywhere under `design-prototype/` outside `test/`.
- [ ] The probe's bound is a named module-level constant `>= BROWSER_LAUNCH_TIMEOUT_MS` (60,000 ms), is not derived from `BROWSER_TEST_TIMEOUT_MS`, and carries a comment naming the measurements that sized it.
- [ ] The probe covers `launch` and `close`; expiry in either half yields a skip, and the probe hard-kills the browser process on that path.
- [ ] Each skip reason keeps its existing per-test wording and additionally names the failure cause and the elapsed bound.
- [ ] `BROWSER_TEST_TIMEOUT_MS` is still a named module-level constant equal to `300_000`; `node --test test/quality/nested-gate-contract.test.js` is green.
- [ ] `NODE_TEST_BUDGET_MS`, `COVERAGE_CHILD_TIMEOUT_MS` and `quality/executable-quality-baseline.json` are byte-unchanged.
- [ ] The source finding's `Read how` command, re-run verbatim, reports a non-137 `rc` and `ok=6`.
- [ ] From `design-prototype/tools` on Node 22: `npm run test` rc 0, `npm run test:coverage` rc 0, `npm run lint` rc 0, `npm run format:check` rc 0.
- [ ] `browser-executable.js` still meets its baseline floors — lines 100, branches 90.91, functions 100 — measured by `npm run test:coverage`, with the baseline JSON unedited.
- [ ] `python3 tools/concurrent_test_run.py` shows the same failing-module set as the re-measured baseline (no Python regression attributable to this card), and all four Python floors plus `python3 references/finding_guard.py check --root . --base HEAD` are rc 0.
- [ ] New tests cover the probe's success, no-path, launch-failure, expiry and single-attempt behaviour through injection.

#### Edge cases

- A host where no candidate path exists at all skips with the unchanged `Chrome/Chromium is required …` wording and makes zero launch attempts.
- A host whose Chrome launches and closes inside the preflight bound runs all four browser-backed tests to completion, and none of them is skipped. This is the claim a bound chosen too tight dies on, and it is falsifiable on this very machine by pointing `CHROME_PATH` at a browser that does work — the Chrome for Testing binary whose 4,349 ms launch/content/close is recorded in `quality/browser-executable.js`.
- A browser that launches but whose `close()` never returns is classified unlaunchable: the probe expires and the four tests skip, rather than the probe reporting success and the tests hanging afterwards.
- One module run performs at most one launch attempt: four skipping tests cost one bound, not four.
- After a skipping run, no Chrome process survives the test process, and `node --test test/comments/panel-controls.test.js` exits on its own rather than needing `run-node-tests.js`'s process-group kill.
- Each of the four tests still contains a literal `puppeteer.launch(` inside its own top-level `test(` block and still declares a test-level timeout, and no non-browser test declares one — a refactor that hoists the launch into a shared helper falsifies this at `nested-gate-contract.test.js:95`.
- With all four browser-backed tests skipped, `check-node-coverage.js` still reports every `required_files` floor met. If it does not, report the exact file and delta as a deviation: neither a coverage floor nor a budget may be lowered to satisfy this card, and the operator's route is a working `CHROME_PATH`.
- Not testable, and why: that *this* host's default Chrome is unlaunchable is a property of the machine, not of the repository. No test here can assert it without becoming host-dependent, so "skips fast" is proven by injected-launcher unit tests plus the two recorded host runs in the implementation report, never by a test that reads the real browser.

#### Test scenarios

- **Unit:** an injected launcher whose promise never settles makes the probe return a skip verdict whose reason names the launch failure, within a small multiple of an injected millisecond bound; a probe that instead resolves, or takes the full 300,000 ms, falsifies it.
- **Unit:** an injected launcher that resolves and closes makes the probe return the candidate `executablePath` and no skip reason; a probe returning a skip on a healthy launcher falsifies it.
- **Unit:** with no candidate path, the probe returns the `Chrome/Chromium is required …` skip and the injected launcher records zero calls; any recorded call falsifies it.
- **Unit:** an injected launcher that resolves a handle and then hangs in `close` produces a skip **and** exactly one recorded kill of that handle's process; a missing kill falsifies it.
- **Unit:** four consecutive callers against one injected counting launcher produce one recorded launch; two or more falsifies the memo.
- **Integration (source contract, host-independent):** `node --test test/quality/nested-gate-contract.test.js` passes — `BROWSER_TEST_TIMEOUT_MS >= 300000`, and browser-backed-ness and test-level-timeout still coincide across all six blocks of `panel-controls.test.js`.
- **Integration (working browser):** with `CHROME_PATH` pointed at a browser that launches, `node --test test/comments/panel-controls.test.js` reports 6 top-level `ok` with **no** `# SKIP` among the four browser-backed names and rc 0; a run in which any of the four is skipped falsifies the bound as too tight.
- **Integration (unlaunchable browser):** with the host's default selection and no `CHROME_PATH`, the same command reports 6 top-level `ok`, four of them `# SKIP` with a reason naming the launch failure, rc non-137, finishing far inside the 120 s wall bound of the source finding's `Read how`.
- **Integration (published block):** `npm run test` and `npm run test:coverage` both exit 0 from `design-prototype/tools` on Node 22; either exiting 1 with `NODE_TEST_BUDGET_EXCEEDED` or `COVERAGE_CHILD_TIMEOUT` falsifies the card.

#### Dependencies

- Blocked by: none
- Blocks: nothing

Nothing waits on this card, which understates it: until it lands, every delivery round pays the twenty-minute fail-closed kill. `references/protected-delivery-evidence.md`'s live-input rule reruns the whole Node block each round and CLAUDE.md's decision D6 retired the carry-forward that could have skipped it, so the cost is charged again on every future round rather than once.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one agent, one wave; no wave here is mixed-tier. The card is `high` because it changes an async timing contract guarded by two pinned floors in a sibling test file.

### Guide execution wave 1 — `high` (sequential)
- **Agent 1 — Workstream A: Node gate browser preflight** — IMPL-1 — files: `design-prototype/tools/quality/browser-executable.js`, `design-prototype/tools/test/comments/panel-controls.test.js`, `design-prototype/tools/test/quality/*` — complexity: L — reasoning: high

### Guide execution wave 2 (sequential) — Integration
- Verify the change together, run the full gate block once, resolve conflicts

The lane cells are fail-closed: this repository publishes its gate block in `CLAUDE.md` but declares no `fast` or `wave` lane.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 0 | S | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md`
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152.md#IV-01`
- State: `planned`
- Evidence: `f587b9c` — one card over the single target IV that verification emitted; the card carries the finding's own `Read how` and `Value at emission` verbatim, and names the two pinned floors (`BROWSER_TEST_TIMEOUT_MS >= 300000` and the browser-backed/timeout coincidence) that the repair must not break
- Next: `/start-impl docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-verify-report-20260901-2152-impl-guide-20260901-2232.md IMPL-1`
