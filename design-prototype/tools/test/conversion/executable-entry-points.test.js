'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const path = require('node:path');
const test = require('node:test');

const { ConverterPolicyError } = require('../../converter-policy.js');
const { GenerateFigError, main: generateFig } = require('../../generate-fig.js');
const { inspectNodes, main: inspect } = require('../../inspect.js');
const { main: render, renderFrames } = require('../../render.js');

function figSchema() {
  const source = Buffer.alloc(16);
  source.write('fig-kiwi', 0, 'latin1');
  source.writeUInt32LE(1, 8);
  source.writeUInt32LE(0, 12);
  return source;
}

function memoryFs(files = {}) {
  const stored = new Map(Object.entries(files).map(([file, value]) => [file, Buffer.from(value)]));
  const calls = { mkdirs: [], reads: [], removes: [], renames: [], symlinks: [], writes: [] };
  let temporaryDirectory = 0;
  return {
    calls,
    files: stored,
    closeSync() {},
    existsSync(file) {
      return stored.has(file);
    },
    mkdirSync(file) {
      calls.mkdirs.push(file);
    },
    mkdtempSync(prefix) {
      return `${prefix}fixture-${temporaryDirectory++}`;
    },
    openSync(file) {
      if (!stored.has(file)) throw new Error(`ENOENT: ${file}`);
      return file;
    },
    readFileSync(file, encoding) {
      calls.reads.push(file);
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
    rmSync(file, options = {}) {
      calls.removes.push(file);
      if (options.recursive) {
        // A real recursive rmSync removes the directory and everything nested under
        // it; this in-memory fs has no real directories, only flat keys, so match by
        // exact key or key-under-prefix instead (CR-44's staging-directory cleanup).
        for (const key of [...stored.keys()]) {
          if (key === file || key.startsWith(`${file}/`)) stored.delete(key);
        }
        return;
      }
      stored.delete(file);
    },
    symlinkSync(source, target) {
      calls.symlinks.push([source, target]);
      stored.set(target, Buffer.from(`symlink:${source}`));
    },
    statSync(file) {
      const value = stored.get(file);
      if (!value) throw new Error(`ENOENT: ${file}`);
      return { isFile: () => true, size: value.length };
    },
    writeFileSync(file, value) {
      calls.writes.push(file);
      stored.set(file, Buffer.from(value));
    },
  };
}

function generatorFixture({ existingOutput = null, thumbnailSource = null, zippedSchemaDonor = false } = {}) {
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
    ...(thumbnailSource ? { thumbnail: 'source.png' } : {}),
  };
  const files = {
    [manifestPath]: JSON.stringify(manifest),
    // A donor that does NOT carry the fig-kiwi magic drives generate-fig down its
    // `unzip` extraction branch (the figschema- staging directory), instead of the
    // direct-read branch every other fixture in this file takes.
    [`${root}/schema.fig`]: zippedSchemaDonor ? Buffer.from('PK-zip-donor', 'latin1') : figSchema(),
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
  if (thumbnailSource) files[`${root}/source.png`] = thumbnailSource;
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
    path,
    process: { argv: ['node', 'generate-fig.js', ...argv], pid: 77 },
    random: () => 0.5,
    warn: () => {},
    // inflateRawSync stands in for the schema-chunk decompression generate-fig now
    // routes through decode.js's bounded inflateBounded (CR-11); identity mirrors the
    // old `pako.inflateRaw` stub this replaced.
    zlib: { inflateRawSync: value => value, zstdCompressSync: () => Buffer.from('zstd') },
  };
}

function rendererFixture(nodes) {
  const root = '/fixture';
  const fixtureNodes = nodes || [
    {
      _id: 'frame:1',
      fillPaints: [{ color: { b: 0.2, g: 0.4, r: 0.8 }, type: 'SOLID' }],
      name: 'Frame <unsafe>',
      size: { x: 320, y: 180 },
      type: 'FRAME',
    },
    {
      _id: 'copy',
      _parent: 'frame:1',
      characters: '<strong>& copy',
      fillPaints: [{ color: { b: 0, g: 0, r: 0 }, type: 'SOLID' }],
      name: 'Text <unsafe>',
      size: { x: 180, y: 24 },
      transform: { m00: 1, m01: 0, m02: 12, m10: 0, m11: 1, m12: 18 },
      type: 'TEXT',
    },
  ];
  return { fs: memoryFs({ [`${root}/nodes.jsonl`]: fixtureNodes.map(node => JSON.stringify(node)).join('\n') }), root };
}

