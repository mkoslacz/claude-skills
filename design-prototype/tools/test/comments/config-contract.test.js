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

test('CLI and browser accept only canonicalizable literal DNS reviewer domains', () => {
  const api = browserTestApi();
  const schema = JSON.parse(fs.readFileSync(SCHEMA_PATH, 'utf8'));
  const accepted = [
    [['acme.example'], ['acme.example']],
    [['ACME.Example'], ['acme.example']],
    [[], []],
  ];
  for (const [raw, expected] of accepted) {
    const config = { ...validConfig(), allowedEmailDomains: raw };
    assert.deepEqual(comments.validateCommentsConfig(config, schema).allowedEmailDomains, expected);
    assert.deepEqual(
      JSON.parse(JSON.stringify(api.validateCommentsConfig(config, schema).allowedEmailDomains)),
      expected
    );
  }

  const withoutDomains = { ...validConfig() };
  delete withoutDomains.allowedEmailDomains;
  assert.equal(comments.validateCommentsConfig(withoutDomains, schema).allowedEmailDomains, undefined);
  assert.equal(api.validateCommentsConfig(withoutDomains, schema).allowedEmailDomains, undefined);

  const malformed = [
    '',
    ' acme.example',
    'acme.example ',
    'person@acme.example',
    '*.acme.example',
    'acme..example',
    '.acme.example',
    'acme.example.',
    '-acme.example',
    'acme-.example',
    'acme_example.test',
    'acme\\.example',
    'acme(example)',
    'acme|example',
    'acme[.]example',
    'acmé.example',
  ];
  for (const domain of malformed) {
    const config = { ...validConfig(), allowedEmailDomains: [domain] };
    assert.throws(() => comments.validateCommentsConfig(config, schema), /COMMENTS_CONFIG_INVALID/);
    assert.throws(() => api.validateCommentsConfig(config, schema), /COMMENTS_CONFIG_INVALID/);
  }
});

test('canonical duplicate domains and unknown schema formats fail closed in both validators', () => {
  const api = browserTestApi();
  const schema = JSON.parse(fs.readFileSync(SCHEMA_PATH, 'utf8'));
  const duplicate = { ...validConfig(), allowedEmailDomains: ['acme.example', 'ACME.EXAMPLE'] };
  assert.throws(() => comments.validateCommentsConfig(duplicate, schema), /must not contain duplicates/);
  assert.throws(() => api.validateCommentsConfig(duplicate, schema), /must not contain duplicates/);

  const mutatedSchema = JSON.parse(JSON.stringify(schema));
  mutatedSchema.properties.allowedEmailDomains.items.format = 'regex-domain';
  assert.throws(
    () => comments.validateCommentsConfig(validConfig(), mutatedSchema),
    /COMMENTS_CONFIG_SCHEMA_INVALID: .*unsupported format regex-domain/
  );
  assert.throws(
    () => api.validateCommentsConfig(validConfig(), mutatedSchema),
    /COMMENTS_CONFIG_SCHEMA_INVALID: .*unsupported format regex-domain/
  );
});

/* The dump carries reviewer names and email addresses by design, so where it is
   allowed to land is a privacy contract, not a convenience. Both halves are
   driven through the real exported `run`, not through parseArgs: the finding
   these cover was visible in the argument parsing (`--out` clears `defaultOut`,
   so the ignore guard never fired) but what mattered was the file appearing in
   a checkout with nothing ignoring it. */

function dumpProject(t) {
  const enclosing = fs.mkdtempSync(path.join(os.tmpdir(), 'comments-dump-test-'));
  t.after(() => fs.rmSync(enclosing, { force: true, recursive: true }));
  const project = path.join(enclosing, 'prototype');
  fs.mkdirSync(project);
  copySchema(project);
  fs.writeFileSync(path.join(project, comments.COMMENTS_CONFIG_FILE), JSON.stringify(validConfig()));
  const credential = path.join(enclosing, 'service-account.json');
  fs.writeFileSync(credential, JSON.stringify({ project_id: 'prototype-comments-test' }));
  return { credential, enclosing, project };
}

function dumpDependencies(fixture, store) {
  return {
    createCommentsStore: () => store,
    environment: { FIREBASE_SERVICE_ACCOUNT: fixture.credential },
    projectRoot: fixture.project,
  };
}

function emptyStore() {
  return {
    async list() {
      return {
        counts: null,
        reason: null,
        resume: null,
        scope: null,
        state: 'complete',
        threadStates: {},
        threads: [],
      };
    },
  };
}

function ignoreLines(project) {
  const ignorePath = path.join(project, '.gitignore');
  return fs.existsSync(ignorePath)
    ? fs
        .readFileSync(ignorePath, 'utf8')
        .split('\n')
        .map(line => line.trim())
    : [];
}

test('the ignore guard covers an explicit --out, not only the implicit default path', async t => {
  const fixture = dumpProject(t);
  const spelledOut = path.join(fixture.project, 'comments', 'dump.md');

  await comments.run(['dump', '--out', spelledOut], dumpDependencies(fixture, emptyStore()));

  assert.ok(fs.existsSync(spelledOut), 'the dump was written');
  assert.ok(ignoreLines(fixture.project).includes('/comments/'), 'the default path spelled out is still ignored');

  // A destination outside comments/ gets its own entry rather than being left
  // uncovered by a directory rule that does not reach it.
  const elsewhere = path.join(fixture.project, 'private', 'reviewers.md');
  await comments.run(['dump', '--out', elsewhere], dumpDependencies(fixture, emptyStore()));
  assert.ok(fs.existsSync(elsewhere), 'the dump was written');
  assert.ok(ignoreLines(fixture.project).includes('/private/reviewers.md'));
  assert.ok(ignoreLines(fixture.project).includes('/comments/'), 'the earlier entry survives');
});

test('a dump destination outside the prototype root is refused and writes nothing', async t => {
  const fixture = dumpProject(t);
  const escaped = path.join(fixture.enclosing, 'escaped-dump.md');
  const traversed = path.join(fixture.project, '..', 'traversed-dump.md');

  for (const destination of [escaped, traversed]) {
    await assert.rejects(
      comments.run(['dump', '--out', destination], dumpDependencies(fixture, emptyStore())),
      new RegExp(`refusing to write stakeholder comment data to ${destination.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`),
      destination
    );
    assert.equal(fs.existsSync(path.resolve(destination)), false, destination);
  }
  assert.deepEqual(ignoreLines(fixture.project), [], 'a refused destination writes no ignore entry either');
});

test('a bare dump still writes the default path, ensures its ignore entry, and still refuses research/', async t => {
  const fixture = dumpProject(t);

  await comments.run(['dump'], dumpDependencies(fixture, emptyStore()));
  assert.ok(fs.existsSync(path.join(fixture.project, 'comments', 'dump.md')));
  assert.ok(ignoreLines(fixture.project).includes('/comments/'));

  // An already-covered destination must not accumulate a second entry, which is
  // the cost of appending one entry per path rather than shelling out to git.
  await comments.run(['dump'], dumpDependencies(fixture, emptyStore()));
  assert.equal(ignoreLines(fixture.project).filter(line => line === '/comments/').length, 1);

  await assert.rejects(
    comments.run(
      ['dump', '--out', path.join(fixture.project, 'research', 'dump.md')],
      dumpDependencies(fixture, emptyStore())
    ),
    /refusing to write stakeholder comment data into research\//
  );
  assert.equal(fs.existsSync(path.join(fixture.project, 'research', 'dump.md')), false);
});
