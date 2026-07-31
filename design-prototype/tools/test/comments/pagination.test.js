'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const { createCommentsStore, formatDump, parseArgs } = require('../../comments.js');

const TEMPLATE_PATH = path.resolve(__dirname, '..', '..', '..', 'templates', 'proto-comments.js');
const TIED_AT = '2025-01-01T00:00:00.000Z';

function timestamp(value) {
  if (
    value &&
    typeof value === 'object' &&
    Number.isSafeInteger(value.seconds) &&
    Number.isSafeInteger(value.nanoseconds)
  ) {
    return value;
  }
  return { toDate: () => new Date(value) };
}

function timestampValue(value) {
  if (typeof value === 'string') return value;
  if (value && Number.isSafeInteger(value.seconds) && Number.isSafeInteger(value.nanoseconds)) {
    return `${String(value.seconds).padStart(16, '0')}.${String(value.nanoseconds).padStart(9, '0')}`;
  }
  if (value && typeof value.toDate === 'function') return value.toDate().toISOString();
  if (value instanceof Date) return value.toISOString();
  return String(value);
}

function serialisedCursor(id, createdAt, timestampOverride = null) {
  const milliseconds = Date.parse(createdAt);
  const seconds = Math.floor(milliseconds / 1000);
  return {
    createdAt,
    id,
    timestamp: timestampOverride || {
      nanoseconds: (milliseconds - seconds * 1000) * 1_000_000,
      seconds,
    },
  };
}

function nanosecondTimestamp(seconds, nanoseconds) {
  return {
    nanoseconds,
    seconds,
    toDate: () => new Date(seconds * 1000 + Math.floor(nanoseconds / 1_000_000)),
  };
}

function compareSnapshots(left, right) {
  return (
    timestampValue(left.data().createdAt).localeCompare(timestampValue(right.data().createdAt)) ||
    left.id.localeCompare(right.id)
  );
}

function threadData(id, createdAt) {
  return {
    anchor: {
      label: id,
      lang: 'en',
      page: 'index.html',
      state: {},
      text: id,
      viewport: 'desktop',
    },
    createdAt: timestamp(createdAt),
    orphaned: false,
    status: 'open',
    updatedAt: createdAt,
  };
}

function messageSnapshot(id, createdAt) {
  return {
    id,
    data: () => ({
      author: { name: 'Reviewer' },
      body: `message ${id}`,
      createdAt: timestamp(createdAt),
    }),
  };
}

function waitForRead(metrics, onRead) {
  metrics.activeMessageReads += 1;
  metrics.maxMessageReads = Math.max(metrics.maxMessageReads, metrics.activeMessageReads);
  return Promise.resolve(onRead && onRead()).finally(() => {
    metrics.activeMessageReads -= 1;
  });
}

function makeCliFirebase(threadRows, metrics, options = {}) {
  metrics.activeMessageReads ||= 0;
  metrics.maxMessageReads ||= 0;
  metrics.messageReads ||= 0;
  metrics.threadQueries ||= [];
  metrics.messageQueries ||= [];

  function makeQuery(documents, recordQuery) {
    const state = { cursor: null, limit: Infinity, orderBy: [] };
    return {
      get: async () => {
        await recordQuery({
          cursor: state.cursor && { id: state.cursor.id, createdAt: timestampValue(state.cursor.createdAt) },
          limit: state.limit,
          orderBy: [...state.orderBy],
        });
        const page = documents
          .filter(
            snapshot =>
              !state.cursor ||
              compareSnapshots(snapshot, {
                data: () => ({ createdAt: state.cursor.createdAt }),
                id: state.cursor.id,
              }) > 0
          )
          .slice(0, state.limit);
        return { docs: page };
      },
      limit(value) {
        state.limit = value;
        return this;
      },
      orderBy(value) {
        state.orderBy.push(value);
        return this;
      },
      startAfter(createdAt, id) {
        state.cursor = { createdAt, id };
        return this;
      },
    };
  }

  const threadSnapshots = threadRows.map(row => {
    const orderedMessages = [...row.messages].sort(compareSnapshots);
    const snapshot = {
      data: () => row.data,
      id: row.id,
      ref: {
        collection(name) {
          assert.equal(name, 'messages');
          return {
            orderBy(field) {
              return makeQuery(orderedMessages, query => {
                metrics.messageReads += 1;
                metrics.messageQueries.push({ ...query, threadId: row.id });
                return waitForRead(metrics, options.onMessageRead);
              }).orderBy(field);
            },
          };
        },
      },
    };
    return snapshot;
  });
  const ordered = [...threadSnapshots].sort(compareSnapshots);

  const threads = {
    doc: () => ({ id: 'unused' }),
    orderBy(field) {
      return makeQuery(ordered, query => metrics.threadQueries.push(query)).orderBy(field);
    },
  };
  const database = {
    collection(name) {
      assert.equal(name, 'prototypes');
      return { doc: () => ({ collection: () => threads }) };
    },
  };
  const firestore = () => database;
  firestore.FieldPath = { documentId: () => '__document_id__' };

  return {
    apps: [],
    credential: { cert: serviceAccount => ({ serviceAccount }) },
    firestore,
    initializeApp(options) {
      this.apps.push(options);
    },
  };
}

