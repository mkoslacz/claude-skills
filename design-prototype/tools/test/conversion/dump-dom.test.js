'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');

const { CONVERTER_RESOURCE_BUDGET, ConverterPolicyError } = require('../../converter-policy.js');
const { captureDom, dumpDom } = require('../../dump-dom.js');

function controlledTimers({ timeoutAt = null } = {}) {
  const entries = [];
  return {
    entries,
    clearTimeout(timer) {
      timer.cleared = true;
    },
    setTimeout(callback, delay) {
      const timer = { callback, cleared: false, delay };
      entries.push(timer);
      if (delay === 400 || delay === timeoutAt) {
        Promise.resolve().then(() => {
          if (!timer.cleared) callback();
        });
      }
      return timer;
    },
  };
}

function fakeFilesystem({ renameError } = {}) {
  const calls = { remove: [], rename: [], write: [] };
  return {
    calls,
    existsSync(file) {
      return file === '/fake-chrome';
    },
    renameSync(source, target) {
      calls.rename.push([source, target]);
      if (renameError) throw renameError;
    },
    rmSync(file) {
      calls.remove.push(file);
    },
    writeFileSync(file, contents) {
      calls.write.push([file, contents]);
    },
  };
}

function fakeRuntime({
  data = [{ id: 1, type: 'box' }],
  evaluateError,
  evaluationNever = false,
  fontNever = false,
} = {}) {
  const events = [];
  let evaluations = 0;
  const page = {
    async close() {
      events.push('page.close');
    },
    async evaluate(callback) {
      evaluations++;
      if (evaluations === 1) {
        events.push('page.evaluate.font');
        assert.equal(typeof callback, 'function');
        if (fontNever) return new Promise(() => {});
        return undefined;
      }
      events.push('page.evaluate.capture');
      assert.equal(callback, captureDom);
      if (evaluationNever) return new Promise(() => {});
      if (evaluateError) throw evaluateError;
      return { json: JSON.stringify(data), nodeCount: data.length };
    },
    async goto() {
      events.push('page.goto');
    },
    async setViewport() {
      events.push('page.viewport');
    },
  };
  const browser = {
    async close() {
      events.push('browser.close');
    },
    async newPage() {
      events.push('browser.newPage');
      return page;
    },
  };
  return {
    events,
    loadPuppeteer: () => ({
      async launch() {
        events.push('browser.launch');
        return browser;
      },
    }),
  };
}

test('DOM dump uses fake browser seams, promotes exactly one complete result, and closes every resource', async () => {
  const filesystem = fakeFilesystem();
  const timers = controlledTimers();
  const runtime = fakeRuntime();
  const result = await dumpDom('file:///prototype/home.html', '/prototype/dump.json', 430, {
    ...runtime,
    clearTimeout: timers.clearTimeout,
    env: { CHROME_PATH: '/fake-chrome' },
    fs: filesystem,
    log: () => {},
    random: () => 0.5,
    setTimeout: timers.setTimeout,
  });

  assert.deepEqual(result, { nodeCount: 1, output: '/prototype/dump.json' });
  assert.equal(filesystem.calls.write.length, 1);
  assert.match(filesystem.calls.write[0][0], /dump\.json\.tmp-/);
  assert.deepEqual(filesystem.calls.rename, [[filesystem.calls.write[0][0], '/prototype/dump.json']]);
  assert.deepEqual(filesystem.calls.remove, []);
  assert.deepEqual(runtime.events, [
    'browser.launch',
    'browser.newPage',
    'page.viewport',
    'page.goto',
    'page.evaluate.font',
    'page.evaluate.capture',
    'page.close',
    'browser.close',
  ]);
});

test('DOM dump leaves no promoted partial output and closes Chrome when evaluation fails', async () => {
  const filesystem = fakeFilesystem({ renameError: new Error('promotion denied') });
  const timers = controlledTimers();
  const runtime = fakeRuntime();
  await assert.rejects(
    dumpDom('file:///prototype/home.html', '/prototype/dump.json', 430, {
      ...runtime,
      clearTimeout: timers.clearTimeout,
      env: { CHROME_PATH: '/fake-chrome' },
      fs: filesystem,
      log: () => {},
      random: () => 0.5,
      setTimeout: timers.setTimeout,
    }),
    /promotion denied/
  );
  assert.equal(filesystem.calls.rename.length, 1);
  assert.deepEqual(filesystem.calls.remove, [filesystem.calls.write[0][0]]);
  assert.deepEqual(runtime.events.slice(-2), ['page.close', 'browser.close']);
});

test('font readiness is bounded without Chrome or a network service and still releases the browser', async () => {
  const filesystem = fakeFilesystem();
  const timers = controlledTimers({ timeoutAt: 15_000 });
  const runtime = fakeRuntime({ fontNever: true });
  await assert.rejects(
    dumpDom('file:///prototype/home.html', '/prototype/dump.json', 430, {
      ...runtime,
      clearTimeout: timers.clearTimeout,
      env: { CHROME_PATH: '/fake-chrome' },
      fs: filesystem,
      log: () => {},
      setTimeout: timers.setTimeout,
    }),
    error => error instanceof ConverterPolicyError && error.code === 'CONVERTER_DEADLINE_EXCEEDED'
  );
  assert.equal(filesystem.calls.write.length, 0);
  assert.deepEqual(runtime.events.slice(-2), ['page.close', 'browser.close']);
});

