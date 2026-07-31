'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  ExecutableQualityError,
  assertNodeCoverage,
  parseCoverageReport,
} = require('../../quality/check-node-coverage.js');
const { NodeCoverageEvidenceError, run: runNodeCoverage } = require('../../quality/run-node-coverage.js');

const FIXTURE = path.join(__dirname, 'fixtures', 'node-coverage.txt');
const TOOLS_ROOT = path.resolve(__dirname, '..', '..');
const REPOSITORY_ROOT = path.resolve(TOOLS_ROOT, '..', '..');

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

function passingCoverageTranscript() {
  const quality = JSON.parse(
    fs.readFileSync(path.join(TOOLS_ROOT, 'quality', 'executable-quality-baseline.json'), 'utf8')
  ).node;
  const rows = Object.entries(quality.required_files).map(
    ([file, minimums]) =>
      `ℹ ${file} | ${minimums.lines.toFixed(2)} | ${minimums.branches.toFixed(2)} | ${minimums.functions.toFixed(2)} |`
  );
  return Buffer.from(`ℹ tests ${quality.minimum_tests}\n${rows.join('\n')}\n`, 'utf8');
}

test('the Node coverage wrapper stores byte-exact external evidence before a bounded success summary', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-evidence-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const evidenceFile = path.join(directory, 'coverage.log');
  const childStdout = passingCoverageTranscript();
  const childStderr = Buffer.from('child warning\n', 'utf8');
  const summaries = [];

  const report = runNodeCoverage(['--evidence-file', evidenceFile], {
    root: TOOLS_ROOT,
    spawnSync: () => ({ status: 0, stderr: childStderr, stdout: childStdout }),
    stdout: { write: value => summaries.push(String(value)) },
    stderr: { write: () => assert.fail('a passing wrapper run must not replay the child transcript') },
  });

  const expected = Buffer.concat([childStdout, childStderr]);
  const retained = fs.readFileSync(evidenceFile);
  const summary = summaries.join('');
  const expectedDigest = `sha256:${crypto.createHash('sha256').update(expected).digest('hex')}`;
  const receipt = JSON.parse(summary);
  assert.equal(report.tests, 52);
  assert.deepEqual(receipt, {
    schema: 'design-prototype/node-coverage-receipt/v1',
    status: 'passed',
    tests: 52,
    evidence_path: fs.realpathSync(evidenceFile),
    evidence_digest: expectedDigest,
    evidence_bytes: expected.length,
  });
  assert.deepEqual(retained, expected);
  assert.doesNotMatch(summary, /child warning/);
  assert.ok(Buffer.byteLength(summary) < 1024, Buffer.byteLength(summary));
});

test('the Node coverage wrapper defaults to a fresh external temporary evidence file', t => {
  const childStdout = passingCoverageTranscript();
  const childStderr = Buffer.from('temporary child warning\n', 'utf8');
  const transcript = Buffer.concat([childStdout, childStderr]);
  const summaries = [];
  const report = runNodeCoverage([], {
    root: TOOLS_ROOT,
    spawnSync: () => ({ status: 0, stderr: childStderr, stdout: childStdout }),
    stdout: { write: value => summaries.push(String(value)) },
    stderr: { write: () => assert.fail('a passing wrapper run must not write stderr') },
  });
  const summary = summaries.join('');
  const receipt = JSON.parse(summary);
  const evidenceFile = receipt.evidence_path;
  t.after(() => fs.rmSync(path.dirname(evidenceFile), { force: true, recursive: true }));

  assert.equal(report.tests, 52);
  assert.deepEqual(receipt, {
    schema: 'design-prototype/node-coverage-receipt/v1',
    status: 'passed',
    tests: 52,
    evidence_path: evidenceFile,
    evidence_digest: `sha256:${crypto.createHash('sha256').update(transcript).digest('hex')}`,
    evidence_bytes: transcript.length,
  });
  assert.ok(path.relative(REPOSITORY_ROOT, evidenceFile).startsWith('..'));
  assert.deepEqual(fs.readFileSync(evidenceFile), transcript);
  assert.doesNotMatch(summary, /temporary child warning/);
  assert.ok(Buffer.byteLength(summary) < 1024, Buffer.byteLength(summary));
});

test('the Node coverage wrapper rejects unsafe evidence paths before starting the child', () => {
  let spawned = false;
  assert.throws(
    () =>
      runNodeCoverage(['--evidence-file', path.join(REPOSITORY_ROOT, 'coverage.log')], {
        root: TOOLS_ROOT,
        spawnSync: () => {
          spawned = true;
          return { status: 0 };
        },
      }),
    error => error instanceof NodeCoverageEvidenceError && error.code === 'EVIDENCE_PATH_INVALID'
  );
  assert.equal(spawned, false);
});

test('the Node coverage wrapper retains and replays a failed child transcript with a nonzero status', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-failure-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const evidenceFile = path.join(directory, 'coverage.log');
  const childStdout = Buffer.from(`BEGINNING-MARKER\n${'x'.repeat(3000)}`, 'utf8');
  const childStderr = Buffer.from('ENDING-MARKER\n', 'utf8');
  const errors = [];
  const previousExitCode = process.exitCode;
  try {
    process.exitCode = undefined;
    const report = runNodeCoverage(['--evidence-file', evidenceFile], {
      root: TOOLS_ROOT,
      spawnSync: () => ({ status: 17, stderr: childStderr, stdout: childStdout }),
      stdout: { write: () => assert.fail('a failed child must not print a success summary') },
      stderr: { write: value => errors.push(Buffer.from(value)) },
    });
    assert.equal(report, null);
    assert.equal(process.exitCode, 17);
  } finally {
    process.exitCode = previousExitCode;
  }

  const transcript = Buffer.concat([childStdout, childStderr]);
  const diagnostic = Buffer.concat(errors).toString('utf8');
  assert.deepEqual(fs.readFileSync(evidenceFile), transcript);
  assert.match(diagnostic, /Node coverage failed \(evidence sha256:/);
  assert.match(diagnostic, /showing last 2048 transcript bytes/);
  assert.match(diagnostic, /ENDING-MARKER/);
  assert.doesNotMatch(diagnostic, /BEGINNING-MARKER/);
  assert.doesNotMatch(diagnostic, /"status":"passed"/);
  assert.ok(Buffer.byteLength(diagnostic) <= 2300, Buffer.byteLength(diagnostic));
});
