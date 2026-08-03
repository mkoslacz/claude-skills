'use strict';

// Smoke-level seams for the refresh.js orchestrator: argument parsing, the
// declared-preview command contract, and artifact fingerprinting. The goal is
// behavioral pins on the pure seams plus coverage visibility for a module no
// other test loads; the spawn-driven orchestration stays out of scope here.

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  RefreshError,
  parseArgs,
  declaredPreviewCommand,
  fingerprint,
  fingerprintPreviews,
} = require('../../refresh.js');

const PROTOTYPE_ROOT = path.resolve(__dirname, '..', '..', '..');
const DEFAULT_TIMEOUT_MS = 5 * 60 * 1000;

function sha256(value) {
  return crypto.createHash('sha256').update(value).digest('hex');
}

test('refresh argument parsing accepts the documented flags and rejects the rest', () => {
  assert.deepEqual(parseArgs([]), { fast: false, only: null });
  assert.deepEqual(parseArgs(['--fast', '--only', 'usecases']), { fast: true, only: 'usecases' });
  assert.deepEqual(parseArgs(['--help']), { help: true });
  assert.deepEqual(parseArgs(['-h']), { help: true });
  assert.throws(
    () => parseArgs(['--wat']),
    error => error instanceof RefreshError && /unknown option: --wat/.test(error.message)
  );
  assert.throws(
    () => parseArgs(['--only', 'everything']),
    error => error instanceof RefreshError && /changelog, usecases, previews, fig/.test(error.message)
  );
});

test('a declared preview command maps onto a spawn plan with a bounded timeout', () => {
  assert.equal(declaredPreviewCommand(null), null);
  assert.equal(declaredPreviewCommand({}), null);
  assert.equal(declaredPreviewCommand({ refresh: {} }), null);
  assert.deepEqual(
    declaredPreviewCommand({ refresh: { previews: { command: ['node', 'tools/capture.js'], timeoutMs: 2500 } } }),
    { command: 'node', args: ['tools/capture.js'], cwd: PROTOTYPE_ROOT, timeoutMs: 2500 }
  );
  assert.equal(
    declaredPreviewCommand({ refresh: { previews: { command: ['npx', 'render'] } } }).timeoutMs,
    DEFAULT_TIMEOUT_MS
  );
});

test('a malformed preview declaration fails loudly instead of spawning something else', () => {
  const declared = previews => () => declaredPreviewCommand({ refresh: { previews } });
  assert.throws(
    declared('yes'),
    error => error instanceof RefreshError && /refresh\.previews must be an object/.test(error.message)
  );
  assert.throws(
    declared({ command: [] }),
    error => error instanceof RefreshError && /non-empty array/.test(error.message)
  );
  assert.throws(
    declared({ command: ['node', 7] }),
    error => error instanceof RefreshError && /non-empty array/.test(error.message)
  );
  assert.throws(
    declared({ command: ['node', 'x.js'], timeoutMs: 0 }),
    error => error instanceof RefreshError && /positive number of milliseconds/.test(error.message)
  );
  assert.throws(
    declared({ command: ['node', 'x.js'], timeoutMs: 'soon' }),
    error => error instanceof RefreshError && /positive number of milliseconds/.test(error.message)
  );
});

test('artifact fingerprints distinguish missing, file, and directory states', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-fingerprint-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));

  assert.equal(fingerprint(path.join(directory, 'absent')), 'missing');

  const file = path.join(directory, 'artifact.json');
  fs.writeFileSync(file, 'alpha');
  assert.equal(fingerprint(file), `file:${sha256('alpha')}`);
  fs.writeFileSync(file, 'beta');
  assert.equal(fingerprint(file), `file:${sha256('beta')}`);

  const tree = name => {
    const root = path.join(directory, name);
    fs.mkdirSync(path.join(root, 'nested'), { recursive: true });
    fs.writeFileSync(path.join(root, 'a.txt'), 'one');
    fs.writeFileSync(path.join(root, 'nested', 'b.txt'), 'two');
    return root;
  };
  const first = tree('first');
  const twin = tree('twin');
  const directoryPrint = fingerprint(first);
  assert.match(directoryPrint, /^dir:[0-9a-f]{64}$/);
  assert.equal(fingerprint(twin), directoryPrint);
  fs.writeFileSync(path.join(twin, 'nested', 'b.txt'), 'changed');
  assert.notEqual(fingerprint(twin), directoryPrint);
});

test('the hub-preview fingerprint is a stable digest over the prototype root', () => {
  const print = fingerprintPreviews();
  assert.match(print, /^[0-9a-f]{64}$/);
  assert.equal(fingerprintPreviews(), print);
});
