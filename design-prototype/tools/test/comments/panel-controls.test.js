'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const puppeteer = require('puppeteer-core');
const { probeBrowserExecutable } = require('../../quality/browser-executable.js');

const TEMPLATES = path.resolve(__dirname, '..', '..', '..', 'templates');
const TOOLS_SOURCE = fs.readFileSync(path.join(TEMPLATES, 'proto-tools.js'), 'utf8');
const COMMENTS_SOURCE = fs.readFileSync(path.join(TEMPLATES, 'proto-comments.js'), 'utf8');
const TOOLS_CSS = fs.readFileSync(path.join(TEMPLATES, 'proto-tools.css'), 'utf8');
const COMMENTS_CSS = fs.readFileSync(path.join(TEMPLATES, 'proto-comments.css'), 'utf8');
const SCHEMA = JSON.parse(fs.readFileSync(path.join(TEMPLATES, 'comments.config.schema.json'), 'utf8'));
const POST_AWAIT_START_GUARD = `        // Startup ownership may have changed while the Firebase client loaded.
        if (!this.canStart()) return false;
`;
const STALE_INIT_RESULT_GUARD = `      if (!started || !ownsCurrentGeneration()) {
        layer.destroy();
        return null;
      }
`;
const BOUNDED_POPOVER_FALLBACK =
  '        else if (this.positionPopoverWithinFreeSpace(anchorX, anchorY, controls, viewWidth, viewHeight, gap, gutter)) {';
// The full Node suite starts browser-backed tests concurrently.  Under a loaded desktop,
// Chrome can need longer than Puppeteer's default 30 seconds to publish its WebSocket
// endpoint even though the lifecycle assertion itself remains bounded by the test runner.
const BROWSER_LAUNCH_TIMEOUT_MS = 60_000;
// A node:test test-level timeout is a diagnostic ceiling, not a performance budget: it exists so
// a wait no CDP bound can see -- a stuck `after` hook, `server.close`, or a child that never
// exits -- ends in a named failure instead of silence (see the nested-run diagnosis under
// "## Node coverage evidence" in README.md). Chosen with wide headroom above the measured worst
// case for this file (78,912 ms observed) and above a full gate run measured at 400 s under load.
// Unlike a synchronous spawnSync, every test below is async and never blocks the event loop this
// bound's own timer runs on, so the bound genuinely fires. Never set this tighter than 300000 ms
// -- see test/quality/nested-gate-contract.test.js.
const BROWSER_TEST_TIMEOUT_MS = 300_000;

function chromeExecutable() {
  const candidates = [
    process.env.PUPPETEER_EXECUTABLE_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ].filter(Boolean);
  return candidates.find(candidate => fs.existsSync(candidate)) || null;
}

function overlap(left, right) {
  return !(
    left.right <= right.left ||
    left.left >= right.right ||
    left.bottom <= right.top ||
    left.top >= right.bottom
  );
}

function config() {
  return {
    firebase: {
      apiKey: 'public-test-key',
      appId: '1:123:web:abc',
      authDomain: 'comments-test.firebaseapp.com',
      projectId: 'comments-test',
    },
    allowedEmailDomains: ['acme.example'],
    prototypeId: 'comments-test',
  };
}

function mutateOnce(source, before, after = '') {
  assert.equal(source.split(before).length - 1, 1, 'the mutation target must occur exactly once');
  return source.replace(before, after);
}

