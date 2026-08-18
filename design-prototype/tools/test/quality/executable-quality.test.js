'use strict';

const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const crypto = require('node:crypto');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const {
  ExecutableQualityError,
  INVENTORY_ROOT,
  assertInventoryFloored,
  assertNodeCoverage,
  listExecutableInventory,
  parseCoverageReport,
} = require('../../quality/check-node-coverage.js');
const {
  COVERAGE_CHILD_MAX_BUFFER_BYTES,
  COVERAGE_CHILD_TIMEOUT_MS,
  NodeCoverageEvidenceError,
  run: runNodeCoverage,
} = require('../../quality/run-node-coverage.js');

const FIXTURE = path.join(__dirname, 'fixtures', 'node-coverage.txt');
const TOOLS_ROOT = path.resolve(__dirname, '..', '..');
const REPOSITORY_ROOT = path.resolve(TOOLS_ROOT, '..', '..');
const PROTO_TOOLS_PATH = path.join(REPOSITORY_ROOT, 'design-prototype', 'templates', 'proto-tools.js');
const COVERAGE_INSTRUMENTED =
  process.execArgv.includes('--experimental-test-coverage') || process.env.NODE_V8_COVERAGE !== undefined;
const NODE_COVERAGE_RUNTIME_SUPPORTED = Number(process.versions.node.split('.')[0]) === 22;

// IMPL-05 (docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-01).
// The nested `npm run test:coverage` that runCoveragePackageCommand launches carries no bound of
// its own, and a `node:test` test-level `timeout` cannot supply one: the runner enforces its
// timeout with a timer on the very event loop a synchronous spawn blocks. Measured on Node
// v22.22.3 — two tests under an identical { timeout: 500 }, the one whose body is a synchronous
// spawn passed at 5,082 ms with the bound never firing, while the one that awaited a timer failed
// at 503 ms with testTimeoutFailure. So the bound has to be the spawn's own, and it is this.
//
// Sized for headroom, not for speed. The only unloaded measurement available is 119 s for the
// whole outer suite including two nested invocations; under contention a nested run was directly
// observed still going at 3 m 36 s. Five minutes per spawn therefore sits well clear of the loaded
// worst case, so ordinary contention never trips it. Its only job is to turn an unbounded wait
// (measured once at 57 minutes, with no output and no diagnostic) into a named failure. The
// coverage-package test makes two bounded calls, so its own worst case is twice this value, which
// still lands inside the `timeout 900 npm run test` wrapper the documented gate block publishes.
const COVERAGE_PACKAGE_BUDGET_MS = 300000;

// `detached: true` puts the spawned child in its own process group so the whole tree can be
// signalled by pgid. Process groups are POSIX; Windows has none to signal, so there the bound
// degrades to spawnSync's own kill of the direct child, and a surviving grandchild is a stated
// limit rather than a silent one.
const GROUP_SIGNALS_SUPPORTED = process.platform !== 'win32';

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

test('the Node executable-quality ratchet accepts the current hash-prefixed test-count line', () => {
  const currentNodeOutput = fs.readFileSync(FIXTURE, 'utf8').replaceAll('ℹ ', '# ');
  const report = parseCoverageReport(currentNodeOutput);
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

// IMPL-19: the inventory root widened from tools/ to design-prototype/, so a .js under
// templates/ (proto-tools.js was the live instance CR IV-03 named) no longer escapes the
// ratchet. The exclusion list itself did not need new tools/-prefixed entries — the match
// became depth-agnostic instead, which is what keeps it correct for both the real root
// (design-prototype/) and the flat fixture tree test/refresh/executable-inventory.test.js
// already builds to stand in for "a tools-shaped root" on its own.

function fixtureToolsTemplatesTree(t, extraFiles = []) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'inventory-widen-test-'));
  t.after(() => fs.rmSync(root, { force: true, recursive: true }));
  const write = relative => {
    const file = path.join(root, ...relative.split('/'));
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, "'use strict';\n");
  };
  write('tools/build-changelog.js');
  write('tools/quality/check-node-coverage.js');
  write('tools/eslint.config.js');
  write('tools/node_modules/dependency/index.js');
  write('tools/test/deep/skipped.test.js');
  extraFiles.forEach(write);
  return root;
}