function createCliStore(threadRows, metrics, dependencies = {}) {
  const { firebaseOptions = {}, ...storeDependencies } = dependencies;
  return createCommentsStore(browserConfig(), '/not-a-real-service-account.json', {
    firebaseAdmin: makeCliFirebase(threadRows, metrics, firebaseOptions),
    readFileSync: () => JSON.stringify({ project_id: 'prototype-comments-test' }),
    ...storeDependencies,
  });
}

function browserTestApi() {
  const browser = {
    __PROTO_COMMENTS_TESTING__: true,
    console: { info() {} },
    fetch: async () => ({ ok: false, status: 404 }),
  };
  const location = {
    hash: '',
    href: 'https://example.test/prototype/index.html',
    protocol: 'https:',
    search: '',
  };
  browser.location = location;
  vm.runInNewContext(
    fs.readFileSync(TEMPLATE_PATH, 'utf8'),
    {
      URL,
      URLSearchParams,
      document: {},
      history: { replaceState() {} },
      location,
      setTimeout,
      window: browser,
    },
    { filename: TEMPLATE_PATH }
  );
  return browser.protoComments.__test;
}

function browserConfig() {
  return {
    firebase: {
      apiKey: 'public-api-key',
      appId: '1:123:web:abc',
      authDomain: 'prototype-comments-test.firebaseapp.com',
      projectId: 'prototype-comments-test',
    },
    prototypeId: 'prototype-comments-test',
  };
}

function makeBrowserModules(threadRows, metrics) {
  const threadSnapshots = new Map();
  threadRows.forEach(row => {
    const ref = { id: row.id, kind: 'thread' };
    const snapshot = {
      data: () => row.data,
      exists: () => true,
      id: row.id,
      ref,
    };
    threadSnapshots.set(row.id, snapshot);
  });
  const database = { kind: 'database' };
  const threads = { kind: 'threads' };
  let subscription = null;

  function orderedThreads() {
    return [...threadSnapshots.values()].sort(compareSnapshots);
  }

  function queryPage(query) {
    const constraints = query.constraints || [];
    const limit = constraints.find(item => item.kind === 'limit');
    const cursor = constraints.find(item => item.kind === 'startAfter');
    const page = orderedThreads()
      .filter(
        snapshot =>
          !cursor ||
          compareSnapshots(snapshot, {
            data: () => ({ createdAt: cursor.createdAt }),
            id: cursor.id,
          }) > 0
      )
      .slice(0, limit ? limit.value : Infinity);
    metrics.threadQueries.push({
      cursor: cursor && { id: cursor.id, createdAt: timestampValue(cursor.createdAt) },
      limit: limit && limit.value,
      orderBy: constraints.filter(item => item.kind === 'orderBy').map(item => item.field),
    });
    return { docs: page };
  }

  const dbApi = {
    collection(parent, ...parts) {
      if (parent === database) {
        assert.deepEqual(parts, ['prototypes', 'prototype-comments-test', 'threads']);
        return threads;
      }
      if (parent && parent.kind === 'thread') {
        assert.deepEqual(parts, ['messages']);
        return { kind: 'messages', threadId: parent.id };
      }
      throw new Error('unexpected collection reference');
    },
    doc(collection, id) {
      if (collection === threads && id) return threadSnapshots.get(id).ref;
      if (collection === threads) return { id: 'new-thread', kind: 'thread' };
      if (collection && collection.kind === 'messages') return { id: 'new-message', kind: 'message' };
      throw new Error('unexpected document reference');
    },
    documentId() {
      return '__document_id__';
    },
    getDoc: async ref => threadSnapshots.get(ref.id),
    getDocs: async query => {
      if (query.collection.kind === 'threads') return queryPage(query);
      assert.equal(query.collection.kind, 'messages');
      metrics.messageReads += 1;
      await waitForRead(metrics);
      return { docs: threadRows.find(row => row.id === query.collection.threadId).messages };
    },
    getFirestore() {
      return database;
    },
    limit(value) {
      return { kind: 'limit', value };
    },
    onSnapshot(query, onChange, onError) {
      subscription = { onChange, onError, query };
      return () => {
        subscription = null;
      };
    },
    orderBy(field) {
      return { field, kind: 'orderBy' };
    },
    query(collection, ...constraints) {
      return { collection, constraints };
    },
    startAfter(createdAt, id) {
      return { createdAt, id, kind: 'startAfter' };
    },
    updateDoc: async () => {},
    writeBatch() {
      return { commit: async () => {}, set() {}, update() {} };
    },
  };

  return {
    appApi: {
      getApps: () => [],
      initializeApp(config) {
        metrics.initializedConfig = config;
        return { options: config };
      },
    },
    authApi: {
      getAuth: () => ({}),
      onAuthStateChanged: () => () => {},
    },
    dbApi,
    emitSubscription: async () => {
      assert.ok(subscription, 'a browser subscription should be active');
      return subscription.onChange(await dbApi.getDocs(subscription.query));
    },
    mutateThread(id, changes) {
      Object.assign(threadRows.find(row => row.id === id).data, changes);
    },
  };
}

