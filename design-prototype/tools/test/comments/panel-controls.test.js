'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const test = require('node:test');
const puppeteer = require('puppeteer-core');

const TEMPLATES = path.resolve(__dirname, '..', '..', '..', 'templates');
const TOOLS_SOURCE = fs.readFileSync(path.join(TEMPLATES, 'proto-tools.js'), 'utf8');
const COMMENTS_SOURCE = fs.readFileSync(path.join(TEMPLATES, 'proto-comments.js'), 'utf8');
const TOOLS_CSS = fs.readFileSync(path.join(TEMPLATES, 'proto-tools.css'), 'utf8');
const COMMENTS_CSS = fs.readFileSync(path.join(TEMPLATES, 'proto-comments.css'), 'utf8');
const SCHEMA = JSON.parse(fs.readFileSync(path.join(TEMPLATES, 'comments.config.schema.json'), 'utf8'));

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

async function localPage(t, browser, search = '') {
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
  await page.addScriptTag({ content: COMMENTS_SOURCE });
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

test('real templates keep all screen controls in one panel and clear mobile overlay geometry', async t => {
  const executablePath = chromeExecutable();
  if (!executablePath) return t.skip('Chrome/Chromium is required for the real-template geometry proof.');
  const browser = await puppeteer.launch({ executablePath, headless: true, args: ['--no-sandbox'] });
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
});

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

test('export, missing configuration, overview, and pre-panel init create no fallback comment chrome', async t => {
  const executablePath = chromeExecutable();
  if (!executablePath) return t.skip('Chrome/Chromium is required for the real-template integration proof.');
  const browser = await puppeteer.launch({ executablePath, headless: true, args: ['--no-sandbox'] });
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
});
