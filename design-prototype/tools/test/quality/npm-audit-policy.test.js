'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  EVIDENCE_SCHEMA,
  NpmAuditPolicyError,
  assertAuditPolicy,
  digest,
  main,
} = require('../../quality/check-npm-audit.js');

const FIXTURES = path.join(__dirname, 'fixtures', 'npm-audit');
const TOOLS_ROOT = path.resolve(__dirname, '..', '..');
const REPOSITORY_ROOT = path.resolve(TOOLS_ROOT, '..', '..');
const EMPTY_POLICY = { exceptions: [], schema: 'design-prototype/npm-audit-policy/v1' };
const NOW = new Date('2026-07-30T00:00:00.000Z');

function audit(name) {
  return JSON.parse(fs.readFileSync(path.join(FIXTURES, name), 'utf8'));
}

function auditFile(name) {
  return path.join(FIXTURES, name);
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

function externalDirectory(t) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'npm-audit-evidence-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  return directory;
}

// CLI cases get a fixture policy, never the live quality/npm-audit-policy.json:
// a real reviewed exception in the live file is UNMATCHED against these fixture
// audits, so coupling the tests to it would redden the suite whenever the
// policy legitimately holds an entry. CI still validates the live policy every
// run by executing the checker against the real npm audit output.
function emptyPolicyFile(directory) {
  const file = path.join(directory, 'empty-policy.json');
  fs.writeFileSync(file, `${JSON.stringify(EMPTY_POLICY)}\n`, { encoding: 'utf8', mode: 0o600 });
  return file;
}

function runChecker(argv) {
  return main(argv, { log: () => {}, now: NOW, root: TOOLS_ROOT });
}

function assertPolicyError(callback, code) {
  assert.throws(callback, error => error instanceof NpmAuditPolicyError && error.code === code);
}

test('dependency-audit policy accepts a normalized clean v2 fixture', () => {
  assert.deepEqual(assertAuditPolicy(audit('clean.json'), EMPTY_POLICY, NOW), {
    advisories: [],
    exceptions: [],
  });
});

test('dependency-audit policy accepts the exact fixture exception', () => {
  assert.deepEqual(assertAuditPolicy(audit('new-advisory.json'), exception(), NOW), {
    advisories: [
      {
        id: '110001',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
      },
    ],
    exceptions: [
      {
        expires: '2026-08-01',
        id: '110001',
        owner: 'tooling-quality',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
        reason: 'fixture-only policy exception',
        reviewed_at: '2026-07-01',
      },
    ],
  });
});

test('dependency-audit policy rejects new, expired, unmatched, and unavailable advisory results', () => {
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
      () => assertAuditPolicy(report, policy, NOW),
      error => error instanceof NpmAuditPolicyError && error.code === code,
      label
    );
  }
});

// CR-65: normalizeAdvisories must fully account for what the report declares,
// not merely for what it happens to be able to map. Each case below is a
// report shape that the pre-fix aggregate guard (`if (Object.keys(vulnerabilities).length
// && !advisories.size)`) let straight through, because either `vulnerabilities`
// was empty (so the `&&` short-circuited) or the unmappable entry was a
// string-form `via` silently `continue`d past.
//
// The middle two cases are deliberately built so each isolates ONE of the two
// accounted-for checks: both carry at least one package with a real,
// successfully-mapped advisory, so the pre-existing "declaredTotal &&
// !advisories.size" aggregate guard cannot be what catches them — only the
// specific check named in the label can. Reverting either check in isolation
// (leaving the other and the aggregate guard intact) reddens exactly the case
// naming it; a fixture without a live advisory elsewhere would let the
// aggregate guard silently cover for the reverted check, exercising nothing.
test('dependency-audit policy raises AUDIT_UNAVAILABLE when the report is internally inconsistent', () => {
  const cases = [
    // The exact probed shape: metadata declares 5 vulnerable packages while
    // the vulnerabilities object that would carry them is empty.
    ['declared total contradicts an empty vulnerabilities object', audit('contradictory-total.json')],
    // Two real, mappable packages are present (so advisories.size > 0
    // regardless), yet metadata.vulnerabilities.total under-declares them as
    // 1 — isolates the total-vs-package-count cross-check specifically.
    ['declared total undercounts the packages actually reported', audit('total-undercount.json')],
    // One package maps cleanly (advisories.size > 0); a second package's
    // sole `via` entry is a string naming no reported package at all —
    // isolates the per-entry via-mapping check specifically.
    ['a string-form via entry names no reported package', audit('dangling-via.json')],
  ];
  for (const [label, report] of cases) {
    assert.throws(
      () => assertAuditPolicy(report, EMPTY_POLICY, NOW),
      error => error instanceof NpmAuditPolicyError && error.code === 'AUDIT_UNAVAILABLE',
      label
    );
  }
});

