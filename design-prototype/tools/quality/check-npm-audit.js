'use strict';

const fs = require('fs');
const path = require('path');
const evidence = require('./evidence-utils.js');

const { digest, inside, isPlainObject } = evidence;

const EVIDENCE_SCHEMA = 'design-prototype/npm-audit-evidence/v1';
const POLICY_SCHEMA = 'design-prototype/npm-audit-policy/v1';
const POLICY_FIELDS = ['expires', 'id', 'owner', 'package', 'path', 'reason', 'reviewed_at'];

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

function requireObject(value, label, code = 'AUDIT_UNAVAILABLE') {
  if (!isPlainObject(value)) throw new NpmAuditPolicyError(code, label);
  return value;
}

function requiredText(value, label) {
  if (typeof value !== 'string' || !value.trim() || /[\r\n\0]/.test(value)) {
    throw new NpmAuditPolicyError('POLICY_INVALID', label);
  }
  return value;
}

function canonicalId(value, label) {
  if ((typeof value !== 'string' && typeof value !== 'number') || String(value).trim() === '') {
    throw new NpmAuditPolicyError('POLICY_INVALID', label);
  }
  return String(value);
}

function validDate(value) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const parsed = new Date(`${value}T00:00:00.000Z`);
  return !Number.isNaN(parsed.valueOf()) && parsed.toISOString().slice(0, 10) === value;
}

