#!/usr/bin/env node
'use strict';

// Generate developer-facing use-case documentation and the compact reviewer
// payload. A configured product-contract.json is canonical; usecases.json then
// becomes a generated compatibility view, never another editable source.
// Prototypes without a product contract keep the legacy opt-in matrix route.
//
// Usage: node tools/build-usecases.js [--out docs/usecases.md]
//                                      [--json usecases.built.json]
//                                      [--no-capture] [--only UC-01]

const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { ConverterPolicyError, describeUntrustedValue, resolveContainedPath } = require('./converter-policy.js');
const {
  GENERATED_SCHEMA,
  ImplementationSpecError,
  assertGeneratedJsonFresh,
  contractMetadata,
  contractPath,
  fileDigest,
  loadCanonicalContract,
  sealGeneratedPayload,
  stableIds,
  writeAtomic,
} = require('./build-implementation-spec.js');

class ToolError extends Error {}

const HELP = `Usage: node tools/build-usecases.js [options]

Reads product-contract.json from the prototype root and writes developer
documentation plus the usecases.built.json reviewer payload. With no canonical
contract, a legacy usecases.json remains supported.

Options:
  --out <path>   Markdown output (default: docs/usecases.md)
  --json <path>  Panel JSON output (default: usecases.built.json)
  --no-capture   Do not open Chrome or create screenshots
  --only <id>    Generate/capture one declared use case after validating all states
  --help         Show this help
`;

function parseArgs(argv) {
  const options = { out: 'docs/usecases.md', json: 'usecases.built.json', capture: true, only: null };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--help' || arg === '-h') return { help: true };
    if (arg === '--no-capture') {
      options.capture = false;
      continue;
    }
    if (arg === '--out' || arg === '--json' || arg === '--only') {
      const value = argv[++i];
      if (!value) throw new ToolError(arg + ' requires a value');
      options[arg.slice(2)] = value;
      continue;
    }
    throw new ToolError('unknown option: ' + arg + ' (use --help)');
  }
  return options;
}

function isNonEmptyString(value) {
  return typeof value === 'string' && value.trim().length > 0;
}

function assertObject(value, label, errors) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    errors.push(label + ' must be an object');
    return false;
  }
  return true;
}

