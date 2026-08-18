#!/usr/bin/env node
'use strict';

// Build the engineering projection of product-contract.json. The contract is
// the only editable source: Markdown, reviewer JSON, artifact bindings and the
// legacy use-case matrix are generated views carrying the same revision/digest.

const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const { ConverterPolicyError, resolveContainedPath } = require('./converter-policy.js');
const {
  ProductContractError,
  RECORD_COLLECTIONS,
  assertAdditiveEvolution,
  canonicalStringify,
  digestContract,
  loadContract,
  normaliseContract,
  validateContract,
} = require('./product-contract.js');

const GENERATED_SCHEMA = 'design-prototype/generated-contract-projection/v1';
const ARTIFACT_BINDING_SCHEMA = 'design-prototype/product-contract-artifact-binding/v1';

class ImplementationSpecError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = 'ImplementationSpecError';
    this.code = code;
  }
}

const HELP = `Usage: node tools/build-implementation-spec.js [options]

Reads the canonical product contract declared by prototype.json (default:
product-contract.json) and writes generated technical documentation.

Options:
  --contract <path>  Canonical contract path inside the prototype root
  --out <path>       Markdown output (default: docs/implementation-spec.md)
  --json <path>      Reviewer payload (default: implementation-spec.built.json)
  --tests <path>     Generated behavior-test manifest (default: implementation-tests.built.json)
  --help             Show this help
`;

function parseArgs(argv) {
  const options = {
    contract: null,
    out: 'docs/implementation-spec.md',
    json: 'implementation-spec.built.json',
    tests: 'implementation-tests.built.json',
  };
  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index];
    if (arg === '--help' || arg === '-h') return { help: true };
    if (arg === '--contract' || arg === '--out' || arg === '--json' || arg === '--tests') {
      const value = argv[(index += 1)];
      if (!value) throw new ImplementationSpecError('USAGE', `${arg} requires a value`);
      options[arg.slice(2)] = value;
      continue;
    }
    throw new ImplementationSpecError('USAGE', `unknown option: ${arg}`);
  }
  return options;
}

function isPlainObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

// Containment is converter-policy.js's decision. What stays here is only the error
// class this tool's callers already catch: the boundary throws ConverterPolicyError,
// and a caller matching on PATH_INVALID must not have to learn a second taxonomy to
// keep working. The boundary's own reason — traversal, separator, escape, or a symlink
// resolving outside the root — is what the operator reads, with the policy code
// stripped because ImplementationSpecError adds its own. ConverterPolicyError builds
// its message as `${code}: ${detail}`, which is what makes that offset exact.
//
// A failure that is not a policy refusal is a programming error here (a missing root,
// say) and is rethrown untouched rather than relabelled as an invalid path.
function contained(root, value, label) {
  try {
    return resolveContainedPath(root, value, label, { fs, path });
  } catch (error) {
    if (!(error instanceof ConverterPolicyError)) throw error;
    throw new ImplementationSpecError('PATH_INVALID', error.message.slice(error.code.length + 2));
  }
}

function loadManifest(root) {
  const file = path.join(root, 'prototype.json');
  if (!fs.existsSync(file)) return null;
  let manifest;
  try {
    manifest = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new ImplementationSpecError('MANIFEST_INVALID', `could not parse prototype.json: ${error.message}`);
  }
  if (!isPlainObject(manifest)) {
    throw new ImplementationSpecError('MANIFEST_INVALID', 'prototype.json must contain an object');
  }
  return manifest;
}

function contractPath(root, requested = null) {
  const manifest = loadManifest(root);
  const declaration = requested || (manifest && manifest.productContract) || 'product-contract.json';
  return contained(root, declaration, requested ? '--contract' : 'productContract');
}

function loadCanonicalContract(root, requested = null) {
  const file = contractPath(root, requested);
  if (!fs.existsSync(file)) {
    throw new ImplementationSpecError(
      'PRODUCT_CONTRACT_MISSING',
      `canonical product contract is missing at ${path.relative(root, file)}`
    );
  }
  const contract = loadContract(file);
  return { contract: validateContract(contract), file };
}

