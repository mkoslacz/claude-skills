'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const comments = require('../../comments.js');

const TEMPLATE_PATH = path.resolve(__dirname, '..', '..', '..', 'templates', 'proto-comments.js');
const SCHEMA_PATH = path.resolve(__dirname, '..', '..', '..', 'templates', 'comments.config.schema.json');

function validConfig() {
  return {
    prototypeId: 'prototype-comments-test',
    prototypeUrl: 'https://example.test/prototype/',
    firebase: {
      apiKey: 'public-api-key',
      authDomain: 'prototype-comments-test.firebaseapp.com',
      projectId: 'prototype-comments-test',
      appId: '1:123:web:abc',
    },
    allowedEmailDomains: ['example.test'],
    stateKeys: ['language', 'viewport'],
  };
}

function temporaryProject(t) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'comments-config-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  return directory;
}

function copySchema(project) {
  fs.copyFileSync(SCHEMA_PATH, path.join(project, comments.COMMENTS_CONFIG_SCHEMA_FILE));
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
  const context = {
    URL,
    URLSearchParams,
    document: {},
    history: { replaceState() {} },
    location,
    setTimeout,
    window: browser,
  };
  vm.runInNewContext(fs.readFileSync(TEMPLATE_PATH, 'utf8'), context, { filename: TEMPLATE_PATH });
  return browser.protoComments.__test;
}

test('the CLI accepts only the declared JSON configuration contract', t => {
  const project = temporaryProject(t);
  const config = validConfig();
  copySchema(project);
  fs.writeFileSync(path.join(project, comments.COMMENTS_CONFIG_FILE), JSON.stringify(config));

  assert.deepEqual(comments.loadPrototypeConfig(project), config);
  const schema = comments.loadCommentsConfigSchema(project);
  assert.throws(
    () => comments.validateCommentsConfig({ ...config, credentialPath: '/private/key.json' }, schema),
    /COMMENTS_CONFIG_INVALID: comments config.credentialPath is not allowed/
  );
  assert.throws(
    () =>
      comments.validateCommentsConfig({ ...config, firebase: { ...config.firebase, privateKey: 'secret' } }, schema),
    /COMMENTS_CONFIG_INVALID: comments config.firebase.privateKey is not allowed/
  );
});

test('missing legacy files and malicious bytes under the JSON path never reach credentials or Firebase', async t => {
  const project = temporaryProject(t);
  const legacyPath = path.join(project, 'comments.config.js');
  fs.writeFileSync(legacyPath, 'globalThis.__commentsConfigExecuted = true;');
  const fileSystem = {
    existsSync: fs.existsSync,
    readFileSync: fs.readFileSync,
    statSync() {
      throw new Error('credential path was touched');
    },
  };
  let firebaseCalls = 0;
  delete globalThis.__commentsConfigExecuted;

  await assert.rejects(
    comments.run(['dump'], {
      projectRoot: project,
      fileSystem,
      environment: { FIREBASE_SERVICE_ACCOUNT: '/private/service-account.json' },
      createCommentsStore() {
        firebaseCalls += 1;
        throw new Error('Firebase was touched');
      },
    }),
    /COMMENTS_CONFIG_MISSING/
  );
  assert.equal(globalThis.__commentsConfigExecuted, undefined);
  assert.equal(firebaseCalls, 0);

  copySchema(project);
  fs.writeFileSync(path.join(project, comments.COMMENTS_CONFIG_FILE), 'globalThis.__commentsConfigExecuted = true;');
  await assert.rejects(
    comments.run(['dump'], {
      projectRoot: project,
      fileSystem,
      environment: { FIREBASE_SERVICE_ACCOUNT: '/private/service-account.json' },
      createCommentsStore() {
        firebaseCalls += 1;
      },
    }),
    /COMMENTS_CONFIG_INVALID_JSON/
  );
  assert.equal(globalThis.__commentsConfigExecuted, undefined);
  assert.equal(firebaseCalls, 0);
});

test('the browser validates the same inert contract and treats a missing JSON document as opt-in', async () => {
  const api = browserTestApi();
  const config = validConfig();
  const schema = JSON.parse(fs.readFileSync(SCHEMA_PATH, 'utf8'));

  assert.deepEqual(JSON.parse(JSON.stringify(api.validateCommentsConfig(config, schema))), config);
  assert.deepEqual(JSON.parse(JSON.stringify(await api.loadCommentsConfig({ config, schema }))), config);
  const fetched = [];
  assert.deepEqual(
    JSON.parse(
      JSON.stringify(
        await api.loadCommentsConfig({
          fetchConfig: async url => {
            fetched.push(url);
            return {
              ok: true,
              status: 200,
              json: async () => (url === api.COMMENTS_CONFIG_FILE ? config : schema),
            };
          },
        })
      )
    ),
    config
  );
  assert.deepEqual(fetched, [api.COMMENTS_CONFIG_FILE, api.COMMENTS_CONFIG_SCHEMA_FILE]);
  await assert.rejects(
    api.loadCommentsConfig({
      schema,
      fetchConfig: async () => ({
        ok: true,
        status: 200,
        json: async () => ({ ...config, unexpected: true }),
      }),
    }),
    /COMMENTS_CONFIG_INVALID: comments config.unexpected is not allowed/
  );
  assert.equal(await api.loadCommentsConfig({ fetchConfig: async () => ({ ok: false, status: 404 }) }), null);
});
