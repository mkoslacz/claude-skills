#!/usr/bin/env node
'use strict';

// Validate a generated prototype implementation-readiness package against the
// current canonical contract, generated projections and separately captured
// target/API observations. The package is evidence, not a lifecycle store.

const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {
  ImplementationSpecError,
  assertArtifactBindingFresh,
  assertGeneratedJsonFresh,
  contained,
  contractMetadata,
  fileDigest,
  loadCanonicalContract,
  stableIds,
} = require('./build-implementation-spec.js');
const { assertProductProjectionFresh } = require('./build-usecases.js');
const { assertMarkdownFresh } = require('./refresh.js');

const PACKAGE_SCHEMA = 'design-prototype/implementation-readiness-package/v1';
const PACKAGE_VERSION = '1.0.0';
const TARGET_OBSERVATIONS_SCHEMA = 'design-prototype/target-observations/v1';
const API_OBSERVATIONS_SCHEMA = 'design-prototype/api-observations/v1';
const SHA40 = /^[a-f0-9]{40}$/;
const SHA256 = /^sha256:[a-f0-9]{64}$/;
const PACKAGE_KEYS = Object.freeze([
  '_generated',
  'schema',
  'packageVersion',
  'status',
  'packagePath',
  'contract',
  'stableIds',
  'prototype',
  'sourceEvidence',
  'decisions',
  'targets',
  'apiAssumptions',
  'generatedOutputs',
  'assets',
  'captures',
  'fig',
  'readinessEvidence',
  'readinessBlockers',
  'refreshDependencies',
  'handoff',
  'packageDigest',
]);

class ImplementationPackageError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = 'ImplementationPackageError';
    this.code = code;
  }
}

function isPlainObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function canonicalValue(value) {
  if (Array.isArray(value)) return value.map(canonicalValue);
  if (!isPlainObject(value)) return value;
  return Object.fromEntries(
    Object.keys(value)
      .sort()
      .map(key => [key, canonicalValue(value[key])])
  );
}

function canonicalStringify(value) {
  return JSON.stringify(canonicalValue(value), null, 2) + '\n';
}

function digestValue(value) {
  return `sha256:${crypto.createHash('sha256').update(canonicalStringify(value)).digest('hex')}`;
}

function packageDigest(value) {
  const clone = JSON.parse(JSON.stringify(value));
  delete clone.packageDigest;
  return digestValue(clone);
}

function exactKeys(value, keys, label) {
  if (!isPlainObject(value))
    throw new ImplementationPackageError('PACKAGE_SHAPE_INVALID', `${label} must be an object`);
  const actual = Object.keys(value).sort();
  const expected = [...keys].sort();
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new ImplementationPackageError(
      'PACKAGE_SHAPE_INVALID',
      `${label} keys are ${actual.join(', ') || '(none)'}; expected ${expected.join(', ')}`
    );
  }
  return value;
}

function assertSafeData(value, label = 'package') {
  const sensitiveKey =
    /^(?:password|passwd|secret|api[-_]?key|access[-_]?token|refresh[-_]?token|authorization|cookie|private[-_]?key|service[-_]?account)$/i;
  const commandKey = /^(?:command|commands|script|shell|exec|executable)$/i;
  const unsafe = [
    /-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/,
    /\bBearer\s+[A-Za-z0-9._~+\/-]{8,}/i,
    /\b(?:sk|gh[pousr])[-_][A-Za-z0-9]{12,}\b/,
    /\bAKIA[0-9A-Z]{16}\b/,
    /(?:^|\s)(?:sudo\s+|rm\s+-rf\b|(?:ba)?sh\s+-c\b|node\s+-e\b|python\d*\s+-c\b|curl\b[^\n]*\|\s*(?:ba)?sh\b)/i,
  ];
  const walk = (entry, pointer) => {
    if (Array.isArray(entry)) return entry.forEach((child, index) => walk(child, `${pointer}/${index}`));
    if (isPlainObject(entry)) {
      for (const [key, child] of Object.entries(entry)) {
        if (sensitiveKey.test(key) && child !== null && child !== '') {
          throw new ImplementationPackageError('SECRET_OR_PII', `${pointer}/${key} is credential-bearing`);
        }
        if (commandKey.test(key)) {
          throw new ImplementationPackageError('UNSAFE_COMMAND', `${pointer}/${key} is executable input`);
        }
        walk(child, `${pointer}/${key}`);
      }
      return;
    }
    if (typeof entry !== 'string') return;
    if (unsafe.some(pattern => pattern.test(entry))) {
      throw new ImplementationPackageError('UNSAFE_COMMAND', `${pointer} contains a credential or command`);
    }
    const email = entry.match(/\b[A-Z0-9._%+-]+@([A-Z0-9.-]+\.[A-Z]{2,})\b/i);
    if (email && !/(?:^|\.)(?:example\.(?:com|org|net)|test|invalid)$/i.test(email[1])) {
      throw new ImplementationPackageError('SECRET_OR_PII', `${pointer} contains a non-example email address`);
    }
  };
  walk(value, label);
}

