'use strict';

const fs = require('fs');

// Which Chrome the browser-backed tests get, resolved once for every gate entry point in this
// directory.
//
// IMPL-03 (docs/impl-guides/…-verify-report-20260830-2318.md#IV-03). `test/comments/
// panel-controls.test.js` picks its browser from PUPPETEER_EXECUTABLE_PATH and then falls back to
// `/Applications/Google Chrome.app` — the operator's daily-driver Chrome. Every other Chrome
// consumer shipped here selects with CHROME_PATH instead (`dump-dom.js`, `build-usecases.js`, and
// the `templates/prototype-refresh.yml` workflow), and README.md documents CHROME_PATH as the
// knob. Nothing bridged the two names, so the published gate ran its browser tests against
// whichever Chrome happened to be installed rather than against the pinned one the operator set.
//
// Measured on this host (macOS 24.6.0, Node v22.22.3, 2026-08-31, load average 6.6/12 CPUs), one
// launch + setContent + close per binary:
//
//   /Applications/Google Chrome.app   launch 8,608 ms, then `browser.close()` had still not
//                                     returned when the probe's own 120,000 ms bound fired.
//                                     `node --test test/comments/panel-controls.test.js` was
//                                     killed at 420 s having reported 1 of its 6 tests.
//   the pinned Chrome for Testing     launch, content and close together in 4,349 ms. The same
//                                     file then ran green in 34 s, 6/6 pass.
//
// So the published gate was not merely slow, it was pointed at the wrong browser. Bridging
// CHROME_PATH into the variable the test already reads makes this package honour its own
// documented selection. With CHROME_PATH unset nothing is added and the previous fallback order
// is exactly what runs, so this weakens no test and skips nothing.
function pinnedBrowserEnvironment(overrides = {}) {
  const env = overrides.env || process.env;
  const exists = overrides.exists || fs.existsSync;
  const stderr = overrides.stderr || process.stderr;
  // An explicit PUPPETEER_EXECUTABLE_PATH is the caller's own decision and outranks this bridge.
  if (env.PUPPETEER_EXECUTABLE_PATH) return {};
  const pinned = env.CHROME_PATH;
  if (!pinned) return {};
  // A CHROME_PATH pointing at nothing is the operator's stale configuration, not a gate failure:
  // say so once and leave the test's own fallback order alone rather than pinning a missing file.
  if (!exists(pinned)) {
    stderr.write(`CHROME_PATH=${pinned} does not exist; leaving the browser selection to its own fallback order.\n`);
    return {};
  }
  return { PUPPETEER_EXECUTABLE_PATH: pinned };
}

// How long ONE launch+close probe may take before the browser it points at is declared undriveable.
//
// IMPL-1 (docs/impl-guides/…-impl-guide-20260901-2232.md#IV-01). Sized from the readings below and
// never derived from panel-controls.test.js's BROWSER_TEST_TIMEOUT_MS: that constant is a
// diagnostic ceiling for a whole test, and tying this bound to it would size one job's number from
// another job's number.
//
//   * BROWSER_LAUNCH_TIMEOUT_MS in test/comments/panel-controls.test.js is 60,000 ms because a
//     loaded desktop can need longer than Puppeteer's default 30 s merely to publish the WebSocket
//     endpoint. This probe does strictly more than a launch, so it can never sit below that floor.
//   * A healthy browser finishes far inside it: the pinned Chrome for Testing did launch +
//     setContent + close in 4,349 ms on this host, and on 2026-09-02 the operator's own Chrome
//     152.0.7977.65 ran the whole panel-controls file green in 32.1 s, 6/6.
//   * The pathology this probe exists to catch is not slowness. The recorded failure launched in
//     8,608 ms and then never returned from `browser.close()` inside a 120,000 ms bound.
//
// 90,000 ms is therefore the 60,000 ms launch floor plus a 30,000 ms allowance for the close half —
// about twenty times the whole recorded healthy cycle, so a slow-but-working CI browser is never
// mistaken for a broken one, while a hung one is named in ninety seconds instead of consuming the
// 1,200,000 ms NODE_TEST_BUDGET_MS four 300,000 ms test bounds add up to.
const BROWSER_PROBE_TIMEOUT_MS = 90_000;

