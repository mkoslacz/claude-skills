'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const {
  ExecutableQualityError,
  assertNodeCoverage,
  parseCoverageReport,
} = require('../../quality/check-node-coverage.js');

const FIXTURE = path.join(__dirname, 'fixtures', 'node-coverage.txt');

function baseline() {
  return {
    schema: 'design-prototype/executable-quality-baseline/v1',
    node: {
      minimum_tests: 50,
      required_files: {
        'converter-policy.js': { branches: 70, functions: 100, lines: 90 },
        'decode.js': { branches: 75, functions: 80, lines: 80 },
      },
    },
  };
}

test('the Node executable-quality ratchet accepts a complete native coverage fixture', () => {
  const report = parseCoverageReport(fs.readFileSync(FIXTURE, 'utf8'));
  assert.equal(report.tests, 52);
  assert.deepEqual(report.files['converter-policy.js'], { branches: 70, functions: 100, lines: 90 });
  assert.equal(assertNodeCoverage(report, baseline()), report);
});

test('the Node executable-quality ratchet rejects missing scope, low coverage, and deleted tests', () => {
  const report = parseCoverageReport(fs.readFileSync(FIXTURE, 'utf8'));
  assert.throws(
    () => assertNodeCoverage({ ...report, tests: 49 }, baseline()),
    error => error instanceof ExecutableQualityError && error.code === 'TEST_COUNT_REGRESSION'
  );
  assert.throws(
    () =>
      assertNodeCoverage(
        { ...report, files: { ...report.files, 'decode.js': { branches: 74, functions: 80, lines: 80 } } },
        baseline()
      ),
    error => error instanceof ExecutableQualityError && error.code === 'COVERAGE_REGRESSION'
  );
  assert.throws(
    () => assertNodeCoverage({ ...report, files: {} }, baseline()),
    error => error instanceof ExecutableQualityError && error.code === 'COVERAGE_SCOPE_MISSING'
  );
});
