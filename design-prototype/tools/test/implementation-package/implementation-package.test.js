'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const implementationTools = require('../../build-implementation-spec.js');
const usecaseTools = require('../../build-usecases.js');
const {
  build: buildPackage,
  main: buildMain,
  parseArgs: parseBuildArgs,
} = require('../../build-implementation-package.js');
const { canonicalStringify, digestContract, validateContract } = require('../../product-contract.js');
const { canonicalContract, writePackageHistory } = require('../../refresh.js');
const {
  API_OBSERVATIONS_SCHEMA,
  ImplementationPackageError,
  PACKAGE_SCHEMA,
  TARGET_OBSERVATIONS_SCHEMA,
  apiAssumptionDigest,
  assertSafeData,
  expectedApiAssumptions,
  expectedTargets,
  handoffMarkdown,
  packageDigest,
  parseArgs: parseValidateArgs,
  readinessInspection,
  runCli,
  validatePackage,
} = require('../../validate-implementation-package.js');

const TOOLS = path.resolve(__dirname, '..', '..');
const CONTRACT_FIXTURE = path.join(
  TOOLS,
  'test',
  'product-contract',
  'fixtures',
  'api-backed-v1',
  'product-contract.json'
);
const OBSERVATION_FIXTURES = path.join(__dirname, 'fixtures', 'api-backed-ready');
const BASELINE = '1111111111111111111111111111111111111111';
const SECOND_BASELINE = '2222222222222222222222222222222222222222';

function copy(value) {
  return JSON.parse(JSON.stringify(value));
}

function writeJson(file, value) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, JSON.stringify(value, null, 2) + '\n');
}

function fixtureContract({ baseline = BASELINE } = {}) {
  const contract = JSON.parse(fs.readFileSync(CONTRACT_FIXTURE, 'utf8'));
  contract.implementationTargets[0].baseline = baseline;
  return validateContract(contract);
}

function writeCompleteCaptures(root, contract) {
  const capture = path.join(root, 'docs', 'usecases', 'USECASE-BOOKING-CREATE-checkout.png');
  fs.mkdirSync(path.dirname(capture), { recursive: true });
  fs.writeFileSync(capture, 'synthetic use-case capture');
  const compatibility = usecaseTools.projectContractMatrix(contract);
  const manifest = usecaseTools.captureManifest(
    contract,
    new Map([['USECASE-BOOKING-CREATE\0checkout.html', capture]]),
    root,
    true,
    compatibility.view
  );
  writeJson(path.join(root, 'docs', 'usecases', 'captures.manifest.json'), manifest);
  const product = JSON.parse(fs.readFileSync(path.join(root, 'usecases.built.json'), 'utf8'));
  const markdownFile = path.join(root, 'docs', 'usecases.md');
  fs.writeFileSync(markdownFile, usecaseTools.expectedProductMarkdown(contract, root, markdownFile, product, manifest));
}

