'use strict';

/**
 * `templates/proto-tools.js` used to build `pt-sheet` toggles that lazily
 * fetched `changelog.json` / `usecases.built.json` and re-rendered them
 * *inside* the panel — a cramped second rendering of content that already has
 * a dedicated page, whose own affordances (discussion, thumbnails, grouping)
 * were unreachable from the panel (IMPL-6, `…-1400.md#OP-04`).
 *
 * The fix replaces the in-panel fetch-and-render sheets with plain links to
 * the review page built for each — `changelog.html`, `usecases.html`,
 * `comments.html` — carrying the reviewer's current demo state across the
 * hop via `withCarryQS`. The in-panel renderers (`addContentSheet`,
 * `renderChangelog`, `renderUsecases`, `renderStateDocs`, `sheetMessage`,
 * `sheetConfig`, and the now-unused `makeEl`) were removed rather than kept
 * alongside the new links: nothing else in this repository referenced them,
 * and keeping a fetch-and-render path that a navigating panel can never
 * reach would be dead code carrying its own maintenance cost. This file
 * proves that decision by asserting there is no `fetch` call and no
 * `pt-sheet` markup left in the built panel.
 *
 * The script is run here against the real template file via a minimal `vm`
 * DOM stub — the same shape `tools/test/quality/executable-quality.test.js`
 * already uses for this file — so a change to the template is a change to
 * the subject under test.
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const PROTO_TOOLS_PATH = path.resolve(__dirname, '..', '..', '..', 'templates', 'proto-tools.js');

function stubElement() {
  const selectors = new Map();
  const el = {
    className: '',
    classList: { toggle() {}, contains: () => false },
    dataset: {},
    innerHTML: '',
    children: [],
    parentElement: null,
    appendChild(child) {
      child.parentElement = el;
      el.children.push(child);
      return child;
    },
    getBoundingClientRect: () => ({ bottom: 80, height: 60, left: 10, right: 210, top: 20, width: 200 }),
    querySelector(selector) {
      if (!selectors.has(selector)) selectors.set(selector, stubElement());
      return selectors.get(selector);
    },
    querySelectorAll: () => [],
    remove() {
      if (el.parentElement) el.parentElement.removeChild(el);
    },
    removeChild(child) {
      const index = el.children.indexOf(child);
      if (index >= 0) el.children.splice(index, 1);
      child.parentElement = null;
    },
    setAttribute() {},
  };
  return el;
}

// `document.createElement` must hand back a *fresh* stub on every call — the
// panel calls it once for its own `box` — while `document.body` stays the
// single shared node so the test can find what got appended to it.
function loadProtoTools({ search = '', protocol = 'https:', store = {}, fetchSpy } = {}) {
  const body = stubElement();
  const document = {
    body,
    createElement: () => stubElement(),
    querySelector: () => null,
    querySelectorAll: () => [],
  };
  const localStorage = {
    getItem: key => (Object.prototype.hasOwnProperty.call(store, key) ? store[key] : null),
    setItem: (key, value) => {
      store[key] = value;
    },
  };
  const location = { href: `${protocol}//example.test/prototype/index.html${search}`, protocol, search };
  const context = { URLSearchParams, console, document, localStorage, location, window: {} };
  if (fetchSpy) context.fetch = fetchSpy;
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(PROTO_TOOLS_PATH, 'utf8'), context, { filename: PROTO_TOOLS_PATH });
  return { body, protoTools: context.window.protoTools };
}

test('the panel links to the three review pages, carrying a non-default demo state', () => {
  const { body, protoTools } = loadProtoTools({ search: '?density=b' });
  protoTools.init({
    carry: ['density'],
    changelog: true,
    usecases: true,
    comments: true,
    switches: [
      {
        key: 'density',
        label: 'Card view',
        default: 'a',
        options: [
          ['a', 'Detailed'],
          ['b', 'Compact'],
        ],
      },
    ],
  });

  const box = body.children[0];
  assert.ok(box, 'the panel was built');
  // 'b' is not the switch's own default ('a') — the URL is what makes the
  // demo state non-default, and it is what a real reviewer's click sets.
  assert.match(box.innerHTML, /<a class="pt-b" href="changelog\.html\?density=b">Changelog<\/a>/);
  assert.match(box.innerHTML, /<a class="pt-b" href="usecases\.html\?density=b">Use cases<\/a>/);
  assert.match(box.innerHTML, /<a class="pt-b" href="comments\.html\?density=b">Comments<\/a>/);
});

test('review-page links are opt-in — a call that names none of them builds no review-pages row', () => {
  const { body, protoTools } = loadProtoTools();
  protoTools.init({});

  const box = body.children[0];
  assert.ok(box, 'the panel was still built');
  assert.ok(!box.innerHTML.includes('pt-pages'), 'no review-pages row without opt-in config');
});

test('a string config overrides the href, an object config overrides the label', () => {
  const { body, protoTools } = loadProtoTools();
  protoTools.init({ changelog: 'release-notes.html', usecases: { label: 'Scenarios' } });

  const box = body.children[0];
  assert.match(box.innerHTML, /<a class="pt-b" href="release-notes\.html">Changelog<\/a>/);
  assert.match(box.innerHTML, /<a class="pt-b" href="usecases\.html">Scenarios<\/a>/);
});

test('a caller-supplied href already carrying nopanel=1 does not carry it across the hop', () => {
  const { body, protoTools } = loadProtoTools({ search: '?q=shoes' });
  protoTools.init({ carry: ['q'], changelog: 'changelog.html?nopanel=1' });

  const box = body.children[0];
  // withoutQueryParam strips the stale export flag before withCarryQS adds
  // the reviewer's own carried state — bypassing it would let a deep link
  // generated at capture time silently reopen the panel-less export mode.
  assert.match(box.innerHTML, /<a class="pt-b" href="changelog\.html\?q=shoes">Changelog<\/a>/);
  assert.ok(!box.innerHTML.includes('nopanel'), 'nopanel=1 must not survive onto a panel-built link');
});

test('?nopanel=1 returns before the panel — and any review-page link — is built', () => {
  const { body, protoTools } = loadProtoTools({ search: '?nopanel=1' });
  protoTools.init({ changelog: true, usecases: true, comments: true });

  assert.equal(body.children.length, 0, 'export mode appends no panel element at all');
});

test('a page opened from file:// still builds the review-page links, and nothing fetches', () => {
  let fetchCalled = false;
  const { body, protoTools } = loadProtoTools({
    protocol: 'file:',
    fetchSpy: () => {
      fetchCalled = true;
      return Promise.reject(new Error('proto-tools.js must not call fetch to build a navigation link'));
    },
  });
  protoTools.init({ changelog: true });

  const box = body.children[0];
  assert.ok(box, 'the panel was still built under file://');
  assert.match(box.innerHTML, /<a class="pt-b" href="changelog\.html">Changelog<\/a>/);
  assert.equal(fetchCalled, false, 'a plain navigation link needs no fetch, on file:// or anywhere else');
});

test('the review-page entries are plain links, not in-panel sheet toggles', () => {
  const { body, protoTools } = loadProtoTools();
  protoTools.init({ changelog: true, usecases: true, comments: true });

  const box = body.children[0];
  // The in-panel renderers (addContentSheet, renderChangelog, renderUsecases,
  // renderStateDocs, sheetMessage) were removed, not kept beside the new
  // links — this is the other half of that decision: no sheet markup, no
  // toggle button, no aria-expanded/aria-controls wiring, is built at all.
  assert.ok(!box.innerHTML.includes('pt-sheet'), 'no in-panel sheet markup remains');
  assert.ok(!box.innerHTML.includes('aria-expanded'), 'no toggle wiring remains');
});

test('the closed reviewer-control capability exposes only fixed controls after normal panel init', () => {
  const { body, protoTools } = loadProtoTools();
  const calls = [];
  const callbacks = {
    add: () => calls.push('add'),
    loadOlder: () => calls.push('loadOlder'),
    showResolved: checked => calls.push(`showResolved:${checked}`),
    signIn: () => calls.push('signIn'),
  };

  assert.throws(
    () => protoTools.mountReviewerControls('arbitrary', callbacks),
    error => error.code === 'REVIEWER_CONTROLS_UNKNOWN'
  );
  assert.throws(
    () => protoTools.mountReviewerControls('comments', callbacks),
    error => error.code === 'REVIEWER_CONTROLS_PANEL_REQUIRED'
  );
  protoTools.init({ comments: true });
  assert.throws(
    () => protoTools.mountReviewerControls('comments', { ...callbacks, html: '<button>Injected</button>' }),
    error => error.code === 'REVIEWER_CONTROLS_CALLBACKS_INVALID'
  );

  const capability = protoTools.mountReviewerControls('comments', callbacks);
  const panel = body.children[0];
  const root = panel.children[0];
  const signIn = root.querySelector('.pc-signin');
  const add = root.querySelector('.pc-add');
  const loadOlder = root.querySelector('.pc-more');
  const resolved = root.querySelector('.pc-filter input');
  signIn.onclick();
  add.onclick();
  loadOlder.onclick();
  resolved.onchange({ target: { checked: true } });
  assert.deepEqual(calls, ['signIn', 'add', 'loadOlder', 'showResolved:true']);
  assert.deepEqual(Object.keys(capability).sort(), ['bounds', 'destroy', 'setLoadOlderVisible', 'setSignedIn']);
  assert.equal(Object.isFrozen(capability), true);
  assert.equal('root' in capability, false);
  assert.deepEqual({ ...capability.bounds() }, { bottom: 80, height: 60, left: 10, right: 210, top: 20, width: 200 });

  capability.setSignedIn(true);
  capability.setLoadOlderVisible(true);
  assert.equal(signIn.hidden, true);
  assert.equal(add.disabled, false);
  assert.equal(loadOlder.hidden, false);

  const replacement = protoTools.mountReviewerControls('comments', callbacks);
  assert.equal(panel.children.length, 1, 'a replacement destroys the previous controls');
  replacement.destroy();
  assert.equal(panel.children.length, 0);
});