test('CLI walks tied-timestamp pages with paged message details and keeps a complete deterministic dump', async () => {
  const metrics = { activeMessageReads: 0, maxMessageReads: 0, messageReads: 0, threadQueries: [] };
  const rows = [
    ['thread-e', '2025-01-03T00:00:00.000Z'],
    ['thread-b', TIED_AT],
    ['thread-d', '2025-01-02T00:00:00.000Z'],
    ['thread-a', TIED_AT],
    ['thread-c', '2025-01-02T00:00:00.000Z'],
  ].map(([id, createdAt]) => ({
    data: threadData(id, createdAt),
    id,
    messages: [messageSnapshot(`message-${id}`, createdAt)],
  }));
  const store = createCommentsStore(browserConfig(), '/not-a-real-service-account.json', {
    firebaseAdmin: makeCliFirebase(rows, metrics),
    readFileSync: () => JSON.stringify({ project_id: 'prototype-comments-test' }),
    threadPageSize: 2,
  });

  const result = await store.list();
  assert.equal(result.state, 'complete');
  assert.equal(result.scope.mode, 'bounded');
  const listed = result.threads;
  assert.deepEqual(
    listed.map(thread => thread.id),
    ['thread-a', 'thread-b', 'thread-c', 'thread-d', 'thread-e']
  );
  assert.deepEqual(
    metrics.threadQueries.map(query => query.cursor),
    [null, { createdAt: TIED_AT, id: 'thread-b' }, { createdAt: '2025-01-02T00:00:00.000Z', id: 'thread-d' }]
  );
  assert.ok(metrics.threadQueries.every(query => query.limit === 2));
  assert.ok(metrics.threadQueries.every(query => query.orderBy.join(',') === 'createdAt,__document_id__'));
  assert.equal(metrics.messageReads, 5);
  assert.ok(metrics.messageQueries.every(query => query.limit === 100));
  assert.ok(metrics.messageQueries.every(query => query.orderBy.join(',') === 'createdAt,__document_id__'));
  assert.equal(metrics.maxMessageReads, 1, 'budget accounting keeps detail traversal deterministic');

  const dump = formatDump(result, {
    commit: 'test-commit',
    config: browserConfig(),
    generatedAt: '2025-01-04T00:00:00.000Z',
  });
  const positions = listed.map(thread => dump.indexOf(`Thread \`${thread.id}\``));
  assert.ok(positions.every(position => position >= 0));
  assert.deepEqual(
    [...positions].sort((left, right) => left - right),
    positions
  );
  assert.match(dump, /Bounded retrieval completed/);
});

