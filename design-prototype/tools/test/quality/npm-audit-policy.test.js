'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const { NpmAuditPolicyError, assertAuditPolicy } = require('../../quality/check-npm-audit.js');

const FIXTURES = path.join(__dirname, 'fixtures', 'npm-audit');
const EMPTY_POLICY = { exceptions: [], schema: 'design-prototype/npm-audit-policy/v1' };

function audit(name) {
  return JSON.parse(fs.readFileSync(path.join(FIXTURES, name), 'utf8'));
}

function exception(overrides = {}) {
  return {
    exceptions: [
      {
        expires: '2026-08-01',
        id: '110001',
        owner: 'tooling-quality',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
        reason: 'fixture-only policy exception',
        reviewed_at: '2026-07-01',
        ...overrides,
      },
    ],
    schema: 'design-prototype/npm-audit-policy/v1',
  };
}

test('dependency-audit policy accepts a normalized clean v2 fixture', () => {
  assert.deepEqual(assertAuditPolicy(audit('clean.json'), EMPTY_POLICY, new Date('2026-07-30T00:00:00.000Z')), {
    advisories: [],
    exceptions: [],
  });
});

test('dependency-audit policy rejects new, expired, unmatched, and unavailable advisory results', () => {
  const now = new Date('2026-07-30T00:00:00.000Z');
  const cases = [
    ['new', audit('new-advisory.json'), EMPTY_POLICY, 'UNAPPROVED_ADVISORY'],
    ['expired', audit('new-advisory.json'), exception({ expires: '2026-07-29' }), 'EXPIRED_EXCEPTION'],
    ['unmatched', audit('clean.json'), exception(), 'UNMATCHED_EXCEPTION'],
    [
      'scope mismatch',
      audit('new-advisory.json'),
      exception({ path: 'node_modules/other-package' }),
      'ADVISORY_SCOPE_MISMATCH',
    ],
    ['unavailable', audit('unavailable.json'), EMPTY_POLICY, 'AUDIT_UNAVAILABLE'],
  ];
  for (const [label, report, policy, code] of cases) {
    assert.throws(
      () => assertAuditPolicy(report, policy, now),
      error => error instanceof NpmAuditPolicyError && error.code === code,
      label
    );
  }
});

test('dependency-audit policy requires an owner, review date, and exact package path', () => {
  const missingOwner = exception();
  delete missingOwner.exceptions[0].owner;
  assert.throws(
    () => assertAuditPolicy(audit('new-advisory.json'), missingOwner, new Date('2026-07-30T00:00:00.000Z')),
    error => error instanceof NpmAuditPolicyError && error.code === 'POLICY_INVALID'
  );
});
