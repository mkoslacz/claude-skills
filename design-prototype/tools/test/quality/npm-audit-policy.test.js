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
  normalizeAdvisories,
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

function captureFiles(directory, overrides = {}) {
  const stderr = overrides.stderr === undefined ? Buffer.alloc(0) : Buffer.from(overrides.stderr);
  const status = overrides.status === undefined ? Buffer.from('0\n') : Buffer.from(overrides.status);
  const stderrPath = overrides.stderrPath || path.join(directory, 'audit.stderr');
  const statusPath = overrides.statusPath || path.join(directory, 'audit.status');
  if (!overrides.stderrPath) fs.writeFileSync(stderrPath, stderr, { mode: 0o600 });
  if (!overrides.statusPath) fs.writeFileSync(statusPath, status, { mode: 0o600 });
  return { status, statusPath, stderr, stderrPath };
}

function checkerArguments(stdoutPath, policyPath, output, capture) {
  return [
    stdoutPath,
    policyPath,
    '--stderr',
    capture.stderrPath,
    '--exit-status',
    capture.statusPath,
    '--normalized-output',
    output,
  ];
}

function capturedBytesForTest(raw) {
  return { bytes: raw.length, sha256: digest(raw) };
}

function expectedCapture(stdout, capture, exitStatus) {
  return {
    raw_stdout: capturedBytesForTest(stdout),
    raw_stderr: capturedBytesForTest(capture.stderr),
    npm_exit_status: { bytes: capture.status.length, sha256: digest(capture.status), value: exitStatus },
  };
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
        severity: 'high',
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

// Every case isolates one accounting invariant. Fixtures for the severity and
// `via` checks retain a real mapped advisory, so the aggregate "some advisory
// exists" guard cannot silently cover for a reverted invariant.
test('dependency-audit policy raises AUDIT_INVALID when the report is internally inconsistent', () => {
  const cases = [
    // The exact probed shape: metadata declares 5 vulnerable packages while
    // the vulnerabilities object that would carry them is empty.
    ['declared total contradicts an empty vulnerabilities object', audit('contradictory-total.json')],
    // Two real, mappable packages are present (so advisories.size > 0
    // regardless), yet metadata.vulnerabilities.total under-declares them as
    // 1 — isolates the total-vs-package-count cross-check specifically.
    ['declared total undercounts the packages actually reported', audit('total-undercount.json')],
    ['severity subtotals do not reconcile to the declared total', audit('severity-total-mismatch.json')],
    // One package maps cleanly (advisories.size > 0); a second package's
    // sole `via` entry is a string naming no reported package at all —
    // isolates the per-entry via-mapping check specifically.
    ['a string-form via entry names no reported package', audit('dangling-via.json')],
    ['a string-form via cycle never reaches an object-form advisory', audit('cyclic-via.json')],
  ];
  for (const [label, report] of cases) {
    assert.throws(
      () => assertAuditPolicy(report, EMPTY_POLICY, NOW),
      error => error instanceof NpmAuditPolicyError && error.code === 'AUDIT_INVALID',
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
        severity: 'high',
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

// IMPL-33 (docs/audits/code-review-report-v11.md#CR-52). Before this every advisory-class error
// rendered exactly one line — an advisory number and nothing else, e.g. `UNAPPROVED_ADVISORY:
// 1119441` — leaving the operator to go dig up the package, severity, range, and dependency path
// by hand. `new-advisory.json` deliberately omits `range` (real npm audit output sometimes does
// too), so reusing it here also proves the omitted-field path renders a named marker rather than
// the literal string "undefined".
test('the UNAPPROVED_ADVISORY message names the advisory id, package, severity, an explicit range marker, the path, and the audit file — all derived from the fixture', () => {
  const fixturePath = auditFile('new-advisory.json');
  const [advisory] = normalizeAdvisories(audit('new-advisory.json'));
  assert.equal(advisory.range, undefined, 'the fixture must omit range for this case to prove the marker path');

  assert.throws(
    () => assertAuditPolicy(audit('new-advisory.json'), EMPTY_POLICY, NOW, fixturePath),
    error => {
      assert.ok(error instanceof NpmAuditPolicyError && error.code === 'UNAPPROVED_ADVISORY');
      assert.ok(error.message.includes(advisory.id), 'message must name the advisory id');
      assert.ok(error.message.includes(advisory.package), 'message must name the package');
      assert.ok(error.message.includes(advisory.path), 'message must name the dependency path');
      assert.ok(error.message.includes(advisory.severity), 'message must name the severity');
      assert.ok(
        error.message.includes('range: unknown'),
        'an omitted range must render a named marker, never undefined'
      );
      assert.ok(!error.message.includes('undefined'), 'never print the literal string undefined');
      assert.ok(error.message.includes(fixturePath), 'message must name the audit file the checker read');
      return true;
    }
  );
});

// EXPIRED_EXCEPTION and the exception-loop's own ADVISORY_SCOPE_MISMATCH both fire for an
// exception whose id DOES still match a live advisory (fixture-package/110001), so both get the
// same enrichment as UNAPPROVED_ADVISORY above, opportunistically looked up from that match.
test('EXPIRED_EXCEPTION and an exception-side ADVISORY_SCOPE_MISMATCH are enriched from the still-matching advisory', () => {
  const fixturePath = auditFile('new-advisory.json');
  const [advisory] = normalizeAdvisories(audit('new-advisory.json'));
  const cases = [
    [
      'EXPIRED_EXCEPTION',
      () => assertAuditPolicy(audit('new-advisory.json'), exception({ expires: '2026-07-29' }), NOW, fixturePath),
    ],
    [
      'ADVISORY_SCOPE_MISMATCH',
      () =>
        assertAuditPolicy(
          audit('new-advisory.json'),
          exception({ path: 'node_modules/other-package' }),
          NOW,
          fixturePath
        ),
    ],
  ];
  for (const [code, run] of cases) {
    assert.throws(
      run,
      error => {
        assert.ok(error instanceof NpmAuditPolicyError && error.code === code, code);
        assert.ok(error.message.includes(advisory.id), `${code} message must name the advisory id`);
        assert.ok(error.message.includes(advisory.severity), `${code} message must name the severity`);
        assert.ok(error.message.includes(fixturePath), `${code} message must name the audit file`);
        assert.ok(!error.message.includes('undefined'), `${code} message must never print undefined`);
        return true;
      },
      code
    );
  }
});

// UNMATCHED_EXCEPTION fires when NO advisory matches at all (a clean audit): there is no advisory
// to enrich from, so id/package/path come from the policy exception itself and severity/range fall
// back to the same named marker as an omitted field — never a raw `undefined`.
test('UNMATCHED_EXCEPTION still names id, package, and path from the exception when no advisory matches', () => {
  const fixturePath = auditFile('clean.json');
  const declared = exception().exceptions[0];
  assert.throws(
    () => assertAuditPolicy(audit('clean.json'), exception(), NOW, fixturePath),
    error => {
      assert.ok(error instanceof NpmAuditPolicyError && error.code === 'UNMATCHED_EXCEPTION');
      assert.ok(error.message.includes(declared.id), 'message must name the exception id');
      assert.ok(error.message.includes(declared.package), 'message must name the package');
      assert.ok(error.message.includes(declared.path), 'message must name the dependency path');
      assert.ok(error.message.includes('severity: unknown'), 'no matching advisory means severity is unknown');
      assert.ok(error.message.includes('range: unknown'), 'no matching advisory means range is unknown');
      assert.ok(!error.message.includes('undefined'), 'never print the literal string undefined');
      assert.ok(error.message.includes(fixturePath), 'message must name the audit file');
      return true;
    }
  );
});

test('dependency-audit checker writes byte-exact external normalized evidence before accepting a clean audit', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'normalized.json');
  const raw = fs.readFileSync(auditFile('clean.json'));
  const capture = captureFiles(directory);

  assert.deepEqual(runChecker(checkerArguments(auditFile('clean.json'), emptyPolicyFile(directory), output, capture)), {
    advisories: [],
    exceptions: [],
  });

  const evidenceBytes = fs.readFileSync(output);
  const evidence = JSON.parse(evidenceBytes);
  assert.deepEqual(evidence, {
    schema: EVIDENCE_SCHEMA,
    observation: 'clean',
    capture: expectedCapture(raw, capture, 0),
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

test('dependency-audit checker rejects a clean observation whose captured exit status is nonzero', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'contradictory-clean.normalized.json');
  const raw = fs.readFileSync(auditFile('clean.json'));
  const capture = captureFiles(directory, { status: '1\n' });

  assertPolicyError(
    () => runChecker(checkerArguments(auditFile('clean.json'), emptyPolicyFile(directory), output, capture)),
    'AUDIT_INVALID'
  );
  assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
    schema: EVIDENCE_SCHEMA,
    observation: 'invalid',
    capture: expectedCapture(raw, capture, 1),
    advisories: [],
    error_code: 'AUDIT_INVALID',
  });
});

test('dependency-audit checker preserves a vulnerable report with a nonzero npm exit before policy', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'approved-vulnerable.json');
  const raw = fs.readFileSync(auditFile('new-advisory.json'));
  const capture = captureFiles(directory, { status: '1\n' });
  const policy = path.join(directory, 'approved-policy.json');
  fs.writeFileSync(policy, `${JSON.stringify(exception())}\n`, { encoding: 'utf8', mode: 0o600 });

  assert.deepEqual(runChecker(checkerArguments(auditFile('new-advisory.json'), policy, output, capture)), {
    advisories: [
      {
        id: '110001',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
        severity: 'high',
      },
    ],
    exceptions: exception().exceptions,
  });
  assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
    schema: EVIDENCE_SCHEMA,
    observation: 'vulnerable',
    capture: expectedCapture(raw, capture, 1),
    advisories: [
      {
        id: '110001',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
      },
    ],
  });
});

