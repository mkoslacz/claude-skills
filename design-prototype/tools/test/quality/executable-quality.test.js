'use strict';

const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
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
const COVERAGE_INSTRUMENTED =
  process.execArgv.includes('--experimental-test-coverage') || process.env.NODE_V8_COVERAGE !== undefined;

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

function digest(buffer) {
  return `sha256:${crypto.createHash('sha256').update(buffer).digest('hex')}`;
}

function finalReceipt(stdout) {
  const receiptLine = String(stdout).trimEnd().split(/\r?\n/).at(-1);
  assert.notEqual(receiptLine, '', 'the package command must end with a coverage receipt');
  return JSON.parse(receiptLine);
}

function runCoveragePackageCommand(args = []) {
  const command = process.platform === 'win32' ? 'npm.cmd' : 'npm';
  const commandArgs = ['--prefix', TOOLS_ROOT, 'run', 'test:coverage'];
  const environment = { ...process.env };
  // A package command needs a new test process, not the outer test worker context.
  delete environment.NODE_TEST_CONTEXT;
  if (args.length > 0) commandArgs.push('--', ...args);
  const result = spawnSync(command, commandArgs, {
    cwd: REPOSITORY_ROOT,
    encoding: 'utf8',
    env: environment,
  });
  assert.equal(result.error, undefined, result.error && result.error.message);
  assert.equal(result.status, 0, `${result.stderr}\n${result.stdout}`);
  return result;
}

function assertVerifiableEvidenceReceipt(receipt, expectedFile) {
  const evidence = fs.readFileSync(receipt.evidence_path);
  assert.equal(receipt.schema, 'design-prototype/node-coverage-receipt/v1');
  assert.equal(receipt.status, 'passed');
  assert.ok(Number.isSafeInteger(receipt.tests) && receipt.tests > 0, receipt.tests);
  assert.equal(receipt.evidence_digest, digest(evidence));
  assert.equal(receipt.evidence_bytes, evidence.length);
  assert.ok(path.relative(REPOSITORY_ROOT, receipt.evidence_path).startsWith('..'));
  if (expectedFile) assert.equal(receipt.evidence_path, fs.realpathSync(expectedFile));
}

test('the Node coverage wrapper stores byte-exact external evidence before a bounded success summary', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-evidence-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const evidenceFile = path.join(directory, 'coverage.log');
  const childStdout = passingCoverageTranscript();
  const childStderr = Buffer.from('child warning\n', 'utf8');
  const summaries = [];
  const expectedTestCount = JSON.parse(
    fs.readFileSync(path.join(TOOLS_ROOT, 'quality', 'executable-quality-baseline.json'), 'utf8')
  ).node.minimum_tests;

  const report = runNodeCoverage(['--evidence-file', evidenceFile], {
    root: TOOLS_ROOT,
    spawnSync: () => ({ status: 0, stderr: childStderr, stdout: childStdout }),
    stdout: { write: value => summaries.push(String(value)) },
    stderr: { write: () => assert.fail('a passing wrapper run must not replay the child transcript') },
  });

  const expected = Buffer.concat([childStdout, childStderr]);
  const retained = fs.readFileSync(evidenceFile);
  const summary = summaries.join('');
  const expectedDigest = digest(expected);
  const receipt = JSON.parse(summary);
  assert.equal(report.tests, expectedTestCount);
  assert.deepEqual(receipt, {
    schema: 'design-prototype/node-coverage-receipt/v1',
    status: 'passed',
    tests: expectedTestCount,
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
  const expectedTestCount = JSON.parse(
    fs.readFileSync(path.join(TOOLS_ROOT, 'quality', 'executable-quality-baseline.json'), 'utf8')
  ).node.minimum_tests;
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

  assert.equal(report.tests, expectedTestCount);
  assert.deepEqual(receipt, {
    schema: 'design-prototype/node-coverage-receipt/v1',
    status: 'passed',
    tests: expectedTestCount,
    evidence_path: evidenceFile,
    evidence_digest: digest(transcript),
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

test('the Node coverage wrapper retains malformed ratchet output without a success receipt', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-malformed-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const evidenceFile = path.join(directory, 'coverage.log');
  const childStdout = Buffer.from('MALFORMED-COVERAGE-OUTPUT\n', 'utf8');
  const childStderr = Buffer.from('child diagnostic\n', 'utf8');
  const transcript = Buffer.concat([childStdout, childStderr]);
  const summaries = [];
  const diagnostics = [];

  assert.throws(
    () =>
      runNodeCoverage(['--evidence-file', evidenceFile], {
        root: TOOLS_ROOT,
        spawnSync: () => ({ status: 0, stderr: childStderr, stdout: childStdout }),
        stdout: { write: value => summaries.push(String(value)) },
        stderr: { write: value => diagnostics.push(Buffer.from(value)) },
      }),
    error => error instanceof ExecutableQualityError && error.code === 'COVERAGE_REPORT_INVALID'
  );

  const diagnostic = Buffer.concat(diagnostics).toString('utf8');
  assert.deepEqual(fs.readFileSync(evidenceFile), transcript);
  assert.equal(summaries.join(''), '');
  assert.match(diagnostic, /Node coverage failed \(evidence sha256:/);
  assert.match(diagnostic, /MALFORMED-COVERAGE-OUTPUT/);
  assert.doesNotMatch(diagnostic, /"status":"passed"/);
});

test('the Node coverage wrapper reports an fsync persistence failure without a success receipt', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-fsync-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const evidenceFile = path.join(directory, 'coverage.log');
  const childStdout = passingCoverageTranscript();
  const childStderr = Buffer.from('fsync child diagnostic\n', 'utf8');
  const transcript = Buffer.concat([childStdout, childStderr]);
  const summaries = [];
  const originalFsyncSync = fs.fsyncSync;

  try {
    fs.fsyncSync = () => {
      throw new Error('simulated fsync failure');
    };
    assert.throws(
      () =>
        runNodeCoverage(['--evidence-file', evidenceFile], {
          root: TOOLS_ROOT,
          spawnSync: () => ({ status: 0, stderr: childStderr, stdout: childStdout }),
          stdout: { write: value => summaries.push(String(value)) },
        }),
      error => error instanceof NodeCoverageEvidenceError && error.code === 'EVIDENCE_OUTPUT_UNWRITABLE'
    );
  } finally {
    fs.fsyncSync = originalFsyncSync;
  }

  assert.deepEqual(fs.readFileSync(evidenceFile), transcript);
  assert.equal(summaries.join(''), '');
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

test(
  'the local coverage package command emits independently verifiable explicit and default receipts',
  { skip: COVERAGE_INSTRUMENTED, timeout: 120000 },
  t => {
    const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-package-test-'));
    t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
    const explicitFile = path.join(directory, 'explicit.log');

    const explicitReceipt = finalReceipt(runCoveragePackageCommand(['--evidence-file', explicitFile]).stdout);
    assertVerifiableEvidenceReceipt(explicitReceipt, explicitFile);

    const defaultReceipt = finalReceipt(runCoveragePackageCommand().stdout);
    assertVerifiableEvidenceReceipt(defaultReceipt);
    const defaultDirectory = path.dirname(defaultReceipt.evidence_path);
    assert.match(path.basename(defaultDirectory), /^design-prototype-node-coverage-/);
    t.after(() => fs.rmSync(defaultDirectory, { force: true, recursive: true }));
  }
);
