'use strict';

/**
 * `templates/usecases.html` ships executable code and nothing in this
 * repository loads it, so its inline script is run here against a document
 * shim just large enough for the page's own rendering — the same discipline
 * `comments-overview.test.js` already applies to `comments.html`. The script
 * is taken from the file rather than copied, so a change to the template is a
 * change to the subject under test.
 *
 * What is pinned: every use case renders its capture behind a keyboard-
 * reachable trigger rather than always at full size (OP-02); the trigger
 * opens one shared, singleton overlay per page; the overlay is dismissible by
 * Escape, its own close button, or a backdrop click — never by a click on the
 * capture itself; focus returns to the trigger that opened it; the missing-
 * capture fallback still renders when every candidate 404s, with no trigger
 * left behind to click; `?nopanel=1` builds no overlay and no trigger at all;
 * and the overlay never sits between a click and a sibling discussion
 * control, because nothing here is wired through a delegated listener above
 * the trigger itself.
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const TEMPLATES = path.resolve(__dirname, '..', '..', '..', 'templates');
const PAGE_PATH = path.join(TEMPLATES, 'usecases.html');

// Tracks which fake node last received `.focus()`, the way `document.activeElement`
// would. Reset at the top of every `mountPage()` call so tests never leak state.
let activeElement = null;

class Node {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.parent = null;
    this.className = '';
    this.attributes = {};
    this.style = {};
    this.text = null;
    const self = this;
    this.classList = {
      add(name) {
        const tokens = new Set(self.classTokens());
        tokens.add(name);
        self.className = [...tokens].join(' ');
      },
      remove(name) {
        const tokens = new Set(self.classTokens());
        tokens.delete(name);
        self.className = [...tokens].join(' ');
      },
      contains(name) {
        return self.classTokens().includes(name);
      },
    };
  }
  classTokens() {
    return String(this.className || '')
      .split(/\s+/)
      .filter(Boolean);
  }
  appendChild(child) {
    child.parent = this;
    this.children.push(child);
    return child;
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
  get textContent() {
    return this.text != null ? this.text : this.children.map(child => child.textContent || '').join('');
  }
  set textContent(value) {
    this.text = String(value);
    this.children = [];
  }
  focus() {
    activeElement = this;
  }
  // Bubble-only, matching what this page actually uses: every listener here
  // is a direct `.on<type>` assignment, never `addEventListener`, and none of
  // them are attached above the trigger — see the "does not swallow" test.
  dispatchEvent(event) {
    event.target = event.target || this;
    let node = this;
    while (node) {
      const handler = node['on' + event.type];
      if (typeof handler === 'function') handler(event);
      if (event.__stopped) break;
      node = node.parent;
    }
    return event;
  }
}

function fireEvent(node, type, extra) {
  const event = Object.assign({ type }, extra);
  event.preventDefault = () => {
    event.defaultPrevented = true;
  };
  event.stopPropagation = () => {
    event.__stopped = true;
  };
  return node.dispatchEvent(event);
}

function findAll(root, predicate) {
  const out = [];
  (function walk(node) {
    for (const child of node.children) {
      if (predicate(child)) out.push(child);
      walk(child);
    }
  })(root);
  return out;
}

const hasClass = (node, name) => node.classTokens().includes(name);

// The page's inline script — the second `<script>` block, identified the same
// way `comments-overview.test.js` identifies `comments.html`'s.
function pageScript() {
  const blocks = [...fs.readFileSync(PAGE_PATH, 'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)];
  const body = blocks.map(block => block[1]).find(source => source.includes("'use strict'"));
  assert.ok(body, 'templates/usecases.html still carries its inline script');
  return body;
}

function usecase(overrides) {
  return Object.assign(
    {
      id: 'checkout',
      name: 'Checkout with a saved card',
      story: 'A returning shopper pays with a card on file.',
      rules: [],
      state: {},
      screens: [{ screen: 'checkout.html', deepLink: 'checkout.html' }],
    },
    overrides
  );
}

function payloadOf(usecases) {
  return { usecases, states: {} };
}

// Runs the page script against a document shim, exactly as a browser would
// run it against the real DOM: a fetch of `usecases.built.json` resolving to
// `payload`, then `render()`, then a `startComments()` that no-ops because no
// `window.protoComments` is supplied — that module is exercised on its own in
// `inline-discussion.test.js` and has nothing to do with this card.
async function mountPage(options) {
  const opts = options || {};
  activeElement = null;

  const listEl = new Node('div');
  const countEl = new Node('span');
  const statesEl = new Node('div');
  const contractEl = new Node('p');
  const documentElement = new Node('html');
  const body = new Node('body');
  const elements = { 'uc-contract': contractEl, 'uc-count': countEl, 'uc-list': listEl, 'uc-states': statesEl };

  const document = {
    body,
    documentElement,
    createElement: tag => new Node(tag),
    createTextNode: value => {
      const node = new Node('#text');
      node.textContent = value;
      return node;
    },
    getElementById: id => elements[id] || null,
  };

  const location = { protocol: 'https:', search: opts.search || '' };
  const payload = opts.payload || payloadOf([usecase()]);
  const fetchShim = () => Promise.resolve({ ok: true, json: () => Promise.resolve(payload) });
  const windowShim = { console: { error() {}, info() {} } };

  vm.runInNewContext(
    pageScript(),
    { URLSearchParams, document, fetch: fetchShim, location, window: windowShim },
    { filename: PAGE_PATH }
  );

  // Let the fetch → json → render → startComments → catch chain settle.
  for (let i = 0; i < 10; i += 1) await Promise.resolve();

  return { body, contractEl, countEl, documentElement, listEl, statesEl };
}

test('a full contract view rejects an empty declared set while a matching full projection renders', async () => {
  const canonicalId = 'USECASE-CHECKOUT';
  const contract = {
    contractId: 'PC-CHECKOUT',
    revision: '1.0.0',
    digest: 'sha256:' + 'a'.repeat(64),
  };
  const canonicalUsecase = usecase({ id: canonicalId, stableIds: [canonicalId] });
  const valid = await mountPage({
    payload: {
      contract,
      stableIds: { useCases: [canonicalId] },
      states: {},
      usecases: [canonicalUsecase],
      view: {
        scope: 'full',
        declaredUsecaseIds: [canonicalId],
        selectedUsecaseIds: [canonicalId],
      },
    },
  });
  assert.equal(valid.countEl.textContent, '1 use case');
  assert.equal(valid.documentElement.getAttribute('data-contract-view'), 'full');

  const dropped = await mountPage({
    payload: {
      contract,
      stableIds: { useCases: [canonicalId] },
      states: {},
      usecases: [],
      view: { scope: 'full', declaredUsecaseIds: [], selectedUsecaseIds: [] },
    },
  });
  const failure = findAll(dropped.listEl, node => hasClass(node, 'rp-msg'))[0];
  assert.ok(failure, 'the rejected full projection reaches the page failure state');
  assert.match(failure.textContent, /payload could not be loaded/);
  assert.equal(dropped.documentElement.getAttribute('data-contract-view'), null);
});

test('a use case renders its capture behind a clickable trigger, not a bare <img>', async () => {
  const page = await mountPage();
  const trigger = findAll(page.listEl, node => hasClass(node, 'rp-shot-trigger'))[0];
  assert.ok(trigger, 'the shell owes the capture a trigger, per OP-02');
  assert.equal(trigger.tag, 'button', 'a real button, so it is keyboard-reachable by construction');
  assert.equal(trigger.getAttribute('aria-label'), 'Open full-size capture: Checkout with a saved card');

  const img = findAll(trigger, node => hasClass(node, 'uc-shot'))[0];
  assert.ok(img, 'the trigger wraps the thumbnail image, it does not replace it');
  assert.equal(img.src, 'docs/usecases/checkout-checkout.png');
  assert.equal(img.loading, 'lazy', 'still lazy — this card is about layout, not bytes');
});

test('clicking the trigger opens one overlay showing the same capture', async () => {
  const page = await mountPage();
  const trigger = findAll(page.listEl, node => hasClass(node, 'rp-shot-trigger'))[0];
  const thumb = findAll(trigger, node => hasClass(node, 'uc-shot'))[0];

  assert.equal(
    findAll(page.body, node => hasClass(node, 'rp-shot-overlay')).length,
    0,
    'no overlay before the first click'
  );
  fireEvent(trigger, 'click');

  const overlay = findAll(page.body, node => hasClass(node, 'rp-shot-overlay'))[0];
  assert.ok(overlay, 'the click built the overlay');
  assert.ok(hasClass(overlay, 'rp-shot-overlay-open'), 'and opened it');
  const overlayImg = findAll(overlay, node => hasClass(node, 'rp-shot-overlay-img'))[0];
  assert.equal(overlayImg.src, thumb.src, 'the overlay shows the exact capture the thumbnail did');
});

test('two use cases share one overlay, each opening its own capture', async () => {
  const page = await mountPage({
    payload: payloadOf([
      usecase({ id: 'a', name: 'Case A', screens: [{ screen: 'a.html' }] }),
      usecase({ id: 'b', name: 'Case B', screens: [{ screen: 'b.html' }] }),
    ]),
  });
  const triggers = findAll(page.listEl, node => hasClass(node, 'rp-shot-trigger'));
  assert.equal(triggers.length, 2);

  fireEvent(triggers[0], 'click');
  let overlays = findAll(page.body, node => hasClass(node, 'rp-shot-overlay'));
  assert.equal(overlays.length, 1);
  assert.equal(findAll(overlays[0], node => hasClass(node, 'rp-shot-overlay-img'))[0].src, 'docs/usecases/a-a.png');

  fireEvent(triggers[1], 'click');
  overlays = findAll(page.body, node => hasClass(node, 'rp-shot-overlay'));
  assert.equal(overlays.length, 1, 'the second trigger reuses the same overlay node rather than building a second one');
  assert.equal(findAll(overlays[0], node => hasClass(node, 'rp-shot-overlay-img'))[0].src, 'docs/usecases/b-b.png');
});

test('the missing-capture fallback renders once every candidate has 404d, and the trigger is gone with it', async () => {
  const page = await mountPage({
    payload: payloadOf([usecase({ screens: [{ screen: 'a.html' }, { screen: 'b.html' }] })]),
  });
  const img = findAll(page.listEl, node => hasClass(node, 'uc-shot'))[0];
  assert.ok(img, 'the first candidate rendered');

  img.onerror(); // first candidate 404s — expected, not an error
  assert.equal(img.src, 'docs/usecases/checkout-b.png', 'it steps to the next candidate');
  img.onerror(); // the second, and last, candidate 404s too

  assert.equal(
    findAll(page.listEl, node => hasClass(node, 'uc-shot')).length,
    0,
    'no image is left to be an empty overlay'
  );
  assert.equal(
    findAll(page.listEl, node => hasClass(node, 'rp-shot-trigger')).length,
    0,
    'and no trigger is left to click — opening an empty overlay is not reachable, structurally'
  );
  const missing = findAll(page.listEl, node => hasClass(node, 'uc-shot-missing'))[0];
  assert.ok(missing, 'the existing fallback still renders');
});

test('under ?nopanel=1 the capture renders plainly and no overlay is built at all', async () => {
  const page = await mountPage({ search: '?nopanel=1' });

  assert.equal(
    findAll(page.listEl, node => hasClass(node, 'rp-shot-trigger')).length,
    0,
    'export mode wires no trigger'
  );
  const img = findAll(page.listEl, node => hasClass(node, 'uc-shot'))[0];
  assert.ok(img, 'the capture itself still renders');
  assert.equal(img.parent.tag, 'div', 'directly inside the shot wrap — no button sits between them');
  assert.equal(
    findAll(page.body, node => hasClass(node, 'rp-shot-overlay')).length,
    0,
    'no overlay node exists anywhere in the document — a captured frame can never contain one'
  );
});

test('Escape dismisses the overlay and returns focus to the trigger', async () => {
  const page = await mountPage();
  const trigger = findAll(page.listEl, node => hasClass(node, 'rp-shot-trigger'))[0];
  fireEvent(trigger, 'click');
  const overlay = findAll(page.body, node => hasClass(node, 'rp-shot-overlay'))[0];

  assert.ok(
    hasClass(activeElement, 'rp-shot-overlay-close'),
    'opening moves focus onto the overlay, keyboard-reachably'
  );

  fireEvent(overlay, 'keydown', { key: 'Escape' });

  assert.ok(!hasClass(overlay, 'rp-shot-overlay-open'), 'Escape dismisses it');
  assert.equal(activeElement, trigger, 'and focus returns to the trigger that opened it');
});

test('the close button dismisses the overlay and returns focus to the trigger', async () => {
  const page = await mountPage();
  const trigger = findAll(page.listEl, node => hasClass(node, 'rp-shot-trigger'))[0];
  fireEvent(trigger, 'click');
  const overlay = findAll(page.body, node => hasClass(node, 'rp-shot-overlay'))[0];
  const closeBtn = findAll(overlay, node => hasClass(node, 'rp-shot-overlay-close'))[0];
  assert.ok(closeBtn, 'a dismiss control exists beside the capture');

  fireEvent(closeBtn, 'click');

  assert.ok(!hasClass(overlay, 'rp-shot-overlay-open'));
  assert.equal(activeElement, trigger);
});

test('a click on the backdrop closes the overlay; a click on the capture itself does not', async () => {
  const page = await mountPage();
  const trigger = findAll(page.listEl, node => hasClass(node, 'rp-shot-trigger'))[0];
  fireEvent(trigger, 'click');
  const overlay = findAll(page.body, node => hasClass(node, 'rp-shot-overlay'))[0];
  const overlayImg = findAll(overlay, node => hasClass(node, 'rp-shot-overlay-img'))[0];

  fireEvent(overlayImg, 'click');
  assert.ok(hasClass(overlay, 'rp-shot-overlay-open'), 'clicking the capture is not a backdrop click');

  fireEvent(overlay, 'click');
  assert.ok(!hasClass(overlay, 'rp-shot-overlay-open'), 'clicking the backdrop itself is');
});

test('the overlay never sits between a click and a sibling discussion control', async () => {
  // This page carries entry-level discussion, mounted by proto-discussion.js
  // as a child appended to the same entry element the capture lives in —
  // never inside the capture's own wrapper. Simulated here rather than pulled
  // in for real: that module is `inline-discussion.test.js`'s subject, and
  // what this test pins is structural — nothing above the trigger intercepts
  // a click meant for something else in the same card.
  const page = await mountPage();
  const item = findAll(page.listEl, node => hasClass(node, 'uc-item'))[0];
  assert.ok(item, 'the rendered use case');

  const discussionControl = new Node('button');
  discussionControl.className = 'pd-resolve';
  item.appendChild(discussionControl);
  let discussionClicks = 0;
  discussionControl.onclick = () => {
    discussionClicks += 1;
  };

  fireEvent(discussionControl, 'click');

  assert.equal(discussionClicks, 1, 'the discussion control still receives its own click');
  assert.equal(
    findAll(page.body, node => hasClass(node, 'rp-shot-overlay')).length,
    0,
    'and the overlay was never built as a side effect of it'
  );
  assert.ok(!page.listEl.onclick, 'no delegated click handler sits above the trigger that could have intercepted it');
});
