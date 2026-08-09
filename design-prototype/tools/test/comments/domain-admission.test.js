'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const renderer = require('../../render-comments-rules.js');

const TOOLS = path.resolve(__dirname, '..', '..');
const TEMPLATES = path.resolve(TOOLS, '..', 'templates');
const SCHEMA = JSON.parse(fs.readFileSync(path.join(TEMPLATES, 'comments.config.schema.json'), 'utf8'));
const TEMPLATE = fs.readFileSync(path.join(TEMPLATES, 'comments.rules'), 'utf8');
const FIREBASE = JSON.parse(fs.readFileSync(path.join(TOOLS, 'firebase.json'), 'utf8'));

function config(domains = ['acme.example']) {
  return {
    firebase: {
      apiKey: 'public-key',
      appId: '1:123:web:abc',
      authDomain: 'comments-test.firebaseapp.com',
      projectId: 'comments-test',
    },
    allowedEmailDomains: domains,
    prototypeId: 'comments-test',
  };
}

function rulesRegex(source) {
  const match = source.match(/email\.lower\(\)\.matches\('([^']+)'\)/);
  assert.ok(match, 'generated rules contain the reviewer email predicate');
  return new RegExp(match[1].replace(/\\\\/g, '\\'));
}

function assertExactAdmission(source) {
  const regex = rulesRegex(source);
  for (const email of ['person@acme.example', 'PERSON@ACME.EXAMPLE']) {
    assert.equal(regex.test(email.toLowerCase()), true, `${email} is admitted`);
  }
  for (const email of [
    'person@sub.acme.example',
    'person@acme.example.evil',
    'person@notacme.example',
    'person@evilacme.example',
  ]) {
    assert.equal(regex.test(email.toLowerCase()), false, `${email} is denied`);
  }
}

function fixture(t, domains = ['acme.example']) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'comments-rules-render-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const paths = {
    configPath: path.join(directory, 'comments.config.json'),
    firebaseConfigPath: path.join(directory, 'firebase.json'),
    outputPath: path.join(directory, 'generated', 'comments.rules'),
    schemaPath: path.join(directory, 'comments.config.schema.json'),
    templatePath: path.join(directory, 'comments.rules.template'),
  };
  fs.writeFileSync(paths.configPath, JSON.stringify(config(domains)));
  fs.writeFileSync(paths.firebaseConfigPath, JSON.stringify(FIREBASE));
  fs.writeFileSync(paths.schemaPath, JSON.stringify(SCHEMA));
  fs.writeFileSync(paths.templatePath, TEMPLATE);
  return paths;
}

test('validated domains deterministically render the actual deploy artifact with exact admission', t => {
  const paths = fixture(t, ['partner.example', 'ACME.EXAMPLE']);
  const first = renderer.renderRules(paths);
  const source = fs.readFileSync(paths.outputPath, 'utf8');
  const second = renderer.renderRules(paths);

  assert.equal(first.source, second.source);
  assert.equal(source, first.source);
  assert.deepEqual(first.domains, ['acme.example', 'partner.example']);
  assert.match(source, new RegExp(renderer.GENERATED_MARKER));
  assert.doesNotMatch(source, new RegExp(renderer.TEMPLATE_MARKER));
  assert.ok(!source.includes(renderer.DOMAIN_PLACEHOLDER));
  assert.match(source, /acme\\\\\.example\|partner\\\\\.example/);
  assertExactAdmission(source);
});

test('missing and empty domain lists render a closed predicate while exact allowlist logic remains', () => {
  for (const domains of [undefined, []]) {
    const value = config([]);
    if (domains === undefined) delete value.allowedEmailDomains;
    const rendered = renderer.renderSource(value, SCHEMA, TEMPLATE);
    assert.match(rendered.source, /function hostedDomain\(\) \{\s+return false;/);
    assert.match(rendered.source, /hostedDomain\(\) \|\| explicitlyAllowed\(\)/);
  }
});

test('malformed and injected raw domains are refused before any rules are rendered', () => {
  const malformed = [
    ' acme.example',
    'person@acme.example',
    '*.acme.example',
    'acme..example',
    'acme\\.example',
    'acme(example)',
    'acme|example',
    'acme[.]example',
  ];
  for (const domain of malformed) {
    assert.throws(() => renderer.renderSource(config([domain]), SCHEMA, TEMPLATE), /COMMENTS_CONFIG_INVALID/);
  }
  assert.throws(
    () => renderer.renderSource(config(['acme.example', 'ACME.EXAMPLE']), SCHEMA, TEMPLATE),
    /must not contain duplicates/
  );
});

test('anchor, wildcard, template-bypass, and stale-output mutations all fail red', t => {
  const paths = fixture(t);
  const rendered = renderer.renderRules(paths);
  const unanchored = rendered.source.replace(")$');", ")');");
  assert.notEqual(unanchored, rendered.source, 'the mutation removed the terminal anchor');
  assert.throws(() => assertExactAdmission(unanchored), /acme\.example\.evil is denied/);

  assert.throws(() => renderer.renderSource(config(['*.acme.example']), SCHEMA, TEMPLATE), /literal DNS domain/);
  assert.throws(
    () => renderer.verifyRenderedSource(TEMPLATE, config(), SCHEMA, TEMPLATE),
    /COMMENTS_RULES_OUTPUT_STALE/
  );
  assert.throws(
    () => renderer.verifyRenderedSource(rendered.source, config(['changed.example']), SCHEMA, TEMPLATE),
    /COMMENTS_RULES_OUTPUT_STALE/
  );

  const bypassed = JSON.parse(JSON.stringify(FIREBASE));
  bypassed.firestore.rules = '../templates/comments.rules';
  assert.throws(() => renderer.validateDeployConfig(bypassed), /COMMENTS_RULES_DEPLOY_CONFIG_INVALID/);
  const noPredeploy = JSON.parse(JSON.stringify(FIREBASE));
  delete noPredeploy.firestore.predeploy;
  assert.throws(() => renderer.validateDeployConfig(noPredeploy), /COMMENTS_RULES_DEPLOY_CONFIG_INVALID/);
});

test('renderer CLI arguments are closed and the template can never be its own output', t => {
  const predeploy = FIREBASE.firestore.predeploy[0].split(/\s+/);
  const templatePath = path.resolve(TOOLS, predeploy[predeploy.indexOf('--template') + 1]);
  assert.equal(templatePath, path.join(TEMPLATES, 'comments.rules'));
  assert.equal(fs.existsSync(templatePath), true, 'predeploy points to the real marker-bearing template');

  assert.deepEqual(renderer.parseArgs(['--config', 'a', '--schema', 'b']), {
    configPath: 'a',
    schemaPath: 'b',
  });
  assert.throws(() => renderer.parseArgs(['--unknown', 'x']), /COMMENTS_RULES_ARGUMENT_INVALID/);
  assert.throws(() => renderer.parseArgs(['--config']), /requires a path/);

  const paths = fixture(t);
  assert.throws(
    () => renderer.renderRules({ ...paths, outputPath: paths.templatePath }),
    /COMMENTS_RULES_OUTPUT_INVALID/
  );
});
