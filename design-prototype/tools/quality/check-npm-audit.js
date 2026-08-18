'use strict';

const fs = require('fs');
const path = require('path');
const evidence = require('./evidence-utils.js');

const { digest, inside, isPlainObject } = evidence;

const EVIDENCE_SCHEMA = 'design-prototype/npm-audit-evidence/v2';
const POLICY_SCHEMA = 'design-prototype/npm-audit-policy/v1';
const POLICY_FIELDS = ['expires', 'id', 'owner', 'package', 'path', 'reason', 'reviewed_at'];
const SEVERITIES = ['info', 'low', 'moderate', 'high', 'critical'];
const USAGE =
  'node check-npm-audit.js <stdout-json> [policy-json] --stderr <stderr-capture> ' +
  '--exit-status <status-capture> [--normalized-output /absolute/path]';

class NpmAuditPolicyError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = 'NpmAuditPolicyError';
    this.code = code;
  }
}

// This checker's binding of the shared path helpers to its own error taxonomy.
function realDirectory(directory, label) {
  return evidence.realDirectory(directory, label, NpmAuditPolicyError, 'NORMALIZED_OUTPUT_INVALID');
}

function repositoryRoot(root) {
  return evidence.repositoryRoot(root, 'checker root', NpmAuditPolicyError, 'NORMALIZED_OUTPUT_INVALID');
}

function assertFreshOutput(file) {
  try {
    fs.lstatSync(file);
  } catch (error) {
    if (error && error.code === 'ENOENT') return;
    throw new NpmAuditPolicyError('NORMALIZED_OUTPUT_INVALID', 'normalized output is unavailable');
  }
  throw new NpmAuditPolicyError('NORMALIZED_OUTPUT_INVALID', 'normalized output must not already exist');
}

function normalizedOutputPath(root, requested) {
  if (typeof requested !== 'string' || !path.isAbsolute(requested)) {
    throw new NpmAuditPolicyError('NORMALIZED_OUTPUT_INVALID', '--normalized-output must be an absolute path');
  }
  const candidate = path.resolve(requested);
  const repository = repositoryRoot(root);
  if (inside(repository, candidate)) {
    throw new NpmAuditPolicyError('NORMALIZED_OUTPUT_INVALID', 'normalized output must be outside the repository');
  }
  assertFreshOutput(candidate);
  const parent = realDirectory(path.dirname(candidate), 'normalized output parent');
  const output = path.join(parent, path.basename(candidate));
  assertFreshOutput(output);
  if (inside(repository, output)) {
    throw new NpmAuditPolicyError('NORMALIZED_OUTPUT_INVALID', 'normalized output must be outside the repository');
  }
  return output;
}

function persistNormalizedEvidence(output, evidence) {
  let descriptor;
  try {
    descriptor = fs.openSync(output, 'wx', 0o600);
  } catch (error) {
    throw new NpmAuditPolicyError('NORMALIZED_OUTPUT_UNWRITABLE', 'could not create fresh normalized evidence');
  }
  let failure;
  const bytes = Buffer.from(`${JSON.stringify(evidence)}\n`, 'utf8');
  try {
    fs.writeFileSync(descriptor, bytes);
    fs.fsyncSync(descriptor);
  } catch (error) {
    failure = error;
  }
  try {
    fs.closeSync(descriptor);
  } catch (error) {
    failure ||= error;
  }
  if (failure) {
    throw new NpmAuditPolicyError('NORMALIZED_OUTPUT_UNWRITABLE', 'could not persist normalized evidence');
  }
  return { bytes: bytes.length, digest: digest(bytes), file: output };
}

function requireObject(value, label, code = 'AUDIT_INVALID') {
  if (!isPlainObject(value)) throw new NpmAuditPolicyError(code, label);
  return value;
}

function requiredText(value, label, code = 'POLICY_INVALID') {
  if (typeof value !== 'string' || !value.trim() || /[\r\n\0]/.test(value)) {
    throw new NpmAuditPolicyError(code, label);
  }
  return value;
}

function canonicalId(value, label, code = 'POLICY_INVALID') {
  if ((typeof value !== 'string' && typeof value !== 'number') || String(value).trim() === '') {
    throw new NpmAuditPolicyError(code, label);
  }
  return String(value);
}

