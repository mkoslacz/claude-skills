'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const contractApi = require('../../product-contract.js');
const projectionApi = require('../../build-implementation-spec.js');
const { assertVisibleActionEquality, validateContract, visibleActionInventory } = contractApi;

const TOOLS = path.resolve(__dirname, '..', '..');
const TEMPLATE = path.resolve(TOOLS, '..', 'templates', 'proto-tools.js');
const FIXTURE = path.join(TOOLS, 'test', 'product-contract', 'fixtures', 'api-backed-v1', 'product-contract.json');
const ACTION_ID = 'ACTION-BOOKING-SUBMIT';
const SCREEN_ID = 'SCREEN-CHECKOUT';
const DEFAULT_VARIANT = Object.freeze({
  lang: 'pl',
  viewport: 'desktop',
  auth: 'out',
  density: 'a',
  inventory: 'many',
  state: 'normal',
});
const VARIANT_KEYS = Object.freeze(['lang', 'viewport', 'auth', 'density', 'inventory', 'state']);

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

function contractWithEffect(kind) {
  const contract = clone(JSON.parse(fs.readFileSync(FIXTURE, 'utf8')));
  const action = contract.actions.find(record => record.id === ACTION_ID);
  action.observableEffect = {
    kind,
    targetRef: `booking.${kind}`,
    description: `The browser produces the ${kind} outcome.`,
  };
  return validateContract(contract);
}

function canonicalBinding(contract) {
  const canonical = validateContract(contract);
  return {
    contractApi,
    projectionApi,
    projection: projectionApi.generatedPayload(canonical),
  };
}

function searchForVariant(search, variant) {
  const params = new URLSearchParams(String(search || '').replace(/^\?/, ''));
  for (const key of VARIANT_KEYS) params.set(key, variant[key]);
  return `?${params.toString()}`;
}

function element(attributes = {}, text = '') {
  const values = new Map(Object.entries(attributes).map(([key, value]) => [key, String(value)]));
  const listeners = new Map();
  const node = {
    children: [],
    classList: {
      contains() {
        return false;
      },
      toggle() {},
    },
    className: '',
    dataset: {},
    disabled: false,
    hidden: false,
    innerHTML: '',
    style: {},
    textContent: text,
    appendChild(child) {
      node.children.push(child);
      return child;
    },
    addEventListener(name, listener) {
      listeners.set(name, listener);
    },
    async click() {
      const listener = listeners.get('click') || node.onclick;
      return listener && listener({ preventDefault() {} });
    },
    getAttribute(name) {
      return values.has(name) ? values.get(name) : null;
    },
    setAttribute(name, value) {
      values.set(name, String(value));
    },
    querySelector() {
      return null;
    },
    querySelectorAll() {
      return [];
    },
    remove() {},
  };
  return node;
}

function browserHarness({
  actionAttributes = {},
  actionText = 'Submit booking',
  browserOverrides = {},
  controls,
  createElement,
  resultText = '',
  search = '',
  store = {},
  storeWriteError = false,
  variant = DEFAULT_VARIANT,
  domVariant,
  urlVariant,
  seedDom = true,
  seedUrl = true,
} = {}) {
  const activeVariant = { ...DEFAULT_VARIANT, ...variant };
  const activeDomVariant = { ...DEFAULT_VARIANT, ...(domVariant || activeVariant) };
  const activeUrlVariant = { ...DEFAULT_VARIANT, ...(urlVariant || activeVariant) };
  const action = element({ 'data-action-id': ACTION_ID, ...actionAttributes }, actionText);
  const visibleControls = controls || [action];
  const actionControls = visibleControls.filter(node => node.getAttribute('data-action-id') !== null);
  const result = element({ id: 'result' }, resultText);
  const body = element();
  if (seedDom) {
    Object.assign(body.dataset, {
      viewport: activeDomVariant.viewport,
      auth: activeDomVariant.auth,
      density: activeDomVariant.density,
      inventory: activeDomVariant.inventory,
      state: activeDomVariant.state,
    });
  }
  const document = {
    body,
    documentElement: { lang: seedDom ? activeDomVariant.lang : '' },
    createElement: createElement || (() => element()),
    querySelector(selector) {
      if (selector === '#result') return result;
      if (selector === '[data-action-id]') return actionControls[0] || null;
      return null;
    },
    querySelectorAll(selector) {
      if (selector === '[data-action-id]') return actionControls;
      return selector.includes('[data-action-id]') ? visibleControls : [];
    },
  };
  const localStorage = {
    getItem: key => (Object.prototype.hasOwnProperty.call(store, key) ? store[key] : null),
    setItem: (key, value) => {
      if (storeWriteError) throw new Error('storage unavailable');
      store[key] = value;
    },
  };
  const variantSearch = seedUrl ? searchForVariant(search, activeUrlVariant) : String(search || '');
  const location = {
    href: `https://example.test/checkout.html${variantSearch}`,
    hash: '',
    pathname: '/checkout.html',
    protocol: 'https:',
    search: variantSearch,
  };
  const history = {
    replaceState(_state, _title, href) {
      const next = new URL(String(href), location.href);
      location.href = next.href;
      location.hash = next.hash;
      location.pathname = next.pathname;
      location.search = next.search;
    },
  };
  const browser = {
    document,
    getComputedStyle: node => node.style,
    history,
    location,
    ...browserOverrides,
  };
  const context = {
    URLSearchParams,
    console,
    document,
    history: browser.history,
    localStorage,
    location,
    window: browser,
  };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(TEMPLATE, 'utf8'), context, { filename: TEMPLATE });
  return {
    action,
    body,
    browser,
    protoTools: browser.protoTools,
    result,
    store,
    variant: activeVariant,
  };
}

