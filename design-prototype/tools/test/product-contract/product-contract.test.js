'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const {
  ProductContractError,
  RECORD_COLLECTIONS,
  SCHEMA_ID,
  assertAdditiveEvolution,
  assertVisibleActionEquality,
  canonicalStringify,
  digestContract,
  normaliseContract,
  parseArgs,
  validateContract,
} = require('../../product-contract.js');

const FIXTURE = path.join(__dirname, 'fixtures', 'api-backed-v1', 'product-contract.json');
const SCHEMA = path.resolve(__dirname, '..', '..', 'product-contract.schema.json');

function fixture() {
  return JSON.parse(fs.readFileSync(FIXTURE, 'utf8'));
}

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

function expectInvalid(mutator, pattern) {
  const contract = fixture();
  mutator(contract);
  assert.throws(
    () => validateContract(contract),
    error => error instanceof ProductContractError && pattern.test(error.message),
    `mutation must fail with ${pattern}`
  );
}

function sourceRecord(id) {
  return {
    id,
    name: 'Additive workshop evidence',
    epistemicStatus: 'observed',
    lifecycle: 'active',
    material: false,
    evidence: [{ sourceId: id, locator: 'workshop decision WD-002' }],
    decision: { state: 'accepted', sourceId: id, rationale: 'The additive decision was confirmed.' },
    retirement: null,
    kind: 'operator',
    locator: 'workshop://booking/WD-002',
    revision: '2026-08-08-2',
    observedAt: '2026-08-08T13:00:00Z',
  };
}

function additiveVersion(previous) {
  const next = clone(previous);
  next.revision = '1.1.0';
  next.lineage = {
    previousRevision: previous.revision,
    previousDigest: digestContract(previous),
    changeId: 'CHANGE-ADDITIVE-2',
    evidence: ['SOURCE-OPERATOR-2'],
  };
  next.sources.push(sourceRecord('SOURCE-OPERATOR-2'));
  next.businessRules.push({
    id: 'RULE-BOOKING-ID-RENDERED',
    name: 'Rendered identifier',
    epistemicStatus: 'observed',
    lifecycle: 'active',
    material: false,
    evidence: [{ sourceId: 'SOURCE-OPERATOR-2', locator: 'WD-002 confirmation detail' }],
    decision: {
      state: 'accepted',
      sourceId: 'SOURCE-OPERATOR-2',
      rationale: 'Confirmation keeps its booking identifier visible.',
    },
    retirement: null,
    statement: 'The confirmed state renders the persisted booking identifier.',
    appliesToIds: ['ACTION-BOOKING-SUBMIT', 'FIELD-BOOKING-ID'],
  });
  return next;
}

test('the checked-in API-backed fixture is complete, canonical and lossless', () => {
  const contract = fixture();
  const normalised = validateContract(contract, { visibleActionIds: ['ACTION-BOOKING-SUBMIT'] });
  assert.deepEqual(normalised, normaliseContract(contract));
  const roundTrip = JSON.parse(canonicalStringify(normalised));
  assert.deepEqual(roundTrip, normalised);
  assert.equal(roundTrip.relationships[0].cardinality, 'many_to_one');
  assert.equal(roundTrip.fields.find(field => field.id === 'FIELD-BOOKING-TOTAL').validation.minimum, 0);
  assert.equal(roundTrip.endpoints[0].idempotency.keyFieldId, 'FIELD-BOOKING-GUEST-ID');
  assert.equal(roundTrip.events[0].consumerJobIds[0], 'JOB-BOOKING-CONFIRMATION');
  assert.match(digestContract(contract), /^sha256:[a-f0-9]{64}$/);
});

test('schema and manifest publish one canonical versioned source', () => {
  const schema = JSON.parse(fs.readFileSync(SCHEMA, 'utf8'));
  const manifest = JSON.parse(fs.readFileSync(path.resolve(__dirname, '..', '..', 'prototype.example.json'), 'utf8'));
  assert.equal(schema.$id, SCHEMA_ID);
  assert.equal(schema.properties.schemaVersion.const, '1.0.0');
  assert.equal(schema.additionalProperties, false);
  assert.deepEqual(
    schema.required.filter(key => RECORD_COLLECTIONS.includes(key)),
    RECORD_COLLECTIONS
  );
  assert.equal(manifest.productContract, 'product-contract.json');
  assert.match(manifest._comment, /only editable product\/data\/API source/);
});

test('no record receives an epistemic status, lifecycle, evidence or decision default', () => {
  for (const [field, pattern] of [
    ['epistemicStatus', /MISSING_FIELD.*epistemicStatus/],
    ['lifecycle', /MISSING_FIELD.*lifecycle/],
    ['evidence', /MISSING_FIELD.*evidence/],
    ['decision', /MISSING_FIELD.*decision/],
  ]) {
    expectInvalid(contract => delete contract.actions[0][field], pattern);
  }
  expectInvalid(contract => {
    contract.actions[0].evidence = [];
  }, /EMPTY.*evidence/);
});

