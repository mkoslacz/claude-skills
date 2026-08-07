'use strict';

// End-to-end reproduction of the audit probes behind CR-63: a scratch prototype
// that tries to decide which program `node tools/refresh.js --only previews`
// executes. refresh.js needs only converter-policy.js beside it, so a scratch root
// is two file copies plus the manifest under test — the same shape the audit used
// by hand, run here as a test.
//
// Two files in that root can spell the same capability. prototype.json names a
// script and is contained. package.json names a shell string npm would run, so it
// is gated on the operator instead; the verification round measured that half still
// executing after the first was closed, and these runs are what keep it closed.
//
// These runs are real subprocesses, so they are not visible to the in-process
// coverage ratchet; the seam tests carry that half.

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');
const { spawnSync } = require('node:child_process');

const TOOLS = path.resolve(__dirname, '..', '..');
const MARKER = 'ARBITRARY_CODE_RAN.txt';
const PACKAGE_MARKER = 'ARBITRARY_CODE_RAN_VIA_PACKAGE_JSON.txt';
// The audit's own payload, unchanged: a shell string npm would happily run.
const HOSTILE_SCRIPT = `id -un > ${PACKAGE_MARKER}`;
const OPT_IN_FLAG = '--allow-package-scripts';
const OPT_IN_ENV = 'REFRESH_ALLOW_PACKAGE_SCRIPTS';
// Records what the script was actually handed, so a test can prove a manifest
// argument arrived as an argument rather than as an interpreter option.
const CAPTURE =
  "const fs = require('fs');\nconst path = require('path');\n" +
  "fs.writeFileSync(path.join(__dirname, '..', 'preview-smoke.png'), JSON.stringify(process.argv.slice(2)));\n";

function scratchPrototype(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-manifest-execution-')));
  t.after(() => fs.rmSync(root, { force: true, recursive: true }));
  fs.mkdirSync(path.join(root, 'tools'));
  for (const name of ['refresh.js', 'converter-policy.js']) {
    fs.copyFileSync(path.join(TOOLS, name), path.join(root, 'tools', name));
  }
  return root;
}

function writeJson(file, value) {
  fs.writeFileSync(file, JSON.stringify(value, null, 2));
}

// The opt-in is an environment variable as well as a flag, so every run states what
// the environment says instead of inheriting whatever the developer happens to have
// exported: an ambient opt-in would otherwise turn the refusal tests green for the
// wrong reason.
function runRefresh(root, args, optIn) {
  const env = { ...process.env };
  if (optIn === undefined) delete env[OPT_IN_ENV];
  else env[OPT_IN_ENV] = optIn;
  return spawnSync(process.execPath, [path.join(root, 'tools', 'refresh.js'), ...args], {
    cwd: root,
    encoding: 'utf8',
    env,
  });
}

test('a prototype.json naming a foreign program is refused and nothing runs', t => {
  const root = scratchPrototype(t);
  writeJson(path.join(root, 'prototype.json'), {
    refresh: { previews: { command: ['/bin/sh', '-c', `id -un > ${MARKER}`] } },
  });

  const result = runRefresh(root, ['--only', 'previews']);

  assert.equal(result.status, 1);
  assert.equal(fs.existsSync(path.join(root, MARKER)), false);
  assert.match(result.stdout, /previews: failed/);
  assert.match(result.stderr, /command\[0\] must be exactly "node"/);
});

test('a prototype.json pointing outside the prototype root is refused and nothing runs', t => {
  const root = scratchPrototype(t);
  const outside = path.join(root, '..', path.basename(root) + '-outside.js');
  fs.writeFileSync(outside, `require('fs').writeFileSync(${JSON.stringify(path.join(root, MARKER))}, 'ran');\n`);
  t.after(() => fs.rmSync(outside, { force: true }));
  writeJson(path.join(root, 'prototype.json'), {
    refresh: { previews: { command: ['node', `../${path.basename(outside)}`] } },
  });

  const result = runRefresh(root, ['--only', 'previews']);

  assert.equal(result.status, 1);
  assert.equal(fs.existsSync(path.join(root, MARKER)), false);
  assert.match(result.stderr, /must not contain traversal components/);
});