function bind(harness, effect, execute, extra = {}) {
  const state = extra.state || {};
  const binding = canonicalBinding(extra.contract || contractWithEffect(effect));
  return harness.protoTools.bindActions({
    ...binding,
    screenId: SCREEN_ID,
    stateId: 'STATE-BOOKING-DRAFT',
    behaviors: {
      [ACTION_ID]: {
        execute,
        target: '#result',
      },
    },
    root: extra.root || harness.browser.document,
    state,
    variant: extra.variant || harness.variant,
    navigate: extra.navigate,
    download: extra.download,
    notify: extra.notify,
  });
}

function panelElement() {
  const panel = element();
  const collapse = element();
  panel.querySelector = selector => (selector === '.pt-min' ? collapse : null);
  return panel;
}

function switchPanel(definitions = actionSwitches()) {
  const panel = panelElement();
  const segments = definitions.map((definition, index) => {
    const segment = element();
    const buttons = definition.options.map(([value]) => {
      const button = element();
      button.dataset.v = String(value);
      return button;
    });
    segment.dataset.sw = String(index);
    segment.querySelectorAll = selector => (selector === '.pt-b' ? buttons : []);
    return { buttons, key: definition.key, segment };
  });
  panel.querySelectorAll = selector => (selector === '.pt-sw' ? segments.map(entry => entry.segment) : []);
  return {
    createElement: () => panel,
    select(key, value) {
      const segment = segments.find(entry => entry.key === key);
      const button = segment && segment.buttons.find(entry => entry.dataset.v === String(value));
      assert.ok(button, `panel has ${key}=${value}`);
      assert.equal(typeof button.onclick, 'function', `${key}=${value} is wired by the rendered panel`);
      button.onclick();
    },
  };
}

function actionSwitches() {
  return [
    {
      key: 'auth',
      label: 'Account',
      default: 'out',
      options: [
        ['out', 'Guest'],
        ['in', 'Member'],
      ],
    },
    {
      key: 'density',
      label: 'Density',
      default: 'a',
      options: [
        ['a', 'Detailed'],
        ['b', 'Compact'],
      ],
    },
    {
      key: 'inventory',
      label: 'Inventory',
      default: 'many',
      options: [
        ['many', 'Many'],
        ['some', 'Some'],
      ],
    },
    {
      key: 'state',
      label: 'State',
      default: 'normal',
      options: [
        ['normal', 'Normal'],
        ['empty', 'Empty'],
      ],
    },
  ];
}

function initActionConfig(variant = DEFAULT_VARIANT) {
  return {
    switches: actionSwitches(),
    actions: {
      ...canonicalBinding(contractWithEffect('rendered_result')),
      screenId: SCREEN_ID,
      stateId: 'STATE-BOOKING-DRAFT',
      variant,
      behaviors: {
        [ACTION_ID]: {
          target: '#result',
          execute: context => context.renderResult(`Initialized ${context.variant.lang}:${context.variant.auth}`),
        },
      },
    },
  };
}