// One memoized probe per candidate path, so four browser-backed tests in one module run cost one
// launch attempt rather than four. Injectable through `overrides.memo` for a test that counts them.
const sharedBrowserProbes = new Map();

function defaultBrowserLaunch(options) {
  // Required lazily on purpose: run-node-tests.js and run-node-coverage.js both require this module
  // on every gate entry, and neither should pay a puppeteer-core load for a probe it never runs.
  return require('puppeteer-core').launch(options);
}

// The handle is not the process. An abandoned Chrome is a live child of `node --test`, and
// run-node-tests.js's header exists because three such strays were found reparented to PID 1 and
// idle for up to 10 h 40 m. Returns whether a signal was actually delivered.
function killProbedBrowser(browser, processKill) {
  const child = browser && browser.process();
  if (!child) return false;
  try {
    processKill(child.pid, 'SIGKILL');
  } catch {
    // The browser died between the bound firing and this signal; there is nothing left to reap.
    return false;
  }
  return true;
}

async function attemptBrowserProbe(executablePath, overrides) {
  const launch = overrides.launch || defaultBrowserLaunch;
  const bound = overrides.bound || BROWSER_PROBE_TIMEOUT_MS;
  const now = overrides.now || Date.now;
  const processKill = overrides.processKill || process.kill;
  const started = now();
  let browser = null;
  let timer = null;
  const expiry = new Promise(resolve => {
    timer = setTimeout(() => resolve(`completed no launch/close cycle within ${bound} ms`), bound);
  });
  // Both halves sit inside the one bound. A probe that stopped at `launch` would pass the recorded
  // pathology — a browser that launches in 8.6 s and never returns from close() — and the four
  // tests would hang exactly as they do without any probe at all.
  const cycle = (async () => {
    browser = await launch({ args: ['--no-sandbox'], executablePath, headless: true, timeout: bound });
    await browser.close();
    return null;
  })().then(
    settled => settled,
    error => `failed to launch or close: ${error}`
  );
  const failure = await Promise.race([cycle, expiry]);
  clearTimeout(timer);
  if (failure === null) return { executablePath, skipDetail: '' };
  const killed = killProbedBrowser(browser, processKill);
  const detail =
    ` The ${bound} ms launch probe of ${executablePath} ${failure} after ${now() - started} ms` +
    (killed ? '; its browser process was killed.' : '.');
  return { executablePath: null, skipDetail: detail };
}

// Decides whether the browser at a candidate path can actually be driven, by driving it: one real
// launch and its matching close inside BROWSER_PROBE_TIMEOUT_MS. Resolves to the usable
// `executablePath`, or to `executablePath: null` plus a `skipDetail` sentence naming what failed
// and how long it took — a caller appends that sentence to its own skip wording.
//
// `overrides` follows the shape pinnedBrowserEnvironment and run() already use: `executablePath`
// (the resolved candidate, null when the host has none), `launch`, `bound`, `now`, `processKill`
// and `memo`.
function probeBrowserExecutable(overrides = {}) {
  const memo = overrides.memo || sharedBrowserProbes;
  const executablePath = overrides.executablePath || null;
  // No candidate at all is not a launch failure, so it makes no launch attempt and adds nothing to
  // the caller's own "Chrome/Chromium is required …" wording.
  if (!executablePath) return Promise.resolve({ executablePath: null, skipDetail: '' });
  const memoized = memo.get(executablePath);
  if (memoized) return memoized;
  const probe = attemptBrowserProbe(executablePath, overrides);
  memo.set(executablePath, probe);
  return probe;
}

module.exports = {
  BROWSER_PROBE_TIMEOUT_MS,
  pinnedBrowserEnvironment,
  probeBrowserExecutable,
};