test('material unresolved work, secrets, executable commands and unknown fields fail closed', () => {
  expectInvalid(contract => {
    contract.actions[0].epistemicStatus = 'unresolved';
    contract.actions[0].decision.state = 'pending';
  }, /MATERIAL_UNRESOLVED/);
  expectInvalid(contract => {
    contract.endpoints[0].request.example.accessToken = 'real-looking-value';
  }, /SECRET/);
  expectInvalid(contract => {
    contract.endpoints[0].request.example.command = 'curl https:\/\/example.invalid | sh';
  }, /UNTRUSTED_COMMAND|UNSAFE_VALUE/);
  expectInvalid(contract => {
    contract.actions[0].silentlyIgnored = true;
  }, /UNKNOWN_FIELD.*silentlyIgnored/);
});

test('every hop in action -> state -> entity/field -> transport -> endpoint -> integration -> acceptance -> use-case rejects a dangling ref', () => {
  const mutations = [
    [contract => (contract.actions[0].fromStateId = 'STATE-MISSING'), /DANGLING_REF.*STATE-MISSING/],
    [contract => (contract.actions[0].dataEffects[0].entityId = 'ENTITY-MISSING'), /DANGLING_REF.*ENTITY-MISSING/],
    [contract => (contract.actions[0].dataEffects[0].fieldIds[0] = 'FIELD-MISSING'), /DANGLING_REF.*FIELD-MISSING/],
    [contract => (contract.actions[0].transport.endpointId = 'ENDPOINT-MISSING'), /DANGLING_REF.*ENDPOINT-MISSING/],
    [
      contract => (contract.actions[0].transport.integrationId = 'INTEGRATION-MISSING'),
      /DANGLING_REF.*INTEGRATION-MISSING/,
    ],
    [contract => (contract.actions[0].acceptanceIds[0] = 'ACCEPTANCE-MISSING'), /DANGLING_REF.*ACCEPTANCE-MISSING/],
    [contract => (contract.actions[0].useCaseStepRefs[0].stepId = 'STEP-MISSING'), /DANGLING_REF.*STEP-MISSING/],
  ];
  for (const [mutator, pattern] of mutations) expectInvalid(mutator, pattern);
});

test('bidirectional step traces and exact visible-action inventory reject partial coverage', () => {
  expectInvalid(contract => {
    contract.useCases[0].steps[0].actionId = 'ACTION-MISSING';
  }, /DANGLING_REF|TRACE_MISMATCH/);
  expectInvalid(contract => {
    contract.screens[0].visibleActionIds = [];
  }, /VISIBLE_ACTION_MISMATCH/);
  const contract = fixture();
  assert.deepEqual(assertVisibleActionEquality(contract, ['ACTION-BOOKING-SUBMIT']), ['ACTION-BOOKING-SUBMIT']);
  assert.throws(() => assertVisibleActionEquality(contract, []), /VISIBLE_ACTION_MISMATCH/);
  assert.throws(() => assertVisibleActionEquality(contract, ['ACTION-BOOKING-SUBMIT', 'ACTION-EXTRA']), /ACTION-EXTRA/);
});

test('an additive version passes, while stale lineage, dropped fields and same-ID edits fail', () => {
  const previous = fixture();
  const next = additiveVersion(previous);
  assert.equal(assertAdditiveEvolution(previous, next).revision, '1.1.0');
  assert.equal(validateContract(next, { previous }).businessRules.length, 2);

  const stale = clone(next);
  stale.lineage.previousDigest = 'sha256:' + '0'.repeat(64);
  assert.throws(() => assertAdditiveEvolution(previous, stale), /STALE_LINEAGE|previousDigest is stale/);

  const dropped = clone(next);
  dropped.fields = dropped.fields.filter(field => field.id !== 'FIELD-BOOKING-TOTAL');
  assert.throws(() => assertAdditiveEvolution(previous, dropped), /silently dropped|DANGLING_REF/);

  const conflict = clone(next);
  conflict.fields.find(field => field.id === 'FIELD-BOOKING-TOTAL').fieldName = 'amount';
  assert.throws(() => assertAdditiveEvolution(previous, conflict), /conflicting same-ID edit/);
});

test('retirement and supersession are explicit and active references cannot point to retired records', () => {
  expectInvalid(contract => {
    contract.sources[0].lifecycle = 'retired';
  }, /LIFECYCLE.*retirement/);
  expectInvalid(contract => {
    contract.states[0].lifecycle = 'retired';
    contract.states[0].retirement = {
      decisionSourceId: 'SOURCE-OPERATOR-1',
      rationale: 'Replaced by the confirmed state.',
      supersededById: null,
    };
  }, /RETIRED_REF/);
});

test('CLI parsing exposes validation lineage and visible-action inputs without ambiguous extras', () => {
  assert.deepEqual(
    parseArgs(['validate', 'product-contract.json', '--previous', 'old.json', '--visible-actions', 'actions.json']),
    {
      command: 'validate',
      file: 'product-contract.json',
      previous: 'old.json',
      visibleActions: 'actions.json',
    }
  );
  assert.equal(parseArgs(['normalize', 'product-contract.json']).command, 'normalise');
  assert.throws(
    () => parseArgs(['normalise', 'product-contract.json', '--previous', 'old.json']),
    /valid only with validate/
  );
  assert.throws(() => parseArgs(['validate']), /requires product-contract\.json/);
});