test('dependency-audit policy accounts for a string-form via chained to another reported package', () => {
  // `chained-package` carries only a string-form via naming `fixture-package`,
  // which is itself a key of `vulnerabilities` and carries the real
  // object-form advisory. The chain reference is validated, not silently
  // dropped, and contributes no advisory of its own — the concrete advisory
  // comes from fixture-package's own entry, exactly as real npm audit output
  // shapes a transitive vulnerability chain.
  assert.deepEqual(assertAuditPolicy(audit('chained-advisory.json'), exception(), NOW), {
    advisories: [
      {
        id: '110001',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
      },
    ],
    exceptions: [
      {
        expires: '2026-08-01',
        id: '110001',
        owner: 'tooling-quality',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
        reason: 'fixture-only policy exception',
        reviewed_at: '2026-07-01',
      },
    ],
  });
});

test('dependency-audit policy requires an owner, review date, and exact package path', () => {
  const missingOwner = exception();
  delete missingOwner.exceptions[0].owner;
  assertPolicyError(() => assertAuditPolicy(audit('new-advisory.json'), missingOwner, NOW), 'POLICY_INVALID');
});

test('dependency-audit checker writes byte-exact external normalized evidence before accepting a clean audit', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'normalized.json');
  const raw = fs.readFileSync(auditFile('clean.json'));

  assert.deepEqual(runChecker([auditFile('clean.json'), emptyPolicyFile(directory), '--normalized-output', output]), {
    advisories: [],
    exceptions: [],
  });

  const evidenceBytes = fs.readFileSync(output);
  const evidence = JSON.parse(evidenceBytes);
  assert.deepEqual(evidence, {
    schema: EVIDENCE_SCHEMA,
    status: 'available',
    raw_audit: { bytes: raw.length, sha256: digest(raw) },
    advisories: [],
  });
  assert.deepEqual(
    evidenceBytes,
    Buffer.from(`${JSON.stringify(evidence)}\n`, 'utf8'),
    'the evidence has one canonical JSON representation and final newline'
  );
  assert.equal(evidenceBytes.at(-1), 0x0a);
  assert.equal(fs.statSync(output).mode & 0o777, 0o600);
  assert.ok(path.relative(REPOSITORY_ROOT, output).startsWith('..'));
  assert.doesNotMatch(evidenceBytes.toString('utf8'), new RegExp(REPOSITORY_ROOT.replaceAll('/', '\\/')));
});

test('dependency-audit checker retains available evidence before a policy refusal', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'unapproved.json');
  const raw = fs.readFileSync(auditFile('new-advisory.json'));

  assertPolicyError(
    () => runChecker([auditFile('new-advisory.json'), emptyPolicyFile(directory), '--normalized-output', output]),
    'UNAPPROVED_ADVISORY'
  );

  assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
    schema: EVIDENCE_SCHEMA,
    status: 'available',
    raw_audit: { bytes: raw.length, sha256: digest(raw) },
    advisories: [
      {
        id: '110001',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
      },
    ],
  });
});

test('dependency-audit checker retains unavailable normalized evidence for incomplete and malformed audit bytes', t => {
  const directory = externalDirectory(t);
  const malformed = path.join(directory, 'malformed-audit.json');
  fs.writeFileSync(malformed, '{this is not JSON}\n', { encoding: 'utf8', mode: 0o600 });
  const cases = [
    ['incomplete', auditFile('unavailable.json')],
    ['malformed', malformed],
  ];

  for (const [label, input] of cases) {
    const output = path.join(directory, `${label}.normalized.json`);
    const raw = fs.readFileSync(input);
    assertPolicyError(
      () => runChecker([input, emptyPolicyFile(directory), '--normalized-output', output]),
      'AUDIT_UNAVAILABLE'
    );
    assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
      schema: EVIDENCE_SCHEMA,
      status: 'unavailable',
      raw_audit: { bytes: raw.length, sha256: digest(raw) },
      advisories: [],
      error_code: 'AUDIT_UNAVAILABLE',
    });
  }
});

test('dependency-audit checker rejects relative, repository, existing, and symlink normalized outputs', t => {
  const directory = externalDirectory(t);
  const existing = path.join(directory, 'existing.json');
  const target = path.join(directory, 'target.json');
  const symlink = path.join(directory, 'symlink.json');
  fs.writeFileSync(existing, 'preserve-existing\n', { encoding: 'utf8', mode: 0o600 });
  fs.writeFileSync(target, 'preserve-symlink-target\n', { encoding: 'utf8', mode: 0o600 });
  fs.symlinkSync(target, symlink);
  const base = [auditFile('clean.json'), emptyPolicyFile(directory), '--normalized-output'];

  for (const output of [
    'relative-normalized.json',
    path.join(REPOSITORY_ROOT, 'normalized-audit-evidence.json'),
    existing,
    symlink,
  ]) {
    assertPolicyError(() => runChecker([...base, output]), 'NORMALIZED_OUTPUT_INVALID');
  }
  assert.equal(fs.readFileSync(existing, 'utf8'), 'preserve-existing\n');
  assert.equal(fs.readFileSync(target, 'utf8'), 'preserve-symlink-target\n');
});