async function flushPromises() {
  for (let index = 0; index < 64; index++) await Promise.resolve();
}

test('DOM evaluation cannot outlive the conversion deadline and still releases the browser', async () => {
  const filesystem = fakeFilesystem();
  const timers = controlledTimers();
  const runtime = fakeRuntime({ evaluationNever: true });
  const pending = dumpDom('file:///prototype/home.html', '/prototype/dump.json', 430, {
    ...runtime,
    clearTimeout: timers.clearTimeout,
    env: { CHROME_PATH: '/fake-chrome' },
    fs: filesystem,
    log: () => {},
    now: () => 0,
    setTimeout: timers.setTimeout,
  });
  await flushPromises();
  assert.ok(
    runtime.events.includes('page.evaluate.capture'),
    'the fake browser must reach page evaluation before its timer is fired'
  );
  const evaluationTimer = timers.entries.find(
    timer => timer.delay === CONVERTER_RESOURCE_BUDGET.deadlineMs && !timer.cleared
  );
  assert.ok(evaluationTimer, 'the active DOM-evaluation deadline must be observable');
  evaluationTimer.callback();
  await assert.rejects(
    pending,
    error => error instanceof ConverterPolicyError && error.code === 'CONVERTER_DEADLINE_EXCEEDED'
  );
  assert.equal(filesystem.calls.write.length, 0);
  assert.deepEqual(runtime.events.slice(-2), ['page.close', 'browser.close']);
});

// IMPL-32 (docs/audits/code-review-report-v11.md#CR-67). `waitFor` only raced a timer against the
// operation; it could never cancel it, so a launch or newPage() that resolved past the deadline
// handed its browser to nobody. Both cases below control the launch/newPage promise by hand rather
// than through fakeRuntime's normal immediate resolution, and fire the deadline timer directly —
// the same shape the existing 'DOM evaluation cannot outlive...' test above already uses.

test('a browser launch that resolves past the deadline is still closed', async () => {
  const filesystem = fakeFilesystem();
  const timers = controlledTimers();
  const events = [];
  let resolveLaunch;
  const browser = {
    async close() {
      events.push('browser.close');
    },
    async newPage() {
      events.push('browser.newPage');
      return { async close() {}, async evaluate() {}, async goto() {}, async setViewport() {} };
    },
  };
  const loadPuppeteer = () => ({
    async launch() {
      events.push('browser.launch.called');
      return new Promise(resolve => {
        resolveLaunch = () => resolve(browser);
      });
    },
  });

  const pending = dumpDom('file:///prototype/home.html', '/prototype/dump.json', 430, {
    loadPuppeteer,
    clearTimeout: timers.clearTimeout,
    env: { CHROME_PATH: '/fake-chrome' },
    fs: filesystem,
    log: () => {},
    now: () => 0,
    setTimeout: timers.setTimeout,
  });

  await flushPromises();
  const launchTimer = timers.entries.find(
    timer => timer.delay === CONVERTER_RESOURCE_BUDGET.deadlineMs && !timer.cleared
  );
  assert.ok(launchTimer, 'the active browser-launch deadline must be observable');
  launchTimer.callback();

  await assert.rejects(
    pending,
    error => error instanceof ConverterPolicyError && error.code === 'CONVERTER_DEADLINE_EXCEEDED'
  );
  assert.equal(filesystem.calls.write.length, 0);

  // The launch resolves AFTER dumpDom has already thrown; nothing in dumpDom's own scope still
  // references this browser, so only the disposer wired through waitFor can reach it.
  resolveLaunch();
  await flushPromises();

  assert.deepEqual(events.slice(-1), ['browser.close']);
});

test('a newPage() that resolves past the deadline is still closed, and the browser is closed too', async () => {
  const filesystem = fakeFilesystem();
  const timers = controlledTimers();
  const events = [];
  let resolveNewPage;
  const page = { async close() {}, async evaluate() {}, async goto() {}, async setViewport() {} };
  const browser = {
    async close() {
      events.push('browser.close');
    },
    async newPage() {
      events.push('browser.newPage.called');
      return new Promise(resolve => {
        resolveNewPage = () =>
          resolve({
            ...page,
            async close() {
              events.push('page.close');
            },
          });
      });
    },
  };
  const loadPuppeteer = () => ({
    async launch() {
      events.push('browser.launch');
      return browser;
    },
  });

  const pending = dumpDom('file:///prototype/home.html', '/prototype/dump.json', 430, {
    loadPuppeteer,
    clearTimeout: timers.clearTimeout,
    env: { CHROME_PATH: '/fake-chrome' },
    fs: filesystem,
    log: () => {},
    now: () => 0,
    setTimeout: timers.setTimeout,
  });

  await flushPromises();
  const newPageTimer = timers.entries.find(
    timer => timer.delay === CONVERTER_RESOURCE_BUDGET.deadlineMs && !timer.cleared
  );
  assert.ok(newPageTimer, 'the active page-creation deadline must be observable');
  newPageTimer.callback();

  await assert.rejects(
    pending,
    error => error instanceof ConverterPolicyError && error.code === 'CONVERTER_DEADLINE_EXCEEDED'
  );
  // The browser itself was already assigned before newPage() timed out, so dumpDom's own finally
  // block closes it — unrelated to the late page's own disposer.
  assert.deepEqual(events.slice(-1), ['browser.close']);

  resolveNewPage();
  await flushPromises();

  assert.deepEqual(events.slice(-1), ['page.close']);
});

