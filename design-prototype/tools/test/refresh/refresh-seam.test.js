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
  describeCommand,
  fingerprint,
  fingerprintPreviews,
  packagePreviewCommand,
  refreshPreviews,
} = require('../../refresh.js');

const PROTOTYPE_ROOT = path.resolve(__dirname, '..', '..', '..');
const DEFAULT_TIMEOUT_MS = 5 * 60 * 1000;
// Any file that really exists inside the prototype root works as the declared
// script; nothing here ever spawns it.
const CONTAINED_SCRIPT = 'tools/refresh.js';
const CONTAINED_SCRIPT_PATH = path.join(PROTOTYPE_ROOT, 'tools', 'refresh.js');

function sha256(value) {
  return crypto.createHash('sha256').update(value).digest('hex');
}

function declared(previews) {
  return () => declaredPreviewCommand({ refresh: { previews } });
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
    declaredPreviewCommand({
      refresh: { previews: { command: ['node', CONTAINED_SCRIPT, '--help'], timeoutMs: 2500 } },
    }),
    { command: process.execPath, args: [CONTAINED_SCRIPT_PATH, '--help'], cwd: PROTOTYPE_ROOT, timeoutMs: 2500 }
  );
  assert.equal(
    declaredPreviewCommand({ refresh: { previews: { command: ['node', CONTAINED_SCRIPT] } } }).timeoutMs,
    DEFAULT_TIMEOUT_MS
  );
});

// The invariant: a value read out of a prototype manifest is data, never an
// instruction, so the manifest may never decide which program is executed. The
// class is every way a declaration can name a program — an absolute path, a PATH
// lookup, an interpreter that only looks like the declaration tag — not just the
// /bin/sh the audit happened to probe.
test('a prototype manifest can never name the program that runs', () => {
  const foreign = [
    ['/bin/sh', '-c', 'id -un > ARBITRARY_CODE_RAN.txt'],
    ['/usr/bin/env', 'sh'],
    ['sh', '-c', 'id'],
    ['bash', '-c', 'id'],
    ['curl', 'https://example.invalid'],
    ['npx', 'render'],
    ['npm', 'run', 'refresh:previews'],
    ['python3', 'capture.py'],
    ['./tools/capture-previews.sh'],
    ['/usr/local/bin/node', CONTAINED_SCRIPT],
    ['nodejs', CONTAINED_SCRIPT],
    ['Node', CONTAINED_SCRIPT],
    ['NODE', CONTAINED_SCRIPT],
    ['node.exe', CONTAINED_SCRIPT],
    ['node ', CONTAINED_SCRIPT],
    ['tools/capture-previews.js'],
  ];
  for (const command of foreign) {
    assert.throws(
      declared({ command }),
      error =>
        error instanceof RefreshError &&
        /command\[0\] must be exactly "node"/.test(error.message) &&
        error.message.includes(JSON.stringify(command[0])),
      'a manifest declaring ' + JSON.stringify(command) + ' must be refused'
    );
  }
  // The one accepted form never carries the manifest's own string into the plan.
  const plan = declaredPreviewCommand({ refresh: { previews: { command: ['node', CONTAINED_SCRIPT] } } });
  assert.equal(plan.command, process.execPath);
  assert.equal(path.isAbsolute(plan.command), true);

  // Arguments may still come from the manifest, and they stay arguments: the
  // resolved script is always argv[1], and node stops parsing its own options at
  // the first non-option argument, so a trailing -e is data for the script.
  const withArgs = declaredPreviewCommand({
    refresh: { previews: { command: ['node', CONTAINED_SCRIPT, '-e', "console.log('x')"] } },
  });
  assert.equal(withArgs.args[0], CONTAINED_SCRIPT_PATH);
  assert.deepEqual(withArgs.args.slice(1), ['-e', "console.log('x')"]);
});

test('a declared preview script must be a contained script, not a node option or an outside path', () => {
  const refused = [
    [['node'], /must name a script after "node"/],
    [['node', '-e', 'require("child_process").execSync("id")'], /not the option -e/],
    [['node', '--eval=1'], /not the option --eval=1/],
    [['node', '-r', 'tools/preload.js'], /not the option -r/],
    [['node', '--experimental-loader'], /not the option --experimental-loader/],
    [['node', '/etc/passwd'], /must be relative to the prototype root/],
    [['node', '../capture.js'], /must not contain traversal components/],
    [['node', 'tools/../../capture.js'], /must not contain traversal components/],
    [['node', 'tools\\capture.js'], /must be relative to the prototype root/],
    [['node', 'tools/absent-capture.js'], /names no file inside the prototype root/],
    [['node', 'tools'], /names no file inside the prototype root/],
  ];
  for (const [command, pattern] of refused) {
    assert.throws(
      declared({ command }),
      pattern,
      'a manifest declaring ' + JSON.stringify(command) + ' must be refused'
    );
  }
});