test('the shipped baseline floors every executable file in the live design-prototype tree, tools and templates alike', () => {
  const inventory = listExecutableInventory(INVENTORY_ROOT);
  assert.ok(inventory.includes('tools/refresh.js'), 'files under tools/ keep their inventory path');
  assert.ok(inventory.includes('templates/proto-comments.js'), 'the already-floored templates file stays reachable');
  assert.ok(inventory.includes('templates/proto-tools.js'), 'the widened root must reach the file IV-03 named');
  assert.ok(!inventory.some(file => file.endsWith('/eslint.config.js')), 'lint configuration stays excluded');
  assert.ok(
    inventory.every(file => !file.startsWith('tools/test/') && !file.startsWith('tools/node_modules/')),
    'test and dependency trees stay excluded one level deeper too'
  );
  const shipped = JSON.parse(
    fs.readFileSync(path.join(TOOLS_ROOT, 'quality', 'executable-quality-baseline.json'), 'utf8')
  );
  assertInventoryFloored(shipped, inventory);
});

test('a scratch .js dropped into a templates-shaped subtree fails with INVENTORY_UNFLOORED', t => {
  const root = fixtureToolsTemplatesTree(t, ['templates/scratch.js']);
  const inventory = listExecutableInventory(root);
  assert.deepEqual(inventory, [
    'templates/scratch.js',
    'tools/build-changelog.js',
    'tools/quality/check-node-coverage.js',
  ]);

  const floors = { branches: 0, functions: 0, lines: 0 };
  assert.throws(
    () =>
      assertInventoryFloored(
        {
          schema: 'design-prototype/executable-quality-baseline/v1',
          node: { required_files: { 'build-changelog.js': floors, 'check-node-coverage.js': floors } },
        },
        inventory
      ),
    error =>
      error instanceof ExecutableQualityError &&
      error.code === 'INVENTORY_UNFLOORED' &&
      /templates\/scratch\.js/.test(error.message)
  );
});

test('removing a required_files entry for a file still on disk fails with INVENTORY_UNFLOORED', () => {
  const shipped = JSON.parse(
    fs.readFileSync(path.join(TOOLS_ROOT, 'quality', 'executable-quality-baseline.json'), 'utf8')
  );
  const requiredFiles = { ...shipped.node.required_files };
  delete requiredFiles['render.js'];
  const mutated = { ...shipped, node: { ...shipped.node, required_files: requiredFiles } };

  assert.throws(
    () => assertInventoryFloored(mutated, listExecutableInventory(INVENTORY_ROOT)),
    error =>
      error instanceof ExecutableQualityError &&
      error.code === 'INVENTORY_UNFLOORED' &&
      error.message.includes('tools/render.js')
  );
});

test('the disk walk does not cross a symlink even when it points at a directory full of .js files', t => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'inventory-symlink-test-'));
  t.after(() => fs.rmSync(root, { force: true, recursive: true }));
  const outside = fs.mkdtempSync(path.join(os.tmpdir(), 'inventory-symlink-outside-'));
  t.after(() => fs.rmSync(outside, { force: true, recursive: true }));
  fs.writeFileSync(path.join(outside, 'unratcheted.js'), "'use strict';\n");
  fs.writeFileSync(path.join(root, 'kept.js'), "'use strict';\n");
  fs.symlinkSync(outside, path.join(root, 'references'), 'dir');

  assert.deepEqual(listExecutableInventory(root), ['kept.js']);
});

// proto-tools.js is a browser-only panel script (window/document/location at load time),
// so getting it "measurable" for the widened ratchet needs the same kind of minimal vm
// harness test/comments/config-contract.test.js already runs for its sibling
// proto-comments.js — a real `init()` call under a DOM stub too small to build the
// panel's actual markup, standing in for it just enough that nothing throws.
function stubElement() {
  return {
    className: '',
    classList: { toggle() {}, contains: () => false },
    dataset: {},
    innerHTML: '',
    appendChild(child) {
      return child;
    },
    querySelector: () => stubElement(),
    querySelectorAll: () => [],
    setAttribute() {},
  };
}