function validateMatrix(matrix, root) {
  const errors = [];
  const covered = new Set();
  if (!assertObject(matrix, 'usecases.json', errors)) throw new ToolError(errors.join('; '));
  const states = matrix.states;
  if (!assertObject(states, 'states', errors) || Object.keys(states).length === 0) {
    if (Object.keys(states || {}).length === 0) errors.push('states must declare at least one axis');
  }

  for (const [axis, definition] of Object.entries(states || {})) {
    if (!assertObject(definition, 'state "' + axis + '"', errors)) continue;
    if (!isNonEmptyString(definition.doc)) errors.push('state "' + axis + '" is missing doc');
    if (
      !assertObject(definition.options, 'state "' + axis + '" options', errors) ||
      Object.keys(definition.options).length === 0
    ) {
      if (Object.keys(definition.options || {}).length === 0)
        errors.push('state "' + axis + '" must declare at least one option');
      continue;
    }
    for (const [option, optionDefinition] of Object.entries(definition.options)) {
      if (!assertObject(optionDefinition, 'state "' + axis + '" option "' + option + '"', errors)) continue;
      if (!isNonEmptyString(optionDefinition.doc))
        errors.push('state "' + axis + '" option "' + option + '" is missing doc');
    }
  }

  if (!Array.isArray(matrix.usecases) || matrix.usecases.length === 0) {
    errors.push('usecases must be a non-empty array');
  }
  const ids = new Set();
  for (const [index, usecase] of (matrix.usecases || []).entries()) {
    const label = 'use case #' + (index + 1);
    if (!assertObject(usecase, label, errors)) continue;
    if (!isNonEmptyString(usecase.id)) errors.push(label + ' is missing id');
    else if (ids.has(usecase.id)) errors.push('duplicate use case id "' + usecase.id + '"');
    else ids.add(usecase.id);
    if (!isNonEmptyString(usecase.name)) errors.push(label + ' is missing name');
    if (!isNonEmptyString(usecase.story)) errors.push(label + ' is missing story');
    if (!Array.isArray(usecase.rules)) errors.push(label + ' rules must be an array');
    if (!Array.isArray(usecase.screens) || usecase.screens.length === 0) {
      errors.push(label + ' must name at least one screen');
    } else {
      for (const screen of usecase.screens) {
        if (!isNonEmptyString(screen)) {
          errors.push(label + ' has an invalid screen');
          continue;
        }
        const screenPath = safeScreenPath(root, screen, label, errors);
        if (screenPath && !fs.existsSync(screenPath)) errors.push(label + ' names a missing screen "' + screen + '"');
      }
    }
    if (!assertObject(usecase.state, label + ' state', errors)) continue;
    for (const stateId of Array.isArray(usecase.stateIds) ? usecase.stateIds : []) {
      for (const [axis, definition] of Object.entries(states || {})) {
        for (const [option, detail] of Object.entries((definition && definition.options) || {})) {
          if (detail && detail.id === stateId) covered.add(axis + '\0' + option);
        }
      }
    }
    for (const [axis, option] of Object.entries(usecase.state || {})) {
      if (!Object.prototype.hasOwnProperty.call(states || {}, axis)) {
        errors.push(label + ' names unknown state axis "' + axis + '"');
        continue;
      }
      if (!Object.prototype.hasOwnProperty.call(states[axis].options || {}, option)) {
        errors.push(label + ' names unknown option "' + axis + '.' + option + '"');
        continue;
      }
      covered.add(axis + '\0' + option);
    }
  }
  for (const [axis, definition] of Object.entries(states || {})) {
    for (const option of Object.keys((definition && definition.options) || {})) {
      if (!covered.has(axis + '\0' + option))
        errors.push('state "' + axis + '" option "' + option + '" is not covered by any use case');
    }
  }
  if (errors.length) throw new ToolError(errors.join('; '));
  return matrix;
}

// Containment is converter-policy.js's decision, not this tool's. The prefix
// comparison that used to live here was the less strict variant that module's
// docstring says a converter must not invent: no realpath, so a symlink inside the
// prototype root that pointed outside it was accepted, and the accepted path then
// reached page.goto() and page.screenshot() in captureEntries.
//
// Only the error contract stays local, because it is a caller contract rather than a
// policy: validateMatrix accumulates one message per screen and reports them all, so
// the boundary's throw is translated back into a push, never allowed to abort the
// first time a matrix names a bad screen. The refused value is echoed through the
// boundary's own untrusted-value formatter, since it reaches a terminal.
function safeScreenPath(root, screen, label, errors) {
  try {
    return resolveContainedPath(root, screen, label + ' screen', { fs, path });
  } catch (error) {
    if (!(error instanceof ConverterPolicyError)) throw error;
    errors.push(error.message + ': ' + describeUntrustedValue(screen));
    return null;
  }
}

function queryForState(state, extra) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(state || {})) query.set(key, String(value));
  for (const [key, value] of Object.entries(extra || {})) query.set(key, String(value));
  const text = query.toString();
  return text ? '?' + text : '';
}

function deepLink(screen, state) {
  return screen + queryForState(state);
}

function viewportFor(screen, usecase) {
  if (usecase.viewport && typeof usecase.viewport === 'object' && !Array.isArray(usecase.viewport)) {
    const width = Number(usecase.viewport.width);
    if (Number.isFinite(width) && width > 0)
      return { name: usecase.viewport.name || (width < 700 ? 'mobile' : 'desktop'), width };
  }
  if (typeof usecase.viewport === 'string')
    return { name: usecase.viewport, width: usecase.viewport === 'mobile' ? 430 : 1440 };
  return /^m-/.test(path.basename(screen)) ? { name: 'mobile', width: 430 } : { name: 'desktop', width: 1440 };
}