function readJson(file, label) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new ImplementationPackageError('INPUT_INVALID', `${label}: ${error.message}`);
  }
}

function relative(root, file) {
  return path.relative(root, file).split(path.sep).join('/');
}

function loadPrototypeManifest(root) {
  const file = path.join(root, 'prototype.json');
  if (!fs.existsSync(file)) {
    throw new ImplementationPackageError('PROTOTYPE_MANIFEST_MISSING', 'prototype.json is required');
  }
  const manifest = readJson(file, 'prototype.json');
  if (!isPlainObject(manifest)) {
    throw new ImplementationPackageError('PROTOTYPE_MANIFEST_INVALID', 'prototype.json must contain an object');
  }
  const config = manifest.implementationPackage == null ? {} : manifest.implementationPackage;
  if (!isPlainObject(config)) {
    throw new ImplementationPackageError('PROTOTYPE_MANIFEST_INVALID', 'implementationPackage must be an object');
  }
  const allowed = new Set(['out', 'handoff', 'targetObservations', 'apiObservations']);
  for (const key of Object.keys(config)) {
    if (!allowed.has(key)) {
      throw new ImplementationPackageError(
        'PROTOTYPE_MANIFEST_INVALID',
        `implementationPackage.${key} is not supported`
      );
    }
    if (config[key] != null && (typeof config[key] !== 'string' || !/^[A-Za-z0-9._/-]+$/.test(config[key]))) {
      throw new ImplementationPackageError(
        'PROTOTYPE_MANIFEST_INVALID',
        `implementationPackage.${key} must be a safe relative artifact path`
      );
    }
  }
  assertSafeData(config, 'prototype.json/implementationPackage');
  return { file, manifest, config };
}

function configuredPath(root, value, fallback, label) {
  return contained(root, value == null ? fallback : value, label);
}

function apiAssumptionDigest(endpoint, integration) {
  return digestValue({ endpoint, integration });
}

function active(records) {
  return records.filter(record => record.lifecycle === 'active');
}

function expectedTargets(contract) {
  const referenced = new Set(
    active(contract.actions)
      .filter(action => action.material)
      .flatMap(action => action.implementationTargetIds)
  );
  return active(contract.implementationTargets)
    .filter(target => target.material || referenced.has(target.id))
    .map(target => ({
      targetId: target.id,
      kind: target.kind,
      locator: target.locator,
      concerns: [...target.concerns],
      expectedBaseline: target.baseline,
      epistemicStatus: target.epistemicStatus,
      decisionState: target.decision.state,
    }))
    .sort((left, right) => left.targetId.localeCompare(right.targetId));
}

function expectedApiAssumptions(contract) {
  const integrations = new Map(contract.integrations.map(record => [record.id, record]));
  const referenced = new Set(
    active(contract.actions)
      .filter(action => action.material && action.transport.kind === 'endpoint')
      .map(action => action.transport.endpointId)
  );
  return active(contract.endpoints)
    .filter(endpoint => endpoint.material || referenced.has(endpoint.id))
    .map(endpoint => {
      const integration = integrations.get(endpoint.integrationId);
      return {
        endpointId: endpoint.id,
        integrationId: endpoint.integrationId,
        method: endpoint.method,
        path: endpoint.path,
        expectedDigest: apiAssumptionDigest(endpoint, integration),
        epistemicStatus: endpoint.epistemicStatus,
        decisionState: endpoint.decision.state,
      };
    })
    .sort((left, right) => left.endpointId.localeCompare(right.endpointId));
}