test('CLI reports a message-bound partial result with a stable resume cursor', async () => {
  const metrics = {};
  const rows = [
    {
      data: threadData('thread-a', TIED_AT),
      id: 'thread-a',
      messages: Array.from({ length: 5 }, (_value, index) =>
        messageSnapshot(`message-${index + 1}`, `2025-01-01T00:00:0${index + 1}.000Z`)
      ),
    },
  ];
  const store = createCliStore(rows, metrics);
  const scope = { maxMessages: 3, maxThreads: 2, messagePageSize: 2, threadPageSize: 2 };

  const partial = await store.list(scope);
  assert.equal(partial.state, 'partial');
  assert.equal(partial.reason, 'message_limit');
  assert.deepEqual(
    partial.threads.map(thread => thread.id),
    ['thread-a']
  );
  assert.deepEqual(
    partial.threads[0].messages.map(message => message.id),
    ['message-1', 'message-2', 'message-3']
  );
  assert.deepEqual(partial.threadStates, { 'thread-a': { reason: 'message_limit', state: 'partial' } });
  assert.deepEqual(partial.resume, {
    message: {
      messageCursor: serialisedCursor('message-3', '2025-01-01T00:00:03.000Z'),
      threadCursor: serialisedCursor('thread-a', TIED_AT),
    },
    threadCursor: null,
    version: 1,
  });
  assert.deepEqual(
    metrics.messageQueries.map(query => query.limit),
    [2, 1]
  );
  assert.deepEqual(metrics.messageQueries[1].cursor, { createdAt: '2025-01-01T00:00:02.000Z', id: 'message-2' });

  const dump = formatDump(partial, { config: browserConfig(), generatedAt: '2025-01-02T00:00:00.000Z' });
  assert.match(dump, /Partial retrieval:.*message_limit/);
  assert.match(dump, /not a complete export/);
  assert.match(dump, /Partial thread detail/);

  const resumed = await store.list({ ...scope, resume: partial.resume });
  assert.equal(resumed.state, 'complete');
  assert.deepEqual(
    resumed.threads.map(thread => thread.id),
    ['thread-a']
  );
  assert.deepEqual(
    resumed.threads[0].messages.map(message => message.id),
    ['message-4', 'message-5']
  );
});

test('resume preserves Firestore nanoseconds instead of collapsing a sub-millisecond message cursor', async () => {
  const seconds = 1_735_689_600;
  const early = nanosecondTimestamp(seconds, 100);
  const later = nanosecondTimestamp(seconds, 900_000);
  const rows = [
    {
      data: threadData('thread-a', early),
      id: 'thread-a',
      messages: [messageSnapshot('message-a-later', later), messageSnapshot('message-z-early', early)],
    },
  ];
  const store = createCliStore(
    rows,
    {},
    {
      cursorValueFromSerialized(cursor) {
        return nanosecondTimestamp(cursor.timestamp.seconds, cursor.timestamp.nanoseconds);
      },
    }
  );
  const partial = await store.list({ maxMessages: 1, maxThreads: 2, messagePageSize: 1 });
  assert.equal(partial.state, 'partial');
  assert.equal(partial.resume.message.messageCursor.timestamp.nanoseconds, 100);
  assert.deepEqual(
    partial.threads[0].messages.map(message => message.id),
    ['message-z-early']
  );

  const resumed = await store.list({
    maxMessages: 2,
    maxThreads: 2,
    messagePageSize: 1,
    resume: partial.resume,
  });
  assert.equal(resumed.state, 'complete');
  assert.deepEqual(
    resumed.threads[0].messages.map(message => message.id),
    ['message-a-later']
  );
});

