'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const README_PATH = path.join(__dirname, '..', '..', 'README.md');
const BASELINE_PATH = path.join(__dirname, '..', '..', 'quality', 'executable-quality-baseline.json');

function readme() {
  return fs.readFileSync(README_PATH, 'utf8');
}

function baseline() {
  return JSON.parse(fs.readFileSync(BASELINE_PATH, 'utf8'));
}

// CR-17: the README once claimed "the existing suite-count floor remains 52
// tests; the new versioned renderer floor is 55% / 30% / 50% ... never lower
// a declared renderer floor" while the live gate enforced minimum_tests: 89
// and render.js at 65.5/41.27/56.76 -- a maintainer honouring the README's
// own instruction could lower the real floors to 55/30/50 and believe they
// had complied. These two exact strings are the audit's own measured
// observable (`grep -c -e "remains 52 tests" -e "55% / 30% / 50%"
// design-prototype/tools/README.md`, expected 0); reverting the fix
// reintroduces one or both and reddens this test.
test('README does not restate the stale, non-enforced coverage floor CR-17 found', () => {
  const text = readme();
  assert.doesNotMatch(text, /remains 52 tests/);
  assert.doesNotMatch(text, /55% \/ 30% \/ 50%/);
});

// The fix's chosen shape is deletion, not a second copy of the numbers: the
// README no longer claims a *current* suite-count or render.js coverage
// floor in prose -- it names the baseline JSON's own field paths and points
// there instead. This pins that pointer against the JSON actually having
// those fields, so a future rename of either field (or a README edit that
// drops the pointer) reddens this test, without hardcoding a numeric floor
// that a later baseline bump would legitimately change out from under it.
test('README points at the baseline JSON fields that actually hold the enforced floors', () => {
  const data = baseline();
  assert.ok(
    Object.prototype.hasOwnProperty.call(data.node, 'minimum_tests'),
    'quality/executable-quality-baseline.json must still expose node.minimum_tests'
  );
  assert.ok(
    Object.prototype.hasOwnProperty.call(data.node.required_files, 'render.js'),
    'quality/executable-quality-baseline.json must still expose node.required_files["render.js"]'
  );
  const text = readme();
  assert.match(text, /node\.minimum_tests/, 'the README must point at node.minimum_tests by name');
  assert.match(
    text,
    /node\.required_files\["render\.js"\]/,
    'the README must point at node.required_files["render.js"] by name'
  );
  assert.match(
    text,
    /executable-quality-baseline\.json/,
    'the README must name the baseline file as the source of truth'
  );
});