function contractMetadata(contract) {
  return {
    schema: GENERATED_SCHEMA,
    contractId: contract.contractId,
    schemaVersion: contract.schemaVersion,
    revision: contract.revision,
    digest: digestContract(contract),
    previousRevision: contract.lineage.previousRevision,
    previousDigest: contract.lineage.previousDigest,
  };
}

function stableIds(contract) {
  return Object.fromEntries(
    RECORD_COLLECTIONS.map(collection => [collection, contract[collection].map(item => item.id)])
  );
}

function generatedPayload(contract) {
  const normal = normaliseContract(contract);
  return sealGeneratedPayload({
    _generated: true,
    projectionType: 'implementation-spec',
    contract: contractMetadata(normal),
    stableIds: stableIds(normal),
    canonicalContract: normal,
    records: Object.fromEntries(RECORD_COLLECTIONS.map(collection => [collection, normal[collection]])),
  });
}

function generatedTestPayload(contract) {
  const actionsByAcceptance = new Map();
  for (const action of contract.actions) {
    for (const acceptanceId of action.acceptanceIds) {
      if (!actionsByAcceptance.has(acceptanceId)) actionsByAcceptance.set(acceptanceId, []);
      actionsByAcceptance.get(acceptanceId).push(action);
    }
  }
  return sealGeneratedPayload({
    _generated: true,
    projectionType: 'implementation-tests',
    contract: contractMetadata(contract),
    stableIds: stableIds(contract),
    tests: contract.acceptanceCriteria.map(acceptance => ({
      acceptanceId: acceptance.id,
      featureId: acceptance.featureId,
      statement: acceptance.statement,
      observable: acceptance.observable,
      behaviorTestRefs: acceptance.behaviorTestRefs,
      actions: (actionsByAcceptance.get(acceptance.id) || []).map(action => ({
        actionId: action.id,
        fromStateId: action.fromStateId,
        toStateId: action.toStateId,
        transport: action.transport,
        dataEffects: action.dataEffects,
        useCaseStepRefs: action.useCaseStepRefs,
        observableEffect: action.observableEffect,
      })),
    })),
  });
}

function escapeMarkdown(value) {
  return String(value).replace(/\|/g, '\\|').replace(/\r?\n/g, ' ');
}

function markdown(contract) {
  const meta = contractMetadata(contract);
  const lines = [
    '<!-- product-contract-meta ' + JSON.stringify(meta) + ' -->',
    '# Technical implementation specification',
    '',
    '> Generated from `product-contract.json`. Do not edit this projection.',
    '',
    `Contract: \`${meta.contractId}@${meta.revision}\`  `,
    `Digest: \`${meta.digest}\`  `,
    `Schema: \`${meta.schemaVersion}\``,
    '',
    '## Contract lineage',
    '',
    '```json',
    JSON.stringify(
      {
        $schema: contract.$schema,
        schemaVersion: contract.schemaVersion,
        contractId: contract.contractId,
        revision: contract.revision,
        lineage: contract.lineage,
      },
      null,
      2
    ),
    '```',
    '',
    '## Stable-ID inventory',
    '',
    '| Collection | Count | Stable IDs |',
    '| --- | ---: | --- |',
  ];
  for (const collection of RECORD_COLLECTIONS) {
    const ids = contract[collection].map(record => `\`${record.id}\``).join(', ');
    lines.push(`| ${collection} | ${contract[collection].length} | ${ids || '—'} |`);
  }
  lines.push('');

  for (const collection of RECORD_COLLECTIONS) {
    lines.push(`## ${collection}`);
    lines.push('');
    if (!contract[collection].length) {
      lines.push('_No records declared._', '');
      continue;
    }
    for (const record of contract[collection]) {
      lines.push(`### ${record.id} — ${escapeMarkdown(record.name)}`);
      lines.push('');
      lines.push(
        `Status: \`${record.epistemicStatus}\` · lifecycle: \`${record.lifecycle}\` · material: \`${record.material}\``
      );
      lines.push('');
      lines.push('```json');
      lines.push(JSON.stringify(record, null, 2));
      lines.push('```');
      lines.push('');
    }
  }
  return lines.join('\n') + '\n';
}