async function readyRoot(t, options = {}) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'implementation-package-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const contract = fixtureContract({ baseline: options.baseline === undefined ? BASELINE : options.baseline });
  fs.writeFileSync(path.join(root, 'product-contract.json'), canonicalStringify(contract));
  fs.writeFileSync(path.join(root, 'checkout.html'), '<!doctype html><title>Checkout</title>\n');
  fs.mkdirSync(path.join(root, 'assets'));
  fs.writeFileSync(path.join(root, 'assets', 'logo.svg'), '<svg xmlns="http://www.w3.org/2000/svg"></svg>\n');
  fs.writeFileSync(path.join(root, 'preview-home.png'), 'synthetic preview');
  const manifest = {
    productContract: 'product-contract.json',
    prototypeRevision: BASELINE,
    assets: 'assets',
    thumbnail: 'preview-home.png',
    schemaFrom: 'tools/.schema/canvas.fig',
    out: 'booking.fig',
    implementationPackage: {
      out: 'implementation-package.json',
      handoff: 'docs/implementation-readiness.md',
      targetObservations: 'evidence/target-observations.json',
      apiObservations: 'evidence/api-observations.json',
    },
  };
  writeJson(path.join(root, 'prototype.json'), manifest);
  if (options.observations !== false) {
    fs.mkdirSync(path.join(root, 'evidence'), { recursive: true });
    fs.copyFileSync(
      path.join(OBSERVATION_FIXTURES, 'target-observations.json'),
      path.join(root, 'evidence', 'target-observations.json')
    );
    fs.copyFileSync(
      path.join(OBSERVATION_FIXTURES, 'api-observations.json'),
      path.join(root, 'evidence', 'api-observations.json')
    );
  }
  implementationTools.build({}, root);
  await usecaseTools.build({ out: 'docs/usecases.md', json: 'usecases.built.json', capture: false, only: null }, root);
  writeCompleteCaptures(root, contract);
  const fig = path.join(root, 'booking.fig');
  fs.mkdirSync(path.join(root, 'tools', '.schema'), { recursive: true });
  fs.writeFileSync(path.join(root, 'tools', '.schema', 'canvas.fig'), 'synthetic donor');
  fs.writeFileSync(fig, 'synthetic generated Figma file');
  implementationTools.writeArtifactBinding(contract, fig, fig + '.contract.json', root);
  const canonical = canonicalContract(null, root, () => implementationTools);
  writePackageHistory(
    canonical,
    { file: path.join(root, 'prototype.json'), manifest },
    { fast: false, only: null },
    { root, contractTools: () => implementationTools, usecaseTools: () => usecaseTools }
  );
  return { root, contract, manifest };
}

function readPackage(root) {
  return JSON.parse(fs.readFileSync(path.join(root, 'implementation-package.json'), 'utf8'));
}

test('the forward API-backed fixture emits one deterministic IMPLEMENTATION_READY package and handoff', async t => {
  const { root, contract } = await readyRoot(t);
  const first = buildPackage({ requireReady: true }, root);
  const firstBytes = fs.readFileSync(first.packageFile, 'utf8');
  const firstHandoff = fs.readFileSync(first.handoffFile, 'utf8');
  const second = buildPackage({ requireReady: true }, root);

  assert.equal(first.package.schema, PACKAGE_SCHEMA);
  assert.equal(first.package.status, 'IMPLEMENTATION_READY');
  assert.equal(first.package.contract.digest, digestContract(contract));
  assert.equal(first.package.prototype.revision, BASELINE);
  assert.deepEqual(first.package.readinessBlockers, []);
  assert.equal(first.package.targets[0].status, 'current');
  assert.equal(first.package.apiAssumptions[0].status, 'current');
  assert.ok(first.package.stableIds.actions.includes('ACTION-BOOKING-SUBMIT'));
  assert.ok(first.package.decisions.resolved.some(item => item.ref.endsWith('/STEP-BOOKING-SUBMIT')));
  assert.ok(first.package.generatedOutputs.every(output => output.status === 'current'));
  assert.ok(first.package.assets.some(asset => asset.path === 'assets/logo.svg'));
  assert.ok(first.package.captures.some(capture => capture.kind === 'usecase'));
  assert.equal(first.package.fig.status, 'current');
  assert.equal(firstBytes, fs.readFileSync(second.packageFile, 'utf8'));
  assert.equal(firstHandoff, fs.readFileSync(second.handoffFile, 'utf8'));
  assert.equal(firstHandoff, handoffMarkdown(first.package));
  assert.match(firstHandoff, /Exact source evidence/);
  assert.match(firstHandoff, /Resolved: \d+; unresolved: 0/);
  assert.match(firstHandoff, /Package: `implementation-package\.json`/);
  const resolved = first.package.decisions.resolved[0];
  assert.ok(
    firstHandoff.includes(
      `resolved \`${resolved.ref}\` — state \`${resolved.state}\`; status \`${resolved.epistemicStatus}/${resolved.lifecycle}\`; source \`${resolved.sourceId}\`; rationale ${JSON.stringify(resolved.rationale)}`
    )
  );
  assert.match(firstHandoff, /No unresolved decisions\./);
  assert.ok(firstHandoff.includes(`observed \`${BASELINE}\`; evidence "repository://acme/booking-web@${BASELINE}"`));
  assert.ok(
    firstHandoff.includes(
      `observed \`${first.package.apiAssumptions[0].observedDigest}\`; evidence "api://booking/openapi@${BASELINE}#\/v1\/bookings"`
    )
  );
  const asset = first.package.assets.find(item => item.path === 'assets/logo.svg');
  assert.ok(firstHandoff.includes(`"${asset.path}" — \`${asset.digest}\``));
  const capture = first.package.captures.find(item => item.kind === 'usecase');
  assert.ok(firstHandoff.includes(`${capture.kind}: "${capture.path}" — \`${capture.digest}\``));
  assert.ok(firstHandoff.includes(`artifact "${first.package.fig.path}" — current; \`${first.package.fig.digest}\``));
  assert.ok(
    firstHandoff.includes(`binding "${first.package.fig.bindingPath}" — \`${first.package.fig.bindingDigest}\``)
  );
  assert.match(
    firstHandoff,
    /node tools\/validate-implementation-package\.js 'implementation-package\.json' --require-ready/
  );
  assert.match(firstHandoff, /Deterministic validation/);
  assert.match(firstHandoff, /creates no lifecycle identity/);
  assert.equal(validatePackage(readPackage(root), { root, requireReady: true }).status, 'IMPLEMENTATION_READY');
});

