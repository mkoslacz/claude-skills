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
          for (const packagePath of paths) {
            const advisory = { id, package: canonicalPackageName, path: packagePath };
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

function assertAuditPolicy(audit, policy, now = new Date()) {
  if (!(now instanceof Date) || Number.isNaN(now.valueOf())) throw new TypeError('now must be a valid Date');
  const advisories = normalizeAdvisories(audit);
  const observed = new Map(advisories.map(advisory => [advisoryKey(advisory), advisory]));
  const exceptions = policyExceptions(policy);
  const today = now.toISOString().slice(0, 10);
  for (const [key, exception] of exceptions) {
    if (exception.reviewed_at > today) throw new NpmAuditPolicyError('POLICY_INVALID', `future review ${exception.id}`);
    if (exception.expires < today) throw new NpmAuditPolicyError('EXPIRED_EXCEPTION', exception.id);
    if (!observed.has(key)) {
      const sameId = advisories.some(advisory => advisory.id === exception.id);
      throw new NpmAuditPolicyError(sameId ? 'ADVISORY_SCOPE_MISMATCH' : 'UNMATCHED_EXCEPTION', exception.id);
    }
  }
  for (const advisory of advisories) {
    if (!exceptions.has(advisoryKey(advisory))) {
      const sameId = [...exceptions.values()].some(exception => exception.id === advisory.id);
      throw new NpmAuditPolicyError(sameId ? 'ADVISORY_SCOPE_MISMATCH' : 'UNAPPROVED_ADVISORY', advisory.id);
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

function normalizedEvidence(capture, observation, advisories, error) {
  const normalized = {
    schema: EVIDENCE_SCHEMA,
    observation,
    capture: {
      raw_stdout: capture.stdout.evidence,
      raw_stderr: capture.stderr.evidence,
      npm_exit_status: capture.exitStatus.evidence,
    },
    advisories: error ? [] : sortAdvisories(advisories),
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
    now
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