test('dependency-audit checker leaves a vulnerable report policy-driven when audit-level yields exit status zero', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'approved-vulnerable-zero-status.json');
  const raw = fs.readFileSync(auditFile('new-advisory.json'));
  const capture = captureFiles(directory);
  const policy = path.join(directory, 'approved-policy.json');
  fs.writeFileSync(policy, `${JSON.stringify(exception())}\n`, { encoding: 'utf8', mode: 0o600 });

  assert.deepEqual(runChecker(checkerArguments(auditFile('new-advisory.json'), policy, output, capture)), {
    advisories: [
      {
        id: '110001',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
        severity: 'high',
      },
    ],
    exceptions: exception().exceptions,
  });
  assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
    schema: EVIDENCE_SCHEMA,
    observation: 'vulnerable',
    capture: expectedCapture(raw, capture, 0),
    advisories: [
      {
        id: '110001',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
      },
    ],
  });
});

test('dependency-audit checker retains vulnerable evidence before an unapproved policy refusal', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'unapproved.json');
  const raw = fs.readFileSync(auditFile('new-advisory.json'));
  const capture = captureFiles(directory, { status: '1\n' });

  assertPolicyError(
    () => runChecker(checkerArguments(auditFile('new-advisory.json'), emptyPolicyFile(directory), output, capture)),
    'UNAPPROVED_ADVISORY'
  );

  assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
    schema: EVIDENCE_SCHEMA,
    observation: 'vulnerable',
    capture: expectedCapture(raw, capture, 1),
    advisories: [
      {
        id: '110001',
        package: 'fixture-package',
        path: 'node_modules/fixture-package',
      },
    ],
  });
});