function relativeScreenLink(outFile, root, screen, state) {
  const screenPath = path.resolve(root, screen);
  const relative = path.relative(path.dirname(outFile), screenPath).split(path.sep).join('/');
  return relative + queryForState(state);
}

function normaliseUsecase(usecase, root) {
  const screens = usecase.screens.map(screen => {
    const viewport = viewportFor(screen, usecase);
    return { screen, viewport: viewport.name, deepLink: deepLink(screen, usecase.state), width: viewport.width };
  });
  return {
    id: usecase.id,
    name: usecase.name,
    story: usecase.story,
    rules: usecase.rules,
    state: usecase.state,
    stateIds: usecase.stateIds || [],
    stableIds: usecase.stableIds || [usecase.id],
    steps: usecase.steps || [],
    deepLink: screens[0].deepLink,
    screens,
  };
}

function escapeMarkdown(value) {
  return String(value).replace(/\|/g, '\\|').replace(/\r?\n/g, ' ');
}

function markdown(matrix, entries, outFile, root, captures, captureEnabled, metadata = null, view = null) {
  const lines = [
    ...(metadata ? ['<!-- product-contract-meta ' + JSON.stringify(metadata) + ' -->'] : []),
    ...(view ? ['<!-- product-contract-view ' + JSON.stringify(view) + ' -->'] : []),
    '# Product use cases',
    '',
    metadata
      ? view && view.scope === 'scoped'
        ? 'Generated as an explicitly scoped product-contract projection. It is not the complete product use-case view and is not publish-ready.'
        : 'Generated as the complete product-contract projection. Do not edit this view or its `usecases.json` compatibility output.'
      : 'Generated from legacy `usecases.json`. The matrix is declared rather than a full cross-product: every switch option is documented and appears in at least one product use case.',
    '',
    ...(metadata
      ? ['Contract: `' + metadata.contractId + '@' + metadata.revision + '`  ', 'Digest: `' + metadata.digest + '`', '']
      : []),
    '## State reference',
    '',
  ];
  for (const [axis, definition] of Object.entries(matrix.states)) {
    lines.push('### ' + (definition.label || axis) + ' (`' + axis + '`)');
    lines.push('');
    lines.push(definition.doc);
    lines.push('');
    lines.push('| Option | Meaning |');
    lines.push('| --- | --- |');
    for (const [option, detail] of Object.entries(definition.options)) {
      lines.push(
        '| `' +
          option +
          '`' +
          (detail.label ? ' — ' + escapeMarkdown(detail.label) : '') +
          ' | ' +
          escapeMarkdown(detail.doc) +
          ' |'
      );
    }
    lines.push('');
  }
  for (const entry of entries) {
    lines.push('## ' + entry.id + ' — ' + entry.name);
    lines.push('');
    lines.push(entry.story);
    lines.push('');
    lines.push('### State');
    lines.push('');
    lines.push('| Axis | Selected option | Meaning |');
    lines.push('| --- | --- | --- |');
    for (const [axis, option] of Object.entries(entry.state)) {
      const axisDef = matrix.states[axis];
      const optionDef = axisDef.options[option];
      lines.push(
        '| ' +
          escapeMarkdown(axisDef.label || axis) +
          ' (`' +
          axis +
          '`) | `' +
          option +
          '`' +
          (optionDef.label ? ' — ' + escapeMarkdown(optionDef.label) : '') +
          ' | ' +
          escapeMarkdown(optionDef.doc) +
          ' |'
      );
    }
    lines.push('');
    lines.push('### Screens and deep links');
    lines.push('');
    for (const screen of entry.screens) {
      const docLink = relativeScreenLink(outFile, root, screen.screen, entry.state);
      const capture = captures.get(entry.id + '\0' + screen.screen);
      let line = '- **' + screen.viewport + '** — [' + screen.screen + '](' + docLink + ')';
      if (captureEnabled && capture) {
        const imageLink = path.relative(path.dirname(outFile), capture).split(path.sep).join('/');
        line += ' · [capture](' + imageLink + ')';
      }
      lines.push(line);
    }
    lines.push('');
    lines.push('### Engineering rules');
    lines.push('');
    if (entry.rules.length) entry.rules.forEach(rule => lines.push('- ' + rule));
    else lines.push('- No additional rules declared.');
    lines.push('');
    if (entry.steps && entry.steps.length) {
      lines.push('### Action-to-effect steps');
      lines.push('');
      for (const step of entry.steps) {
        lines.push(
          '- `' +
            step.id +
            '` → action `' +
            step.actionId +
            '` → `' +
            step.fromStateId +
            '` → `' +
            step.toStateId +
            '` — ' +
            step.expectedEffect
        );
      }
      lines.push('');
    }
  }
  return lines.join('\n') + '\n';
}

