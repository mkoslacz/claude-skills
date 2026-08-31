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

module.exports = {
  pinnedBrowserEnvironment,
};
