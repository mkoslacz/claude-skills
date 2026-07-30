'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const path = require('node:path');
const test = require('node:test');

const { ConverterPolicyError } = require('../../converter-policy.js');
const { GenerateFigError, main: generateFig } = require('../../generate-fig.js');
const { inspectNodes, main: inspect } = require('../../inspect.js');

function figSchema() {
  const source = Buffer.alloc(16);
  source.write('fig-kiwi', 0, 'latin1');
  source.writeUInt32LE(1, 8);
  source.writeUInt32LE(0, 12);
  return source;
}

function memoryFs(files = {}) {
  const stored = new Map(Object.entries(files).map(([file, value]) => [file, Buffer.from(value)]));
  const calls = { removes: [], renames: [], writes: [] };
  let temporaryDirectory = 0;
  return {
    calls,
    files: stored,
    closeSync() {},
    existsSync(file) {
      return stored.has(file);
    },
    mkdirSync() {},
    mkdtempSync(prefix) {
      return `${prefix}fixture-${temporaryDirectory++}`;
    },
    openSync(file) {
      if (!stored.has(file)) throw new Error(`ENOENT: ${file}`);
      return file;
    },
    readFileSync(file, encoding) {
      const value = stored.get(file);
      if (!value) throw new Error(`ENOENT: ${file}`);
      return encoding ? value.toString(encoding) : Buffer.from(value);
    },
    readSync(file, target, offset, length, position) {
      const source = stored.get(file);
      if (!source) throw new Error(`ENOENT: ${file}`);
      return source.copy(target, offset, position, position + length);
    },
    renameSync(source, target) {
      const value = stored.get(source);
      if (!value) throw new Error(`ENOENT: ${source}`);
      calls.renames.push([source, target]);
      stored.set(target, value);
      stored.delete(source);
    },
    rmSync(file) {
      calls.removes.push(file);
      stored.delete(file);
    },
    statSync(file) {
      const value = stored.get(file);
      if (!value) throw new Error(`ENOENT: ${file}`);
      return { size: value.length };
    },
    writeFileSync(file, value) {
      calls.writes.push(file);
      stored.set(file, Buffer.from(value));
    },
  };
}

function generatorFixture({ existingOutput = null } = {}) {
  const root = '/fixture';
  const manifestPath = `${root}/prototype.json`;
  const dumpPath = `${root}/dumps/dump-home.json`;
  const outputPath = `${root}/export.fig`;
  const manifest = {
    assets: 'assets',
    dumpDir: 'dumps',
    out: 'export.fig',
    rows: [{ label: 'main', frames: [{ id: 'home', name: 'Home' }] }],
    schemaFrom: 'schema.fig',
  };
  const files = {
    [manifestPath]: JSON.stringify(manifest),
    [`${root}/schema.fig`]: figSchema(),
    [dumpPath]: JSON.stringify([
      {
        id: 'body',
        parent: null,
        rect: { h: 50, w: 100, x: 0, y: 0 },
        type: 'box',
      },
    ]),
  };
  if (existingOutput) files[outputPath] = existingOutput;
  return { manifestPath, outputPath, fs: memoryFs(files) };
}

function generatorDependencies(filesystem, execFileSync, argv = []) {
  return {
    compileSchema: () => ({ encodeMessage: () => Buffer.from('encoded node changes') }),
    crypto,
    decodeBinarySchema: value => value,
    execFileSync,
    fs: filesystem,
    log: () => {},
    now: () => new Date('2026-07-30T12:34:56.000Z'),
    os: { tmpdir: () => '/tmp' },
    pako: { inflateRaw: value => value },
    path,
    process: { argv: ['node', 'generate-fig.js', ...argv], pid: 77 },
    random: () => 0.5,
    warn: () => {},
    zlib: { zstdCompressSync: () => Buffer.from('zstd') },
  };
}

test('generate-fig exposes an injectable executable seam that atomically promotes a complete fixture', () => {
  const { fs, manifestPath, outputPath } = generatorFixture();
  const processCalls = [];
  const result = generateFig(
    undefined,
    generatorDependencies(
      fs,
      (command, args) => {
        processCalls.push({ args, command });
        assert.equal(command, 'zip');
        fs.writeFileSync(args[4], 'complete archive');
      },
      [manifestPath]
    )
  );

  assert.deepEqual(result, { frames: 1, output: outputPath });
  assert.deepEqual(
    processCalls.map(call => call.command),
    ['zip']
  );
  assert.deepEqual(fs.calls.renames, [[`${outputPath}.tmp-77-i`, outputPath]]);
  assert.equal(fs.readFileSync(outputPath, 'utf8'), 'complete archive');
  assert.deepEqual(fs.calls.removes, []);
  const metaPath = '/tmp/figout-fixture-0/meta.json';
  assert.match(fs.readFileSync(metaPath, 'utf8'), /2026-07-30T12:34:56\.000Z/);
});