function canonicalPackagePath(value, label) {
  const result = requiredText(value, label);
  if (!result.startsWith('node_modules/') || result.split('/').some(part => !part || part === '.' || part === '..')) {
    throw new NpmAuditPolicyError('POLICY_INVALID', label);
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

function auditUnavailable(error) {
  if (error instanceof NpmAuditPolicyError && error.code === 'AUDIT_UNAVAILABLE') return error;
  const message = error && error.message ? error.message : 'npm audit report is malformed';
  return new NpmAuditPolicyError('AUDIT_UNAVAILABLE', message);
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

// CR-65: this cross-check is the only thing standing between "the report
// declared N vulnerable packages" and "we silently derived fewer than N
// advisories". The two accounted-for invariants below are independent and
// each raises AUDIT_UNAVAILABLE on its own shortfall — an unmappable report
// is an UNKNOWN state, never a clean one:
//   1. metadata.vulnerabilities.total must equal the number of packages this
//      function actually iterated (Object.keys(vulnerabilities).length). A
//      report can decouple those two by omitting an entry from
//      `vulnerabilities` while still declaring it in the aggregate metadata
//      (the probed case: an empty `vulnerabilities` object beside
//      `metadata.vulnerabilities.total: 5`).
//   2. every `via` entry a package carries must map to something: either an
//      object-form advisory (carrying its own `source` id), or a string
//      naming another package that is itself a key of `vulnerabilities` (npm's
//      transitive-chain shape, where the named package's own object-form
//      entry is what supplies the real advisory). A string naming no such
//      package, or any other shape, is unmapped and fails closed.
function normalizeAdvisories(audit) {
  try {
    const raw = requireObject(audit, 'audit report');
    if (raw.error || raw.auditReportVersion !== 2 || !raw.metadata || !raw.vulnerabilities) {
      throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', 'npm audit did not return a complete v2 report');
    }
    const metadata = requireObject(raw.metadata, 'metadata');
    const declared = requireObject(metadata.vulnerabilities, 'metadata.vulnerabilities');
    const vulnerabilities = requireObject(raw.vulnerabilities, 'vulnerabilities');
    const packageNames = new Set(Object.keys(vulnerabilities));
    const declaredTotal = declared.total;
    if (typeof declaredTotal !== 'number' || !Number.isInteger(declaredTotal) || declaredTotal < 0) {
      throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', 'metadata.vulnerabilities.total');
    }
    if (declaredTotal !== packageNames.size) {
      throw new NpmAuditPolicyError(
        'AUDIT_UNAVAILABLE',
        `metadata.vulnerabilities.total (${declaredTotal}) does not match the ${packageNames.size} package(s) reported in vulnerabilities`
      );
    }
    const advisories = new Map();
    for (const [packageName, vulnerability] of Object.entries(vulnerabilities)) {
      const record = requireObject(vulnerability, `vulnerability ${packageName}`);
      const canonicalPackageName = requiredText(packageName, 'vulnerability package');
      if (!Array.isArray(record.via) || !record.via.length || !Array.isArray(record.nodes) || !record.nodes.length) {
        throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', `${packageName}.via or nodes`);
      }
      const paths = record.nodes.map(node => canonicalPackagePath(node, `${packageName}.nodes`));
      for (const source of record.via) {
        if (source && typeof source === 'object' && !Array.isArray(source)) {
          const id = canonicalId(source.source, `${packageName}.via.source`);
          for (const packagePath of paths) {
            const advisory = { id, package: canonicalPackageName, path: packagePath };
            advisories.set(advisoryKey(advisory), advisory);
          }
          continue;
        }
        if (typeof source === 'string' && packageNames.has(source)) continue;
        throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', `${packageName}.via entry does not map to an advisory`);
      }
    }
    if (declaredTotal && !advisories.size) {
      throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', 'vulnerability advisory mapping');
    }
    return sortAdvisories(advisories.values());
  } catch (error) {
    throw auditUnavailable(error);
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

function readJson(file, label) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', `${label}: ${error.message}`);
  }
}

function readAuditInput(file) {
  let raw;
  try {
    raw = fs.readFileSync(file);
  } catch (error) {
    throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', `audit report: ${error.message}`);
  }
  try {
    return { raw, report: JSON.parse(raw.toString('utf8')) };
  } catch (error) {
    return { raw, error: new NpmAuditPolicyError('AUDIT_UNAVAILABLE', 'npm audit JSON is malformed') };
  }
}

function normalizedEvidence(raw, advisories, error) {
  const evidence = {
    schema: EVIDENCE_SCHEMA,
    status: error ? 'unavailable' : 'available',
    raw_audit: {
      bytes: raw.length,
      sha256: digest(raw),
    },
    advisories: error ? [] : sortAdvisories(advisories),
  };
  if (error) evidence.error_code = 'AUDIT_UNAVAILABLE';
  return evidence;
}

function parseArguments(argv) {
  const positional = [];
  let normalizedOutput;
  for (let index = 0; index < argv.length; index += 1) {
    const value = argv[index];
    if (value === '--normalized-output') {
      if (normalizedOutput !== undefined || index + 1 >= argv.length) {
        throw new NpmAuditPolicyError(
          'USAGE',
          'node check-npm-audit.js <audit-json> [policy-json] [--normalized-output /absolute/path]'
        );
      }
      normalizedOutput = argv[(index += 1)];
      continue;
    }
    if (typeof value !== 'string' || value.startsWith('--')) {
      throw new NpmAuditPolicyError(
        'USAGE',
        'node check-npm-audit.js <audit-json> [policy-json] [--normalized-output /absolute/path]'
      );
    }
    positional.push(value);
  }
  if (!positional.length || positional.length > 2) {
    throw new NpmAuditPolicyError(
      'USAGE',
      'node check-npm-audit.js <audit-json> [policy-json] [--normalized-output /absolute/path]'
    );
  }
  return { auditPath: positional[0], normalizedOutput, policyPath: positional[1] };
}

function main(argv = process.argv.slice(2), overrides = {}) {
  const root = overrides.root || path.resolve(__dirname, '..');
  const log = overrides.log || console.log;
  const now = overrides.now || new Date();
  const { auditPath, normalizedOutput, policyPath } = parseArguments(argv);
  const output = normalizedOutput === undefined ? undefined : normalizedOutputPath(root, normalizedOutput);
  const input = readAuditInput(auditPath);
  let advisories = [];
  let auditError = input.error;
  if (!auditError) {
    try {
      advisories = normalizeAdvisories(input.report);
    } catch (error) {
      auditError = auditUnavailable(error);
    }
  }
  if (output !== undefined) persistNormalizedEvidence(output, normalizedEvidence(input.raw, advisories, auditError));
  if (auditError) throw auditError;
  const result = assertAuditPolicy(
    input.report,
    readJson(policyPath || path.join(__dirname, 'npm-audit-policy.json'), 'policy'),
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