test('CLI applies page, thread, and buffered-output budgets before an unbounded read can occur', async () => {
  const pageMetrics = {};
  const messages = Array.from({ length: 3 }, (_value, index) =>
    messageSnapshot(`message-${index + 1}`, `2025-01-01T00:00:0${index + 1}.000Z`)
  );
  const pageStore = createCliStore([{ data: threadData('thread-a', TIED_AT), id: 'thread-a', messages }], pageMetrics);
  const pageLimited = await pageStore.list({ maxPages: 2, maxThreads: 4, messagePageSize: 1, threadPageSize: 1 });
  assert.equal(pageLimited.state, 'partial');
  assert.equal(pageLimited.reason, 'page_limit');
  assert.equal(pageLimited.counts.pages, 2);
  assert.deepEqual(
    pageLimited.threads[0].messages.map(message => message.id),
    ['message-1']
  );
  assert.deepEqual(
    pageMetrics.messageQueries.map(query => query.limit),
    [1]
  );

  const threadMetrics = {};
  const emptyRows = ['thread-a', 'thread-b', 'thread-c'].map(id => ({
    data: threadData(id, TIED_AT),
    id,
    messages: [],
  }));
  const threadStore = createCliStore(emptyRows, threadMetrics);
  const threadLimited = await threadStore.list({ maxThreads: 2, threadPageSize: 3 });
  assert.equal(threadLimited.state, 'partial');
  assert.equal(threadLimited.reason, 'thread_limit');
  assert.deepEqual(
    threadLimited.threads.map(thread => thread.id),
    ['thread-a', 'thread-b']
  );
  assert.equal(threadLimited.resume.threadCursor.id, 'thread-b');

  const bufferMetrics = {};
  const bufferStore = createCliStore(
    [{ data: threadData('thread-a', TIED_AT), id: 'thread-a', messages }],
    bufferMetrics
  );
  const bufferLimited = await bufferStore.list({ maxBufferedItems: 2, maxThreads: 4, messagePageSize: 3 });
  assert.equal(bufferLimited.state, 'partial');
  assert.equal(bufferLimited.reason, 'buffer_limit');
  assert.equal(bufferLimited.counts.bufferedItems, 2);
  assert.deepEqual(
    bufferLimited.threads[0].messages.map(message => message.id),
    ['message-1']
  );
  assert.equal(bufferMetrics.messageQueries[0].limit, 1);
});

test('CLI gives empty threads a complete result and stops on a controllable deadline while details are in flight', async () => {
  const emptyStore = createCliStore([{ data: threadData('empty', TIED_AT), id: 'empty', messages: [] }], {});
  const empty = await emptyStore.list({ maxThreads: 2 });
  assert.equal(empty.state, 'complete');
  assert.deepEqual(empty.threads, [
    {
      ...threadData('empty', TIED_AT),
      createdAt: TIED_AT,
      id: 'empty',
      messages: [],
    },
  ]);

  let clock = 0;
  const deadlineStore = createCliStore(
    [{ data: threadData('thread-a', TIED_AT), id: 'thread-a', messages: [messageSnapshot('message-1', TIED_AT)] }],
    {},
    {
      firebaseOptions: {
        onMessageRead() {
          clock = 25;
        },
      },
      now: () => clock,
    }
  );
  const deadline = await deadlineStore.list({ deadlineMs: 10, maxThreads: 2 });
  assert.equal(deadline.state, 'partial');
  assert.equal(deadline.reason, 'deadline');
  assert.deepEqual(deadline.threads, []);
  assert.deepEqual(deadline.resume.message, {
    messageCursor: null,
    threadCursor: serialisedCursor('thread-a', TIED_AT),
  });

  let requestStarted = false;
  let timerCancelled = false;
  let timerCalls = 0;
  const never = new Promise(() => {});
  const hungStore = createCliStore(
    [{ data: threadData('thread-a', TIED_AT), id: 'thread-a', messages: [messageSnapshot('message-1', TIED_AT)] }],
    {},
    {
      clearTimeout(timer) {
        timerCancelled ||= timer === 'deadline-timer-2';
      },
      firebaseOptions: {
        onMessageRead() {
          requestStarted = true;
          return never;
        },
      },
      now: () => 0,
      setTimeout(callback) {
        timerCalls += 1;
        if (timerCalls === 2) Promise.resolve().then(callback);
        return `deadline-timer-${timerCalls}`;
      },
    }
  );
  const hung = await hungStore.list({ deadlineMs: 10, maxThreads: 2 });
  assert.equal(requestStarted, true);
  assert.equal(timerCancelled, true);
  assert.equal(hung.state, 'partial');
  assert.equal(hung.reason, 'deadline');
  assert.deepEqual(hung.threads, []);
});

test('exhaustive retrieval is a deliberate CLI option and remains visible in its result and dump', async () => {
  const options = parseArgs([
    'dump',
    '--exhaustive',
    '--max-threads',
    '1',
    '--max-messages',
    '1',
    '--max-pages',
    '1',
    '--max-buffered-items',
    '1',
    '--deadline-ms',
    '1',
  ]);
  assert.equal(options.retrievalScope.exhaustive, true);
  assert.equal(options.retrievalScope.maxThreads, 1);

  const rows = ['thread-a', 'thread-b'].map(id => ({
    data: threadData(id, TIED_AT),
    id,
    messages: [messageSnapshot(`message-${id}`, TIED_AT)],
  }));
  const result = await createCliStore(rows, {}).list({ ...options.retrievalScope, threadPageSize: 1 });
  assert.equal(result.state, 'complete');
  assert.equal(result.scope.mode, 'exhaustive');
  assert.deepEqual(
    result.threads.map(thread => thread.id),
    ['thread-a', 'thread-b']
  );
  assert.match(formatDump(result, { config: browserConfig() }), /Exhaustive export/);
});