function chromePath() {
  return process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
}

function timeout(promise, ms, description) {
  let timer;
  const expiry = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new ToolError(description + ' timed out after ' + ms + ' ms')), ms);
  });
  return Promise.race([promise, expiry]).finally(() => clearTimeout(timer));
}

async function captureEntries(entries, root, outFile, dependencies = {}) {
  const fileSystem = dependencies.fileSystem || fs;
  const loadPuppeteer = dependencies.loadPuppeteer || (() => require('puppeteer-core'));
  let puppeteer;
  try {
    puppeteer = loadPuppeteer();
  } catch (_) {
    throw new ToolError('capture requires puppeteer-core; run npm ci in tools/ or pass --no-capture');
  }
  const chrome = dependencies.chrome || chromePath();
  if (!fileSystem.existsSync(chrome))
    throw new ToolError('Chrome not found at ' + chrome + ' — set CHROME_PATH or pass --no-capture');
  const captureDir = path.join(path.dirname(outFile), 'usecases');
  const captureTimeout = dependencies.captureTimeoutMs ?? Number(process.env.USECASE_CAPTURE_TIMEOUT_MS || 90000);
  const captures = new Map();
  let browser;
  try {
    browser = await puppeteer.launch({
      executablePath: chrome,
      headless: 'new',
      args: ['--force-device-scale-factor=1', '--hide-scrollbars'],
    });
    for (const entry of entries) {
      for (const screen of entry.screens) {
        const source = path.resolve(root, screen.screen);
        const target = path.join(
          captureDir,
          entry.id + '-' + path.basename(screen.screen, path.extname(screen.screen)) + '.png'
        );
        const temporary = target + '.tmp-' + process.pid + '-' + Math.random().toString(36).slice(2, 8);
        const page = await browser.newPage();
        try {
          await page.setViewport({ width: screen.width, height: 1200 });
          const url = pathToFileURL(source);
          for (const [key, value] of new URLSearchParams(queryForState(entry.state, { nopanel: 1 })))
            url.searchParams.set(key, value);
          await timeout(
            page.goto(url.toString(), { waitUntil: 'networkidle0', timeout: 60000 }),
            captureTimeout,
            'capture ' + entry.id + ' ' + screen.screen
          );
          // Both evaluations run in the page the goto and screenshot around them
          // already bound. Unwrapped they fall back to puppeteer-core's default
          // protocolTimeout of 180 s — twice this tool's own per-capture budget — so a
          // page whose fonts never settle or whose layout never resolves hangs the
          // whole capture instead of failing it.
          await timeout(
            page.evaluate(() => document.fonts && document.fonts.ready),
            captureTimeout,
            'capture ' + entry.id + ' ' + screen.screen
          );
          const height = await timeout(
            page.evaluate(() => Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)),
            captureTimeout,
            'capture ' + entry.id + ' ' + screen.screen
          );
          // This is the Puppeteer equivalent of an explicit --window-size=<width>,<height>.
          await page.setViewport({ width: screen.width, height: Math.max(1, Math.ceil(height)) });
          fileSystem.mkdirSync(path.dirname(target), { recursive: true });
          await timeout(
            page.screenshot({ path: temporary, fullPage: false }),
            captureTimeout,
            'capture ' + entry.id + ' ' + screen.screen
          );
          fileSystem.renameSync(temporary, target);
          captures.set(entry.id + '\0' + screen.screen, target);
        } catch (error) {
          try {
            fileSystem.unlinkSync(temporary);
          } catch (_) {
            /* no partial capture remains */
          }
          throw error;
        } finally {
          await page.close();
        }
      }
    }
  } finally {
    if (browser) await browser.close();
  }
  return captures;
}

