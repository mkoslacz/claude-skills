#!/usr/bin/env node
'use strict';

// Canonical product-contract reader, validator, normaliser and evolution guard.
// The contract is authored once as product-contract.json. Every Markdown, test,
// review-page and implementation-package view is a generated projection of it.

const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const SCHEMA_ID = 'https://openai.com/codex/design-prototype/product-contract.schema.json';
const SCHEMA_VERSION = '1.0.0';
const RECORD_COLLECTIONS = Object.freeze([
  'sources',
  'implementationTargets',
  'roles',
  'features',
  'screens',
  'states',
  'entities',
  'fields',
  'relationships',
  'businessRules',
  'integrations',
  'endpoints',
  'events',
  'jobs',
  'acceptanceCriteria',
  'actions',
  'useCases',
]);

const COMMON_KEYS = Object.freeze([
  'id',
  'name',
  'epistemicStatus',
  'lifecycle',
  'material',
  'evidence',
  'decision',
  'retirement',
]);
const EPISTEMIC_STATUSES = new Set(['observed', 'inferred', 'proposed', 'unresolved', 'not_applicable']);
const LIFECYCLES = new Set(['active', 'retired', 'superseded']);
const DECISION_STATES = new Set(['accepted', 'pending', 'not_required']);
const ID_PATTERN = /^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+$/;
const SEMVER_PATTERN = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;
const DIGEST_PATTERN = /^sha256:[a-f0-9]{64}$/;
const HTTP_METHODS = new Set(['GET', 'POST', 'PUT', 'PATCH', 'DELETE']);
const EFFECT_KINDS = new Set(['navigation', 'state_mutation', 'validated_workflow', 'download', 'rendered_result']);

const RECORD_KEYS = Object.freeze({
  sources: ['kind', 'locator', 'revision', 'observedAt'],
  implementationTargets: ['kind', 'locator', 'baseline', 'concerns'],
  roles: ['description', 'permissionIds'],
  features: ['goal', 'roleIds', 'acceptanceIds'],
  screens: ['path', 'featureIds', 'stateIds', 'visibleActionIds'],
  states: ['axis', 'value', 'kind', 'screenIds'],
  entities: ['owner', 'sourceOfTruthIntegrationId', 'persistence', 'invariants'],
  fields: ['entityId', 'fieldName', 'type', 'required', 'nullable', 'default', 'enumValues', 'validation', 'computed'],
  relationships: ['fromEntityId', 'toEntityId', 'cardinality', 'required', 'invariants', 'persistence'],
  businessRules: ['statement', 'appliesToIds'],
  integrations: ['kind', 'owner', 'sourceOfTruth', 'dependency', 'operationIds'],
  endpoints: [
    'integrationId',
    'method',
    'path',
    'auth',
    'request',
    'response',
    'errors',
    'pagination',
    'idempotency',
    'rateLimit',
    'eventIds',
    'jobIds',
  ],
  events: ['integrationId', 'producerActionId', 'payload', 'consumerJobIds', 'ordering'],
  jobs: ['integrationId', 'triggerEventIds', 'input', 'output', 'retry', 'ordering'],
  acceptanceCriteria: ['featureId', 'statement', 'observable', 'behaviorTestRefs'],
  actions: [
    'featureId',
    'screenIds',
    'actorRoleIds',
    'fromStateId',
    'toStateId',
    'dataEffects',
    'transport',
    'acceptanceIds',
    'useCaseStepRefs',
    'businessRuleIds',
    'implementationTargetIds',
    'observableEffect',
    'visibility',
  ],
  useCases: [
    'featureId',
    'actorRoleId',
    'goal',
    'preconditions',
    'trigger',
    'stateIds',
    'screenIds',
    'businessRuleIds',
    'steps',
  ],
});

class ProductContractError extends Error {
  constructor(code, message, details = []) {
    super(`${code}: ${message}${details.length ? `\n${details.join('\n')}` : ''}`);
    this.name = 'ProductContractError';
    this.code = code;
    this.details = details;
  }
}

function isPlainObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function pointer(pathParts) {
  if (pathParts.length === 0) return '/';
  return '/' + pathParts.map(part => String(part).replace(/~/g, '~0').replace(/\//g, '~1')).join('/');
}

class ValidationContext {
  constructor() {
    this.errors = [];
    this.records = new Map();
    this.collections = new Map();
  }

  add(code, pathParts, message) {
    this.errors.push(`[${code}] ${pointer(pathParts)} ${message}`);
  }

  finish() {
    if (this.errors.length) {
      throw new ProductContractError(
        'PRODUCT_CONTRACT_INVALID',
        `${this.errors.length} validation error${this.errors.length === 1 ? '' : 's'}`,
        this.errors
      );
    }
  }
}

function expectObject(ctx, value, pathParts, allowed, required = allowed) {
  if (!isPlainObject(value)) {
    ctx.add('TYPE', pathParts, 'must be an object');
    return false;
  }
  const allowedSet = new Set(allowed);
  for (const key of Object.keys(value)) {
    if (!allowedSet.has(key)) ctx.add('UNKNOWN_FIELD', [...pathParts, key], 'is not allowed');
  }
  for (const key of required) {
    if (!Object.prototype.hasOwnProperty.call(value, key)) ctx.add('MISSING_FIELD', [...pathParts, key], 'is required');
  }
  return true;
}

function expectString(ctx, value, pathParts, { pattern = null, nullable = false } = {}) {
  if (nullable && value === null) return;
  if (typeof value !== 'string' || value.trim() === '') {
    ctx.add('TYPE', pathParts, 'must be a non-empty string');
    return;
  }
  if (pattern && !pattern.test(value)) ctx.add('FORMAT', pathParts, `has invalid format: ${JSON.stringify(value)}`);
}

function expectBoolean(ctx, value, pathParts) {
  if (typeof value !== 'boolean') ctx.add('TYPE', pathParts, 'must be a boolean');
}

function expectArray(ctx, value, pathParts, { nonEmpty = false, strings = false } = {}) {
  if (!Array.isArray(value)) {
    ctx.add('TYPE', pathParts, 'must be an array');
    return false;
  }
  if (nonEmpty && value.length === 0) ctx.add('EMPTY', pathParts, 'must not be empty');
  if (strings) {
    const seen = new Set();
    value.forEach((entry, index) => {
      expectString(ctx, entry, [...pathParts, index]);
      if (typeof entry === 'string') {
        if (seen.has(entry)) ctx.add('DUPLICATE', [...pathParts, index], `duplicates ${JSON.stringify(entry)}`);
        seen.add(entry);
      }
    });
  }
  return true;
}

function expectEnum(ctx, value, pathParts, allowed) {
  if (!allowed.has(value)) ctx.add('ENUM', pathParts, `must be one of ${[...allowed].join(', ')}`);
}

function checkSafeContent(ctx, value, pathParts = []) {
  const sensitiveKey =
    /^(?:password|passwd|secret|api[-_]?key|access[-_]?token|refresh[-_]?token|authorization|cookie|private[-_]?key|service[-_]?account)$/i;
  const commandKey = /^(?:command|commands|script|shell|exec|executable)$/i;
  const unsafeValues = [
    /-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/,
    /\bBearer\s+[A-Za-z0-9._~+\/-]{8,}/i,
    /\b(?:sk|gh[pousr])[-_][A-Za-z0-9]{12,}\b/,
    /\bAKIA[0-9A-Z]{16}\b/,
    /\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?):\/\/[^\s/:@]+:[^\s/@]+@/i,
    /(?:^|\s)(?:sudo\s+|rm\s+-rf\b|(?:ba)?sh\s+-c\b|node\s+-e\b|python\d*\s+-c\b|curl\b[^\n]*\|\s*(?:ba)?sh\b)/i,
  ];
  if (Array.isArray(value)) {
    value.forEach((entry, index) => checkSafeContent(ctx, entry, [...pathParts, index]));
    return;
  }
  if (isPlainObject(value)) {
    for (const [key, entry] of Object.entries(value)) {
      if (sensitiveKey.test(key) && entry !== null && entry !== '') {
        ctx.add('SECRET', [...pathParts, key], 'credential-bearing keys are forbidden');
      }
      if (commandKey.test(key))
        ctx.add('UNTRUSTED_COMMAND', [...pathParts, key], 'executable instructions are forbidden');
      checkSafeContent(ctx, entry, [...pathParts, key]);
    }
    return;
  }
  if (typeof value === 'string') {
    if (unsafeValues.some(pattern => pattern.test(value)))
      ctx.add('UNSAFE_VALUE', pathParts, 'contains a secret or executable command');
    const email = value.match(/\b[A-Z0-9._%+-]+@([A-Z0-9.-]+\.[A-Z]{2,})\b/i);
    if (email && !/(?:^|\.)(?:example\.(?:com|org|net)|test|invalid)$/i.test(email[1])) {
      ctx.add('PERSONAL_DATA', pathParts, 'example email must use a reserved example domain');
    }
  }
}

function validateEvidence(ctx, evidence, pathParts) {
  if (!expectArray(ctx, evidence, pathParts, { nonEmpty: true })) return;
  const keys = ['sourceId', 'locator'];
  evidence.forEach((entry, index) => {
    const itemPath = [...pathParts, index];
    if (!expectObject(ctx, entry, itemPath, keys)) return;
    expectString(ctx, entry.sourceId, [...itemPath, 'sourceId'], { pattern: ID_PATTERN });
    expectString(ctx, entry.locator, [...itemPath, 'locator']);
  });
}

function validateDecision(ctx, decision, pathParts) {
  const keys = ['state', 'sourceId', 'rationale'];
  if (!expectObject(ctx, decision, pathParts, keys)) return;
  expectEnum(ctx, decision.state, [...pathParts, 'state'], DECISION_STATES);
  expectString(ctx, decision.sourceId, [...pathParts, 'sourceId'], { pattern: ID_PATTERN });
  expectString(ctx, decision.rationale, [...pathParts, 'rationale']);
}

function validateRetirement(ctx, retirement, lifecycle, pathParts) {
  if (lifecycle === 'active') {
    if (retirement !== null) ctx.add('LIFECYCLE', pathParts, 'must be null while lifecycle is active');
    return;
  }
  const keys = ['decisionSourceId', 'rationale', 'supersededById'];
  if (!isPlainObject(retirement)) {
    ctx.add('LIFECYCLE', pathParts, 'must be an explicit retirement object when lifecycle is not active');
    return;
  }
  if (!expectObject(ctx, retirement, pathParts, keys)) return;
  expectString(ctx, retirement.decisionSourceId, [...pathParts, 'decisionSourceId'], { pattern: ID_PATTERN });
  expectString(ctx, retirement.rationale, [...pathParts, 'rationale']);
  if (lifecycle === 'superseded') {
    expectString(ctx, retirement.supersededById, [...pathParts, 'supersededById'], { pattern: ID_PATTERN });
  } else if (retirement.supersededById !== null) {
    ctx.add('LIFECYCLE', [...pathParts, 'supersededById'], 'must be null for a retired record');
  }
}

function validateRecordMetadata(ctx, record, collection, index) {
  const pathParts = [collection, index];
  const allowed = [...COMMON_KEYS, ...RECORD_KEYS[collection]];
  if (!expectObject(ctx, record, pathParts, allowed)) return false;
  expectString(ctx, record.id, [...pathParts, 'id'], { pattern: ID_PATTERN });
  expectString(ctx, record.name, [...pathParts, 'name']);
  expectEnum(ctx, record.epistemicStatus, [...pathParts, 'epistemicStatus'], EPISTEMIC_STATUSES);
  expectEnum(ctx, record.lifecycle, [...pathParts, 'lifecycle'], LIFECYCLES);
  expectBoolean(ctx, record.material, [...pathParts, 'material']);
  validateEvidence(ctx, record.evidence, [...pathParts, 'evidence']);
  validateDecision(ctx, record.decision, [...pathParts, 'decision']);
  validateRetirement(ctx, record.retirement, record.lifecycle, [...pathParts, 'retirement']);
  if (record.epistemicStatus === 'unresolved' && record.material === true) {
    ctx.add('MATERIAL_UNRESOLVED', pathParts, 'material records may not remain unresolved');
  }
  if (record.material === true && record.decision && record.decision.state === 'pending') {
    ctx.add('MATERIAL_UNRESOLVED', [...pathParts, 'decision'], 'material decisions may not remain pending');
  }
  if (record.epistemicStatus === 'unresolved' && record.decision && record.decision.state !== 'pending') {
    ctx.add('STATUS_DECISION', pathParts, 'unresolved status requires a pending decision');
  }
  if (record.epistemicStatus === 'not_applicable' && record.material !== false) {
    ctx.add('STATUS_DECISION', pathParts, 'not_applicable records must be non-material');
  }
  if (typeof record.id === 'string') {
    if (ctx.records.has(record.id)) {
      ctx.add('DUPLICATE_ID', [...pathParts, 'id'], `duplicates ${ctx.records.get(record.id).path}`);
    } else {
      const registered = { collection, record, path: pointer(pathParts) };
      ctx.records.set(record.id, registered);
      if (!ctx.collections.has(collection)) ctx.collections.set(collection, new Map());
      ctx.collections.get(collection).set(record.id, record);
    }
  }
  return true;
}

function stringArray(ctx, record, key, pathParts, nonEmpty = false) {
  expectArray(ctx, record[key], [...pathParts, key], { nonEmpty, strings: true });
}

function explicitShape(ctx, value, pathParts, keys) {
  return expectObject(ctx, value, pathParts, keys);
}

function validateRecordShape(ctx, collection, record, index) {
  const base = [collection, index];
  switch (collection) {
    case 'sources':
      expectEnum(
        ctx,
        record.kind,
        [...base, 'kind'],
        new Set(['operator', 'repository', 'api', 'research', 'decision', 'model_hypothesis'])
      );
      expectString(ctx, record.locator, [...base, 'locator']);
      expectString(ctx, record.revision, [...base, 'revision']);
      expectString(ctx, record.observedAt, [...base, 'observedAt']);
      break;
    case 'implementationTargets':
      expectEnum(ctx, record.kind, [...base, 'kind'], new Set(['repository', 'service', 'prototype']));
      expectString(ctx, record.locator, [...base, 'locator']);
      if (record.baseline !== null)
        expectString(ctx, record.baseline, [...base, 'baseline'], { pattern: /^[a-f0-9]{40}$/ });
      stringArray(ctx, record, 'concerns', base, true);
      break;
    case 'roles':
      expectString(ctx, record.description, [...base, 'description']);
      stringArray(ctx, record, 'permissionIds', base);
      break;
    case 'features':
      expectString(ctx, record.goal, [...base, 'goal']);
      stringArray(ctx, record, 'roleIds', base, true);
      stringArray(ctx, record, 'acceptanceIds', base, true);
      break;
    case 'screens':
      expectString(ctx, record.path, [...base, 'path']);
      if (
        typeof record.path === 'string' &&
        (path.isAbsolute(record.path) || record.path.split(/[\\/]/).includes('..'))
      ) {
        ctx.add('PATH_ESCAPE', [...base, 'path'], 'must be a contained relative path');
      }
      stringArray(ctx, record, 'featureIds', base, true);
      stringArray(ctx, record, 'stateIds', base, true);
      stringArray(ctx, record, 'visibleActionIds', base);
      break;
    case 'states':
      expectString(ctx, record.axis, [...base, 'axis']);
      expectString(ctx, record.value, [...base, 'value']);
      expectEnum(ctx, record.kind, [...base, 'kind'], new Set(['normal', 'empty', 'loading', 'error', 'permission']));
      stringArray(ctx, record, 'screenIds', base, true);
      break;
    case 'entities': {
      expectString(ctx, record.owner, [...base, 'owner']);
      expectString(ctx, record.sourceOfTruthIntegrationId, [...base, 'sourceOfTruthIntegrationId'], {
        pattern: ID_PATTERN,
      });
      const persistence = record.persistence;
      if (explicitShape(ctx, persistence, [...base, 'persistence'], ['mode', 'consistency', 'cache'])) {
        expectEnum(
          ctx,
          persistence.mode,
          [...base, 'persistence', 'mode'],
          new Set(['persisted', 'ephemeral', 'external'])
        );
        expectString(ctx, persistence.consistency, [...base, 'persistence', 'consistency']);
        expectString(ctx, persistence.cache, [...base, 'persistence', 'cache']);
      }
      stringArray(ctx, record, 'invariants', base, true);
      break;
    }
    case 'fields': {
      expectString(ctx, record.entityId, [...base, 'entityId'], { pattern: ID_PATTERN });
      expectString(ctx, record.fieldName, [...base, 'fieldName']);
      expectEnum(
        ctx,
        record.type,
        [...base, 'type'],
        new Set(['string', 'integer', 'number', 'boolean', 'date', 'datetime', 'uuid', 'json'])
      );
      expectBoolean(ctx, record.required, [...base, 'required']);
      expectBoolean(ctx, record.nullable, [...base, 'nullable']);
      expectArray(ctx, record.enumValues, [...base, 'enumValues']);
      const validation = record.validation;
      if (
        explicitShape(
          ctx,
          validation,
          [...base, 'validation'],
          ['minimum', 'maximum', 'minLength', 'maxLength', 'pattern', 'format']
        )
      ) {
        for (const key of ['minimum', 'maximum', 'minLength', 'maxLength']) {
          if (validation[key] !== null && !Number.isFinite(validation[key]))
            ctx.add('TYPE', [...base, 'validation', key], 'must be a finite number or null');
        }
        if (validation.pattern !== null) {
          expectString(ctx, validation.pattern, [...base, 'validation', 'pattern']);
          try {
            new RegExp(validation.pattern);
          } catch (_) {
            ctx.add('FORMAT', [...base, 'validation', 'pattern'], 'must compile as a regular expression');
          }
        }
        if (validation.format !== null) expectString(ctx, validation.format, [...base, 'validation', 'format']);
      }
      const computed = record.computed;
      if (explicitShape(ctx, computed, [...base, 'computed'], ['enabled', 'expression'])) {
        expectBoolean(ctx, computed.enabled, [...base, 'computed', 'enabled']);
        if (computed.enabled) expectString(ctx, computed.expression, [...base, 'computed', 'expression']);
        else if (computed.expression !== null)
          ctx.add('COMPUTED', [...base, 'computed', 'expression'], 'must be null when computed.enabled is false');
      }
      if (record.required === true && record.nullable === false && record.default === null) {
        ctx.add(
          'FIELD_DEFAULT',
          [...base, 'default'],
          'required non-null fields need a safe explicit default or a creation-time value marker'
        );
      }
      if (
        Array.isArray(record.enumValues) &&
        record.enumValues.length &&
        record.default !== null &&
        !record.enumValues.includes(record.default)
      ) {
        ctx.add('FIELD_ENUM', [...base, 'default'], 'must occur in enumValues');
      }
      break;
    }
    case 'relationships':
      expectString(ctx, record.fromEntityId, [...base, 'fromEntityId'], { pattern: ID_PATTERN });
      expectString(ctx, record.toEntityId, [...base, 'toEntityId'], { pattern: ID_PATTERN });
      expectEnum(
        ctx,
        record.cardinality,
        [...base, 'cardinality'],
        new Set(['one_to_one', 'one_to_many', 'many_to_one', 'many_to_many'])
      );
      expectBoolean(ctx, record.required, [...base, 'required']);
      stringArray(ctx, record, 'invariants', base, true);
      expectString(ctx, record.persistence, [...base, 'persistence']);
      break;
    case 'businessRules':
      expectString(ctx, record.statement, [...base, 'statement']);
      stringArray(ctx, record, 'appliesToIds', base, true);
      break;
    case 'integrations':
      expectEnum(ctx, record.kind, [...base, 'kind'], new Set(['internal', 'external', 'local', 'browser']));
      expectString(ctx, record.owner, [...base, 'owner']);
      expectString(ctx, record.sourceOfTruth, [...base, 'sourceOfTruth']);
      expectString(ctx, record.dependency, [...base, 'dependency']);
      stringArray(ctx, record, 'operationIds', base, true);
      break;
    case 'endpoints':
      validateEndpointShape(ctx, record, base);
      break;
    case 'events':
      expectString(ctx, record.integrationId, [...base, 'integrationId'], { pattern: ID_PATTERN });
      expectString(ctx, record.producerActionId, [...base, 'producerActionId'], { pattern: ID_PATTERN });
      validatePayload(ctx, record.payload, [...base, 'payload']);
      stringArray(ctx, record, 'consumerJobIds', base);
      expectString(ctx, record.ordering, [...base, 'ordering']);
      break;
    case 'jobs':
      expectString(ctx, record.integrationId, [...base, 'integrationId'], { pattern: ID_PATTERN });
      stringArray(ctx, record, 'triggerEventIds', base, true);
      validatePayload(ctx, record.input, [...base, 'input']);
      validatePayload(ctx, record.output, [...base, 'output']);
      if (explicitShape(ctx, record.retry, [...base, 'retry'], ['maximumAttempts', 'backoff'])) {
        if (!Number.isSafeInteger(record.retry.maximumAttempts) || record.retry.maximumAttempts < 1)
          ctx.add('TYPE', [...base, 'retry', 'maximumAttempts'], 'must be a positive integer');
        expectString(ctx, record.retry.backoff, [...base, 'retry', 'backoff']);
      }
      expectString(ctx, record.ordering, [...base, 'ordering']);
      break;
    case 'acceptanceCriteria':
      expectString(ctx, record.featureId, [...base, 'featureId'], { pattern: ID_PATTERN });
      expectString(ctx, record.statement, [...base, 'statement']);
      expectString(ctx, record.observable, [...base, 'observable']);
      stringArray(ctx, record, 'behaviorTestRefs', base, true);
      break;
    case 'actions':
      validateActionShape(ctx, record, base);
      break;
    case 'useCases':
      validateUseCaseShape(ctx, record, base);
      break;
    default:
      ctx.add('INTERNAL', base, `unsupported collection ${collection}`);
  }
}

function validatePayload(ctx, value, pathParts) {
  const keys = ['entityId', 'fieldIds', 'example'];
  if (!explicitShape(ctx, value, pathParts, keys)) return;
  if (value.entityId !== null) expectString(ctx, value.entityId, [...pathParts, 'entityId'], { pattern: ID_PATTERN });
  expectArray(ctx, value.fieldIds, [...pathParts, 'fieldIds'], { strings: true });
}

function validateEndpointShape(ctx, record, base) {
  expectString(ctx, record.integrationId, [...base, 'integrationId'], { pattern: ID_PATTERN });
  expectEnum(ctx, record.method, [...base, 'method'], HTTP_METHODS);
  expectString(ctx, record.path, [...base, 'path']);
  if (typeof record.path === 'string' && !record.path.startsWith('/'))
    ctx.add('FORMAT', [...base, 'path'], 'must start with /');
  if (explicitShape(ctx, record.auth, [...base, 'auth'], ['mode', 'roleIds', 'permissionRules'])) {
    expectEnum(ctx, record.auth.mode, [...base, 'auth', 'mode'], new Set(['none', 'session', 'oauth2', 'service']));
    expectArray(ctx, record.auth.roleIds, [...base, 'auth', 'roleIds'], { strings: true });
    expectArray(ctx, record.auth.permissionRules, [...base, 'auth', 'permissionRules'], {
      nonEmpty: record.auth.mode !== 'none',
      strings: true,
    });
  }
  validatePayload(ctx, record.request, [...base, 'request']);
  validatePayload(ctx, record.response, [...base, 'response']);
  if (expectArray(ctx, record.errors, [...base, 'errors'], { nonEmpty: true })) {
    record.errors.forEach((error, index) => {
      const errorPath = [...base, 'errors', index];
      if (!explicitShape(ctx, error, errorPath, ['status', 'code', 'condition', 'example'])) return;
      if (!Number.isSafeInteger(error.status) || error.status < 400 || error.status > 599)
        ctx.add('TYPE', [...errorPath, 'status'], 'must be an HTTP error status');
      expectString(ctx, error.code, [...errorPath, 'code']);
      expectString(ctx, error.condition, [...errorPath, 'condition']);
    });
  }
  if (explicitShape(ctx, record.pagination, [...base, 'pagination'], ['mode', 'requestFieldIds', 'responseFieldIds'])) {
    expectEnum(ctx, record.pagination.mode, [...base, 'pagination', 'mode'], new Set(['none', 'cursor', 'offset']));
    expectArray(ctx, record.pagination.requestFieldIds, [...base, 'pagination', 'requestFieldIds'], { strings: true });
    expectArray(ctx, record.pagination.responseFieldIds, [...base, 'pagination', 'responseFieldIds'], {
      strings: true,
    });
  }
  if (explicitShape(ctx, record.idempotency, [...base, 'idempotency'], ['mode', 'keyFieldId', 'scope'])) {
    expectEnum(ctx, record.idempotency.mode, [...base, 'idempotency', 'mode'], new Set(['none', 'key', 'natural']));
    if (record.idempotency.mode === 'key')
      expectString(ctx, record.idempotency.keyFieldId, [...base, 'idempotency', 'keyFieldId'], { pattern: ID_PATTERN });
    else if (record.idempotency.keyFieldId !== null)
      ctx.add('IDEMPOTENCY', [...base, 'idempotency', 'keyFieldId'], 'must be null unless mode is key');
    expectString(ctx, record.idempotency.scope, [...base, 'idempotency', 'scope']);
  }
  if (explicitShape(ctx, record.rateLimit, [...base, 'rateLimit'], ['policy', 'retryAfter'])) {
    expectString(ctx, record.rateLimit.policy, [...base, 'rateLimit', 'policy']);
    expectString(ctx, record.rateLimit.retryAfter, [...base, 'rateLimit', 'retryAfter']);
  }
  stringArray(ctx, record, 'eventIds', base);
  stringArray(ctx, record, 'jobIds', base);
}

function validateActionShape(ctx, record, base) {
  expectString(ctx, record.featureId, [...base, 'featureId'], { pattern: ID_PATTERN });
  stringArray(ctx, record, 'screenIds', base, true);
  stringArray(ctx, record, 'actorRoleIds', base, true);
  expectString(ctx, record.fromStateId, [...base, 'fromStateId'], { pattern: ID_PATTERN });
  expectString(ctx, record.toStateId, [...base, 'toStateId'], { pattern: ID_PATTERN });
  if (expectArray(ctx, record.dataEffects, [...base, 'dataEffects'], { nonEmpty: true })) {
    record.dataEffects.forEach((effect, index) => {
      const effectPath = [...base, 'dataEffects', index];
      if (!explicitShape(ctx, effect, effectPath, ['entityId', 'fieldIds', 'operation'])) return;
      expectString(ctx, effect.entityId, [...effectPath, 'entityId'], { pattern: ID_PATTERN });
      expectArray(ctx, effect.fieldIds, [...effectPath, 'fieldIds'], { nonEmpty: true, strings: true });
      expectEnum(ctx, effect.operation, [...effectPath, 'operation'], new Set(['read', 'create', 'update', 'delete']));
    });
  }
  if (explicitShape(ctx, record.transport, [...base, 'transport'], ['kind', 'endpointId', 'integrationId'])) {
    expectEnum(
      ctx,
      record.transport.kind,
      [...base, 'transport', 'kind'],
      new Set(['endpoint', 'local', 'navigation', 'browser'])
    );
    if (record.transport.kind === 'endpoint')
      expectString(ctx, record.transport.endpointId, [...base, 'transport', 'endpointId'], { pattern: ID_PATTERN });
    else if (record.transport.endpointId !== null)
      ctx.add('TRANSPORT', [...base, 'transport', 'endpointId'], 'must be null for non-endpoint transports');
    expectString(ctx, record.transport.integrationId, [...base, 'transport', 'integrationId'], { pattern: ID_PATTERN });
  }
  stringArray(ctx, record, 'acceptanceIds', base, true);
  if (expectArray(ctx, record.useCaseStepRefs, [...base, 'useCaseStepRefs'], { nonEmpty: true })) {
    record.useCaseStepRefs.forEach((ref, index) => {
      const refPath = [...base, 'useCaseStepRefs', index];
      if (!explicitShape(ctx, ref, refPath, ['useCaseId', 'stepId'])) return;
      expectString(ctx, ref.useCaseId, [...refPath, 'useCaseId'], { pattern: ID_PATTERN });
      expectString(ctx, ref.stepId, [...refPath, 'stepId'], { pattern: ID_PATTERN });
    });
  }
  stringArray(ctx, record, 'businessRuleIds', base, true);
  stringArray(ctx, record, 'implementationTargetIds', base, true);
  if (
    explicitShape(ctx, record.observableEffect, [...base, 'observableEffect'], ['kind', 'targetRef', 'description'])
  ) {
    expectEnum(ctx, record.observableEffect.kind, [...base, 'observableEffect', 'kind'], EFFECT_KINDS);
    expectString(ctx, record.observableEffect.targetRef, [...base, 'observableEffect', 'targetRef']);
    expectString(ctx, record.observableEffect.description, [...base, 'observableEffect', 'description']);
  }
  expectEnum(ctx, record.visibility, [...base, 'visibility'], new Set(['visible', 'system']));
}

function validateUseCaseShape(ctx, record, base) {
  expectString(ctx, record.featureId, [...base, 'featureId'], { pattern: ID_PATTERN });
  expectString(ctx, record.actorRoleId, [...base, 'actorRoleId'], { pattern: ID_PATTERN });
  expectString(ctx, record.goal, [...base, 'goal']);
  expectArray(ctx, record.preconditions, [...base, 'preconditions'], { nonEmpty: true, strings: true });
  expectString(ctx, record.trigger, [...base, 'trigger']);
  stringArray(ctx, record, 'stateIds', base, true);
  stringArray(ctx, record, 'screenIds', base, true);
  stringArray(ctx, record, 'businessRuleIds', base, true);
  if (expectArray(ctx, record.steps, [...base, 'steps'], { nonEmpty: true })) {
    const seen = new Set();
    record.steps.forEach((step, index) => {
      const stepPath = [...base, 'steps', index];
      const keys = [
        'id',
        'name',
        'epistemicStatus',
        'lifecycle',
        'material',
        'evidence',
        'decision',
        'retirement',
        'actionId',
        'fromStateId',
        'toStateId',
        'acceptanceIds',
        'expectedEffect',
      ];
      if (!expectObject(ctx, step, stepPath, keys)) return;
      expectString(ctx, step.id, [...stepPath, 'id'], { pattern: ID_PATTERN });
      expectString(ctx, step.name, [...stepPath, 'name']);
      expectEnum(ctx, step.epistemicStatus, [...stepPath, 'epistemicStatus'], EPISTEMIC_STATUSES);
      expectEnum(ctx, step.lifecycle, [...stepPath, 'lifecycle'], LIFECYCLES);
      expectBoolean(ctx, step.material, [...stepPath, 'material']);
      validateEvidence(ctx, step.evidence, [...stepPath, 'evidence']);
      validateDecision(ctx, step.decision, [...stepPath, 'decision']);
      validateRetirement(ctx, step.retirement, step.lifecycle, [...stepPath, 'retirement']);
      expectString(ctx, step.actionId, [...stepPath, 'actionId'], { pattern: ID_PATTERN });
      expectString(ctx, step.fromStateId, [...stepPath, 'fromStateId'], { pattern: ID_PATTERN });
      expectString(ctx, step.toStateId, [...stepPath, 'toStateId'], { pattern: ID_PATTERN });
      expectArray(ctx, step.acceptanceIds, [...stepPath, 'acceptanceIds'], { nonEmpty: true, strings: true });
      expectString(ctx, step.expectedEffect, [...stepPath, 'expectedEffect']);
      if (step.epistemicStatus === 'unresolved' && step.material === true)
        ctx.add('MATERIAL_UNRESOLVED', stepPath, 'material steps may not remain unresolved');
      if (step.material === true && step.decision && step.decision.state === 'pending')
        ctx.add('MATERIAL_UNRESOLVED', [...stepPath, 'decision'], 'material step decisions may not remain pending');
      if (typeof step.id === 'string') {
        if (seen.has(step.id)) ctx.add('DUPLICATE_ID', [...stepPath, 'id'], 'duplicates another step in this use case');
        seen.add(step.id);
        if (ctx.records.has(step.id))
          ctx.add('DUPLICATE_ID', [...stepPath, 'id'], `duplicates ${ctx.records.get(step.id).path}`);
        else
          ctx.records.set(step.id, {
            collection: 'useCaseSteps',
            record: step,
            path: pointer(stepPath),
            parent: record.id,
          });
      }
    });
  }
}

function recordById(ctx, id, expectedCollection, pathParts, { active = true } = {}) {
  const found = ctx.records.get(id);
  if (!found) {
    ctx.add('DANGLING_REF', pathParts, `references missing record ${JSON.stringify(id)}`);
    return null;
  }
  const expected = Array.isArray(expectedCollection) ? expectedCollection : [expectedCollection];
  if (!expected.includes(found.collection)) {
    ctx.add(
      'WRONG_REF_TYPE',
      pathParts,
      `${JSON.stringify(id)} is ${found.collection}, expected ${expected.join(' or ')}`
    );
    return null;
  }
  if (active && found.record.lifecycle !== 'active')
    ctx.add('RETIRED_REF', pathParts, `${JSON.stringify(id)} is not active`);
  return found.record;
}

function refs(ctx, values, collection, pathParts) {
  if (!Array.isArray(values)) return;
  values.forEach((id, index) => recordById(ctx, id, collection, [...pathParts, index]));
}

function validateRecordReferences(ctx, collection, record, index) {
  const base = [collection, index];
  for (const [evidenceIndex, evidence] of (record.evidence || []).entries()) {
    recordById(ctx, evidence.sourceId, 'sources', [...base, 'evidence', evidenceIndex, 'sourceId'], { active: false });
  }
  if (record.decision)
    recordById(ctx, record.decision.sourceId, 'sources', [...base, 'decision', 'sourceId'], { active: false });
  if (record.retirement) {
    recordById(ctx, record.retirement.decisionSourceId, 'sources', [...base, 'retirement', 'decisionSourceId'], {
      active: false,
    });
    if (record.retirement.supersededById) {
      recordById(ctx, record.retirement.supersededById, collection, [...base, 'retirement', 'supersededById']);
    }
  }
  if (record.lifecycle !== 'active') return;
  switch (collection) {
    case 'features':
      refs(ctx, record.roleIds, 'roles', [...base, 'roleIds']);
      refs(ctx, record.acceptanceIds, 'acceptanceCriteria', [...base, 'acceptanceIds']);
      break;
    case 'screens':
      refs(ctx, record.featureIds, 'features', [...base, 'featureIds']);
      refs(ctx, record.stateIds, 'states', [...base, 'stateIds']);
      refs(ctx, record.visibleActionIds, 'actions', [...base, 'visibleActionIds']);
      break;
    case 'states':
      refs(ctx, record.screenIds, 'screens', [...base, 'screenIds']);
      break;
    case 'entities':
      recordById(ctx, record.sourceOfTruthIntegrationId, 'integrations', [...base, 'sourceOfTruthIntegrationId']);
      break;
    case 'fields':
      recordById(ctx, record.entityId, 'entities', [...base, 'entityId']);
      break;
    case 'relationships':
      recordById(ctx, record.fromEntityId, 'entities', [...base, 'fromEntityId']);
      recordById(ctx, record.toEntityId, 'entities', [...base, 'toEntityId']);
      break;
    case 'businessRules':
      refs(ctx, record.appliesToIds, [...RECORD_COLLECTIONS, 'useCaseSteps'], [...base, 'appliesToIds']);
      break;
    case 'integrations':
      refs(ctx, record.operationIds, ['actions', 'endpoints', 'events', 'jobs'], [...base, 'operationIds']);
      break;
    case 'endpoints':
      validateEndpointReferences(ctx, record, base);
      break;
    case 'events':
      recordById(ctx, record.integrationId, 'integrations', [...base, 'integrationId']);
      recordById(ctx, record.producerActionId, 'actions', [...base, 'producerActionId']);
      payloadRefs(ctx, record.payload, [...base, 'payload']);
      refs(ctx, record.consumerJobIds, 'jobs', [...base, 'consumerJobIds']);
      break;
    case 'jobs':
      recordById(ctx, record.integrationId, 'integrations', [...base, 'integrationId']);
      refs(ctx, record.triggerEventIds, 'events', [...base, 'triggerEventIds']);
      payloadRefs(ctx, record.input, [...base, 'input']);
      payloadRefs(ctx, record.output, [...base, 'output']);
      break;
    case 'acceptanceCriteria':
      recordById(ctx, record.featureId, 'features', [...base, 'featureId']);
      break;
    case 'actions':
      validateActionReferences(ctx, record, base);
      break;
    case 'useCases':
      validateUseCaseReferences(ctx, record, base);
      break;
  }
}

function payloadRefs(ctx, payload, base) {
  if (!payload || !Array.isArray(payload.fieldIds)) return;
  if (payload.entityId !== null) recordById(ctx, payload.entityId, 'entities', [...base, 'entityId']);
  refs(ctx, payload.fieldIds, 'fields', [...base, 'fieldIds']);
  for (const [index, fieldId] of payload.fieldIds.entries()) {
    const field = ctx.records.get(fieldId);
    if (field && payload.entityId !== null && field.record.entityId !== payload.entityId) {
      ctx.add(
        'FIELD_ENTITY_MISMATCH',
        [...base, 'fieldIds', index],
        `${fieldId} does not belong to ${payload.entityId}`
      );
    }
  }
}

function validateEndpointReferences(ctx, record, base) {
  recordById(ctx, record.integrationId, 'integrations', [...base, 'integrationId']);
  refs(ctx, record.auth && record.auth.roleIds, 'roles', [...base, 'auth', 'roleIds']);
  payloadRefs(ctx, record.request, [...base, 'request']);
  payloadRefs(ctx, record.response, [...base, 'response']);
  refs(ctx, record.pagination && record.pagination.requestFieldIds, 'fields', [
    ...base,
    'pagination',
    'requestFieldIds',
  ]);
  refs(ctx, record.pagination && record.pagination.responseFieldIds, 'fields', [
    ...base,
    'pagination',
    'responseFieldIds',
  ]);
  if (record.idempotency && record.idempotency.keyFieldId)
    recordById(ctx, record.idempotency.keyFieldId, 'fields', [...base, 'idempotency', 'keyFieldId']);
  refs(ctx, record.eventIds, 'events', [...base, 'eventIds']);
  refs(ctx, record.jobIds, 'jobs', [...base, 'jobIds']);
}

function validateActionReferences(ctx, record, base) {
  recordById(ctx, record.featureId, 'features', [...base, 'featureId']);
  refs(ctx, record.screenIds, 'screens', [...base, 'screenIds']);
  refs(ctx, record.actorRoleIds, 'roles', [...base, 'actorRoleIds']);
  recordById(ctx, record.fromStateId, 'states', [...base, 'fromStateId']);
  recordById(ctx, record.toStateId, 'states', [...base, 'toStateId']);
  for (const [effectIndex, effect] of (record.dataEffects || []).entries()) {
    const effectPath = [...base, 'dataEffects', effectIndex];
    recordById(ctx, effect.entityId, 'entities', [...effectPath, 'entityId']);
    refs(ctx, effect.fieldIds, 'fields', [...effectPath, 'fieldIds']);
    for (const [fieldIndex, fieldId] of (effect.fieldIds || []).entries()) {
      const field = ctx.records.get(fieldId);
      if (field && field.record.entityId !== effect.entityId)
        ctx.add(
          'FIELD_ENTITY_MISMATCH',
          [...effectPath, 'fieldIds', fieldIndex],
          `${fieldId} does not belong to ${effect.entityId}`
        );
    }
  }
  const integration = recordById(ctx, record.transport && record.transport.integrationId, 'integrations', [
    ...base,
    'transport',
    'integrationId',
  ]);
  if (record.transport && record.transport.endpointId) {
    const endpoint = recordById(ctx, record.transport.endpointId, 'endpoints', [...base, 'transport', 'endpointId']);
    if (endpoint && integration && endpoint.integrationId !== integration.id)
      ctx.add('TRANSPORT_INTEGRATION', [...base, 'transport'], 'endpoint and action name different integrations');
  }
  refs(ctx, record.acceptanceIds, 'acceptanceCriteria', [...base, 'acceptanceIds']);
  refs(ctx, record.businessRuleIds, 'businessRules', [...base, 'businessRuleIds']);
  refs(ctx, record.implementationTargetIds, 'implementationTargets', [...base, 'implementationTargetIds']);
  for (const [index, ref] of (record.useCaseStepRefs || []).entries()) {
    const useCase = recordById(ctx, ref.useCaseId, 'useCases', [...base, 'useCaseStepRefs', index, 'useCaseId']);
    const step = recordById(ctx, ref.stepId, 'useCaseSteps', [...base, 'useCaseStepRefs', index, 'stepId']);
    if (step && step.actionId !== record.id)
      ctx.add(
        'TRACE_MISMATCH',
        [...base, 'useCaseStepRefs', index],
        `${ref.stepId} points to ${step.actionId}, not ${record.id}`
      );
    if (step && useCase && ctx.records.get(ref.stepId).parent !== useCase.id)
      ctx.add('TRACE_MISMATCH', [...base, 'useCaseStepRefs', index], `${ref.stepId} is not a step of ${useCase.id}`);
    if (step && (step.fromStateId !== record.fromStateId || step.toStateId !== record.toStateId))
      ctx.add('TRACE_MISMATCH', [...base, 'useCaseStepRefs', index], 'step and action state transitions differ');
  }
}

function validateUseCaseReferences(ctx, record, base) {
  recordById(ctx, record.featureId, 'features', [...base, 'featureId']);
  recordById(ctx, record.actorRoleId, 'roles', [...base, 'actorRoleId']);
  refs(ctx, record.stateIds, 'states', [...base, 'stateIds']);
  refs(ctx, record.screenIds, 'screens', [...base, 'screenIds']);
  refs(ctx, record.businessRuleIds, 'businessRules', [...base, 'businessRuleIds']);
  for (const [index, step] of (record.steps || []).entries()) {
    const stepPath = [...base, 'steps', index];
    for (const [evidenceIndex, evidence] of (step.evidence || []).entries())
      recordById(ctx, evidence.sourceId, 'sources', [...stepPath, 'evidence', evidenceIndex, 'sourceId'], {
        active: false,
      });
    if (step.decision)
      recordById(ctx, step.decision.sourceId, 'sources', [...stepPath, 'decision', 'sourceId'], { active: false });
    if (step.lifecycle !== 'active') continue;
    const action = recordById(ctx, step.actionId, 'actions', [...stepPath, 'actionId']);
    recordById(ctx, step.fromStateId, 'states', [...stepPath, 'fromStateId']);
    recordById(ctx, step.toStateId, 'states', [...stepPath, 'toStateId']);
    refs(ctx, step.acceptanceIds, 'acceptanceCriteria', [...stepPath, 'acceptanceIds']);
    if (action) {
      const backReference = (action.useCaseStepRefs || []).some(
        ref => ref.useCaseId === record.id && ref.stepId === step.id
      );
      if (!backReference)
        ctx.add('TRACE_MISMATCH', stepPath, `${action.id} does not point back to ${record.id}/${step.id}`);
      if (action.featureId !== record.featureId)
        ctx.add('TRACE_MISMATCH', stepPath, 'action and use case belong to different features');
    }
  }
}

function visibleActionInventory(contract) {
  const visible = new Set();
  for (const screen of contract.screens || []) {
    if (screen.lifecycle !== 'active') continue;
    for (const id of screen.visibleActionIds || []) visible.add(id);
  }
  return [...visible].sort();
}

function assertVisibleActionEquality(contract, observedActionIds) {
  if (!Array.isArray(observedActionIds) || observedActionIds.some(id => typeof id !== 'string')) {
    throw new ProductContractError(
      'VISIBLE_ACTION_INVENTORY_INVALID',
      'observed action inventory must be an array of strings'
    );
  }
  const declared = visibleActionInventory(contract);
  const canonicalObserved = [...new Set(observedActionIds)].sort();
  if (canonicalObserved.length !== observedActionIds.length) {
    throw new ProductContractError(
      'VISIBLE_ACTION_INVENTORY_INVALID',
      'observed action inventory contains duplicate IDs'
    );
  }
  const missing = declared.filter(id => !canonicalObserved.includes(id));
  const extra = canonicalObserved.filter(id => !declared.includes(id));
  if (missing.length || extra.length) {
    throw new ProductContractError(
      'VISIBLE_ACTION_MISMATCH',
      `visible action sets differ; missing: ${missing.join(', ') || '(none)'}; extra: ${extra.join(', ') || '(none)'}`
    );
  }
  return declared;
}

function validateVisibleActions(ctx, contract, observedActionIds) {
  const screens = new Set(visibleActionInventory(contract));
  const actions = new Set(
    (contract.actions || [])
      .filter(record => record.lifecycle === 'active' && record.visibility === 'visible')
      .map(record => record.id)
  );
  for (const id of screens)
    if (!actions.has(id))
      ctx.add(
        'VISIBLE_ACTION_MISMATCH',
        ['screens'],
        `${id} is visible on a screen but not declared as a visible active action`
      );
  for (const id of actions)
    if (!screens.has(id))
      ctx.add('VISIBLE_ACTION_MISMATCH', ['actions'], `${id} is a visible active action absent from every screen`);
  if (observedActionIds !== undefined) {
    try {
      assertVisibleActionEquality(contract, observedActionIds);
    } catch (error) {
      ctx.add(error.code || 'VISIBLE_ACTION_MISMATCH', [], error.message);
    }
  }
}

function validateTopLevel(ctx, contract) {
  const keys = ['$schema', 'schemaVersion', 'contractId', 'revision', 'lineage', ...RECORD_COLLECTIONS];
  if (!expectObject(ctx, contract, [], keys)) return false;
  if (contract.$schema !== SCHEMA_ID) ctx.add('SCHEMA_ID', ['$schema'], `must equal ${SCHEMA_ID}`);
  if (contract.schemaVersion !== SCHEMA_VERSION)
    ctx.add(
      'SCHEMA_VERSION',
      ['schemaVersion'],
      `unsupported schema version ${JSON.stringify(contract.schemaVersion)}`
    );
  expectString(ctx, contract.contractId, ['contractId'], { pattern: ID_PATTERN });
  expectString(ctx, contract.revision, ['revision'], { pattern: SEMVER_PATTERN });
  if (
    expectObject(ctx, contract.lineage, ['lineage'], ['previousRevision', 'previousDigest', 'changeId', 'evidence'])
  ) {
    if (contract.lineage.previousRevision !== null)
      expectString(ctx, contract.lineage.previousRevision, ['lineage', 'previousRevision'], {
        pattern: SEMVER_PATTERN,
      });
    if (contract.lineage.previousDigest !== null)
      expectString(ctx, contract.lineage.previousDigest, ['lineage', 'previousDigest'], { pattern: DIGEST_PATTERN });
    expectString(ctx, contract.lineage.changeId, ['lineage', 'changeId'], { pattern: ID_PATTERN });
    expectArray(ctx, contract.lineage.evidence, ['lineage', 'evidence'], { nonEmpty: true, strings: true });
    if ((contract.lineage.previousRevision === null) !== (contract.lineage.previousDigest === null))
      ctx.add('STALE_LINEAGE', ['lineage'], 'previousRevision and previousDigest must both be null or both be set');
    if (contract.revision === '1.0.0' && contract.lineage.previousRevision !== null)
      ctx.add('STALE_LINEAGE', ['lineage'], 'initial revision must not claim a predecessor');
    if (contract.revision !== '1.0.0' && contract.lineage.previousRevision === null)
      ctx.add('STALE_LINEAGE', ['lineage'], 'non-initial revision must name its predecessor');
  }
  for (const collection of RECORD_COLLECTIONS) {
    if (!Array.isArray(contract[collection])) ctx.add('TYPE', [collection], 'must be an array');
  }
  return true;
}

function validateContract(contract, options = {}) {
  const ctx = new ValidationContext();
  checkSafeContent(ctx, contract);
  if (!validateTopLevel(ctx, contract)) ctx.finish();
  for (const collection of RECORD_COLLECTIONS) {
    for (const [index, record] of (Array.isArray(contract[collection]) ? contract[collection] : []).entries()) {
      if (validateRecordMetadata(ctx, record, collection, index)) validateRecordShape(ctx, collection, record, index);
    }
  }
  for (const collection of RECORD_COLLECTIONS) {
    for (const [index, record] of (Array.isArray(contract[collection]) ? contract[collection] : []).entries()) {
      if (isPlainObject(record)) validateRecordReferences(ctx, collection, record, index);
    }
  }
  refs(ctx, contract.lineage && contract.lineage.evidence, 'sources', ['lineage', 'evidence']);
  validateVisibleActions(ctx, contract, options.visibleActionIds);
  ctx.finish();
  if (options.previous) assertAdditiveEvolution(options.previous, contract);
  return normaliseContract(contract);
}

const SORTED_STRING_ARRAY_KEYS = new Set([
  'acceptanceIds',
  'appliesToIds',
  'behaviorTestRefs',
  'businessRuleIds',
  'concerns',
  'consumerJobIds',
  'eventIds',
  'featureIds',
  'fieldIds',
  'implementationTargetIds',
  'jobIds',
  'operationIds',
  'permissionIds',
  'requestFieldIds',
  'responseFieldIds',
  'roleIds',
  'screenIds',
  'stateIds',
  'triggerEventIds',
  'visibleActionIds',
]);

function normaliseValue(value, key = '') {
  if (Array.isArray(value)) {
    const entries = value.map(entry => normaliseValue(entry));
    if (SORTED_STRING_ARRAY_KEYS.has(key) && entries.every(entry => typeof entry === 'string')) entries.sort();
    if (key === 'evidence')
      entries.sort((left, right) =>
        `${left.sourceId}\0${left.locator}`.localeCompare(`${right.sourceId}\0${right.locator}`)
      );
    return entries;
  }
  if (!isPlainObject(value)) return value;
  return Object.fromEntries(
    Object.keys(value)
      .sort()
      .map(child => [child, normaliseValue(value[child], child)])
  );
}

function normaliseContract(contract) {
  const clone = normaliseValue(contract);
  for (const collection of RECORD_COLLECTIONS) clone[collection].sort((left, right) => left.id.localeCompare(right.id));
  return clone;
}

function canonicalStringify(contract) {
  return JSON.stringify(normaliseContract(contract), null, 2) + '\n';
}

function canonicalValueStringify(value) {
  return JSON.stringify(normaliseValue(value));
}

function digestContract(contract) {
  return `sha256:${crypto.createHash('sha256').update(canonicalStringify(contract)).digest('hex')}`;
}

function parseSemver(value) {
  const match = SEMVER_PATTERN.exec(value);
  return match ? match.slice(1).map(Number) : null;
}

function compareSemver(left, right) {
  for (let index = 0; index < 3; index += 1) {
    if (left[index] !== right[index]) return left[index] - right[index];
  }
  return 0;
}

function withoutEvolutionMetadata(record) {
  const clone = normaliseValue(record);
  for (const key of ['epistemicStatus', 'lifecycle', 'evidence', 'decision', 'retirement']) delete clone[key];
  return clone;
}

function evidenceKeys(record) {
  return new Set((record.evidence || []).map(item => `${item.sourceId}\0${item.locator}`));
}

function assertAdditiveEvolution(previous, next) {
  validateContract(previous);
  validateContract(next);
  const errors = [];
  if (previous.contractId !== next.contractId) errors.push('contractId changed');
  if (previous.schemaVersion !== next.schemaVersion) errors.push('schemaVersion changed');
  const oldVersion = parseSemver(previous.revision);
  const newVersion = parseSemver(next.revision);
  if (!oldVersion || !newVersion || compareSemver(newVersion, oldVersion) <= 0)
    errors.push('revision did not increase');
  if (next.lineage.previousRevision !== previous.revision) errors.push('lineage.previousRevision is stale');
  if (next.lineage.previousDigest !== digestContract(previous)) errors.push('lineage.previousDigest is stale');
  for (const collection of RECORD_COLLECTIONS) {
    const incoming = new Map(next[collection].map(record => [record.id, record]));
    for (const oldRecord of previous[collection]) {
      const newRecord = incoming.get(oldRecord.id);
      if (!newRecord) {
        errors.push(`${collection}/${oldRecord.id} was silently dropped`);
        continue;
      }
      const oldBody = canonicalValueStringify(withoutEvolutionMetadata(oldRecord));
      const newBody = canonicalValueStringify(withoutEvolutionMetadata(newRecord));
      if (oldBody !== newBody) errors.push(`${collection}/${oldRecord.id} has a conflicting same-ID edit`);
      const newEvidence = evidenceKeys(newRecord);
      for (const evidence of evidenceKeys(oldRecord))
        if (!newEvidence.has(evidence))
          errors.push(`${collection}/${oldRecord.id} dropped evidence ${evidence.replace('\0', ' @ ')}`);
      if (oldRecord.lifecycle !== 'active' && canonicalValueStringify(oldRecord) !== canonicalValueStringify(newRecord))
        errors.push(`${collection}/${oldRecord.id} changed after retirement`);
      if (
        oldRecord.lifecycle === 'active' &&
        newRecord.lifecycle === 'active' &&
        canonicalValueStringify(oldRecord) !== canonicalValueStringify(newRecord)
      )
        errors.push(`${collection}/${oldRecord.id} has a conflicting same-ID edit`);
      if (oldRecord.lifecycle === 'active' && !['active', 'retired', 'superseded'].includes(newRecord.lifecycle))
        errors.push(`${collection}/${oldRecord.id} has an invalid lifecycle transition`);
    }
  }
  if (errors.length)
    throw new ProductContractError(
      'NON_ADDITIVE_EVOLUTION',
      `${errors.length} evolution violation${errors.length === 1 ? '' : 's'}`,
      errors
    );
  return normaliseContract(next);
}

function loadContract(file) {
  const resolved = path.resolve(file);
  let raw;
  try {
    raw = fs.readFileSync(resolved, 'utf8');
  } catch (error) {
    throw new ProductContractError('CONTRACT_UNREADABLE', `${resolved}: ${error.message}`);
  }
  try {
    return JSON.parse(raw);
  } catch (error) {
    throw new ProductContractError('CONTRACT_JSON_INVALID', `${resolved}: ${error.message}`);
  }
}

function parseArgs(argv) {
  const [command, ...rest] = argv;
  if (command === '--help' || command === '-h') return { help: true };
  if (!['validate', 'normalise', 'normalize', 'digest'].includes(command))
    throw new ProductContractError('USAGE', HELP);
  const options = {
    command: command === 'normalize' ? 'normalise' : command,
    file: null,
    previous: null,
    visibleActions: null,
  };
  for (let index = 0; index < rest.length; index += 1) {
    const value = rest[index];
    if (value === '--previous' || value === '--visible-actions') {
      const target = rest[(index += 1)];
      if (!target) throw new ProductContractError('USAGE', `${value} requires a file path`);
      const key = value === '--previous' ? 'previous' : 'visibleActions';
      if (options[key]) throw new ProductContractError('USAGE', `${value} may be supplied only once`);
      options[key] = target;
    } else if (!options.file) options.file = value;
    else throw new ProductContractError('USAGE', `unexpected argument ${JSON.stringify(value)}`);
  }
  if (!options.file) throw new ProductContractError('USAGE', `${options.command} requires product-contract.json`);
  if (options.command !== 'validate' && (options.previous || options.visibleActions))
    throw new ProductContractError('USAGE', '--previous and --visible-actions are valid only with validate');
  return options;
}

const HELP = `Usage: node tools/product-contract.js <command> product-contract.json [options]

Commands:
  validate   Validate schema, evidence, references and complete action traces
  normalise  Write canonical JSON to stdout (alias: normalize)
  digest     Write the canonical sha256 digest to stdout

Validation options:
  --previous <file>         Enforce version lineage and additive stable-ID evolution
  --visible-actions <file>  Compare declared visible actions with a JSON string array
`;

function runCli(argv = process.argv.slice(2), streams = {}) {
  const stdout = streams.stdout || process.stdout;
  const options = parseArgs(argv);
  if (options.help) {
    stdout.write(HELP);
    return null;
  }
  const contract = loadContract(options.file);
  const previous = options.previous ? loadContract(options.previous) : undefined;
  let visibleActionIds;
  if (options.visibleActions) {
    const inventory = loadContract(options.visibleActions);
    if (!Array.isArray(inventory))
      throw new ProductContractError(
        'VISIBLE_ACTION_INVENTORY_INVALID',
        'visible action file must contain a JSON string array'
      );
    visibleActionIds = inventory;
  }
  const normalised = validateContract(contract, { previous, visibleActionIds });
  if (options.command === 'normalise') stdout.write(canonicalStringify(normalised));
  else if (options.command === 'digest') stdout.write(`${digestContract(normalised)}\n`);
  else
    stdout.write(`${options.file}: valid ${contract.contractId}@${contract.revision} ${digestContract(normalised)}\n`);
  return normalised;
}

if (require.main === module) {
  try {
    runCli();
  } catch (error) {
    console.error(error && error.message ? error.message : String(error));
    process.exitCode = 1;
  }
}

module.exports = {
  ProductContractError,
  RECORD_COLLECTIONS,
  SCHEMA_ID,
  SCHEMA_VERSION,
  assertAdditiveEvolution,
  assertVisibleActionEquality,
  canonicalStringify,
  digestContract,
  loadContract,
  normaliseContract,
  parseArgs,
  runCli,
  validateContract,
  visibleActionInventory,
};
