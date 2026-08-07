'use strict';

/**
 * `templates/proto-discussion.js` is the second presentation over the comment
 * layer's data: a thread listed under the entry it belongs to, the way an issue
 * tracker shows one, for pages that are documents rather than screens.
 *
 * It is run here against the real `templates/proto-comments.js` and a document
 * shim, because nothing in this repository loads either file. What is pinned is
 * what a reviewer would notice and a structural check would not: a thread
 * appears under its own entry and no other, a comment is never shown before the
 * store took it, and the signed-out page offers no way to type one.
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const TEMPLATES = path.resolve(__dirname, '..', '..', '..', 'templates');
const ORIGIN = 'https://proto.example.test';
const PAGE = `${ORIGIN}/proto/usecases.html`;

class Node {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.className = '';
    this.attributes = {};
    this.style = {};
    this.classList = {
      toggle: (name, on) => {
        this.attributes['class-' + name] = Boolean(on);
      },
    };
  }
  appendChild(child) {
    child.parent = this;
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
    this.attributes[name] = value;
  }
  getAttribute(name) {
    return Object.prototype.hasOwnProperty.call(this.attributes, name) ? this.attributes[name] : null;
  }
  hasAttribute(name) {
    return Object.prototype.hasOwnProperty.call(this.attributes, name);
  }
  closest(selector) {
    if (selector === '[data-c]' && this.hasAttribute('data-c')) return this;
    return this.parent ? this.parent.closest(selector) : null;
  }
  getBoundingClientRect() {
    return { height: 100, left: 0, top: 0, width: 200 };
  }
  get textContent() {
    return this.text != null ? this.text : this.children.map(child => child.textContent || '').join(' ');
  }
  set textContent(value) {
    this.text = String(value);
    this.children = [];
  }
  descendants() {
    return this.children.flatMap(child => [child, ...(child.descendants ? child.descendants() : [])]);
  }
  find(predicate) {
    return this.descendants().filter(predicate);
  }
  querySelector(selector) {
    const wanted = selector.replace('.', '');
    return this.descendants().find(node => String(node.className).split(/\s+/).includes(wanted)) || null;
  }
}

function entry(id) {
  const node = new Node('article');
  node.setAttribute('data-c', id);
  return node;
}

// The DOM shim and the vm context, shared by every mount below: the layer and
// the module run in one context so a store built inside it (createFirebaseClient
// populates STORE_PRIVATE, a module-private WeakMap) and the CommentLayer that
// reads it are the *same* module instantiation. Split out of the original
// mountPage so a caller wanting a real store does not have to duplicate the
// DOM shim to get it, and every existing call site keeps its exact shape.
function buildDiscussionContext(options = {}) {
  const entries = (options.entries || ['uc-checkout', 'uc-search']).map(entry);
  const location = {
    assign() {},
    hash: '',
    href: PAGE,
    pathname: '/proto/usecases.html',
    protocol: 'https:',
    search: '',
  };
  const pageEvents = {};
  const browser = {
    __PROTO_COMMENTS_TESTING__: true,
    addEventListener: (name, listener) => {
      pageEvents[name] = listener;
    },
    console: { error() {}, info() {} },
    location,
  };
  const document = {
    body: { dataset: {} },
    createElement: tag => new Node(tag),
    createTextNode: value => {
      const node = new Node('#text');
      node.textContent = value;
      return node;
    },
    documentElement: { lang: 'en' },
    querySelector: () => null,
    querySelectorAll: selector => (selector === '[data-c]' ? entries : []),
  };
  browser.document = document;

  const context = {
    URL,
    URLSearchParams,
    document,
    history: { replaceState() {} },
    location,
    setTimeout,
    window: browser,
  };
  // Absolute paths: the coverage collector keys its report on the filename a
  // script was run under, and a bare name lands outside the inventory root.
  const layerPath = path.join(TEMPLATES, 'proto-comments.js');
  const modulePath = path.join(TEMPLATES, 'proto-discussion.js');
  vm.runInNewContext(fs.readFileSync(layerPath, 'utf8'), context, { filename: layerPath });
  vm.runInNewContext(fs.readFileSync(modulePath, 'utf8'), context, { filename: modulePath });
  return { browser, entries, pageEvents };
}

// The layer and the module, in one context, over one injected store.
function mountPage(options = {}) {
  const { browser, entries, pageEvents } = buildDiscussionContext(options);
  const writes = [];
  const store = {
    add: (thread, msg) => {
      writes.push(['add', thread.anchor.selector, msg.body]);
      return Promise.resolve('new-thread');
    },
    list: () => Promise.resolve(options.threads || []),
    reply: (id, msg) => {
      writes.push(['reply', id, msg.body]);
      return Promise.resolve();
    },
    resolve: id => {
      writes.push(['resolve', id]);
      return Promise.resolve();
    },
    subscribe: () => () => {},
  };

  const layer = new browser.protoComments.__test.CommentLayer(
    { prototypeId: 'discussion-test' },
    { overview: true, store, user: options.user }
  );
  const mounted = browser.protoDiscussion.mount(layer);
  return { browser, entries, layer, mounted, pageEvents, writes };
}

// The layer and the module, over a store built the way production builds one:
// through the module's own createFirebaseClient, so its detail seam (reached
// through STORE_PRIVATE) actually answers. `dependencies.loadModule` supplies
// the three Firebase SDK modules createFirebaseClient awaits at start.
async function mountPageWithRealStore(options = {}) {
  const { browser, entries } = buildDiscussionContext(options);
  const client = await browser.protoComments.__test.createFirebaseClient(options.config, options.dependencies);
  const layer = new browser.protoComments.__test.CommentLayer(
    { prototypeId: 'discussion-test' },
    { overview: true, store: client.store, user: options.user }
  );
  browser.protoDiscussion.mount(layer);
  return { entries, layer };
}

// A minimal Firebase SDK triple that answers exactly the calls
// createFirebaseClient's detail seam makes for one thread: doc() + getDoc()
// for the thread snapshot, then collection()/query()/getDocs() for its
// messages subcollection. Nothing else — list()/subscribe() are never called
// by this file's tests, so the threads-collection query path is not modelled.
function detailFirebaseModules(threadId, data, messages) {
  const threadRef = { id: threadId, kind: 'thread' };
  const messagesCollection = { kind: 'messages', threadId };
  const snapshot = { data: () => data, exists: () => true, id: threadId, ref: threadRef };
  const messageDocs = messages.map((message, index) => ({ data: () => message, id: `m${index + 1}` }));
  const dbApi = {
    collection: (parent, ...parts) =>
      parent === threadRef && parts[0] === 'messages' ? messagesCollection : { kind: 'threads' },
    doc: (_collection, docId) => {
      if (docId !== threadId) throw new Error(`unexpected doc lookup for ${docId}`);
      return threadRef;
    },
    documentId: () => '__document_id__',
    getDoc: async ref => (ref === threadRef ? snapshot : { exists: () => false }),
    getDocs: async query => {
      if (query.collection !== messagesCollection) throw new Error('unexpected getDocs call');
      return { docs: messageDocs };
    },
    getFirestore: () => ({ kind: 'database' }),
    orderBy: field => ({ field, kind: 'orderBy' }),
    query: (collection, ...constraints) => ({ collection, constraints }),
  };
  return {
    appApi: { getApps: () => [], initializeApp: config => ({ options: config }) },
    authApi: { getAuth: () => ({}), onAuthStateChanged: () => () => {} },
    dbApi,
  };
}

function thread(id, selector, extra = {}) {
  return {
    anchor: { label: 'Entry', page: 'usecases.html', selector, state: {} },
    createdAt: '2026-08-06T09:00:00.000Z',
    createdBy: { name: 'Anna' },
    id,
    messages: [
      { author: { name: 'Anna' }, body: 'This case misses the refund path.', createdAt: '2026-08-06T09:00:00.000Z' },
    ],
    status: 'open',
    ...extra,
  };
}

const hasClass = (node, name) => String(node.className).split(/\s+/).includes(name);
const bodies = section => section.find(node => hasClass(node, 'pd-body')).map(node => node.textContent);
const discussion = element => element.children.find(child => child.className === 'pd');

test('a thread is listed under its own entry and under no other', () => {
  // The whole point of the presentation: the reviewer's opinion sits where the
  // thing it is about is read. A filter keyed on anything looser than the
  // entry's own anchor would print every comment under every entry.
  const page = mountPage({ user: { uid: 'u1' } });
  page.layer.setThreads([
    thread('t1', '[data-c="uc-checkout"]'),
    thread('t2', '[data-c="uc-search"]', {
      messages: [{ author: {}, body: 'Search is fine.', createdAt: '2026-08-06T09:05:00.000Z' }],
    }),
  ]);

  assert.deepEqual(bodies(discussion(page.entries[0])), ['This case misses the refund path.']);
  assert.deepEqual(bodies(discussion(page.entries[1])), ['Search is fine.']);
});

test('an entry with no comments says so, and still offers a way to start one', () => {
  const page = mountPage({ user: { uid: 'u1' } });
  page.layer.setThreads([]);
  const section = discussion(page.entries[0]);
  assert.equal(section.querySelector('.pd-count').textContent, 'No comments yet');
  assert.ok(section.querySelector('.pd-form'), 'a signed-in reviewer can still open the first thread');
  assert.equal(section.attributes['class-pd-empty'], true, 'and the section keeps itself quiet');
});

test('a signed-out reader is told to sign in rather than given a box that cannot post', () => {
  const page = mountPage();
  page.layer.setThreads([thread('t1', '[data-c="uc-checkout"]')]);
  const section = discussion(page.entries[0]);
  assert.ok(section.querySelector('.pd-signin'), 'the invitation is there');
  assert.equal(section.querySelector('.pd-form'), null, 'and no form that would fail on submit');
  // The thread itself still reads: comments are private to reviewers, but a
  // reader who is signed in elsewhere gets the same page.
  assert.deepEqual(bodies(section), ['This case misses the refund path.']);
});

test('a new comment reaches the store anchored to its entry, and is not shown before it does', () => {
  const page = mountPage({ user: { uid: 'u1' } });
  page.layer.setThreads([]);
  const section = discussion(page.entries[1]);
  const form = section.querySelector('.pd-form');
  form.querySelector('.pd-input').value = 'The empty state needs a decision.';
  form.onsubmit({ preventDefault() {} });

  assert.deepEqual(page.writes, [['add', '[data-c="uc-search"]', 'The empty state needs a decision.']]);
  // Nothing optimistic: a comment a reviewer can see but the store never took
  // is worse than a slow one. The subscription redraw is what shows it.
  assert.deepEqual(bodies(section), []);
});

test('an empty box writes nothing, and a reply goes to its own thread', () => {
  const page = mountPage({ user: { uid: 'u1' } });
  page.layer.setThreads([thread('t1', '[data-c="uc-checkout"]')]);
  const section = discussion(page.entries[0]);

  const [replyForm, newForm] = section.find(node => node.className === 'pd-form');
  newForm.querySelector('.pd-input').value = '   ';
  newForm.onsubmit({ preventDefault() {} });
  assert.deepEqual(page.writes, [], 'whitespace is not a comment');

  replyForm.querySelector('.pd-input').value = 'Agreed, and the same for cancellations.';
  replyForm.onsubmit({ preventDefault() {} });
  assert.deepEqual(page.writes, [['reply', 't1', 'Agreed, and the same for cancellations.']]);
});

test('a resolved thread keeps its text and loses only the way to resolve it again', () => {
  const page = mountPage({ user: { uid: 'u1' } });
  page.layer.setThreads([thread('t1', '[data-c="uc-checkout"]', { status: 'resolved' })]);
  const section = discussion(page.entries[0]);
  assert.deepEqual(bodies(section), ['This case misses the refund path.'], 'the decision trail is the point');
  assert.equal(section.querySelector('.pd-resolve'), null);
  assert.equal(section.querySelector('.pd-count').textContent, '0 open · 1 resolved');
});

test('the real loadDetail answers a summary the store cannot detail, and short-circuits one it already has', async () => {
  // Deliberately does NOT stub layer.loadDetail. Its sibling below overrides the
  // method before the render can reach it, and `state.hydrate` reads the property
  // at call time, so the shipped implementation was executed by no test at all:
  // deleting it left the file green. Measured as PROBE-02 of IMPL-2.
  const page = mountPage({ user: { uid: 'u1' } });
  const summary = thread('t1', '[data-c="uc-checkout"]');
  delete summary.messages;

  page.layer.setThreads([summary]);
  assert.deepEqual(bodies(discussion(page.entries[0])), ['Loading…'], 'the render asked through the real method');

  const answered = await page.layer.loadDetail(summary);
  assert.equal(answered, summary, 'a store with no detail seam answers with the summary rather than with nothing');

  const whole = thread('t2', '[data-c="uc-search"]');
  const early = await page.layer.loadDetail(whole);
  assert.equal(early, whole, 'a thread already carrying its messages is returned without a second read');
});

test('a store whose detail seam does answer reaches setThreads as a merge, not just the return value', async () => {
  // The sibling above proves the two return-value branches against the
  // object-literal store `mountPage` builds, which has no STORE_PRIVATE entry
  // and so always answers null — replacing the whole middle of loadDetail
  // with `return thread;` still passes it, because nothing there reads a
  // store that can actually detail. This one mounts against a store built the
  // production way, through createFirebaseClient, so the store read and the
  // setThreads([detail], true) merge are the thing under test. Measured as
  // VP-05 of IMPL-2: the same `return thread;` mutation left all 199 tests green.
  const summary = thread('t1', '[data-c="uc-checkout"]');
  delete summary.messages;
  const detailBody = 'The store answered with the full messages array.';
  const modules = detailFirebaseModules(
    't1',
    { anchor: summary.anchor, createdBy: summary.createdBy, status: summary.status },
    [{ agent: false, author: { name: 'Anna' }, body: detailBody, createdAt: '2026-08-06T09:20:00.000Z' }]
  );
  const page = await mountPageWithRealStore({
    config: {
      firebase: { apiKey: 'k', appId: 'a:b:web:c', authDomain: 'test.firebaseapp.com', projectId: 'test-project' },
      prototypeId: 'discussion-test',
    },
    dependencies: {
      loadModule: async url => {
        if (url.endsWith('firebase-app.js')) return modules.appApi;
        if (url.endsWith('firebase-auth.js')) return modules.authApi;
        if (url.endsWith('firebase-firestore.js')) return modules.dbApi;
        throw new Error(`unexpected module ${url}`);
      },
    },
    user: { uid: 'u1' },
  });

  page.layer.setThreads([summary]);
  assert.deepEqual(bodies(discussion(page.entries[0])), ['Loading…']);

  const answered = await page.layer.loadDetail(summary);
  assert.deepEqual(
    answered.messages.map(message => message.body),
    [detailBody],
    'the store read reached the caller'
  );

  // The merge, not only the return value: the layer's own subsequent render —
  // driven by the setThreads([detail], true) call inside loadDetail, not by
  // anything this test calls directly — now shows what the store answered.
  assert.deepEqual(bodies(discussion(page.entries[0])), [detailBody], 'the detail reached setThreads as a merge');
});

test('resolving an open thread reaches the store through the layer', async () => {
  // `.pd-resolve`'s onclick is the only call site of layer.resolveThread, and no
  // test clicked it: the sibling above starts from an already-resolved thread and
  // asserts the button is absent, so the method never ran. Measured as PROBE-05.
  const page = mountPage({ user: { uid: 'u1' } });
  page.layer.setThreads([thread('t1', '[data-c="uc-checkout"]')]);
  const button = discussion(page.entries[0]).querySelector('.pd-resolve');
  assert.ok(button, 'an open thread offers the way to resolve it');

  button.onclick();
  await Promise.resolve();
  assert.deepEqual(page.writes, [['resolve', 't1']], 'the click reached the store through the layer, once');
});

test('a thread whose bodies have not arrived asks for them once and says it is waiting', async () => {
  const detail = [];
  const page = mountPage({ user: { uid: 'u1' } });
  page.layer.loadDetail = summary => {
    detail.push(summary.id);
    return Promise.resolve(summary);
  };
  const summary = thread('t1', '[data-c="uc-checkout"]');
  delete summary.messages;

  page.layer.setThreads([summary]);
  assert.deepEqual(bodies(discussion(page.entries[0])), ['Loading…']);
  page.layer.setThreads([summary], true);
  await Promise.resolve();
  assert.deepEqual(detail, ['t1'], 'asked once across two redraws, not once per redraw');
});

test('inline owner controls are capability-driven, and deleting threads are read-only retries', async () => {
  const page = mountPage({ user: { uid: 'owner' } });
  const section = discussion(page.entries[0]);
  const deleted = [];
  page.layer.deleteThread = target => {
    deleted.push(target.id);
    return Promise.resolve(true);
  };

  page.layer.setThreads([thread('t1', '[data-c="uc-checkout"]')]);
  assert.equal(section.querySelector('.pd-delete'), null, 'being signed in does not grant owner controls');

  page.layer.owner = true;
  page.layer.ownerResolved = true;
  page.layer.notifyCapabilities();
  let remove = section.querySelector('.pd-delete');
  assert.ok(remove, 'the verified owner capability redraws the inline discussion');
  assert.equal(remove.textContent, 'Delete thread');
  remove.onclick();
  await Promise.resolve();
  assert.deepEqual(deleted, ['t1']);

  page.layer.setThreads([thread('t1', '[data-c="uc-checkout"]', { status: 'deleting' })]);
  remove = section.querySelector('.pd-delete');
  assert.equal(remove.textContent, 'Retry deletion');
  assert.ok(section.querySelector('.pd-delete-state'), 'the incomplete state remains visible');
  assert.equal(section.querySelector('.pd-resolve'), null, 'a deleting thread cannot be resolved');
  assert.equal(
    section.find(node => hasClass(node, 'pd-thread'))[0].querySelector('.pd-form'),
    null,
    'a deleting thread cannot accept replies'
  );

  page.layer.owner = false;
  page.layer.notifyCapabilities();
  assert.equal(section.querySelector('.pd-delete'), null, 'capability loss removes retry as well');
});

test('inline failures stay actionable and remount/pagehide release the capability listener', async () => {
  const page = mountPage({ user: { uid: 'owner' } });
  const section = discussion(page.entries[0]);
  const current = thread('t1', '[data-c="uc-checkout"]');
  page.layer.setThreads([current]);

  page.layer.resolveThread = () => Promise.reject(new Error('resolve denied'));
  section.querySelector('.pd-resolve').onclick();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(section.querySelector('.pd-error').textContent, 'That comment could not be resolved.');

  page.layer.owner = true;
  page.layer.ownerResolved = true;
  page.layer.deleteThread = () => Promise.reject(new Error('delete interrupted'));
  page.layer.notifyCapabilities();
  section.querySelector('.pd-delete').onclick();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(section.querySelector('.pd-error').textContent, 'Deletion did not finish. Retry deletion.');

  let detailAttempts = 0;
  page.layer.loadDetail = () => {
    detailAttempts += 1;
    return Promise.reject(new Error('detail denied'));
  };
  const summary = thread('t2', '[data-c="uc-checkout"]');
  delete summary.messages;
  page.layer.setThreads([summary]);
  await new Promise(resolve => setTimeout(resolve, 0));
  page.layer.setThreads([summary], true);
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.equal(detailAttempts, 2, 'a failed hydration is released for the next delivery');

  page.layer.setUser(null);
  assert.ok(section.querySelector('.pd-signin'), 'the wrapped user update redraws the mounted section');
  const replacement = page.browser.protoDiscussion.mount(page.layer);
  assert.ok(replacement, 'a second mount replaces and destroys the first registration');
  page.pageEvents.pagehide();
  replacement.destroy();
});