function validDate(value) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const parsed = new Date(`${value}T00:00:00.000Z`);
  return !Number.isNaN(parsed.valueOf()) && parsed.toISOString().slice(0, 10) === value;
}

function canonicalPackagePath(value, label, code = 'POLICY_INVALID') {
  const result = requiredText(value, label, code);
  if (!result.startsWith('node_modules/') || result.split('/').some(part => !part || part === '.' || part === '..')) {
    throw new NpmAuditPolicyError(code, label);
  }
  return result;
}

function advisoryKey({ id, package: packageName, path: packagePath }) {
  return `${id}\0${packageName}\0${packagePath}`;
}

// A field a real npm audit report sometimes omits — most commonly `range`, but any of these can
// be absent when the source is a policy exception rather than an observed advisory (EXPIRED_ and
// UNMATCHED_EXCEPTION have no matching advisory at all). Named rather than left as `undefined` so
// CR-52's failure message never renders the literal string "undefined".
const UNKNOWN_ADVISORY_FIELD = 'unknown';

function optionalText(value) {
  return typeof value === 'string' && value.trim() ? value : undefined;
}

// The one place that turns an advisory (or, for EXPIRED_/UNMATCHED_EXCEPTION, a policy exception
// with no matching advisory) into the detail an operator actually needs: which advisory, in which
// package, how severe, what range, where it lives, and which audit run produced it. Every one of
// UNAPPROVED_ADVISORY, EXPIRED_EXCEPTION, UNMATCHED_EXCEPTION and ADVISORY_SCOPE_MISMATCH renders
// through this, so a message that used to be a bare advisory number is now actionable without a
// second lookup.
function advisoryDetail(entry, auditPath) {
  const id = entry && entry.id !== undefined && entry.id !== null ? String(entry.id) : UNKNOWN_ADVISORY_FIELD;
  const packageName = (entry && optionalText(entry.package)) || UNKNOWN_ADVISORY_FIELD;
  const packagePath = (entry && optionalText(entry.path)) || UNKNOWN_ADVISORY_FIELD;
  const severity = (entry && optionalText(entry.severity)) || UNKNOWN_ADVISORY_FIELD;
  const range = (entry && optionalText(entry.range)) || UNKNOWN_ADVISORY_FIELD;
  return (
    `advisory ${id} in package ${packageName} at ${packagePath} ` +
    `(severity: ${severity}, range: ${range}) — audit read from ${auditPath || UNKNOWN_ADVISORY_FIELD}`
  );
}

function policyExceptions(policy) {
  const raw = requireObject(policy, 'policy', 'POLICY_INVALID');
  if (
    Object.keys(raw).sort().join(',') !== 'exceptions,schema' ||
    raw.schema !== POLICY_SCHEMA ||
    !Array.isArray(raw.exceptions)
  ) {
    throw new NpmAuditPolicyError('POLICY_INVALID', 'schema or exceptions');
  }
  const exceptions = new Map();
  for (const entry of raw.exceptions) {
    const value = requireObject(entry, 'exception', 'POLICY_INVALID');
    if (Object.keys(value).sort().join(',') !== POLICY_FIELDS.join(',')) {
      throw new NpmAuditPolicyError('POLICY_INVALID', 'exception fields');
    }
    const exception = {
      expires: value.expires,
      id: canonicalId(value.id, 'exception.id'),
      owner: requiredText(value.owner, 'exception.owner'),
      package: requiredText(value.package, 'exception.package'),
      path: canonicalPackagePath(value.path, 'exception.path'),
      reason: requiredText(value.reason, 'exception.reason'),
      reviewed_at: value.reviewed_at,
    };
    if (
      !validDate(exception.reviewed_at) ||
      !validDate(exception.expires) ||
      exception.reviewed_at > exception.expires
    ) {
      throw new NpmAuditPolicyError('POLICY_INVALID', `exception ${exception.id} dates`);
    }
    const key = advisoryKey(exception);
    if (exceptions.has(key)) throw new NpmAuditPolicyError('POLICY_INVALID', `duplicate exception ${exception.id}`);
    exceptions.set(key, exception);
  }
  return exceptions;
}