test('the CLI path threads the actual audit file argument into the UNAPPROVED_ADVISORY message, not just direct assertAuditPolicy calls', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'cli-enriched.json');
  const capture = captureFiles(directory, { status: '1\n' });
  const fixturePath = auditFile('new-advisory.json');

  assert.throws(
    () => runChecker(checkerArguments(fixturePath, emptyPolicyFile(directory), output, capture)),
    error => {
      assert.ok(error instanceof NpmAuditPolicyError && error.code === 'UNAPPROVED_ADVISORY');
      assert.ok(error.message.includes(fixturePath), 'the CLI-supplied audit path, not a placeholder, must appear');
      assert.ok(error.message.includes('severity: high'));
      return true;
    }
  );
});

test('dependency-audit checker records canonical npm unavailability without leaking stderr', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'unavailable.normalized.json');
  const raw = fs.readFileSync(auditFile('unavailable.json'));
  const secret = 'registry token must not enter normalized evidence\n';
  const capture = captureFiles(directory, { status: '1\n', stderr: secret });

  assertPolicyError(
    () => runChecker(checkerArguments(auditFile('unavailable.json'), emptyPolicyFile(directory), output, capture)),
    'AUDIT_UNAVAILABLE'
  );
  const normalizedBytes = fs.readFileSync(output);
  assert.deepEqual(JSON.parse(normalizedBytes), {
    schema: EVIDENCE_SCHEMA,
    observation: 'unavailable',
    capture: expectedCapture(raw, capture, 1),
    advisories: [],
    error_code: 'AUDIT_UNAVAILABLE',
  });
  assert.doesNotMatch(normalizedBytes.toString('utf8'), /registry token/);
});

