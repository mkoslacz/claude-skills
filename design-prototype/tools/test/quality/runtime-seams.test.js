'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const { createCommentsStore, currentCommit } = require('../../comments.js');
const { ToolError, captureEntries } = require('../../build-usecases.js');

function timestamp(value) {
  return { toDate: () => new Date(value) };
}

function timestampValue(value) {
  if (value && typeof value.toDate === 'function') return value.toDate().toISOString();
  if (value instanceof Date) return value.toISOString();
  return String(value);
}

function compareSnapshots(left, right) {
  return (
    timestampValue(left.data().createdAt).localeCompare(timestampValue(right.data().createdAt)) ||
    left.id.localeCompare(right.id)
  );
}

function pagedCollection(documents) {
  const ordered = [...documents].sort(compareSnapshots);
  return {
    orderBy() {
      const state = { cursor: null, limit: Infinity };
      return {
        get: async () => ({
          docs: ordered
            .filter(
              document =>
                !state.cursor ||
                compareSnapshots(document, {
                  data: () => ({ createdAt: state.cursor.createdAt }),
                  id: state.cursor.id,
                }) > 0
            )
            .slice(0, state.limit),
        }),
        limit(value) {
          state.limit = value;
          return this;
        },
        orderBy() {
          return this;
        },
        startAfter(createdAt, id) {
          state.cursor = { createdAt, id };
          return this;
        },
      };
    },
  };
}

function fakeThread(id, createdAt, messages) {
  const messageDocuments = messages.map(message => ({
    id: message.id,
    data: () => ({ ...message, createdAt: timestamp(message.createdAt) }),
  }));
  return {
    id,
    data: () => ({ createdAt: timestamp(createdAt), status: 'open' }),
    ref: {
      collection: name => {
        assert.equal(name, 'messages');
        return pagedCollection(messageDocuments);
      },
    },
  };
}

test('comments store uses a fake Firebase boundary and never needs credentials or a network', async () => {
  const initialized = [];
  const threadCollection = {
    ...pagedCollection([
      fakeThread('later', '2025-01-02T00:00:00.000Z', [
        { id: 'message-b', createdAt: '2025-01-02T00:00:02.000Z', body: 'second' },
        { id: 'message-a', createdAt: '2025-01-02T00:00:01.000Z', body: 'first' },
      ]),
      fakeThread('earlier', '2025-01-01T00:00:00.000Z', []),
    ]),
    doc: () => ({ id: 'unused' }),
  };
  const database = {
    collection: name => {
      assert.equal(name, 'prototypes');
      return {
        doc: prototypeId => {
          assert.equal(prototypeId, 'prototype-test');
          return { collection: () => threadCollection };
        },
      };
    },
  };
  const firebaseAdmin = {
    apps: [],
    credential: { cert: serviceAccount => ({ serviceAccount }) },
    initializeApp(options) {
      initialized.push(options);
      this.apps.push(options);
    },
    firestore: () => database,
  };

  const store = createCommentsStore({ prototypeId: 'prototype-test' }, '/not-a-real-service-account.json', {
    firebaseAdmin,
    readFileSync: () => JSON.stringify({ project_id: 'fake-project' }),
  });
  const result = await store.list();
  const threads = result.threads;

  assert.equal(initialized.length, 1);
  assert.equal(initialized[0].projectId, 'fake-project');
  assert.equal(result.state, 'complete');
  assert.deepEqual(
    threads.map(thread => thread.id),
    ['earlier', 'later']
  );
  assert.deepEqual(
    threads[1].messages.map(message => message.id),
    ['message-a', 'message-b']
  );
});

test('currentCommit delegates only to the injected Git seam', () => {
  const calls = [];

  const commit = currentCommit('/prototype', {
    execFileSync(command, args, options) {
      calls.push({ command, args, options });
      return '0123456789abcdef\n';
    },
  });

  assert.equal(commit, '0123456789abcdef');
  assert.deepEqual(calls, [
    {
      command: 'git',
      args: ['-C', '/prototype', 'rev-parse', 'HEAD'],
      options: { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] },
    },
  ]);
});