function writeAtomic(file, contents) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const temporary = `${file}.tmp-${process.pid}-${Math.random().toString(36).slice(2, 8)}`;
  try {
    fs.writeFileSync(temporary, contents);
    fs.renameSync(temporary, file);
  } finally {
    try {
      fs.unlinkSync(temporary);
    } catch (_) {
      // Promoted or already absent.
    }
  }
}

function fileDigest(file) {
  return `sha256:${crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')}`;
}

function projectionDigest(payload) {
  const clone = JSON.parse(JSON.stringify(payload));
  delete clone.projectionDigest;
  return `sha256:${crypto.createHash('sha256').update(recordKey(clone)).digest('hex')}`;
}

function sealGeneratedPayload(payload) {
  return { ...payload, projectionDigest: projectionDigest(payload) };
}

function bindingFor(contract, artifact, root) {
  return {
    schema: ARTIFACT_BINDING_SCHEMA,
    contract: contractMetadata(contract),
    artifact: path.relative(root, artifact).split(path.sep).join('/'),
    artifactDigest: fileDigest(artifact),
  };
}

function writeArtifactBinding(contract, artifact, bindingFile, root) {
  if (!fs.existsSync(artifact)) {
    throw new ImplementationSpecError(
      'ARTIFACT_MISSING',
      `cannot bind missing artifact ${path.relative(root, artifact)}`
    );
  }
  const binding = bindingFor(contract, artifact, root);
  writeAtomic(bindingFile, JSON.stringify(binding, null, 2) + '\n');
  return binding;
}

function assertArtifactBindingFresh(contract, artifact, bindingFile, root) {
  if (!fs.existsSync(artifact)) {
    throw new ImplementationSpecError(
      'ARTIFACT_MISSING',
      `bound artifact is missing: ${path.relative(root, artifact)}`
    );
  }
  if (!fs.existsSync(bindingFile)) {
    throw new ImplementationSpecError(
      'ARTIFACT_BINDING_MISSING',
      `artifact binding is missing: ${path.relative(root, bindingFile)}`
    );
  }
  const actual = readJson(bindingFile, path.relative(root, bindingFile));
  const expected = bindingFor(contract, artifact, root);
  if (recordKey(actual) !== recordKey(expected)) {
    throw new ImplementationSpecError(
      'ARTIFACT_BINDING_STALE',
      `${path.relative(root, bindingFile)} does not match ${expected.contract.contractId}@${expected.contract.revision} ` +
        `or ${path.relative(root, artifact)} ${expected.artifactDigest}`
    );
  }
  return actual;
}

function readJson(file, label) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new ImplementationSpecError('GENERATED_OUTPUT_INVALID', `${label}: ${error.message}`);
  }
}

function assertMetadata(expected, actual, label) {
  if (!isPlainObject(actual)) {
    throw new ImplementationSpecError('GENERATED_OUTPUT_STALE', `${label} has no contract metadata`);
  }
  for (const key of ['contractId', 'schemaVersion', 'revision', 'digest']) {
    if (actual[key] !== expected[key]) {
      throw new ImplementationSpecError(
        'GENERATED_OUTPUT_STALE',
        `${label} ${key} is ${JSON.stringify(actual[key])}; expected ${JSON.stringify(expected[key])}`
      );
    }
  }
}

