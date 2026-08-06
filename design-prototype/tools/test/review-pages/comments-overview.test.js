'use strict';

/**
 * `templates/comments.html` ships executable code and nothing in this
 * repository loads it, so its script is run here against the real
 * `templates/proto-comments.js` and a document shim just large enough for the
 * page's own rendering. The script is taken from the file rather than copied,
 * so a change to the template is a change to the subject under test.
 *
 * What is pinned: the row link stays on the reviewer's own origin, and the
 * history patch the detail fetch installs survives two overlapping batches.
 * Both were reproduced defects, and both are invisible to a structural check —
 * the first because `shareLink` and `deepLink` differ only at run time, the
 * second because the naive save/restore pair reads as correct.
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const TEMPLATES = path.resolve(__dirname, '..', '..', '..', 'templates');
const LAYER_PATH = path.join(TEMPLATES, 'proto-comments.js');
const PAGE_PATH = path.join(TEMPLATES, 'comments.html');
const REVIEWER_ORIGIN = 'https://proto.example.test';
const PUBLISHED = 'https://published.example.test/p/index.html';
const PAGE_IDS = [
  'cm-groups',
  'cm-toolbar',
  'cm-count',
  'cm-loading',
  'cm-empty',
  'cm-error',
  'cm-signedout',
  'cm-unconfigured',
  'cm-signin',
];

class FakeNode {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.className = '';
    this.style = {};
    this.hidden = false;
    this.textContent = '';
  }
  appendChild(child) {
    this.children.push(child);
    return child;
  }
  replaceChildren(...nodes) {
    this.children = nodes;
  }
  querySelectorAll() {
    return [];
  }
  descendants() {
    return this.children.flatMap(child => (child instanceof FakeNode ? [child, ...child.descendants()] : [child]));
  }
}

// The page's inline script, taken from the template itself.
function pageScript() {
  const blocks = [...fs.readFileSync(PAGE_PATH, 'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)];
  const body = blocks.map(block => block[1]).find(source => source.includes("'use strict'"));
  assert.ok(body, 'templates/comments.html still carries its inline script');
  return body;
}

// `groupKey` reads only its own parameter — no closure over the page's other
// locals — so it can be pulled out of the loaded script text and exercised
// directly, the same discipline `pageScript()` already applies to the whole
// inline script: taken from the file, never re-implemented here. The body has
// no nested braces, so matching up to the first `}` is exact, not a guess.
function loadGroupKey() {
  const source = pageScript();
  const match = source.match(/function groupKey\(thread\) \{[^}]*\}/);
  assert.ok(match, 'templates/comments.html still defines groupKey the same way');
  return new Function(`return (${match[0]});`)();
}

function loadLayer(options) {
  const location = {
    assign() {},
    hash: '',
    href: `${REVIEWER_ORIGIN}/proto/comments.html`,
    pathname: '/proto/comments.html',
    protocol: 'https:',
    search: '',
  };
  const browser = { __PROTO_COMMENTS_TESTING__: true, console: { error() {}, info() {} } };
  browser.location = location;
  vm.runInNewContext(
    fs.readFileSync(LAYER_PATH, 'utf8'),
    {
      URL,
      URLSearchParams,
      document: { querySelector: () => null, querySelectorAll: () => [] },
      history: { replaceState() {} },
      location,
      setTimeout,
      window: browser,
    },
    { filename: LAYER_PATH }
  );
  return new browser.protoComments.__test.CommentLayer(
    { prototypeId: 'overview-test', prototypeUrl: PUBLISHED },
    options
  );
}

// Runs the page script with `protoComments.init` already resolved to `layer`,
// which is the documented seam: the page reads one store through one layer.
async function runPage(layer) {
  const elements = new Map(PAGE_IDS.map(id => [id, new FakeNode('p')]));
  const document = {
    createElement: tag => new FakeNode(tag),
    createTextNode: value => String(value),
    getElementById: id => elements.get(id),
    querySelectorAll: () => [],
  };
  const nativeReplaceState = function replaceState() {};
  const history = { replaceState: nativeReplaceState };
  const location = { hash: '', href: `${REVIEWER_ORIGIN}/proto/comments.html`, protocol: 'https:' };
  const protoComments = { init: () => Promise.resolve(layer) };
  const window = { console: { error() {} }, protoComments };
  vm.runInNewContext(
    pageScript(),
    // `protoComments` is a global the layer script installs on window; the page
    // reads it both ways, so the shim has to offer it both ways too.
    { document, history, location, protoComments, window },
    { filename: PAGE_PATH }
  );
  // Let the resolved init() promise reach wire().
  await Promise.resolve();
  await Promise.resolve();
  return { elements, history, nativeReplaceState };
}

function thread(id, page) {
  return {
    anchor: { label: `Comment ${id}`, lang: 'en', page, state: {}, viewport: 'desktop' },
    createdAt: '2026-08-06T07:00:00.000Z',
    createdBy: { name: 'Reviewer' },
    id,
    status: 'open',
  };
}

test('an overview row links to the pin on the origin the reviewer is reading from', async () => {
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.openThread = () => Promise.resolve();
  const page = await runPage(layer);

  layer.setThreads([thread('t1', 'listing.html')]);
  const links = page.elements
    .get('cm-groups')
    .descendants()
    .filter(node => node instanceof FakeNode && node.tag === 'a');
  assert.equal(links.length, 1, 'the thread rendered a link');
  // The configured prototypeUrl is a different origin on purpose: built from
  // shareLink this href was `https://published.example.test/p/listing.html`,
  // walking a reviewer off their own copy on every row.
  assert.equal(links[0].href, `${REVIEWER_ORIGIN}/proto/listing.html?lang=en&viewport=desktop#c=t1`);
  assert.ok(!links[0].href.startsWith('https://published.example.test'), 'not the configured site');
});

test('overlapping detail batches leave history.replaceState native', async () => {
  const settle = {};
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.openThread = target =>
    new Promise(resolve => {
      settle[target.id] = resolve;
    });
  const page = await runPage(layer);

  // Batch one, then batch two while one is still in flight — the initial
  // delivery and the first subscription update arrive exactly like this.
  layer.setThreads([thread('t1', 'listing.html')]);
  assert.notEqual(page.history.replaceState, page.nativeReplaceState, 'patched while a batch is open');
  layer.setThreads([thread('t2', 'checkout.html')], true);

  settle.t1();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.notEqual(page.history.replaceState, page.nativeReplaceState, 'still patched — one batch remains');

  settle.t2();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(
    page.history.replaceState,
    page.nativeReplaceState,
    'a per-batch save/restore pair made the second batch capture the stub and install it for good'
  );
});

test('a thread whose detail fetch fails is fetched again on the next delivery', async () => {
  const attempts = [];
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.openThread = target => {
    attempts.push(target.id);
    return Promise.reject(new Error('permission-denied'));
  };
  const page = await runPage(layer);

  layer.setThreads([thread('t1', 'listing.html')]);
  await new Promise(resolve => setTimeout(resolve, 0));
  layer.setThreads([thread('t1', 'listing.html')], true);
  await new Promise(resolve => setTimeout(resolve, 0));

  assert.deepEqual(attempts, ['t1', 't1'], 'the in-flight marker was released on failure');
  assert.equal(page.history.replaceState, page.nativeReplaceState, 'and the history patch still unwound');
});

test('a populated overview renders more than zero of the card class the page actually uses', async () => {
  // The card class is `rp-card` — `.cm-thread` matches nothing in this page,
  // so a bullet that only checks "every `.cm-thread a` is same-origin" passes
  // hardest when the page renders no cards at all. This test pins the real
  // class name and requires the queried set to be non-empty before it will
  // let the same-origin check count as having proven anything.
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.openThread = () => Promise.resolve();
  const page = await runPage(layer);

  layer.setThreads([thread('t1', 'listing.html'), thread('t2', 'checkout.html')]);

  const cards = page.elements
    .get('cm-groups')
    .descendants()
    .filter(node => node instanceof FakeNode && node.className === 'rp-card');
  assert.ok(cards.length > 0, 'the populated overview renders at least one .rp-card');
  assert.equal(cards.length, 2, 'one card per thread');

  const links = cards
    .flatMap(card => card.descendants())
    .filter(node => node instanceof FakeNode && node.tag === 'a' && node.href);
  assert.ok(links.length > 0, 'at least one card rendered an openable row link');
  for (const link of links) {
    assert.ok(link.href.startsWith(`${REVIEWER_ORIGIN}/`), `row link ${link.href} stays on the reviewer's own origin`);
  }
});

test('a thread with no openable pin renders the sentence instead of a link', async () => {
  // deepLink never throws — an anchor it cannot resolve falls back to the page
  // being viewed, which on the overview is the overview. The old catch block
  // therefore had no input at all, while every one of these three rows got a
  // live-looking link back to this very page.
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.openThread = () => Promise.resolve();
  const page = await runPage(layer);

  layer.setThreads([
    thread('t1', 'listing.html'),
    thread('t2', undefined),
    thread('t3', 'https://evil.example/steal.html'),
    thread('t4', 'comments.html'),
  ]);

  const rows = new Map();
  for (const node of page.elements.get('cm-groups').descendants()) {
    if (!(node instanceof FakeNode) || node.className !== 'rp-links') continue;
    const anchor = node.children.find(child => child instanceof FakeNode && child.tag === 'a');
    const note = node.children.find(child => child instanceof FakeNode && child.tag === 'span');
    rows.set(anchor ? anchor.href : note.textContent, Boolean(anchor));
  }

  const linked = [...rows].filter(([, isLink]) => isLink).map(([href]) => href);
  const unlinked = [...rows].filter(([, isLink]) => !isLink).map(([text]) => text);
  assert.deepEqual(linked, [`${REVIEWER_ORIGIN}/proto/listing.html?lang=en&viewport=desktop#c=t1`]);
  assert.equal(unlinked.length, 1, 'the three unopenable rows share one sentence');
  assert.match(unlinked[0], /^No pin to open/);
  assert.equal(rows.size, 2, 'four threads, one link and one sentence — no link back to this page');
});

test('a truthy non-string page is coerced to a string for grouping and sorting', async () => {
  // A thread with anchor.page as a number, boolean, array, or object would throw
  // TypeError when order.sort() called localeCompare on it. The coercion makes
  // the sort safe and groups threads with non-string pages by their stringified
  // value, not as separate groups keyed by the raw value.
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.openThread = () => Promise.resolve();
  const page = await runPage(layer);

  layer.setThreads([
    thread('t1', 'listing.html'),
    thread('t2', 123), // number page
    thread('t3', true), // boolean page
  ]);

  const cards = page.elements
    .get('cm-groups')
    .descendants()
    .filter(node => node instanceof FakeNode && node.className === 'rp-card');
  assert.equal(cards.length, 3, 'three threads render three cards — the non-string page did not crash the sort');

  // Verify falsy values still group under 'Unknown page'
  layer.setThreads([
    thread('t4', 'listing.html'),
    thread('t5', 0), // falsy number
    thread('t6', false), // falsy boolean
    thread('t7', null), // null (coerced via || 'Unknown page')
  ]);

  const cardsAfter = page.elements
    .get('cm-groups')
    .descendants()
    .filter(node => node instanceof FakeNode && node.className === 'rp-card');
  assert.equal(cardsAfter.length, 4, 'four threads render four cards');

  // Check group headings to verify grouping
  const headings = page.elements
    .get('cm-groups')
    .descendants()
    .filter(node => node instanceof FakeNode && node.tag === 'h2')
    .map(h => h.textContent);
  const hasListing = headings.includes('listing.html');
  const hasUnknown = headings.includes('Unknown page');
  assert.ok(hasListing, 'threads grouped by valid page name');
  assert.ok(hasUnknown, 'falsy pages grouped under Unknown page');
});

test('groupKey coerces every input to a string', () => {
  // Direct unit coverage of groupKey in isolation. The page-level tests above
  // only prove render() does not crash and that falsy inputs still land on
  // 'Unknown page' — nothing pins the function's own return type across the
  // input space the card names, so a future edit that returns a non-string
  // for one of these (e.g. an early `return page` before the coercion) would
  // pass every other test here and still reintroduce the localeCompare crash.
  const groupKey = loadGroupKey();
  const cases = [
    [undefined, 'Unknown page'],
    [null, 'Unknown page'],
    ['', 'Unknown page'],
    [0, 'Unknown page'],
    [false, 'Unknown page'],
    ['listing.html', 'listing.html'],
    [123, '123'],
    [true, 'true'],
    [{}, '[object Object]'],
    [['a'], 'a'],
  ];
  for (const [page, expected] of cases) {
    const result = groupKey({ anchor: { page } });
    assert.equal(typeof result, 'string', `groupKey(${String(page)}) must return a string, got ${typeof result}`);
    assert.equal(result, expected, `groupKey(${String(page)})`);
  }
});

test('a Symbol page does not throw — the String() coercion is total, not partial', () => {
  // Decision, stated: the coercion IS total for values the Firestore SDK can
  // return for a document field. A Symbol is truthy, so it survives the
  // `|| 'Unknown page'` fallback and reaches String(page). Implicit coercion of
  // a Symbol (template literals, `+`) throws TypeError, but String() called as
  // a function is the documented spec exception (SymbolDescriptiveString,
  // ECMA-262 21.1.1.1) and does not throw. Values that cannot reach the
  // function — Object.create(null) and objects whose toString throws — would
  // crash the render, but the Firestore SDK does not return those.
  const groupKey = loadGroupKey();
  const page = Symbol('malformed');
  let result;
  assert.doesNotThrow(() => {
    result = groupKey({ anchor: { page } });
  });
  assert.equal(result, 'Symbol(malformed)');
});

test('a non-string page that stringifies onto an existing group joins that group, not a second one', async () => {
  // This documents the intended behaviour: ['listing.html'] stringifies to
  // 'listing.html' via Array#toString — the exact collision the card names as
  // intended. When two threads share the same stringified page value, they
  // render under a single heading with both cards grouped together, not in
  // separate, differently-keyed headings that happen to render the same text.
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.openThread = () => Promise.resolve();
  const page = await runPage(layer);

  layer.setThreads([thread('t1', 'listing.html'), thread('t2', ['listing.html'])]);

  const groupsEl = page.elements.get('cm-groups');
  const headings = groupsEl
    .descendants()
    .filter(node => node instanceof FakeNode && node.tag === 'h2')
    .map(h => h.textContent);
  assert.deepEqual(headings, ['listing.html'], 'one heading, not two — the collision merged into the existing group');

  const cards = groupsEl.descendants().filter(node => node instanceof FakeNode && node.className === 'rp-card');
  assert.equal(cards.length, 2, 'both threads render, inside the single group');
});