function auditInvalid(error) {
  if (error instanceof NpmAuditPolicyError && (error.code === 'AUDIT_INVALID' || error.code === 'AUDIT_UNAVAILABLE')) {
    return error;
  }
  const message = error && error.message ? error.message : 'npm audit report is malformed';
  return new NpmAuditPolicyError('AUDIT_INVALID', message);
}

function canonicalUnavailableReport(audit) {
  if (!isPlainObject(audit)) return false;
  const topLevelFields = Object.keys(audit).sort().join(',');
  if (topLevelFields === 'error,message') {
    const error = audit.error;
    return (
      typeof audit.message === 'string' &&
      !/[\r\n\0\u2028\u2029]/.test(audit.message) &&
      /^request to \S+ failed, reason: \S(?:.*\S)?$/.test(audit.message) &&
      isPlainObject(error) &&
      Object.keys(error).sort().join(',') === 'detail,summary' &&
      typeof error.detail === 'string' &&
      typeof error.summary === 'string'
    );
  }
  if (topLevelFields !== 'error') return false;
  const error = audit.error;
  if (!isPlainObject(error)) return false;
  const fields = Object.keys(error).sort().join(',');
  if (fields !== 'code,summary' && fields !== 'code,detail,summary') return false;
  if (typeof error.code !== 'string' || !error.code.trim() || /[\r\n\0]/.test(error.code)) return false;
  if (typeof error.summary !== 'string' || !error.summary.trim() || /\0/.test(error.summary)) return false;
  return error.detail === undefined || (typeof error.detail === 'string' && !/\0/.test(error.detail));
}

function observationStatusError(observation, exitStatus) {
  const contradictory =
    (observation === 'clean' && exitStatus !== 0) || (observation === 'unavailable' && exitStatus === 0);
  if (!contradictory) return undefined;
  return new NpmAuditPolicyError('AUDIT_INVALID', 'npm audit observation contradicts captured exit status');
}

function sortAdvisories(advisories) {
  return [...advisories].sort((left, right) => {
    const leftKey = advisoryKey(left);
    const rightKey = advisoryKey(right);
    if (leftKey < rightKey) return -1;
    if (leftKey > rightKey) return 1;
    return 0;
  });
}