function assertGeneratedJsonFresh(contract, file, label = path.basename(file)) {
  if (!fs.existsSync(file)) {
    throw new ImplementationSpecError('GENERATED_OUTPUT_MISSING', `${label} is missing`);
  }
  const payload = readJson(file, label);
  if (payload._generated !== true) {
    throw new ImplementationSpecError('GENERATED_OUTPUT_STALE', `${label} is not marked as generated`);
  }
  if (payload.projectionDigest !== projectionDigest(payload)) {
    throw new ImplementationSpecError('GENERATED_OUTPUT_STALE', `${label} content digest does not match its payload`);
  }
  assertMetadata(contractMetadata(contract), payload.contract, label);
  const expectedIds = JSON.stringify(stableIds(contract));
  if (JSON.stringify(payload.stableIds) !== expectedIds) {
    throw new ImplementationSpecError('GENERATED_OUTPUT_STALE', `${label} dropped or changed stable IDs`);
  }
  const normal = normaliseContract(contract);
  if (payload.projectionType === 'implementation-spec') {
    const expected = generatedPayload(normal);
    if (
      recordKey(payload.canonicalContract) !== recordKey(expected.canonicalContract) ||
      recordKey(payload.records) !== recordKey(expected.records)
    ) {
      throw new ImplementationSpecError(
        'GENERATED_OUTPUT_STALE',
        `${label} dropped or changed canonical records despite matching self-declared metadata`
      );
    }
  } else if (payload.projectionType === 'implementation-tests') {
    const expected = generatedTestPayload(normal);
    if (recordKey(payload.tests) !== recordKey(expected.tests)) {
      throw new ImplementationSpecError(
        'GENERATED_OUTPUT_STALE',
        `${label} dropped or changed generated behavior tests or action traces`
      );
    }
  }
  return payload;
}

function recordKey(record) {
  const sorted = value => {
    if (Array.isArray(value)) return value.map(sorted);
    if (!isPlainObject(value)) return value;
    return Object.fromEntries(
      Object.keys(value)
        .sort()
        .map(key => [key, sorted(value[key])])
    );
  };
  return JSON.stringify(sorted(record));
}

function changedFrom(base, record) {
  return recordKey(base) !== recordKey(record);
}

function retirementChange(base, candidate) {
  return (
    base.lifecycle === 'active' &&
    ['retired', 'superseded'].includes(candidate.lifecycle) &&
    candidate.retirement &&
    candidate.retirement.decisionSourceId &&
    candidate.retirement.rationale
  );
}

function selectMergedRecord(collection, id, base, published, local) {
  if (!base) {
    if (!published) return local;
    if (!local) return published;
    if (recordKey(published) !== recordKey(local)) {
      throw new ImplementationSpecError('WORKSHOP_DIVERGENCE', `${collection}/${id} is a divergent same-ID addition`);
    }
    return published;
  }
  if (!published || !local) {
    throw new ImplementationSpecError(
      'WORKSHOP_SILENT_DELETION',
      `${collection}/${id} disappeared; keep the record and use an explicit retirement or supersession decision`
    );
  }
  const publishedChanged = changedFrom(base, published);
  const localChanged = changedFrom(base, local);
  if (!publishedChanged && !localChanged) return base;
  if (publishedChanged && localChanged) {
    if (recordKey(published) !== recordKey(local)) {
      throw new ImplementationSpecError(
        'WORKSHOP_DIVERGENCE',
        `${collection}/${id} changed differently in both branches`
      );
    }
    return published;
  }
  const candidate = publishedChanged ? published : local;
  if (candidate.lifecycle !== base.lifecycle && !retirementChange(base, candidate)) {
    throw new ImplementationSpecError(
      'WORKSHOP_RETIREMENT_INVALID',
      `${collection}/${id} changed lifecycle without a decision-sourced retirement or supersession record`
    );
  }
  return candidate;
}

