'use strict';

const fs = require('fs');
const path = require('path');

const POLICY_SCHEMA = 'design-prototype/npm-audit-policy/v1';
const POLICY_FIELDS = ['expires', 'id', 'owner', 'package', 'path', 'reason', 'reviewed_at'];

class NpmAuditPolicyError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = 'NpmAuditPolicyError';
    this.code = code;
  }
}

function requireObject(value, label, code = 'AUDIT_UNAVAILABLE') {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new NpmAuditPolicyError(code, label);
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

function normalizeAdvisories(audit) {
  const raw = requireObject(audit, 'audit report');
  if (raw.error || raw.auditReportVersion !== 2 || !raw.metadata || !raw.vulnerabilities) {
    throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', 'npm audit did not return a complete v2 report');
  }
  const vulnerabilities = requireObject(raw.vulnerabilities, 'vulnerabilities');
  const advisories = new Map();
  for (const [packageName, vulnerability] of Object.entries(vulnerabilities)) {
    const record = requireObject(vulnerability, `vulnerability ${packageName}`);
    if (!Array.isArray(record.via) || !Array.isArray(record.nodes) || !record.nodes.length) {
      throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', `${packageName}.via or nodes`);
    }
    const paths = record.nodes.map(node => canonicalPackagePath(node, `${packageName}.nodes`));
    for (const source of record.via) {
      if (!source || typeof source !== 'object' || Array.isArray(source)) continue;
      const id = canonicalId(source.source, `${packageName}.via.source`);
      for (const packagePath of paths) {
        const advisory = { id, package: packageName, path: packagePath };
        advisories.set(advisoryKey(advisory), advisory);
      }
    }
  }
  if (Object.keys(vulnerabilities).length && !advisories.size) {
    throw new NpmAuditPolicyError('AUDIT_UNAVAILABLE', 'vulnerability advisory mapping');
  }
  return [...advisories.values()].sort((left, right) => advisoryKey(left).localeCompare(advisoryKey(right)));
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

function main(argv = process.argv.slice(2)) {
  const auditPath = argv[0];
  const policyPath = argv[1] || path.join(__dirname, 'npm-audit-policy.json');
  if (!auditPath) throw new NpmAuditPolicyError('USAGE', 'node check-npm-audit.js <audit-json> [policy-json]');
  const result = assertAuditPolicy(readJson(auditPath, 'audit report'), readJson(policyPath, 'policy'));
  console.log(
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
  NpmAuditPolicyError,
  advisoryIds,
  advisoryKey,
  assertAuditPolicy,
  main,
  normalizeAdvisories,
  policyExceptions,
  validDate,
};