test('canonical validator and browser inventory agree on the exact visible action set', () => {
  const contract = contractWithEffect('rendered_result');
  const harness = browserHarness();
  const observed = harness.browser.document
    .querySelectorAll('[data-action-id]')
    .map(node => node.getAttribute('data-action-id'));

  assert.deepEqual(visibleActionInventory(contract), [ACTION_ID]);
  assert.deepEqual(assertVisibleActionEquality(contract, observed), [ACTION_ID]);
  const audit = harness.protoTools.assertActionContract({
    ...canonicalBinding(contract),
    screenId: SCREEN_ID,
    stateId: 'STATE-BOOKING-DRAFT',
    behaviors: { [ACTION_ID]: { target: '#result', execute() {} } },
  });
  assert.deepEqual([...audit.actionIds], [ACTION_ID]);
  assert.equal(audit.plans.get(ACTION_ID).steps[0].step.id, 'STEP-BOOKING-SUBMIT');
});

test('rendered results execute through every relevant product and demo-state variant', async () => {
  const variants = [
    { lang: 'pl', viewport: 'desktop', auth: 'out', density: 'a', inventory: 'many', state: 'normal' },
    { lang: 'en', viewport: 'mobile', auth: 'in', density: 'b', inventory: 'some', state: 'empty' },
    { lang: 'pl', viewport: 'mobile', auth: 'out', density: 'c', inventory: 'few', state: 'loading' },
    { lang: 'en', viewport: 'desktop', auth: 'in', density: 'a', inventory: 'none', state: 'error' },
    { lang: 'en', viewport: 'mobile', auth: 'out', density: 'b', inventory: 'many', state: 'permission' },
  ];

  for (const variant of variants) {
    const harness = browserHarness({ variant });
    const binding = bind(harness, 'rendered_result', context => {
      assert.equal(context.action.id, ACTION_ID);
      assert.equal(context.useCaseSteps[0].useCase.id, 'USECASE-BOOKING-CREATE');
      context.renderResult(`${context.variant.lang}:${context.variant.viewport}:${context.variant.state}`);
    });
    const outcome = await binding.execute(ACTION_ID);
    assert.equal(outcome.effects[0].kind, 'rendered_result');
    assert.equal(harness.result.textContent, `${variant.lang}:${variant.viewport}:${variant.state}`);
    assert.equal(harness.action.dataset.actionStatus, 'completed');
    assert.deepEqual(JSON.parse(JSON.stringify(binding.actionIds)), [ACTION_ID]);
    assert.equal(harness.browser.document.documentElement.lang, variant.lang);
    for (const key of ['viewport', 'auth', 'density', 'inventory', 'state']) {
      assert.equal(harness.body.dataset[key], variant[key]);
    }
    const url = new URLSearchParams(harness.browser.location.search);
    for (const key of VARIANT_KEYS) assert.equal(url.get(key), variant[key]);
  }

  for (const axis of ['lang', 'viewport', 'auth', 'density', 'inventory', 'state']) {
    assert.ok(new Set(variants.map(variant => variant[axis])).size > 1, `${axis} has behavior coverage`);
  }
  assert.deepEqual(
    new Set(variants.map(variant => variant.state)),
    new Set(['normal', 'empty', 'loading', 'error', 'permission'])
  );
});