test('SPEC_COMPLETE remains distinct and --require-ready names every readiness blocker', async t => {
  const { root } = await readyRoot(t, { baseline: null, observations: false });
  const result = buildPackage({}, root);
  assert.equal(result.package.status, 'SPEC_COMPLETE');
  const codes = new Set(result.package.readinessBlockers.map(item => item.code));
  assert.ok(codes.has('TARGET_BASELINE_MISSING'));
  assert.ok(codes.has('TARGET_OBSERVATION_MISSING'));
  assert.ok(codes.has('API_OBSERVATION_MISSING'));
  assert.throws(
    () => validatePackage(result.package, { root, requireReady: true }),
    error => error instanceof ImplementationPackageError && error.code === 'IMPLEMENTATION_NOT_READY'
  );
  assert.equal(validatePackage(result.package, { root }).status, 'SPEC_COMPLETE');
});

test('target and API drift invalidate a ready package before regeneration can claim readiness', async t => {
  const { root } = await readyRoot(t);
  buildPackage({ requireReady: true }, root);
  const targetFile = path.join(root, 'evidence', 'target-observations.json');
  const target = JSON.parse(fs.readFileSync(targetFile, 'utf8'));
  target.targets[0].baseline = SECOND_BASELINE;
  target.targets[0].evidence = `repository://acme/booking-web@${SECOND_BASELINE}`;
  writeJson(targetFile, target);
  assert.throws(
    () => validatePackage(readPackage(root), { root, requireReady: true }),
    error => error instanceof ImplementationPackageError && error.code === 'TARGET_DRIFT'
  );
  const targetRegeneration = buildPackage({}, root);
  assert.equal(targetRegeneration.package.status, 'SPEC_COMPLETE');
  assert.ok(targetRegeneration.package.readinessBlockers.some(item => item.code === 'TARGET_DRIFT'));

  target.targets[0].baseline = BASELINE;
  target.targets[0].evidence = `repository://acme/booking-web@${BASELINE}#fresh-proof`;
  writeJson(targetFile, target);
  const refreshed = buildPackage({ requireReady: true }, root);
  assert.equal(refreshed.package.status, 'IMPLEMENTATION_READY');

  const apiFile = path.join(root, 'evidence', 'api-observations.json');
  const api = JSON.parse(fs.readFileSync(apiFile, 'utf8'));
  api.endpoints[0].digest = 'sha256:' + '0'.repeat(64);
  writeJson(apiFile, api);
  assert.throws(
    () => validatePackage(readPackage(root), { root, requireReady: true }),
    error => error instanceof ImplementationPackageError && error.code === 'API_DRIFT'
  );
});