// A complete v2 report has two independent accounting layers: metadata must
// reconcile both by severity and package count, and every transitive string
// `via` must eventually reach an object-form advisory. Merely naming another
// package is insufficient: dangling and advisory-free cyclic chains are
// invalid evidence, even when some unrelated package maps successfully.
function normalizeAdvisories(audit) {
  try {
    if (canonicalUnavailableReport(audit)) {
      throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', 'npm audit service did not return a report');
    }
    const raw = requireObject(audit, 'audit report', 'AUDIT_INVALID');
    if (raw.error || raw.auditReportVersion !== 2 || !raw.metadata || !raw.vulnerabilities) {
      throw new NpmAuditPolicyError('AUDIT_INVALID', 'npm audit did not return a complete v2 report');
    }
    const metadata = requireObject(raw.metadata, 'metadata', 'AUDIT_INVALID');
    const declared = requireObject(metadata.vulnerabilities, 'metadata.vulnerabilities', 'AUDIT_INVALID');
    const vulnerabilities = requireObject(raw.vulnerabilities, 'vulnerabilities', 'AUDIT_INVALID');
    const packageNames = new Set(Object.keys(vulnerabilities));
    const declaredTotal = declared.total;
    if (typeof declaredTotal !== 'number' || !Number.isInteger(declaredTotal) || declaredTotal < 0) {
      throw new NpmAuditPolicyError('AUDIT_INVALID', 'metadata.vulnerabilities.total');
    }
    if (Object.keys(declared).sort().join(',') !== [...SEVERITIES, 'total'].sort().join(',')) {
      throw new NpmAuditPolicyError('AUDIT_INVALID', 'metadata.vulnerabilities severity fields');
    }
    let severityTotal = 0;
    for (const severity of SEVERITIES) {
      const count = declared[severity];
      if (typeof count !== 'number' || !Number.isInteger(count) || count < 0) {
        throw new NpmAuditPolicyError('AUDIT_INVALID', `metadata.vulnerabilities.${severity}`);
      }
      severityTotal += count;
    }
    if (severityTotal !== declaredTotal) {
      throw new NpmAuditPolicyError(
        'AUDIT_INVALID',
        `metadata vulnerability severities (${severityTotal}) do not match total (${declaredTotal})`
      );
    }
    if (declaredTotal !== packageNames.size) {
      throw new NpmAuditPolicyError(
        'AUDIT_INVALID',
        `metadata.vulnerabilities.total (${declaredTotal}) does not match the ${packageNames.size} package(s) reported in vulnerabilities`
      );
    }
    const advisories = new Map();
    const viaByPackage = new Map();
    for (const [packageName, vulnerability] of Object.entries(vulnerabilities)) {
      const record = requireObject(vulnerability, `vulnerability ${packageName}`, 'AUDIT_INVALID');
      const canonicalPackageName = requiredText(packageName, 'vulnerability package', 'AUDIT_INVALID');
      if (!Array.isArray(record.via) || !record.via.length || !Array.isArray(record.nodes) || !record.nodes.length) {
        throw new NpmAuditPolicyError('AUDIT_INVALID', `${packageName}.via or nodes`);
      }
      const paths = record.nodes.map(node => canonicalPackagePath(node, `${packageName}.nodes`, 'AUDIT_INVALID'));
      const via = [];
      for (const source of record.via) {
        if (isPlainObject(source)) {
          const id = canonicalId(source.source, `${packageName}.via.source`, 'AUDIT_INVALID');
          // severity and range are read opportunistically, never required: the message they
          // enrich already has a named marker for an audit that omits either (or both), and
          // `advisoryKey` below is still built from id/package/path alone, so identity, dedup,
          // sort order and policy matching are all untouched by these two extra fields.
          const severity = optionalText(source.severity);
          const range = optionalText(source.range);
          for (const packagePath of paths) {
            const advisory = { id, package: canonicalPackageName, path: packagePath };
            if (severity !== undefined) advisory.severity = severity;
            if (range !== undefined) advisory.range = range;
            advisories.set(advisoryKey(advisory), advisory);
          }
          via.push({ advisory: true });
          continue;
        }
        if (typeof source === 'string' && source.trim() && !/[\r\n\0]/.test(source)) {
          via.push({ package: source });
          continue;
        }
        throw new NpmAuditPolicyError('AUDIT_INVALID', `${packageName}.via entry does not map to an advisory`);
      }
      viaByPackage.set(packageName, via);
    }

    const reachablePackages = new Set(
      [...viaByPackage].filter(([, via]) => via.some(source => source.advisory)).map(([packageName]) => packageName)
    );
    let changed = true;
    while (changed) {
      changed = false;
      for (const [packageName, via] of viaByPackage) {
        if (!reachablePackages.has(packageName) && via.some(source => reachablePackages.has(source.package))) {
          reachablePackages.add(packageName);
          changed = true;
        }
      }
    }

    for (const [packageName, via] of viaByPackage) {
      for (const source of via) {
        if (source.package && !reachablePackages.has(source.package)) {
          throw new NpmAuditPolicyError(
            'AUDIT_INVALID',
            `${packageName}.via entry does not resolve to an object-form advisory`
          );
        }
      }
    }
    if (declaredTotal && !advisories.size) {
      throw new NpmAuditPolicyError('AUDIT_INVALID', 'vulnerability advisory mapping');
    }
    return sortAdvisories(advisories.values());
  } catch (error) {
    throw auditInvalid(error);
  }
}

function advisoryIds(audit) {
  return new Set(normalizeAdvisories(audit).map(advisory => advisory.id));
}

