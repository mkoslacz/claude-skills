'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const PAGE = path.resolve(__dirname, '..', '..', '..', 'templates', 'usecases.html');

test('the use-case review page exposes canonical revision, digest and stable IDs without HTML rendering', () => {
  const source = fs.readFileSync(PAGE, 'utf8');
  assert.match(source, /id="uc-contract"/);
  assert.match(source, /data-contract-revision/);
  assert.match(source, /data-contract-digest/);
  assert.match(source, /data-contract-view/);
  assert.match(source, /\^sha256:\[a-f0-9\]\{64\}\$/);
  assert.match(source, /data-stable-ids/);
  assert.match(source, /dropped stable IDs from the canonical contract/);
  assert.match(source, /exactIds\(selectedUsecaseIds, renderedUsecaseIds\)/);
  assert.match(source, /exactIds\(declaredUsecaseIds, stableUsecaseIds\)/);
  assert.match(source, /exactIds\(renderedUsecaseIds, declaredUsecaseIds\)/);
  assert.match(source, /Scoped projection: incomplete and not publish-ready/);
  assert.match(source, /\.textContent\s*=/, 'foreign contract prose must render as text, never innerHTML');
  assert.doesNotMatch(source, /contractEl\.innerHTML|item\.innerHTML/);
});