test('stale generated output, asset, capture and Figma bytes each invalidate the package', async t => {
  for (const [label, mutate] of [
    ['generated', root => fs.appendFileSync(path.join(root, 'implementation-spec.built.json'), '\n')],
    ['asset', root => fs.appendFileSync(path.join(root, 'assets', 'logo.svg'), '<!-- changed -->')],
    [
      'capture',
      root => fs.appendFileSync(path.join(root, 'docs', 'usecases', 'USECASE-BOOKING-CREATE-checkout.png'), ' changed'),
    ],
    ['fig', root => fs.appendFileSync(path.join(root, 'booking.fig'), ' changed')],
  ]) {
    await t.test(label, async t2 => {
      const { root } = await readyRoot(t2);
      buildPackage({ requireReady: true }, root);
      mutate(root);
      assert.throws(
        () => validatePackage(readPackage(root), { root, requireReady: true }),
        error => error instanceof ImplementationPackageError && error.code === 'PACKAGE_STALE'
      );
    });
  }
});

test('missing outputs, assets, previews, complete captures and Figma bindings remain explicit blockers', async t => {
  const { root } = await readyRoot(t);
  fs.unlinkSync(path.join(root, 'prototype-package-history.json'));
  fs.unlinkSync(path.join(root, 'preview-home.png'));
  fs.unlinkSync(path.join(root, 'assets', 'logo.svg'));
  fs.unlinkSync(path.join(root, 'booking.fig.contract.json'));
  const capturesFile = path.join(root, 'docs', 'usecases', 'captures.manifest.json');
  const captures = JSON.parse(fs.readFileSync(capturesFile, 'utf8'));
  captures.captureMode = 'skipped';
  captures.captures = [];
  captures.projectionDigest = implementationTools.projectionDigest(captures);
  writeJson(capturesFile, captures);
  const result = buildPackage({}, root);
  const codes = new Set(result.package.readinessBlockers.map(item => item.code));
  for (const code of [
    'GENERATED_OUTPUT_STALE',
    'ASSETS_MISSING',
    'PREVIEW_MISSING',
    'CAPTURES_INCOMPLETE',
    'FIG_STALE',
  ]) {
    assert.ok(codes.has(code), code);
  }
  assert.equal(result.package.status, 'SPEC_COMPLETE');
});

test('the readiness entry rejects an incomplete action trace and a material unresolved decision', async t => {
  const { root, contract } = await readyRoot(t);
  const file = path.join(root, 'product-contract.json');
  const incomplete = copy(contract);
  incomplete.actions[0].dataEffects = [];
  writeJson(file, incomplete);
  assert.throws(() => readinessInspection(root), /EMPTY.*dataEffects/);

  const unresolved = copy(contract);
  unresolved.actions[0].epistemicStatus = 'unresolved';
  unresolved.actions[0].decision.state = 'pending';
  writeJson(file, unresolved);
  assert.throws(() => readinessInspection(root), /MATERIAL_UNRESOLVED/);
});

