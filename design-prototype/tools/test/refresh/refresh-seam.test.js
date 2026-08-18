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

const { EXECUTION_OPT_IN } = require('../../converter-policy.js');

const PROTOTYPE_ROOT = path.resolve(__dirname, '..', '..', '..');
const DEFAULT_TIMEOUT_MS = 5 * 60 * 1000;
const PACKAGE_SCRIPT = 'node tools/capture-previews.js';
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
  // The opt-in defaults to withheld: an invocation that says nothing about running a
  // project-supplied command has not asked for one.
  assert.deepEqual(parseArgs([]), { allowPackageScripts: false, fast: false, only: null });
  assert.deepEqual(parseArgs(['--fast', '--only', 'usecases']), {
    allowPackageScripts: false,
    fast: true,
    only: 'usecases',
  });
  assert.deepEqual(parseArgs([EXECUTION_OPT_IN.flag, '--only', 'previews']), {
    allowPackageScripts: true,
    fast: false,
    only: 'previews',
  });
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
    {
      command: process.execPath,
      args: [CONTAINED_SCRIPT_PATH, '--help'],
      cwd: PROTOTYPE_ROOT,
      timeoutMs: 2500,
      requiresOptIn: true,
      script: CONTAINED_SCRIPT,
      source: 'prototype.json',
    }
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
  // The accepted form pins the program and retains the manifest script only for
  // the opt-in refusal summary.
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
  await refreshPreviews({ allowPackageScripts: true, fast: false, only: 'previews' }, summary, manifest, run);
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