test('a malformed preview declaration fails loudly instead of spawning something else', () => {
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
    declared({ command: ['node', CONTAINED_SCRIPT], timeoutMs: 0 }),
    error => error instanceof RefreshError && /positive number of milliseconds/.test(error.message)
  );
  assert.throws(
    declared({ command: ['node', CONTAINED_SCRIPT], timeoutMs: 'soon' }),
    error => error instanceof RefreshError && /positive number of milliseconds/.test(error.message)
  );
});

test('the previews summary names the command it ran', async () => {
  const summary = {};
  const calls = [];
  const run = (...args) => {
    calls.push(args);
    return Promise.resolve();
  };
  const manifest = {
    manifest: { refresh: { previews: { command: ['node', CONTAINED_SCRIPT, '--help'], timeoutMs: 1000 } } },
  };
  await refreshPreviews({ fast: false, only: 'previews' }, summary, manifest, run);
  assert.deepEqual(calls, [
    ['hub preview generator', process.execPath, [CONTAINED_SCRIPT_PATH, '--help'], 1000, PROTOTYPE_ROOT],
  ]);
  assert.equal(summary.previews.status, 'unchanged');
  assert.equal(summary.previews.detail, `ran ${process.execPath} ${CONTAINED_SCRIPT_PATH} --help`);
  assert.equal(describeCommand({ command: 'npm', args: ['run', 'refresh:previews'] }), 'npm run refresh:previews');
});

test('previews fall through to the packaged npm script, and every skip keeps its own reason', async () => {
  const mustNotSpawn = () => {
    throw new Error('no command may be spawned on this path');
  };
  const skipped = async (options, manifest) => {
    const summary = {};
    await refreshPreviews(options, summary, manifest, mustNotSpawn);
    return summary.previews;
  };
  assert.deepEqual(await skipped({ fast: false, only: 'fig' }, null), {
    status: 'skipped',
    reason: 'not selected by --only',
  });
  assert.deepEqual(await skipped({ fast: true, only: null }, null), {
    status: 'skipped',
    reason: '--fast skips browser work',
  });
  // The same skip taken with the real spawn seam left in place: --fast must decide
  // before anything can be launched, so the production default is safe to exercise.
  const production = {};
  await refreshPreviews({ fast: true, only: 'previews' }, production, null);
  assert.deepEqual(production.previews, { status: 'skipped', reason: '--fast skips browser work' });
  // No refresh.previews in the manifest: the packaged lookup decides, and this
  // repository declares no refresh:previews script anywhere.
  assert.equal(packagePreviewCommand(), null);
  assert.deepEqual(await skipped({ fast: false, only: 'previews' }, { manifest: { rows: [] } }), {
    status: 'skipped',
    reason: 'no preview command configured',
  });
});

test('the packaged preview lookup plans npm from the prototype root or from tools/', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-package-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const write = (name, manifest) => {
    const target = path.join(directory, name);
    fs.mkdirSync(target, { recursive: true });
    if (manifest) fs.writeFileSync(path.join(target, 'package.json'), JSON.stringify(manifest));
    return target;
  };
  const withScript = { name: 'p', scripts: { 'refresh:previews': 'node tools/capture-previews.js' } };
  const root = write('root', withScript);
  const bare = write('bare', { name: 'p' });
  const tools = write('tools', withScript);
  const absent = write('absent', null);

  assert.deepEqual(packagePreviewCommand([root, tools]), {
    command: 'npm',
    args: ['run', 'refresh:previews'],
    cwd: PROTOTYPE_ROOT,
    timeoutMs: DEFAULT_TIMEOUT_MS,
  });
  assert.deepEqual(packagePreviewCommand([bare, tools]), {
    command: 'npm',
    args: ['--prefix', tools, 'run', 'refresh:previews'],
    cwd: PROTOTYPE_ROOT,
    timeoutMs: DEFAULT_TIMEOUT_MS,
  });
  assert.deepEqual(packagePreviewCommand([absent, tools]), {
    command: 'npm',
    args: ['--prefix', tools, 'run', 'refresh:previews'],
    cwd: PROTOTYPE_ROOT,
    timeoutMs: DEFAULT_TIMEOUT_MS,
  });
  assert.equal(packagePreviewCommand([bare, absent]), null);

  // An unreadable package.json is a configuration fault, not a directory to skip.
  const broken = write('broken', null);
  fs.writeFileSync(path.join(broken, 'package.json'), '{ not json');
  assert.throws(
    () => packagePreviewCommand([broken]),
    error => error instanceof RefreshError && /could not parse/.test(error.message)
  );
});

test('artifact fingerprints distinguish missing, file, and directory states', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-fingerprint-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));

  assert.equal(fingerprint(path.join(directory, 'absent')), 'missing');
  // Neither a regular file nor a directory: described by stat, never read.
  assert.match(fingerprint(os.devNull), /^other:\d+:\d+(\.\d+)?$/);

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