test('browser preserves a tied cursor across subscription updates, keeps reads shallow, and caps on-demand details', async () => {
  const metrics = { activeMessageReads: 0, maxMessageReads: 0, messageReads: 0, threadQueries: [] };
  const rows = Array.from({ length: 151 }, (_value, index) => {
    const id = `thread-${String(index).padStart(3, '0')}`;
    return {
      data: threadData(id, TIED_AT),
      id,
      messages: [messageSnapshot(`message-${id}`, TIED_AT)],
    };
  }).reverse();
  const modules = makeBrowserModules(rows, metrics);
  const api = browserTestApi();
  const client = await api.createFirebaseClient(browserConfig(), {
    loadModule: async source => {
      if (source.endsWith('firebase-app.js')) return modules.appApi;
      if (source.endsWith('firebase-auth.js')) return modules.authApi;
      if (source.endsWith('firebase-firestore.js')) return modules.dbApi;
      throw new Error(`unexpected module ${source}`);
    },
  });

  assert.deepEqual(JSON.parse(JSON.stringify(metrics.initializedConfig)), browserConfig().firebase);
  const initial = await client.store.list();
  assert.equal(initial.length, 50);
  assert.deepEqual(
    initial.map(thread => thread.id),
    Array.from({ length: 50 }, (_value, index) => `thread-${String(index).padStart(3, '0')}`)
  );
  assert.equal(metrics.messageReads, 0, 'summary listing must not read a message subcollection');
  assert.equal(api.hasNextPage(client.store), true);

  const updates = [];
  client.store.subscribe(threads => updates.push(threads), assert.fail);
  await modules.emitSubscription();
  modules.mutateThread('thread-150', { status: 'resolved', updatedAt: '2025-01-02T00:00:00.000Z' });
  await modules.emitSubscription();
  assert.equal(updates.length, 2);
  assert.equal(
    updates[1].some(thread => thread.id === 'thread-150'),
    false
  );
  assert.equal(metrics.messageReads, 0, 'subscription updates must remain summary-only');

  const secondPage = await api.loadNextPage(client.store);
  assert.deepEqual(
    secondPage.map(thread => thread.id),
    Array.from({ length: 50 }, (_value, index) => `thread-${String(index + 50).padStart(3, '0')}`)
  );

  await modules.emitSubscription();
  const thirdPage = await api.loadNextPage(client.store);
  assert.deepEqual(
    thirdPage.map(thread => thread.id),
    Array.from({ length: 50 }, (_value, index) => `thread-${String(index + 100).padStart(3, '0')}`)
  );
  assert.equal(new Set(thirdPage.map(thread => thread.id)).size, thirdPage.length);

  const fourthPage = await api.loadNextPage(client.store);
  assert.deepEqual(
    fourthPage.map(thread => thread.id),
    ['thread-150']
  );
  assert.equal(fourthPage[0].status, 'resolved');
  assert.equal(api.hasNextPage(client.store), false);
  assert.equal(metrics.messageReads, 0, 'later summary pages must not fetch details');
  assert.ok(metrics.threadQueries.every(query => query.limit === 50));
  assert.ok(metrics.threadQueries.every(query => query.orderBy.join(',') === 'createdAt,__document_id__'));
  assert.deepEqual(
    metrics.threadQueries.filter(query => query.cursor).map(query => query.cursor),
    [
      { createdAt: TIED_AT, id: 'thread-049' },
      { createdAt: TIED_AT, id: 'thread-099' },
      { createdAt: TIED_AT, id: 'thread-149' },
    ]
  );

  const details = await Promise.all(initial.slice(0, 7).map(thread => api.loadThreadDetail(client.store, thread.id)));
  assert.deepEqual(
    details.map(thread => thread.id),
    initial.slice(0, 7).map(thread => thread.id)
  );
  assert.equal(metrics.messageReads, 7);
  assert.ok(metrics.maxMessageReads <= api.DETAIL_CONCURRENCY, `peak detail reads was ${metrics.maxMessageReads}`);
  assert.ok(metrics.maxMessageReads > 1, 'the fake makes the browser detail limiter observable');
});