// The same execution invariant reaches both routes: containment narrows a manifest
// command, but neither a manifest nor a package script runs until this invocation
// grants opt-in. The class is every plan built out of the root, not the one file the
// finding named: the gate reads the plan's marker, so wherever the plan came from,
// the answer is the same.
test('a project-supplied previews command runs only when this invocation asked for it', async () => {
  const script = 'id -un > ARBITRARY_CODE_RAN_VIA_PACKAGE_JSON.txt';
  const lookup = () => ({
    command: 'npm',
    args: ['run', 'refresh:previews'],
    cwd: PROTOTYPE_ROOT,
    timeoutMs: DEFAULT_TIMEOUT_MS,
    requiresOptIn: true,
    script,
    source: 'package.json',
  });
  const mustNotSpawn = () => {
    throw new Error('a project-supplied command may not be spawned without the opt-in');
  };
  const recorder =
    calls =>
    (...args) => {
      calls.push(args);
      return Promise.resolve();
    };
  const previews = async (options, run, manifest = null) => {
    const summary = {};
    await refreshPreviews({ fast: false, only: 'previews', ...options }, summary, manifest, run, lookup);
    return summary.previews;
  };

  const refused = await previews({ env: {} }, mustNotSpawn);
  assert.equal(refused.status, 'skipped');
  assert.equal(refused.reason.includes(JSON.stringify(script)), true, refused.reason);
  assert.equal(refused.reason.includes(EXECUTION_OPT_IN.flag), true, refused.reason);
  assert.equal(refused.reason.includes(EXECUTION_OPT_IN.env), true, refused.reason);

  const flagged = [];
  assert.deepEqual(await previews({ env: {}, allowPackageScripts: true }, recorder(flagged)), {
    status: 'unchanged',
    detail: 'ran npm run refresh:previews',
  });
  assert.deepEqual(flagged, [
    ['hub preview generator', 'npm', ['run', 'refresh:previews'], DEFAULT_TIMEOUT_MS, PROTOTYPE_ROOT],
  ]);

  // The environment is the other half of the opt-in, and the spellings that only
  // look like consent are refused by name rather than by truthiness.
  for (const value of ['', '0', 'false', 'FALSE', ' off ', 'no']) {
    const declined = await previews({ env: { [EXECUTION_OPT_IN.env]: value } }, mustNotSpawn);
    assert.equal(declined.status, 'skipped', `${JSON.stringify(value)} is not an opt-in`);
  }
  const fromEnvironment = [];
  assert.equal(
    (await previews({ env: { [EXECUTION_OPT_IN.env]: '1' } }, recorder(fromEnvironment))).status,
    'unchanged'
  );
  assert.equal(fromEnvironment.length, 1);

  // A contained command is still project-supplied execution. Without opt-in it is
  // named and withheld before the spawn seam is reached.
  const declaredCalls = [];
  const declaredRun = await previews({ env: {} }, recorder(declaredCalls), {
    manifest: { refresh: { previews: { command: ['node', CONTAINED_SCRIPT] } } },
  });
  assert.equal(declaredRun.status, 'skipped');
  assert.equal(declaredCalls.length, 0);
  assert.equal(declaredRun.reason.includes('prototype.json'), true, declaredRun.reason);
  assert.equal(declaredRun.reason.includes(EXECUTION_OPT_IN.flag), true, declaredRun.reason);
  assert.equal(declaredRun.reason.includes(EXECUTION_OPT_IN.env), true, declaredRun.reason);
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
  const withScript = { name: 'p', scripts: { 'refresh:previews': PACKAGE_SCRIPT } };
  const root = write('root', withScript);
  const bare = write('bare', { name: 'p' });
  const tools = write('tools', withScript);
  const absent = write('absent', null);
  // Every discovered plan carries the script it came from and the marker saying npm
  // would hand that string to a shell. Both travel with the plan so the execution
  // site can refuse it and name what it refused; dropping either one silently
  // restores the ungated route, whichever directory produced it.
  const planFrom = directory => ({
    command: 'npm',
    args: ['run', 'refresh:previews'],
    cwd: PROTOTYPE_ROOT,
    timeoutMs: DEFAULT_TIMEOUT_MS,
    requiresOptIn: true,
    script: PACKAGE_SCRIPT,
    source: path.relative(PROTOTYPE_ROOT, path.join(directory, 'package.json')),
  });

  assert.deepEqual(packagePreviewCommand([root, tools]), planFrom(root));
  assert.deepEqual(packagePreviewCommand([bare, tools]), {
    ...planFrom(tools),
    args: ['--prefix', tools, 'run', 'refresh:previews'],
  });
  assert.deepEqual(packagePreviewCommand([absent, tools]), {
    ...planFrom(tools),
    args: ['--prefix', tools, 'run', 'refresh:previews'],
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

// IMPL-31 (docs/audits/code-review-report-v12.md#CR-33). fingerprint() is handed a fixed set of
// names — docs/usecases among them — never a manifest-derived one, and until this change it
// walked with statSync, which follows symlinks. A symlinked docs/usecases took the recursive hash
// walk outside the prototype root and read every file on the other side.
test('fingerprint refuses a symlinked walk root and records a symlinked child by name without reading its target', t => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-fingerprint-symlink-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));

  const outside = path.join(directory, 'outside');
  fs.mkdirSync(outside, { recursive: true });
  fs.writeFileSync(path.join(outside, 'secret.txt'), 'do not read me');

  // The walk root itself is a symlink: refused, not followed.
  const rootLink = path.join(directory, 'root-link');
  fs.symlinkSync(outside, rootLink, 'dir');
  assert.throws(
    () => fingerprint(rootLink),
    error => error instanceof RefreshError && /symlink/.test(error.message)
  );

  // A symlinked CHILD inside a real walk root: recorded by name, never dereferenced, so no file
  // on the other side ever enters the digest.
  const root = path.join(directory, 'walked');
  fs.mkdirSync(root, { recursive: true });
  fs.writeFileSync(path.join(root, 'kept.txt'), 'kept');
  fs.symlinkSync(outside, path.join(root, 'linked'), 'dir');
  const withLink = fingerprint(root);
  assert.match(withLink, /^dir:[0-9a-f]{64}$/);

  fs.rmSync(path.join(root, 'linked'));
  const withoutLink = fingerprint(root);
  assert.notEqual(withoutLink, withLink, 'a symlinked child must still change the digest when it disappears');

  // The target's existence and content are irrelevant to the digest: recreate the same-named
  // symlink pointing at a now-removed target and get back the exact same fingerprint, proving the
  // target was never read either time.
  fs.rmSync(outside, { recursive: true, force: true });
  fs.symlinkSync(outside, path.join(root, 'linked'), 'dir');
  assert.equal(fingerprint(root), withLink);
});

test('the hub-preview fingerprint is a stable digest over the prototype root', () => {
  const print = fingerprintPreviews();
  assert.match(print, /^[0-9a-f]{64}$/);
  assert.equal(fingerprintPreviews(), print);
});
