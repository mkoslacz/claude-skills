'use strict';

// The .fig export end to end, on a donor this repository can ship.
//
// generate-fig.js refuses to run without a schema donor, and no .fig ever shipped
// here, so the flagship export had no executable verification path: the round trip
// had only ever been proven by hand, against a donor built for one audit session.
// fixtures/synthetic-donor.fig.base64 is that donor, committed — a fig-kiwi
// container carrying one deflate-raw kiwi schema chunk and nothing else. It is
// generated from fixtures/synthetic-donor.kiwi (see the note in that file), holds
// no design content, and contains no bytes exported from Figma.
//
// What this proves: the container path. Donor validation, schema compilation,
// message encoding, the zstd data chunk, the zip archive, and recovery of the tree
// through decode.js and inspect.js.
//
// What this cannot prove: that the result opens in real Figma. Figma's importer
// accepts only Figma's own schema, and these are not its type ids. Importing into
// Figma with a real donor stays a manual acceptance step — design-prototype/SKILL.md
// names it as one.

const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const pako = require('pako');
const {
  compileSchema,
  decodeBinarySchema,
  encodeBinarySchema,
  parseSchema,
  prettyPrintSchema,
} = require('kiwi-schema');

const { CONVERTER_RESOURCE_BUDGET, ConverterBudgetError } = require('../../converter-policy.js');
const decode = require('../../decode.js');
const { GenerateFigError, createDependencies, main: generateFig } = require('../../generate-fig.js');
const { inspectNodes } = require('../../inspect.js');

const FIXTURES = path.join(__dirname, 'fixtures');
const DONOR_VERSION = 1;
// zstd frame magic. generate-fig documents that a deflate data chunk makes Figma
// hang at "0 of 1 files" with no error, so the codec is a load-bearing invariant.
const ZSTD_MAGIC = '28b52ffd';

function fixtureDonor() {
  const encoded = fs.readFileSync(path.join(FIXTURES, 'synthetic-donor.fig.base64'), 'utf8');
  return Buffer.from(encoded.replace(/\s+/g, ''), 'base64');
}

// The regeneration recipe documented in synthetic-donor.kiwi, run here so the
// committed fixture and its source cannot drift apart unnoticed.
function donorFromSource() {
  const source = fs.readFileSync(path.join(FIXTURES, 'synthetic-donor.kiwi'), 'utf8');
  const chunk = Buffer.from(pako.deflateRaw(Buffer.from(encodeBinarySchema(parseSchema(source)))));
  const head = Buffer.alloc(16);
  head.write('fig-kiwi', 0, 'latin1');
  head.writeUInt32LE(DONOR_VERSION, 8);
  head.writeUInt32LE(chunk.length, 12);
  return Buffer.concat([head, chunk]);
}

function schemaChunkOf(donor) {
  assert.equal(donor.subarray(0, 8).toString('latin1'), 'fig-kiwi', 'donor must carry the fig-kiwi magic');
  assert.equal(donor.readUInt32LE(8), DONOR_VERSION);
  const length = donor.readUInt32LE(12);
  assert.equal(donor.length, 16 + length, 'the donor must hold exactly one chunk — a schema, no design data');
  return donor.subarray(16, 16 + length);
}

function rgb(r, g, b) {
  return { r: r / 255, g: g / 255, b: b / 255, a: 1 };
}

function boxNode(id, parent, name, rect, background) {
  return {
    bg: background,
    borders: {},
    clips: parent === null,
    id,
    name,
    opacity: 1,
    parent,
    radius: [0, 0, 0, 0],
    rect,
    shadows: [],
    type: 'box',
  };
}

function textNode(id, parent, rect, text, weight, color) {
  return {
    align: 'left',
    color,
    decoration: 'none',
    font: { family: 'Inter', italic: false, size: 18, weight },
    id,
    letterSpacing: 0,
    lineHeight: 24,
    parent,
    rect,
    text,
    transform: 'none',
    type: 'text',
  };
}

const HOME_TEXT = 'Synthetic donor round trip';
const DETAIL_TEXT = 'Second frame keeps the node count honest';

// Two frames, five DOM nodes: enough to pin the per-frame node arithmetic and the
// row layout without turning the fixture into a prototype of its own.
const DUMPS = {
  detail: [
    boxNode('detail-body', null, 'Detail', { h: 160, w: 320, x: 0, y: 0 }, rgb(247, 247, 247)),
    textNode('detail-copy', 'detail-body', { h: 20, w: 280, x: 20, y: 20 }, DETAIL_TEXT, 400, rgb(17, 17, 17)),
  ],
  home: [
    boxNode('home-body', null, 'Home', { h: 200, w: 320, x: 0, y: 0 }, rgb(255, 255, 255)),
    boxNode('home-card', 'home-body', 'card', { h: 96, w: 288, x: 16, y: 16 }, rgb(51, 102, 204)),
    textNode('home-title', 'home-card', { h: 24, w: 200, x: 24, y: 24 }, HOME_TEXT, 600, rgb(255, 255, 255)),
  ],
};

