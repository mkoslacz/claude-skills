'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const TEMPLATE = path.resolve(__dirname, '..', '..', '..', 'templates', 'proto-comments.js');
const CASES = JSON.parse(
  fs.readFileSync(path.resolve(__dirname, '..', 'fixtures', 'comment-anchor-cases.json'), 'utf8')
);
const { createCommentsStore, validateCommentAnchor: validateAdminAnchor } = require('../../comments.js');

const BASE_ANCHOR = CASES.find(row => row.id === 'valid-centre').anchor;
const clone = value => JSON.parse(JSON.stringify(value));

function expand(value) {
  if (Array.isArray(value)) return value.map(expand);
  if (value && typeof value === 'object') {
    if (value.$number === 'NaN') return Number.NaN;
    if (value.$repeat) return value.$repeat.repeat(value.count);
    if (value.$stateEntries) {
      return Object.fromEntries(Array.from({ length: value.$stateEntries }, (_, index) => [`k${index}`, `v${index}`]));
    }
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, expand(item)]));
  }
  return value;
}

function anchorCase(row) {
  if (Object.prototype.hasOwnProperty.call(row, 'anchor')) return expand(row.anchor);
  return { ...clone(BASE_ANCHOR), ...expand(row.mutate || {}) };
}

class Node {
  constructor(tag) {
    this.tagName = String(tag).toUpperCase();
    this.nodeType = 1;
    this.children = [];
    this.attributes = {};
    this.className = '';
    this.dataset = {};
    this.hidden = false;
    this.style = {};
    this.value = '';
  }
  append(...nodes) {
    nodes.forEach(node => this.appendChild(node));
  }
  appendChild(node) {
    node.parentElement = this;
    this.children.push(node);
    return node;
  }
  replaceChildren(...nodes) {
    this.children = [];
    this.append(...nodes);
  }
  removeAttribute(name) {
    delete this.attributes[name];
    if (name.startsWith('data-')) delete this.dataset[name.slice(5)];
  }
  setAttribute(name, value) {
    this.attributes[name] = String(value);
    if (name === 'data-c') this.dataset.c = String(value);
  }
  getAttribute(name) {
    return this.attributes[name] == null ? null : this.attributes[name];
  }
  hasAttribute(name) {
    return this.attributes[name] != null;
  }
  focus() {
    this.focused = true;
  }
  getBoundingClientRect() {
    return { height: 100, left: 10, top: 20, width: 200 };
  }
  closest(selectors) {
    const matches = selectors.split(',').some(selector => {
      const value = selector.trim();
      if (value === '[data-c]') return this.hasAttribute('data-c');
      if (value.startsWith('.')) return this.className.split(/\s+/).includes(value.slice(1));
      return false;
    });
    return matches ? this : this.parentElement && this.parentElement.closest(selectors);
  }
  descendants() {
    return this.children.flatMap(child => [child, ...(child.descendants ? child.descendants() : [])]);
  }
  querySelectorAll(selector) {
    return this.descendants().filter(node => {
      if (selector.startsWith('.')) return node.className.split(/\s+/).includes(selector.slice(1));
      return node.tagName === selector.toUpperCase();
    });
  }
  querySelector(selector) {
    return this.querySelectorAll(selector)[0] || null;
  }
  get textContent() {
    return this._text == null ? this.children.map(child => child.textContent || '').join(' ') : this._text;
  }
  set textContent(value) {
    this._text = String(value);
    this.children = [];
  }
  get innerText() {
    return this.textContent;
  }
}

function browserHarness(viewport = 'desktop') {
  const listeners = new Map();
  const body = new Node('body');
  body.dataset = { viewport };
  const target = new Node('article');
  target.setAttribute('data-c', 'offer-17');
  target.textContent = 'Offer details';
  body.appendChild(target);
  const document = {
    body,
    documentElement: { lang: 'en' },
    createElement: tag => new Node(tag),
    querySelector: selector => body.querySelector(selector),
    querySelectorAll: selector => body.querySelectorAll(selector),
    addEventListener(type, listener) {
      const list = listeners.get(type) || [];
      list.push(listener);
      listeners.set(type, list);
    },
    removeEventListener(type, listener) {
      listeners.set(
        type,
        (listeners.get(type) || []).filter(candidate => candidate !== listener)
      );
    },
  };
  const location = {
    hash: '',
    href: 'https://example.test/prototype/listing.html',
    pathname: '/prototype/listing.html',
    protocol: 'https:',
    search: '',
    assign() {},
  };
  const browser = {
    __PROTO_COMMENTS_TESTING__: true,
    console: { error() {}, info() {} },
    document,
    location,
    addEventListener() {},
    removeEventListener() {},
    setTimeout,
  };
  vm.runInNewContext(
    fs.readFileSync(TEMPLATE, 'utf8'),
    {
      URL,
      URLSearchParams,
      document,
      history: { replaceState() {} },
      location,
      setTimeout,
      window: browser,
    },
    { filename: TEMPLATE }
  );
  return {
    api: browser.protoComments.__test,
    body,
    emit(type, event) {
      [...(listeners.get(type) || [])].forEach(listener => listener(event));
    },
    listenerCount(type) {
      return (listeners.get(type) || []).length;
    },
    target,
  };
}

