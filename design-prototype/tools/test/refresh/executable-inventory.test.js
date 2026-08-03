'use strict';

// The disk-derived inventory rule: every executable .js under the tools tree
// must carry a coverage floor in the baseline, so a new file cannot ship
// invisible to the ratchet. Unit fixtures pin the walk and the failure modes;
// the live-tree case pins the shipped baseline against the real repository.

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  ExecutableQualityError,
  assertInventoryFloored,
  listExecutableInventory,
} = require('../../quality/check-node-coverage.js');

const TOOLS_ROOT = path.resolve(__dirname, '..', '..');

function baseline(requiredFiles) {
  return {
    schema: 'design-prototype/executable-quality-baseline/v1',
    node: {
      minimum_tests: 1,
      required_files: requiredFiles,
    },
  };
}

function fixtureTree(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'executable-inventory-test-'));
  t.after(() => fs.rmSync(root, { force: true, recursive: true }));
  const write = relative => {
    const file = path.join(root, ...relative.split('/'));
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, "'use strict';\n");
  };
  write('a.js');
  write('sub/b.js');
  write('eslint.config.js');
  write('prettier.config.cjs');
  write('notes.md');
  write('test/deep/skipped.test.js');
  write('node_modules/dependency/index.js');
  return root;
}

test('the executable inventory walks the disk and skips only the named exclusions', t => {
  const root = fixtureTree(t);
  assert.deepEqual(listExecutableInventory(root), ['a.js', 'sub/b.js']);
});

test('a floored inventory passes and a missing floor names the unlisted file', t => {
  const root = fixtureTree(t);
  const inventory = listExecutableInventory(root);
  const floors = { branches: 0, functions: 0, lines: 0 };
  assertInventoryFloored(baseline({ 'a.js': floors, 'b.js': floors }), inventory);
  assert.throws(
    () => assertInventoryFloored(baseline({ 'a.js': floors }), inventory),
    error =>
      error instanceof ExecutableQualityError &&
      error.code === 'INVENTORY_UNFLOORED' &&
      /sub\/b\.js/.test(error.message)
  );
});

test('two inventory files sharing one coverage-report name fail loudly', () => {
  const floors = { branches: 0, functions: 0, lines: 0 };
  assert.throws(
    () => assertInventoryFloored(baseline({ 'b.js': floors }), ['b.js', 'sub/b.js']),
    error =>
      error instanceof ExecutableQualityError &&
      error.code === 'INVENTORY_AMBIGUOUS' &&
      /b\.js and sub\/b\.js/.test(error.message)
  );
});

test('the shipped baseline floors every executable file in the live tools tree', () => {
  const inventory = listExecutableInventory(TOOLS_ROOT);
  assert.ok(inventory.includes('refresh.js'), 'refresh.js must be part of the executable inventory');
  assert.ok(inventory.includes('quality/check-node-coverage.js'), 'quality checkers are inventory too');
  assert.ok(!inventory.includes('eslint.config.js'), 'lint configuration stays excluded');
  assert.ok(
    inventory.every(file => !file.startsWith('test/') && !file.startsWith('node_modules/')),
    'test and dependency trees stay excluded'
  );
  const shipped = JSON.parse(
    fs.readFileSync(path.join(TOOLS_ROOT, 'quality', 'executable-quality-baseline.json'), 'utf8')
  );
  assertInventoryFloored(shipped, inventory);
});