function prototypeRoot(t, donor) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'fig-export-round-trip-')));
  t.after(() => fs.rmSync(root, { force: true, recursive: true }));
  fs.mkdirSync(path.join(root, 'tools', '.schema'), { recursive: true });
  fs.mkdirSync(path.join(root, 'tools', 'dumps'), { recursive: true });
  fs.writeFileSync(path.join(root, 'tools', '.schema', 'canvas.fig'), donor);
  for (const [id, nodes] of Object.entries(DUMPS)) {
    fs.writeFileSync(path.join(root, 'tools', 'dumps', 'dump-' + id + '.json'), JSON.stringify(nodes));
  }
  fs.writeFileSync(
    path.join(root, 'prototype.json'),
    JSON.stringify({
      background: '#f2f1f0',
      canvasName: 'Synthetic',
      dumpDir: 'tools/dumps',
      fileName: 'Synthetic',
      out: 'prototype.fig',
      rows: [
        {
          frames: [
            { id: 'home', name: 'Home' },
            { id: 'detail', name: 'Detail' },
          ],
          label: 'screens',
        },
      ],
      schemaFrom: 'tools/.schema/canvas.fig',
    })
  );
  return root;
}

test('the committed synthetic donor satisfies the donor contract and is regenerable from its kiwi source', () => {
  const donor = fixtureDonor();
  const chunk = schemaChunkOf(donor);

  // Exactly what generate-fig's schemaSource path does with it.
  const schema = compileSchema(decodeBinarySchema(pako.inflateRaw(chunk)));
  assert.equal(typeof schema.encodeMessage, 'function');
  assert.equal(typeof schema.decodeMessage, 'function');

  // Regenerating from the source yields the same schema. Compared as the decoded
  // schema rather than as bytes, so a pako or kiwi patch bump that re-packs the
  // same definition is not reported as fixture drift.
  const rebuilt = decodeBinarySchema(pako.inflateRaw(schemaChunkOf(donorFromSource())));
  assert.equal(prettyPrintSchema(rebuilt), prettyPrintSchema(decodeBinarySchema(pako.inflateRaw(chunk))));

  // The donor is schema-only: no message payload can be read out of it.
  assert.equal(donor.length, 16 + chunk.length);
});

test('generate-fig builds a real .fig from the committed donor and decode recovers the tree', t => {
  const donor = fixtureDonor();
  const donorChunk = schemaChunkOf(donor);
  const root = prototypeRoot(t, donor);
  const logs = [];

  const result = generateFig([path.join(root, 'prototype.json')], {
    log: (...parts) => logs.push(parts.join(' ')),
    warn: (...parts) => logs.push(parts.join(' ')),
  });

  assert.equal(result.frames, 2);
  assert.equal(result.output, path.join(root, 'prototype.fig'));
  assert.ok(
    logs.some(line => line === 'schema ok, fig version ' + DONOR_VERSION),
    'the donor must pass the generator schema check: ' + JSON.stringify(logs)
  );

  const archive = execFileSync('unzip', ['-Z1', result.output], { encoding: 'utf8' })
    .split('\n')
    .filter(Boolean)
    .sort();
  assert.deepEqual(archive, ['canvas.fig', 'images/', 'meta.json', 'thumbnail.png']);

  const extracted = path.join(root, 'extracted');
  fs.mkdirSync(extracted);
  execFileSync('unzip', ['-o', '-j', result.output, 'canvas.fig', '-d', extracted], { stdio: 'ignore' });
  const canvas = fs.readFileSync(path.join(extracted, 'canvas.fig'));

  const parsed = decode.parseFig(canvas);
  assert.equal(parsed.magic, 'fig-kiwi');
  assert.equal(parsed.version, DONOR_VERSION);
  assert.equal(parsed.chunks.length, 2, 'a canvas is exactly one schema chunk plus one data chunk');
  assert.deepEqual(parsed.chunks[0], donorChunk, 'the schema chunk is passed through byte for byte');
  assert.equal(parsed.chunks[1].subarray(0, 4).toString('hex'), ZSTD_MAGIC, 'the data chunk must be zstd');

  const decoded = decode.decodeCanvas(canvas, decode.createDependencies(), CONVERTER_RESOURCE_BUDGET, 4);
  // 2 frames of 3 and 2 DOM nodes, plus the document and the canvas.
  assert.equal(decoded.nodeChanges.length, 7);
  assert.deepEqual(
    decoded.nodeChanges.map(node => node.type),
    ['DOCUMENT', 'CANVAS', 'FRAME', 'FRAME', 'TEXT', 'FRAME', 'TEXT']
  );
  assert.deepEqual(
    decoded.nodeChanges.filter(node => node.textData).map(node => node.textData.characters),
    [HOME_TEXT, DETAIL_TEXT]
  );
  for (const line of ['ROOT [DOCUMENT] Document id=0:0', '[FRAME] "Home" 320x200', '[FRAME] "Detail" 320x160']) {
    assert.ok(decoded.treeText.includes(line), 'tree summary is missing ' + line + '\n' + decoded.treeText);
  }

  // The documented next hop: decode writes the artifacts, inspect reads them.
  decode.main([extracted], { log: () => {} });
  const inspected = inspectNodes(extracted);
  assert.deepEqual(Object.fromEntries(inspected.types), { CANVAS: 1, DOCUMENT: 1, FRAME: 3, TEXT: 2 });
  assert.deepEqual(Object.fromEntries(inspected.fonts), { 'Inter / Regular': 1, 'Inter / SemiBold': 1 });
  assert.deepEqual(Object.fromEntries(inspected.colors), {
    '#111111': 1,
    '#3366cc': 1,
    '#f7f7f7': 1,
    '#ffffff': 2,
  });
});