function loadProtoTools({ search, store = {} }) {
  const body = stubElement();
  const document = {
    body,
    createElement: () => stubElement(),
    querySelector: () => null,
    querySelectorAll: () => [],
  };
  const localStorage = {
    getItem: key => (Object.prototype.hasOwnProperty.call(store, key) ? store[key] : null),
    setItem: (key, value) => {
      store[key] = value;
    },
  };
  const location = { href: `https://example.test/prototype/index.html${search}`, protocol: 'https:', search };
  const context = { URLSearchParams, console, document, localStorage, location, window: {} };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(PROTO_TOOLS_PATH, 'utf8'), context, { filename: PROTO_TOOLS_PATH });
  return { body, protoTools: context.window.protoTools };
}

test('proto-tools.js applies a URL-overridden switch and export mode without a real DOM', () => {
  const { body, protoTools } = loadProtoTools({ search: '?density=b&nopanel=1&q=shoes' });
  protoTools.init({
    switches: [
      {
        key: 'density',
        label: 'Card view',
        default: 'a',
        options: [
          ['a', 'Detailed'],
          ['b', 'Compact'],
        ],
      },
    ],
  });

  assert.equal(body.dataset.density, 'b', 'a URL parameter must win over the switch default');
  assert.equal(body.dataset.export, '1', '?nopanel=1 must flip export mode on');
  assert.equal(protoTools.carryQS(['q', 'absent']), '?q=shoes', 'carryQS keeps only present carried keys');
});