test('unsafe commands, credentials, personal email and malformed observation shapes fail closed', async t => {
  const { root } = await readyRoot(t);
  buildPackage({ requireReady: true }, root);
  const pkg = readPackage(root);
  pkg.sourceEvidence[0].locator = 'rm -rf /tmp/example';
  pkg.packageDigest = packageDigest(pkg);
  assert.throws(
    () => validatePackage(pkg, { root }),
    error => error instanceof ImplementationPackageError && error.code === 'UNSAFE_COMMAND'
  );
  assert.throws(() => assertSafeData({ accessToken: 'not-empty' }), /SECRET_OR_PII/);
  assert.throws(() => assertSafeData({ evidence: 'owner@real-company.pl' }), /SECRET_OR_PII/);

  const targetFile = path.join(root, 'evidence', 'target-observations.json');
  const target = JSON.parse(fs.readFileSync(targetFile, 'utf8'));
  target.targets[0].command = 'node -e unsafe';
  writeJson(targetFile, target);
  assert.throws(
    () => readinessInspection(root),
    error => error instanceof ImplementationPackageError && error.code === 'UNSAFE_COMMAND'
  );
});

test('observation contracts reject duplicate, extra and invalid evidence while package blockers retain extras', async t => {
  const { root } = await readyRoot(t);
  const targetFile = path.join(root, 'evidence', 'target-observations.json');
  const target = JSON.parse(fs.readFileSync(targetFile, 'utf8'));
  target.targets.push(copy(target.targets[0]));
  writeJson(targetFile, target);
  assert.throws(() => readinessInspection(root), /duplicates TARGET-WEB-APP/);

  target.targets.pop();
  target.targets[0].baseline = 'short';
  writeJson(targetFile, target);
  assert.throws(() => readinessInspection(root), /invalid ID, digest\/baseline or evidence/);

  target.targets[0].baseline = BASELINE;
  target.targets[0].evidence = 'yes';
  writeJson(targetFile, target);
  assert.throws(
    () => readinessInspection(root),
    error =>
      error instanceof ImplementationPackageError &&
      error.code === 'OBSERVATION_INVALID' &&
      /identifiable repository:\/\//.test(error.message)
  );

  target.targets[0].evidence = `repository://acme/booking-web@${BASELINE}`;
  target.targets.push({
    targetId: 'TARGET-EXTRA',
    baseline: BASELINE,
    evidence: `repository://example/extra@${BASELINE}`,
  });
  writeJson(targetFile, target);
  const inspection = readinessInspection(root);
  assert.ok(inspection.blockers.some(item => item.code === 'TARGET_OBSERVATION_EXTRA'));

  const apiFile = path.join(root, 'evidence', 'api-observations.json');
  const api = JSON.parse(fs.readFileSync(apiFile, 'utf8'));
  api.endpoints[0].evidence = 'yes';
  writeJson(apiFile, api);
  assert.throws(
    () => readinessInspection(root),
    error =>
      error instanceof ImplementationPackageError &&
      error.code === 'OBSERVATION_INVALID' &&
      /identifiable api:\/\//.test(error.message)
  );
});

test('stable target and API assumption helpers bind only active material records', () => {
  const contract = fixtureContract();
  const target = expectedTargets(contract)[0];
  const api = expectedApiAssumptions(contract)[0];
  const integration = contract.integrations.find(record => record.id === api.integrationId);
  const endpoint = contract.endpoints.find(record => record.id === api.endpointId);
  assert.equal(target.expectedBaseline, BASELINE);
  assert.equal(api.expectedDigest, apiAssumptionDigest(endpoint, integration));
  assert.equal(TARGET_OBSERVATIONS_SCHEMA, 'design-prototype/target-observations/v1');
  assert.equal(API_OBSERVATIONS_SCHEMA, 'design-prototype/api-observations/v1');

  contract.endpoints[0].material = false;
  contract.implementationTargets[0].material = false;
  contract.actions[0].material = false;
  assert.deepEqual(expectedTargets(contract), []);
  assert.deepEqual(expectedApiAssumptions(contract), []);
});