function readMatrix(root) {
  const file = path.join(root, 'usecases.json');
  if (!fs.existsSync(file)) throw new ToolError('usecases.json not found at ' + file);
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new ToolError('could not parse usecases.json: ' + error.message);
  }
}

function canonicalConfigured(root) {
  const manifestFile = path.join(root, 'prototype.json');
  if (fs.existsSync(manifestFile)) {
    let manifest;
    try {
      manifest = JSON.parse(fs.readFileSync(manifestFile, 'utf8'));
    } catch (error) {
      throw new ToolError('could not parse prototype.json: ' + error.message);
    }
    if (
      manifest &&
      typeof manifest === 'object' &&
      !Array.isArray(manifest) &&
      Object.prototype.hasOwnProperty.call(manifest, 'productContract')
    ) {
      // contractPath performs the containment check even when the file is missing.
      return { configured: true, file: contractPath(root) };
    }
  }
  const file = path.join(root, 'product-contract.json');
  return { configured: fs.existsSync(file), file };
}

function active(records) {
  return records.filter(record => record.lifecycle === 'active');
}

function projectContractMatrix(contract) {
  const states = {};
  for (const state of active(contract.states)) {
    if (!states[state.axis]) {
      states[state.axis] = {
        id: 'AXIS-' + state.axis.toUpperCase().replace(/[^A-Z0-9]+/g, '-'),
        label: state.axis,
        doc: `Contract states for ${state.axis}; each option keeps its stable state ID and evidence status.`,
        options: {},
      };
    }
    if (states[state.axis].options[state.value]) {
      throw new ToolError(`product contract declares duplicate state value "${state.axis}.${state.value}"`);
    }
    states[state.axis].options[state.value] = {
      id: state.id,
      label: state.name,
      doc: `${state.name} (${state.epistemicStatus}; ${state.lifecycle}).`,
      epistemicStatus: state.epistemicStatus,
      lifecycle: state.lifecycle,
    };
  }

  const byId = collection => new Map(contract[collection].map(record => [record.id, record]));
  const screens = byId('screens');
  const rules = byId('businessRules');
  const stateRecords = byId('states');
  const usecases = active(contract.useCases).map(usecase => {
    const resolved = {};
    for (const stateId of usecase.stateIds) {
      const state = stateRecords.get(stateId);
      if (state && state.lifecycle === 'active') resolved[state.axis] = state.value;
    }
    for (const step of usecase.steps.filter(item => item.lifecycle === 'active')) {
      const state = stateRecords.get(step.toStateId);
      if (state && state.lifecycle === 'active') resolved[state.axis] = state.value;
    }
    const screenPaths = usecase.screenIds
      .map(id => screens.get(id))
      .filter(Boolean)
      .map(screen => screen.path);
    const ruleText = usecase.businessRuleIds
      .map(id => rules.get(id))
      .filter(Boolean)
      .map(rule => rule.statement);
    const stepIds = usecase.steps.flatMap(step => [
      step.id,
      step.actionId,
      step.fromStateId,
      step.toStateId,
      ...step.acceptanceIds,
    ]);
    return {
      id: usecase.id,
      name: usecase.name,
      screens: screenPaths,
      state: resolved,
      stateIds: usecase.stateIds,
      story: usecase.goal,
      rules: ruleText,
      steps: usecase.steps,
      stableIds: [
        usecase.id,
        usecase.featureId,
        usecase.actorRoleId,
        ...usecase.stateIds,
        ...usecase.screenIds,
        ...usecase.businessRuleIds,
        ...stepIds,
      ].filter((value, index, values) => values.indexOf(value) === index),
    };
  });
  const declaredUsecaseIds = usecases.map(usecase => usecase.id);
  return sealGeneratedPayload({
    _generated: true,
    projectionType: 'usecases-compatibility',
    contract: contractMetadata(contract),
    stableIds: stableIds(contract),
    view: {
      scope: 'full',
      declaredUsecaseIds,
      selectedUsecaseIds: declaredUsecaseIds,
    },
    states,
    usecases,
  });
}