test('proto-tools.js keeps a persisted switch value through a full, non-export panel build', () => {
  const { body, protoTools } = loadProtoTools({ search: '', store: { 'proto:auth': 'in' } });
  protoTools.init({
    title: 'Prototype · settings',
    switches: [
      {
        key: 'auth',
        label: 'Account',
        persist: true,
        default: 'out',
        options: [
          ['out', 'Guest'],
          ['in', 'Member'],
        ],
      },
      {
        key: 'density',
        label: 'Card view',
        default: 'a',
        options: [
          ['a', 'Detailed'],
          ['b', 'Compact'],
        ],
      },
    ],
  });

  assert.equal(body.dataset.auth, 'in', 'a value already in localStorage must survive over the default');
  assert.equal(body.dataset.density, 'a', 'a switch without a persisted value falls back to its default');
  assert.equal(body.dataset.export, undefined, 'a non-export build must not set export mode');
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

function processIsAlive(pid) {
  try {
    process.kill(pid, 0);
    return true;
  } catch (error) {
    // EPERM means a process we may not signal — still very much alive.
    return error.code !== 'ESRCH';
  }
}

// spawnSync's `timeout` kills the DIRECT CHILD ONLY. Measured on Node v22.22.3: it returns rather
// than throws (error.code 'ETIMEDOUT', status null, signal 'SIGTERM'), and against the real chain
// it left `node --experimental-test-coverage --test` alive with PPID 1 — the exact process found
// idle in the 57-minute tree. A bare timeout converts a hang into a leak, so the group kill below
// is what actually reaps the tree. spawnSync's own SIGTERM arriving first is load-bearing rather
// than politeness: it gives the direct child a chance to take its own children down before the
// group is killed outright.
//
// This runs on EVERY exit path, not only on expiry: `detached: true` removes the child from the
// terminal's process group, so a Ctrl-C during the suite would otherwise orphan it. After a clean
// exit the group is already gone and the kill throws exactly ESRCH, which is swallowed; anything
// else is a real failure and propagates. Returns whether the group was actually signalled.
function killCoverageProcessGroup(pid) {
  if (!GROUP_SIGNALS_SUPPORTED) return false;
  // A pid of 0 — or this process's own — would signal the test runner's own group.
  if (!Number.isInteger(pid) || pid <= 0 || pid === process.pid) return false;
  try {
    process.kill(-pid, 'SIGKILL');
  } catch (error) {
    if (error.code !== 'ESRCH') throw error;
  }
  return true;
}

// `overrides` follows quality/run-node-coverage.js::run — an injection seam so the bound itself is
// testable without paying for the real two-minute nested suite. The two production call sites keep
// their existing signature.
function runCoveragePackageCommand(args = [], overrides = {}) {
  const command = overrides.command ?? (process.platform === 'win32' ? 'npm.cmd' : 'npm');
  const commandArgs = [...(overrides.args ?? ['--prefix', TOOLS_ROOT, 'run', 'test:coverage'])];
  const budget = overrides.timeout ?? COVERAGE_PACKAGE_BUDGET_MS;
  const environment = { ...process.env };
  // A package command needs a new test process, not the outer test worker context.
  delete environment.NODE_TEST_CONTEXT;
  if (args.length > 0) commandArgs.push('--', ...args);
  const result = spawnSync(command, commandArgs, {
    cwd: REPOSITORY_ROOT,
    detached: true,
    encoding: 'utf8',
    env: environment,
    timeout: budget,
  });
  const groupKilled = killCoverageProcessGroup(result.pid);
  if (result.error && result.error.code === 'ETIMEDOUT') {
    assert.fail(
      `the nested coverage command exceeded its ${budget} ms budget and was stopped. ` +
        (groupKilled
          ? `spawnSync's SIGTERM reaches only the direct child, so its process group (${result.pid}) was killed outright.`
          : 'No process group signal is available on this platform, so a grandchild may have survived.') +
        ' The design-prototype-node-coverage-* temporary directory that run created is NOT cleaned' +
        ' up on this path and is left on disk for inspection.'
    );
  }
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
    nodeVersion: '22.0.0',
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

test('the Node coverage wrapper rejects an unsupported runtime before evidence allocation or child spawn', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-runtime-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  for (const version of ['21.9.0', '26.1.0']) {
    const evidenceFile = path.join(directory, `${version}.log`);
    let spawned = false;

    assert.throws(
      () =>
        runNodeCoverage(['--evidence-file', evidenceFile], {
          root: TOOLS_ROOT,
          nodeVersion: version,
          spawnSync: () => {
            spawned = true;
            return { status: 0 };
          },
        }),
      error =>
        error instanceof NodeCoverageEvidenceError &&
        error.code === 'NODE_COVERAGE_RUNTIME_UNSUPPORTED' &&
        new RegExp(`requires Node\\.js 22; received ${version.replaceAll('.', '\\.')}`).test(error.message)
    );

    assert.equal(spawned, false);
    assert.equal(fs.existsSync(evidenceFile), false);
  }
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
    nodeVersion: '22.0.0',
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
        nodeVersion: '22.0.0',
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
        nodeVersion: '22.0.0',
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
          nodeVersion: '22.0.0',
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
      nodeVersion: '22.0.0',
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

// IMPL-30 (docs/audits/code-review-report-v11.md#CR-74). Before this the nested
// `node --experimental-test-coverage --test` spawn carried no timeout, no maxBuffer, and no
// ETIMEDOUT handling anywhere in run() — it once hung silently for 57 minutes with no output and
// no diagnostic. These four cases drive that spawn through its injection seam; none starts a real
// nested coverage run.
test('the Node coverage wrapper spawns the nested run detached with an explicit timeout and maxBuffer', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-spawn-options-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const evidenceFile = path.join(directory, 'coverage.log');
  const childStdout = passingCoverageTranscript();
  let spawnOptions;

  runNodeCoverage(['--evidence-file', evidenceFile], {
    root: TOOLS_ROOT,
    nodeVersion: '22.0.0',
    spawnSync: (command, args, options) => {
      spawnOptions = options;
      return { status: 0, stderr: Buffer.alloc(0), stdout: childStdout };
    },
    stdout: { write: () => {} },
  });

  assert.equal(spawnOptions.detached, true);
  assert.equal(spawnOptions.timeout, COVERAGE_CHILD_TIMEOUT_MS);
  assert.equal(spawnOptions.maxBuffer, COVERAGE_CHILD_MAX_BUFFER_BYTES);
});

test('the Node coverage wrapper fails by name and reaps the process group when the nested run times out', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-timeout-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const evidenceFile = path.join(directory, 'coverage.log');
  const childStdout = Buffer.from('partial coverage output\n', 'utf8');
  const childStderr = Buffer.from('partial stderr\n', 'utf8');
  const killCalls = [];
  const fakePid = 987654;
  // spawnSync's own timeout returns rather than throws (measured on Node v22.22.3): error.code
  // 'ETIMEDOUT', status null, signal 'SIGTERM'.
  const timeoutError = Object.assign(new Error('spawnSync ETIMEDOUT'), { code: 'ETIMEDOUT' });
  const errors = [];

  assert.throws(
    () =>
      runNodeCoverage(['--evidence-file', evidenceFile], {
        root: TOOLS_ROOT,
        nodeVersion: '22.0.0',
        spawnSync: () => ({
          pid: fakePid,
          error: timeoutError,
          status: null,
          stdout: childStdout,
          stderr: childStderr,
        }),
        processKill: (pid, signal) => killCalls.push([pid, signal]),
        stdout: { write: () => assert.fail('a timed-out run must not print a success receipt') },
        stderr: { write: value => errors.push(Buffer.from(value)) },
      }),
    error =>
      error instanceof NodeCoverageEvidenceError &&
      error.code === 'COVERAGE_CHILD_TIMEOUT' &&
      error.message.includes(`${COVERAGE_CHILD_TIMEOUT_MS} ms budget`) &&
      error.message.includes('process group'),
    'expiry must fail with a named budget and a named group signal, never a bare spawnSync ETIMEDOUT'
  );

  const transcript = Buffer.concat([childStdout, childStderr]);
  assert.deepEqual(fs.readFileSync(evidenceFile), transcript, 'evidence must still be persisted on the timeout path');
  if (GROUP_SIGNALS_SUPPORTED) {
    assert.deepEqual(killCalls, [[-fakePid, 'SIGKILL']]);
  } else {
    assert.deepEqual(killCalls, []);
  }
  const diagnostic = Buffer.concat(errors).toString('utf8');
  assert.match(diagnostic, /Node coverage failed \(evidence sha256:/);
});

test('the timeout group signal is refused for an invalid pid and swallows an already-gone group', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-timeout-guard-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));

  // A non-integer/non-positive pid: the guard refuses to signal at all, matching
  // killCoverageProcessGroup's own refusal.
  {
    const evidenceFile = path.join(directory, 'invalid-pid.log');
    const timeoutError = Object.assign(new Error('spawnSync ETIMEDOUT'), { code: 'ETIMEDOUT' });
    const killCalls = [];
    assert.throws(
      () =>
        runNodeCoverage(['--evidence-file', evidenceFile], {
          root: TOOLS_ROOT,
          nodeVersion: '22.0.0',
          spawnSync: () => ({
            pid: 0,
            error: timeoutError,
            status: null,
            stdout: Buffer.alloc(0),
            stderr: Buffer.alloc(0),
          }),
          processKill: (pid, signal) => killCalls.push([pid, signal]),
          stderr: { write: () => {} },
        }),
      error => error instanceof NodeCoverageEvidenceError && error.code === 'COVERAGE_CHILD_TIMEOUT'
    );
    assert.deepEqual(killCalls, []);
  }

  // An already-exited group throws ESRCH, which is swallowed rather than propagated — the wrapper
  // still reports the named timeout failure rather than an unrelated ESRCH.
  if (GROUP_SIGNALS_SUPPORTED) {
    const evidenceFile = path.join(directory, 'esrch.log');
    const timeoutError = Object.assign(new Error('spawnSync ETIMEDOUT'), { code: 'ETIMEDOUT' });
    const esrch = Object.assign(new Error('No such process'), { code: 'ESRCH' });
    assert.throws(
      () =>
        runNodeCoverage(['--evidence-file', evidenceFile], {
          root: TOOLS_ROOT,
          nodeVersion: '22.0.0',
          spawnSync: () => ({
            pid: 987655,
            error: timeoutError,
            status: null,
            stdout: Buffer.alloc(0),
            stderr: Buffer.alloc(0),
          }),
          processKill: () => {
            throw esrch;
          },
          stderr: { write: () => {} },
        }),
      error => error instanceof NodeCoverageEvidenceError && error.code === 'COVERAGE_CHILD_TIMEOUT'
    );
  }
});