function captureHarness(t, page) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'design-prototype-tools-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const chrome = path.join(directory, 'fake-chrome');
  fs.writeFileSync(chrome, 'not executable, never launched');
  const root = path.join(directory, 'prototype');
  fs.mkdirSync(root);
  const output = path.join(root, 'docs', 'usecases.md');
  const events = [];
  const browser = {
    close: async () => events.push('browser.close'),
    newPage: async () => page(events),
  };
  return {
    chrome,
    events,
    root,
    run: () =>
      captureEntries(
        [
          {
            id: 'checkout',
            screens: [{ screen: 'checkout.html', viewport: 'desktop', width: 1280 }],
            state: { language: 'en' },
          },
        ],
        root,
        output,
        {
          captureTimeoutMs: 50,
          chrome,
          loadPuppeteer: () => ({
            launch: async options => {
              events.push(`browser.launch:${options.executablePath}`);
              return browser;
            },
          }),
        }
      ),
  };
}

// The font-readiness and scroll-height evaluations sit between two timeout-wrapped
// neighbours. Unwrapped they inherit puppeteer's 180 s protocolTimeout instead of the
// per-capture budget, so a page that never settles hangs the tool rather than failing
// it. Each evaluation is stalled on its own, so wrapping only the first cannot pass.
//
// The 50 ms capture budget is what the assertion reads; the 5 s per-test bound is what
// makes an unwrapped evaluation a RED run rather than a stalled one — a bare `await` on
// a promise that never settles has nothing left to time it out, so without this the
// regression this test exists to catch would hang `node --test` instead of failing it.
for (const [order, description] of [
  [1, 'the font-readiness evaluation'],
  [2, 'the scroll-height evaluation'],
]) {
  test(`captureEntries bounds ${description} by the per-capture timeout`, { timeout: 5000 }, async t => {
    let evaluateCount = 0;
    // The stall outlives every bound in play and holds the event loop open while it
    // does. A bare `new Promise(() => {})` would let the loop drain instead, and the
    // runner would report the regression as three cancelled siblings rather than as
    // this one test exceeding its own bound.
    const pending = [];
    t.after(() => pending.forEach(clearTimeout));
    const stall = () => new Promise(resolve => pending.push(setTimeout(resolve, 60000)));
    const harness = captureHarness(t, events => ({
      close: async () => events.push('page.close'),
      evaluate: async () => {
        evaluateCount += 1;
        if (evaluateCount === order) return stall();
        return evaluateCount === 2 ? 420 : undefined;
      },
      goto: async url => events.push(`page.goto:${url}`),
      screenshot: async options => fs.writeFileSync(options.path, 'fake-png'),
      setViewport: async viewport => events.push(`page.viewport:${viewport.width}x${viewport.height}`),
    }));

    await assert.rejects(harness.run(), error => {
      assert.ok(error instanceof ToolError, String(error));
      assert.match(error.message, /^capture checkout checkout\.html timed out after 50 ms$/);
      return true;
    });
    assert.equal(evaluateCount, order);
  });
}

test('captureEntries drives a fake browser without launching Chrome', async t => {
  let evaluateCount = 0;
  const harness = captureHarness(t, events => ({
    close: async () => events.push('page.close'),
    evaluate: async () => {
      evaluateCount += 1;
      return evaluateCount === 2 ? 420 : undefined;
    },
    goto: async url => events.push(`page.goto:${url}`),
    screenshot: async options => fs.writeFileSync(options.path, 'fake-png'),
    setViewport: async viewport => events.push(`page.viewport:${viewport.width}x${viewport.height}`),
  }));
  const { chrome, events, root } = harness;

  const captures = await harness.run();

  const target = captures.get('checkout\0checkout.html');
  assert.ok(target);
  assert.ok(fs.existsSync(target));
  assert.deepEqual(events, [
    `browser.launch:${chrome}`,
    'page.viewport:1280x1200',
    `page.goto:file://${path.join(root, 'checkout.html')}?language=en&nopanel=1`,
    'page.viewport:1280x420',
    'page.close',
    'browser.close',
  ]);
});