function comparableLegacy(matrix) {
  return JSON.stringify({ states: matrix.states, usecases: matrix.usecases });
}

function writeCompatibilityMatrix(root, matrix) {
  const file = path.join(root, 'usecases.json');
  if (fs.existsSync(file)) {
    let existing;
    try {
      existing = JSON.parse(fs.readFileSync(file, 'utf8'));
    } catch (error) {
      throw new ToolError('could not parse usecases.json before canonical migration: ' + error.message);
    }
    if (existing._generated !== true && comparableLegacy(existing) !== comparableLegacy(matrix)) {
      throw new ToolError(
        'usecases.json is an editable legacy source that diverges from product-contract.json; migrate its stable IDs and prose into the canonical contract before regeneration'
      );
    }
  }
  writeAtomic(file, JSON.stringify(matrix, null, 2) + '\n');
  return file;
}

function sourceMatrix(root) {
  const configured = canonicalConfigured(root);
  if (!configured.configured) return { matrix: validateMatrix(readMatrix(root), root), contract: null };
  let loaded;
  try {
    loaded = loadCanonicalContract(root);
  } catch (error) {
    if (error instanceof ImplementationSpecError) throw new ToolError(error.message);
    throw error;
  }
  const matrix = projectContractMatrix(loaded.contract);
  validateMatrix(matrix, root);
  writeCompatibilityMatrix(root, matrix);
  return { matrix, contract: loaded.contract };
}

function viewDescriptor(matrix, selectedUsecases, scoped) {
  return {
    scope: scoped ? 'scoped' : 'full',
    declaredUsecaseIds: matrix.usecases.map(usecase => usecase.id),
    selectedUsecaseIds: selectedUsecases.map(usecase => usecase.id),
  };
}

function comparable(value) {
  if (Array.isArray(value)) return value.map(comparable);
  if (!value || typeof value !== 'object') return value;
  return Object.fromEntries(
    Object.keys(value)
      .sort()
      .map(key => [key, comparable(value[key])])
  );
}

function sameProjection(left, right) {
  return JSON.stringify(comparable(left)) === JSON.stringify(comparable(right));
}

function panelEntries(usecases, root) {
  return usecases
    .map(usecase => normaliseUsecase(usecase, root))
    .map(({ screens, ...entry }) => ({
      ...entry,
      screens: screens.map(({ width, ...screen }) => screen),
    }));
}

function assertView(view, declaredUsecaseIds, actualUsecaseIds, label, requireFull) {
  if (!view || !['full', 'scoped'].includes(view.scope)) {
    throw new ToolError(`${label} has no explicit full/scoped view status`);
  }
  if (!sameProjection(view.declaredUsecaseIds, declaredUsecaseIds)) {
    throw new ToolError(`${label} does not declare the canonical active use-case set`);
  }
  if (!sameProjection(view.selectedUsecaseIds, actualUsecaseIds)) {
    throw new ToolError(`${label} selected IDs differ from its rendered use cases`);
  }
  if (new Set(actualUsecaseIds).size !== actualUsecaseIds.length) {
    throw new ToolError(`${label} renders a duplicate use-case ID`);
  }
  if (actualUsecaseIds.some(id => !declaredUsecaseIds.includes(id))) {
    throw new ToolError(`${label} renders an ID outside the canonical use-case set`);
  }
  if (view.scope === 'full' && !sameProjection(actualUsecaseIds, declaredUsecaseIds)) {
    throw new ToolError(`${label} claims a full view but omits or adds use cases`);
  }
  if (requireFull && view.scope !== 'full') {
    throw new ToolError(`${label} is scoped; complete refresh/package readiness requires a full projection`);
  }
}