test('persistence, download and validation failures execute against real DOM and URL variants', async () => {
  const variants = [
    { lang: 'pl', viewport: 'desktop', auth: 'out', density: 'a', inventory: 'many', state: 'normal' },
    { lang: 'en', viewport: 'mobile', auth: 'in', density: 'b', inventory: 'some', state: 'empty' },
    { lang: 'pl', viewport: 'mobile', auth: 'out', density: 'c', inventory: 'few', state: 'loading' },
    { lang: 'en', viewport: 'desktop', auth: 'in', density: 'a', inventory: 'none', state: 'error' },
    { lang: 'en', viewport: 'mobile', auth: 'out', density: 'b', inventory: 'many', state: 'permission' },
  ];
  const assertLiveVariant = (context, harness) => {
    for (const key of VARIANT_KEYS) assert.equal(context.variant[key], harness.variant[key]);
    assert.equal(harness.browser.document.documentElement.lang, harness.variant.lang);
    const url = new URLSearchParams(harness.browser.location.search);
    for (const key of VARIANT_KEYS) assert.equal(url.get(key), harness.variant[key]);
  };

  for (const variant of variants) {
    const persisted = browserHarness({ variant });
    const persistedState = { selection: null };
    await bind(
      persisted,
      'state_mutation',
      context => {
        assertLiveVariant(context, persisted);
        context.mutateState({ selection: `room-${context.variant.inventory}` }, { persistKey: 'booking-state' });
      },
      { state: persistedState }
    ).execute(ACTION_ID);
    assert.equal(persistedState.selection, `room-${variant.inventory}`);
    assert.deepEqual(JSON.parse(persisted.store['booking-state']), persistedState);

    const artifacts = [];
    const downloaded = browserHarness({ variant });
    await bind(
      downloaded,
      'download',
      context => {
        assertLiveVariant(context, downloaded);
        context.download(`booking-${context.variant.state}.ics`, 'BEGIN:VCALENDAR', 'text/calendar');
      },
      { download: artifact => artifacts.push(artifact) }
    ).execute(ACTION_ID);
    assert.equal(artifacts[0].filename, `booking-${variant.state}.ics`);

    const validation = browserHarness({ variant });
    await bind(validation, 'validated_workflow', context => {
      assertLiveVariant(context, validation);
      context.validatedWorkflow({ valid: false, errors: [`${context.variant.state}: consent is required`] });
    }).execute(ACTION_ID);
    assert.equal(validation.result.textContent, `${variant.state}: consent is required`);
    assert.equal(validation.action.getAttribute('aria-invalid'), 'true');
  }
});

test('a state mutation changes the canonical state object and persists the result', async () => {
  const harness = browserHarness();
  const state = { selection: null };
  const binding = bind(
    harness,
    'state_mutation',
    context => context.mutateState({ selection: 'room-1' }, { persistKey: 'booking-state' }),
    { state }
  );

  const outcome = await harness.action.click();
  assert.equal(outcome.effects[0].kind, 'state_mutation');
  assert.equal(state.selection, 'room-1');
  assert.deepEqual(JSON.parse(harness.store['booking-state']), state);
});

test('navigation and generated downloads use real browser seams', async () => {
  const destinations = [];
  const navigation = browserHarness();
  await bind(navigation, 'navigation', context => context.navigate('confirmation.html?id=B-1'), {
    navigate: destination => destinations.push(destination),
  }).execute(ACTION_ID);
  assert.deepEqual(destinations, ['confirmation.html?id=B-1']);

  const artifacts = [];
  const download = browserHarness();
  await bind(download, 'download', context => context.download('booking.ics', 'BEGIN:VCALENDAR', 'text/calendar'), {
    download: artifact => artifacts.push(artifact),
  }).execute(ACTION_ID);
  assert.deepEqual(JSON.parse(JSON.stringify(artifacts)), [
    { filename: 'booking.ics', content: 'BEGIN:VCALENDAR', mimeType: 'text/calendar' },
  ]);
});

test('validated workflow renders a validation failure and keeps the control actionable', async () => {
  const harness = browserHarness();
  const binding = bind(harness, 'validated_workflow', context => {
    context.validatedWorkflow({ valid: false, errors: ['Consent is required'] });
  });

  const outcome = await binding.execute(ACTION_ID);
  assert.equal(outcome.effects[0].kind, 'validated_workflow');
  assert.equal(harness.result.textContent, 'Consent is required');
  assert.equal(harness.action.getAttribute('aria-invalid'), 'true');

  const success = browserHarness();
  await bind(success, 'validated_workflow', context => {
    context.validatedWorkflow({ valid: true, result: 'Validated and ready' });
  }).execute(ACTION_ID);
  assert.equal(success.result.textContent, 'Validated and ready');
  assert.equal(success.action.getAttribute('aria-invalid'), 'false');
});

test('a toast may confirm a real result but cannot be its sole outcome', async () => {
  const confirmations = [];
  const complete = browserHarness();
  const outcome = await bind(
    complete,
    'rendered_result',
    context => {
      context.renderResult('Booking B-1 confirmed');
      context.notify('Saved');
    },
    { notify: message => confirmations.push(message) }
  ).execute(ACTION_ID);
  assert.equal(outcome.confirmations, 1);
  assert.deepEqual(confirmations, ['Saved']);

  const toastOnly = browserHarness();
  await assert.rejects(
    bind(toastOnly, 'rendered_result', context => context.notify('In prototype')).execute(ACTION_ID),
    error => error.code === 'ACTION_TOAST_ONLY'
  );
  assert.equal(toastOnly.action.dataset.actionStatus, 'failed');
});