function makeAuthoringLayer(viewport = 'desktop') {
  const harness = browserHarness(viewport);
  const writes = [];
  const store = {
    add(thread, message) {
      writes.push({ message, thread });
      return Promise.resolve('thread-new');
    },
    list: async () => [],
    reply: async () => {},
    resolve: async () => {},
    subscribe: () => () => {},
  };
  const layer = new harness.api.CommentLayer({ prototypeId: 'p', viewport }, { store, user: { uid: 'u1' } });
  layer.popover = new Node('section');
  layer.popover.hidden = true;
  layer.selectionPrompt = new Node('aside');
  layer.selectionPrompt.hidden = true;
  return { harness, layer, writes };
}

function clickEvent(target) {
  return { clientX: 10, clientY: 20, preventDefault() {}, stopPropagation() {}, target };
}

test('selection is a distinct state, then one valid point opens exactly one anchored composer', async () => {
  for (const viewport of ['desktop', 'mobile']) {
    const { harness, layer, writes } = makeAuthoringLayer(viewport);
    layer.beginSelection();
    assert.equal(layer.selectionPrompt.hidden, false, `${viewport}: instruction is visible`);
    assert.equal(layer.popover.hidden, true, `${viewport}: no composer before selection`);
    assert.equal(layer.popover.querySelector('textarea'), null, `${viewport}: no textarea`);
    assert.equal(harness.listenerCount('click'), 1, `${viewport}: one selection listener`);

    harness.emit('click', clickEvent(harness.target));
    assert.equal(layer.selectionPrompt.hidden, true, `${viewport}: selection instruction closes`);
    assert.equal(harness.listenerCount('click'), 0, `${viewport}: listener is released`);
    assert.equal(layer.popover.hidden, false, `${viewport}: composer opens after anchor`);
    const box = layer.popover.querySelector('textarea');
    const post = layer.popover.querySelectorAll('button').find(button => button.textContent === 'Post comment');
    assert.ok(box && post, `${viewport}: textarea and Post comment now exist`);
    box.value = 'Keep this offer visible.';
    await post.onclick();
    assert.equal(writes.length, 1, `${viewport}: one write`);
    assert.equal(writes[0].thread.anchor.viewport, viewport);
    assert.equal(writes[0].thread.anchor.rx, 0, 'a chosen left edge remains zero');
    assert.equal(writes[0].thread.anchor.ry, 0, 'a chosen top edge remains zero');
  }
});

test('cancel, Escape, error, sign-out, and repeated entry converge on one cleanup path', () => {
  const { harness, layer } = makeAuthoringLayer();
  layer.beginSelection();
  layer.beginSelection();
  assert.equal(harness.listenerCount('click'), 1, 're-entry replaces rather than stacks the listener');
  layer.cleanupSelection();
  assert.equal(harness.listenerCount('click'), 0);

  layer.beginSelection();
  harness.emit('keydown', { key: 'Escape' });
  assert.equal(harness.listenerCount('click'), 0, 'Escape cleans up');
  layer.beginSelection();
  layer.showError('No target', new Error('bad anchor'));
  assert.equal(harness.listenerCount('click'), 0, 'error cleans up');
  layer.beginSelection();
  layer.setUser(null);
  assert.equal(harness.listenerCount('click'), 0, 'sign-out cleans up');
});

test('selection ignores the complete prototype panel rather than only one comment button', () => {
  const { harness, layer } = makeAuthoringLayer();
  const panel = new Node('aside');
  panel.className = 'proto-tools';
  const nestedControl = new Node('button');
  panel.appendChild(nestedControl);

  layer.beginSelection();
  harness.emit('click', clickEvent(nestedControl));
  assert.equal(layer.selectionPrompt.hidden, false, 'panel interaction leaves selection active');
  assert.equal(layer.popover.hidden, true, 'panel interaction never opens a composer');
  assert.equal(harness.listenerCount('click'), 1, 'the next product target can still be selected');
  layer.cleanupSelection();
});

test('browser and Admin validators agree on every trusted-boundary fixture row', () => {
  const { api } = browserHarness();
  for (const row of CASES) {
    const anchor = anchorCase(row);
    const browserAccepted = (() => {
      try {
        api.validateCommentAnchor(anchor);
        return true;
      } catch {
        return false;
      }
    })();
    const adminAccepted = (() => {
      try {
        validateAdminAnchor(anchor);
        return true;
      } catch {
        return false;
      }
    })();
    assert.equal(browserAccepted, row.trusted, `${row.id}: browser outcome`);
    assert.equal(adminAccepted, row.trusted, `${row.id}: Admin outcome`);
    assert.equal(browserAccepted, adminAccepted, `${row.id}: trusted boundaries stay identical`);
    if (row.scope === 'trusted-boundary-only') {
      assert.notEqual(row.trusted, row.rules, `${row.id}: Rules gap is explicit, not claimed as parity`);
    }
  }
});