function nativeTemplateHarness() {
  const listeners = new Map();
  const notes = [];
  const location = {
    hash: '',
    href: 'https://proto.example.test/index.html',
    pathname: '/index.html',
    protocol: 'https:',
    search: '',
  };
  const document = {
    body: {
      dataset: {},
      removeAttribute(name) {
        if (name === 'data-commenting') delete this.dataset.commenting;
      },
    },
    documentElement: { clientHeight: 320, clientWidth: 390 },
    querySelector: () => null,
    querySelectorAll: () => [],
  };
  const browser = {
    __PROTO_COMMENTS_TESTING__: true,
    addEventListener(type, listener) {
      if (!listeners.has(type)) listeners.set(type, new Set());
      listeners.get(type).add(listener);
    },
    console: { error() {}, info: (...args) => notes.push(args.join(' ')) },
    fetch: async () => ({ ok: false, status: 404 }),
    innerHeight: 320,
    innerWidth: 390,
    location,
    removeEventListener(type, listener) {
      if (listeners.has(type)) listeners.get(type).delete(listener);
    },
  };
  vm.runInNewContext(
    COMMENTS_SOURCE,
    {
      URL,
      URLSearchParams,
      document,
      history: { replaceState() {} },
      location,
      setTimeout,
      window: browser,
    },
    { filename: path.join(TEMPLATES, 'proto-comments.js') }
  );
  return { api: browser.protoComments, document, listeners, notes };
}