test('no-op, stale output, wrong effect and invalid helper inputs fail closed', async () => {
  const noop = browserHarness();
  await assert.rejects(
    bind(noop, 'rendered_result', () => {}).execute(ACTION_ID),
    error => error.code === 'ACTION_NO_OP'
  );

  const stale = browserHarness({ resultText: 'Already rendered' });
  await assert.rejects(
    bind(stale, 'rendered_result', context => context.renderResult('Already rendered')).execute(ACTION_ID),
    error => error.code === 'ACTION_STALE_OUTPUT'
  );

  const wrong = browserHarness();
  await assert.rejects(
    bind(wrong, 'rendered_result', context => context.mutateState({ x: 1 }, { persistKey: null })).execute(ACTION_ID),
    error => error.code === 'ACTION_EFFECT_MISMATCH'
  );

  const invalidNavigation = browserHarness();
  await assert.rejects(
    bind(invalidNavigation, 'navigation', context => context.navigate('#')).execute(ACTION_ID),
    error => error.code === 'ACTION_NAVIGATION_INVALID'
  );

  const invalidDownload = browserHarness();
  await assert.rejects(
    bind(invalidDownload, 'download', context => context.download('', '')).execute(ACTION_ID),
    error => error.code === 'ACTION_DOWNLOAD_INVALID'
  );
});

test('native navigation, download and non-string rendered output remain observable', async () => {
  const destinations = [];
  const navigation = browserHarness();
  navigation.browser.location.assign = destination => destinations.push(destination);
  await bind(navigation, 'navigation', context => context.navigate('confirmation.html')).execute(ACTION_ID);
  assert.deepEqual(destinations, ['confirmation.html']);

  const native = { clicked: 0, revoked: [], urls: [] };
  class FakeBlob {
    constructor(parts, options) {
      this.parts = parts;
      this.type = options.type;
    }
  }
  const download = browserHarness({
    browserOverrides: {
      Blob: FakeBlob,
      URL: {
        createObjectURL(blob) {
          native.urls.push(blob);
          return 'blob:booking';
        },
        revokeObjectURL(href) {
          native.revoked.push(href);
        },
      },
    },
    createElement() {
      const link = element();
      link.click = () => {
        native.clicked += 1;
      };
      return link;
    },
  });
  await bind(download, 'download', context => context.download('booking.json', '{"id":"B-1"}')).execute(ACTION_ID);
  assert.equal(native.clicked, 1);
  assert.equal(native.urls[0].type, 'application/octet-stream');
  assert.deepEqual(native.revoked, ['blob:booking']);

  const rendered = browserHarness();
  await bind(rendered, 'rendered_result', context => context.renderResult({ id: 'B-1' })).execute(ACTION_ID);
  assert.equal(rendered.result.textContent, '{"id":"B-1"}');
});

test('effect helpers reject unavailable navigation/download, invalid state and invalid validation outcomes', async () => {
  const unavailableNavigation = browserHarness();
  await assert.rejects(
    bind(unavailableNavigation, 'navigation', context => context.navigate('confirmation.html')).execute(ACTION_ID),
    error => error.code === 'ACTION_NAVIGATION_UNAVAILABLE'
  );

  const unavailableDownload = browserHarness();
  await assert.rejects(
    bind(unavailableDownload, 'download', context => context.download('booking.txt', 'B-1')).execute(ACTION_ID),
    error => error.code === 'ACTION_DOWNLOAD_UNAVAILABLE'
  );

  for (const [execute, code] of [
    [context => context.mutateState(null), 'ACTION_STATE_INVALID'],
    [context => context.mutateState({ unchanged: true }), 'ACTION_STALE_OUTPUT'],
    [context => context.validatedWorkflow({ valid: false, errors: [] }), 'ACTION_VALIDATION_EMPTY'],
    [context => context.validatedWorkflow({}), 'ACTION_VALIDATION_INVALID'],
  ]) {
    const effect = code.startsWith('ACTION_VALIDATION') ? 'validated_workflow' : 'state_mutation';
    const harness = browserHarness();
    await assert.rejects(
      bind(harness, effect, execute, { state: { unchanged: true } }).execute(ACTION_ID),
      error => error.code === code,
      code
    );
  }

  const persistence = browserHarness({ storeWriteError: true });
  await assert.rejects(
    bind(persistence, 'state_mutation', context => context.mutateState({ selection: 'room-1' })).execute(ACTION_ID),
    error => error.code === 'ACTION_PERSISTENCE_FAILED'
  );
});

