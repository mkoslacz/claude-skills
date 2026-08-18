'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  ConverterPolicyError,
  EXECUTION_OPT_IN,
  assertSafeIdentifier,
  describeUntrustedValue,
  executionOptInGranted,
  resolveContainedPath,
  resolveGenerationManifest,
} = require('../../converter-policy.js');
const { frameQueue, main } = require('../../dump-frames.js');
const { ToolError, validateMatrix } = require('../../build-usecases.js');
const { ImplementationSpecError, contained, contractPath } = require('../../build-implementation-spec.js');
const { INVENTORY_ROOT, listExecutableInventory } = require('../../quality/check-node-coverage.js');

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

// The execution decision recorded in this module: no file in a prototype root is
// trusted to say what runs, so the exception names the invocation. Consent must
// therefore come from something the prototype root cannot write, and must be an
// affirmative value rather than merely a defined one.
test('the execution opt-in is granted by the invocation and never by a defined-but-declining value', () => {
  assert.deepEqual(Object.keys(EXECUTION_OPT_IN).sort(), ['env', 'flag']);
  assert.equal(Object.isFrozen(EXECUTION_OPT_IN), true);

  assert.equal(executionOptInGranted({ flag: true, env: {} }), true);
  assert.equal(executionOptInGranted({ env: { [EXECUTION_OPT_IN.env]: '1' } }), true);
  assert.equal(executionOptInGranted({ env: { [EXECUTION_OPT_IN.env]: 'yes' } }), true);
  assert.equal(executionOptInGranted({ env: { [EXECUTION_OPT_IN.env]: ' TRUE ' } }), true);

  for (const value of ['', ' ', '0', 'false', 'FALSE', 'No', ' off ']) {
    assert.equal(
      executionOptInGranted({ env: { [EXECUTION_OPT_IN.env]: value } }),
      false,
      `${JSON.stringify(value)} is not consent`
    );
  }
  // A flag is granted by being exactly true, so a value that merely looks set —
  // the shape an options bag picks up from an unrelated key — is not consent.
  for (const flag of [undefined, null, 0, '', 'false', 'true', 1, {}]) {
    assert.equal(executionOptInGranted({ flag, env: {} }), false, `${JSON.stringify(flag)} is not consent`);
  }
  assert.equal(executionOptInGranted({ env: {} }), false);

  // Asked nothing at all, it asks the process environment — the production call,
  // where no options object is supplied and the answer must still default to no.
  const exported = process.env[EXECUTION_OPT_IN.env];
  try {
    delete process.env[EXECUTION_OPT_IN.env];
    assert.equal(executionOptInGranted(), false);
    process.env[EXECUTION_OPT_IN.env] = '1';
    assert.equal(executionOptInGranted(), true);
  } finally {
    if (exported === undefined) delete process.env[EXECUTION_OPT_IN.env];
    else process.env[EXECUTION_OPT_IN.env] = exported;
  }
});

// Refusing a value means reporting it, and a refused value is still untrusted: it
// reaches a terminal, so it may not carry its own escape sequences there.
test('an untrusted value is echoed quoted, control-escaped, and bounded', () => {
  assert.equal(describeUntrustedValue('node tools/capture-previews.js'), '"node tools/capture-previews.js"');
  assert.equal(describeUntrustedValue('say "hi"'), '"say \\"hi\\""');

  const ansi = describeUntrustedValue('\u001b[2Jclear\u0007 \u007f \u009b31m');
  const controlFree = [...ansi].every(character => {
    const code = character.codePointAt(0);
    return code > 0x1f && (code < 0x7f || code > 0x9f);
  });
  assert.equal(controlFree, true, ansi);
  assert.equal(ansi.includes('\\u001b'), true, ansi);
  assert.equal(ansi.includes('\\u007f'), true, ansi);
  assert.equal(ansi.includes('\\u009b'), true, ansi);

  const long = describeUntrustedValue('x'.repeat(400));
  assert.equal(long.length < 400, true, String(long.length));
  assert.equal(long.endsWith('..."'), true, long);
  assert.equal(describeUntrustedValue('abcd', 2), '"ab..."');
  assert.equal(describeUntrustedValue('ab', 2), '"ab"');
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

// One prototype root holding both cases the delegation has to get right at once: a
// nested file that is genuinely inside it, and a file that only looks inside because
// a symlink says so. A containment change that refuses the escape and also refuses
// the nested path has broken the pipeline it was meant to protect, so both directions
// are asserted against the same root.
function rootWithAnEscape(t) {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), 'containment-owner-'));
  t.after(() => fs.rmSync(base, { force: true, recursive: true }));
  const root = path.join(base, 'prototype');
  const outside = path.join(base, 'outside');
  fs.mkdirSync(path.join(root, 'pages'), { recursive: true });
  fs.mkdirSync(outside);
  fs.writeFileSync(path.join(root, 'pages', 'checkout.html'), '<html>nested</html>');
  fs.writeFileSync(path.join(outside, 'escape.html'), '<html>outside</html>');
  fs.symlinkSync(path.join(outside, 'escape.html'), path.join(root, 'escape.html'));
  return root;
}

