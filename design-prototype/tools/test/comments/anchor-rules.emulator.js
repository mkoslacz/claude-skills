'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const { assertFails, assertSucceeds, initializeTestEnvironment } = require('@firebase/rules-unit-testing');
const { doc, setDoc } = require('firebase/firestore');

const EMULATOR = process.env.FIRESTORE_EMULATOR_HOST;
const CASES = JSON.parse(
  fs.readFileSync(path.resolve(__dirname, '..', 'fixtures', 'comment-anchor-cases.json'), 'utf8')
);
const BASE = CASES.find(row => row.id === 'valid-centre').anchor;
const clone = value => JSON.parse(JSON.stringify(value));

function expand(value) {
  if (Array.isArray(value)) return value.map(expand);
  if (value && typeof value === 'object') {
    if (value.$number === 'NaN') return Number.NaN;
    if (value.$repeat) return value.$repeat.repeat(value.count);
    if (value.$stateEntries) {
      return Object.fromEntries(Array.from({ length: value.$stateEntries }, (_, index) => [`k${index}`, `v${index}`]));
    }
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, expand(item)]));
  }
  return value;
}

function anchorCase(row) {
  if (Object.prototype.hasOwnProperty.call(row, 'anchor')) return expand(row.anchor);
  return { ...clone(BASE), ...expand(row.mutate || {}) };
}

function threadData(anchor, email = 'reviewer@example.test', uid = 'reviewer') {
  return {
    anchor,
    createdAt: '2026-08-07T12:00:00.000Z',
    createdBy: { email, name: 'Reviewer', uid },
    orphaned: false,
    resolvedAt: null,
    resolvedBy: null,
    status: 'open',
    updatedAt: '2026-08-07T12:00:00.000Z',
  };
}

test(
  'Firestore enforces every common anchor row and documents the dynamic-state Rules gap',
  {
    skip: !EMULATOR,
  },
  async () => {
    const [host, rawPort] = EMULATOR.split(':');
    const projectId = process.env.COMMENT_EMULATOR_PROJECT;
    const environment = await initializeTestEnvironment({
      projectId,
      firestore: { host, port: Number(rawPort) },
    });
    try {
      await environment.withSecurityRulesDisabled(async context => {
        await setDoc(doc(context.firestore(), 'allowed', 'reviewer@example.test'), { user: 'reviewer' });
      });
      const db = environment
        .authenticatedContext('reviewer', {
          email: 'reviewer@example.test',
          email_verified: true,
        })
        .firestore();
      for (const [index, row] of CASES.entries()) {
        const write = setDoc(doc(db, 'prototypes', 'p', 'threads', `anchor-${index}`), threadData(anchorCase(row)));
        if (row.rules) await assertSucceeds(write, row.id);
        else await assertFails(write, row.id);
        if (row.scope === 'common') assert.equal(row.trusted, row.rules, `${row.id}: common parity declaration`);
        else assert.notEqual(row.trusted, row.rules, `${row.id}: stricter trusted boundary is explicit`);
      }
    } finally {
      await environment.cleanup();
    }
  }
);