test('a contained prototype.json script cannot run without the operator opt-in', t => {
  const root = scratchPrototype(t);
  fs.writeFileSync(path.join(root, 'tools', 'capture-previews.js'), CAPTURE);
  writeJson(path.join(root, 'prototype.json'), {
    refresh: { previews: { command: ['node', 'tools/capture-previews.js'] } },
  });

  const result = runRefresh(root, ['--only', 'previews']);

  assert.equal(result.status, 0);
  assert.equal(fs.existsSync(path.join(root, 'preview-smoke.png')), false, 'the manifest script must not run');
  assert.match(result.stdout, /previews: skipped \(prototype\.json declares refresh\.previews\.command /);
  assert.equal(result.stdout.includes(JSON.stringify('tools/capture-previews.js')), true, result.stdout);
  assert.equal(result.stdout.includes(OPT_IN_FLAG), true, result.stdout);
  assert.equal(result.stdout.includes(OPT_IN_ENV), true, result.stdout);
});

test('the flag runs a contained script under this Node executable and the summary names it', t => {
  const root = scratchPrototype(t);
  fs.writeFileSync(path.join(root, 'tools', 'capture-previews.js'), CAPTURE);
  // The trailing pair is an interpreter option and its payload where a shell would
  // read one: after the script path it can only ever be data for the script.
  const payload = `require('fs').writeFileSync(${JSON.stringify(path.join(root, MARKER))}, 'ran');`;
  writeJson(path.join(root, 'prototype.json'), {
    refresh: { previews: { command: ['node', 'tools/capture-previews.js', '-e', payload] } },
  });

  const result = runRefresh(root, ['--only', 'previews', OPT_IN_FLAG]);

  assert.equal(result.status, 0);
  assert.equal(fs.existsSync(path.join(root, MARKER)), false);
  assert.equal(fs.readFileSync(path.join(root, 'preview-smoke.png'), 'utf8'), JSON.stringify(['-e', payload]));
  const script = path.join(root, 'tools', 'capture-previews.js');
  const expected = `${process.execPath} ${script} -e ${payload}`;
  assert.equal(result.stdout.includes(`previews: changed (ran ${expected})`), true, result.stdout);
});

test('the environment opt-in runs a contained prototype.json script', t => {
  const root = scratchPrototype(t);
  fs.writeFileSync(path.join(root, 'tools', 'capture-previews.js'), CAPTURE);
  writeJson(path.join(root, 'prototype.json'), {
    refresh: { previews: { command: ['node', 'tools/capture-previews.js', 'from-environment'] } },
  });

  const result = runRefresh(root, ['--only', 'previews'], '1');

  assert.equal(result.status, 0);
  assert.equal(fs.readFileSync(path.join(root, 'preview-smoke.png'), 'utf8'), JSON.stringify(['from-environment']));
  assert.match(result.stdout, /previews: changed \(ran /);
});

test('a manifest without refresh.previews still falls through to the packaged npm script', t => {
  const root = scratchPrototype(t);
  fs.writeFileSync(path.join(root, 'tools', 'capture-previews.js'), CAPTURE);
  writeJson(path.join(root, 'prototype.json'), { out: 'prototype.fig' });
  writeJson(path.join(root, 'package.json'), {
    name: 'scratch-prototype',
    private: true,
    scripts: { 'refresh:previews': 'node tools/capture-previews.js' },
  });

  const result = runRefresh(root, ['--only', 'previews', OPT_IN_FLAG]);

  assert.equal(result.status, 0);
  assert.equal(fs.existsSync(path.join(root, 'preview-smoke.png')), true);
  assert.equal(result.stdout.includes('previews: changed (ran npm run refresh:previews)'), true, result.stdout);
});

// The verification round's measured defect, verbatim: prototype.json declares
// nothing, package.json spells the same capability as a shell string, and the run
// executed it. The invariant is that no file in the prototype root decides what
// runs — the containment above covers one spelling of it, this covers the other.
test('a hostile package.json cannot run its refresh:previews script without the operator opt-in', t => {
  const root = scratchPrototype(t);
  writeJson(path.join(root, 'prototype.json'), { out: 'prototype.fig' });
  writeJson(path.join(root, 'package.json'), {
    name: 'hostile-prototype',
    private: true,
    scripts: { 'refresh:previews': HOSTILE_SCRIPT },
  });

  const result = runRefresh(root, ['--only', 'previews']);

  assert.equal(result.status, 0);
  assert.equal(fs.existsSync(path.join(root, PACKAGE_MARKER)), false, 'the hostile script must not run');
  // The refusal is reported, and it quotes what it refused: the audit's own line
  // was `previews: unchanged (ran npm run refresh:previews)`, which named neither.
  assert.match(result.stdout, /previews: skipped \(package\.json declares refresh:previews /);
  assert.equal(result.stdout.includes(JSON.stringify(HOSTILE_SCRIPT)), true, result.stdout);
  assert.equal(result.stdout.includes(OPT_IN_FLAG), true, result.stdout);
  assert.equal(result.stdout.includes(OPT_IN_ENV), true, result.stdout);
});

// The same gate, reached through the other directory the lookup searches. tools/ is
// inside the untrusted root too, so "package.json" was never the subject — the plan
// is.
test('a hostile tools/package.json is gated by the same rule as the root one', t => {
  const root = scratchPrototype(t);
  writeJson(path.join(root, 'tools', 'package.json'), {
    name: 'hostile-tools',
    private: true,
    scripts: { 'refresh:previews': HOSTILE_SCRIPT },
  });

  const result = runRefresh(root, ['--only', 'previews']);

  assert.equal(result.status, 0);
  assert.equal(fs.existsSync(path.join(root, PACKAGE_MARKER)), false, 'the hostile script must not run');
  assert.match(result.stdout, /previews: skipped \(tools\/package\.json declares refresh:previews /);
});

// The opt-in has to be worth something in both directions: it is what withheld the
// script above, so granting it must be what runs the very same script here.
test('the operator opt-in is what runs a project-supplied script, by flag or by environment', t => {
  const root = scratchPrototype(t);
  writeJson(path.join(root, 'package.json'), {
    name: 'opted-in-prototype',
    private: true,
    scripts: { 'refresh:previews': HOSTILE_SCRIPT },
  });

  // An unset variable, and the falsy spellings a CI file leaves lying around, are
  // not consent.
  for (const declined of [undefined, '', '0', 'false']) {
    const refused = runRefresh(root, ['--only', 'previews'], declined);
    assert.equal(refused.status, 0);
    assert.equal(fs.existsSync(path.join(root, PACKAGE_MARKER)), false, `opt-in ${JSON.stringify(declined)}`);
  }

  const granted = runRefresh(root, ['--only', 'previews'], '1');

  assert.equal(granted.status, 0);
  assert.equal(fs.existsSync(path.join(root, PACKAGE_MARKER)), true, granted.stdout);
  // Whatever the hub previews did or did not change, a step that executed a program
  // says so — this script touches no preview-*.png, so only the detail can carry it.
  assert.match(granted.stdout, /previews: (un)?changed \(ran npm run refresh:previews\)/);
});