function validateProductProjection(contract, payload, label, options = {}) {
  const matrix = projectContractMatrix(contract);
  const declared = matrix.usecases.map(usecase => usecase.id);
  if (payload.projectionType === 'usecases-compatibility') {
    const actualIds = (payload.usecases || []).map(usecase => usecase.id);
    assertView(payload.view, declared, actualIds, label, options.requireFull === true);
    if (!sameProjection(payload.states, matrix.states) || !sameProjection(payload.usecases, matrix.usecases)) {
      throw new ToolError(`${label} differs from the canonical use-case compatibility projection`);
    }
  } else if (payload.projectionType === 'usecases-review') {
    const actualIds = (payload.usecases || []).map(usecase => usecase.id);
    assertView(payload.view, declared, actualIds, label, options.requireFull === true);
    const selected = matrix.usecases.filter(usecase => actualIds.includes(usecase.id));
    if (
      !sameProjection(payload.states, matrix.states) ||
      !sameProjection(payload.usecases, panelEntries(selected, options.root))
    ) {
      throw new ToolError(`${label} differs from the canonical reviewer projection`);
    }
  } else if (payload.projectionType === 'usecase-captures') {
    const actualIds = payload.view && payload.view.selectedUsecaseIds;
    assertView(payload.view, declared, actualIds || [], label, options.requireFull === true);
    const selected = matrix.usecases.filter(usecase => actualIds.includes(usecase.id));
    const expectedKeys = selected.flatMap(usecase => usecase.screens.map(screen => usecase.id + '\0' + screen)).sort();
    const captures = Array.isArray(payload.captures) ? payload.captures : [];
    const actualKeys = captures.map(capture => capture.key).sort();
    if (payload.captureMode === 'complete' && !sameProjection(actualKeys, expectedKeys)) {
      throw new ToolError(`${label} does not contain one capture for every selected use-case screen`);
    }
    if (payload.captureMode === 'skipped' && captures.length !== 0) {
      throw new ToolError(`${label} claims captures were skipped but contains capture records`);
    }
    if (!['complete', 'skipped'].includes(payload.captureMode)) {
      throw new ToolError(`${label} has an invalid capture mode`);
    }
    for (const capture of captures) {
      const file = safeScreenPath(options.root, capture.path, label, []);
      if (!file || !fs.existsSync(file) || capture.digest !== fileDigest(file)) {
        throw new ToolError(`${label} has a missing or stale capture ${JSON.stringify(capture.path)}`);
      }
    }
  } else {
    throw new ToolError(`${label} has unknown projection type ${JSON.stringify(payload.projectionType)}`);
  }
  return payload;
}

function assertProductProjectionFresh(contract, file, label, options = {}) {
  return validateProductProjection(contract, assertGeneratedJsonFresh(contract, file, label), label, options);
}

function expectedProductMarkdown(contract, root, outFile, productPayload, capturesPayload) {
  validateProductProjection(contract, productPayload, 'usecases.built.json', { root, requireFull: true });
  validateProductProjection(contract, capturesPayload, 'captures.manifest.json', { root, requireFull: true });
  const matrix = projectContractMatrix(contract);
  const selectedIds = productPayload.view.selectedUsecaseIds;
  const entries = matrix.usecases
    .filter(usecase => selectedIds.includes(usecase.id))
    .map(usecase => normaliseUsecase(usecase, root));
  const captures = new Map(capturesPayload.captures.map(capture => [capture.key, path.resolve(root, capture.path)]));
  return markdown(
    matrix,
    entries,
    outFile,
    root,
    captures,
    capturesPayload.captureMode === 'complete',
    contractMetadata(contract),
    productPayload.view
  );
}

