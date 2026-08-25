'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const { createCommentsStore } = require('../../comments.js');
const { run: runEmulatorSuite } = require('../../quality/run-comments-emulator-tests.js');

const TEMPLATE = path.resolve(__dirname, '..', '..', '..', 'templates', 'proto-comments.js');

function deferred() {
  let resolve;
  let reject;
  const promise = new Promise((yes, no) => {
    resolve = yes;
    reject = no;
  });
  return { promise, reject, resolve };
}

function loadTemplate() {
  const location = {
    assign() {},
    hash: '',
    href: 'https://example.test/prototype/index.html',
    pathname: '/prototype/index.html',
    protocol: 'https:',
    search: '',
  };
  const body = { dataset: {}, removeAttribute() {} };
  const document = { body, documentElement: { lang: 'en' }, querySelector: () => null, querySelectorAll: () => [] };
  const browser = {
    __PROTO_COMMENTS_TESTING__: true,
    console: { error() {}, info() {} },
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
  return browser.protoComments.__test;
}

function quietStore(threads = []) {
  return {
    add: async () => {},
    list: async () => threads,
    reply: async () => {},
    resolve: async () => {},
    subscribe: () => () => {},
  };
}

function owner(email = 'owner@example.test') {
  return { email, emailVerified: true, uid: `uid-${email}` };
}

test('deferred owner lookups cannot restore stale authority after sign-out or account switch', async () => {
  const api = loadTemplate();
  const requests = new Map();
  const layer = new api.CommentLayer(
    { prototypeId: 'p' },
    {
      overview: true,
      roleLookup(user) {
        const request = deferred();
        requests.set(user.email, request);
        return request.promise;
      },
      store: quietStore(),
    }
  );
  const thread = { id: 't1', status: 'open' };

  layer.setUser(owner('a@example.test'));
  await Promise.resolve();
  layer.setUser(null);
  requests.get('a@example.test').resolve(true);
  await Promise.resolve();
  await Promise.resolve();
  assert.equal(layer.canDelete(thread), false, 'signed-out generation stays denied');

  layer.setUser(owner('a@example.test'));
  await Promise.resolve();
  const secondA = requests.get('a@example.test');
  layer.setUser(owner('b@example.test'));
  await Promise.resolve();
  const requestB = requests.get('b@example.test');
  secondA.resolve(true);
  requestB.resolve(false);
  await Promise.resolve();
  await Promise.resolve();
  assert.equal(layer.canDelete(thread), false, 'B cannot inherit A owner state');

  layer.setUser({ email: 'a@example.test', emailVerified: false, uid: 'unverified' });
  await Promise.resolve();
  assert.equal(layer.canDelete(thread), false, 'unverified email fails before role lookup');
});

function firebaseHarness(options = {}) {
  const rows = new Map();
  const allowed = new Map(Object.entries(options.allowed || { 'owner@example.test': { user: 'owner' } }));
  const events = [];
  const queryListeners = new Set();
  const documentListeners = new Map();
  let generated = 0;
  let failDeleteBatch = options.failDeleteBatch || 0;
  let deleteBatchNumber = 0;

  function seed(id, messageCount, status = 'open') {
    const ref = { id, path: `prototypes/p/threads/${id}`, type: 'document' };
    const messages = new Map();
    for (let index = 0; index < messageCount; index += 1) {
      const messageId = `m${String(index).padStart(4, '0')}`;
      messages.set(messageId, {
        data: {
          agent: false,
          author: owner(),
          body: messageId,
          createdAt: `2026-01-01T00:00:00.${String(index % 1000).padStart(3, '0')}Z`,
        },
        id: messageId,
        ref: { id: messageId, path: `${ref.path}/messages/${messageId}`, type: 'document' },
      });
    }
    rows.set(id, {
      data: {
        anchor: {
          label: id,
          lang: 'en',
          page: 'index.html',
          rx: 0.5,
          ry: 0.5,
          selector: '#x',
          selectorKind: 'id',
          state: {},
          text: 'x',
          viewport: 'desktop',
        },
        createdAt: '2026-01-01T00:00:00.000Z',
        createdBy: owner(),
        orphaned: false,
        resolvedAt: null,
        resolvedBy: null,
        status,
        updatedAt: '2026-01-01T00:00:00.000Z',
      },
      messages,
      ref,
    });
  }
  seed('thread-1', options.messages == null ? 901 : options.messages, options.status || 'open');

  const database = { type: 'database' };
  const threads = { kind: 'threads', type: 'collection' };
  const appApi = { getApps: () => [], initializeApp: config => ({ options: config }) };
  const authApi = { getAuth: () => ({}), onAuthStateChanged: () => () => {} };

  function threadSnapshot(row) {
    return { data: () => row.data, exists: () => true, id: row.ref.id, ref: row.ref };
  }
  function missing(ref) {
    return { data: () => undefined, exists: () => false, id: ref.id, ref };
  }
  function emitDocument(id) {
    const listener = documentListeners.get(id);
    if (listener) listener(rows.has(id) ? threadSnapshot(rows.get(id)) : missing({ id, type: 'document' }));
  }
  function threadDocs() {
    return [...rows.values()].map(threadSnapshot).sort((a, b) => a.id.localeCompare(b.id));
  }

  const dbApi = {
    collection(parent, ...parts) {
      if (parent === database) return threads;
      if (parent && parent.type === 'document' && parts[0] === 'messages')
        return { kind: 'messages', threadId: parent.id, type: 'collection' };
      throw new Error('unexpected collection');
    },
    deleteDoc: async ref => {
      events.push(`delete-parent:${ref.id}`);
      rows.delete(ref.id);
      emitDocument(ref.id);
    },
    doc(parent, ...parts) {
      if (parent === database && parts[0] === 'allowed')
        return { email: parts[1], id: parts[1], kind: 'allowed', type: 'document' };
      if (parent === threads) {
        const id = parts[0] || `generated-${++generated}`;
        return rows.get(id)?.ref || { id, path: `prototypes/p/threads/${id}`, type: 'document' };
      }
      if (parent && parent.kind === 'messages') return { id: parts[0] || `generated-${++generated}`, type: 'document' };
      throw new Error('unexpected doc');
    },
    documentId: () => '__name__',
    getDoc: async ref => {
      if (ref.kind === 'allowed') {
        const data = allowed.get(ref.email);
        return data ? { data: () => data, exists: () => true, id: ref.id, ref } : missing(ref);
      }
      return rows.has(ref.id) ? threadSnapshot(rows.get(ref.id)) : missing(ref);
    },
    getDocs: async query => {
      if (query.collection === threads) return { docs: threadDocs().slice(0, query.limit || 50) };
      if (query.collection.kind === 'messages') {
        const row = rows.get(query.collection.threadId);
        return { docs: row ? [...row.messages.values()].slice(0, query.limit || Infinity) : [] };
      }
      throw new Error('unexpected query');
    },
    getFirestore: () => database,
    limit: value => ({ kind: 'limit', value }),
    onSnapshot(subject, next) {
      if (subject.type === 'document') {
        documentListeners.set(subject.id, next);
        return () => documentListeners.delete(subject.id);
      }
      queryListeners.add(next);
      return () => queryListeners.delete(next);
    },
    orderBy: field => ({ field, kind: 'orderBy' }),
    query(collection, ...constraints) {
      return { collection, constraints, limit: constraints.find(item => item.kind === 'limit')?.value, type: 'query' };
    },
    serverTimestamp: () => ({ type: 'server-timestamp' }),
    startAfter: () => ({ kind: 'startAfter' }),
    updateDoc: async (ref, changes) => {
      events.push(`update:${ref.id}:${changes.status || 'metadata'}`);
      Object.assign(rows.get(ref.id).data, changes);
      emitDocument(ref.id);
    },
    writeBatch() {
      const deletes = [];
      return {
        delete(ref) {
          deletes.push(ref);
        },
        set() {},
        update() {},
        async commit() {
          if (!deletes.length) return;
          deleteBatchNumber += 1;
          events.push(`delete-messages:${deletes.length}`);
          if (failDeleteBatch && deleteBatchNumber === failDeleteBatch) {
            failDeleteBatch = 0;
            throw new Error('injected batch failure');
          }
          deletes.forEach(ref => {
            for (const row of rows.values()) row.messages.delete(ref.id);
          });
        },
      };
    },
  };

  return {
    appApi,
    authApi,
    dbApi,
    events,
    rows,
    emitLimitedQueryWithout(id) {
      const docs = threadDocs().filter(snapshot => snapshot.id !== id);
      queryListeners.forEach(listener => listener({ docs }));
    },
  };
}

async function layerWithFirebase(options = {}) {
  const api = loadTemplate();
  const firebase = firebaseHarness(options);
  const client = await api.createFirebaseClient(
    { firebase: { projectId: 'p' }, prototypeId: 'p' },
    {
      loadModule: async source =>
        source.endsWith('firebase-app.js')
          ? firebase.appApi
          : source.endsWith('firebase-auth.js')
            ? firebase.authApi
            : firebase.dbApi,
    }
  );
  const layer = new api.CommentLayer(
    { prototypeId: 'p' },
    {
      confirmDelete: () => true,
      overview: true,
      store: client.store,
    }
  );
  await layer.start();
  layer.setUser(owner());
  await new Promise(resolve => setTimeout(resolve, 0));
  return { firebase, layer };
}

test('exact owner role is the only capability and alternatives fail closed', async () => {
  const alternatives = [
    [undefined, false],
    [{ user: 'owner' }, true],
    [{ user: 'Owner' }, false],
    [{ user: ' owner ' }, false],
    [{ user: true }, false],
    [{ user: 'reviewer' }, false],
  ];
  for (const [record, expected] of alternatives) {
    const allowed = record === undefined ? {} : { 'owner@example.test': record };
    const { layer } = await layerWithFirebase({ allowed, messages: 0 });
    assert.equal(layer.canDelete(layer.threads[0]), expected, JSON.stringify(record));
    layer.destroy();
  }
});

test('complete deletion is message-first, bounded, parent-last, and idempotent', async () => {
  const { firebase, layer } = await layerWithFirebase({ messages: 901 });
  const thread = layer.threads[0];
  await layer.deleteThread(thread);
  assert.equal(firebase.rows.has('thread-1'), false);
  assert.deepEqual(
    firebase.events.filter(item => item.startsWith('delete-messages:')),
    ['delete-messages:400', 'delete-messages:400', 'delete-messages:101']
  );
  assert.equal(firebase.events.at(-1), 'delete-parent:thread-1');
  assert.equal(layer.threads.length, 0, 'authoritative nonexistence removes the live layer');
  await layer.deleteThread(thread);
  assert.equal(
    firebase.events.filter(item => item === 'delete-parent:thread-1').length,
    1,
    'idempotent retry is a no-op'
  );
  layer.destroy();
});

test('partial deletion persists deleting, refuses interaction, and retry finishes safely', async () => {
  const { firebase, layer } = await layerWithFirebase({ failDeleteBatch: 2, messages: 500 });
  const thread = layer.threads[0];
  await assert.rejects(layer.deleteThread(thread), /injected batch failure/);
  assert.equal(firebase.rows.get('thread-1').data.status, 'deleting');
  assert.equal(layer.threads[0].status, 'deleting');
  await assert.rejects(layer.replyTo(layer.threads[0], 'late reply'), /DELETING/);
  await assert.rejects(layer.resolveThread(layer.threads[0]), /DELETING/);
  await layer.deleteThread(layer.threads[0]);
  assert.equal(firebase.rows.has('thread-1'), false);
  assert.equal(
    firebase.events.filter(item => item.includes(':deleting')).length,
    1,
    'retry does not repeat the transition'
  );
  layer.destroy();
});

test('limited-query removal is not deletion; authoritative document nonexistence is', async () => {
  const { firebase, layer } = await layerWithFirebase({ messages: 0 });
  assert.equal(layer.threads.length, 1);
  firebase.emitLimitedQueryWithout('thread-1');
  await Promise.resolve();
  assert.equal(layer.threads.length, 1, 'merge retains a document that merely left the limited window');
  await layer.deleteThread(layer.threads[0]);
  assert.equal(layer.threads.length, 0, 'document listener settles definitive nonexistence');
  layer.destroy();
});

test('concurrent delete calls share one confirmed operation', async () => {
  const api = loadTemplate();
  const role = deferred();
  let confirmations = 0;
  const layer = new api.CommentLayer(
    { prototypeId: 'p' },
    {
      confirmDelete: () => {
        confirmations += 1;
        return true;
      },
      overview: true,
      roleLookup: () => role.promise,
      store: quietStore([{ id: 't1', status: 'open' }]),
    }
  );
  layer.setUser(owner());
  role.resolve(true);
  await new Promise(resolve => setTimeout(resolve, 0));
  const thread = { id: 't1', status: 'open' };
  layer.threads = [thread];
  const first = layer.deleteThread(thread);
  const second = layer.deleteThread(thread);
  assert.equal(first, second);
  assert.equal(confirmations, 1);
  await assert.rejects(first, /UNAVAILABLE/);
});

test('the Admin apply adapter refuses replies and resolves once a thread is deleting', async () => {
  const writes = [];
  const messageQuery = { kind: 'newest-message-query' };
  const messages = {
    doc: () => ({ id: 'new-message' }),
    orderBy: () => ({ limit: () => messageQuery }),
  };
  const threadRef = { collection: () => messages, id: 't1' };
  const threads = { doc: () => threadRef };
  const database = {
    collection: () => ({ doc: () => ({ collection: () => threads }) }),
    runTransaction: callback =>
      callback({
        create: (...args) => writes.push(['create', ...args]),
        get: async ref =>
          ref === threadRef
            ? { data: () => ({ createdAt: '2026-08-07T12:00:00.000Z', status: 'deleting' }), exists: true }
            : { docs: [], empty: true },
        update: (...args) => writes.push(['update', ...args]),
      }),
  };
  const firebaseAdmin = {
    apps: [],
    credential: { cert: value => value },
    initializeApp() {
      this.apps.push({});
    },
    firestore: Object.assign(() => database, { FieldPath: { documentId: () => '__name__' } }),
  };
  const store = createCommentsStore({ prototypeId: 'p' }, '/credential.json', {
    firebaseAdmin,
    readFileSync: () => JSON.stringify({ project_id: 'p' }),
  });
  const result = await store.reply({ reply: 'late reply', threadId: 't1' }, '2026-08-07T12:00:00.000Z', {
    commit: 'abc',
    round: '1',
  });
  assert.equal(result.state, 'deleting');
  assert.deepEqual(writes, []);
});

test('the emulator runner isolates config, selects the exact suite, and cleans up on success or failure', () => {
  const temporaryRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'comments-runner-test-'));
  const stdout = [];
  const stderr = [];
  let successfulCall;
  try {
    runEmulatorSuite('anchor', {
      processId: 321,
      spawnSync: (binary, args, options) => {
        successfulCall = { args, binary, options };
        const config = JSON.parse(fs.readFileSync(path.join(options.cwd, 'firebase.json'), 'utf8'));
        assert.equal(config.firestore.rules, 'generated/comments.rules');
        assert.deepEqual(config.emulators.firestore, {
          host: '127.0.0.1',
          port: 8521,
          websocketPort: 8522,
        });
        const generatedRules = fs.readFileSync(path.join(options.cwd, 'generated', 'comments.rules'), 'utf8');
        assert.match(generatedRules, /PROTO_COMMENTS_RULES_GENERATED_V1/);
        assert.doesNotMatch(generatedRules, /NON-DEPLOYABLE INPUT|@@REVIEWER_DOMAIN_PREDICATE@@/);
        return { status: 0, stderr: 'emulator warning\n', stdout: 'six tests passed\n' };
      },
      stderr: { write: value => stderr.push(value) },
      stdout: { write: value => stdout.push(value) },
      temporaryRoot,
    });

    assert.match(successfulCall.binary, /node_modules\/.bin\/firebase$/);
    assert.deepEqual(successfulCall.args.slice(0, 8), [
      'emulators:exec',
      '--only',
      'firestore',
      '--project',
      'demo-prototype-comments-anchor-321',
      '--config',
      'firebase.json',
      successfulCall.args[7],
    ]);
    assert.match(successfulCall.args[7], /comment-authoring\.test\.js/);
    assert.match(successfulCall.args[7], /anchor-rules\.emulator\.js/);
    assert.equal(successfulCall.options.env.COMMENT_EMULATOR_PROJECT, 'demo-prototype-comments-anchor-321');
    assert.equal(fs.existsSync(successfulCall.options.cwd), false, 'the isolated directory is removed after success');
    assert.deepEqual(stdout, ['six tests passed\n']);
    assert.deepEqual(stderr, ['emulator warning\n']);

    let failedDirectory;
    assert.throws(
      () =>
        runEmulatorSuite('owner', {
          processId: 322,
          spawnSync: (_binary, _args, options) => {
            failedDirectory = options.cwd;
            return { status: 9, stderr: '', stdout: '' };
          },
          stderr: { write() {} },
          stdout: { write() {} },
          temporaryRoot,
        }),
      /suite owner failed with exit 9/
    );
    assert.equal(fs.existsSync(failedDirectory), false, 'the isolated directory is removed after failure');
    assert.throws(() => runEmulatorSuite('missing'), /Unknown comments emulator suite: missing/);
  } finally {
    fs.rmSync(temporaryRoot, { force: true, recursive: true });
  }
});