test('the Node coverage wrapper stays fail-closed on an ENOBUFS child result', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-enobufs-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const evidenceFile = path.join(directory, 'coverage.log');
  const childStdout = Buffer.from('x'.repeat(200), 'utf8');
  // Measured shape of an over-buffer spawnSync result: status null, error coded ENOBUFS.
  const enobufs = Object.assign(new Error('spawnSync ENOBUFS'), { code: 'ENOBUFS' });
  const errors = [];

  assert.throws(
    () =>
      runNodeCoverage(['--evidence-file', evidenceFile], {
        root: TOOLS_ROOT,
        nodeVersion: '22.0.0',
        spawnSync: () => ({ pid: 111, error: enobufs, status: null, stdout: childStdout, stderr: Buffer.alloc(0) }),
        stdout: { write: () => assert.fail('an ENOBUFS run must not print a success receipt') },
        stderr: { write: value => errors.push(Buffer.from(value)) },
      }),
    error => error === enobufs
  );

  assert.deepEqual(fs.readFileSync(evidenceFile), childStdout);
  const diagnostic = Buffer.concat(errors).toString('utf8');
  assert.match(diagnostic, /Node coverage failed \(evidence sha256:/);
});

// This options object deliberately carries no test-level `timeout` any more. It used to declare
// { timeout: 120000 }, which the runtime could never enforce: the body is a synchronous spawn and
// node:test schedules its timeout on the event loop that spawn blocks. A declared bound the
// runtime cannot enforce is worse than none, because it reads as a bound in review.
// COVERAGE_PACKAGE_BUDGET_MS, applied by runCoveragePackageCommand to each spawn, is the real one.
test(
  'the local coverage package command emits independently verifiable explicit and default receipts',
  { skip: COVERAGE_INSTRUMENTED || !NODE_COVERAGE_RUNTIME_SUPPORTED },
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

// The bound above is only worth having if it reaches the whole tree, so drive the same helper
// through its injection seam with a cheap sleeping command and a sub-second budget rather than the
// real two-minute nested suite. The grandchild's pid is captured with `$!` — the background job's
// pid, expanded in the parent shell. `$$` inside `( … )` expands to that same parent shell, whose
// pid spawnSync's own SIGTERM already kills, so a `$$` here would make the survivor assertion pass
// with no group kill happening at all.
test(
  'the nested coverage bound fails by name and takes the whole process group with it',
  { skip: !GROUP_SIGNALS_SUPPORTED },
  async t => {
    const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'node-coverage-budget-test-'));
    t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
    const pidFile = path.join(directory, 'grandchild.pid');
    const startedFile = path.join(directory, 'grandchild.started');
    // Two deliberate shell details, both so the direct child has exactly ONE descendant that the
    // cleanup hook below can reach by pid: `exec` replaces the subshell with `sleep`, so `$!` names
    // the long-lived process itself rather than a parent that forks it; and `wait` is a builtin, so
    // the outer shell adds no foreground child of its own. Either omission leaves a survivor that
    // no assertion names and no hook kills — the very leak this test exists to catch.
    const script = `( echo up > ${startedFile}; exec sleep 30 ) & echo $! > ${pidFile}; wait`;

    assert.throws(
      () => runCoveragePackageCommand([], { command: 'sh', args: ['-c', script], timeout: 500 }),
      error =>
        error instanceof assert.AssertionError &&
        error.message.includes('500 ms budget') &&
        error.message.includes('process group'),
      'expiry must fail with a named budget and a named group kill, never a bare spawnSync ETIMEDOUT'
    );

    const grandchild = Number(fs.readFileSync(pidFile, 'utf8').trim());
    assert.ok(Number.isInteger(grandchild) && grandchild > 0, `no grandchild pid was recorded: ${grandchild}`);
    // Without this the survivor assertion is vacuous: a grandchild that never ran is also ESRCH.
    assert.equal(fs.existsSync(startedFile), true, 'the grandchild must actually have run');
    t.after(() => {
      if (processIsAlive(grandchild)) process.kill(grandchild, 'SIGKILL');
    });

    // SIGKILL delivery and the reparented reap are asynchronous, so poll instead of assuming.
    const deadline = Date.now() + 3000;
    while (Date.now() < deadline && processIsAlive(grandchild)) {
      await new Promise(resolve => setTimeout(resolve, 25));
    }
    assert.throws(
      () => process.kill(grandchild, 0),
      error => error.code === 'ESRCH',
      `grandchild ${grandchild} outlived the bound: spawnSync's timeout kills only the direct child`
    );
  }
);