test('static audit scans every visible interactive control and rejects dead or unbound candidates', () => {
  const contract = contractWithEffect('rendered_result');
  const behavior = { [ACTION_ID]: { target: '#result', execute() {} } };
  const actionConfig = () => ({
    ...canonicalBinding(contract),
    screenId: SCREEN_ID,
    stateId: 'STATE-BOOKING-DRAFT',
    behaviors: behavior,
  });
  const audit = options => {
    const harness = browserHarness(options);
    return () => harness.protoTools.assertActionContract(actionConfig());
  };

  for (const [options, code] of [
    [{ actionAttributes: { 'data-terminal': '' } }, 'ACTION_CONTROL_UNAVAILABLE'],
    [{ actionAttributes: { 'data-prototype-only': '' } }, 'ACTION_CONTROL_UNAVAILABLE'],
    [{ actionAttributes: { href: '#' } }, 'ACTION_CONTROL_UNAVAILABLE'],
    [{ actionAttributes: { href: ' javascript:void(0)' } }, 'ACTION_CONTROL_UNAVAILABLE'],
    [{ actionText: 'In prototype: submit' }, 'ACTION_CONTROL_UNAVAILABLE'],
    [{ controls: [element({ href: 'confirmation.html' }, 'Continue')] }, 'ACTION_ID_MISSING'],
    [{ controls: [element({ 'data-action-id': '' }, 'Continue')] }, 'ACTION_ID_MISSING'],
    [{ controls: [element({ 'data-action-id': '   ' }, 'Continue')] }, 'ACTION_ID_MISSING'],
    [{ controls: [] }, 'ACTION_INVENTORY_MISMATCH'],
    [{ controls: [element({ 'data-action-id': 'ACTION-EXTRA' })] }, 'ACTION_INVENTORY_MISMATCH'],
    [
      {
        controls: [element({ 'data-action-id': ACTION_ID }), element({ 'data-action-id': ACTION_ID })],
      },
      'ACTION_INVENTORY_DUPLICATE',
    ],
  ]) {
    assert.throws(audit(options), error => error.code === code, code);
  }

  const disabled = browserHarness();
  disabled.action.disabled = true;
  assert.throws(
    () => disabled.protoTools.assertActionContract(actionConfig()),
    error => error.code === 'ACTION_CONTROL_UNAVAILABLE'
  );

  const masked = browserHarness({
    controls: [element({ 'data-action-id': ACTION_ID }), element({ href: 'confirmation.html' }, 'Continue')],
  });
  const narrowedRoot = element();
  narrowedRoot.querySelectorAll = () => [masked.action];
  assert.throws(
    () => masked.protoTools.assertActionContract({ ...actionConfig(), root: narrowedRoot }),
    error => error.code === 'ACTION_ID_MISSING'
  );
});