function assertAuditPolicy(audit, policy, now = new Date(), auditPath = UNKNOWN_ADVISORY_FIELD) {
  if (!(now instanceof Date) || Number.isNaN(now.valueOf())) throw new TypeError('now must be a valid Date');
  const advisories = normalizeAdvisories(audit);
  const observed = new Map(advisories.map(advisory => [advisoryKey(advisory), advisory]));
  const exceptions = policyExceptions(policy);
  const today = now.toISOString().slice(0, 10);
  for (const [key, exception] of exceptions) {
    if (exception.reviewed_at > today) throw new NpmAuditPolicyError('POLICY_INVALID', `future review ${exception.id}`);
    // A matching advisory is looked up opportunistically for severity/range even when the
    // exception has already failed on its own terms (expired, or unmatched below): the detail is
    // strictly additive, never a reason to change which code is thrown.
    const matched = advisories.find(advisory => advisory.id === exception.id);
    if (exception.expires < today) {
      throw new NpmAuditPolicyError('EXPIRED_EXCEPTION', advisoryDetail(matched || exception, auditPath));
    }
    if (!observed.has(key)) {
      throw new NpmAuditPolicyError(
        matched ? 'ADVISORY_SCOPE_MISMATCH' : 'UNMATCHED_EXCEPTION',
        advisoryDetail(matched || exception, auditPath)
      );
    }
  }
  for (const advisory of advisories) {
    if (!exceptions.has(advisoryKey(advisory))) {
      const sameId = [...exceptions.values()].some(exception => exception.id === advisory.id);
      throw new NpmAuditPolicyError(
        sameId ? 'ADVISORY_SCOPE_MISMATCH' : 'UNAPPROVED_ADVISORY',
        advisoryDetail(advisory, auditPath)
      );
    }
  }
  return { advisories, exceptions: [...exceptions.values()] };
}

function readJson(file, label, code = 'AUDIT_INVALID') {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new NpmAuditPolicyError(code, `${label}: ${error.message}`);
  }
}

function capturedBytes(raw) {
  return { bytes: raw.length, sha256: digest(raw) };
}

function unreadableCapture() {
  return { unreadable: true };
}

function sameCapture(left, right) {
  return left.dev === right.dev && left.ino === right.ino && left.size === right.size && left.mtimeMs === right.mtimeMs;
}

function readCapture(file, label) {
  if (typeof file !== 'string' || !file) {
    return {
      evidence: unreadableCapture(),
      error: new NpmAuditPolicyError('AUDIT_INVALID', `${label} capture was not supplied`),
    };
  }
  let descriptor;
  try {
    const pathBefore = fs.lstatSync(file);
    if (!pathBefore.isFile() || pathBefore.isSymbolicLink()) {
      throw new Error('not a regular capture file');
    }
    descriptor = fs.openSync(file, fs.constants.O_RDONLY | (fs.constants.O_NOFOLLOW || 0));
    const before = fs.fstatSync(descriptor);
    const raw = fs.readFileSync(descriptor);
    const after = fs.fstatSync(descriptor);
    fs.closeSync(descriptor);
    descriptor = undefined;
    const pathAfter = fs.lstatSync(file);
    if (!sameCapture(before, after) || !sameCapture(after, pathAfter)) {
      throw new Error('capture changed while it was read');
    }
    return { evidence: capturedBytes(raw), raw };
  } catch (error) {
    if (descriptor !== undefined) {
      try {
        fs.closeSync(descriptor);
      } catch (_closeError) {
        // The capture is already invalid; preserve the original classification.
      }
    }
    return {
      evidence: unreadableCapture(),
      error: new NpmAuditPolicyError('AUDIT_INVALID', `${label} capture is missing, unreadable, or unsafe`),
    };
  }
}

function parseExitStatus(capture) {
  if (capture.error) return capture;
  const text = capture.raw.toString('utf8');
  if (!/^(0|[1-9]\d{0,2})\n$/.test(text)) {
    return {
      evidence: capture.evidence,
      error: new NpmAuditPolicyError('AUDIT_INVALID', 'npm exit-status capture is not a canonical integer'),
    };
  }
  const value = Number(text.slice(0, -1));
  if (value > 255) {
    return {
      evidence: capture.evidence,
      error: new NpmAuditPolicyError('AUDIT_INVALID', 'npm exit-status capture is outside 0..255'),
    };
  }
  return { evidence: { ...capture.evidence, value }, raw: capture.raw, value };
}

function readAuditInput(capture) {
  if (capture.error) return capture;
  try {
    return { ...capture, report: JSON.parse(capture.raw.toString('utf8')) };
  } catch (error) {
    return { ...capture, error: new NpmAuditPolicyError('AUDIT_INVALID', 'npm audit JSON is malformed') };
  }
}

// The persisted evidence keeps the pre-CR-52 narrow shape on purpose: `id`/`package`/`path` only,
// never `severity`/`range`. Those two are additive detail for the failure MESSAGE, not a schema
// this repository's own evidence contract commits to — persisting them would mean bumping
// EVIDENCE_SCHEMA and rewriting the ten literal advisory objects `npm-audit-policy.test.js` already
// pins with `assert.deepEqual`, for a value that already reached the operator through the message.
function evidenceAdvisory({ id, package: packageName, path: packagePath }) {
  return { id, package: packageName, path: packagePath };
}