function mergeWorkshopContracts(base, published, local, metadata) {
  const validatedBase = validateContract(base);
  const validatedPublished = validateContract(published, { previous: validatedBase });
  const validatedLocal = validateContract(local, { previous: validatedBase });
  if (validatedPublished.contractId !== validatedLocal.contractId) {
    throw new ImplementationSpecError('WORKSHOP_CONTRACT_MISMATCH', 'published and local contract IDs differ');
  }
  if (!isPlainObject(metadata) || typeof metadata.revision !== 'string' || typeof metadata.changeId !== 'string') {
    throw new ImplementationSpecError('WORKSHOP_METADATA_INVALID', 'merge requires revision and changeId');
  }
  if (!Array.isArray(metadata.evidence) || metadata.evidence.length === 0) {
    throw new ImplementationSpecError('WORKSHOP_METADATA_INVALID', 'merge requires decision source IDs in evidence');
  }
  const merged = JSON.parse(canonicalStringify(validatedBase));
  merged.revision = metadata.revision;
  merged.lineage = {
    previousRevision: validatedBase.revision,
    previousDigest: digestContract(validatedBase),
    changeId: metadata.changeId,
    evidence: [...new Set(metadata.evidence)].sort(),
  };
  for (const collection of RECORD_COLLECTIONS) {
    const baseById = new Map(validatedBase[collection].map(record => [record.id, record]));
    const publishedById = new Map(validatedPublished[collection].map(record => [record.id, record]));
    const localById = new Map(validatedLocal[collection].map(record => [record.id, record]));
    const ids = new Set([...baseById.keys(), ...publishedById.keys(), ...localById.keys()]);
    merged[collection] = [...ids]
      .sort()
      .map(id => selectMergedRecord(collection, id, baseById.get(id), publishedById.get(id), localById.get(id)));
  }
  const validated = validateContract(merged);
  assertAdditiveEvolution(validatedBase, validated);
  return validated;
}

function build(options, cwd = process.cwd()) {
  const root = path.resolve(cwd);
  const { contract, file } = loadCanonicalContract(root, options.contract);
  const markdownOutput = contained(root, options.out || 'docs/implementation-spec.md', '--out');
  const jsonOutput = contained(root, options.json || 'implementation-spec.built.json', '--json');
  const testsOutput = contained(root, options.tests || 'implementation-tests.built.json', '--tests');
  const payload = generatedPayload(contract);
  const testsPayload = generatedTestPayload(contract);
  writeAtomic(markdownOutput, markdown(contract));
  writeAtomic(jsonOutput, JSON.stringify(payload, null, 2) + '\n');
  writeAtomic(testsOutput, JSON.stringify(testsPayload, null, 2) + '\n');
  assertGeneratedJsonFresh(contract, jsonOutput);
  assertGeneratedJsonFresh(contract, testsOutput);
  return { contract, contractFile: file, markdownOutput, jsonOutput, testsOutput, payload, testsPayload };
}

function main() {
  try {
    const options = parseArgs(process.argv.slice(2));
    if (options.help) {
      process.stdout.write(HELP);
      return;
    }
    const result = build(options);
    const meta = contractMetadata(result.contract);
    console.log(
      `wrote technical projection for ${meta.contractId}@${meta.revision} ${meta.digest} -> ` +
        `${result.markdownOutput}, ${result.jsonOutput}, ${result.testsOutput}`
    );
  } catch (error) {
    const message = error instanceof ProductContractError ? error.message : error && error.message;
    console.error('build-implementation-spec: ' + (message || String(error)));
    process.exitCode = 1;
  }
}

if (require.main === module) main();

module.exports = {
  ARTIFACT_BINDING_SCHEMA,
  GENERATED_SCHEMA,
  ImplementationSpecError,
  assertArtifactBindingFresh,
  assertGeneratedJsonFresh,
  assertMetadata,
  bindingFor,
  build,
  contained,
  contractMetadata,
  contractPath,
  fileDigest,
  generatedPayload,
  generatedTestPayload,
  loadCanonicalContract,
  markdown,
  mergeWorkshopContracts,
  parseArgs,
  projectionDigest,
  sealGeneratedPayload,
  stableIds,
  writeArtifactBinding,
  writeAtomic,
};