test('package and validation CLIs expose a fixed contained interface without executing package data', async t => {
  const { root } = await readyRoot(t);
  buildPackage({ requireReady: true }, root);
  assert.deepEqual(parseBuildArgs(['--require-ready']), { requireReady: true });
  assert.deepEqual(parseBuildArgs(['--help']), { help: true });
  assert.deepEqual(parseValidateArgs(['implementation-package.json', '--require-ready']), {
    file: 'implementation-package.json',
    requireReady: true,
  });
  assert.throws(() => parseBuildArgs(['--target', 'x']), /unexpected argument/);
  assert.throws(() => parseValidateArgs(['a.json', 'b.json']), /unexpected argument/);

  let output = '';
  const helpStreams = { stdout: { write: value => (output += value) } };
  assert.equal(buildMain(['--help'], root, helpStreams), null);
  assert.match(output, /Usage: node tools\/build-implementation-package\.js/);
  output = '';
  assert.equal(buildMain(['--require-ready'], root, helpStreams).package.status, 'IMPLEMENTATION_READY');
  assert.match(output, /wrote IMPLEMENTATION_READY/);
  output = '';
  const result = runCli(['implementation-package.json', '--require-ready'], root, {
    stdout: { write: value => (output += value) },
  });
  assert.equal(result.status, 'IMPLEMENTATION_READY');
  assert.match(output, /valid IMPLEMENTATION_READY/);
  output = '';
  assert.equal(runCli(['--help'], root, { stdout: { write: value => (output += value) } }), null);
  assert.match(output, /Usage: node tools\/validate-implementation-package\.js/);
  assert.throws(() => runCli(['..\/outside.json'], root), /PATH_INVALID/);

  const manifestFile = path.join(root, 'prototype.json');
  const manifest = JSON.parse(fs.readFileSync(manifestFile, 'utf8'));
  manifest.implementationPackage.out = 'deliveries/ready.json';
  manifest.implementationPackage.handoff = 'handoff/reviewer.md';
  writeJson(manifestFile, manifest);
  const custom = buildPackage({ requireReady: true }, root);
  assert.equal(custom.package.packagePath, 'deliveries/ready.json');
  assert.equal(path.relative(root, custom.packageFile), path.join('deliveries', 'ready.json'));
  const customHandoff = fs.readFileSync(custom.handoffFile, 'utf8');
  assert.match(customHandoff, /Generated from `deliveries\/ready\.json`/);
  assert.match(customHandoff, /Package: `deliveries\/ready\.json`/);
  assert.match(
    customHandoff,
    /node tools\/validate-implementation-package\.js 'deliveries\/ready\.json' --require-ready/
  );
  assert.equal(
    runCli(['deliveries/ready.json', '--require-ready'], root, { stdout: { write() {} } }).status,
    'IMPLEMENTATION_READY'
  );

  manifest.implementationPackage.out = 'unsafe output.json';
  writeJson(manifestFile, manifest);
  assert.throws(
    () => readinessInspection(root),
    error => error instanceof ImplementationPackageError && error.code === 'PROTOTYPE_MANIFEST_INVALID'
  );
});

test('package digest and handoff both detect self-consistent but noncanonical tampering', async t => {
  const { root } = await readyRoot(t);
  buildPackage({ requireReady: true }, root);
  const pkg = readPackage(root);
  pkg.readinessBlockers.push({ code: 'INVENTED', ref: 'X', message: 'Invented blocker.' });
  assert.throws(() => validatePackage(pkg, { root }), /PACKAGE_DIGEST_INVALID/);
  pkg.packageDigest = packageDigest(pkg);
  assert.throws(() => validatePackage(pkg, { root }), /PACKAGE_STALE/);

  const canonicalPackage = readPackage(root);
  fs.writeFileSync(path.join(root, canonicalPackage.handoff), '# stale\n');
  assert.throws(
    () => validatePackage(canonicalPackage, { root }),
    error => error instanceof ImplementationPackageError && error.code === 'HANDOFF_STALE'
  );
});