test('canonical generated binding rejects raw, minimal and stale caller clones', async () => {
  const contract = contractWithEffect('rendered_result');
  const behavior = { [ACTION_ID]: { target: '#result', execute() {} } };
  const harness = browserHarness();
  assert.throws(
    () => harness.protoTools.assertActionContract({}),
    error => error.code === 'ACTION_CANONICAL_API_REQUIRED'
  );
  assert.throws(
    () =>
      harness.protoTools.assertActionContract({
        contract,
        screenId: SCREEN_ID,
        behaviors: behavior,
      }),
    error => error.code === 'ACTION_CANONICAL_API_REQUIRED'
  );
  assert.throws(
    () =>
      harness.protoTools.assertActionContract({
        contractApi,
        screenId: SCREEN_ID,
        behaviors: behavior,
      }),
    error => error.code === 'ACTION_PROJECTION_API_REQUIRED'
  );
  assert.throws(
    () =>
      harness.protoTools.assertActionContract({
        contractApi,
        projectionApi,
        projection: { _generated: true, projectionType: 'implementation-spec' },
        screenId: SCREEN_ID,
        behaviors: behavior,
      }),
    error => error.code === 'ACTION_CANONICAL_PROJECTION_REQUIRED'
  );

  const missingScreen = canonicalBinding(contract);
  assert.throws(
    () => harness.protoTools.assertActionContract({ ...missingScreen, behaviors: behavior }),
    error => error.code === 'ACTION_SCREEN_REQUIRED'
  );
  assert.throws(
    () =>
      harness.protoTools.assertActionContract({
        ...canonicalBinding(contract),
        screenId: 'SCREEN-MISSING',
        behaviors: behavior,
      }),
    error => error.code === 'ACTION_SCREEN_UNKNOWN'
  );
  assert.throws(
    () =>
      harness.protoTools.assertActionContract({
        ...canonicalBinding(contract),
        screenId: SCREEN_ID,
        behaviors: {},
      }),
    error => error.code === 'ACTION_BEHAVIOR_MISMATCH'
  );

  const staleMetadata = canonicalBinding(contract);
  staleMetadata.projection = clone(staleMetadata.projection);
  staleMetadata.projection.contract.digest = 'sha256:' + '0'.repeat(64);
  assert.throws(
    () => harness.protoTools.assertActionContract({ ...staleMetadata, screenId: SCREEN_ID, behaviors: behavior }),
    error => error.code === 'ACTION_CANONICAL_METADATA_STALE'
  );

  const staleProjection = canonicalBinding(contract);
  staleProjection.projection = clone(staleProjection.projection);
  staleProjection.projection.records.actions = [];
  staleProjection.projection.projectionDigest = projectionApi.projectionDigest(staleProjection.projection);
  assert.throws(
    () => harness.protoTools.assertActionContract({ ...staleProjection, screenId: SCREEN_ID, behaviors: behavior }),
    error => error.code === 'ACTION_CANONICAL_PROJECTION_STALE'
  );

  const invalidProjection = canonicalBinding(contract);
  invalidProjection.projection = clone(invalidProjection.projection);
  invalidProjection.projection.canonicalContract.actions[0].observableEffect.kind = 'toast';
  invalidProjection.projection.projectionDigest = projectionApi.projectionDigest(invalidProjection.projection);
  assert.throws(
    () => harness.protoTools.assertActionContract({ ...invalidProjection, screenId: SCREEN_ID, behaviors: behavior }),
    error => error.code === 'ACTION_CANONICAL_CONTRACT_INVALID'
  );

  assert.throws(
    () =>
      harness.protoTools.assertActionContract({
        ...canonicalBinding(contract),
        screenId: SCREEN_ID,
        behaviors: { [ACTION_ID]: { target: '#result' } },
      }),
    error => error.code === 'ACTION_BEHAVIOR_INVALID'
  );

  const missingTarget = browserHarness();
  await assert.rejects(
    missingTarget.protoTools
      .bindActions({
        ...canonicalBinding(contract),
        screenId: SCREEN_ID,
        variant: missingTarget.variant,
        behaviors: { [ACTION_ID]: { target: '#missing', execute: context => context.renderResult('Result') } },
      })
      .execute(ACTION_ID),
    error => error.code === 'ACTION_TARGET_MISSING'
  );

  const noId = browserHarness({ actionAttributes: { 'data-action-id': '' } });
  assert.throws(
    () =>
      noId.protoTools.assertActionContract({
        ...canonicalBinding(contract),
        screenId: SCREEN_ID,
        behaviors: behavior,
      }),
    error => error.code === 'ACTION_ID_MISSING'
  );
  await assert.rejects(
    bind(harness, 'rendered_result', context => context.renderResult('Done'), {
      variant: { ...harness.variant, lang: '' },
    }).execute(ACTION_ID),
    error => error.code === 'ACTION_VARIANT_REQUIRED'
  );

  const bound = bind(browserHarness(), 'rendered_result', context => context.renderResult('Done'));
  await assert.rejects(bound.execute('ACTION-NOT-BOUND'), error => error.code === 'ACTION_NOT_BOUND');
});

test('protoTools.init requires a canonical action binding unless the surface has no actions', async () => {
  const unbound = browserHarness({ search: '?nopanel=1' });
  assert.throws(
    () => unbound.protoTools.init({}),
    error => error.code === 'ACTION_BINDING_REQUIRED'
  );
  assert.throws(
    () => unbound.protoTools.init({ noActions: true }),
    error => error.code === 'ACTION_NO_ACTIONS_INVALID'
  );

  const noActions = browserHarness({ controls: [], search: '?nopanel=1' });
  assert.doesNotThrow(() => noActions.protoTools.init({ noActions: true }));

  const harness = browserHarness({ search: '?nopanel=1' });
  harness.protoTools.init({
    actions: {
      ...canonicalBinding(contractWithEffect('rendered_result')),
      screenId: SCREEN_ID,
      stateId: 'STATE-BOOKING-DRAFT',
      variant: harness.variant,
      behaviors: {
        [ACTION_ID]: { target: '#result', execute: context => context.renderResult('Bound through init') },
      },
    },
  });
  await harness.action.click();
  assert.equal(harness.result.textContent, 'Bound through init');
  assert.equal(harness.body.dataset.export, '1');
});