async function localPage(t, browser, search = '', commentsSource = COMMENTS_SOURCE) {
  const server = http.createServer((_request, response) => {
    response.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
    response.end(
      '<!doctype html><html lang="en"><body data-viewport="desktop">' +
        '<main><article id="target">Offer details</article></main></body></html>'
    );
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(() => new Promise(resolve => server.close(resolve)));
  const address = server.address();
  const page = await browser.newPage();
  await page.setViewport({ height: 844, width: 1280 });
  await page.goto(`http://127.0.0.1:${address.port}/index.html${search}`);
  await page.addStyleTag({ content: TOOLS_CSS });
  await page.addStyleTag({ content: COMMENTS_CSS });
  await page.addScriptTag({ content: TOOLS_SOURCE });
  await page.evaluate(() => {
    window.__PROTO_COMMENTS_TESTING__ = true;
  });
  await page.addScriptTag({ content: commentsSource });
  return page;
}

function thread(id, selector) {
  return {
    anchor: {
      label: `Comment ${id}`,
      lang: 'en',
      page: 'index.html',
      rx: 0.9,
      ry: 0.9,
      selector,
      selectorKind: selector.startsWith('#') ? 'id' : 'data',
      state: {},
      text: selector === '#target' ? 'Offer details' : 'Missing target',
      viewport: 'mobile',
    },
    createdAt: '2026-08-08T12:00:00.000Z',
    createdBy: { email: 'person@acme.example', name: 'Reviewer', uid: 'reviewer-uid' },
    id,
    messages: [],
    orphaned: false,
    resolvedAt: null,
    resolvedBy: null,
    status: 'open',
    updatedAt: '2026-08-08T12:00:00.000Z',
  };
}

async function observeInitializationRace(page) {
  return page.evaluate(
    async (commentsConfig, schema) => {
      window.protoTools.init({ comments: true, noActions: true });
      const trackedTypes = ['pagehide', 'resize', 'scroll'];
      const listenerAdds = Object.fromEntries(trackedTypes.map(type => [type, 0]));
      const activeListeners = Object.fromEntries(trackedTypes.map(type => [type, new Set()]));
      const originalAddEventListener = window.addEventListener;
      const originalRemoveEventListener = window.removeEventListener;
      window.addEventListener = function addEventListener(type, listener, options) {
        if (activeListeners[type]) {
          listenerAdds[type] += 1;
          activeListeners[type].add(listener);
        }
        return originalAddEventListener.call(this, type, listener, options);
      };
      window.removeEventListener = function removeEventListener(type, listener, options) {
        if (activeListeners[type]) activeListeners[type].delete(listener);
        return originalRemoveEventListener.call(this, type, listener, options);
      };

      const metrics = {
        first: { authSubscriptions: 0, authUnsubscribes: 0, dataSubscriptions: 0, dataUnsubscribes: 0 },
        second: { authSubscriptions: 0, authUnsubscribes: 0, dataSubscriptions: 0, dataUnsubscribes: 0 },
      };
      const makeClient = observed => ({
        observeUser(callback) {
          observed.authSubscriptions += 1;
          callback({ email: 'person@acme.example', emailVerified: false, uid: 'reviewer-uid' });
          return () => {
            observed.authUnsubscribes += 1;
          };
        },
        signIn: async () => {},
        store: {
          add: async () => 'new-thread',
          list: async () => [],
          reply: async () => {},
          resolve: async () => {},
          subscribe() {
            observed.dataSubscriptions += 1;
            return () => {
              observed.dataUnsubscribes += 1;
            };
          },
        },
      });

      let releaseFirst;
      let markFirstRequested;
      const firstRequested = new Promise(resolve => {
        markFirstRequested = resolve;
      });
      const firstClient = makeClient(metrics.first);
      const firstInit = window.protoComments.init({
        config: commentsConfig,
        createFirebaseClient: () => {
          markFirstRequested();
          return new Promise(resolve => {
            releaseFirst = () => resolve(firstClient);
          });
        },
        schema,
      });
      await firstRequested;
      const pendingRootBeforePagehide = document.querySelectorAll('.pt-comments-controls').length;
      window.dispatchEvent(new window.Event('pagehide'));
      const pendingRootAfterPagehide = document.querySelectorAll('.pt-comments-controls').length;

      const second = await window.protoComments.init({
        config: commentsConfig,
        createFirebaseClient: async () => makeClient(metrics.second),
        schema,
      });
      await new Promise(resolve => setTimeout(resolve, 0));
      const beforeRelease = { ...listenerAdds };
      releaseFirst();
      const first = await firstInit;
      await new Promise(resolve => setTimeout(resolve, 0));
      const afterRelease = { ...listenerAdds };

      const beforeMissing = Object.fromEntries(trackedTypes.map(type => [type, activeListeners[type].size]));
      const missing = await window.protoComments.init({
        fetchConfig: async () => ({ ok: false, status: 404 }),
      });
      const afterMissing = Object.fromEntries(trackedTypes.map(type => [type, activeListeners[type].size]));

      return {
        activeListeners: afterMissing,
        controlRoots: document.querySelectorAll('.pt-comments-controls').length,
        firstReturned: first !== null,
        metrics,
        missingReturned: missing !== null,
        oldLayerPreservedAfterMissing: Boolean(second && !second.destroyed && second.controlMount),
        oldListenersPreservedAfterMissing: JSON.stringify(beforeMissing) === JSON.stringify(afterMissing),
        pagehideDestroyedPendingRoot: pendingRootBeforePagehide === 1 && pendingRootAfterPagehide === 0,
        secondReturned: second !== null,
        staleListenerAdds: Object.fromEntries(
          trackedTypes.map(type => [type, afterRelease[type] - beforeRelease[type]])
        ),
      };
    },
    config(),
    SCHEMA
  );
}

function assertRaceSafe(observed) {
  assert.equal(observed.firstReturned, false, 'the stale initialization resolves to null');
  assert.equal(observed.secondReturned, true, 'the latest initialization remains live');
  assert.deepEqual(observed.metrics.first, {
    authSubscriptions: 0,
    authUnsubscribes: 0,
    dataSubscriptions: 0,
    dataUnsubscribes: 0,
  });
  assert.deepEqual(observed.staleListenerAdds, { pagehide: 0, resize: 0, scroll: 0 });
  assert.deepEqual(observed.activeListeners, { pagehide: 1, resize: 1, scroll: 1 });
  assert.equal(observed.controlRoots, 1, 'only the latest panel control root survives');
  assert.equal(
    observed.pagehideDestroyedPendingRoot,
    true,
    'pagehide cancels the pending layer before the client resolves'
  );
  assert.equal(observed.missingReturned, false, 'a later missing configuration stays quiet');
  assert.equal(observed.oldLayerPreservedAfterMissing, true, 'missing configuration preserves the live layer');
  assert.equal(observed.oldListenersPreservedAfterMissing, true, 'missing configuration preserves live listeners');
}

test('native lifecycle and bounded-placement seams execute without lowering coverage floors', async () => {
  const harness = nativeTemplateHarness();
  const observed = { authSubscriptions: 0, authUnsubscribes: 0 };
  const client = {
    observeUser() {
      observed.authSubscriptions += 1;
      return () => {
        observed.authUnsubscribes += 1;
      };
    },
    signIn: async () => {},
    store: {},
  };
  const live = await harness.api.init({
    config: config(),
    createFirebaseClient: async () => client,
    overview: true,
    schema: SCHEMA,
  });
  assert.ok(live, harness.notes.join('\n'));
  assert.equal(observed.authSubscriptions, 1);
  assert.deepEqual(
    Object.fromEntries(['pagehide', 'resize', 'scroll'].map(type => [type, harness.listeners.get(type).size])),
    { pagehide: 1, resize: 1, scroll: 1 }
  );
  live.destroy();
  assert.equal(observed.authUnsubscribes, 1);

  assert.equal(await harness.api.init({ fetchConfig: async () => ({ ok: false, status: 404 }), overview: true }), null);
  assert.equal(
    await harness.api.init({
      config: config(),
      createFirebaseClient: async () => {
        throw new Error('client unavailable');
      },
      overview: true,
      schema: SCHEMA,
    }),
    null
  );

  let current = true;
  let releaseClient;
  let staleObserved = 0;
  const delayed = new harness.api.__test.CommentLayer(
    config(),
    {
      createFirebaseClient: () =>
        new Promise(resolve => {
          releaseClient = resolve;
        }),
      overview: true,
    },
    () => current
  );
  const delayedStart = delayed.start();
  await Promise.resolve();
  current = false;
  releaseClient({
    observeUser() {
      staleObserved += 1;
      return () => {};
    },
    store: {},
  });
  assert.equal(await delayedStart, false);
  assert.equal(staleObserved, 0);

  const controls = { bottom: 296, left: 194, right: 366, top: 174 };
  const layer = new harness.api.__test.CommentLayer(config(), { store: {} });
  layer.controlMount = { bounds: () => controls };
  const style = {};
  layer.popover = {
    getBoundingClientRect() {
      const width = Math.min(350, Number.parseFloat(style.maxWidth) || 350);
      const height = Math.min(284, Number.parseFloat(style.maxHeight) || 284);
      const left = Number.parseFloat(style.left) || 0;
      const top = Number.parseFloat(style.top) || 0;
      return { bottom: top + height, height, left, right: left + width, top, width };
    },
    style,
  };
  assert.equal(layer.positionPopoverWithinFreeSpace(300, 280, controls, 390, 320, 12, 18), true);
  assert.equal(style.maxHeight, '144px');
  const placed = layer.popover.getBoundingClientRect();
  assert.equal(overlap(placed, controls), false);

  layer.popover = {
    getBoundingClientRect: () => ({ bottom: 1000, height: 1000, left: 0, right: 1000, top: 0, width: 1000 }),
    style: {},
  };
  assert.equal(layer.positionPopoverWithinFreeSpace(300, 280, controls, 390, 320, 12, 18), false);
});

test(
  'held stale initialization cannot acquire resources or return a live layer',
  { timeout: BROWSER_TEST_TIMEOUT_MS },
  async t => {
    const probe = await probeBrowserExecutable({ executablePath: chromeExecutable() });
    if (!probe.executablePath) {
      return t.skip(`Chrome/Chromium is required for the real-template lifecycle proof.${probe.skipDetail}`);
    }
    const browser = await puppeteer.launch({
      executablePath: probe.executablePath,
      headless: true,
      args: ['--no-sandbox'],
      timeout: BROWSER_LAUNCH_TIMEOUT_MS,
    });
    t.after(() => browser.close());

    assertRaceSafe(await observeInitializationRace(await localPage(t, browser)));

    const mutations = [
      ['post-await start guard', mutateOnce(COMMENTS_SOURCE, POST_AWAIT_START_GUARD)],
      ['stale init result guard', mutateOnce(COMMENTS_SOURCE, STALE_INIT_RESULT_GUARD)],
    ];
    for (const [name, source] of mutations) {
      const observed = await observeInitializationRace(await localPage(t, browser, '', source));
      assert.throws(() => assertRaceSafe(observed), undefined, `${name} mutation must redden the race invariant`);
    }
  }
);

test(
  'real templates keep all screen controls in one panel and clear mobile overlay geometry',
  { timeout: BROWSER_TEST_TIMEOUT_MS },
  async t => {
    const probe = await probeBrowserExecutable({ executablePath: chromeExecutable() });
    if (!probe.executablePath) {
      return t.skip(`Chrome/Chromium is required for the real-template geometry proof.${probe.skipDetail}`);
    }
    const browser = await puppeteer.launch({
      executablePath: probe.executablePath,
      headless: true,
      args: ['--no-sandbox'],
      timeout: BROWSER_LAUNCH_TIMEOUT_MS,
    });
    t.after(() => browser.close());
    const page = await localPage(t, browser);

    await page.evaluate(
      async (commentsConfig, schema) => {
        const switches = Array.from({ length: 7 }, (_, index) => ({
          default: 'a',
          key: `axis${index}`,
          label: `Axis ${index}`,
          options: [
            ['a', 'First'],
            ['b', 'Second'],
          ],
        }));
        window.protoTools.init({ comments: true, noActions: true, switches });
        window.signInCalls = 0;
        window.commentStore = {
          add: async () => 'new-thread',
          list: async () => [],
          reply: async () => {},
          resolve: async () => {},
          subscribe: () => () => {},
        };
        window.commentLayer = await window.protoComments.init({
          config: commentsConfig,
          schema,
          signIn: async () => {
            window.signInCalls += 1;
          },
          store: window.commentStore,
          user: null,
        });
      },
      config(),
      SCHEMA
    );

    assert.deepEqual(
      await page.evaluate(() => ({
        addInPanel: Boolean(document.querySelector('.proto-tools .pt-comments-controls .pc-add')),
        capabilityKeys: Object.keys(window.commentLayer.controlMount).sort(),
        controlRoots: document.querySelectorAll('.pt-comments-controls').length,
        controlPosition: getComputedStyle(document.querySelector('.pt-comments-controls')).position,
        panels: document.querySelectorAll('.proto-tools').length,
        standalone: document.querySelectorAll('.proto-comments-tools').length,
      })),
      {
        addInPanel: true,
        capabilityKeys: ['bounds', 'destroy', 'setLoadOlderVisible', 'setSignedIn'],
        controlRoots: 1,
        controlPosition: 'static',
        panels: 1,
        standalone: 0,
      }
    );
    assert.equal(
      await page.evaluate(
        () => 'root' in window.commentLayer.controlMount || 'controls' in window.commentLayer.controlMount
      ),
      false,
      'the extension capability leaks no panel host or DOM control'
    );
    assert.equal(
      await page.evaluate(() => {
        try {
          window.protoTools.mountReviewerControls('arbitrary', {
            add() {},
            loadOlder() {},
            showResolved() {},
            signIn() {},
          });
          return 'accepted';
        } catch (error) {
          return error.code;
        }
      }),
      'REVIEWER_CONTROLS_UNKNOWN'
    );

    await page.click('.pc-signin');
    assert.equal(await page.evaluate(() => window.signInCalls), 1);
    await page.evaluate(() => {
      window.commentLayer.setUser({ email: 'person@acme.example', emailVerified: true, uid: 'reviewer-uid' });
    });
    assert.equal(await page.$eval('.pc-add', node => node.disabled), false);

    await page.click('.pc-add');
    await page.click('.pt-comments-controls');
    assert.deepEqual(
      await page.evaluate(() => ({
        commenting: document.body.dataset.commenting,
        popoverHidden: document.querySelector('.proto-comments-popover').hidden,
      })),
      { commenting: '1', popoverHidden: true },
      'selection ignores the entire panel'
    );
    await page.keyboard.press('Escape');
    assert.equal(await page.evaluate(() => document.body.dataset.commenting), undefined);

    await page.evaluate(() => {
      window.olderLoads = 0;
      window.commentLayer.loadOlderThreads = async () => {
        window.olderLoads += 1;
      };
      window.commentLayer.hasNextPage = true;
      window.commentLayer.updateLoadMoreControl();
    });
    await page.click('.pc-more');
    assert.equal(await page.evaluate(() => window.olderLoads), 1);
    await page.click('.pc-filter input');
    assert.equal(await page.evaluate(() => window.commentLayer.showResolved), true);

    await page.setViewport({ height: 844, width: 390 });
    await page.evaluate(
      (attached, detached) => {
        const target = document.getElementById('target');
        Object.assign(target.style, {
          bottom: '18px',
          height: '80px',
          position: 'fixed',
          right: '14px',
          width: '130px',
        });
        window.attachedThread = attached;
        window.commentLayer.setThreads([attached, detached]);
        window.commentLayer.showComposer(attached);
        const panel = document.querySelector('.proto-tools');
        panel.scrollTop = panel.scrollHeight;
        window.commentLayer.positionPins();
      },
      thread('attached', '#target'),
      thread('detached', '#missing')
    );

    const geometry = await page.evaluate(() => {
      const rect = selector => {
        const value = document.querySelector(selector).getBoundingClientRect();
        return { bottom: value.bottom, left: value.left, right: value.right, top: value.top };
      };
      const panel = document.querySelector('.proto-tools');
      return {
        controls: rect('.pt-comments-controls'),
        panel: rect('.proto-tools'),
        panelClientHeight: panel.clientHeight,
        panelOverflow: getComputedStyle(panel).overflowY,
        panelScrollHeight: panel.scrollHeight,
        pin: rect('.proto-comment-pin'),
        popover: rect('.proto-comments-popover'),
        tray: rect('.proto-comments-tray'),
      };
    });
    assert.equal(overlap(geometry.controls, geometry.pin), false, 'pin clears active controls');
    assert.equal(overlap(geometry.controls, geometry.popover), false, 'popover clears active controls');
    assert.equal(overlap(geometry.controls, geometry.tray), false, 'detached tray clears active controls');
    assert.equal(geometry.panelOverflow, 'auto');
    assert.ok(geometry.panelScrollHeight >= geometry.panelClientHeight, 'the mobile panel remains scrollable');
    assert.ok(geometry.panel.top >= 0 && geometry.panel.bottom <= 844, 'the panel remains inside the viewport');

    await page.evaluate(() => window.commentLayer.showError('Recoverable error'));
    assert.equal(await page.$eval('.pc-error', node => node.textContent), 'Recoverable error');
    await page.click('.proto-comments-popover .pc-close');
    assert.equal(await page.$eval('.proto-comments-popover', node => node.hidden), true);

    const afterReinit = await page.evaluate(
      async (commentsConfig, schema) => {
        window.commentLayer.destroy();
        window.commentLayer = await window.protoComments.init({
          config: commentsConfig,
          schema,
          store: window.commentStore,
          user: null,
        });
        return {
          controls: document.querySelectorAll('.pt-comments-controls').length,
          pins: document.querySelectorAll('.proto-comment-pin').length,
          popovers: document.querySelectorAll('.proto-comments-popover').length,
          trays: document.querySelectorAll('.proto-comments-tray').length,
        };
      },
      config(),
      SCHEMA
    );
    assert.deepEqual(afterReinit, { controls: 1, pins: 0, popovers: 1, trays: 1 });
  }
);

async function observeShortMobileGeometry(page) {
  await page.setViewport({ height: 320, width: 390 });
  await page.evaluate(
    async (commentsConfig, schema, attached, detached) => {
      const switches = Array.from({ length: 7 }, (_, index) => ({
        default: 'a',
        key: `axis${index}`,
        label: `Axis ${index}`,
        options: [
          ['a', 'First'],
          ['b', 'Second'],
        ],
      }));
      window.protoTools.init({ comments: true, noActions: true, switches });
      window.shortLayer = await window.protoComments.init({
        config: commentsConfig,
        schema,
        store: {
          add: async () => 'new-thread',
          list: async () => [],
          reply: async () => {},
          resolve: async () => {},
          subscribe: () => () => {},
        },
        user: { email: 'person@acme.example', emailVerified: false, uid: 'reviewer-uid' },
      });
      const target = document.getElementById('target');
      Object.assign(target.style, {
        bottom: '18px',
        height: '80px',
        position: 'fixed',
        right: '14px',
        width: '130px',
      });
      attached.messages = Array.from({ length: 8 }, (_, index) => ({
        author: { name: `Reviewer ${index}` },
        body: `Message ${index} needs enough content to keep the constrained thread scrollable.`,
        createdAt: `2026-08-08T12:00:0${index}.000Z`,
        id: `message-${index}`,
      }));
      window.shortLayer.setThreads([attached, detached]);
      window.shortLayer.showComposer(attached);
      const panel = document.querySelector('.proto-tools');
      panel.scrollTop = panel.scrollHeight;
      window.shortLayer.positionPins();
    },
    config(),
    SCHEMA,
    thread('short-attached', '#target'),
    thread('short-detached', '#missing')
  );

  const geometry = await page.evaluate(() => {
    const rect = selector => {
      const node = document.querySelector(selector);
      const value = node.getBoundingClientRect();
      return {
        bottom: value.bottom,
        height: value.height,
        left: value.left,
        right: value.right,
        top: value.top,
        width: value.width,
      };
    };
    const popover = document.querySelector('.proto-comments-popover');
    return {
      controls: rect('.pt-comments-controls'),
      pin: rect('.proto-comment-pin'),
      popover: rect('.proto-comments-popover'),
      popoverClientHeight: popover.clientHeight,
      popoverFallbackMaxHeight: popover.style.maxHeight,
      popoverFallbackMaxWidth: popover.style.maxWidth,
      popoverOverflowY: getComputedStyle(popover).overflowY,
      popoverScrollHeight: popover.scrollHeight,
      tray: rect('.proto-comments-tray'),
    };
  });
  await page.click('.pc-filter input');
  geometry.controlActionWorked = await page.evaluate(() => window.shortLayer.showResolved);
  return geometry;
}

function assertShortMobileSafe(geometry) {
  assert.equal(overlap(geometry.controls, geometry.pin), false, 'short-mobile pin clears active controls');
  assert.equal(overlap(geometry.controls, geometry.popover), false, 'short-mobile popover clears active controls');
  assert.equal(overlap(geometry.controls, geometry.tray), false, 'short-mobile tray clears active controls');
  assert.ok(geometry.popover.left >= 0 && geometry.popover.right <= 390, 'fallback stays horizontally bounded');
  assert.ok(geometry.popover.top >= 0 && geometry.popover.bottom <= 320, 'fallback stays vertically bounded');
  assert.match(geometry.popoverFallbackMaxHeight, /^\d+(?:\.\d+)?px$/, 'the bounded fallback constrained height');
  assert.match(geometry.popoverFallbackMaxWidth, /^\d+(?:\.\d+)?px$/, 'the bounded fallback constrained width');
  assert.equal(geometry.popoverOverflowY, 'auto');
  assert.ok(
    geometry.popoverScrollHeight > geometry.popoverClientHeight,
    'the constrained fallback scrolls instead of covering controls'
  );
  assert.equal(geometry.controlActionWorked, true, 'the panel comment control remains actionable');
}

test(
  '390x320 uses a bounded scrollable popover without masking panel controls',
  { timeout: BROWSER_TEST_TIMEOUT_MS },
  async t => {
    const probe = await probeBrowserExecutable({ executablePath: chromeExecutable() });
    if (!probe.executablePath) {
      return t.skip(`Chrome/Chromium is required for the short-mobile geometry proof.${probe.skipDetail}`);
    }
    const browser = await puppeteer.launch({
      executablePath: probe.executablePath,
      headless: true,
      args: ['--no-sandbox'],
      timeout: BROWSER_LAUNCH_TIMEOUT_MS,
    });
    t.after(() => browser.close());

    assertShortMobileSafe(await observeShortMobileGeometry(await localPage(t, browser)));

    const mutation = mutateOnce(COMMENTS_SOURCE, BOUNDED_POPOVER_FALLBACK, '        else if (false) {');
    const observed = await observeShortMobileGeometry(await localPage(t, browser, '', mutation));
    assert.throws(
      () => assertShortMobileSafe(observed),
      undefined,
      'removing the bounded fallback must redden the real-template short-mobile invariant'
    );
  }
);

test('source mutations cannot restore a body toolbar, fixed control rule, panel fetch, or panel sheet', () => {
  assert.ok(!COMMENTS_SOURCE.includes('proto-comments-tools'), 'no body toolbar construction path remains');
  assert.ok(!COMMENTS_CSS.includes('.proto-comments-tools'), 'no standalone or fixed toolbar selector remains');
  assert.doesNotMatch(
    COMMENTS_CSS,
    /\.pt-comments-controls\s*\{[^}]*position\s*:\s*fixed/,
    'panel-owned controls can never regain independent fixed positioning'
  );
  const noPanelFetch = source =>
    assert.doesNotMatch(source, /\b(?:global\.)?fetch\s*\(/, 'the panel never fetches review content');
  noPanelFetch(TOOLS_SOURCE);
  for (const mutation of ['fetch("comments.json")', 'global.fetch ("comments.json")']) {
    assert.throws(() => noPanelFetch(`${TOOLS_SOURCE}\n${mutation}`), /panel never fetches review content/);
  }
  assert.ok(!TOOLS_SOURCE.includes('pt-sheet'), 'the panel builds no review sheet markup');
});

test(
  'export, missing configuration, overview, and pre-panel init create no fallback comment chrome',
  { timeout: BROWSER_TEST_TIMEOUT_MS },
  async t => {
    const probe = await probeBrowserExecutable({ executablePath: chromeExecutable() });
    if (!probe.executablePath) {
      return t.skip(`Chrome/Chromium is required for the real-template integration proof.${probe.skipDetail}`);
    }
    const browser = await puppeteer.launch({
      executablePath: probe.executablePath,
      headless: true,
      args: ['--no-sandbox'],
      timeout: BROWSER_LAUNCH_TIMEOUT_MS,
    });
    t.after(() => browser.close());

    const exportPage = await localPage(t, browser, '?nopanel=1');
    const exportResult = await exportPage.evaluate(
      async (commentsConfig, schema) => {
        window.protoTools.init({ comments: true, noActions: true });
        const layer = await window.protoComments.init({ config: commentsConfig, schema, store: {} });
        return {
          chrome: document.querySelectorAll(
            '.proto-tools, .pt-comments-controls, .proto-comments-tray, .proto-comments-popover, .proto-comments-selection, .proto-comment-pin'
          ).length,
          layer: Boolean(layer),
        };
      },
      config(),
      SCHEMA
    );
    assert.deepEqual(exportResult, { chrome: 0, layer: false });

    const page = await localPage(t, browser);
    const quietPaths = await page.evaluate(
      async (commentsConfig, schema) => {
        const beforePanel = await window.protoComments.init({
          config: commentsConfig,
          schema,
          store: {},
        });
        window.protoTools.init({ comments: true, noActions: true });
        const missing = await window.protoComments.init({
          fetchConfig: async () => ({ ok: false, status: 404 }),
        });
        const overview = await window.protoComments.init({
          config: commentsConfig,
          overview: true,
          schema,
          store: {},
        });
        return {
          beforePanel: Boolean(beforePanel),
          commentControls: document.querySelectorAll('.pt-comments-controls').length,
          missing: Boolean(missing),
          overview: Boolean(overview),
          standalone: document.querySelectorAll('.proto-comments-tools').length,
        };
      },
      config(),
      SCHEMA
    );
    assert.deepEqual(quietPaths, {
      beforePanel: false,
      commentControls: 0,
      missing: false,
      overview: true,
      standalone: 0,
    });
  }
);