function normalizedEvidence(capture, observation, advisories, error) {
  const normalized = {
    schema: EVIDENCE_SCHEMA,
    observation,
    capture: {
      raw_stdout: capture.stdout.evidence,
      raw_stderr: capture.stderr.evidence,
      npm_exit_status: capture.exitStatus.evidence,
    },
    advisories: error ? [] : sortAdvisories(advisories).map(evidenceAdvisory),
  };
  if (error) normalized.error_code = error.code;
  return normalized;
}

function parseArguments(argv) {
  const positional = [];
  const options = new Map([
    ['--exit-status', undefined],
    ['--normalized-output', undefined],
    ['--stderr', undefined],
  ]);
  for (let index = 0; index < argv.length; index += 1) {
    const value = argv[index];
    if (options.has(value)) {
      if (options.get(value) !== undefined || index + 1 >= argv.length) {
        throw new NpmAuditPolicyError('USAGE', USAGE);
      }
      options.set(value, argv[(index += 1)]);
      continue;
    }
    if (typeof value !== 'string' || value.startsWith('--')) {
      throw new NpmAuditPolicyError('USAGE', USAGE);
    }
    positional.push(value);
  }
  if (!positional.length || positional.length > 2) {
    throw new NpmAuditPolicyError('USAGE', USAGE);
  }
  return {
    auditPath: positional[0],
    exitStatusPath: options.get('--exit-status'),
    normalizedOutput: options.get('--normalized-output'),
    policyPath: positional[1],
    stderrPath: options.get('--stderr'),
  };
}

function main(argv = process.argv.slice(2), overrides = {}) {
  const root = overrides.root || path.resolve(__dirname, '..');
  const log = overrides.log || console.log;
  const now = overrides.now || new Date();
  const { auditPath, exitStatusPath, normalizedOutput, policyPath, stderrPath } = parseArguments(argv);
  const output = normalizedOutput === undefined ? undefined : normalizedOutputPath(root, normalizedOutput);
  const capture = {
    stdout: readCapture(auditPath, 'raw stdout'),
    stderr: readCapture(stderrPath, 'raw stderr'),
    exitStatus: parseExitStatus(readCapture(exitStatusPath, 'npm exit status')),
  };
  const input = readAuditInput(capture.stdout);
  let advisories = [];
  let auditError = input.error || capture.stderr.error || capture.exitStatus.error;
  let observation = 'invalid';
  if (!auditError) {
    try {
      advisories = normalizeAdvisories(input.report);
      observation = advisories.length ? 'vulnerable' : 'clean';
    } catch (error) {
      auditError = auditInvalid(error);
      observation = auditError.code === 'AUDIT_UNAVAILABLE' ? 'unavailable' : 'invalid';
    }
  }
  if (!capture.exitStatus.error) {
    const statusError = observationStatusError(observation, capture.exitStatus.value);
    if (statusError) {
      auditError = statusError;
      observation = 'invalid';
    }
  }
  if (output !== undefined) {
    persistNormalizedEvidence(output, normalizedEvidence(capture, observation, advisories, auditError));
  }
  if (auditError) throw auditError;
  const result = assertAuditPolicy(
    input.report,
    readJson(policyPath || path.join(__dirname, 'npm-audit-policy.json'), 'policy', 'POLICY_INVALID'),
    now,
    auditPath
  );
  log(
    `npm audit policy accepted ${result.advisories.length} advisory paths with ${result.exceptions.length} approved exceptions.`
  );
  return result;
}

if (require.main === module) {
  try {
    main();
  } catch (error) {
    console.error(error && error.message ? error.message : String(error));
    process.exitCode = 1;
  }
}

module.exports = {
  EVIDENCE_SCHEMA,
  NpmAuditPolicyError,
  advisoryIds,
  advisoryKey,
  assertAuditPolicy,
  digest,
  main,
  normalizeAdvisories,
  normalizedEvidence,
  normalizedOutputPath,
  parseArguments,
  persistNormalizedEvidence,
  policyExceptions,
  repositoryRoot,
  validDate,
};