function matrixNaming(screens) {
  return {
    states: { language: { doc: 'Interface language.', options: { en: { doc: 'English.' } } } },
    usecases: [
      {
        id: 'UC-01',
        name: 'Checkout',
        story: 'As a buyer I complete a purchase.',
        rules: [],
        screens,
        state: { language: 'en' },
      },
    ],
  };
}

test('the use-case matrix refuses a screen that escapes the prototype root through a symlink', t => {
  const root = rootWithAnEscape(t);

  assert.deepEqual(validateMatrix(matrixNaming(['pages/checkout.html']), root), matrixNaming(['pages/checkout.html']));

  assert.throws(
    () => validateMatrix(matrixNaming(['escape.html']), root),
    error => {
      assert.ok(error instanceof ToolError, String(error));
      assert.match(error.message, /resolves through a symlink outside the prototype root/);
      assert.match(error.message, /"escape\.html"/);
      return true;
    }
  );

  // A caller mistake is not a matrix defect: the boundary's TypeError travels out
  // untouched rather than being collected as one more thing wrong with the manifest.
  assert.throws(() => validateMatrix(matrixNaming(['pages/checkout.html']), ''), TypeError);
});

test('the implementation-spec entry point refuses a contract path that escapes through a symlink', t => {
  const root = rootWithAnEscape(t);

  assert.equal(contractPath(root, 'pages/checkout.html'), path.join(root, 'pages', 'checkout.html'));

  assert.throws(
    () => contractPath(root, 'escape.html'),
    error => {
      assert.ok(error instanceof ImplementationSpecError, String(error));
      assert.equal(error.code, 'PATH_INVALID');
      assert.match(error.message, /--contract resolves through a symlink outside the prototype root/);
      return true;
    }
  );
  assert.throws(
    () => contained(root, '../outside/escape.html', '--out'),
    error => {
      assert.ok(error instanceof ImplementationSpecError, String(error));
      assert.equal(error.code, 'PATH_INVALID');
      // The policy's own reason survives the translation; only its code is dropped,
      // because ImplementationSpecError already prefixes one.
      assert.equal(error.message, 'PATH_INVALID: --out must not contain traversal components');
      return true;
    }
  );

  // A missing root is the caller's bug, not an invalid path, so it is rethrown as
  // itself instead of being relabelled PATH_INVALID.
  assert.throws(() => contained('', 'product-contract.json', '--contract'), TypeError);
});

// A hand-written containment decision: a prefix comparison against a root plus the
// platform separator, or against a parent-directory hop. Both are the form
// resolveContainedPath exists to own, and CR-13 measured what a second copy costs —
// build-usecases.js's variant had no realpath check, so a symlink escape was accepted
// and its PNG was committed by the shipped refresh workflow.
const HAND_WRITTEN_CONTAINMENT = /\.startsWith\(\s*(?:[^)]*\bpath\.sep\b|['"`]\.\.)/;

// Reviewed exemptions, each naming its file and why its comparison is not the class
// this boundary owns. Every entry is self-invalidating in both directions: the day
// the named file stops carrying a comparison the entry fails, and so does an entry
// naming a file the inventory no longer contains — a waiver can never outlive the
// reason it was granted and quietly hide a real re-implementation behind it.
const CONTAINMENT_EXEMPTIONS = {
  'tools/quality/evidence-utils.js':
    'inside() serves the coverage ratchet over paths this repository itself produces, not ' +
    'untrusted prototype input, and the ratchet must not depend on the pipeline it measures.',
};

test('no pipeline tool re-implements the containment check converter-policy.js owns', () => {
  const subjects = listExecutableInventory(INVENTORY_ROOT).filter(
    file => file.startsWith('tools/') && file !== 'tools/converter-policy.js'
  );
  assert.ok(subjects.length > 0, 'the inventory walk produced no pipeline tool to sweep');
  // The sweep is only worth its assertion if it reaches the two files the finding
  // named; a walk that silently stops matching would otherwise pass on an empty read.
  for (const named of ['tools/build-usecases.js', 'tools/build-implementation-spec.js']) {
    assert.ok(subjects.includes(named), `${named} is missing from the swept inventory`);
  }
  for (const exempted of Object.keys(CONTAINMENT_EXEMPTIONS)) {
    assert.ok(subjects.includes(exempted), `${exempted} is exempted but no longer in the inventory`);
  }

  const offenders = [];
  for (const file of subjects) {
    const source = fs.readFileSync(path.join(INVENTORY_ROOT, file), 'utf8');
    const handWritten = HAND_WRITTEN_CONTAINMENT.test(source);
    const reason = CONTAINMENT_EXEMPTIONS[file];
    if (reason) {
      assert.ok(handWritten, `${file} no longer needs its exemption — delete the entry (${reason})`);
      continue;
    }
    if (handWritten) offenders.push(file);
  }
  assert.deepEqual(offenders, [], `these tools must call resolveContainedPath instead: ${offenders.join(', ')}`);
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