test('dependency-audit checker records the bounded npm 11 transport envelope as unavailable without leaking stderr', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'npm11-unavailable.normalized.json');
  const raw = fs.readFileSync(auditFile('npm11-unavailable.json'));
  const secret = 'registry token must not enter normalized evidence\n';
  const capture = captureFiles(directory, { status: '1\n', stderr: secret });

  assertPolicyError(
    () =>
      runChecker(checkerArguments(auditFile('npm11-unavailable.json'), emptyPolicyFile(directory), output, capture)),
    'AUDIT_UNAVAILABLE'
  );
  const normalizedBytes = fs.readFileSync(output);
  assert.deepEqual(JSON.parse(normalizedBytes), {
    schema: EVIDENCE_SCHEMA,
    observation: 'unavailable',
    capture: expectedCapture(raw, capture, 1),
    advisories: [],
    error_code: 'AUDIT_UNAVAILABLE',
  });
  assert.doesNotMatch(normalizedBytes.toString('utf8'), /registry token|registry\.npmjs\.org/);
});

test('dependency-audit checker rejects an npm 11 unavailable observation whose captured exit status is zero', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'contradictory-npm11-unavailable.normalized.json');
  const raw = fs.readFileSync(auditFile('npm11-unavailable.json'));
  const capture = captureFiles(directory);

  assertPolicyError(
    () =>
      runChecker(checkerArguments(auditFile('npm11-unavailable.json'), emptyPolicyFile(directory), output, capture)),
    'AUDIT_INVALID'
  );
  assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
    schema: EVIDENCE_SCHEMA,
    observation: 'invalid',
    capture: expectedCapture(raw, capture, 0),
    advisories: [],
    error_code: 'AUDIT_INVALID',
  });
});

test('dependency-audit checker rejects npm 11 lookalikes outside the exact key, type, and message envelope', t => {
  const directory = externalDirectory(t);
  const capture = captureFiles(directory, { status: '1\n' });
  const fixtures = [
    'npm11-unavailable-extra-top-level.json',
    'npm11-unavailable-extra-error-field.json',
    'npm11-unavailable-multiline-message.json',
    'npm11-unavailable-nul-message.json',
    'npm11-unavailable-string-error.json',
    'npm11-unavailable-wrong-message.json',
    'npm11-unavailable-nonstring-detail.json',
    'npm11-unavailable-nonstring-summary.json',
  ];

  for (const fixture of fixtures) {
    const output = path.join(directory, `${fixture}.normalized.json`);
    const raw = fs.readFileSync(auditFile(fixture));
    assertPolicyError(
      () => runChecker(checkerArguments(auditFile(fixture), emptyPolicyFile(directory), output, capture)),
      'AUDIT_INVALID'
    );
    assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
      schema: EVIDENCE_SCHEMA,
      observation: 'invalid',
      capture: expectedCapture(raw, capture, 1),
      advisories: [],
      error_code: 'AUDIT_INVALID',
    });
  }
});

test('dependency-audit checker records malformed audit JSON as invalid, not unavailable', t => {
  const directory = externalDirectory(t);
  const malformed = path.join(directory, 'malformed-audit.json');
  const raw = Buffer.from('{this is not JSON}\n');
  fs.writeFileSync(malformed, raw, { mode: 0o600 });
  const output = path.join(directory, 'malformed.normalized.json');
  const capture = captureFiles(directory, { status: '1\n' });

  assertPolicyError(
    () => runChecker(checkerArguments(malformed, emptyPolicyFile(directory), output, capture)),
    'AUDIT_INVALID'
  );
  assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
    schema: EVIDENCE_SCHEMA,
    observation: 'invalid',
    capture: expectedCapture(raw, capture, 1),
    advisories: [],
    error_code: 'AUDIT_INVALID',
  });
});

