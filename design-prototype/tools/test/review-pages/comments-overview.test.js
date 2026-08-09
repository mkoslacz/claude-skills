'use strict';

/**
 * `templates/comments.html` ships executable code and nothing in this
 * repository loads it, so its script is run here against the real
 * `templates/proto-comments.js`, the real `templates/proto-discussion.js` and
 * a document shim just large enough for the page's own rendering. The script
 * is taken from the file rather than copied, so a change to the template is a
 * change to the subject under test.
 *
 * What is pinned: the row link stays on the reviewer's own origin; a thread
 * needing its body reads it through `loadDetail`, which carries no navigation
 * and touches no history, so overlapping batches need nothing saved and
 * nothing restored; and a row's discussion anchor (`data-c`) comes from the
 * thread's own id, never from where it lands in a delivery — a positional
 * anchor would drift onto a different thread the moment the store's order
 * shifts. All three were reproduced defects, and none is visible to a
 * structural check — the first because `shareLink` and `deepLink` differ only
 * at run time, the second because the old save/restore pair read as correct,
 * the third because a single, stable delivery never exercises a reorder.
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const TEMPLATES = path.resolve(__dirname, '..', '..', '..', 'templates');
const LAYER_PATH = path.join(TEMPLATES, 'proto-comments.js');
const DISCUSSION_PATH = path.join(TEMPLATES, 'proto-discussion.js');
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
    this.parent = null;
    this.className = '';
    this.attributes = {};
    // protoDiscussion.js toggles `.pd-empty` through classList rather than
    // className — the same shim shape `inline-discussion.test.js` already
    // uses for the same module.
    this.classList = {
      toggle: (name, on) => {
        this.attributes['class-' + name] = Boolean(on);
      },
    };
    this.style = {};
    this.hidden = false;
    this.textContent = '';
  }
  appendChild(child) {
    if (child instanceof FakeNode) child.parent = this;
    this.children.push(child);
    return child;
  }
  replaceChildren(...nodes) {
    this.children = nodes;
  }
  remove() {
    if (this.parent) this.parent.children = this.parent.children.filter(node => node !== this);
  }
  setAttribute(name, value) {
    this.attributes[name] = String(value);
  }
  getAttribute(name) {
    return Object.prototype.hasOwnProperty.call(this.attributes, name) ? this.attributes[name] : null;
  }
  hasAttribute(name) {
    return Object.prototype.hasOwnProperty.call(this.attributes, name);
  }
  // selectorFor() falls back to the nearest `[data-c]` ancestor for an
  // element with no identity of its own; every element this page ever mounts
  // discussion on carries data-c directly, so this only has to be correct,
  // not exercised.
  closest(selector) {
    if (selector === '[data-c]' && this.hasAttribute('data-c')) return this;
    return this.parent ? this.parent.closest(selector) : null;
  }
  getBoundingClientRect() {
    return { height: 100, left: 0, top: 0, width: 200 };
  }
  querySelector(selector) {
    const wanted = selector.replace('.', '');
    return (
      this.descendants().find(
        node => node instanceof FakeNode && String(node.className).split(/\s+/).includes(wanted)
      ) || null
    );
  }
  // proto-discussion.js mounts against `root.querySelectorAll('[data-c]')`;
  // comments.html passes `#cm-groups` as that root, so the FakeNode standing
  // in for it has to answer the one selector the module ever asks for.
  querySelectorAll(selector) {
    if (selector === '[data-c]') {
      return this.descendants().filter(node => node instanceof FakeNode && node.hasAttribute('data-c'));
    }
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
// proto-discussion.js is run for real too, into the same document shim, so a
// discussion section mounted here is the real module's own DOM, not a stand-in.
async function runPage(layer) {
  const elements = new Map(PAGE_IDS.map(id => [id, new FakeNode('p')]));
  const document = {
    body: { dataset: {} },
    createElement: tag => new FakeNode(tag),
    createTextNode: value => String(value),
    getElementById: id => elements.get(id),
    querySelectorAll: () => [],
  };
  const nativeReplaceState = function replaceState() {};
  const history = { replaceState: nativeReplaceState };
  const location = { hash: '', href: `${REVIEWER_ORIGIN}/proto/comments.html`, protocol: 'https:' };
  const protoComments = { init: () => Promise.resolve(layer) };
  const window = { console: { error() {} }, document, protoComments };
  // proto-discussion.js reads `global.document` once, at module load, where
  // `global` is the `window` it is invoked with — so it has to see the same
  // shim the page script itself renders into, not a separate one.
  vm.runInNewContext(fs.readFileSync(DISCUSSION_PATH, 'utf8'), { window }, { filename: DISCUSSION_PATH });
  const protoDiscussion = window.protoDiscussion;
  vm.runInNewContext(
    pageScript(),
    // `protoComments`/`protoDiscussion` are globals the layer/module scripts
    // install on window; the page reads them both ways, so the shim offers
    // them both ways too.
    { document, history, location, protoComments, protoDiscussion, window },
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

test('comments.html remains an overview-only page with no panel or sheet client', () => {
  const source = fs.readFileSync(PAGE_PATH, 'utf8');
  assert.match(source, /protoComments\.init\(\{ overview: true \}\)/);
  assert.doesNotMatch(source, /protoTools\.init|proto-tools\.js|pt-sheet/);
  assert.equal(
    (source.match(/<script\s+src="proto-comments\.js"/g) || []).length,
    1,
    'the overview uses the one shared comment layer'
  );
});

test('a delivered thread has its detail fetched through loadDetail, and history.replaceState is never touched', async () => {
  // loadDetail is the fetch without the navigation, the scroll or the
  // popover — CommentLayer.openThread carries all three, written for a pin on
  // the page it belongs to, none of which this overview wants. The old
  // stub-and-restore machinery existed only to neutralise behaviour loadDetail
  // does not have; this pins that it is gone, not merely that it unwinds.
  const requested = [];
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.openThread = () => {
    throw new Error('the overview must read through loadDetail, never openThread');
  };
  layer.loadDetail = target => {
    requested.push(target.id);
    return Promise.resolve(Object.assign({}, target, { messages: [] }));
  };
  const page = await runPage(layer);

  // Batch one, then batch two while one is still in flight — the initial
  // delivery and the first subscription update arrive exactly like this.
  layer.setThreads([thread('t1', 'listing.html')]);
  assert.equal(page.history.replaceState, page.nativeReplaceState, 'never patched — loadDetail carries no navigation');
  layer.setThreads([thread('t2', 'checkout.html')], true);
  await new Promise(resolve => setTimeout(resolve, 0));

  assert.deepEqual(requested.sort(), ['t1', 't2'], 'both overlapping rows were hydrated through loadDetail');
  assert.equal(page.history.replaceState, page.nativeReplaceState, 'still native — there was never anything to unwind');
});

test('a thread whose detail fetch fails is fetched again on the next delivery', async () => {
  const attempts = [];
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  layer.loadDetail = target => {
    attempts.push(target.id);
    return Promise.reject(new Error('permission-denied'));
  };
  const page = await runPage(layer);

  layer.setThreads([thread('t1', 'listing.html')]);
  await new Promise(resolve => setTimeout(resolve, 0));
  layer.setThreads([thread('t1', 'listing.html')], true);
  await new Promise(resolve => setTimeout(resolve, 0));

  assert.deepEqual(
    attempts,
    ['t1', 't1'],
    'the in-flight marker was released on failure, so the next delivery retries'
  );
  assert.equal(page.history.replaceState, page.nativeReplaceState, 'and history was never touched to begin with');
});

test('a populated overview renders more than zero of the card class the page actually uses', async () => {
  // The card class is `rp-card` — `.cm-thread` matches nothing in this page,
  // so a bullet that only checks "every `.cm-thread a` is same-origin" passes
  // hardest when the page renders no cards at all. This test pins the real
  // class name and requires the queried set to be non-empty before it will
  // let the same-origin check count as having proven anything.
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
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

test('a row carries its own thread id as data-c, and a remark anchored to it renders in its discussion section', async () => {
  // The third caller of proto-discussion, after changelog.html and
  // usecases.html. threadsAt() matches on anchor.selector *and* anchor.page
  // together, so a discussion mounted on a row here only ever surfaces a
  // remark anchored to comments.html itself through that row's own data-c —
  // never the pinned thread's own reply chain, which lives on its origin page
  // and stays reachable through "Open the pin".
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  const page = await runPage(layer);

  const pinned = thread('t1', 'listing.html');
  const remark = thread('remark-1', 'comments.html');
  remark.anchor.selector = '[data-c="th-t1"]';
  remark.messages = [
    { author: { name: 'Anna' }, body: 'Still valid after the redesign?', createdAt: '2026-08-06T08:00:00.000Z' },
  ];

  layer.setThreads([pinned, remark]);

  const groupsEl = page.elements.get('cm-groups');
  const card = groupsEl.descendants().find(node => node instanceof FakeNode && node.getAttribute('data-c') === 'th-t1');
  assert.ok(card, "the pinned thread's own row carries its id as data-c");

  const discussionBodies = card
    .descendants()
    .filter(node => node instanceof FakeNode && node.className === 'pd-body')
    .map(node => node.textContent);
  assert.deepEqual(
    discussionBodies,
    ['Still valid after the redesign?'],
    "the remark anchored to this row's data-c shows up in its discussion section"
  );

  // The remark is itself a real thread, so it also lists as its own row —
  // and its own row must not fall into its own discussion section: its
  // stored anchor.selector points at t1's card, not at its own.
  const remarkCard = groupsEl
    .descendants()
    .find(node => node instanceof FakeNode && node.getAttribute('data-c') === 'th-remark-1');
  assert.ok(remarkCard, 'the remark renders its own row too');
  const remarkOwnDiscussion = remarkCard
    .descendants()
    .filter(node => node instanceof FakeNode && node.className === 'pd-body');
  assert.equal(remarkOwnDiscussion.length, 0, 'a remark does not discuss itself');
});

test("data-c on a row comes from the thread's own id, not from where it lands in a delivery", async () => {
  // The exact failure the card names: this page's rows are regenerated on
  // every delivery, and a row identified by its rendered position rather than
  // its data drifts onto a different thread the moment the store's order
  // shifts. Two deliveries here shift thread `a` from first place to second;
  // a positional data-c ('th-' + index) would silently reassign 'th-0' from a
  // to c, detaching any remark already anchored to a's row.
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'u1' } });
  const page = await runPage(layer);
  const groupsEl = page.elements.get('cm-groups');
  const cardsByPosition = () =>
    groupsEl.descendants().filter(node => node instanceof FakeNode && node.className === 'rp-card');

  const a = thread('a', 'listing.html');
  a.createdAt = '2026-08-06T07:00:00.000Z';
  const b = thread('b', 'listing.html');
  b.createdAt = '2026-08-06T06:00:00.000Z';

  layer.setThreads([a, b]);
  let cards = cardsByPosition();
  assert.equal(cards[0].getAttribute('data-c'), 'th-a', 'a renders first (the later createdAt)');
  assert.equal(cards[1].getAttribute('data-c'), 'th-b', 'b renders second');

  const c = thread('c', 'listing.html');
  c.createdAt = '2026-08-06T08:00:00.000Z';
  layer.setThreads([c, a, b]);
  cards = cardsByPosition();
  assert.equal(cards[0].getAttribute('data-c'), 'th-c', 'c now renders first');
  assert.equal(cards[1].getAttribute('data-c'), 'th-a', 'a moved to second position...');
  assert.equal(cards[2].getAttribute('data-c'), 'th-b', '...and a still answers to its own id there, not to th-1');
});

test('the overview exposes deletion only to the resolved owner capability and relabels a retry', async () => {
  const deleted = [];
  const layer = loadLayer({ overview: true, store: {}, user: { uid: 'owner' } });
  layer.deleteThread = target => {
    deleted.push(target.id);
    return Promise.resolve(true);
  };
  const page = await runPage(layer);
  const groups = page.elements.get('cm-groups');

  layer.setThreads([thread('t1', 'listing.html')]);
  assert.equal(groups.querySelector('.rp-delete-thread'), null, 'a signed-in user is not implicitly an owner');

  layer.owner = true;
  layer.ownerResolved = true;
  layer.notifyCapabilities();
  let remove = groups.querySelector('.rp-delete-thread');
  assert.ok(remove, 'the exact owner capability redraws the overview with a delete action');
  assert.equal(remove.textContent, 'Delete thread');
  remove.onclick();
  await Promise.resolve();
  assert.deepEqual(deleted, ['t1'], 'the action delegates the whole thread to the layer exactly once');

  layer.setThreads([thread('t1', 'listing.html')]);
  layer.owner = false;
  layer.notifyCapabilities();
  assert.equal(groups.querySelector('.rp-delete-thread'), null, 'capability loss removes the action immediately');

  layer.owner = true;
  layer.setThreads([Object.assign(thread('t1', 'listing.html'), { status: 'deleting' })]);
  layer.notifyCapabilities();
  remove = groups.querySelector('.rp-delete-thread');
  assert.equal(remove.textContent, 'Retry deletion');
  assert.ok(groups.querySelector('.rp-delete-state'), 'an interrupted deletion is visibly read-only');
});