test('both public add adapters reject invalid anchors before writes and accept the shared valid row', async () => {
  const { api } = browserHarness();
  let browserCommits = 0;
  const database = {};
  const threads = {};
  const browserClient = await api.createFirebaseClient(
    { firebase: { projectId: 'p' }, prototypeId: 'p' },
    {
      loadModule: async source => {
        if (source.endsWith('firebase-app.js')) return { getApps: () => [], initializeApp: options => ({ options }) };
        if (source.endsWith('firebase-auth.js')) return { getAuth: () => ({}), onAuthStateChanged: () => () => {} };
        return {
          collection: () => threads,
          doc: collection => (collection === threads ? { id: 't1' } : { id: 'm1' }),
          getFirestore: () => database,
          serverTimestamp: () => ({ type: 'server-timestamp' }),
          writeBatch: () => ({
            commit: async () => {
              browserCommits += 1;
            },
            set() {},
          }),
        };
      },
    }
  );

  let adminWrites = 0;
  const threadCollection = {
    doc: () => ({
      id: 't1',
      set: async () => {
        adminWrites += 1;
      },
    }),
  };
  const adminStore = createCommentsStore({ firebase: { projectId: 'p' }, prototypeId: 'p' }, '/credential.json', {
    firebaseAdmin: {
      apps: [],
      credential: { cert: value => value },
      initializeApp() {
        this.apps.push({});
      },
      firestore: Object.assign(
        () => ({ collection: () => ({ doc: () => ({ collection: () => threadCollection }) }) }),
        {
          FieldPath: { documentId: () => '__name__' },
        }
      ),
    },
    readFileSync: () => JSON.stringify({ project_id: 'p' }),
  });

  for (const row of CASES.filter(item => !item.trusted)) {
    await assert.rejects(browserClient.store.add({ anchor: anchorCase(row), createdBy: {} }, { author: {} }));
    await assert.rejects(adminStore.add({ anchor: anchorCase(row) }));
  }
  assert.equal(browserCommits, 0);
  assert.equal(adminWrites, 0);
  await browserClient.store.add({ anchor: clone(BASE_ANCHOR), createdBy: {} }, { author: {} });
  await adminStore.add({ anchor: clone(BASE_ANCHOR) });
  assert.equal(browserCommits, 1);
  assert.equal(adminWrites, 1);
});

test('the pin popover consumes the central owner capability for delete and retry controls', async () => {
  const { layer } = makeAuthoringLayer();
  const deleted = [];
  const open = {
    anchor: clone(BASE_ANCHOR),
    id: 'thread-owner-control',
    messages: [],
    status: 'open',
  };
  layer.deleteThread = target => {
    deleted.push(target.id);
    return Promise.resolve(true);
  };
  layer.owner = true;
  layer.ownerResolved = true;
  layer.showComposer(open);
  let remove = layer.popover.querySelector('.pc-delete');
  assert.equal(remove.textContent, 'Delete thread');
  remove.onclick();
  await Promise.resolve();
  assert.deepEqual(deleted, ['thread-owner-control']);

  layer.deleteThread = () => {
    layer.threads = [{ ...open, status: 'deleting' }];
    layer.deletionErrors.set(open.id, 'Deletion did not finish. Retry deletion.');
    return Promise.reject(new Error('delete interrupted'));
  };
  layer.showComposer(open);
  layer.popover.querySelector('.pc-delete').onclick();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(
    layer.popover.querySelector('.pc-deleting').textContent,
    'Deletion did not finish. Retry deletion.',
    'a failed pin action remains visible and actionable'
  );

  layer.owner = false;
  layer.showComposer(open);
  assert.equal(layer.popover.querySelector('.pc-delete'), null, 'ordinary reviewers see no destructive action');

  layer.owner = true;
  layer.showComposer({ ...open, status: 'deleting' });
  remove = layer.popover.querySelector('.pc-delete');
  assert.equal(remove.textContent, 'Retry deletion');
  assert.equal(layer.popover.querySelector('textarea'), null, 'a deleting thread is read-only in the pin too');
});

test('desktop and mobile evidence contract keeps the persistent instruction dominant without covering the page', () => {
  const css = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'templates', 'proto-comments.css'), 'utf8');
  assert.match(
    css,
    /\.proto-comments-selection\s*\{[\s\S]*position:\s*fixed[\s\S]*width:\s*min\(760px, calc\(100vw - 36px\)\)/
  );
  assert.match(css, /\.proto-comments-selection strong\s*\{[^}]*font-size:\s*18px/);
  assert.match(css, /@media \(max-width: 700px\)[\s\S]*\.proto-comments-selection strong\s*\{[^}]*font-size:\s*16px/);
  assert.doesNotMatch(css, /\.proto-comments-selection\s*\{[^}]*inset:\s*0/);
});