test('generate-fig cleans a failed temporary archive without replacing an existing output', () => {
  const { fs, manifestPath, outputPath } = generatorFixture({ existingOutput: 'known-good archive' });
  assert.throws(
    () =>
      generateFig(
        [manifestPath],
        generatorDependencies(fs, (command, args) => {
          assert.equal(command, 'zip');
          fs.writeFileSync(args[4], 'partial archive');
          throw new Error('zip failed');
        })
      ),
    error => error instanceof GenerateFigError && error.message === '.fig export failed: zip failed'
  );
  assert.equal(fs.readFileSync(outputPath, 'utf8'), 'known-good archive');
  assert.deepEqual(fs.calls.renames, []);
  assert.deepEqual(fs.calls.removes, [`${outputPath}.tmp-77-i`]);
  assert.equal(fs.files.has(`${outputPath}.tmp-77-i`), false);
});

test('generate-fig also cleans a complete temporary archive when atomic promotion fails', () => {
  const { fs, manifestPath, outputPath } = generatorFixture({ existingOutput: 'known-good archive' });
  fs.renameSync = (source, target) => {
    fs.calls.renames.push([source, target]);
    throw new Error('promotion denied');
  };
  assert.throws(
    () =>
      generateFig(
        [manifestPath],
        generatorDependencies(fs, (command, args) => {
          assert.equal(command, 'zip');
          fs.writeFileSync(args[4], 'complete but unpromoted archive');
        })
      ),
    error => error instanceof GenerateFigError && error.message === '.fig export failed: promotion denied'
  );
  assert.equal(fs.readFileSync(outputPath, 'utf8'), 'known-good archive');
  assert.deepEqual(fs.calls.renames, [[`${outputPath}.tmp-77-i`, outputPath]]);
  assert.deepEqual(fs.calls.removes, [`${outputPath}.tmp-77-i`]);
  assert.equal(fs.files.has(`${outputPath}.tmp-77-i`), false);
});

test('generate-fig rejects a hostile destination through its imported entry point before schema or a process run', () => {
  const fs = memoryFs({
    '/fixture/prototype.json': JSON.stringify({ out: '../outside.fig', rows: [] }),
  });
  let processCalls = 0;
  assert.throws(
    () =>
      generateFig(
        ['/fixture/prototype.json'],
        generatorDependencies(fs, () => processCalls++)
      ),
    error => error instanceof ConverterPolicyError && error.code === 'CONVERTER_UNSAFE_PATH'
  );
  assert.equal(processCalls, 0);
  assert.equal(fs.files.has('/outside.fig'), false);
});

test('inspect exposes an importable, deterministic analysis seam for raw JSONL fixture bytes', () => {
  const fs = memoryFs({
    '/fixture/nodes.jsonl': [
      JSON.stringify({
        _id: 'frame',
        fillPaints: [{ color: { b: 0, g: 0.5, r: 1 }, type: 'SOLID', visible: true }],
        stackMode: 'VERTICAL',
        type: 'FRAME',
      }),
      JSON.stringify({
        _id: 'instance',
        _parent: 'frame',
        fontName: { family: 'Inter', style: 'Regular' },
        type: 'INSTANCE',
      }),
      JSON.stringify({ _id: 'text', _parent: 'instance', characters: 'fixture text', type: 'TEXT' }),
    ].join('\n'),
  });
  const result = inspectNodes('/fixture', { fs, path });
  const lines = [];
  inspect(['/fixture'], { fs, log: line => lines.push(line), path });

  assert.deepEqual(result.types, [
    ['FRAME', 1],
    ['INSTANCE', 1],
    ['TEXT', 1],
  ]);
  assert.deepEqual(result.fonts, [['Inter / Regular', 1]]);
  assert.deepEqual(result.colors, [['#ff8000', 1]]);
  assert.equal(result.instancesWithChildren, 1);
  assert.deepEqual(
    lines.filter(line => line.startsWith('== sample ')),
    ['== sample TEXT ==', '== sample INSTANCE ==', '== sample AUTOLAYOUT FRAME ==']
  );
});
