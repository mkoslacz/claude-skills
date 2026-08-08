'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');
const { spawnSync } = require('node:child_process');

const TOOLS = path.resolve(__dirname, '..', '..');
const FIXTURE = path.join(TOOLS, 'test', 'product-contract', 'fixtures', 'api-backed-v1', 'product-contract.json');
const { digestContract, validateContract } = require('../../product-contract.js');

function copy(value) {
  return JSON.parse(JSON.stringify(value));
}

function scratch(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-contract-projections-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  fs.mkdirSync(path.join(root, 'tools'));
  for (const file of [
    'build-implementation-spec.js',
    'build-usecases.js',
    'converter-policy.js',
    'product-contract.js',
    'refresh.js',
  ]) {
    fs.copyFileSync(path.join(TOOLS, file), path.join(root, 'tools', file));
  }
  fs.copyFileSync(FIXTURE, path.join(root, 'product-contract.json'));
  fs.writeFileSync(path.join(root, 'checkout.html'), '<!doctype html><title>Checkout</title>\n');
  return root;
}

function run(root) {
  return spawnSync(process.execPath, [path.join(root, 'tools', 'refresh.js'), '--fast', '--only', 'usecases'], {
    cwd: root,
    encoding: 'utf8',
  });
}

function additiveFeature(previous) {
  const next = copy(previous);
  next.revision = '1.1.0';
  next.lineage = {
    previousRevision: previous.revision,
    previousDigest: digestContract(previous),
    changeId: 'CHANGE-FEATURE-INCREMENT-1',
    evidence: ['SOURCE-OPERATOR-1'],
  };
  const feature = copy(previous.features[0]);
  feature.id = 'FEATURE-BOOKING-RECEIPT';
  feature.name = 'Download booking receipt';
  feature.goal = 'Expose the confirmed booking as a downloadable receipt.';
  feature.acceptanceIds = ['ACCEPTANCE-BOOKING-RECEIPT'];
  feature.evidence[0].locator = 'WD-001 receipt feature increment';
  feature.decision.rationale = 'The additive workshop round accepted the receipt handoff.';
  const acceptance = copy(previous.acceptanceCriteria[0]);
  acceptance.id = 'ACCEPTANCE-BOOKING-RECEIPT';
  acceptance.name = 'Receipt is downloadable';
  acceptance.featureId = feature.id;
  acceptance.statement = 'A confirmed booking exposes a downloadable receipt.';
  acceptance.observable = 'The confirmation surface exposes a receipt download.';
  acceptance.behaviorTestRefs = ['behavior/booking-receipt.download.test.js'];
  acceptance.evidence[0].locator = 'WD-001 receipt observable';
  acceptance.decision.rationale = 'A real file download proves the receipt effect.';
  next.features.push(feature);
  next.acceptanceCriteria.push(acceptance);
  return validateContract(next, { previous });
}

test('refresh rebuilds all contract projections after an additive feature and removes stale metadata', t => {
  const root = scratch(t);
  const first = run(root);
  assert.equal(first.status, 0, first.stdout + first.stderr);
  assert.match(first.stdout, /implementation-spec generator|technical projection/);

  const original = validateContract(JSON.parse(fs.readFileSync(path.join(root, 'product-contract.json'), 'utf8')));
  const next = additiveFeature(original);
  fs.writeFileSync(path.join(root, 'product-contract.json'), JSON.stringify(next, null, 2) + '\n');
  const stale = JSON.parse(fs.readFileSync(path.join(root, 'usecases.built.json'), 'utf8'));
  stale.contract.digest = 'sha256:' + '0'.repeat(64);
  fs.writeFileSync(path.join(root, 'usecases.built.json'), JSON.stringify(stale));

  const second = run(root);
  assert.equal(second.status, 0, second.stdout + second.stderr);
  assert.match(second.stdout, /usecases: changed/);
  const expectedDigest = digestContract(next);
  for (const relative of [
    'usecases.json',
    'usecases.built.json',
    'implementation-spec.built.json',
    'implementation-tests.built.json',
    'docs/usecases/captures.manifest.json',
  ]) {
    const payload = JSON.parse(fs.readFileSync(path.join(root, relative), 'utf8'));
    assert.equal(payload.contract.revision, '1.1.0', relative);
    assert.equal(payload.contract.digest, expectedDigest, relative);
    assert.ok(payload.stableIds.features.includes('FEATURE-BOOKING-RECEIPT'), relative);
    assert.ok(payload.stableIds.acceptanceCriteria.includes('ACCEPTANCE-BOOKING-RECEIPT'), relative);
  }
  assert.ok(fs.readFileSync(path.join(root, 'docs', 'implementation-spec.md'), 'utf8').includes(expectedDigest));
  assert.ok(fs.readFileSync(path.join(root, 'docs', 'usecases.md'), 'utf8').includes(expectedDigest));
});