// CR-11: generate-fig used to read the schema donor and inflate its chunk 0 with no
// ceiling at all — a 305,761-byte deflate-raw stream expanded 1029x to 314 MB with no
// error, and every JSON.parse(fs.readFileSync(...)) site threw a bare, file-less
// SyntaxError on malformed input. These three tests prove the bound without ever
// constructing a real multi-hundred-megabyte bomb fixture, following the same
// budget-shrinking shape as decode.test.js's own
// 'decompression is capped at the named converter budget without a real .fig fixture'.

test('a malformed manifest fails with GenerateFigError naming the manifest path, not a bare SyntaxError', t => {
  const root = prototypeRoot(t, fixtureDonor());
  const manifestPath = path.join(root, 'prototype.json');
  fs.writeFileSync(manifestPath, '{ not valid json');

  assert.throws(
    () => generateFig([manifestPath], { log: () => {}, warn: () => {} }),
    error => {
      assert.ok(error instanceof GenerateFigError, 'expected GenerateFigError, got ' + error.constructor.name);
      assert.equal(error instanceof SyntaxError, false, 'a SyntaxError must never reach the caller unwrapped');
      assert.ok(error.message.includes(manifestPath), 'message does not name the manifest path: ' + error.message);
      return true;
    }
  );
});

test('a schema donor over the converter maxInputBytes budget is refused before schema compilation', t => {
  const donor = fixtureDonor();
  const root = prototypeRoot(t, donor);

  assert.throws(
    () =>
      generateFig([path.join(root, 'prototype.json')], {
        budget: { ...CONVERTER_RESOURCE_BUDGET, maxInputBytes: donor.length - 1 },
        log: () => {},
        warn: () => {},
      }),
    error => error instanceof ConverterBudgetError && error.limit === 'maxInputBytes'
  );
});

test('chunk-0 decompression is capped at the named converter budget without a real bomb fixture', t => {
  const root = prototypeRoot(t, fixtureDonor());

  // A stubbed codec stands in for a real multi-hundred-megabyte inflate bomb, exactly
  // as decode.test.js's own budget test does — the assertion is that the *budget* is
  // enforced, not that a particular byte count is produced by a particular donor.
  assert.throws(
    () =>
      generateFig([path.join(root, 'prototype.json')], {
        budget: { ...CONVERTER_RESOURCE_BUDGET, maxDecompressedBytes: 3 },
        log: () => {},
        warn: () => {},
        zlib: { inflateRawSync: () => Buffer.alloc(10) },
      }),
    error => error instanceof ConverterBudgetError && error.limit === 'maxDecompressedBytes'
  );
});

test('the budget is an injectable override that defaults to CONVERTER_RESOURCE_BUDGET', () => {
  assert.equal(createDependencies().budget, CONVERTER_RESOURCE_BUDGET);
  const overridden = createDependencies({ budget: { maxInputBytes: 1 } });
  assert.deepEqual(overridden.budget, { maxInputBytes: 1 });
});
