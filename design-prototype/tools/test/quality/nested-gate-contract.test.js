'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const TOOLS_ROOT = path.join(__dirname, '..', '..');
const README_PATH = path.join(TOOLS_ROOT, 'README.md');
const PANEL_CONTROLS_PATH = path.join(TOOLS_ROOT, 'test', 'comments', 'panel-controls.test.js');

// Prose in README.md is soft-wrapped for readability, so a long required phrase can legitimately
// contain a newline where this file's fact string has a plain space. Collapsing all whitespace
// runs to a single space reads the determination as a reader would -- by its words, not by where
// the source happened to wrap -- without weakening the check to a looser fuzzy match.
function readme() {
  return fs.readFileSync(README_PATH, 'utf8').replace(/\s+/g, ' ');
}

function panelControlsSource() {
  return fs.readFileSync(PANEL_CONTROLS_PATH, 'utf8');
}

// IMPL-06 (docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-02): the
// README's nested-run diagnosis is the only recorded home for what one `npm run test` invocation
// actually waits on. Each of these is a fact the diagnosis loses if it is trimmed or reworded
// loosely; grep for them by name rather than trusting a heading alone survives an edit.
const REQUIRED_DETERMINATION_FACTS = [
  'three times',
  'runCoveragePackageCommand',
  'test/comments/panel-controls.test.js',
  'BROWSER_TEST_TIMEOUT_MS',
  '78,912 ms',
  '84,326 B',
  '1,048,576 B',
  'ENOBUFS',
  'NODE_V8_COVERAGE',
  'execArgv',
  'mkdtemp',
  'ephemeral port',
  'diagnostic ceiling, not a performance budget',
  'the only unbounded waits in the measured spine, with the CPU-idle and stack signatures matching the capture',
  '400 s',
];

test('README nested-run diagnosis names every required element of the determination', () => {
  const text = readme();
  for (const fact of REQUIRED_DETERMINATION_FACTS) {
    assert.ok(text.includes(fact), `README.md must record ${JSON.stringify(fact)} in its nested-run diagnosis`);
  }
});

test('README states the determination is not the proven cause of the 57-minute instance', () => {
  const text = readme();
  assert.match(
    text,
    /not\*{0,2}\s+(?:offered as|the)[^.]*proven cause/i,
    'the README must explicitly disclaim the determination as the proven cause'
  );
  assert.match(text, /five\s+consecutive/i, 'the README must record the five reproduction attempts');
});

// Splits the panel-controls test file into one chunk per top-level `test(` call. Every call in
// this file starts a line at column 0, so this line-anchored split reads the artifact's own
// structure rather than trusting a fixture list of test names.
function testBlocks(source) {
  const parts = source.split(/^test\(/m);
  assert.ok(parts.length > 1, 'panel-controls.test.js must declare at least one test() call');
  return parts.slice(1).map(body => `test(${body}`);
}

// The options object node:test reads for a test-level timeout sits between the test name and the
// test function itself; the unrelated `puppeteer.launch({ timeout: ... })` call it must not be
// confused with sits inside the function body, after the first arrow. Slicing at the first `=>`
// isolates the test()-call head -- name plus optional options object -- from everything the test
// body goes on to do.
function callHead(block) {
  const arrowIndex = block.indexOf('=>');
  return arrowIndex === -1 ? block : block.slice(0, arrowIndex);
}

function isBrowserBacked(block) {
  return block.includes('puppeteer.launch(');
}

function declaresTestLevelTimeout(block) {
  return /timeout\s*:/.test(callHead(block));
}

function testName(block) {
  const match = block.match(/^test\(\s*\n?\s*'([^']*)'/);
  return match ? match[1] : '<unparsed test() call>';
}

test('every browser-backed panel-controls test declares a test-level timeout, and no other test does', () => {
  const blocks = testBlocks(panelControlsSource());
  const browserBacked = blocks.filter(isBrowserBacked);
  const nonBrowserBacked = blocks.filter(block => !isBrowserBacked(block));
  assert.ok(
    browserBacked.length > 0,
    'at least one browser-backed test must exist for this invariant to be non-vacuous'
  );
  assert.ok(
    nonBrowserBacked.length > 0,
    'at least one non-browser test must exist for this invariant to be non-vacuous in both directions'
  );
  for (const block of blocks) {
    assert.equal(
      declaresTestLevelTimeout(block),
      isBrowserBacked(block),
      `${JSON.stringify(testName(block))}: "browser-backed" and "declares a test-level timeout" must coincide exactly`
    );
  }
});

// IMPL-1 (…-impl-guide-20260901-2232.md#IV-01): the companion to the invariant above. That one
// pins WHAT bounds a browser-backed test; this one pins what decides whether it runs at all. A
// guard that reads `fs.existsSync` lets an installed-but-undriveable Chrome past and each of these
// tests then burns its whole 300,000 ms ceiling, which is the failure the preflight exists to
// prevent — so the source, not a comment, has to carry the decision.
test('every browser-backed panel-controls test decides its skip from an attempted launch, not a path', () => {
  const source = panelControlsSource();
  assert.match(
    source,
    /require\('\.\.\/\.\.\/quality\/browser-executable\.js'\)/,
    'the shared preflight is what owns "can this browser actually be driven"'
  );
  const browserBacked = testBlocks(source).filter(isBrowserBacked);
  assert.ok(browserBacked.length > 0, 'at least one browser-backed test must exist for this invariant to bite');
  for (const block of browserBacked) {
    const name = JSON.stringify(testName(block));
    assert.match(
      block,
      /await probeBrowserExecutable\(\{ executablePath: chromeExecutable\(\) \}\)/,
      `${name}: the existence walk survives only as the preflight's candidate input`
    );
    assert.match(block, /if \(!probe\.executablePath\)/, `${name}: the skip decision is the preflight's verdict`);
    assert.match(block, /\$\{probe\.skipDetail\}`\)/, `${name}: the skip reason must name the probe's own cause`);
    assert.doesNotMatch(
      block,
      /if \(!executablePath\) return t\.skip/,
      `${name}: no path-existence guard may decide this test again`
    );
  }
});

test('the shared browser-test timeout is a named constant no tighter than the 300000 ms diagnostic floor', () => {
  const source = panelControlsSource();
  const match = source.match(/const\s+BROWSER_TEST_TIMEOUT_MS\s*=\s*([\d_]+)\s*;/);
  assert.ok(match, 'panel-controls.test.js must declare BROWSER_TEST_TIMEOUT_MS as a named module-level constant');
  const value = Number(match[1].replace(/_/g, ''));
  assert.ok(value >= 300000, `BROWSER_TEST_TIMEOUT_MS is ${value}, which is tighter than the 300000 ms floor`);
});