test('a late rejection from a timed-out launch never surfaces past the deadline error', async () => {
  const filesystem = fakeFilesystem();
  const timers = controlledTimers();
  let rejectLaunch;
  const loadPuppeteer = () => ({
    async launch() {
      return new Promise((_resolve, reject) => {
        rejectLaunch = reject;
      });
    },
  });

  const pending = dumpDom('file:///prototype/home.html', '/prototype/dump.json', 430, {
    loadPuppeteer,
    clearTimeout: timers.clearTimeout,
    env: { CHROME_PATH: '/fake-chrome' },
    fs: filesystem,
    log: () => {},
    now: () => 0,
    setTimeout: timers.setTimeout,
  });

  await flushPromises();
  const launchTimer = timers.entries.find(
    timer => timer.delay === CONVERTER_RESOURCE_BUDGET.deadlineMs && !timer.cleared
  );
  assert.ok(launchTimer, 'the active browser-launch deadline must be observable');
  launchTimer.callback();

  await assert.rejects(
    pending,
    error => error instanceof ConverterPolicyError && error.code === 'CONVERTER_DEADLINE_EXCEEDED'
  );

  // The late rejection must be swallowed rather than surfaced or turned into an unhandled
  // rejection; there is nothing left for this test to assert against but that it does not throw.
  rejectLaunch(new Error('late chrome crash'));
  await flushPromises();
});

function fakeStyle() {
  return {
    backgroundColor: 'transparent',
    backgroundImage: 'none',
    backgroundSize: 'auto',
    borderBottomLeftRadius: '0px',
    borderBottomRightRadius: '0px',
    borderBottomWidth: '0px',
    borderLeftWidth: '0px',
    borderRightWidth: '0px',
    borderTopLeftRadius: '0px',
    borderTopRightRadius: '0px',
    borderTopWidth: '0px',
    boxShadow: 'none',
    content: 'none',
    display: 'block',
    opacity: '1',
    overflow: 'visible',
    visibility: 'visible',
  };
}

function fakeElement(children = []) {
  return {
    childNodes: [],
    children,
    className: '',
    getBoundingClientRect() {
      return { height: 10, width: 10, x: 0, y: 0 };
    },
    innerText: '',
    tagName: 'DIV',
  };
}

async function withFakeDom(body, operation) {
  const previousDocument = global.document;
  const previousGetComputedStyle = global.getComputedStyle;
  const previousWindow = global.window;
  global.document = { body };
  global.getComputedStyle = () => fakeStyle();
  global.window = { scrollX: 0, scrollY: 0 };
  try {
    return await operation();
  } finally {
    global.document = previousDocument;
    global.getComputedStyle = previousGetComputedStyle;
    global.window = previousWindow;
  }
}

test('captured DOM traversal rejects node, depth, and traversal budgets before its output can grow', async () => {
  const oneChild = fakeElement([fakeElement()]);
  await withFakeDom(oneChild, async () => {
    await assert.rejects(
      captureDom({ maxGraphDepth: 10, maxGraphNodes: 1, maxTraversalSteps: 10 }),
      /CONVERTER_BUDGET_EXCEEDED: maxGraphNodes/
    );
  });

  const deep = fakeElement([fakeElement([fakeElement()])]);
  await withFakeDom(deep, async () => {
    await assert.rejects(
      captureDom({ maxGraphDepth: 1, maxGraphNodes: 10, maxTraversalSteps: 10 }),
      /CONVERTER_BUDGET_EXCEEDED: maxGraphDepth/
    );
  });

  await withFakeDom(oneChild, async () => {
    await assert.rejects(
      captureDom({ maxGraphDepth: 10, maxGraphNodes: 10, maxTraversalSteps: 1 }),
      /CONVERTER_BUDGET_EXCEEDED: maxTraversalSteps/
    );
  });

  const longField = fakeElement();
  longField.className = 'x'.repeat(100);
  await withFakeDom(longField, async () => {
    await assert.rejects(
      captureDom({ maxGraphDepth: 10, maxGraphNodes: 10, maxResultBytes: 300, maxTraversalSteps: 10 }),
      /CONVERTER_BUDGET_EXCEEDED: maxResultBytes/
    );
  });
});