function captureManifest(contract, captures, root, captureEnabled, view) {
  return sealGeneratedPayload({
    _generated: true,
    projectionType: 'usecase-captures',
    contract: contractMetadata(contract),
    stableIds: stableIds(contract),
    view,
    captureMode: captureEnabled ? 'complete' : 'skipped',
    captures: [...captures.entries()]
      .map(([key, file]) => ({
        key,
        path: path.relative(root, file).split(path.sep).join('/'),
        digest: fileDigest(file),
      }))
      .sort((left, right) => left.key.localeCompare(right.key)),
  });
}

async function build(options, cwd = process.cwd()) {
  const root = path.resolve(cwd);
  const canonicalSource = sourceMatrix(root);
  const matrix = canonicalSource.matrix;
  let selectedUsecases = matrix.usecases;
  if (options.only) {
    selectedUsecases = selectedUsecases.filter(usecase => usecase.id === options.only);
    if (!selectedUsecases.length) throw new ToolError('no use case with id "' + options.only + '"');
  }
  const entries = selectedUsecases.map(usecase => normaliseUsecase(usecase, root));
  const view = viewDescriptor(matrix, selectedUsecases, Boolean(options.only));
  const markdownOutput = path.resolve(root, options.out);
  const jsonOutput = path.resolve(root, options.json);
  const captures = options.capture ? await captureEntries(entries, root, markdownOutput) : new Map();
  const panel = sealGeneratedPayload({
    _generated: true,
    projectionType: 'usecases-review',
    contract: canonicalSource.contract ? contractMetadata(canonicalSource.contract) : null,
    stableIds: canonicalSource.contract ? stableIds(canonicalSource.contract) : null,
    view: canonicalSource.contract ? view : null,
    generatedAt: new Date().toISOString(),
    states: matrix.states,
    usecases: panelEntries(selectedUsecases, root),
  });
  writeAtomic(
    markdownOutput,
    markdown(
      matrix,
      entries,
      markdownOutput,
      root,
      captures,
      options.capture,
      canonicalSource.contract ? contractMetadata(canonicalSource.contract) : null,
      canonicalSource.contract ? view : null
    )
  );
  writeAtomic(jsonOutput, JSON.stringify(panel, null, 2) + '\n');
  let capturesManifest = null;
  if (canonicalSource.contract) {
    capturesManifest = path.join(path.dirname(markdownOutput), 'usecases', 'captures.manifest.json');
    writeAtomic(
      capturesManifest,
      JSON.stringify(captureManifest(canonicalSource.contract, captures, root, options.capture, view), null, 2) + '\n'
    );
    assertProductProjectionFresh(canonicalSource.contract, jsonOutput, 'usecases.built.json', { root });
    assertProductProjectionFresh(canonicalSource.contract, capturesManifest, 'captures.manifest.json', { root });
  }
  return {
    markdownOutput,
    jsonOutput,
    capturesManifest,
    entries,
    captureCount: captures.size,
    contract: canonicalSource.contract,
  };
}

async function main() {
  try {
    const options = parseArgs(process.argv.slice(2));
    if (options.help) {
      process.stdout.write(HELP);
      return;
    }
    const result = await build(options);
    console.log(
      'wrote ' +
        result.entries.length +
        ' use cases (' +
        result.captureCount +
        ' captures) → ' +
        result.markdownOutput +
        ', ' +
        result.jsonOutput
    );
  } catch (error) {
    console.error('build-usecases: ' + (error && error.message ? error.message : String(error)));
    process.exitCode = 1;
  }
}

if (require.main === module) main();

module.exports = {
  ToolError,
  assertProductProjectionFresh,
  canonicalConfigured,
  captureManifest,
  parseArgs,
  projectContractMatrix,
  sourceMatrix,
  validateMatrix,
  writeCompatibilityMatrix,
  queryForState,
  deepLink,
  expectedProductMarkdown,
  normaliseUsecase,
  markdown,
  captureEntries,
  build,
};