test('dependency-audit checker persists invalid evidence for missing or unsafe capture inputs', t => {
  const directory = externalDirectory(t);
  const missing = path.join(directory, 'missing-audit.json');
  const stderrTarget = path.join(directory, 'stderr-target');
  const stderrSymlink = path.join(directory, 'stderr-symlink');
  fs.writeFileSync(stderrTarget, 'captured stderr\n', { mode: 0o600 });
  fs.symlinkSync(stderrTarget, stderrSymlink);
  const cases = [
    {
      label: 'missing-stdout',
      stdout: missing,
      capture: captureFiles(directory),
      expected: {
        raw_stdout: { unreadable: true },
        raw_stderr: { bytes: 0, sha256: digest(Buffer.alloc(0)) },
        npm_exit_status: { bytes: 2, sha256: digest(Buffer.from('0\n')), value: 0 },
      },
    },
    {
      label: 'unsafe-stderr',
      stdout: auditFile('clean.json'),
      capture: captureFiles(directory, { stderrPath: stderrSymlink }),
      expected: {
        raw_stdout: capturedBytesForTest(fs.readFileSync(auditFile('clean.json'))),
        raw_stderr: { unreadable: true },
        npm_exit_status: { bytes: 2, sha256: digest(Buffer.from('0\n')), value: 0 },
      },
    },
  ];

  for (const { label, stdout, capture, expected } of cases) {
    const output = path.join(directory, `${label}.normalized.json`);
    assertPolicyError(
      () => runChecker(checkerArguments(stdout, emptyPolicyFile(directory), output, capture)),
      'AUDIT_INVALID'
    );
    assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
      schema: EVIDENCE_SCHEMA,
      observation: 'invalid',
      capture: expected,
      advisories: [],
      error_code: 'AUDIT_INVALID',
    });
  }
});

test('dependency-audit checker rejects a noncanonical exit-status capture without using it as policy', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'invalid-status.normalized.json');
  const raw = fs.readFileSync(auditFile('clean.json'));
  const capture = captureFiles(directory, { status: '01\n' });

  assertPolicyError(
    () => runChecker(checkerArguments(auditFile('clean.json'), emptyPolicyFile(directory), output, capture)),
    'AUDIT_INVALID'
  );
  assert.deepEqual(JSON.parse(fs.readFileSync(output, 'utf8')), {
    schema: EVIDENCE_SCHEMA,
    observation: 'invalid',
    capture: {
      raw_stdout: capturedBytesForTest(raw),
      raw_stderr: capturedBytesForTest(capture.stderr),
      npm_exit_status: capturedBytesForTest(capture.status),
    },
    advisories: [],
    error_code: 'AUDIT_INVALID',
  });
});

test('dependency-audit checker keeps policy parsing failures distinct after persisting audit evidence', t => {
  const directory = externalDirectory(t);
  const output = path.join(directory, 'invalid-policy.normalized.json');
  const invalidPolicy = path.join(directory, 'invalid-policy.json');
  fs.writeFileSync(invalidPolicy, '{not policy JSON}\n', { mode: 0o600 });
  const capture = captureFiles(directory);

  assertPolicyError(
    () => runChecker(checkerArguments(auditFile('clean.json'), invalidPolicy, output, capture)),
    'POLICY_INVALID'
  );
  assert.equal(JSON.parse(fs.readFileSync(output, 'utf8')).observation, 'clean');
});

test('dependency-audit checker rejects relative, repository, existing, and symlink normalized outputs', t => {
  const directory = externalDirectory(t);
  const existing = path.join(directory, 'existing.json');
  const target = path.join(directory, 'target.json');
  const symlink = path.join(directory, 'symlink.json');
  fs.writeFileSync(existing, 'preserve-existing\n', { encoding: 'utf8', mode: 0o600 });
  fs.writeFileSync(target, 'preserve-symlink-target\n', { encoding: 'utf8', mode: 0o600 });
  fs.symlinkSync(target, symlink);
  const capture = captureFiles(directory);

  for (const output of [
    'relative-normalized.json',
    path.join(REPOSITORY_ROOT, 'normalized-audit-evidence.json'),
    existing,
    symlink,
  ]) {
    assertPolicyError(
      () => runChecker(checkerArguments(auditFile('clean.json'), emptyPolicyFile(directory), output, capture)),
      'NORMALIZED_OUTPUT_INVALID'
    );
  }
  assert.equal(fs.readFileSync(existing, 'utf8'), 'preserve-existing\n');
  assert.equal(fs.readFileSync(target, 'utf8'), 'preserve-symlink-target\n');
});