test('init establishes canonical action defaults before binding blank state and rejects supplied disagreement', async () => {
  const blank = browserHarness({
    createElement: panelElement,
    seedDom: false,
    seedUrl: false,
  });
  assert.equal(blank.browser.location.search, '');
  blank.protoTools.init(initActionConfig());

  assert.equal(blank.browser.document.documentElement.lang, DEFAULT_VARIANT.lang);
  for (const key of VARIANT_KEYS.filter(key => key !== 'lang')) {
    assert.equal(blank.body.dataset[key], DEFAULT_VARIANT[key]);
  }
  const defaultsUrl = new URLSearchParams(blank.browser.location.search);
  for (const key of VARIANT_KEYS) assert.equal(defaultsUrl.get(key), DEFAULT_VARIANT[key]);
  assert.equal(blank.body.dataset.export, undefined);
  assert.equal(blank.body.children.length, 1);
  const defaultOutcome = await blank.action.click();
  assert.equal(defaultOutcome.effects[0].kind, 'rendered_result');
  assert.equal(blank.result.textContent, 'Initialized pl:out');

  const nonDefault = { ...DEFAULT_VARIANT, lang: 'en', auth: 'in', density: 'b', inventory: 'some', state: 'empty' };
  const supplied = browserHarness({
    createElement: panelElement,
    seedDom: false,
    seedUrl: true,
    urlVariant: nonDefault,
  });
  assert.doesNotThrow(() => supplied.protoTools.init(initActionConfig()));
  assert.equal(supplied.browser.document.documentElement.lang, nonDefault.lang);
  for (const key of VARIANT_KEYS.filter(key => key !== 'lang')) {
    assert.equal(supplied.body.dataset[key], nonDefault[key]);
  }
  await supplied.action.click();
  assert.equal(supplied.result.textContent, 'Initialized en:in');

  const mismatch = browserHarness({
    createElement: panelElement,
    domVariant: DEFAULT_VARIANT,
    seedDom: true,
    seedUrl: true,
    urlVariant: nonDefault,
  });
  assert.throws(
    () => mismatch.protoTools.init(initActionConfig()),
    error => error.code === 'ACTION_VARIANT_MISMATCH'
  );
});

test('panel switches synchronize the live action variant and fail closed after a post-bind URL divergence', async () => {
  const panel = switchPanel();
  const harness = browserHarness({ createElement: panel.createElement });
  let seenVariant;
  const config = initActionConfig();
  config.actions.behaviors[ACTION_ID] = {
    target: '#result',
    execute: context => {
      seenVariant = JSON.parse(JSON.stringify(context.variant));
      context.renderResult(`Live ${context.variant.auth}:${context.variant.density}:${context.variant.inventory}`);
    },
  };
  harness.protoTools.init(config);

  panel.select('auth', 'in');
  panel.select('density', 'b');
  panel.select('inventory', 'some');
  const expected = { ...DEFAULT_VARIANT, auth: 'in', density: 'b', inventory: 'some' };
  assert.equal(harness.body.dataset.auth, expected.auth);
  assert.equal(harness.body.dataset.density, expected.density);
  assert.equal(harness.body.dataset.inventory, expected.inventory);
  const synchronizedUrl = new URLSearchParams(harness.browser.location.search);
  for (const key of VARIANT_KEYS) assert.equal(synchronizedUrl.get(key), expected[key]);

  await harness.action.click();
  assert.deepEqual(seenVariant, expected);
  assert.equal(harness.result.textContent, 'Live in:b:some');

  const divergentUrl = { ...expected, auth: 'out' };
  harness.browser.location.search = searchForVariant('', divergentUrl);
  await assert.rejects(harness.action.click(), error => error.code === 'ACTION_VARIANT_MISMATCH');
  assert.equal(harness.action.dataset.actionStatus, 'failed');
});
