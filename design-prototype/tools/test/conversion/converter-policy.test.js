'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  ConverterPolicyError,
  assertSafeIdentifier,
  resolveContainedPath,
  resolveGenerationManifest,
} = require('../../converter-policy.js');
const { frameQueue, main } = require('../../dump-frames.js');

function isUnsafePath(error) {
  return error instanceof ConverterPolicyError && error.code === 'CONVERTER_UNSAFE_PATH';
}

function isUnsafeIdentifier(error) {
  return error instanceof ConverterPolicyError && error.code === 'CONVERTER_UNSAFE_IDENTIFIER';
}

function manifestFs(manifest) {
  const calls = { mkdir: 0 };
  return {
    calls,
    existsSync(file) {
      return file.endsWith('prototype.json');
    },
    mkdirSync() {
      calls.mkdir++;
    },
    readFileSync() {
      return JSON.stringify(manifest);
    },
  };
}

test('converter path policy accepts nested destinations and rejects traversal, absolute, and platform-separator paths', () => {
  const root = path.join(path.sep, 'prototype');
  assert.equal(
    resolveContainedPath(root, 'nested/dumps', 'prototype.json dumpDir'),
    path.join(root, 'nested', 'dumps')
  );
  assert.equal(
    resolveContainedPath(root, './nested/dumps', 'prototype.json dumpDir'),
    path.join(root, 'nested', 'dumps')
  );
  assert.equal(resolveContainedPath(root, '.', 'prototype.json pagesDir', { allowRoot: true }), root);

  for (const value of ['../outside', '/outside', 'C:\\outside', 'nested\\dumps', 'nested/../outside']) {
    assert.throws(() => resolveContainedPath(root, value, 'prototype.json dumpDir'), isUnsafePath);
  }
  for (const value of ['../x', 'a/b', 'a\\b', '', '.']) {
    assert.throws(() => assertSafeIdentifier(value, 'prototype.json frame id'), isUnsafeIdentifier);
  }
});

test('converter path policy refuses an existing symlink component that resolves outside the prototype root', t => {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), 'converter-policy-'));
  const root = path.join(base, 'prototype');
  const outside = path.join(base, 'outside');
  fs.mkdirSync(root);
  fs.mkdirSync(outside);
  fs.symlinkSync(outside, path.join(root, 'linked'));
  t.after(() => fs.rmSync(base, { force: true, recursive: true }));

  assert.throws(
    () => resolveContainedPath(root, 'linked/output.json', 'prototype.json dumpDir', { fs, path }),
    isUnsafePath
  );
});

test('generator startup validates every manifest-controlled destination before its converter can read or spawn', () => {
  const root = path.join(path.sep, 'prototype');
  const valid = {
    assets: 'assets',
    dumpDir: 'tools/dumps',
    out: 'exports/prototype.fig',
    rows: [{ frames: [{ id: 'home' }] }],
    schemaFrom: 'tools/.schema/canvas.fig',
    thumbnail: 'previews/home.png',
  };
  const paths = resolveGenerationManifest(root, valid, null);
  assert.deepEqual(paths, {
    assets: path.join(root, 'assets'),
    dumps: path.join(root, 'tools', 'dumps'),
    out: path.join(root, 'exports', 'prototype.fig'),
    schemaFrom: path.join(root, 'tools', '.schema', 'canvas.fig'),
    thumbnail: path.join(root, 'previews', 'home.png'),
  });

  for (const manifest of [
    { ...valid, dumpDir: '../outside' },
    { ...valid, out: '/outside.fig' },
    { ...valid, schemaFrom: '../schema.fig' },
    { ...valid, rows: [{ frames: [{ id: '../x' }] }] },
  ]) {
    assert.throws(() => resolveGenerationManifest(root, manifest, null), ConverterPolicyError);
  }
});

test('dump-frames rejects unsafe manifest destinations and identifiers before mkdir or spawn', async () => {
  const unsafeManifests = [
    { dumpDir: '../outside', rows: [{ frames: [{ id: 'home', page: 'home.html' }] }] },
    { pagesDir: '../pages', rows: [{ frames: [{ id: 'home', page: 'home.html' }] }] },
    { rows: [{ frames: [{ id: '../x', page: 'home.html' }] }] },
    { rows: [{ frames: [{ id: 'home', page: 'nested\\home.html' }] }] },
  ];

  for (const manifest of unsafeManifests) {
    const fakeFs = manifestFs(manifest);
    let spawns = 0;
    await assert.rejects(
      main(['prototype.json'], {
        fs: fakeFs,
        log: () => {},
        spawn() {
          spawns++;
        },
      }),
      ConverterPolicyError
    );
    assert.equal(fakeFs.calls.mkdir, 0);
    assert.equal(spawns, 0);
  }
});

test('dump-frames keeps valid nested pages and query-state URLs inside the declared roots', () => {
  const root = path.join(path.sep, 'prototype');
  const queue = frameQueue(
    {
      dumpDir: 'tools/dumps',
      pagesDir: 'pages',
      rows: [{ frames: [{ id: 'listing', page: 'nested/listing.html?auth=in', width: 430 }] }],
    },
    root,
    new Set(),
    { fs: {}, path }
  );
  assert.deepEqual(queue, {
    dumps: path.join(root, 'tools', 'dumps'),
    queue: [
      {
        id: 'listing',
        out: path.join(root, 'tools', 'dumps', 'dump-listing.json'),
        url: 'file:///prototype/pages/nested/listing.html?auth=in&nopanel=1',
        width: 430,
      },
    ],
  });
});
