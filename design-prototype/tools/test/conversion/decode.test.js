'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');

const { CONVERTER_RESOURCE_BUDGET, ConverterBudgetError } = require('../../converter-policy.js');
const {
  DecodeError,
  buildTreeSummary,
  createTraversalState,
  decodeCanvas,
  inflateBounded,
  parseFig,
  sanitize,
  summaryDepth,
} = require('../../decode.js');

function budget(overrides) {
  return { ...CONVERTER_RESOURCE_BUDGET, ...overrides };
}

function fig(chunks) {
  const header = Buffer.alloc(12);
  header.write('fig-kiwi', 0, 'latin1');
  header.writeUInt32LE(1, 8);
  return Buffer.concat(
    [header].concat(
      chunks.flatMap(chunk => {
        const length = Buffer.alloc(4);
        length.writeUInt32LE(chunk.length);
        return [length, chunk];
      })
    )
  );
}

function node(localID, parentLocalID = null) {
  return {
    guid: { sessionID: 0, localID },
    name: 'node-' + localID,
    parentIndex: parentLocalID == null ? undefined : { guid: { sessionID: 0, localID: parentLocalID }, position: 'a' },
    type: 'FRAME',
  };
}

test('fig framing rejects truncated input before a decompressor or schema sees it', () => {
  assert.throws(() => parseFig(Buffer.from('too short')), DecodeError);
  const truncated = Buffer.concat([fig([]), Buffer.from([4, 0, 0, 0, 1])]);
  assert.throws(
    () => parseFig(truncated),
    error => error instanceof DecodeError && error.code === 'FIG_MALFORMED'
  );
});

test('fig framing limits chunk headers before they can grow an unbounded chunks array', () => {
  assert.throws(
    () => parseFig(fig([Buffer.alloc(0), Buffer.alloc(0), Buffer.alloc(0)]), budget({ maxCanvasChunks: 2 })),
    error => error instanceof ConverterBudgetError && error.limit === 'maxCanvasChunks'
  );
});

test('decompression is capped at the named converter budget without a real .fig fixture', () => {
  const deps = {
    zlib: {
      inflateRawSync: () => Buffer.alloc(4),
      inflateSync: () => {
        throw new Error('not used');
      },
      zstdDecompressSync: () => {
        throw new Error('not used');
      },
    },
  };
  assert.throws(
    () => inflateBounded(Buffer.from('x'), 'data chunk', deps, budget({ maxDecompressedBytes: 3 })),
    error => error instanceof ConverterBudgetError && error.limit === 'maxDecompressedBytes'
  );
});

test('decoded trees retain the compatible default summary depth of one while using iterative bounded traversal', () => {
  const nodes = [node(0), node(1, 0), node(2, 1), node(3, 2)];
  const defaultSummary = buildTreeSummary(nodes);
  assert.deepEqual(defaultSummary.lines, [
    'ROOT [FRAME] node-0 id=0:0',
    '[FRAME] "node-1"  id=0:1',
    '  [FRAME] "node-2"  id=0:2',
  ]);
  const zeroDepth = buildTreeSummary(nodes, CONVERTER_RESOURCE_BUDGET, 0);
  assert.deepEqual(zeroDepth.lines, ['ROOT [FRAME] node-0 id=0:0', '[FRAME] "node-1"  id=0:1']);
  assert.throws(() => summaryDepth(-1), DecodeError);
  assert.throws(
    () => buildTreeSummary(nodes, budget({ maxGraphDepth: 1 }), 2),
    error => error instanceof ConverterBudgetError && error.limit === 'maxGraphDepth'
  );
});

test('decoded values reject hostile depth before JavaScript recursion can become unbounded', () => {
  const state = createTraversalState(budget({ maxGraphDepth: 2, maxTraversalSteps: 100 }));
  assert.throws(
    () => sanitize({ one: { two: { three: true } } }, state),
    error => error instanceof ConverterBudgetError && error.limit === 'maxGraphDepth'
  );
});

test('bounded decode keeps valid output shape and rejects an over-sized promoted result before writing', () => {
  const nodeChanges = [node(0), node(1, 0)];
  const deps = {
    compileSchema: () => ({ decodeMessage: () => ({ blobs: [], nodeChanges }) }),
    decodeBinarySchema: bytes => bytes,
    zlib: {
      inflateRawSync: bytes => bytes,
      inflateSync: () => {
        throw new Error('wrong codec');
      },
      zstdDecompressSync: () => {
        throw new Error('wrong codec');
      },
    },
  };
  const decoded = decodeCanvas(
    fig([Buffer.from('schema'), Buffer.from('data')]),
    deps,
    budget({ maxResultBytes: 10_000 })
  );
  assert.match(decoded.nodesJsonl, /"_id":"0:0"/);
  assert.match(decoded.treeText, /node-1/);
  assert.throws(
    () => decodeCanvas(fig([Buffer.from('schema'), Buffer.from('data')]), deps, budget({ maxResultBytes: 2 })),
    error => error instanceof ConverterBudgetError && error.limit === 'maxResultBytes'
  );

  const oversizedField = [{ ...node(0), name: 'x'.repeat(20) }];
  const oversizedDeps = {
    ...deps,
    compileSchema: () => ({ decodeMessage: () => ({ blobs: [], nodeChanges: oversizedField }) }),
  };
  assert.throws(
    () =>
      decodeCanvas(fig([Buffer.from('schema'), Buffer.from('data')]), oversizedDeps, budget({ maxResultBytes: 100 })),
    error => error instanceof ConverterBudgetError && error.limit === 'maxResultBytes'
  );
});