function observationFile(root, declaration, schema, collection, idKey, label) {
  if (declaration == null) return { path: null, digest: null, entries: new Map(), missing: true };
  const file = configuredPath(root, declaration, declaration, label);
  if (!fs.existsSync(file)) return { path: relative(root, file), digest: null, entries: new Map(), missing: true };
  if (fs.lstatSync(file).isSymbolicLink() || !fs.statSync(file).isFile()) {
    throw new ImplementationPackageError('OBSERVATION_INVALID', `${label} must be a regular file inside the prototype`);
  }
  const payload = readJson(file, label);
  assertSafeData(payload, label);
  exactKeys(payload, ['schema', collection], label);
  if (payload.schema !== schema) {
    throw new ImplementationPackageError('OBSERVATION_INVALID', `${label} schema must equal ${schema}`);
  }
  if (!Array.isArray(payload[collection])) {
    throw new ImplementationPackageError('OBSERVATION_INVALID', `${label}.${collection} must be an array`);
  }
  const entries = new Map();
  for (const [index, entry] of payload[collection].entries()) {
    const keys = collection === 'targets' ? ['targetId', 'baseline', 'evidence'] : ['endpointId', 'digest', 'evidence'];
    exactKeys(entry, keys, `${label}.${collection}[${index}]`);
    const id = entry[idKey];
    const value = collection === 'targets' ? entry.baseline : entry.digest;
    const pattern = collection === 'targets' ? SHA40 : SHA256;
    if (
      typeof id !== 'string' ||
      typeof entry.evidence !== 'string' ||
      !entry.evidence.trim() ||
      !pattern.test(value)
    ) {
      throw new ImplementationPackageError(
        'OBSERVATION_INVALID',
        `${label}.${collection}[${index}] has an invalid ID, digest/baseline or evidence locator`
      );
    }
    const locatorPattern =
      collection === 'targets'
        ? /^repository:\/\/[A-Za-z0-9._/-]+@([a-f0-9]{40})(?:#[A-Za-z0-9._/-]+)?$/
        : /^api:\/\/[A-Za-z0-9._/-]+@[a-f0-9]{40}#[A-Za-z0-9._~:/?&=+%-]+$/;
    const locator = entry.evidence.match(locatorPattern);
    if (!locator || (collection === 'targets' && locator[1] !== entry.baseline)) {
      const shape =
        collection === 'targets'
          ? 'repository://owner/repository@40-character-baseline'
          : 'api://service/contract@40-character-revision#/operation';
      throw new ImplementationPackageError(
        'OBSERVATION_INVALID',
        `${label}.${collection}[${index}].evidence must be an identifiable ${shape} locator`
      );
    }
    if (entries.has(id)) throw new ImplementationPackageError('OBSERVATION_INVALID', `${label} duplicates ${id}`);
    entries.set(id, entry);
  }
  return { path: relative(root, file), digest: fileDigest(file), entries, missing: false };
}

function blocker(code, ref, message) {
  return { code, ref, message };
}

function bindTargets(expected, observations, blockers) {
  const known = new Set(expected.map(target => target.targetId));
  for (const id of observations.entries.keys()) {
    if (!known.has(id))
      blockers.push(blocker('TARGET_OBSERVATION_EXTRA', id, 'Observation is outside the material target set.'));
  }
  return expected.map(target => {
    const observation = observations.entries.get(target.targetId) || null;
    let status = 'current';
    const baselineValid = SHA40.test(target.expectedBaseline || '');
    if (!baselineValid) {
      status = 'missing_baseline';
      blockers.push(
        blocker('TARGET_BASELINE_MISSING', target.targetId, 'Canonical target has no 40-character baseline.')
      );
    }
    if (!observation) {
      if (status === 'current') status = 'not_observed';
      blockers.push(blocker('TARGET_OBSERVATION_MISSING', target.targetId, 'Current target baseline is not observed.'));
    } else if (baselineValid && observation.baseline !== target.expectedBaseline) {
      status = 'drift';
      blockers.push(
        blocker('TARGET_DRIFT', target.targetId, 'Observed target baseline differs from the canonical baseline.')
      );
    }
    return {
      ...target,
      observedBaseline: observation ? observation.baseline : null,
      evidence: observation ? observation.evidence : null,
      status,
    };
  });
}

function bindApi(expected, observations, blockers) {
  const known = new Set(expected.map(item => item.endpointId));
  for (const id of observations.entries.keys()) {
    if (!known.has(id))
      blockers.push(blocker('API_OBSERVATION_EXTRA', id, 'Observation is outside the material API set.'));
  }
  return expected.map(assumption => {
    const observation = observations.entries.get(assumption.endpointId) || null;
    let status = 'current';
    if (!observation) {
      status = 'not_observed';
      blockers.push(blocker('API_OBSERVATION_MISSING', assumption.endpointId, 'Current API shape is not observed.'));
    } else if (observation.digest !== assumption.expectedDigest) {
      status = 'drift';
      blockers.push(
        blocker('API_DRIFT', assumption.endpointId, 'Observed API shape differs from the canonical assumption.')
      );
    }
    return {
      ...assumption,
      observedDigest: observation ? observation.digest : null,
      evidence: observation ? observation.evidence : null,
      status,
    };
  });
}

function inspectFile(root, relativePath, validate = null) {
  const file = configuredPath(root, relativePath, relativePath, relativePath);
  if (!fs.existsSync(file)) return { path: relativePath, digest: null, status: 'missing' };
  try {
    if (validate) validate(file);
    return { path: relativePath, digest: fileDigest(file), status: 'current' };
  } catch (error) {
    return {
      path: relativePath,
      digest: fileDigest(file),
      status: 'invalid',
      issue: error.code || error.name || 'INVALID',
    };
  }
}

function generatedOutputs(root, contract) {
  const outputs = [
    inspectFile(root, 'implementation-spec.built.json', file =>
      assertGeneratedJsonFresh(contract, file, 'implementation-spec.built.json')
    ),
    inspectFile(root, 'implementation-tests.built.json', file =>
      assertGeneratedJsonFresh(contract, file, 'implementation-tests.built.json')
    ),
    inspectFile(root, 'usecases.built.json', file =>
      assertProductProjectionFresh(contract, file, 'usecases.built.json', { root, requireFull: true })
    ),
    inspectFile(root, 'docs/usecases/captures.manifest.json', file =>
      assertProductProjectionFresh(contract, file, 'captures.manifest.json', { root, requireFull: true })
    ),
    inspectFile(root, 'prototype-package-history.json', file =>
      assertGeneratedJsonFresh(contract, file, 'prototype-package-history.json')
    ),
    inspectFile(root, 'docs/implementation-spec.md', file =>
      assertMarkdownFresh(contract, file, 'docs/implementation-spec.md')
    ),
    inspectFile(root, 'docs/usecases.md', file => assertMarkdownFresh(contract, file, 'docs/usecases.md')),
  ];
  return outputs.sort((left, right) => left.path.localeCompare(right.path));
}

function inventoryDirectory(root, declaration) {
  if (typeof declaration !== 'string' || !declaration.trim()) return [];
  const directory = configuredPath(root, declaration, declaration, 'prototype.json assets');
  if (!fs.existsSync(directory) || !fs.statSync(directory).isDirectory()) return [];
  const entries = [];
  const walk = current => {
    for (const name of fs.readdirSync(current).sort()) {
      const file = path.join(current, name);
      const stat = fs.lstatSync(file);
      if (stat.isSymbolicLink()) {
        throw new ImplementationPackageError('ASSET_INVALID', `${relative(root, file)} must not be a symbolic link`);
      }
      if (stat.isDirectory()) walk(file);
      else if (stat.isFile()) entries.push({ path: relative(root, file), digest: fileDigest(file) });
    }
  };
  walk(directory);
  return entries;
}

function captureInventory(root) {
  const previews = fs
    .readdirSync(root)
    .filter(name => /^preview-.*\.png$/i.test(name))
    .sort()
    .map(name => ({ path: name, digest: fileDigest(path.join(root, name)), kind: 'preview' }));
  const manifestFile = path.join(root, 'docs', 'usecases', 'captures.manifest.json');
  if (!fs.existsSync(manifestFile)) return previews;
  const manifest = readJson(manifestFile, 'captures.manifest.json');
  for (const capture of Array.isArray(manifest.captures) ? manifest.captures : []) {
    const file = configuredPath(root, capture.path, capture.path, 'capture path');
    if (fs.existsSync(file)) previews.push({ path: capture.path, digest: fileDigest(file), kind: 'usecase' });
  }
  return previews.sort((left, right) => `${left.kind}\0${left.path}`.localeCompare(`${right.kind}\0${right.path}`));
}

function figBinding(root, manifest) {
  const declaration = manifest.out == null ? 'prototype.fig' : manifest.out;
  const file = configuredPath(root, declaration, declaration, 'prototype.json out');
  const bindingFile = file + '.contract.json';
  if (!fs.existsSync(file) || !fs.existsSync(bindingFile)) {
    return {
      path: relative(root, file),
      digest: null,
      bindingPath: relative(root, bindingFile),
      bindingDigest: null,
      status: 'missing',
    };
  }
  try {
    const { contract } = loadCanonicalContract(root);
    assertArtifactBindingFresh(contract, file, bindingFile, root);
    return {
      path: relative(root, file),
      digest: fileDigest(file),
      bindingPath: relative(root, bindingFile),
      bindingDigest: fileDigest(bindingFile),
      status: 'current',
    };
  } catch (error) {
    return {
      path: relative(root, file),
      digest: fileDigest(file),
      bindingPath: relative(root, bindingFile),
      bindingDigest: fileDigest(bindingFile),
      status: 'invalid',
      issue: error.code || error.name || 'INVALID',
    };
  }
}

function sourceEvidence(contract) {
  return contract.sources
    .map(source => ({
      sourceId: source.id,
      epistemicStatus: source.epistemicStatus,
      lifecycle: source.lifecycle,
      material: source.material,
      kind: source.kind,
      locator: source.locator,
      revision: source.revision,
      observedAt: source.observedAt,
      digest: digestValue(source),
    }))
    .sort((left, right) => left.sourceId.localeCompare(right.sourceId));
}

function decisions(contract) {
  const resolved = [];
  const unresolved = [];
  const collect = (ref, record) => {
    const item = {
      ref,
      epistemicStatus: record.epistemicStatus,
      lifecycle: record.lifecycle,
      material: record.material,
      state: record.decision.state,
      sourceId: record.decision.sourceId,
      rationale: record.decision.rationale,
    };
    if (record.epistemicStatus === 'unresolved' || record.decision.state === 'pending') unresolved.push(item);
    else resolved.push(item);
  };
  for (const collection of Object.keys(stableIds(contract))) {
    for (const record of contract[collection]) {
      collect(`${collection}/${record.id}`, record);
      if (collection === 'useCases') {
        for (const step of record.steps) collect(`useCaseSteps/${record.id}/${step.id}`, step);
      }
    }
  }
  const byRef = (left, right) => left.ref.localeCompare(right.ref);
  return { resolved: resolved.sort(byRef), unresolved: unresolved.sort(byRef) };
}

function readinessInspection(cwd = process.cwd()) {
  const root = path.resolve(cwd);
  const { contract } = loadCanonicalContract(root);
  const prototype = loadPrototypeManifest(root);
  const blockers = [];
  const revision = prototype.manifest.prototypeRevision == null ? null : prototype.manifest.prototypeRevision;
  if (!SHA40.test(revision || '')) {
    blockers.push(
      blocker('PROTOTYPE_REVISION_MISSING', 'prototype.json', 'prototypeRevision must be a 40-character revision.')
    );
  }
  const targetObservations = observationFile(
    root,
    prototype.config.targetObservations,
    TARGET_OBSERVATIONS_SCHEMA,
    'targets',
    'targetId',
    'target observations'
  );
  const apiObservations = observationFile(
    root,
    prototype.config.apiObservations,
    API_OBSERVATIONS_SCHEMA,
    'endpoints',
    'endpointId',
    'API observations'
  );
  const targets = bindTargets(expectedTargets(contract), targetObservations, blockers);
  const apiAssumptions = bindApi(expectedApiAssumptions(contract), apiObservations, blockers);
  const outputs = generatedOutputs(root, contract);
  for (const output of outputs) {
    if (output.status !== 'current') {
      blockers.push(blocker('GENERATED_OUTPUT_STALE', output.path, `Generated output is ${output.status}.`));
    }
  }
  const assets = inventoryDirectory(root, prototype.manifest.assets);
  if (assets.length === 0)
    blockers.push(blocker('ASSETS_MISSING', 'prototype.json#assets', 'No bound asset files exist.'));
  const captures = captureInventory(root);
  const captureManifest = outputs.find(output => output.path === 'docs/usecases/captures.manifest.json');
  let captureMode = null;
  if (captureManifest && captureManifest.status === 'current') {
    captureMode = readJson(path.join(root, captureManifest.path), captureManifest.path).captureMode;
  }
  if (captureMode !== 'complete') {
    blockers.push(
      blocker('CAPTURES_INCOMPLETE', 'docs/usecases/captures.manifest.json', 'Use-case captures are not complete.')
    );
  }
  const thumbnail = prototype.manifest.thumbnail;
  if (
    typeof thumbnail !== 'string' ||
    !captures.some(capture => capture.kind === 'preview' && capture.path === thumbnail)
  ) {
    blockers.push(blocker('PREVIEW_MISSING', 'prototype.json#thumbnail', 'The declared preview capture is missing.'));
  }
  const fig = figBinding(root, prototype.manifest);
  if (fig.status !== 'current') blockers.push(blocker('FIG_STALE', fig.path, `Figma binding is ${fig.status}.`));
  const unresolved = decisions(contract).unresolved;
  if (unresolved.some(item => item.material)) {
    blockers.push(blocker('MATERIAL_UNRESOLVED', 'product-contract.json', 'A material decision remains unresolved.'));
  }
  blockers.sort((left, right) => `${left.code}\0${left.ref}`.localeCompare(`${right.code}\0${right.ref}`));
  const packageFile = configuredPath(
    root,
    prototype.config.out,
    'implementation-package.json',
    'implementationPackage.out'
  );
  const handoffFile = configuredPath(
    root,
    prototype.config.handoff,
    'docs/implementation-readiness.md',
    'implementationPackage.handoff'
  );
  return {
    root,
    contract,
    packageFile,
    handoffFile,
    status: blockers.length === 0 ? 'IMPLEMENTATION_READY' : 'SPEC_COMPLETE',
    contractMeta: contractMetadata(contract),
    stableIds: stableIds(contract),
    prototype: {
      manifestPath: relative(root, prototype.file),
      manifestDigest: fileDigest(prototype.file),
      revision,
    },
    sourceEvidence: sourceEvidence(contract),
    decisions: decisions(contract),
    targets,
    apiAssumptions,
    generatedOutputs: outputs,
    assets,
    captures,
    fig,
    readinessEvidence: {
      targetObservations: { path: targetObservations.path, digest: targetObservations.digest },
      apiObservations: { path: apiObservations.path, digest: apiObservations.digest },
    },
    blockers,
  };
}

function packageFromInspection(inspection) {
  const value = {
    _generated: true,
    schema: PACKAGE_SCHEMA,
    packageVersion: PACKAGE_VERSION,
    status: inspection.status,
    packagePath: relative(inspection.root, inspection.packageFile),
    contract: inspection.contractMeta,
    stableIds: inspection.stableIds,
    prototype: inspection.prototype,
    sourceEvidence: inspection.sourceEvidence,
    decisions: inspection.decisions,
    targets: inspection.targets,
    apiAssumptions: inspection.apiAssumptions,
    generatedOutputs: inspection.generatedOutputs,
    assets: inspection.assets,
    captures: inspection.captures,
    fig: inspection.fig,
    readinessEvidence: inspection.readinessEvidence,
    readinessBlockers: inspection.blockers,
    refreshDependencies: ['product-contract.json', 'tools/refresh.js', 'tools/build-implementation-package.js'],
    handoff: relative(inspection.root, inspection.handoffFile),
    packageDigest: null,
  };
  value.packageDigest = packageDigest(value);
  return value;
}

function handoffMarkdown(pkg) {
  const decisionLine = label => item =>
    `- ${label} \`${item.ref}\` — state \`${item.state}\`; status \`${item.epistemicStatus}/${item.lifecycle}\`; source \`${item.sourceId}\`; rationale ${JSON.stringify(item.rationale)}`;
  const packageArgument = `'${pkg.packagePath}'`;
  const lines = [
    '# Prototype implementation readiness',
    '',
    `> Generated from \`${pkg.packagePath}\`. Do not edit this handoff.`,
    '',
    `Status: \`${pkg.status}\`  `,
    `Package: \`${pkg.packagePath}\`  `,
    `Contract: \`${pkg.contract.contractId}@${pkg.contract.revision}\`  `,
    `Contract digest: \`${pkg.contract.digest}\`  `,
    `Prototype revision: \`${pkg.prototype.revision || 'missing'}\`  `,
    `Package digest: \`${pkg.packageDigest}\``,
    '',
    '## Exact source evidence',
    '',
    ...pkg.sourceEvidence.map(
      item =>
        `- \`${item.sourceId}\` — ${item.epistemicStatus}/${item.lifecycle}; \`${item.locator}\` @ \`${item.revision}\``
    ),
    '',
    '## Decisions',
    '',
    `Resolved: ${pkg.decisions.resolved.length}; unresolved: ${pkg.decisions.unresolved.length}.`,
    '',
    '### Resolved',
    '',
    ...pkg.decisions.resolved.map(decisionLine('resolved')),
    ...(pkg.decisions.resolved.length ? [] : ['- No resolved decisions.']),
    '',
    '### Unresolved',
    '',
    ...pkg.decisions.unresolved.map(decisionLine('unresolved')),
    ...(pkg.decisions.unresolved.length ? [] : ['- No unresolved decisions.']),
    '',
    '## Target and API freshness',
    '',
    ...pkg.targets.map(
      item =>
        `- target \`${item.targetId}\`: ${item.status}; expected \`${item.expectedBaseline || 'missing'}\`; observed \`${item.observedBaseline || 'missing'}\`; evidence ${JSON.stringify(item.evidence)}`
    ),
    ...pkg.apiAssumptions.map(
      item =>
        `- API \`${item.endpointId}\` ${item.method} ${item.path}: ${item.status}; expected \`${item.expectedDigest}\`; observed \`${item.observedDigest || 'missing'}\`; evidence ${JSON.stringify(item.evidence)}`
    ),
    '',
    '## Bound outputs',
    '',
    ...pkg.generatedOutputs.map(item => `- \`${item.path}\` — ${item.status}; \`${item.digest || 'missing'}\``),
    '',
    '### Assets',
    '',
    ...pkg.assets.map(item => `- ${JSON.stringify(item.path)} — \`${item.digest}\``),
    ...(pkg.assets.length ? [] : ['- None.']),
    '',
    '### Captures',
    '',
    ...pkg.captures.map(item => `- ${item.kind}: ${JSON.stringify(item.path)} — \`${item.digest}\``),
    ...(pkg.captures.length ? [] : ['- None.']),
    '',
    '### Figma',
    '',
    `- artifact ${JSON.stringify(pkg.fig.path)} — ${pkg.fig.status}; \`${pkg.fig.digest || 'missing'}\``,
    `- binding ${JSON.stringify(pkg.fig.bindingPath)} — \`${pkg.fig.bindingDigest || 'missing'}\``,
    '',
    '## Readiness blockers',
    '',
    ...(pkg.readinessBlockers.length
      ? pkg.readinessBlockers.map(item => `- \`${item.code}\` at \`${item.ref}\` — ${item.message}`)
      : ['- None.']),
    '',
    '## Refresh dependencies',
    '',
    ...pkg.refreshDependencies.map(item => `- \`${item}\``),
    '',
    '## Deterministic validation',
    '',
    `- \`node tools/validate-implementation-package.js ${packageArgument}\` validates completeness and freshness.`,
    `- \`node tools/validate-implementation-package.js ${packageArgument} --require-ready\` additionally requires \`IMPLEMENTATION_READY\`.`,
    '',
    'This package creates no lifecycle identity and does not claim that prototype code is production code.',
    '',
  ];
  return lines.join('\n');
}

function validatePackage(pkg, options = {}) {
  exactKeys(pkg, PACKAGE_KEYS, 'implementation package');
  assertSafeData(pkg);
  if (pkg._generated !== true || pkg.schema !== PACKAGE_SCHEMA || pkg.packageVersion !== PACKAGE_VERSION) {
    throw new ImplementationPackageError('PACKAGE_SHAPE_INVALID', 'generated marker, schema or version is invalid');
  }
  if (!['SPEC_COMPLETE', 'IMPLEMENTATION_READY'].includes(pkg.status)) {
    throw new ImplementationPackageError('PACKAGE_SHAPE_INVALID', `unknown status ${JSON.stringify(pkg.status)}`);
  }
  if (!SHA256.test(pkg.packageDigest || '') || pkg.packageDigest !== packageDigest(pkg)) {
    throw new ImplementationPackageError('PACKAGE_DIGEST_INVALID', 'package content does not match packageDigest');
  }
  const inspection = readinessInspection(options.root || process.cwd());
  const expected = packageFromInspection(inspection);
  if (canonicalStringify(pkg) !== canonicalStringify(expected)) {
    const targetDrift = expected.readinessBlockers.find(item => item.code === 'TARGET_DRIFT');
    const apiDrift = expected.readinessBlockers.find(item => item.code === 'API_DRIFT');
    if (targetDrift) throw new ImplementationPackageError('TARGET_DRIFT', `${targetDrift.ref}: ${targetDrift.message}`);
    if (apiDrift) throw new ImplementationPackageError('API_DRIFT', `${apiDrift.ref}: ${apiDrift.message}`);
    throw new ImplementationPackageError(
      'PACKAGE_STALE',
      'package differs from current contract, observations or artifacts'
    );
  }
  const handoffFile = configuredPath(inspection.root, pkg.handoff, pkg.handoff, 'package handoff');
  if (!fs.existsSync(handoffFile) || fs.readFileSync(handoffFile, 'utf8') !== handoffMarkdown(pkg)) {
    throw new ImplementationPackageError('HANDOFF_STALE', `${pkg.handoff} is missing or stale`);
  }
  if (options.requireReady && pkg.status !== 'IMPLEMENTATION_READY') {
    const summary = pkg.readinessBlockers.map(item => `${item.code}:${item.ref}`).join(', ');
    throw new ImplementationPackageError('IMPLEMENTATION_NOT_READY', summary || 'readiness blockers are not explicit');
  }
  return pkg;
}

const HELP =
  `Usage: node tools/validate-implementation-package.js [implementation-package.json] [--require-ready]\n\n` +
  `Validates the generated package against the current canonical contract, projections,\n` +
  `target/API observations, assets, captures and Figma binding. --require-ready rejects\n` +
  `a valid SPEC_COMPLETE package that still has readiness blockers.\n`;

function parseArgs(argv) {
  const options = { file: 'implementation-package.json', requireReady: false };
  for (const arg of argv) {
    if (arg === '--help' || arg === '-h') return { help: true };
    if (arg === '--require-ready') {
      options.requireReady = true;
      continue;
    }
    if (options.file !== 'implementation-package.json') {
      throw new ImplementationPackageError('USAGE', `unexpected argument ${JSON.stringify(arg)}`);
    }
    options.file = arg;
  }
  return options;
}

function runCli(argv = process.argv.slice(2), cwd = process.cwd(), streams = {}) {
  const options = parseArgs(argv);
  if (options.help) {
    (streams.stdout || process.stdout).write(HELP);
    return null;
  }
  const root = path.resolve(cwd);
  const file = configuredPath(root, options.file, options.file, 'package path');
  const pkg = validatePackage(readJson(file, relative(root, file)), { root, requireReady: options.requireReady });
  (streams.stdout || process.stdout).write(
    `${relative(root, file)}: valid ${pkg.status} ${pkg.contract.contractId}@${pkg.contract.revision} ${pkg.packageDigest}\n`
  );
  return pkg;
}

if (require.main === module) {
  try {
    runCli();
  } catch (error) {
    const message = error instanceof ImplementationSpecError ? error.message : error && error.message;
    console.error('validate-implementation-package: ' + (message || String(error)));
    process.exitCode = 1;
  }
}

module.exports = {
  API_OBSERVATIONS_SCHEMA,
  ImplementationPackageError,
  PACKAGE_SCHEMA,
  PACKAGE_VERSION,
  TARGET_OBSERVATIONS_SCHEMA,
  apiAssumptionDigest,
  assertSafeData,
  canonicalStringify,
  digestValue,
  expectedApiAssumptions,
  expectedTargets,
  handoffMarkdown,
  packageDigest,
  packageFromInspection,
  parseArgs,
  readinessInspection,
  runCli,
  validatePackage,
};
