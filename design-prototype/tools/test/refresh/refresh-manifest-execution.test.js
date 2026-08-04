'use strict';

// End-to-end reproduction of the audit probe behind CR-63: a scratch prototype
// whose prototype.json tries to decide which program `node tools/refresh.js --only
// previews` executes. refresh.js needs only converter-policy.js beside it, so a
// scratch root is two file copies plus the manifest under test — the same shape
// the audit used by hand, run here as a test.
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

function runRefresh(root, args) {
  return spawnSync(process.execPath, [path.join(root, 'tools', 'refresh.js'), ...args], {
    cwd: root,
    encoding: 'utf8',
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

test('a contained script runs under this Node executable and the summary names it', t => {
  const root = scratchPrototype(t);
  fs.writeFileSync(path.join(root, 'tools', 'capture-previews.js'), CAPTURE);
  // The trailing pair is an interpreter option and its payload where a shell would
  // read one: after the script path it can only ever be data for the script.
  const payload = `require('fs').writeFileSync(${JSON.stringify(path.join(root, MARKER))}, 'ran');`;
  writeJson(path.join(root, 'prototype.json'), {
    refresh: { previews: { command: ['node', 'tools/capture-previews.js', '-e', payload] } },
  });

  const result = runRefresh(root, ['--only', 'previews']);

  assert.equal(result.status, 0);
  assert.equal(fs.existsSync(path.join(root, MARKER)), false);
  assert.equal(fs.readFileSync(path.join(root, 'preview-smoke.png'), 'utf8'), JSON.stringify(['-e', payload]));
  const script = path.join(root, 'tools', 'capture-previews.js');
  const expected = `${process.execPath} ${script} -e ${payload}`;
  assert.equal(result.stdout.includes(`previews: changed (ran ${expected})`), true, result.stdout);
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

  const result = runRefresh(root, ['--only', 'previews']);

  assert.equal(result.status, 0);
  assert.equal(fs.existsSync(path.join(root, 'preview-smoke.png')), true);
  assert.equal(result.stdout.includes('previews: changed (ran npm run refresh:previews)'), true, result.stdout);
});