function rendererSeams(filesystem, extra = {}) {
  const errors = [];
  const logs = [];
  const warnings = [];
  return {
    errors,
    logs,
    overrides: {
      error: (...parts) => errors.push(parts.join(' ')),
      fs: filesystem,
      log: (...parts) => logs.push(parts.join(' ')),
      path,
      pid: 77,
      random: () => 0.5,
      warn: (...parts) => warnings.push(parts.join(' ')),
      ...extra,
    },
    warnings,
  };
}

test('generate-fig exposes an injectable executable seam that atomically promotes a complete fixture', () => {
  const { fs, manifestPath, outputPath } = generatorFixture();
  const processCalls = [];
  // CR-44: the figout- staging directory is now removed on every exit path, success
  // included, so meta.json cannot be read back after generateFig returns — capture its
  // content at write time instead, the way the file's own promotion is proven by
  // intercepting renameSync/rmSync rather than by inspecting a surviving temp path.
  let metaContents = null;
  const writeFileSync = fs.writeFileSync.bind(fs);
  fs.writeFileSync = (file, value) => {
    if (file.endsWith('/meta.json')) metaContents = Buffer.from(value).toString('utf8');
    return writeFileSync(file, value);
  };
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
  // The staging directory is promoted into the archive and then removed — success
  // included (CR-44) — so it no longer survives the export.
  assert.deepEqual(fs.calls.removes, ['/tmp/figout-fixture-0']);
  assert.equal(fs.files.has('/tmp/figout-fixture-0/meta.json'), false);
  assert.match(metaContents, /2026-07-30T12:34:56\.000Z/);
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
  // The failed temp archive is removed first (existing cleanupTmpFig guarantee), then
  // the whole staging directory is removed too (CR-44) — the known-good output above
  // proves neither cleanup step touched it.
  assert.deepEqual(fs.calls.removes, [`${outputPath}.tmp-77-i`, '/tmp/figout-fixture-0']);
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
  assert.deepEqual(fs.calls.removes, [`${outputPath}.tmp-77-i`, '/tmp/figout-fixture-0']);
  assert.equal(fs.files.has(`${outputPath}.tmp-77-i`), false);
});

// CR-44: both fs.mkdtempSync staging directories used to leak on every run — the
// figout- one even on a fully successful export, the figschema- one whenever the
// donor was a zipped Figma export rather than an already-extracted canvas.fig.

test('generate-fig removes both staging directories on a successful export, including the schema-extraction one', () => {
  const { fs, manifestPath, outputPath } = generatorFixture({ zippedSchemaDonor: true });

  const result = generateFig(
    [manifestPath],
    generatorDependencies(fs, (command, args) => {
      if (command === 'unzip') {
        // Mirrors what the real `unzip -o -j <donor> canvas.fig -d <tmp>` would leave
        // behind: the extracted canvas.fig, named by -d's own target directory.
        fs.writeFileSync(path.join(args[5], 'canvas.fig'), figSchema());
        return;
      }
      assert.equal(command, 'zip');
      fs.writeFileSync(args[4], 'complete archive');
    })
  );

  assert.deepEqual(result, { frames: 1, output: outputPath });
  const survivors = [...fs.files.keys()].filter(
    file => file.startsWith('/tmp/figschema-') || file.startsWith('/tmp/figout-')
  );
  assert.deepEqual(survivors, []);
});

test('a staging-directory cleanup failure never masks the export result or a real export error', () => {
  const { fs, manifestPath, outputPath } = generatorFixture();
  const rmSync = fs.rmSync.bind(fs);
  fs.rmSync = (file, options) => {
    if (String(file).startsWith('/tmp/figout-')) throw new Error('fixture: cleanup denied');
    return rmSync(file, options);
  };

  const result = generateFig(
    [manifestPath],
    generatorDependencies(fs, (command, args) => {
      assert.equal(command, 'zip');
      fs.writeFileSync(args[4], 'complete archive');
    })
  );

  assert.deepEqual(result, { frames: 1, output: outputPath });
  assert.equal(fs.readFileSync(outputPath, 'utf8'), 'complete archive');
});

// CR-43: run()'s execFileSync carried no timeout, no killSignal and no maxBuffer, so a
// hung `unzip` on a hostile donor, a wedged `sips`, or a stalled `zip` blocked the
// export indefinitely.

test('a child killed by the converter deadline surfaces as a GenerateFigError naming the binary', () => {
  const { fs, manifestPath } = generatorFixture();

  assert.throws(
    () =>
      generateFig(
        [manifestPath],
        generatorDependencies(fs, command => {
          const error = new Error(command + ' hung');
          error.code = 'ETIMEDOUT';
          throw error;
        })
      ),
    error =>
      error instanceof GenerateFigError &&
      error.message.includes('zip timed out after') &&
      error.message.includes('.fig export failed:')
  );
});

test('a sips thumbnail timeout degrades to the stub thumbnail instead of failing the export', () => {
  const { fs, manifestPath, outputPath } = generatorFixture({ thumbnailSource: 'source bytes' });
  const warnings = [];
  const dependencies = {
    ...generatorDependencies(fs, (command, args) => {
      if (command === 'sips') {
        const error = new Error('sips hung');
        error.code = 'ETIMEDOUT';
        throw error;
      }
      assert.equal(command, 'zip');
      fs.writeFileSync(args[4], 'complete archive');
    }),
    warn: (...parts) => warnings.push(parts.join(' ')),
  };

  const result = generateFig([manifestPath], dependencies);

  assert.deepEqual(result, { frames: 1, output: outputPath });
  assert.ok(
    warnings.some(line => line.includes('sips') && line.includes('stub thumbnail')),
    'expected a stub-thumbnail warning naming sips: ' + JSON.stringify(warnings)
  );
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

test('render exposes a hermetic public entry point that converts and escapes fixture frames', () => {
  const { fs, root } = rendererFixture();
  const { logs, overrides } = rendererSeams(fs);

  const result = render([root, 'frame:1'], overrides);
  const output = `${root}/render/frame_1.html`;
  const html = fs.readFileSync(output, 'utf8');

  assert.deepEqual(result, {
    frames: [{ frameId: 'frame:1', output }],
    outputDirectory: `${root}/render`,
  });
  assert.deepEqual(fs.calls.symlinks, [[`${root}/images`, `${root}/render/images`]]);
  assert.match(html, /&lt;strong&gt;&amp; copy/);
  assert.match(html, /title="Text &lt;unsafe&gt; copy"/);
  assert.doesNotMatch(html, /<strong>& copy/);
  assert.match(logs.join('\n'), /rendered frame:1 "Frame <unsafe>" -> render\/frame_1\.html/);
});

test('render rejects a traversal frame identifier before input or output I/O', () => {
  const { fs, root } = rendererFixture();
  const { overrides } = rendererSeams(fs);

  assert.throws(
    () => renderFrames(root, ['../outside'], overrides),
    error => error instanceof ConverterPolicyError && error.code === 'CONVERTER_UNSAFE_IDENTIFIER'
  );
  assert.deepEqual(fs.calls.reads, []);
  assert.deepEqual(fs.calls.mkdirs, []);
  assert.deepEqual(fs.calls.symlinks, []);
  assert.deepEqual(fs.calls.writes, []);
});

test('render fails malformed JSON before it promotes a render directory, image link, or HTML file', () => {
  const root = '/fixture';
  const fs = memoryFs({ [`${root}/nodes.jsonl`]: '{"_id":"frame:1"}\n{"broken"' });
  const { overrides } = rendererSeams(fs);

  assert.throws(() => renderFrames(root, ['frame:1'], overrides), SyntaxError);
  assert.deepEqual(fs.calls.mkdirs, []);
  assert.deepEqual(fs.calls.symlinks, []);
  assert.deepEqual(fs.calls.writes, []);
});

test('render keeps a failed image-link nonfatal and produces HTML without browser, Firebase, or network work', () => {
  const { fs, root } = rendererFixture();
  const { overrides, warnings } = rendererSeams(fs);
  fs.symlinkSync = (source, target) => {
    fs.calls.symlinks.push([source, target]);
    throw new Error('fixture link denied');
  };

  const result = renderFrames(root, ['frame:1'], overrides);

  assert.deepEqual(result.frames, [{ frameId: 'frame:1', output: `${root}/render/frame_1.html` }]);
  assert.equal(fs.files.has(`${root}/render/frame_1.html`), true);
  assert.match(warnings.join('\n'), /fixture link denied/);
});

test('render atomically cleans a failed HTML promotion without replacing the previous page', () => {
  const { fs, root } = rendererFixture();
  const { overrides } = rendererSeams(fs);
  const output = `${root}/render/frame_1.html`;
  const temporary = `${output}.tmp-77-i`;
  fs.files.set(output, Buffer.from('known-good page'));
  fs.writeFileSync = (file, value) => {
    fs.calls.writes.push(file);
    fs.files.set(file, Buffer.from(value));
    if (file === temporary) throw new Error('fixture disk full');
  };

  assert.throws(() => renderFrames(root, ['frame:1'], overrides), /fixture disk full/);
  assert.equal(fs.readFileSync(output, 'utf8'), 'known-good page');
  assert.deepEqual(fs.calls.renames, []);
  assert.deepEqual(fs.calls.removes, [temporary]);
  assert.equal(fs.files.has(temporary), false);
});
